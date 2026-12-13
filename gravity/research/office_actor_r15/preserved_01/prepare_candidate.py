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
replace("VERSION='office_adult_pair_r14_1'","VERSION='office_adult_pair_r15_open_jaw_candidate_3'\nHERO_ARM_PROFILE=(.105,.108,.100,.080,.057,.055,.066,.052,.034)")
replace("(.145,.15,.135,.105,.082,.078,.092,.085,.066) if hero", "HERO_ARM_PROFILE if hero")
replace("'materials':materials,'objects':[],'outer':[],'head':None}", "'materials':materials,'objects':[],'outer':[],'head':None,'arm_radius_profile':HERO_ARM_PROFILE if hero else None}")
replace("[(.071,.063)]*2", "[(.039,.035)]*2")
replace("[(.062,.045),(.067,.044)]", "[(.025,.046),(.025,.060)]")
replace("""                z=center.z+(finger-1.5)*.023
                points=[]
                for step in range(7):
                    a=-.7+step*.32
                    points.append((center.x+.062*math.cos(a),center.y-.020-.062*math.sin(a),z))""", """                # Open lower-jaw support: fixed MCP chart, four separated
                # digits, and the original three equal phalanx chord lengths.
                # This is one bind family, not geometry redrawn per frame.
                spread=(finger-1.5)*.032
                jaw_radius=.27;link=2*.062*math.sin(.32)
                step_angle=2*math.asin(link/(2*jaw_radius))
                root_x=.012+jaw_radius-math.sqrt(jaw_radius*jaw_radius-spread*spread)
                points=[]
                for step in range(7):
                    angle=step*.5*step_angle
                    points.append((center.x+root_x+jaw_radius*(1-math.cos(angle)),
                                   center.y-jaw_radius*math.sin(angle),center.z+spread))""")
replace("wrist_goal=local_grip-(actor['grip_center_rest']-j['wrist.L'])", "delta=actor['jaw_contact']['delta_rotation']\n        wrist_goal=local_grip-delta@(actor['grip_center_rest']-j['wrist.L'])")
replace("hand_rest=actor['rest_matrices']['hand.L'];hand_pose=hand_rest.copy();hand_pose.translation=solved", "hand_rest=actor['rest_matrices']['hand.L']\n        hand_pose=Matrix.Translation(solved)@(delta@hand_rest.to_3x3()).to_4x4()")
replace("""elbow,solved,error=_solve_two(shoulder,wrist_goal,
            actor['bone_lengths']['upper_arm.L'],actor['bone_lengths']['forearm.L'],shoulder+Vector((-.25,-.55,-.25)))""", """elbow,solved,error=jaw_contact.arm(actor,shoulder,wrist_goal,shoulder+Vector((-.25,-.55,-.25)))
        residuals.update(actor['arm_clearance_diagnostic'])""")
replace("    for name in actor['pose_targets']:\n        if name.startswith(('finger','thumb')):", "    if actor['hero']:\n        residuals.update(jaw_contact.thumb(actor,_set_bone))\n    for name in actor['pose_targets']:\n        if name.startswith(('finger','thumb')) and not (actor['hero'] and name.startswith('thumb.L.')):")
replace("grip=protagonist['rig'].matrix_world@NECK_GRIP_LOCAL", "grip=jaw_contact.prepare(hero,protagonist)")
replace("'neck_grip_local_surface_target':list(NECK_GRIP_LOCAL)","'neck_grip_local_surface_target':hero['jaw_contact']['body_target']")
replace("math.radians(43)","math.radians(53)")
replace("(head,.006 if hero else .014)","(head,.006 if hero else .024)")
replace("actor['objects'].append(_curve(actor['name']+' single crown curl',points,m['ink'],col,radius=.016,parent=head))", """# V1's calm left curl is one fixed 3D crown plane. Its handedness
        # and rest orientation survive the source head turns without a billboard.
        curl_frame=Matrix.Rotation(math.radians(45),3,'Z')
        points=[tuple(curl_frame@Vector((-p[0],p[1],.30+1.10*(p[2]-.30)))) for p in points]
        actor['objects'].append(_curve(actor['name']+' single crown curl',points,m['ink'],col,radius=.016,parent=head))""")
replace("pupil=[(cx-.022,.035),(cx+.024,.035),(cx+.020,.013),(cx+.010,-.002),(cx-.002,-.007),(cx-.014,.001),(cx-.020,.015)]", "pupil=[(cx+.031*math.cos(i*2*math.pi/24),-.024+.036*math.sin(i*2*math.pi/24)) for i in range(24)]")
replace("[(cx-.025,.038),(cx,.037),(cx+.026,.038)],m['ink'],.006", "[(cx-.033,.012),(cx,.011),(cx+.034,.012)],m['ink'],.008")
replace("[(cx-.029,.082),(cx-.002,.086),(cx+.029,.084)],m['ink'],.007", "[(cx-.040,.082),(cx-.002,.086),(cx+.040,.084)],m['ink'],.012")
replace("[(-.022,-.092),(.004,-.095),(.025,-.093)],m['ink'],.006", "[(-.030,-.137),(.004,-.140),(.030,-.138)],m['ink'],.009")
(P/'office_actors.py').write_text(s)
(P/'candidate_preparation.json').write_text(json.dumps({'baseline_path':'gravity/office_actors.py','baseline_sha256':base,'candidate_sha256':hashlib.sha256(s.encode()).hexdigest(),'runtime_changed':False,'render_calls':0},indent=2)+'\n')
print('PREPARED isolated actor candidate',hashlib.sha256(s.encode()).hexdigest())
