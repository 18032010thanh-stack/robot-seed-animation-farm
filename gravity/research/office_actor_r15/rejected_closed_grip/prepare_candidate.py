"""Prepare isolated candidate from exact preserved V1 R14 actor runtime."""
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
source=ROOT/'office_actors.py';s=source.read_text();base=hashlib.sha256(source.read_bytes()).hexdigest()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:80],s.count(old))
 s=s.replace(old,new)
replace("ROOT=Path(__file__).resolve().parent", "ROOT=Path(__file__).resolve().parents[2]\nimport office_grip_constraints_r15 as jaw_contact")
replace("VERSION='office_adult_pair_r14_1'","VERSION='office_adult_pair_r15_contact_candidate_1'")
replace("wrist_goal=local_grip-(actor['grip_center_rest']-j['wrist.L'])", "delta=actor['jaw_contact']['delta_rotation']\n        wrist_goal=local_grip-delta@(actor['grip_center_rest']-j['wrist.L'])")
replace("hand_rest=actor['rest_matrices']['hand.L'];hand_pose=hand_rest.copy();hand_pose.translation=solved", "hand_rest=actor['rest_matrices']['hand.L']\n        hand_pose=Matrix.Translation(solved)@(delta@hand_rest.to_3x3()).to_4x4()")
replace("    for name in actor['pose_targets']:\n        if name.startswith(('finger','thumb')):", "    if actor['hero']:\n        residuals.update(jaw_contact.thumb(actor,_set_bone))\n    for name in actor['pose_targets']:\n        if name.startswith(('finger','thumb')) and not (actor['hero'] and name.startswith('thumb.L.')):")
replace("grip=protagonist['rig'].matrix_world@NECK_GRIP_LOCAL", "grip=jaw_contact.prepare(hero,protagonist)")
replace("'neck_grip_local_surface_target':list(NECK_GRIP_LOCAL)","'neck_grip_local_surface_target':hero['jaw_contact']['body_target']")
(P/'office_actors.py').write_text(s)
(P/'candidate_preparation.json').write_text(json.dumps({'baseline_path':'gravity/office_actors.py','baseline_sha256':base,'candidate_sha256':hashlib.sha256(s.encode()).hexdigest(),'runtime_changed':False,'render_calls':0},indent=2)+'\n')
print('PREPARED isolated actor candidate',hashlib.sha256(s.encode()).hexdigest())
