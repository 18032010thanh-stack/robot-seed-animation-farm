"""Bowl-local rigid palms and independently articulated fixed-length digits.

Image observations are residuals with uncertainty. No endpoint projection,
bone stretch, per-vertex depth push or camera change occurs in this model.
"""
from __future__ import annotations

import math
import numpy as np
from mathutils import Matrix,Vector,Euler,Quaternion

from volumetric import character as native

VERSION='GRAVITY_V1_R10E_RIGID_PALM_FIXED_LINK_FK_1'
PALM_LENGTH=.030
FINGER_LENGTHS=np.array(((.071,.048,.033),(.080,.054,.036),(.074,.051,.034),(.060,.042,.029)))*.92*1.75
FINGER_RADII=(.0205,.0210,.0205,.0185)
THUMB_LENGTHS=(.073,.055,.038)
PARAMETERS_PER_HAND=27


def upgrade_parameters(parameters):
    p=np.asarray(parameters,dtype=float)
    if p.shape[-1]==23:
        return np.concatenate((p,np.zeros((*p.shape[:-1],4))),axis=-1)
    if p.shape[-1]!=PARAMETERS_PER_HAND:raise ValueError('Expected rigid hand parameters with 23 or 27 controls')
    return p.copy()


def phase(frame):
    return native._ease((frame-7964.)/5.)


def palm_reference(context,side):
    inward=Vector(context['bowl_position_actor'])-Vector(context['camera_actor'])
    inward.z=0.;inward.normalize();up=Vector((0.,0.,1.))
    basis=native._frame_basis((up+inward*.04).normalized(),up.cross(inward))
    if side=='l':basis=basis@Matrix.Rotation(math.pi*(1.-phase(context['frame'])),3,'Y')
    return basis


def local_chart(side):
    pack=.92 if side=='l' else .91
    return [Vector((x*pack,.0275+(.005 if i in (1,2) else 0.),0.))
            for i,x in enumerate((-.069,-.024,.025,.069))]


def finger_specifications(wrist,basis,side,angles,splay=None,thumb_angles=None):
    suffix=side.upper();specs=[];nails=[];caps=[];pads=[];link_errors=[]
    splay=np.asarray(splay if splay is not None else (.025,.008,-.008,-.025))
    for index,(root,q) in enumerate(zip(local_chart(side),angles)):
        template=3-index if side=='l' else index
        radius=FINGER_RADII[template];lengths=FINGER_LENGTHS[template]
        points=[Vector(wrist)+basis@root];angle=0.;frames=[]
        for length,bend in zip(lengths,q):
            angle+=float(bend)
            F=basis@Matrix.Rotation(float(splay[index]),3,'Z')@Matrix.Rotation(angle,3,'X');frames.append(F)
            points.append(points[-1]+F.col[1]*float(length))
            link_errors.append(abs((points[-1]-points[-2]).length-float(length)))
        names=[f'finger{index+1}.{j}.{suffix}' for j in (1,2,3)]
        specs.append((names,points,radius))
        nails.append(points[-2].lerp(points[-1],.58)-frames[-1].col[2]*(radius*.42*.90+.0009))
        caps.append(points[-1].copy())
        pads.append([a.lerp(b,t)+F.col[2]*(radius*.48) for a,b,F in zip(points,points[1:],frames) for t in (.25,.5,.75)])
    sign=-1. if side=='l' else 1.
    thumb=[Vector(wrist)+basis@Vector((sign*.065,.010,.025))]
    directions=[Vector((-sign*.92,.20,.34)).normalized(),Vector((-sign*.90,-.25,-.10)).normalized(),Vector((-sign*.50,-.80,.12)).normalized()]
    q=np.asarray(thumb_angles if thumb_angles is not None else np.zeros(4))
    opposition=Matrix.Rotation(sign*float(q[0]),3,'Y')@Matrix.Rotation(float(q[1]),3,'Z')
    hinge0=directions[0].cross(directions[1]).normalized()
    hinge1=directions[1].cross(directions[2]).normalized()
    mcp=Quaternion(hinge0,float(q[2])).to_matrix();ip=Quaternion(hinge1,float(q[3])).to_matrix()
    directions=[opposition@directions[0],opposition@mcp@directions[1],opposition@mcp@ip@directions[2]]
    for length,direction in zip(THUMB_LENGTHS,directions):
        thumb.append(thumb[-1]+basis@direction.normalized()*length)
        link_errors.append(abs((thumb[-1]-thumb[-2]).length-length))
    specs.append(([f'thumb.{j}.{suffix}' for j in (1,2,3)],thumb,.019))
    return specs,{'nails':nails,'caps':caps,'pads':pads,'maximum_link_length_error_m':max(link_errors)}


def hand(context,side,parameters):
    p=upgrade_parameters(parameters)
    if p.shape!=(PARAMETERS_PER_HAND,):raise ValueError('Rigid hand parameter vector must contain 27 values')
    basis=palm_reference(context,side)@Euler(tuple(p[3:6]),'XYZ').to_matrix()
    requested=Vector(context['bowl_position_actor'])+context['bowl_rotation_actor']@Vector(p[:3])
    shoulder=Vector(context['shoulders'][side])
    image_right=Vector(context['camera_right_actor'])
    pole_direction=Vector((0.,0.,-1.))+image_right*(-.50 if side=='l' else .50)
    axis=requested-shoulder
    if axis.length>1.e-8:pole_direction=Quaternion(axis.normalized(),float(p[22]))@pole_direction
    elbow,wrist,reach_error=native._solve_two(shoulder,requested,native._ARM_UPPER,native._ARM_FORE,shoulder+pole_direction)
    angles=p[6:18].reshape(4,3)
    specs,markers=finger_specifications(wrist,basis,side,angles,p[18:22],p[23:27])
    return {'basis':basis,'wrist':wrist,'requested_wrist':requested,'elbow':elbow,'shoulder':shoulder,
        'specs':specs,'markers':markers,'angles':angles,'reach_error_m':reach_error,
        'elbow_turn_degrees':math.degrees((elbow-shoulder).angle(wrist-elbow)),
        'wrist_turn_degrees':math.degrees((wrist-elbow).angle(basis.col[1])),
        'palm_scale':1.,'joint_tension':.72}


def project(context,points):
    values=[];C=Vector(context['camera_actor']);right=Vector(context['camera_right_actor'])
    up=Vector(context['camera_up_actor']);forward=Vector(context['camera_forward_actor'])
    focal=context['focal_px']
    for point in points:
        d=Vector(point)-C;z=d.dot(forward)
        values.append((960.+focal*d.dot(right)/z,540.-focal*d.dot(up)/z))
    return np.array(values)


def source_ray(context,pixel):
    x,y=pixel;focal=context['focal_px']
    return (Vector(context['camera_forward_actor'])+
        Vector(context['camera_right_actor'])*((x-960.)/focal)+
        Vector(context['camera_up_actor'])*((540.-y)/focal)).normalized()


def initialize_hand(context,side,observation):
    parameters=np.zeros(PARAMETERS_PER_HAND)
    hook=side=='l' and phase(context['frame'])<.5
    angles=np.tile((.15,1.15,1.25) if hook else (.08,.16,.14),(4,1))
    parameters[6:18]=angles.ravel()
    parameters[18:22]=(.025,.008,-.008,-.025)
    basis=palm_reference(context,side)
    _,markers=finger_specifications(Vector(),basis,side,angles,parameters[18:22])
    kind=observation['kind'];local_center=sum(markers[kind],Vector())/4.
    visible=[row['point_px'] for row in observation['points'] if row.get('point_px') is not None]
    pixel=np.mean(visible,axis=0);ray=source_ray(context,pixel);C=Vector(context['camera_actor'])
    hits=[]
    for tree in (context['head_tree'],context['bowl_tree']):
        hit,normal,index,distance=tree.ray_cast(C,ray,10.)
        if hit is not None:hits.append(distance)
    distance=min(hits) if hits else (Vector(context['bowl_position_actor'])-C).length
    target=C+ray*(distance-(.018 if side=='l' else .040))
    wrist=target-local_center
    parameters[:3]=np.asarray(context['bowl_rotation_actor'].transposed()@(wrist-Vector(context['bowl_position_actor'])))
    return parameters


def parameter_bounds(initial):
    lower=np.asarray(initial).copy();upper=np.asarray(initial).copy()
    # Same 200 mm hand contact envelope; no enlarged depth escape bound.
    lower[:3]-=.20;upper[:3]+=.20
    lower[3:6]=-.80;upper[3:6]=.80
    lower[6:18]=np.tile((0.,0.,0.),4)
    upper[6:18]=np.tile((.50,1.40,1.30),4)
    lower[18:22]=-.15;upper[18:22]=.15
    lower[22]=-1.;upper[22]=1.
    lower[23:27]=(-.15,-.5,-.4,-.4);upper[23:27]=(.65,.5,.6,.6)
    return lower,upper
