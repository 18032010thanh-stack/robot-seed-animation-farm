"""Check risk-key art plus all60 native rig frames, including saved .blend."""
import argparse, json, sys, time
from pathlib import Path
HERE=Path(__file__).resolve().parent; GRAVITY=HERE.parents[1]
sys.path.insert(0,str(GRAVITY));sys.path.insert(0,str(GRAVITY/'legacy_contours'))
import bpy
from mathutils import Vector
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.character import build_actor,set_pose,_rise_targets
from volumetric.materials import make_materials
from volumetric.camera import make_camera,set_camera
from volumetric.illustration import bake_illustration,verify_native_animation

parser=argparse.ArgumentParser();parser.add_argument('--out',required=True,type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out.mkdir(parents=True,exist_ok=True)
started=time.monotonic();bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.fps=30
scene.frame_start=8058;scene.frame_end=8117
actor=build_actor(make_materials());rig=actor['rig'];camera=make_camera(scene)
for frame in range(8058,8118):
 scene.frame_set(frame)
 rig.location=(0,0,0);rig.rotation_mode='XYZ';rig.rotation_euler=(0,0,0);rig.scale=(1,1,1)
 for path in ('location','rotation_euler','scale'):rig.keyframe_insert(data_path=path,frame=frame)
 set_pose(actor,frame,'rise',keyframe=True);set_camera(camera,frame,'rise')
 for path in ('location','rotation_euler','scale'):camera.keyframe_insert(data_path=path,frame=frame)
 for path in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(data_path=path,frame=frame)
state=bake_illustration(scene,camera,actor,[8058,8087,8117])
verify_native_animation(state,scene)
receipt=state['receipt'];receipt['renders_performed']=0
scene.frame_set(8058);scene.camera=camera
path=args.out/'rise_hybrid_three_risk_keys_native.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene;rig=bpy.data.objects['GravityV1Rig']
checks=[]
for frame in range(8058,8118):
 scene.frame_set(frame);bpy.context.view_layer.update()
 root_error=max(abs(rig.matrix_world[r][c]-float(r==c)) for r in range(4) for c in range(4))
 head_error=(rig.matrix_world@rig.pose.bones['head'].head-Vector(_rise_targets(frame)['head'])).length
 visible=[o for o in scene.objects if o.get('gravity_hybrid_version') and not o.hide_render]
 assert root_error<1.e-6 and head_error<1.e-5,(frame,root_error,head_error)
 assert all(o.get('gravity_source_frame')==frame for o in visible),(frame,'foreign art state')
 assert bool(visible)==(frame in (8058,8087,8117)),(frame,'wrong risk-key visibility')
 checks.append({'frame':frame,'root_matrix_max_error':root_error,'world_head_error_m':head_error,'visible_art_objects':len(visible)})
receipt['saved_scene_native_checks']=checks
receipt['elapsed_seconds_including_full_rig_bake_and_reload']=time.monotonic()-started
receipt['status']='NATIVE_API_AND_SAVED_ANIMATION_PASS_ONLY_NOT_VISUAL_PASS'
(args.out/'risk_bake_native_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('HYBRID_BAKE_API_PROOF',json.dumps({k:v for k,v in receipt.items() if k not in ('frames','saved_scene_native_checks','native_animation_checks')}),flush=True)
