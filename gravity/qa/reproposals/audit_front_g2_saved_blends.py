"""Read saved scenes only: isolate G2's off-front pixel differences.

Run with Blender --background --threads3 --python this_file; no render or save.
The output contains geometry/material fingerprints and projected hit counts.
"""
from pathlib import Path
import bpy
import hashlib
import json
import math
import struct

B=Path(__file__).resolve().parents[2]
OUT=B/'private_reference/body_qa/front_g/delta_audit'


def value(v):
    if isinstance(v,(str,bool,int,float)) or v is None:return v
    try:return list(v)
    except TypeError:return str(type(v).__name__)


def material_record(mat):
    nodes=list(mat.node_tree.nodes); nr=[]
    for n in nodes:
        d={'type':n.bl_idname,'inputs':[]}
        for p in ('operation','uv_map','interpolation_type','clamp','use_clamp','target'):
            if hasattr(n,p):d[p]=value(getattr(n,p))
        for s in n.inputs:
            if hasattr(s,'default_value'):d['inputs'].append([s.identifier,value(s.default_value)])
        if hasattr(n,'color_ramp'):
            d['ramp']={'interpolation':n.color_ramp.interpolation,
                       'color_mode':n.color_ramp.color_mode,
                       'elements':[[e.position,list(e.color)] for e in n.color_ramp.elements]}
        if hasattr(n,'image') and n.image:
            d['image']={'path':str(Path(bpy.path.abspath(n.image.filepath)).resolve()),
                        'colorspace':n.image.colorspace_settings.name}
        nr.append(d)
    links=[[nodes.index(l.from_node),l.from_socket.identifier,
            nodes.index(l.to_node),l.to_socket.identifier] for l in mat.node_tree.links]
    return {'nodes':nr,'links':links,'surface_render_method':getattr(mat,'surface_render_method',None),
            'use_transparency_overlap':getattr(mat,'use_transparency_overlap',None)}


def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def point_hit(p,a,b,c):
    def cross(u,v,w):return (v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0])
    ds=(cross(a,b,p),cross(b,c,p),cross(c,a,p))
    return min(ds)>=-1e-9 or max(ds)<=1e-9


def read_scene(path,queries):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    s=bpy.context.scene;objects=[];hits=[]
    for o in s.objects:
        if o.type!='MESH':continue
        verts=[tuple(o.matrix_world@v.co) for v in o.data.vertices]
        xy=[list(v[:2]) for v in verts]
        triangles=[list(p.vertices) for p in o.data.polygons]
        uv={l.name:[[float(q.uv.x),float(q.uv.y)] for q in l.data] for l in o.data.uv_layers}
        mats=[material_record(m) for m in o.data.materials]
        bbox=[min(v[0] for v in verts),min(-v[1] for v in verts),
              max(v[0] for v in verts),max(-v[1] for v in verts)]
        rec={'name':o.name,'canvas_order':o.get('canvas_order'),
             'z':o.location.z,'source':o.get('source'),'bbox_design':bbox,
             'vertices':len(verts),'faces':len(triangles),
             'xy_topology_sha256':digest([xy,triangles]),'uv_sha256':digest(uv),
             'material_sha256':digest(mats),'material_names':[m.name for m in o.data.materials]}
        objects.append(rec)
        for q in queries:
            px,py=q['pixel'];x=(px+.5)/2;y=-(py+.5)/2
            if not (bbox[0]-1<=x<=bbox[2]+1 and bbox[1]-1<=-y<=bbox[3]+1):continue
            samples=[]
            for dx,dy in ((0,0),(-.2,-.2),(-.2,.2),(.2,-.2),(.2,.2)):
                count=sum(point_hit((x+dx,y+dy),*[xy[i] for i in tri]) for tri in triangles if len(tri)==3)
                samples.append(count)
            if any(samples):hits.append({'query':q,'object':rec,'material':mats,'overlapping_triangles_at_pixel_center_and_four_offsets':samples})
    cfg={'seed':s.cycles.seed,'samples':s.cycles.samples,'animated_seed':s.cycles.use_animated_seed,
         'denoising':s.cycles.use_denoising,'transparent_max_bounces':s.cycles.transparent_max_bounces,
         'camera_matrix':[list(r) for r in s.camera.matrix_world],'ortho_scale':s.camera.data.ortho_scale,
         'view_transform':s.view_settings.view_transform,'look':s.view_settings.look,
         'exposure':s.view_settings.exposure,'gamma':s.view_settings.gamma}
    return {'blend':str(path.relative_to(B)),'blend_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'render_settings':cfg,'objects':objects,'query_hits':hits}


def main():
    rows=json.loads((B/'qa/front_garment_r11g2_off_roi_components.json').read_text());result=[]
    for f,oldtag,oldsource in [(8058,'wide-r11-cloth-g','b085c6b6146d2b11'),
                             (8098,'wide-r11-integrated-a','b1947dd45b1cce46'),
                             (8117,'wide-r11-integrated-a','b1947dd45b1cce46')]:
        row=next(x for x in rows if x['frame']==f);queries=[]
        regions={'far_sleeve':[], 'contact':[]}
        for c in row['components']:
            for q in c['coordinates']:
                regions['far_sleeve' if q[0]>=1100 else 'contact'].append(q)
        for kind,qs in regions.items():
            if not qs:continue
            q=max(qs,key=lambda x:max(x[2]));queries.append({'region':kind,'pixel':q[:2],'delta_RGB':q[2]})
        old=B/f'outputs/source-snapshots/{oldtag}/outputs/native-{oldsource}/F{f:06}.blend'
        new=B/f'outputs/source-snapshots/wide-r11-cloth-g2/outputs/native-ab1b62265dd50ddd/F{f:06}.blend'
        a,b=read_scene(old,queries),read_scene(new,queries)
        matches=[]
        for o in a['objects']:
            same=[n for n in b['objects'] if n['xy_topology_sha256']==o['xy_topology_sha256']]
            if len(same)==1:
                n=same[0];matches.append({'old_name':o['name'],'new_name':n['name'],
                    'xy_topology_equal':True,'uv_equal':o['uv_sha256']==n['uv_sha256'],
                    'material_equal':o['material_sha256']==n['material_sha256'],
                    'old_z':o['z'],'new_z':n['z'],'z_delta':n['z']-o['z'],
                    'old_order':o['canvas_order'],'new_order':n['canvas_order'],
                    'bbox_design':o['bbox_design']})
        result.append({'frame':f,'baseline':a,'G2':b,'unique_geometry_matches':matches})
        print('READ_ONLY_AUDIT',f,'matched',len(matches),
              'material_changed',[(x['old_name'],x['new_name']) for x in matches if not x['material_equal']],
              'settings_equal',a['render_settings']==b['render_settings'])
    p=OUT/'saved_blend_audit.json';p.write_text(json.dumps(result,indent=2)+'\n')
    print('READ_ONLY_AUDIT_DONE',str(p),hashlib.sha256(p.read_bytes()).hexdigest())


if __name__=='__main__':main()
