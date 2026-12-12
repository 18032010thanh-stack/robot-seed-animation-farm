"""Non-render checks for the changed reveal in the actual8118--8143 insert."""
from pathlib import Path
import sys,importlib.util,json,hashlib,math
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import bpy
from native_canvas import Canvas,VectorContext,_inside,_area

def load(name):
    p=ROOT/f'qa/reproposals/closeup_{name}.py';s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def points(p,q):
    c=VectorContext(p);c.matrix=p.c.matrix;c.move_to(*q[:2])
    for v in q[2:]:
        if v=='Z':c.close_path()
        elif len(v)==6:c.curve_to(*v)
        else:c.line_to(*v)
    a=c._paths[0]['points'][:]
    if math.dist(a[0],a[-1])<1.e-7:a.pop()
    return a

def crossings(v):
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    out=[];n=len(v)
    for i in range(n):
        a,b=v[i],v[(i+1)%n]
        for j in range(i+2,n):
            if i==0 and j==n-1:continue
            c,d=v[j],v[(j+1)%n]
            if cross(a,b,c)*cross(a,b,d)<-1.e-10 and cross(c,d,a)*cross(c,d,b)<-1.e-10:out.append([i,j])
    return out

C=load('r06c');D=load('r06e');report={'kind':'ACTUAL_INSERT_E_LOCAL_CARRIER_GEOMETRY_NO_RENDER','candidate_sha256':hashlib.sha256((ROOT/'qa/reproposals/closeup_r06e.py').read_bytes()).hexdigest(),'frames':[],'preserved_first_states':[]}
# Capture authored shader boundaries without spending time constructing fields
# for unchanged actions. These are the same native flattened paths used by C.
for frame in range(8118,8144):
    bpy.ops.wm.read_factory_settings(use_empty=True);p=Canvas(name=f'D_actual_{frame}');fields=[]
    def capture(p,base,q,width,color,strength=1.,surface_profile=True,start_gain=True):
        v=points(p,base);fields.append({'q':q,'base':base,'width':width,'color':color,'strength':strength,'profile':surface_profile,'start_gain':start_gain,'vertices':len(v),'signed_area':_area(v),'crossings':crossings(v)})
    D._surface_reflection=capture;D._reveal_tip_taper=lambda p:None
    D._right_reveal_surface(p,frame)
    sample={'frame':frame,'field_boundaries':[{'vertices':x['vertices'],'crossings':x['crossings'],'area':round(x['signed_area'],3),'width':x['width']} for x in fields]}
    report['frames'].append(sample)
    if frame<=8122:
        before=fields[:];fields=[];C._surface_reflection=capture;C._right_reveal_surface(p,frame)
        assert before==fields,frame;report['preserved_first_states'].append(frame)
fail=[(s['frame'],i,f['crossings']) for s in report['frames'] for i,f in enumerate(s['field_boundaries']) if f['crossings']]
report['self_intersection_failures']=fail
out=ROOT/'qa/reproposals/closeup_r06e_geometry.json';out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'report':str(out),'failures':fail,'hidden_prefix_failures':[(s['frame'],s.get('new_hidden_stem_points_inside_chest')) for s in report['frames'] if 'new_hidden_stem_points_inside_chest' in s and not all(s['new_hidden_stem_points_inside_chest'])],'first_states_exact':report['preserved_first_states']}))
assert not fail,fail
# Native shader builds only at actual changed risk states; no image or render.
D=load('r06e')
report['native_builds']=[]
for frame in (8126,8130,8137):
    bpy.ops.wm.read_factory_settings(use_empty=True);p=Canvas(name=f'D_risk_{frame}');D.draw_closeup(p,frame)
    image_count=sum(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)
    fields=[o for o in bpy.data.objects if o.get('source')=='authored_surface_scalar_distance_field_no_images']
    assert image_count==0
    assert all(o.data.uv_layers.get('FieldUnsignedDistance') is not None for o in fields)
    tapered=[o for o in fields if o.get('reveal_tip')]
    if frame==8126:
        assert len(tapered)==1
        mat=tapered[0].data.materials[0]
        assert sum(n.bl_idname=='ShaderNodeMapRange' for n in mat.node_tree.nodes)==2
        for node in mat.node_tree.nodes:
            if node.bl_idname=='ShaderNodeValToRGB':
                assert all(0.<=e.color[3]<=1. for e in node.color_ramp.elements)
    report['native_builds'].append({'frame':frame,'objects':p.stats['objects'],'triangles':p.stats['triangles'],'field_objects':len(fields),'image_backed_inputs':image_count,'tapered_fields':len(tapered)})
report['status']='NATIVE_GEOMETRY_AND_GUARD_BUILD_CHECKED_ACTUAL_RENDER_REQUIRED'
out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'native_builds':report['native_builds'],'status':report['status']}))
