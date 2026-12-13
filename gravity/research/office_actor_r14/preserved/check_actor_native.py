"""Isolated R14 actor against saved R13 cameras, build/save/reload only."""
import bpy, sys, json, math, random, time
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;GRAVITY=P.parents[1];WORK=GRAVITY.parents[1]
sys.path.insert(0,str(GRAVITY))
import office_actors
start=time.perf_counter()
bpy.ops.wm.open_mainfile(filepath=str(WORK/'office_research/office_actor_build_check_r13.blend'),use_scripts=False)
scene=bpy.context.scene;scene.frame_set(309)
for obj in list(bpy.data.objects):
    if obj.name.startswith(('OFFICE HERO','OFFICE PROTAGONIST','OFFICE native impact star')):
        bpy.data.objects.remove(obj,do_unlink=True)
environment={'camera':scene.camera,'contract':{'source_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'}}
pair=office_actors.build(scene,environment)
metrics=office_actors.validate(pair);rows=[];expected={};objnames={};modes={}
for role in ('hero','protagonist'):
    a=pair[role];objnames[role]=a['rig'].name
    for obj in a['objects']:modes[obj.name]=obj.get('gravity_head_view')
for frame in range(309,355):
    scene.frame_set(frame)
    row=office_actors.set_frame(pair,frame,keyframe=True)
    expected[frame]={role:{b.name:[list(a['rig'].matrix_world@b.head),list(a['rig'].matrix_world@b.tail)] for b in a['rig'].pose.bones} for role,a in ((k,pair[k]) for k in ('hero','protagonist'))}
    rig=pair['hero']['rig'];camera=scene.camera
    def px(p):
        q=world_to_camera_view(scene,camera,p);return [q.x*1920,(1-q.y)*1080]
    row['hero_joint_projection']={b:px(rig.matrix_world@rig.pose.bones[b].head) for b in ('pelvis','thigh.L','thigh.R','shin.L','shin.R','foot.L','foot.R')}
    row['native_visibility']=office_actors.audit_scene_visibility(scene)
    row['head_mode_visible_counts']={mode:sum(not o.hide_render for o in pair['hero']['objects'] if o.get('gravity_head_view')==mode) for mode in ('side','rear')}
    rows.append(row)
scene.frame_set(316)
blend=WORK/'office_research/office_actor_r14_isolated.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False)
scene=bpy.context.scene;max_error=0;visibility=[]
order=list(range(309,355));random.Random(1893).shuffle(order)
for frame in order:
    scene.frame_set(frame)
    for role,name in objnames.items():
        rig=bpy.data.objects[name]
        for b in rig.pose.bones:
            old=expected[frame][role][b.name]
            max_error=max(max_error,(rig.matrix_world@b.head-Vector(old[0])).length,(rig.matrix_world@b.tail-Vector(old[1])).length)
    row=rows[frame-309];desired='rear' if 326<=frame<=335 else 'side'
    visibility.append(all(bpy.data.objects[name].hide_render==(row['source_occlusion_hidden'] or bool(mode and mode!=desired)) for name,mode in modes.items()))
metrics.update(scope='ACTOR_ISOLATION_R14_WITH_SAVED_R13_ENVIRONMENT',render_calls=0,visual_pass=False,
    elapsed_seconds=time.perf_counter()-start,frames=rows,saved_replay_max_bone_error_m=max_error,
    saved_replay_all_visibility_events_match=all(visibility),
    visible_max_grip_gap_m=max(r['native_grip_neck_gap_m'] for r in rows if not r['source_occlusion_hidden']),
    unexpected_visible_obstructions=sum(r['native_visibility']['unexpected_environment_blocked_count'] for r in rows),
    all_visible_ik_goal_errors={key:max(r['pose_residuals']['hero'][key] for r in rows if not r['source_occlusion_hidden']) for key in ('neck_grip_wrist_goal_error_m','hero_leg_L_goal_error_m','hero_leg_R_goal_error_m')})
(P/'actor_native_isolated_receipt.json').write_text(json.dumps(metrics,indent=2)+'\n')
print(json.dumps({k:v for k,v in metrics.items() if k!='frames'},indent=2))
print('KEY_POSES '+json.dumps([{k:r[k] for k in ('frame','hero_joint_projection','native_grip_neck_gap_m','head_mode_visible_counts')} for r in rows if r['frame'] in (311,316,330,346,350)],indent=2))
assert max_error<1e-5 and all(visibility)
