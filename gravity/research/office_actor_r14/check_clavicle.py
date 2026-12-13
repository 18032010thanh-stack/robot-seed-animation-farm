"""Evaluate analytic reach correction in actual saved R14 camera state."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;G=P.parents[1];WORK=G.parents[1]
sys.path.insert(0,str(G));import office_actors
bpy.ops.wm.open_mainfile(filepath=str(WORK/'office_research/office_joint_build_check_r14.blend'),use_scripts=False)
scene=bpy.context.scene;rig=bpy.data.objects['OFFICE HERO Rig'];main=bpy.data.objects['OFFICE PROTAGONIST Rig']
b=rig.data.bones
j={'pelvis':b['pelvis'].head_local.copy(),'chest':b['spine'].tail_local.copy(),'neck':b['neck'].head_local.copy(),'head':b['head'].head_local.copy()}
for s in ('L','R'):
    for key,name in [('shoulder','upper_arm'),('elbow','forearm'),('wrist','hand'),('hip','thigh'),('knee','shin'),('ankle','foot')]:j[key+'.'+s]=b[name+'.'+s].head_local.copy()
    j['toe.'+s]=b['foot.'+s].tail_local.copy()
a={'hero':True,'rig':rig,'joints':j,'rest_matrices':{x.name:x.matrix_local.copy() for x in b},'bone_lengths':{x.name:x.length for x in b},'grip_center_rest':j['wrist.L']+Vector((0,-.08,0))}
data=json.loads(office_actors.DATA.read_text());rows=[]
for f in range(309,355):
    scene.frame_set(f);family='corridor' if 326<=f<=335 else ('lower' if f>=346 else 'first');a['pose_controls']=data['r14_pose_design']['pose_families'][family]
    target=main.matrix_world@office_actors.NECK_GRIP_LOCAL
    metrics=office_actors._pose(a,target,f,keyframe=True)
    actual=rig.matrix_world@rig.pose.bones['hand.L'].matrix@b['hand.L'].matrix_local.inverted()@a['grip_center_rest']
    metrics.update(frame=f,grip_gap_m=(actual-target).length,hidden=f in data['hide_pair_frames']);rows.append(metrics)
visible=[r for r in rows if not r['hidden']]
out={'schema':'gravity.office.r14-analytic-clavicle.v1','render_calls':0,'G1':False,'G2':False,'source':'Saved R14 pre-depth camera/actor scene, exact46 poses; modify current native pose only',
     'rows':rows,'visible_max_grip_gap_m':max(r['grip_gap_m'] for r in visible),'visible_max_wrist_error_m':max(r['neck_grip_wrist_goal_error_m'] for r in visible),
     'visible_max_clavicle_length_error_m':max(r['clavicle_fixed_length_error_m'] for r in visible),
     'visible_corrected_frames':[r['frame'] for r in visible if r['clavicle_protraction_rad']>0],
     'max_protraction_deg':max(r['clavicle_protraction_rad'] for r in visible)*180/3.141592653589793}
(P/'clavicle_reach_receipt.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2));print('FRAME321 '+json.dumps(rows[12],indent=2))
assert out['visible_max_grip_gap_m']<1e-5 and out['visible_max_clavicle_length_error_m']<1e-6
