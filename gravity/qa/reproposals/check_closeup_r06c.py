"""Bounded, non-render field diagnosis on actual insert poses 8130/8137.
Run with Blender --background --factory-startup --python this_file.
No image loaded; no unrelated poses or synthetic test scene.
"""
from pathlib import Path
import sys, importlib.util, json, hashlib, math
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import bpy
from native_canvas import Canvas, VectorContext


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def flatten(p,path):
    c=VectorContext(p);c.matrix=p.c.matrix;c.move_to(*path[:2])
    for q in path[2:]:
        if q=='Z':c.close_path()
        elif len(q)==6:c.curve_to(*q)
        else:c.line_to(*q)
    return c._paths[0]['points']


def distance(point,ridge):
    best=float('inf')
    for a,b in zip(ridge,ridge[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1];den=dx*dx+dy*dy
        if den<1.e-12:continue
        t=max(0.,min(1.,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/den))
        best=min(best,math.hypot(point[0]-a[0]-t*dx,point[1]-a[1]-t*dy))
    return best


def inspect_field(obj,ridge,width,profile,start_gain):
    mesh=obj.data;layer=mesh.uv_layers['CanvasUV'];support=mesh.uv_layers.get('FieldUnsignedDistance')
    peak=.35/1.35 if profile else .5;false=[];unmasked=[]
    for poly in mesh.polygons:
        loops=list(poly.loop_indices)
        for ia,ib in zip(loops,loops[1:]+loops[:1]):
            ua,ub=layer.data[ia].uv,layer.data[ib].uv
            da,db=ua.y-peak,ub.y-peak
            if da*db>=0:continue
            t=da/(da-db);along=ua.x*(1-t)+ub.x*t
            if start_gain and along<=.00001:continue
            va=mesh.vertices[mesh.loops[ia].vertex_index].co;vb=mesh.vertices[mesh.loops[ib].vertex_index].co
            point=(va.x*(1-t)+vb.x*t,-va.y*(1-t)-vb.y*t)
            exact=distance(point,ridge)/width
            if exact<=1.05:continue
            u=None if support is None else support.data[ia].uv.x*(1-t)+support.data[ib].uv.x*t
            entry={'xy':[round(v,4) for v in point],'true_unsigned_over_width':round(exact,5),'support_unsigned':None if u is None else round(u,5),'along':round(along,5)}
            false.append(entry)
            if u is None or u<1.:unmasked.append(entry)
    return {'triangles':len(mesh.polygons),'width':width,'profile':'surface' if profile else 'symmetric','start_gain':start_gain,
            'false_peak_edge_crossings':len(false),'unmasked_false_peak_edge_crossings':len(unmasked),
            'representative_false_peaks':false[:8], 'representative_unmasked':unmasked[:8],
            'support_uv':support is not None,
            'support_node_linked':any(n.bl_idname=='ShaderNodeMapRange' and n.outputs['Result'].is_linked for n in obj.data.materials[0].node_tree.nodes)}


report={'kind':'ACTUAL_POSE_MESH_AND_SHADER_GRAPH_DIAGNOSIS_NO_RENDER','frames':[8130,8137],
        'note':'The original signed-UV peak can cross an endpoint tangent far from the authored ridge. Edge-crossing samples are actual emitted mesh positions, not a synthetic pose. Counts include hidden/offscreen surfaces; the rendered wrist filament establishes visible relevance. A zero unmasked count proves this bounded guard only, not visual fidelity.' ,'versions':{}}
for version in ('r06b','r06c'):
    path=ROOT/f'qa/reproposals/closeup_{version}.py';m=load(path,'diagnostic_'+version);orig=m._surface_reflection
    data={'module_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'frames':[]}
    for frame in report['frames']:
        bpy.ops.wm.read_factory_settings(use_empty=True);fields=[]
        def wrapped(p,base,q,width,color,strength=1.,surface_profile=True,start_gain=True):
            ridge=flatten(p,q);before=set(bpy.data.objects)
            orig(p,base,q,width,color,strength,surface_profile,start_gain)
            new=[o for o in bpy.data.objects if o not in before and o.get('source')=='authored_surface_scalar_distance_field_no_images']
            assert len(new)==1,len(new)
            fields.append(inspect_field(new[0],ridge,width,surface_profile,start_gain))
        m._surface_reflection=wrapped
        p=Canvas(name=f'InsertActual{frame}_{version}');m.draw_closeup(p,frame)
        data['frames'].append({'frame':frame,'fields':fields,'image_backed_inputs':sum(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)})
    report['versions'][version]=data
assert any(f['unmasked_false_peak_edge_crossings'] for s in report['versions']['r06b']['frames'] for f in s['fields'])
assert all(f['unmasked_false_peak_edge_crossings']==0 for s in report['versions']['r06c']['frames'] for f in s['fields'])
assert all(f['support_uv'] and f['support_node_linked'] for s in report['versions']['r06c']['frames'] for f in s['fields'])
report['result']='BOUNDED_UNSIGNED_SUPPORT_CHECK_PASSED_ACTUAL_RENDER_REQUIRED'
out=ROOT/'qa/reproposals/closeup_r06c_field_check.json';out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'report':str(out),'result':report['result'],'by_version':{v:[{'frame':s['frame'],'false_peaks':sum(f['false_peak_edge_crossings'] for f in s['fields']),'unmasked':sum(f['unmasked_false_peak_edge_crossings'] for f in s['fields'])} for s in data['frames']] for v,data in report['versions'].items()}}))
