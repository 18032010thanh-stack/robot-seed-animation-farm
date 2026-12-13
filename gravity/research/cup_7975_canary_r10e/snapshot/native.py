"""Native rig, subdivision and replay bridge for the rigid-palm candidate.

Only authored solver frames are accepted. This module does not extrapolate
an unvalidated 41-frame trajectory. Face/outlines precede the bridge; FX
may consume staging after pose/skin. Native replay must not call set_pose
again after baked controls and pose correctives have been installed.
"""
from __future__ import annotations

from collections import OrderedDict
import time

import bpy
from mathutils import Vector

from volumetric import character as native,props
from volumetric.camera import set_camera
from volumetric.garment_kinematic import _inverse_skin,_shape
from research.cup_construction_r10d import family as retained
from research.cup_grasp_r10c.depth_model import set_head_relief,VESSEL_SCALE
from research.cup_rigid_constraints_r10e.kinematics import hand
from research.cup_rigid_constraints_r10e.buffers import hand_buffers
from research.cup_rigid_constraints_r10e.surfaces import oriented_faces

VERSION='GRAVITY_V1_CUP_RIGID_PALM_NATIVE_R10E_1'


def pose(actor,bowl,camera,context,parameters,frame,keyframe=True):
    state=context['state'];stage=state['source'];rig=actor['rig']
    rig.location=stage['actor_offset'];rig.rotation_mode='XYZ'
    rig.rotation_euler=(0.,0.,stage['actor_yaw'])
    native.set_pose(actor,frame,'cup',keyframe=False)
    bowl['root'].scale=VESSEL_SCALE
    props.set_bowl_pose(bowl['root'],state['bowl_position'],state['bowl_quaternion'])
    set_head_relief(actor['cup_head_relief'],camera,frame,keyframe=keyframe)
    models={side:hand(context,side,parameters[i]) for i,side in enumerate(('l','r'))}
    altered=OrderedDict();markers={k:Vector(v) for k,v in actor['landmarks'].items()}
    for side,model in models.items():
        suffix=side.upper();S,E,W=(model[k] for k in ('shoulder','elbow','wrist'));basis=model['basis']
        altered['upper_arm.'+suffix]=(S,E,'clavicle.'+suffix)
        altered['forearm.'+suffix]=(E,W,'upper_arm.'+suffix)
        altered['forearm_twist_mid.'+suffix]=(E,W,'forearm.'+suffix)
        altered['forearm_twist_end.'+suffix]=(E,W,'forearm_twist_mid.'+suffix)
        altered['hand.'+suffix]=(W,W+basis.col[1]*.030,'forearm.'+suffix)
        for names,points,_ in model['specs']:
            for j,(name,a,b) in enumerate(zip(names,points,points[1:])):
                altered[name]=(a,b,'hand.'+suffix if j==0 else names[j-1])
        markers['wrist_'+side]=W;markers['elbow_'+side]=E
        markers['palm_'+side]=W+basis.col[1]*(.030*.62)
        for index,(_,points,_) in enumerate(model['specs'][:4],1):markers[f'finger{index}_tip_{side}']=points[-1]
        markers['thumb_tip_'+side]=model['specs'][4][1][-1]
    matrices=OrderedDict((b.name,b.matrix.copy()) for b in rig.pose.bones)
    for name,(a,b,parent) in altered.items():
        side='l' if name.endswith('.L') else 'r'
        matrices[name]=retained._head_tail_matrix(rig,name,a,b,actor['hand_rest_bases'][side].col[0],models[side]['basis'].col[0])
    for name,matrix in matrices.items():
        rest=rig.data.bones[name];parent=rest.parent
        kw={'parent_matrix':matrices[parent.name],'parent_matrix_local':parent.matrix_local} if parent else {}
        bone=rig.pose.bones[name]
        bone.matrix_basis=rest.convert_local_to_pose(matrix,rest.matrix_local,invert=True,**kw)
        if keyframe:
            for path in ('location','rotation_quaternion','scale'):bone.keyframe_insert(data_path=path,frame=frame,group=name)
    if keyframe:
        for obj,paths in ((rig,('location','rotation_euler','scale')),(bowl['root'],('location','rotation_quaternion','scale'))):
            for path in paths:obj.keyframe_insert(data_path=path,frame=frame)
    actor['landmarks']={k:tuple(v) for k,v in markers.items()}
    actor['landmarks_world']={k:tuple(rig.matrix_world@v) for k,v in markers.items()}
    if actor.get('garment_kinematic'):
        from volumetric.garment_kinematic import update_pose
        update_pose(actor,frame,'cup',keyframe=keyframe)
    bpy.context.view_layer.update()
    head_error=max((rig.pose.bones[n].head-a).length for n,(a,b,_) in altered.items())
    tail_error=max((rig.pose.bones[n].tail-b).length for n,(a,b,_) in altered.items() if not n.startswith('forearm_twist_'))
    if max(head_error,tail_error)>1.e-4:raise RuntimeError(f'Rigid-palm native pose mismatch F{frame}: {head_error}, {tail_error}')
    return models,{'bone_head_error_m':head_error,'bone_tail_error_m':tail_error,
        'maximum_link_error_m':max(m['markers']['maximum_link_length_error_m'] for m in models.values()),
        'reach_error_m':{s:m['reach_error_m'] for s,m in models.items()}}


def subdivided_geometry(actor,side,model):
    raw=hand_buffers(model,side,actor['rig'])
    faces=oriented_faces(raw['points'],raw['faces'])
    obj=native._mesh('RigidCandidateTemporary.'+side.upper(),[tuple(p) for p in raw['points']],faces,
        raw['weights'],actor['materials']['skin'],actor['rig'],actor['collection'],'temporary_rigid_constraint_skin')
    for i,weights in enumerate(raw['all_weights']):
        for name,value in weights.items():
            if name in actor['rig'].data.bones:continue
            group=obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name);group.add([i],value,'REPLACE')
    obj.modifiers['GravityArmature'].show_viewport=False;obj.modifiers['GravityArmature'].show_render=False
    sub=obj.modifiers.new('Native hand subdivision','SUBSURF');sub.subdivision_type='CATMULL_CLARK';sub.levels=2;sub.render_levels=2
    bpy.context.view_layer.update();evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
    names={g.index:g.name for g in obj.vertex_groups}
    all_weights=[{names[g.group]:g.weight for g in v.groups if g.weight>1.e-8} for v in mesh.vertices]
    weights=[{k:v for k,v in w.items() if k in actor['rig'].data.bones} for w in all_weights]
    for w in weights:
        total=sum(w.values())
        for k in w:w[k]/=total
    geometry={'points':[v.co.copy() for v in mesh.vertices],'faces':[tuple(p.vertices) for p in mesh.polygons],
              'weights':weights,'all_weights':all_weights}
    evaluated.to_mesh_clear();retained._delete(obj)
    return geometry,raw


def bake(environment,parameters_by_frame,*,frames=None,frame_callback=None,post_pose_callback=None):
    """Bake authored risk frames onto V1 native controls and pose correctives.

    The environment is built by context.build_contexts for exactly these
    frames. This private gate bridge is not production integration API.
    A later runtime installer requires all-41 continuous control proof.
    """
    started=time.monotonic();scene=environment['scene'];actor=environment['actor'];bowl=environment['bowl'];camera=environment['camera']
    contexts={c['frame']:c for c in environment['contexts']}
    frames=sorted(contexts if frames is None else frames)
    if any(f not in parameters_by_frame or f not in contexts for f in frames):raise ValueError('Missing authored rigid-palm frame')
    for bone in actor['rig'].data.bones:
        if bone.name.startswith(('hand.','finger','thumb.')):bone.inherit_scale='NONE'
    retained._hide_old_hands(actor)
    objects=[];skin={};nails={};weights={};receipts=[];geometry_by_frame={};minimum=1.
    for frame in frames:
        scene.frame_set(frame)
        if frame_callback:frame_callback(frame)
        else:set_camera(camera,frame,'cup')
        models,errors=pose(actor,bowl,camera,contexts[frame],parameters_by_frame[frame],frame)
        geometry_by_frame[frame]={}
        for side in ('l','r'):
            desired,raw=subdivided_geometry(actor,side,models[side]);geometry_by_frame[frame][side]={'raw':raw,'subdivided':desired}
            design={'hands':{side:models[side]}};desired_nails=retained._desired_nails(actor,side,design,desired)
            if side not in skin:
                obj,d=retained._mesh_object(actor,'GravityArmHand.'+side.upper(),desired,actor['materials']['skin'],'fixed_length_connected_hand')
                skin[side]=obj;objects.append(obj);weights[obj.name]=desired['weights'];nails[side]=[];minimum=min(minimum,d)
                for index,geometry in enumerate(desired_nails,1):
                    obj,d=retained._mesh_object(actor,f'GravityNail{index}.'+side.upper(),geometry,native._nail_ink(actor['materials']),'native_nail_ribbon')
                    nails[side].append(obj);objects.append(obj);weights[obj.name]=geometry['weights'];minimum=min(minimum,d)
                actor['objects'].extend([skin[side],*nails[side]])
            for obj,geometry in [(skin[side],desired),*zip(nails[side],desired_nails)]:
                if [tuple(p.vertices) for p in obj.data.polygons]!=geometry['faces']:raise RuntimeError('Native hand face correspondence changed')
                points,d=_inverse_skin(actor['rig'],geometry['points'],weights[obj.name]);minimum=min(minimum,d)
                _shape(obj,points,frame,'cup',True);obj['gravity_grasp_family']=VERSION
            print('RIGID_NATIVE_FRAME',frame,side,len(desired['points']),flush=True)
        bpy.context.view_layer.update();retained._contours(actor,objects,frame,True)
        if post_pose_callback:post_pose_callback(frame,actor,bowl)
        for path in ('location','rotation_euler'):camera.keyframe_insert(data_path=path,frame=frame)
        for path in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(data_path=path,frame=frame)
        receipts.append({'frame':frame,**errors})
    for obj in (actor['rig'],bowl['root'],camera):
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for point in curve.keyframe_points:point.interpolation='LINEAR'
    return {'frames':frames,'objects':objects,'skin':skin,'nails':nails,'geometry':geometry_by_frame,
        'receipt':{'version':VERSION,'scope':'AUTHORED_RISK_FRAMES_ONLY_NOT_CONTINUOUS_MOTION',
            'pose_frames':receipts,'minimum_inverse_skin_determinant':minimum,'build_seconds':time.monotonic()-started,
            'native_objects':len(objects),'vertices':sum(len(o.data.vertices) for o in objects),
            'source_image_inputs':0,'local_render_calls':0,'G1':False,'G2':False,'G3':False}}
