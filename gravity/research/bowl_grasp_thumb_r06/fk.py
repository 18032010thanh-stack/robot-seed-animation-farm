"""One bowl-local front-hold parameterization on the native R06 58-bone rest.

Independent phalanx joints, full rest-roll preservation and mirrored anatomical
thumb axes. This is an asset support posture, not a recovered scene trajectory.
"""
from pathlib import Path
import json,math
import numpy as np
from transport import unit,axis_rotation,first_frame

ROOT=Path(__file__).resolve().parent

class GraspFK:
    # Per hand: root xyz, wrist local rotation3, finger MCP/PIP/DIP*4,
    # one MCP fan, thumb opposition/abduction/base-flex/MCP-flex/IP-flex.
    PER_HAND=24
    def __init__(self):
        self.source=json.loads((ROOT.parent/'bowl_grasp_r06/anatomy.json').read_text())
        self.bones=self.source['bones'];self.names=[b['name'] for b in self.bones]
        self.index={n:i for i,n in enumerate(self.names)}
        self.rest=np.array([b['matrix'] for b in self.bones]);self.inv=np.linalg.inv(self.rest)
        self.head=np.array([b['head'] for b in self.bones]);self.tail=np.array([b['tail'] for b in self.bones])
        self.parent={b['name']:b['parent'] for b in self.bones}
        self.basis={s:np.array(self.source['hands'][s]['basis']) for s in ('l','r')}
        self.base_basis={}
        for side,sign in [('l',-1.),('r',1.)]:
            outward=unit(np.array([sign*.38,-.92,-.24]));z=-outward
            y=unit(np.array([0.,0.,1.])-z*z[2]);x=unit(np.cross(y,z))
            self.base_basis[side]=np.column_stack((x,y,z))

    def initial(self):
        x=[];lo=[];hi=[]
        for sign in (-1.,1.):
            x.extend([sign*.105,-.105,-.17,-.30,0.,0.])
            lo.extend([-.205 if sign<0 else .045,-.30,-.28,-.75,-.55,-.55])
            hi.extend([-.045 if sign<0 else .205,-.045,-.09,.30,.55,.55])
            for digit in range(4):
                x.extend([.10,.20,.25]);lo.extend([-.15,0.,0.]);hi.extend([1.25,1.50,1.25])
            x.append(0.);lo.append(-.20);hi.append(.20)
            x.extend([.8,.4,.10,.45,.35]);lo.extend([-.15,-.25,-.3,0.,0.]);hi.extend([1.4,1.15,1.15,1.6,1.4])
        return np.array(x),np.array(lo),np.array(hi)

    def apply_joint(self,mats,name,rotation):
        i=self.index[name];parent=self.parent[name];j=self.index[parent]
        delta=np.eye(4);delta[:3,:3]=rotation
        mats[i]=mats[j]@self.inv[j]@self.rest[i]@delta

    def pose(self,params):
        params=np.asarray(params);assert len(params)==48
        mats=self.rest.copy();info={}
        for si,(side,sign) in enumerate([('l',-1.),('r',1.)]):
            p=params[si*24:(si+1)*24];suffix=side.upper();B=self.basis[side]
            RH=self.base_basis[side]
            for ax,a in zip(np.eye(3),p[3:6]):RH=RH@axis_rotation(ax,a)
            W=p[:3];S=np.array([sign*.42,.38,.15])
            delta=W-S;d=float(np.linalg.norm(delta));u=unit(delta)
            if not .13001<d<1.10999:raise ValueError('Asset support arm out of fixed-length reach')
            pole=np.array([sign*.65,-.28,-.72]);bend=unit(pole-S-u*np.dot(pole-S,u))
            along=(.62**2-.49**2+d*d)/(2*d);height=math.sqrt(max(0,.62**2-along**2))
            E=S+u*along+bend*height
            upperY=unit(E-S);foreY=unit(W-E);elbow_normal=unit(np.cross(upperY,foreY))
            if sign<0:elbow_normal=-elbow_normal
            upperR=first_frame(upperY,elbow_normal);foreR=first_frame(foreY,elbow_normal)
            targetX=RH[:,0]-foreY*np.dot(RH[:,0],foreY)
            if np.linalg.norm(targetX)<1e-7:raise ValueError('Degenerate support wrist twist')
            targetX=unit(targetX)
            roll=float(np.arctan2(np.dot(targetX,foreR[:,2]),np.dot(targetX,foreR[:,0])))
            # One anatomical elbow frame, one signed roll. Dynamic consumers
            # must unwrap roll via transport.continuous_frames, not use slerp
            # sign selection independently at each source frame.
            for name,pos,rotation in [
                ('upper_arm.'+suffix,S,upperR),('forearm.'+suffix,E,foreR),
                # atan2(target.XZ) is opposite to a right-hand rotation
                # around local Y: Y cross X = -Z. Native diagnostic verified
                # the old sign produced 173.72/157.24-degree end-axis errors.
                ('forearm_twist_mid.'+suffix,E,axis_rotation(foreY,-roll*.5)@foreR),
                ('forearm_twist_end.'+suffix,E,axis_rotation(foreY,-roll)@foreR)]:
                i=self.index[name];mats[i]=np.eye(4);mats[i,:3,:3]=rotation;mats[i,:3,3]=pos
            hi=self.index['hand.'+suffix];mats[hi]=np.eye(4)
            mats[hi,:3,:3]=RH@B.T@self.rest[hi,:3,:3];mats[hi,:3,3]=W
            for digit in range(1,5):
                for joint in range(1,4):
                    name=f'finger{digit}.{joint}.{suffix}';bi=self.index[name]
                    hinge=self.rest[bi,:3,:3].T@B[:,0]
                    rot=axis_rotation(hinge,p[6+(digit-1)*3+joint-1])
                    if joint==1:
                        fanaxis=self.rest[bi,:3,:3].T@B[:,2]
                        rot=axis_rotation(fanaxis,p[18]*(-1.5+(digit-1)))@rot
                    self.apply_joint(mats,name,rot)
            for joint in range(1,4):
                name=f'thumb.{joint}.{suffix}';bi=self.index[name]
                direction=unit(self.tail[bi]-self.head[bi])
                hinge=unit(np.cross(direction,B[:,2]))
                local_hinge=self.rest[bi,:3,:3].T@hinge
                if joint==1:
                    opposition=self.rest[bi,:3,:3].T@(-sign*B[:,1])
                    adduction=self.rest[bi,:3,:3].T@(sign*B[:,2])
                    rot=axis_rotation(opposition,p[19])@axis_rotation(adduction,p[20])@axis_rotation(local_hinge,p[21])
                else:rot=axis_rotation(local_hinge,p[20+joint])
                self.apply_joint(mats,name,rot)
            info[side]={'wrist':W.tolist(),'shoulder_support':S.tolist(),'elbow_support':E.tolist(),
                'forearm_roll_radians':roll,'wrist_anatomical_basis':RH.tolist(),
                'asset_support_only_not_scene_shoulder_reconstruction':True}
        from bind_frame_correction import correct_support_bind
        mats,binding=correct_support_bind(mats,info,self)
        for side in info:info[side]['native_bind_frame_mapping']=binding[side]
        return mats,info
