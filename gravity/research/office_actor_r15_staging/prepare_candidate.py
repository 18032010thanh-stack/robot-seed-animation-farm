"""Bounded coupled staging candidate; preserves the frozen R15 actor study.

It adds one depth relation in the window-pan shot and one corridor pole
prior. No source raster, per-frame anatomy, limb length or radius change.
The candidate still requires the independent C1 skin and image gates.
"""
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
BASE=ROOT/'research/office_actor_r15/preserved_01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'office_actors.py':'7a8bc19cf93a06f8aa5b58935b531847fe799e799b854db9b3bc1cecb07118f2',
          'office_grip_constraints_r15.py':'7ef421ee392989edad474e8366e43bc9339d7076f43944678bc30c3d48a19b61'}
for name,digest in expected.items():assert sha(BASE/name)==digest
s=(BASE/'office_actors.py').read_text()
def replace(text,old,new):
    assert text.count(old)==1,(old[:60],text.count(old))
    return text.replace(old,new)
s=replace(s,"VERSION='office_adult_pair_r15_open_jaw_candidate_3'", "VERSION='office_adult_pair_r15_coupled_stage_candidate_2'")
s=replace(s,"hero['pose_controls']=hero_controls", "hero['pose_controls']=hero_controls\n    hero['grip_pose_family']=family")
s=replace(s,"actor_scale=scale*hero_controls['illustration_scale']", """actor_scale=scale*hero_controls['illustration_scale']
            # Resolve the unsupported equal-camera-depth assumption for
            # the two actors with one shared window-pan shot relation (source cut F316). The
            # whole hero's projection stays unchanged before arm/contact IK.
            relative_depth=1.015 if 316<=frame<=325 else 1.
            origin=camera.matrix_world.translation
            target=origin+(target-origin)*relative_depth
            actor_scale*=relative_depth""")
(P/'office_actors.py').write_text(s)
h=(BASE/'office_grip_constraints_r15.py').read_text()
h=replace(h,"selected=min(feasible,key=lambda o:abs(o[0])) if feasible else max(options,key=lambda o:(o[2],-abs(o[0])))", """# F330 source elbow is a weak region (583,432)+/-6px. One
    # corridor pose prior supplies its plane; the source hand/palm region
    # is not relabelled as a wrist or forced into the arm IK.
    preferred=math.radians(32.) if hero.get('grip_pose_family')=='corridor' else 0.
    selected=min(feasible,key=lambda o:abs(o[0]-preferred)) if feasible else max(options,key=lambda o:(o[2],-abs(o[0]-preferred)))""")
h=replace(h,"'elbow_pole_swing_rad':angle", "'elbow_pole_swing_rad':angle,'elbow_pole_prior_rad':preferred")
(P/'office_grip_constraints_r15.py').write_text(h)
check=(BASE/'check_candidate_native.py').read_text()
check=check.replace('office_actor_r15_candidate.blend','office_actor_r15_staging_candidate.blend')
check=check.replace('Saved actual R14 cameras; joint R15 environment changes require a fresh integration check.',
                    'Frozen R15 C+D environment with its actual saved46 camera/light/effect states; coupled R15 actor candidate. C1 surface/attachments are not yet installed in this receipt.')
check=check.replace("'schema':'gravity.office-r15.isolated-actor-native.v1'", "'schema':'gravity.office-r15.coupled-staging-native.v1'")
check=check.replace("'NATIVE_DIAGNOSTICS_NOT_RENDERED_NOT_APPROVED'", "'COUPLED_STAGE_BEFORE_C1_NOT_RENDERED_NOT_APPROVED'")
(P/'check_candidate_native.py').write_text(check)
receipt={'status':'BOUNDED_SHARED_STAGE_CANDIDATE_NOT_ADOPTED','baseline_hashes':expected,
 'candidate_hashes':{n:sha(P/n) for n in ('office_actors.py','office_grip_constraints_r15.py','check_candidate_native.py')},
 'window_pan_316_325_whole_hero_camera_depth_scale':1.015,'corridor_pole_prior_degrees':32.,
 'unchanged':['All bind anatomy, radius charts and bone lengths','Drawing and hand/face family','Camera/source head tracks and production files'],
 'evidence':['research/office_actor_r15/elbow_orbit_study.json','research/office_actor_r15/relative_depth_study.json','research/office_contact_peer_r15/contact_semantics.json'],
 'limits':['Capsule feasibility is not actual C1 surface or source likeness approval.',
           'The depth relation changes real staging and must pass fresh actor/architecture rays.',
           'Lower-family sleeve/hand silhouette remains an actual-image question. No source-hidden joint is invented.'],
 'local_renders':0,'G1':False,'G2':False,'G3':False}
(P/'candidate_preparation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
