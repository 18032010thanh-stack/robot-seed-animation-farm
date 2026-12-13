"""Native build/save/reload proof for the optional full-parent FX patch."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from volumetric.materials import make_materials
from volumetric.camera import make_camera,set_camera
from volumetric.props import build_bowl,set_bowl_pose
from research.cup_grasp_r10c.depth_model import vessel_state
from research.cup_grasp_r10c import cup_fx_candidate as fx_module

p=argparse.ArgumentParser();p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.resolution_x=1920;s.render.resolution_y=1080
camera=make_camera(s);bowl=build_bowl(make_materials());fx=fx_module.build_cup_fx(s,bowl)
frames=list(range(7954,7995));expected={}

def measure():
 layer_scene=next((q for q in bpy.data.scenes if q.get('gravity_fx_role')=='native_steam_curves_and_bowl_local_haze_no_actor_or_room'),s)
 layer_scene.frame_set(s.frame_current)
 with bpy.context.temp_override(scene=layer_scene,view_layer=layer_scene.view_layers[0]):
  bpy.context.view_layer.update()
  deps=bpy.context.evaluated_depsgraph_get()
  streams=[bpy.data.objects['CupSteam_%02d'%i].evaluated_get(deps) for i in range(4)]
  haze=bpy.data.objects['CupLocalHaze_NativeVolumeCandidate'].evaluated_get(deps)
  fx_root=bpy.data.objects['GravityCupNativeFXRoot'].evaluated_get(deps)
 up=[]
 for obj in streams:
  points=obj.data.splines[0].points
  delta=obj.matrix_world.to_3x3() @ (points[-1].co.xyz-points[0].co.xyz)
  up.append((delta.normalized()-Vector((0.,0.,1.))).length)
 mat=haze.matrix_world.to_3x3()
 radii=fx_module.CONFIG['haze_radii']
 axes=max(abs(mat[r][c]-(radii[r] if r==c else 0.)) for r in range(3) for c in range(3))
 centre=fx_root.matrix_world @ Vector(bowl['landmarks_local']['steam_origin'])+Vector((0.,0.,.10))
 return {'max_steam_world_up_direction_error':max(up),'haze_world_axes_error':axes,
         'haze_world_center_error_m':(haze.matrix_world.translation-centre).length,
         'haze_matrix':[[float(v) for v in row] for row in haze.matrix_world]}

for frame in frames:
 s.frame_set(frame);state=vessel_state(frame);set_camera(camera,frame,'cup')
 root=bowl['root'];root.scale=state['scale'];set_bowl_pose(root,state['position'],state['rotation'])
 for path in ('location','rotation_quaternion','scale'):root.keyframe_insert(data_path=path,frame=frame)
 stage=dict(state['source']);stage['bowl_position']=state['position'];stage['bowl_euler']=tuple(state['rotation'].to_euler())
 fx_module.set_frame(fx,stage,frame,keyframe=True);expected[frame]=measure()
fx_module.configure_overlay(s,fx)
path=out/'cup_fx_full_parent_native.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
# The measurement closure needs only the immutable local mouth coordinate
# from the Python bowl receipt after reload; all evaluated objects are read
# again by name. No set_frame or posing callback is called during replay.
bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene
rows=[]
for frame in frames:
 s.frame_set(frame);actual=measure();before=expected[frame]
 error=max(abs(v-w) for x,y in zip(before['haze_matrix'],actual['haze_matrix']) for v,w in zip(x,y))
 rows.append({'frame':frame,**{k:v for k,v in actual.items() if k!='haze_matrix'},'saved_haze_matrix_replay_max_error':error})
pass_all=all(max(v for k,v in row.items() if k!='frame')<2e-5 for row in rows)
receipt={'status':'NATIVE_TRANSFORM_ONLY_NOT_RENDER_APPROVAL','pass':pass_all,'frames':rows,
         'saved_scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
         'source_module_sha256':hashlib.sha256((HERE/'cup_fx_candidate.py').read_bytes()).hexdigest(),
         'source_inputs':0,'local_render_calls':0,'runtime_changed':False,
         'limitations':['current FX root contract has no affine shear; haze explicitly rejects sheared parents',
                        'native steam cross-section inherits parent scale; line appearance still needs GitHub QA',
                        'does not validate grasp, palette, FX phase, opacity or final scene integration'],
         'G1':False,'G2':False}
(out/'native_fx_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('CUP_FX_PARENT_NATIVE',pass_all,len(rows),str(out/'native_fx_receipt.json'),flush=True)
