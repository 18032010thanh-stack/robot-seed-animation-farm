"""Bounded native M topology/material preflight; actual source poses only."""
import ast
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SNAP=ROOT/'outputs/source-snapshots/insert-r06l'
sys.path.insert(0,str(SNAP))
import bpy
from native_canvas import Canvas


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


G=module(ROOT/'qa/reproposals/closeup_r06l.py','audit_l_base')
H=module(ROOT/'qa/reproposals/closeup_r06m.py','audit_m')
gt=ast.parse((ROOT/'qa/reproposals/closeup_r06l.py').read_text())
ht=ast.parse((ROOT/'qa/reproposals/closeup_r06m.py').read_text())
gf={n.name:ast.dump(n,include_attributes=False) for n in gt.body if isinstance(n,ast.FunctionDef)}
hf={n.name:ast.dump(n,include_attributes=False) for n in ht.body if isinstance(n,ast.FunctionDef)}
preserved=['_surface_reflection','_round_head','_head_tonal_material','_feet',
           '_left_hand','_left_arm_path','_arm_planes','_reveal_lower_path','_reveal_material',
           '_underarm_opening','_split_wrist_reflections','_foreground_contact',
           '_background','_chest_path','_right_arm_details','_right_edge_shadow',
           '_right_arm_path','_right_body_path','_reveal_caps',
           '_chest_fill_outline','_chest','_right_opening_backdrop','_right_reveal_surface',
           '_source_aperture_curves','_late_opening_side_paths','_reveal_corner_marks',
           '_cap_gray_material','_late_reveal_profile','_trousers']
for name in preserved:assert gf[name]==hf[name],name
for name in ('CHEST','HEAD_CENTER_X_TRACK','HEAD_GRAY_BOTTOM_TRACK','HEAD_TONE_CIRCLE',
             'HEAD_TONE_COEFFICIENTS','LEFT_LEG','RIGHT_LEG','SEAT','ARM_L','ARM_R',
             'RIGHT_BONE','RIGHT_BONE_PRE_FLIP','CHALK_CIRCLES','CAP_GRAY_COEFFICIENTS'):
    assert getattr(G,name)==getattr(H,name),name


def flatten(p,q):
    c=p.c;c.new_path();c.move_to(*q[:2])
    for v in q[2:]:
        if v=='Z':c.close_path()
        elif len(v)==6:c.curve_to(*v)
        else:c.line_to(*v)
    result=c._paths[0]['points'][:];c.new_path()
    if len(result)>1 and result[0]==result[-1]:result.pop()
    return result


def crosses(points):
    cross=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    edges=list(zip(points,points[1:]+points[:1]));hits=[]
    for i,(a,b) in enumerate(edges):
        for j in range(i+2,len(edges)):
            if i==0 and j==len(edges)-1:continue
            c,d=edges[j]
            if cross(a,b,c)*cross(a,b,d)<-1e-7 and cross(c,d,a)*cross(c,d,b)<-1e-7:
                hits.append([i,j])
    return hits


bpy.ops.wm.read_factory_settings(use_empty=True)
p=Canvas((0,0,960,540),2,name='M_Path_Preflight')
paths=[]
for f in range(8118,8144):
    changed={'right_body':H._right_body_path(f),'right_arm':H._right_arm_path(f),
             'chest_fill_outline':H._chest_fill_outline(f)}
    if f<8128:changed['early_surface']=H._early_surface_base(f)
    else:
        q=H._reveal_lower_path(f);width,_,_=H._reveal_material(f)
        changed['late_dark_carrier']=H._reveal_boundary(q,H._reveal_roof(f,q),1.3,width*.35+.7)
        changed['late_light_support']=H._reveal_boundary(q,H._reveal_roof(f,q),width*.87+.5,width*.55+.7)
    if f>=8135:
        class Paths:
            def __init__(self):self.items=[]
            def path(self,q,*args):self.items.append(q)
        capture=Paths();H._late_opening_side_planes(capture,f)
        for i,q in enumerate(capture.items):changed['opening_side_'+str(i)]=q
    bottom=H._track(f,H.SEAT_BOTTOM_TRACK)
    if f<=8130:bone=H._mix_paths(H.RIGHT_BONE[0],H.RIGHT_BONE[1],(320-bottom)/27.)
    elif f<=8138:bone=H._mix_paths(H.RIGHT_BONE[1],H.RIGHT_BONE_PRE_FLIP,(293-bottom)/27.)
    else:bone=list(H.RIGHT_BONE[2])
    corrected=H._early_chalk_shaft(f,bone)
    assert corrected[:10]==bone[:10] and corrected[11:]==bone[11:]
    assert corrected[10][0::2]==bone[10][0::2] and corrected[10][-2:]==bone[10][-2:]
    if f>=8136:assert corrected==bone
    changed['right_chalk_closed']=corrected
    for key,q in changed.items():
        hits=crosses(flatten(p,q));paths.append({'frame':f,'path':key,'self_crossings':hits})
    old=H._path_at(f,H.RIGHT_LEG)
    assert H._right_body_path(f)[6:]==old[4:],'right lower geometry changed'
bad=[r for r in paths if r['self_crossings']]
builds=[]
for f in (8126,8137):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p=Canvas((0,0,960,540),2,name='M_Actual_Pose_Preflight')
    H.draw_closeup(p,f);stats=p.finalize()
    image_nodes=[n.bl_idname for m in bpy.data.materials if m.use_nodes
                 for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
    assert not image_nodes
    assert not any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)
    builds.append({'frame':f,**stats,'image_inputs':0,'image_nodes':0})
result={'status':'M_PREFLIGHT_REQUIRES_ACTUAL_GATES' if not bad else 'M_PREFLIGHT_HOLD_SELF_CROSSINGS',
        'candidate_sha256':hashlib.sha256((ROOT/'qa/reproposals/closeup_r06m.py').read_bytes()).hexdigest(),
        'preserved_functions':preserved,'unchanged_function_count':sum(gf[k]==hf.get(k) for k in gf),
        'changed_existing_functions':[k for k in gf if gf[k]!=hf.get(k)],
        'new_functions':[k for k in hf if k not in gf],
        'right_lower_geometry_preserved_all26':True,'path_checks':paths,
        'self_crossing_paths':bad,'actual_pose_native_builds':builds,'rendered':False}
target=ROOT/'qa/reproposals/closeup_r06m_geometry.json'
target.write_text(json.dumps(result,indent=2)+'\n')
print('M_PREFLIGHT',json.dumps({k:v for k,v in result.items() if k not in {'path_checks'}}))
