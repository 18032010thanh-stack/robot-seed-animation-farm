"""Build and save native R14, then verify all46 frames without live setters.
No render calls or reference image inputs. This establishes structural gates
only; actual GitHub canaries and motion review remain necessary.
"""
import sys,json,time,math,random,hashlib
from pathlib import Path
P=Path('/workspace/scratch/0caf86e1af75')
ROOT=P/'gravity_repo/gravity';sys.path.insert(0,str(ROOT))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(ROOT/"research/office_r15/runtime_candidate"))
import illustrated_office_candidate as illustrated_office
import office_actors
start=time.perf_counter()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
env=illustrated_office.build(scene,309);pair=office_actors.build(scene,env)
metrics=office_actors.validate(pair);frames=[];expected={};environment_expected={}
names={k:{'rig':pair[k]['rig'].name,'head':pair[k]['head'].name,'objects':{o.name:o.get('gravity_head_view') for o in pair[k]['objects']}} for k in ('protagonist','hero')}
grip_rest=pair['hero']['grip_center_rest'].copy();grip_target=office_actors.NECK_GRIP_LOCAL.copy()
def environment_signature():
    camera=scene.camera
    result={'camera':[list(camera.location),list(camera.rotation_euler),camera.data.lens], 'shape_keys':{}, 'effect_visibility':{}, 'animated_material_outputs':{}}
    for obj in scene.objects:
        if obj.type=='MESH' and obj.data.shape_keys:
            result['shape_keys'][obj.name]={q.name:round(q.value,8) for q in obj.data.shape_keys.key_blocks}
        if obj.name.startswith('OFFICE ') and (obj.get('gravity_expected_foreground_fx') or 'native radial collision insert' in obj.name or 'source entry trails' in obj.name):
            result['effect_visibility'][obj.name]=bool(obj.hide_render)
    for mat in bpy.data.materials:
        if mat.name.startswith('OFFICE ') and mat.use_nodes:
            vals={}
            for node in mat.node_tree.nodes:
                for i,socket in enumerate(node.outputs):
                    if hasattr(socket,'default_value'):
                        value=socket.default_value
                        try:value=[round(float(v),8) for v in value]
                        except TypeError:
                            if isinstance(value,(int,float)):value=round(float(value),8)
                            else:continue
                        vals[node.name+':'+str(i)]=value
            result['animated_material_outputs'][mat.name]=vals
    return hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()
for frame in range(309,355):
    illustrated_office.set_frame(env,frame,keyframe=True)
    state=office_actors.set_frame(pair,frame,keyframe=True)
    rows=dict(state)
    rows['head_center_error_px']=math.dist(state['protagonist_head_native_center_px'][:2],state['protagonist_head_source_px'][:2])
    rows['hero_center_error_px']=math.dist(state['hero_head_native_center_px'][:2],state['hero_head_source_px'])
    frames.append(rows)
    expected[frame]={role:{b.name:[list(actor['rig'].matrix_world@b.head),list(actor['rig'].matrix_world@b.tail)] for b in actor['rig'].pose.bones} for role,actor in ((k,pair[k]) for k in names)}
    environment_expected[frame]=environment_signature()
for action in bpy.data.actions:
    for curve in action.fcurves:
        for point in curve.keyframe_points:point.interpolation='CONSTANT' if curve.data_path in ('hide_render','hide_viewport') else 'LINEAR'
# Match the production driver's explicit finalization before recording
# environment expectations: sparse native morph Actions are authored at
# onset/late and have not yet been switched from Blender's default Bezier.
# Bone expectations above stay tied to the runtime setter at every frame.
pre_finalization_signatures=dict(environment_expected)
for frame in range(309,355):
    scene.frame_set(frame);environment_expected[frame]=environment_signature()
metrics['environment_expectation_phase']='Baked scene after production-matched LINEAR/CONSTANT interpolation finalization, before save'
metrics['expected_interpolation_finalization_changed_frames']=[f for f in range(309,355) if environment_expected[f]!=pre_finalization_signatures[f]]
metrics.update(native_runtime=bpy.app.version_string,local_render_calls=0,visual_pass=False,source_reference_sha256=illustrated_office.REFERENCE_SHA256,
    environment_structure=illustrated_office.validate(env),environment_source_sha256=illustrated_office.source_id(),driver_source_sha256=None,isolated_environment_candidate=True,actor_version="production_R14_for_environment_regression_only",
    build_and_evaluate_seconds=time.perf_counter()-start,frame_evidence=frames,
    maximum_head_center_error_px=max(r['head_center_error_px'] for r in frames),maximum_hero_head_center_error_px=max(r['hero_center_error_px'] for r in frames),
    visible_maximum_grip_gap_m=max(r['native_grip_neck_gap_m'] for r in frames if not r['source_occlusion_hidden']))
blend=P/'office_research/office_r15_environment_with_r14_actor.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
sha_before=hashlib.sha256(blend.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False)
scene=bpy.context.scene;camera=scene.camera
pr=bpy.data.objects[names['protagonist']['rig']];hr=bpy.data.objects[names['hero']['rig']]
ph=bpy.data.objects[names['protagonist']['head']];hh=bpy.data.objects[names['hero']['head']]
def px(obj):
    v=world_to_camera_view(scene,camera,obj.matrix_world.translation);return [v.x*1920,(1-v.y)*1080]
def bone_error(frame):
    error=0.
    for role in names:
        rig=bpy.data.objects[names[role]['rig']]
        for b in rig.pose.bones:
            old=expected[frame][role][b.name]
            error=max(error,(rig.matrix_world@b.head-Vector(old[0])).length,(rig.matrix_world@b.tail-Vector(old[1])).length)
    return error
reload_rows=[];visibility_rows=[]
for frame in range(309,355):
    scene.frame_set(frame)
    visibility_rows.append(office_actors.audit_scene_visibility(scene))
    row=frames[frame-309];actual_grip=hr.matrix_world@hr.pose.bones['hand.L'].matrix@hr.data.bones['hand.L'].matrix_local.inverted()@grip_rest
    desired='rear' if 326<=frame<=335 else 'side'
    vis=all(bpy.data.objects[n].hide_render==(row['source_occlusion_hidden'] or bool(mode and mode!=desired)) for role in names for n,mode in names[role]['objects'].items())
    reload_rows.append({'frame':frame,'head_error_px':math.dist(px(ph),row['protagonist_head_source_px'][:2]),'hero_head_error_px':math.dist(px(hh),row['hero_head_source_px']),
        'bone_world_replay_error_m':bone_error(frame),'native_grip_neck_gap_m':(actual_grip-pr.matrix_world@grip_target).length,
        'visibility_matches_source':vis,'hidden':row['source_occlusion_hidden'],'environment_animation_signature_matches':environment_signature()==environment_expected[frame]})
order=list(range(309,355));random.Random(1893).shuffle(order);shuffle_error=0.;shuffle_environment=[]
for frame in order:
    scene.frame_set(frame);shuffle_error=max(shuffle_error,bone_error(frame));shuffle_environment.append(environment_signature()==environment_expected[frame])
metrics['saved_blend_frame_set_only']={'frame_count':46,'row_evidence':reload_rows,'max_head_error_px':max(r['head_error_px'] for r in reload_rows),
 'max_hero_head_error_px':max(r['hero_head_error_px'] for r in reload_rows),'max_bone_world_replay_error_m':max(r['bone_world_replay_error_m'] for r in reload_rows),
 'max_visible_grip_gap_m':max(r['native_grip_neck_gap_m'] for r in reload_rows if not r['hidden']),
 'all_visibility_events_match':all(r['visibility_matches_source'] for r in reload_rows),'shuffle_replay_max_bone_error_m':shuffle_error,
 'all_environment_animation_signatures_match':all(r['environment_animation_signature_matches'] for r in reload_rows),
 'all_shuffled_environment_animation_signatures_match':all(shuffle_environment),
 'method':'Saved .blend reopened with scripts disabled; only scene.frame_set for46 sequential and46 deterministic shuffled frames. Side/rear chart visibility is evaluated separately.'}
metrics['saved_native_visibility']={'all46frames':True,'unexpected_obstructions':sum(r['unexpected_environment_blocked_count'] for r in visibility_rows),'visible_sample_count':sum(r['visible_sample_count'] for r in visibility_rows),'rows':visibility_rows,
 'method':'Saved evaluated geometry rays for head extents, halo, chest/pelvis, arms and feet. Real environment occlusion retained; expected foreground FX reported separately.'}
metrics['saved_scene_sha256_before']=sha_before;metrics['saved_scene_sha256_after']=hashlib.sha256(blend.read_bytes()).hexdigest()
metrics['total_elapsed_seconds']=time.perf_counter()-start
path=P/'office_research/office_r15_environment_native_receipt.json';path.write_text(json.dumps(metrics,indent=2)+'\n')
print('ISOLATED_ENV_R15 '+json.dumps({k:v for k,v in metrics.items() if k not in ('frame_evidence','saved_blend_frame_set_only','saved_native_visibility','environment_structure')}))
print('SAVED_VISIBILITY '+json.dumps({k:v for k,v in metrics['saved_native_visibility'].items() if k!='rows'}))
print('SAVED_REPLAY '+json.dumps({k:v for k,v in metrics['saved_blend_frame_set_only'].items() if k!='row_evidence'}))
blocked=[r for fr in visibility_rows for r in fr['samples'] if r['environment_obstruction_before_target'] and r['onscreen'] and not r['actor_hidden']]
print('BLOCKED '+json.dumps(blocked))
