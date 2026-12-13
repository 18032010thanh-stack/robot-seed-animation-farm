"""Read the saved R13 native scene. No build, image read or render."""
import bpy, json, sys
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

ROOT=Path(__file__).resolve().parents[4]
scene_path=ROOT/'office_research/office_actor_build_check_r13.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene_path),use_scripts=False)
scene=bpy.context.scene; camera=scene.camera
rig=bpy.data.objects['OFFICE HERO Rig']
def matrix(m):return [list(r) for r in m]
def px(v):
    p=world_to_camera_view(scene,camera,v)
    return [p.x*1920,(1-p.y)*1080,p.z]
out={'source_native_scene':str(scene_path),'render_calls':0,'frames':{},
     'rest':{b.name:{'head':list(b.head_local),'tail':list(b.tail_local),'length':b.length,'matrix':matrix(b.matrix_local)} for b in rig.data.bones}}
for f in range(309,355):
    scene.frame_set(f)
    out['frames'][str(f)]={'camera':matrix(camera.matrix_world),'lens':camera.data.lens,'sensor_width':camera.data.sensor_width,
        'camera_rotation':list(camera.rotation_euler),'root':matrix(rig.matrix_world),'scale':list(rig.scale),
        'head':list(bpy.data.objects['OFFICE HERO anatomical human head'].matrix_world.translation),
        'bones':{b.name:{'head':list(b.head),'tail':list(b.tail),'head_px':px(rig.matrix_world@b.head),'tail_px':px(rig.matrix_world@b.tail)} for b in rig.pose.bones}}
path=Path(__file__).with_name('r13_native_baseline_geometry.json')
path.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({f:{'camera_rotation':out['frames'][str(f)]['camera_rotation'],'head':out['frames'][str(f)]['head'],'points':{b:out['frames'][str(f)]['bones'][b]['head_px'][:2] for b in ('pelvis','thigh.L','thigh.R','shin.L','shin.R','foot.L','foot.R')}} for f in (316,330,350)},indent=2))
