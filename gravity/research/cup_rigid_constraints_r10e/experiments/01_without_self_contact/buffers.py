"""Pure control-cage buffers, reusing the frozen V1 ordered construction."""
from __future__ import annotations

import math
from types import SimpleNamespace
from mathutils import Vector

from volumetric import character as native
from research.cup_construction_r10d.sweep import tangents,sample,transport
from .cage import build_connected_hand


class ArmBuffer:
    def __init__(self,points,faces,weights):
        names=sorted({name for w in weights for name in w})
        index={name:i for i,name in enumerate(names)}
        self.vertex_groups=[SimpleNamespace(index=i,name=name) for i,name in enumerate(names)]
        self.data=SimpleNamespace(vertices=[SimpleNamespace(co=Vector(p),groups=[SimpleNamespace(group=index[n],weight=w) for n,w in weight.items()]) for p,weight in zip(points,weights)],
                                  polygons=[SimpleNamespace(vertices=tuple(f)) for f in faces])
    def get(self,key,default=None):
        return True if key=='gravity_wrist_profile_already_flattened' else default


def arm_buffer(hand,side,joint_tension=.72):
    points=[Vector(hand[k]) for k in ('shoulder','elbow','wrist')]
    axes=tangents(points,last=hand['basis'].col[1]);suffix=side.upper()
    keys=((.112,.115),(.080,.085),(.048,.023));names=('upper_arm.'+suffix,'forearm.'+suffix)
    centers=[];directions=[];radii=[];ring_weights=[]
    for segment in range(2):
        for t in (0.,.10,.28,.50,.74,.90,1.):
            if segment and t==0.:continue
            centre,axis=sample(points,axes,segment,t,tension=joint_tension)
            centers.append(centre);directions.append(axis)
            fullness=1.+(.08 if segment==0 else .14)*math.sin(math.pi*t)
            radius=[(a+(b-a)*t)*fullness for a,b in zip(keys[segment],keys[segment+1])]
            taper=native._ease((t-.55)/.45) if segment else 0.
            radius[0]*=1.-.0625*taper;radius[1]*=1.-.442857142857*taper;radii.append(radius)
            weights={names[segment]:1.}
            if segment and t<.24:
                w=.5*(1.-t/.24);weights={names[segment]:1.-w,names[segment-1]:w}
            if segment==0 and t>.76:
                w=.5*(t-.76)/.24;weights={names[segment]:1.-w,names[segment+1]:w}
            ring_weights.append(weights)
    frames=list(reversed(transport(list(reversed(directions)),hand['basis'])))
    frames[-1]=hand['basis'].copy();vertices=[];weights=[];faces=[]
    for c,F,(rx,rz),w in zip(centers,frames,radii,ring_weights):
        for j in range(20):
            a=j*math.tau/20.
            vertices.append(c+F@Vector((rx*math.cos(a),0.,rz*math.sin(a))));weights.append(dict(w))
    for ring in range(len(centers)-1):
        for j in range(20):
            a=ring*20+j;b=ring*20+(j+1)%20;faces.append((a,a+20,b+20,b))
    faces.append(tuple(range(20)))
    faces.append(tuple(reversed([(len(centers)-1)*20+j for j in range(20)])))
    return ArmBuffer(vertices,faces,weights)


def hand_buffers(hand,side,rig):
    arm=arm_buffer(hand,side,hand.get('joint_tension',.72))
    return build_connected_hand(arm,rig,None,None,side.upper(),hand['wrist'],hand['elbow'],
        hand['basis'],hand['specs'],palm_length=.030,return_buffers=True)
