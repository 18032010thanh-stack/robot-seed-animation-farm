"""Source-bounded G preflight; native geometry only, never renders."""
from pathlib import Path
import sys, ast, importlib.util, hashlib, json, math
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import bpy
from native_canvas import Canvas,VectorContext,_triangles,_inside

def load(letter):
    p=ROOT/f'qa/reproposals/closeup_r06{letter}.py'
    spec=importlib.util.spec_from_file_location('insert_'+letter,p)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def funcs(letter):
    text=(ROOT/f'qa/reproposals/closeup_r06{letter}.py').read_text()
    return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body
            if isinstance(n,ast.FunctionDef)}

def points(p,q):
    c=VectorContext(p);c.move_to(*q[:2])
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
            if cross(a,b,c)*cross(a,b,d)<-1.e-10 and cross(c,d,a)*cross(c,d,b)<-1.e-10:
                out.append([i,j])
    return out

F,G=load('f'),load('g');ff,gg=funcs('f'),funcs('g')
changed=[n for n in ff if ff[n]!=gg[n]]
assert set(changed)=={'_right_reveal_surface','_round_head'},changed
assert ff['_surface_reflection']==gg['_surface_reflection']
assert F.HEAD_CENTER_X_TRACK==G.HEAD_CENTER_X_TRACK
assert F.HEAD_GRAY_BOTTOM_TRACK==G.HEAD_GRAY_BOTTOM_TRACK
for old,new in zip(F.CHEST,G.CHEST):
    assert old[:9]==new[:9] and old[11:]==new[11:]

report={'status':'G_NATIVE_GEOMETRY_PREFLIGHT_NOT_RENDERED',
        'candidate_sha256':hashlib.sha256((ROOT/'qa/reproposals/closeup_r06g.py').read_bytes()).hexdigest(),
        'changed_existing_functions':changed,
        'preserved_existing_functions':len(ff)-len(changed),
        'F_head_tracks_exact':True,'C_guard_exact':True,
        'front_cloth_measured_silhouette_prefix_exact':True,
        'geometry':[],'outer_head_mesh_identity':[], 'native_builds':[]}
for frame in range(8118,8144):
    bpy.ops.wm.read_factory_settings(use_empty=True);p=Canvas(name=f'G_geom_{frame}')
    q=G._chest_path(frame,G.CHEST);v=points(p,q)
    assert not crossings(v),(frame,'chest')
    _triangles(v)
    row={'frame':frame,'chest_self_crossings':0}
    # The previously exposed return is now outside the late source crop.
    if frame>=8135:
        closure=[q[8][-2],q[8][-1],*q[9:12]]
        max_y=max(y for x,y in points(p,closure))
        row['late_return_max_y']=max_y
        assert max_y<(1. if frame==8135 else 0.),(frame,max_y)
    if frame<8128:
        base=G._early_surface_base(frame);b=points(p,base)
        assert not crossings(b),(frame,'slanted surface')
        _triangles(b);G._early_slanted_surface(p,frame)
        row['early_surface_self_crossings']=0
    report['geometry'].append(row)

for frame in (8118,8126,8130,8137):
    strokes=[]
    for module in (F,G):
        bpy.ops.wm.read_factory_settings(use_empty=True);p=Canvas(name=f'Head_{frame}')
        module._round_head(p,frame)
        stroke=max((o for o in p.collection.all_objects if o.name.startswith('stroke_')),
                   key=lambda o:o.get('canvas_order'))
        strokes.append([(v.co.x,v.co.y,v.co.z) for v in stroke.data.vertices])
    assert strokes[0]==strokes[1],frame
    report['outer_head_mesh_identity'].append({'frame':frame,'F_G_vertices_exact':True})

for frame in (8118,8126,8130,8137):
    bpy.ops.wm.read_factory_settings(use_empty=True);p=Canvas(name=f'G_actual_{frame}')
    G.draw_closeup(p,frame)
    assert not any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)
    assert not any(n.bl_idname=='ShaderNodeTexImage' for m in bpy.data.materials
                   if m.use_nodes for n in m.node_tree.nodes)
    tones=[o for o in bpy.data.objects if o.get('head_tone')]
    assert {o['head_tone_zone'] for o in tones}=={'cool','light'}
    report['native_builds'].append({'frame':frame,'objects':p.stats['objects'],
        'triangles':p.stats['triangles'],'analytic_head_surfaces':len(tones),
        'image_backed_inputs':0})

report['limits']=['No actual render or graphics PASS. Numeric/color fits do not replace side-by-side review.',
    'Source facet emergence/intermediate tones and early L material still require actual motion QA.']
out=ROOT/'qa/reproposals/closeup_r06g_geometry.json'
out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','candidate_sha256',
    'changed_existing_functions','preserved_existing_functions','native_builds')}))
