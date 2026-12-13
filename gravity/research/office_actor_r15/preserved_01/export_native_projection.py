"""Read actual R14 camera/actor projection and fixed anatomical landmarks."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

out=Path(sys.argv[sys.argv.index('--')+1]);scene=bpy.context.scene
rig=bpy.data.objects['OFFICE PROTAGONIST Rig'];hero=bpy.data.objects['OFFICE HERO Rig']
rows={}
for f in (309,316,330,335,350,354):
    scene.frame_set(f);bpy.context.view_layer.update();camera=scene.camera
    projection=camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1920,y=1080,scale_x=1.,scale_y=1.)
    matrix=projection@camera.matrix_world.inverted()@rig.matrix_world
    old=Vector((.04,-.06,1.45));world=rig.matrix_world@old
    c=matrix@Vector((*old,1.));px=[(c.x/c.w+1)*960,(1-c.y/c.w)*540]
    v=world_to_camera_view(scene,camera,world);direct=[v.x*1920,(1-v.y)*1080]
    assert max(abs(a-b) for a,b in zip(px,direct))<.001
    rows[str(f)]={'body_local_to_clip':[list(r) for r in matrix],
      'protagonist_world':[list(r) for r in rig.matrix_world],
      'hero_world':[list(r) for r in hero.matrix_world],
      'old_grip_px':direct,'hero_rest':{n:{'head':list(b.head_local),'tail':list(b.tail_local),'length':b.length} for n,b in hero.data.bones.items() if n in ('clavicle.L','upper_arm.L','forearm.L','hand.L')},
      'actual_hero_arm':{n:{'head':list(hero.matrix_world@hero.pose.bones[n].head),'tail':list(hero.matrix_world@hero.pose.bones[n].tail)} for n in ('upper_arm.L','forearm.L','hand.L')}}
source=Path(bpy.data.filepath)
result={'schema':'gravity.office.r15.native-contact-projection.v1','actual_blend_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_run':49098244508,'source_commit':'543df703a8667ed26575f330b48471fc4667aa26','frames':rows,'renders':0,'setters_used':False,'runtime_changed':False}
out.write_text(json.dumps(result,indent=2)+'\n');print('EXPORTED',len(rows),'native camera/rig matrices; no render')
