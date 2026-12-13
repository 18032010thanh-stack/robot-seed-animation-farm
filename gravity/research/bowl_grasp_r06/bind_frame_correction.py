"""Deterministic support-arm bind mapping; never changes grasp parameters.

Native R06 forearm rest-X is about 179.158 degrees from the projected hand
anatomical-X. A requested anatomical frame cannot replace a bone's absolute
rotation: new_frame @ old_frame.T @ rest_rotation retains that bind offset.
This corrects a private prototype bug, not the production character module.
"""
import math
import numpy as np
from transport import first_frame,unit,axis_rotation

def correct_support_bind(matrices,info,fk):
    fixed=np.array(matrices,copy=True);receipt={}
    for side,sign in [('l',-1.),('r',1.)]:
        suffix=side.upper();upper=fk.index['upper_arm.'+suffix];fore=fk.index['forearm.'+suffix]
        old_upper=fk.rest[upper,:3,:3];old_fore=fk.rest[fore,:3,:3]
        old_normal=unit(np.cross(old_upper[:,1],old_fore[:,1]))*sign
        new_upper=np.array(matrices[upper,:3,1]);new_fore=np.array(matrices[fore,:3,1])
        new_normal=unit(np.cross(new_upper,new_fore))*sign
        for index,oldR,new_axis in [(upper,old_upper,new_upper),(fore,old_fore,new_fore)]:
            fixed[index,:3,:3]=(first_frame(new_axis,new_normal)
                                @first_frame(oldR[:,1],old_normal).T@oldR)
        anatomical=np.array(info[side]['wrist_anatomical_basis'])
        old_frame=first_frame(old_fore[:,1],fk.basis[side][:,0])
        new_frame=first_frame(new_fore,anatomical[:,0])
        turned=new_frame@old_frame.T@old_fore
        base=fixed[fore,:3,:3];target=unit(turned[:,0]-new_fore*np.dot(turned[:,0],new_fore))
        roll=float(np.arctan2(np.dot(target,base[:,2]),np.dot(target,base[:,0])))
        for amount,label in [(.5,'mid'),(1.,'end')]:
            index=fk.index[f'forearm_twist_{label}.{suffix}']
            fixed[index,:3,:3]=axis_rotation(new_fore,-roll*amount)@base
        end=fixed[fk.index['forearm_twist_end.'+suffix],:3,:3]
        rest_x=fk.basis[side][:,0]-old_fore[:,1]*np.dot(fk.basis[side][:,0],old_fore[:,1]);rest_x=unit(rest_x)
        receipt[side]={
            'rest_anatomical_vs_bone_transverse_degrees':math.degrees(math.atan2(np.dot(rest_x,old_fore[:,2]),np.dot(rest_x,old_fore[:,0]))),
            'fully_turned_frame_max_error':float(np.max(abs(end-turned))),
            'rest_identity_map_max_error':float(np.max(abs(old_frame@old_frame.T@old_fore-old_fore))),
            'signed_roll_with_bind_offset_radians':roll,
            'world_joint_heads_and_all_hand_finger_thumb_matrices_unchanged':True,
            'animation_scope':'Single pose. Dynamic consumers must transport and unwrap the same transverse across time.'}
    return fixed,receipt
