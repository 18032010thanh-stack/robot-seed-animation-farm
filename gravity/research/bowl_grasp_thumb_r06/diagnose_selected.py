"""One read-only native classification of the selected repaired-cage pose."""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
import bpy
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'thumb_port_r06'))
import geometry_checks as check
from thumb_port import repair_existing_thumb
data=json.loads((ROOT.parent/'bowl_grasp_r06/anatomy.json').read_text())
pose=json.loads((ROOT/'front_hold_pose.json').read_text())
receipt=json.loads((ROOT/'front_hold_receipt.json').read_text())
assert receipt['schema']=='gravity-bowl-local-front-hold-native/3'
bpy.ops.wm.open_mainfile(filepath=data['native_path'])
keep={'GravityV1Rig','GravityArmHand.L','GravityArmHand.R','GravityGoldBowlRoot','GravityGoldBowlClosedShell'}
for ob in list(bpy.data.objects):
    if ob.name not in keep:bpy.data.objects.remove(ob,do_unlink=True)
scene=next(s for s in bpy.data.scenes if 'GravityArmHand.L' in s.objects)
if bpy.context.window:bpy.context.window.scene=scene
rig=bpy.data.objects['GravityV1Rig'];rig.animation_data_clear();rig.matrix_world=Matrix.Identity(4);rig.data.pose_position='POSE';check.rig=rig
root=bpy.data.objects['GravityGoldBowlRoot'];root.animation_data_clear();root.matrix_world=Matrix.Identity(4)
hands={s:bpy.data.objects['GravityArmHand.'+s.upper()] for s in ['l','r']}
for s,ob in hands.items():
    ob.animation_data_clear();ob.hide_viewport=False;ob.hide_set(False)
    repair_existing_thumb(ob,rig,data['hands'][s]['basis'])
names=pose['bone_names'];indices={n:i for i,n in enumerate(names)};mats=np.array(pose['bone_matrices_bowl_local'])
for i,n in enumerate(names):
    rest=rig.data.bones[n];parent=rest.parent.name if rest.parent else None
    kw={'parent_matrix':Matrix(mats[indices[parent]].tolist()),'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {}
    rig.pose.bones[n].matrix_basis=rest.convert_local_to_pose(Matrix(mats[i].tolist()),rest.matrix_local,invert=True,**kw)
bpy.context.view_layer.update();bowl=check.geometry(bpy.data.objects['GravityGoldBowlClosedShell'])
coords=np.array([list(v) for v in bowl['v']]);lo,hi=coords.min(0),coords.max(0);out={}
for s,ob in hands.items():
    g=check.geometry(ob);regions=collections.Counter();examples=[];gaps=[];disagreements=0
    for i,p in enumerate(g['v']):
        q,n,face,d=bowl['tree'].find_nearest(p);v=np.array(p)
        votes=[False,False,False] if np.any(v<lo) or np.any(v>hi) else check.inside(bowl['tree'],p)
        inside=sum(votes)>=2;signed=-d if inside else d;gaps.append(signed)
        if len(set(votes))>1:disagreements+=1
        if signed<-.0005:
            reg=check.region(g['g'][i]);regions[reg]+=1
            examples.append({'vertex':i,'region':reg,'signed_gap_m':signed,'position':list(p),'nearest_face':face,'ray_votes':votes})
    examples.sort(key=lambda x:x['signed_gap_m'])
    out[s]={'inside_count':sum(regions.values()),'inside_regions':dict(regions),
        'minimum_true_shell_gap_m':min(gaps),'parity_vote_disagreements':disagreements,
        'deepest_inside_examples':examples[:8],'self_crossings':check.crossings(g)}

parameter_names=['wrist_x','wrist_y','wrist_z','wrist_rotation_x','wrist_rotation_y','wrist_rotation_z']
parameter_names += [f'finger{digit}_{joint}' for digit in range(1,5) for joint in ['MCP','PIP','DIP']]
parameter_names += ['finger_fan','thumb_opposition','thumb_abduction','thumb_base_flex','thumb_MCP','thumb_IP']
values=np.array(pose['parameters']);lower=np.array(receipt['parameter_lower_bounds']);upper=np.array(receipt['parameter_upper_bounds'])
bound=[]
for i,value in enumerate(values):
    span=upper[i]-lower[i]
    if min(value-lower[i],upper[i]-value)<.01*span:
        bound.append({'side':'l' if i<24 else 'r','parameter':parameter_names[i%24],
            'value':float(value),'lower':float(lower[i]),'upper':float(upper[i]),
            'fraction_to_lower':float((value-lower[i])/span),'fraction_to_upper':float((upper[i]-value)/span)})
report={'schema':'gravity-repaired-thumb-grasp-region-diagnosis/1','status':'SELECTED_POSE_READ_ONLY_DIAGNOSIS',
    'native_geometry_evaluations':1,'optimization_trials_added':0,'local_render':False,
    'native_pose_max_matrix_error':max(float(np.max(abs(np.array(rig.pose.bones[n].matrix)-mats[i]))) for i,n in enumerate(names)),
    'sides':out,'parameters_within_one_percent_of_bounds':bound,
    'selected_pose_sha256':hashlib.sha256((ROOT/'front_hold_pose.json').read_bytes()).hexdigest(),
    'interpretation_limits':['Dominant skin-weight regions classify crossings; they do not claim directly observed source thumb-pad identities.',
        'Arm support shoulder/pole values remain virtual, not a recovered scene body pose.',
        'No new parameter trial. Native rest gate does not guarantee that a posed tube stays clear.',
        'A rejected result cannot demonstrate source-camera, head-sphere or limb-length impossibility.']}
(ROOT/'selected_region_diagnosis.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'inside':{s:d['inside_regions'] for s,d in out.items()},
    'self_crossings':{s:d['self_crossings']['region_pairs'] for s,d in out.items()},'near_bounds':bound},indent=2))
