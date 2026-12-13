"""Bake native garment cloth once per shot, embed final positions in absolute keys.

No local image render is performed. All simulation modifiers are removed
from garment and ink before handoff; outlines then copy only cached geometry.
"""
from __future__ import annotations
import bpy,math,json,time,hashlib
from pathlib import Path
from mathutils import Vector,Quaternion
VERSION='gravity_private_r08c_reviewed_embedded_cloth_1'
PRE_ROLL=36

def kf_rig(rig,f):
 rig.keyframe_insert(data_path='location',frame=f);rig.keyframe_insert(data_path='rotation_euler',frame=f)
 for p in rig.pose.bones:
  for name in ['location','rotation_quaternion','scale']:p.keyframe_insert(data_path=name,frame=f)

def linear_action(owner):
 if owner.animation_data and owner.animation_data.action:
  for curve in owner.animation_data.action.fcurves:
   for p in curve.keyframe_points:p.interpolation='LINEAR'

def coords(obj):
 ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();v=[p.co.copy() for p in me.vertices];ev.to_mesh_clear();return v

def tube_coords(path,radius):
 vertices=[];n=len(path)
 for i,p in enumerate(path):
  axis=(path[(i+1)%n]-path[(i-1)%n]).normalized();x=Vector((0,0,1));x-=axis*x.dot(axis)
  if x.length<.001:x=Vector((1,0,0))-axis*axis.x
  x.normalize();z=x.cross(axis).normalized()
  for j in range(8):
   a=2*math.pi*j/8;vertices.append(p+radius*(x*math.cos(a)+z*math.sin(a)))
 return vertices

def embed(obj,frames,arrays):
 if obj.data.shape_keys:raise ValueError('Refusing to overwrite existing shape animation')
 basis=obj.shape_key_add(name='Basis',from_mix=False);obj.data.shape_keys.use_relative=False
 for f,vertices in zip(frames,arrays):
  if len(vertices)!=len(obj.data.vertices):raise ValueError('Cloth changed topology')
  key=obj.shape_key_add(name='SOURCE_F%06d'%f,from_mix=False);key.interpolation='KEY_LINEAR'
  flat=[c for v in vertices for c in v];key.data.foreach_set('co',flat)
  obj.data.shape_keys.eval_time=key.frame;obj.data.shape_keys.keyframe_insert(data_path='eval_time',frame=f)
 linear_action(obj.data.shape_keys)
 obj['gravity_cloth_cache_mode']='EMBEDDED_ABSOLUTE_SHAPE_KEYS'
 obj['gravity_cloth_cache_source_range']=json.dumps([frames[0],frames[-1]])
 return len(obj.data.shape_keys.key_blocks)

def bake_shot(actor,state,shot,first,last,pose_function,stage_function,folder):
 start=time.monotonic();scene=bpy.context.scene;rig=actor['rig'];shirt=state['shirt'];folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
 frame_start=first-PRE_ROLL;scene.frame_start=frame_start;scene.frame_end=last;scene.render.fps=30
 scene.gravity=(0,0,-9.81)
 rig.animation_data_clear()
 def world(f):
  if shot=='cup':
   stage=stage_function(f);rig.location=stage['actor_transform']['translation'];rig.rotation_euler=(0,0,stage['actor_transform']['yaw_z'])
  else:rig.location=(0,0,0);rig.rotation_euler=(0,0,0)
 world(first);pose_function(actor,first,shot)
 target={p.name:(p.location.copy(),p.rotation_quaternion.copy(),p.scale.copy()) for p in rig.pose.bones}
 for f in range(frame_start,first):
  scene.frame_set(f)
  t=max(0.,min(1.,(f-frame_start-8)/(PRE_ROLL-8)));t=t*t*(3-2*t);world(first)
  for p in rig.pose.bones:
   loc,q,scale=target[p.name];l0,q0,s0=state['neutral_pose'][p.name];p.location=l0.lerp(loc,t);p.rotation_quaternion=q0.slerp(q,t);p.scale=s0.lerp(scale,t)
  kf_rig(rig,f)
 for f in range(first,last+1):
  scene.frame_set(f);world(f);pose_function(actor,f,shot,keyframe=True);kf_rig(rig,f)
 linear_action(rig)
 # Native evaluated actor surfaces are colliders; no ink hull is involved.
 collection=bpy.data.collections.new('R08 garment collision surfaces');scene.collection.children.link(collection);collisionmods=[]
 for name in ['GravityTorsoNeck','GravityConnectedPants','GravityArmHand.L','GravityArmHand.R']:
  obj=bpy.data.objects[name];collection.objects.link(obj);m=obj.modifiers.new('R08 temporary garment collision','COLLISION');collisionmods.append((obj,m))
  obj.collision.thickness_outer=.006;obj.collision.thickness_inner=.003;obj.collision.damping=.8;obj.collision.cloth_friction=5
 cloth=shirt.modifiers.new('R08 native garment drape','CLOTH');cloth.show_viewport=False
 bpy.context.view_layer.objects.active=shirt;shirt.select_set(True)
 while list(shirt.modifiers).index(cloth)>1:bpy.ops.object.modifier_move_up(modifier=cloth.name)
 c=cloth.settings;c.quality=8;c.mass=.25;c.air_damping=5.;c.tension_stiffness=40.;c.compression_stiffness=40.;c.shear_stiffness=25.;c.bending_stiffness=.8
 c.tension_damping=8.;c.compression_damping=8.;c.shear_damping=8.;c.bending_damping=3.;c.vertex_group_mass='GravityGarmentPins';c.pin_stiffness=1.;c.use_dynamic_mesh=False
 cs=cloth.collision_settings;cs.use_collision=True;cs.collection=collection;cs.distance_min=.006;cs.collision_quality=4;cs.impulse_clamp=2.;cs.use_self_collision=True;cs.self_distance_min=.004;cs.self_impulse_clamp=1.
 cloth.point_cache.frame_start=frame_start;cloth.point_cache.frame_end=last;cloth.point_cache.use_disk_cache=False
 deferred=[]
 for m in shirt.modifiers:
  if m.type in ['SUBSURF','SOLIDIFY']:deferred.append((m,m.show_viewport,m.show_render));m.show_viewport=False;m.show_render=False
 scene.frame_set(frame_start);cloth.show_viewport=True;bpy.context.view_layer.update()
 pre_path=folder/(shot+'_native_prebake.blend');bpy.ops.wm.save_as_mainfile(filepath=str(pre_path),compress=True)
 print('R08_NATIVE_BAKE_BEGIN',shot,frame_start,last,flush=True)
 with bpy.context.temp_override(point_cache=cloth.point_cache):bpy.ops.ptcache.bake(bake=True)
 if not cloth.point_cache.is_baked:raise RuntimeError('Native cloth point cache was not baked')
 frames=list(range(first,last+1));samples=[];stats=[]
 for f in frames:
  scene.frame_set(f);bpy.context.view_layer.update();v=coords(shirt)
  if len(v)!=len(shirt.data.vertices) or any(not math.isfinite(x) for p in v for x in p):raise RuntimeError('Invalid baked cloth geometry')
  samples.append(v);stats.append({'frame':f,'min_z':min(p.z for p in v),'max_z':max(p.z for p in v),'max_abs_coord':max(abs(x) for p in v for x in p)})
 print('R08_NATIVE_BAKE_CAPTURED',shot,len(samples),'seconds',time.monotonic()-start,flush=True)
 # Remove live simulation and skin deformation: samples contain both already.
 shirt.modifiers.remove(cloth)
 for m in list(shirt.modifiers):
  if m.type=='ARMATURE':shirt.modifiers.remove(m)
 for obj,m in collisionmods:obj.modifiers.remove(m)
 for m,view,render in deferred:m.show_viewport=view;m.show_render=render
 keycount=embed(shirt,frames,samples)
 for binder in state['binders']:
  ids=state['boundaries'][binder.name];radius=float(binder['gravity_boundary_tube_radius'])
  embed(binder,frames,[tube_coords([v[i] for i in ids],radius) for v in samples])
 # Do not create an outline until after this function returns.
 assert all(m.type not in ['CLOTH','ARMATURE'] for m in shirt.modifiers)
 receipt={'version':VERSION,'shot':shot,'picture_range':[first,last],'preroll_range':[frame_start,first-1],'native_cache_baked_once':True,'native_cloth_removed':True,'garment_armature_removed_after_embedding':True,'shape_key_count':keycount,'embedded_frames':len(samples),'constant_topology':True,'pin_group':'GravityGarmentPins','collision_surfaces':['GravityTorsoNeck','GravityConnectedPants','GravityArmHand.L','GravityArmHand.R'],'cache_mode':'ABSOLUTE_SHAPE_KEYS_LINEAR_EVAL_TIME','frame_stats':stats,'seconds':time.monotonic()-start,'status':'BAKE_STRUCTURAL_CANDIDATE_NOT_VISUAL_APPROVAL','limits':['A completed native cache does not prove collision-free or source-matching drape.','Pre-roll and cloth parameters are inferred authored candidates.']}
 state['bake_receipt']=receipt;state['baked_samples']=samples;state['baked_frames']=frames;shirt['gravity_cloth_bake_receipt']=json.dumps(receipt,separators=(',',':'))
 actor['surface_receipts']['garment_r08_bake']=receipt
 return receipt
