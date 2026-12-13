"""Bounded native N9 topology/material preflight; actual source poses only."""
import ast
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SNAP=ROOT/'outputs/source-snapshots/insert-r06n7'
sys.path.insert(0,str(SNAP))
import bpy
from native_canvas import Canvas


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


G=module(ROOT/'qa/reproposals/closeup_r06n7.py','audit_n_base')
H=module(ROOT/'qa/reproposals/closeup_r06n9.py','audit_n')
gt=ast.parse((ROOT/'qa/reproposals/closeup_r06n7.py').read_text())
ht=ast.parse((ROOT/'qa/reproposals/closeup_r06n9.py').read_text())
gf={n.name:ast.dump(n,include_attributes=False) for n in gt.body if isinstance(n,ast.FunctionDef)}
hf={n.name:ast.dump(n,include_attributes=False) for n in ht.body if isinstance(n,ast.FunctionDef)}
preserved=['_surface_reflection','_round_head','_head_tonal_material','_feet',
           '_left_hand','_left_arm_path','_arm_planes','_reveal_lower_path','_reveal_material',
           '_underarm_opening','_split_wrist_reflections','_foreground_contact',
           '_background','_chest_path','_right_arm_details','_right_edge_shadow',
           '_right_arm_path','_right_body_path','_reveal_caps',
           '_chest_fill_outline','_chest','_right_opening_backdrop','_right_reveal_surface',
           '_source_aperture_curves','_late_opening_side_paths','_reveal_corner_marks',
           '_cap_gray_material','_late_reveal_profile','_early_chalk_shaft','_chalk','_right_body_folds','_trousers','_upper_crop','_seat_path_n','_left_arm_path_n','_n_arm_planes','_underarm_paths_n','_underarm_opening_n','_n4_late_hand_paths','_n5_late_hand_paths','_n5_palm_material','_n6_late_hand_paths','_n6_dark_band_material','_thumb_light_receiver_n3']
for name in preserved:assert gf[name]==hf[name],name
for name in ('CHEST','HEAD_CENTER_X_TRACK','HEAD_GRAY_BOTTOM_TRACK','HEAD_TONE_CIRCLE',
             'HEAD_TONE_COEFFICIENTS','LEFT_LEG','RIGHT_LEG','SEAT','ARM_L','ARM_R',
             'RIGHT_BONE','RIGHT_BONE_PRE_FLIP','CHALK_CIRCLES','CAP_GRAY_COEFFICIENTS','N_HAND_FACES','N_HAND_CARRIER','N_ARM_KEYS'):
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
p=Canvas((0,0,960,540),2,name='N9_Path_Preflight')
paths=[]
for f in range(8118,8144):
    changed={'seat_connection':H._seat_path_n(f)}
    if f>=8124:
        changed['left_arm_n']=H._left_arm_path_n(f)
        carrier,faces=H._n_hand_paths(f);changed['hand_carrier_n']=carrier
        for i,q in enumerate(faces):changed['finger_or_palm_'+str(i)]=q
    if 8124<=f<=8126:changed['exposed_thumb_field_receiver']=H._thumb_light_receiver_n3(f)
    if 8124<f<8130:
        outer,inner=H._n9_joint_domains(f)
        changed['explicit_near_wrist_dark_domain']=outer
        changed['explicit_near_wrist_gray_domain']=inner
        changed['near_lower_plane_domain']=H._n9_lower_plane_domain(f)
    if f>=8133:
        carrier,hole,rim=H._underarm_paths_n(f)
        changed['underarm_carrier_n']=carrier;changed['underarm_blue_hole_n']=hole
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
for f in range(8118,8144):
    assert G._left_arm_path_n(f)==H._left_arm_path_n(f),'wrist changed'
    if f>=8124:
        ga,gfcs=G._n_hand_paths(f);ha,hfcs=H._n_hand_paths(f)
        assert ga==ha,('preserved carrier changed',f)
        if f<=8130 or f==8143:assert gfcs[4]==hfcs[4],('early palm changed',f)
        elif f>8130:
            old=gfcs[4][3:-2];new=hfcs[4][3:len(gfcs[4])-2]
            assert max(abs(a-b) for x,y in zip(old,new) for a,b in zip(x,y))<1.e-8,('protected late lower/right palm changed',f)
        if f<=8124 or f==8130 or f==8143:
            def numeric(q):return [float(v) for el in q if el!='Z' for v in (el if isinstance(el,tuple) else [el])]
            assert all(max(abs(a-b) for a,b in zip(numeric(x),numeric(y)))<1.e-8 for x,y in zip(gfcs,hfcs)),('endpoint changed',f)
bad=[r for r in paths if r['self_crossings']]
builds=[]
for f in (8126,8137):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p=Canvas((0,0,960,540),2,name='N9_Actual_Pose_Preflight')
    H.draw_closeup(p,f);stats=p.finalize()
    image_nodes=[n.bl_idname for m in bpy.data.materials if m.use_nodes
                 for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
    assert not image_nodes
    assert not any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)
    overlap=[];field_vertices=0
    if 8124<f<8130:
        transform=H._n9_joint_transform(f);origin=transform(0,0);px=transform(1,0);py=transform(0,1)
        ex=(px[0]-origin[0],px[1]-origin[1]);ey=(py[0]-origin[0],py[1]-origin[1]);den=ex[0]*ey[1]-ex[1]*ey[0]
        for obj in p.collection.all_objects:
            if obj.get('n9_role')!='preserved_whole_forearm_field':continue
            for v in obj.data.vertices:
                x,y=v.co.x-origin[0],-v.co.y-origin[1]
                u=(x*ey[1]-y*ey[0])/den;vlocal=(ex[0]*y-ex[1]*x)/den;field_vertices+=1
                if u<215-1e-6 and vlocal>124+1e-6:overlap.append([u,vlocal])
        assert not overlap,'Unclipped field support enters the explicit near joint'
    builds.append({'frame':f,**stats,'image_inputs':0,'image_nodes':0,'whole_forearm_field_vertices':field_vertices,'field_vertices_inside_new_joint':len(overlap)})
result={'status':'N9_PREFLIGHT_REQUIRES_ACTUAL_GATES' if not bad else 'N9_PREFLIGHT_HOLD_SELF_CROSSINGS',
        'candidate_sha256':hashlib.sha256((ROOT/'qa/reproposals/closeup_r06n9.py').read_bytes()).hexdigest(),
        'preserved_functions':preserved,'unchanged_function_count':sum(gf[k]==hf.get(k) for k in gf),
        'changed_existing_functions':[k for k in gf if gf[k]!=hf.get(k)],
        'new_functions':[k for k in hf if k not in gf],
        'right_lower_geometry_preserved_all26':True,'path_checks':paths,
        'self_crossing_paths':bad,'actual_pose_native_builds':builds,'rendered':False,'scope':'N9 elongated gray strips behind explicit near-wrist inner-gray/dark domains; original far/upper forearm producer retained. Early palm and late lower/right palm, N7 tones/Cguard/carrier/late wrist/darkband/chalk/cap/feet/SEAT fixed.'}
target=ROOT/'qa/reproposals/closeup_r06n9_geometry.json'
target.write_text(json.dumps(result,indent=2)+'\n')
print('N9_PREFLIGHT',json.dumps({k:v for k,v in result.items() if k not in {'path_checks'}}))
