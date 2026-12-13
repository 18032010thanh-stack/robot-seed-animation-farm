"""Private anatomical-neutral pose on retained V1 bones; no rest edits."""
from collections import OrderedDict
import math,bpy
from mathutils import Vector
from volumetric import character as source

def set_neutral(actor):
 rig=actor['rig'];pelvis=Vector((0.,0.,1.30));chest=pelvis+Vector((0,0,.92));joints={};p={'pelvis':pelvis,'chest':chest,'cup_center':None,'transform':None}
 for side,sign in [('l',-1.),('r',1.)]:
  s=side.upper();L=rig.data.bones['clavicle.'+s].length
  shoulder=chest+Vector((sign*math.sqrt(L*L-.08*.08),0,.08));upper=Vector((sign*.50,0,-math.sqrt(.75)));elbow=shoulder+upper*source._ARM_UPPER
  fore=Vector((sign*.10,-.05,-1)).normalized();wrist=elbow+fore*source._ARM_FORE
  half=(rig.data.bones['thigh.R'].head_local-rig.data.bones['thigh.L'].head_local).length*.5;hip=pelvis+Vector((sign*half,0,0));ankle=Vector((sign*.23,0,.13));knee,ankle,error=source._solve_two(hip,ankle,source._LEG_THIGH,source._LEG_SHIN,hip+Vector((0,-1,-.3)))
  p['shoulder_'+side]=shoulder;p['wrist_'+side]=wrist;p['ankle_'+side]=ankle
  joints.update({'shoulder_'+side:shoulder,'elbow_'+side:elbow,'wrist_'+side:wrist,'hip_'+side:hip,'knee_'+side:knee,'ankle_'+side:ankle})
 p['head']=chest+Vector((.06,0,.08+rig.data.bones['neck'].length));p['fitted_joints']=joints
 bones,markers,residuals=source._skeleton(p);hands={}
 for side in ['l','r']:hands[side]=source._hand_bones(bones,markers,side,0.,'rise',neutral_bind=True)[0]
 targets={}
 for name,(a,b,parent) in bones.items():
  rest=rig.data.bones[name];old=(rest.tail_local-rest.head_local).normalized();new=(b-a).normalized();rotation=old.rotation_difference(new)@rest.matrix_local.to_quaternion()
  if name=='chest':rotation=(source._chest_frame(markers)@actor['rest_chest_frame'].transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
  if name.startswith(('hand.','finger','thumb.','forearm_twist_')):
   side='l' if name.endswith('.L') else 'r';a0=source._frame_basis(old,actor['hand_rest_bases'][side].col[0]);a1=source._frame_basis(new,hands[side].col[0]);rotation=(a1@a0.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
  matrix=rotation.to_matrix().to_4x4();matrix.translation=a;targets[name]=matrix
  kwargs={'parent_matrix':targets[parent],'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {}
  rig.pose.bones[name].matrix_basis=rest.convert_local_to_pose(matrix,rest.matrix_local,invert=True,**kwargs)
 bpy.context.view_layer.update();error=max((rig.pose.bones[n].head-a).length for n,(a,b,parent) in bones.items());assert error<1e-4
 pose={pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in rig.pose.bones}
 skin_matrices={b.name:rig.pose.bones[b.name].matrix@b.matrix_local.inverted() for b in rig.data.bones}
 return {'pose':pose,'markers':markers,'bones':bones,'skin_matrices':skin_matrices,'max_head_error':error,'definition':'standing soft knees and A-pose arms, retained58bone lengths; transient preroll pose only'}
