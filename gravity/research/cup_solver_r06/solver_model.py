"""Private coupled cup/hand/arm model. No bpy, image input or rendering.

All deforming points use the exported native R06 rest matrices and skin weights.
The reduced solve uses stable real distal-pad patches; exact subdivided surfaces
are evaluated separately in Blender. Infeasible IK is clamped and remains FAIL.
"""
from pathlib import Path
import json,math
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parent
FRAMES=np.arange(7954,7995)
TRAIN=(7954,7964,7969,7974,7994)
HOLDOUT=(7959,7984)
POSE_KNOTS=np.array(TRAIN)
ROT_KNOTS=np.array((7954,7969,7994))

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)

def rx(a):
    a=np.asarray(a);o=np.zeros(a.shape+(3,3));c=np.cos(a);s=np.sin(a)
    o[...,0,0]=1;o[...,1,1]=c;o[...,1,2]=-s;o[...,2,1]=s;o[...,2,2]=c
    return o

def ry(a):
    a=np.asarray(a);o=np.zeros(a.shape+(3,3));c=np.cos(a);s=np.sin(a)
    o[...,1,1]=1;o[...,0,0]=c;o[...,0,2]=s;o[...,2,0]=-s;o[...,2,2]=c
    return o

def rz(a):
    a=np.asarray(a);o=np.zeros(a.shape+(3,3));c=np.cos(a);s=np.sin(a)
    o[...,2,2]=1;o[...,0,0]=c;o[...,0,1]=-s;o[...,1,0]=s;o[...,1,1]=c
    return o

def frame_basis(y,preferred):
    y=unit(y);x=preferred-y*np.sum(preferred*y,axis=-1,keepdims=True)
    fallback=np.broadcast_to(np.array([0.,0.,1.]),x.shape)
    fallback=fallback-y*np.sum(fallback*y,axis=-1,keepdims=True)
    bad=np.linalg.norm(x,axis=-1)<1e-7;x[bad]=fallback[bad]
    x=unit(x);return np.stack((x,y,unit(np.cross(x,y))),axis=-1)

def midpoint_rotation(a,b):
    qa=Rotation.from_matrix(a).as_quat();qb=Rotation.from_matrix(b).as_quat()
    qb=np.where((np.sum(qa*qb,axis=-1)<0)[:,None],-qb,qb)
    return Rotation.from_quat(unit(qa+qb)).as_matrix()

def point_triangle_distance(points,triangles):
    """Exact unsigned closest distance, batch points against one fixed mesh."""
    a,b,c=triangles[:,0],triangles[:,1],triangles[:,2]
    e=b-a;f=c-a;n=np.cross(e,f);nn=np.sum(n*n,axis=1)
    w=points[:,None,:]-a[None,:,:]
    plane=np.sum(w*n[None,:,:],axis=2)
    projected=w-n[None,:,:]*(plane/np.maximum(nn,1e-18))[...,None]
    ee=np.sum(e*e,axis=1);ff=np.sum(f*f,axis=1);ef=np.sum(e*f,axis=1)
    de=np.sum(projected*e,axis=2);df=np.sum(projected*f,axis=2)
    determinant=ee*ff-ef*ef
    u=(de*ff-df*ef)/np.maximum(determinant,1e-18)
    v=(df*ee-de*ef)/np.maximum(determinant,1e-18)
    inside=(u>=0)&(v>=0)&(u+v<=1)&(nn>1e-18)
    best=np.where(inside,plane*plane/np.maximum(nn,1e-18),np.inf)
    for p,q in ((a,b),(b,c),(c,a)):
        d=q-p;wd=points[:,None,:]-p
        t=np.clip(np.sum(wd*d,axis=2)/np.maximum(np.sum(d*d,axis=1),1e-18),0,1)
        dist=np.sum((wd-t[...,None]*d)**2,axis=2)
        best=np.minimum(best,dist)
    return np.sqrt(np.min(best,axis=1))

class CoupledModel:
    def __init__(self):
        self.data=np.load(ROOT/'anatomy_inputs.npz')
        self.inputs=json.loads((ROOT/'scene_inputs.json').read_text())
        self.meta=self.inputs['metadata'];self.states=self.inputs['states']
        self.names=self.meta['bone_names'];self.idx={n:i for i,n in enumerate(self.names)}
        self.base=self.data['baseline_bone_world'];self.rest=self.data['rest_matrices']
        self.head=self.data['head_centres'];self.radius=self.meta['head_radius']
        self.C=np.array([s['camera']['position'] for s in self.states])
        self.right=np.array([s['camera']['right'] for s in self.states])
        self.up=np.array([s['camera']['up'] for s in self.states])
        self.forward=np.array([s['camera']['forward'] for s in self.states])
        self.focal=1920*self.states[0]['camera']['lens_mm']/36.
        self.initial_positions=np.array([self.states[f-7954]['bowl_position'] for f in TRAIN])
        self.actor_yaw=np.array([s['actor_transform']['yaw_z'] for s in self.states])
        self.grasp=np.array([s['bowl']['grasp_weight'] for s in self.states])
        self.active=self.grasp>.7
        self.acquire=np.clip(self.grasp/.70304,0,1)
        self.acquire=self.acquire**2*(3-2*self.acquire)
        self.obs={r['frame']:r for r in json.loads((ROOT/'source_targets.json').read_text())['frames']}
        self.bv=self.data['bowl_vertices'];self.bt=self.bv[self.data['bowl_triangles']]
        profile=np.asarray(self.meta['bowl_profile'])[3:11]
        self.profile_z=profile[:,1]-.003;self.profile_r=profile[:,0];self.profile_mix=profile[:,2]
        self.hand={}
        self.definition=[]
        for side,suffix in [('l','L'),('r','R')]:
            h={};h['basis']=self.data['hand_'+side+'_basis'];h['wrist']=self.data['hand_'+side+'_rest_wrist']
            h['v']=self.data['hand_'+side+'_vertices'];h['w']=self.data['hand_'+side+'_weights']
            vh=np.c_[h['v'],np.ones(len(h['v']))]
            weighted=np.einsum('bij,vj->bvi',self.data['rest_inverse'],vh)*h['w'].T[:,:,None]
            digitcols=[self.idx[n] for n in self.names if n.startswith('finger') and n.endswith('.'+suffix)]
            finger_ids=np.where(h['w'][:,digitcols].sum(axis=1)>.65)[0]
            allhandcols=[self.idx[n] for n in self.names if n.startswith(('finger','thumb.','hand.')) and n.endswith('.'+suffix)]
            hand_ids=np.where(h['w'][:,allhandcols].sum(axis=1)>.65)[0]
            collision_ids=hand_ids[np.linspace(0,len(hand_ids)-1,64).astype(int)]
            groups=self.meta['hand_objects'][side]
            pointsets=[groups['stable_distal_patch_vertices'][str(i)] for i in range(1,5)]
            pointsets+=[finger_ids.tolist(),groups['semantic_pad_vertices']['GravityPadPalm'],
                        groups['semantic_pad_vertices']['GravityPadThumb']]
            pointsets += [[int(i)] for i in collision_ids]
            h['pointsets']=pointsets
            h['skin_points']=np.stack([weighted[:,ids,:].mean(axis=1) for ids in pointsets],axis=1)
            h['skin_vertices']=weighted
            h['restR']=np.einsum('ij,bjk->bik',h['basis'].T,self.rest[:,:3,:3])
            h['localheads']=(self.data['rest_heads']-h['wrist'])@h['basis']
            h['localdirs']=(self.data['rest_tails']-self.data['rest_heads'])@h['basis']
            self.hand[side]=h

    def unpack(self,x):
        return {'position_delta':x[:15].reshape(5,3),'rotation_delta':x[15:24].reshape(3,3),
                'patch':x[24:28].reshape(2,2),'wrist_angles':x[28:32].reshape(2,2),
                'curl':x[32:40].reshape(2,4),'thumb':x[40:42],
                'poles':x[42:48].reshape(2,3),'scale':float(x[48])}

    def initialize(self,hypothesis):
        x=np.zeros(49);low=np.full(49,-np.inf);high=np.full(49,np.inf)
        low[:15]=-.85;high[:15]=.85
        # Shared pose at three knots; rotation is physically 3D, not a pixel deformation.
        low[15:24]=np.tile([-.85,-.85,-.8],3);high[15:24]=np.tile([.85,.85,.8],3)
        x[24:28]=[-math.pi/2-.56,.055,-math.pi/2+.56,.055]
        low[24:28]=[-math.pi+.08,-.012,-math.pi/2+.05,-.012]
        high[24:28]=[-math.pi/2-.05,.110,-.08,.110]
        x[28:32]=[0.,-.35,0.,-.35];low[28:32]=[-.7,-1.0,-.7,-1.0];high[28:32]=[.7,.7,.7,.7]
        x[32:40]=.35;low[32:40]=0.;high[32:40]=1.15
        x[40:42]=.25;low[40:42]=0.;high[40:42]=.9
        low[42:48]=-2.6;high[42:48]=2.6
        x[48]=1.;low[48]=1.;high[48]=1.
        # Both initializations start on the head-behind-bowl ordering required
        # only after withdrawal; the initial pose is behind the head flank.
        for k,f in enumerate(TRAIN):
            i=f-7954;direction=unit(self.initial_positions[k]-self.C[i])
            amount={7954:.20,7964:.45,7969:-.52,7974:-.13,7994:0.}[f]
            x[k*3:k*3+3]=direction*amount
        if hypothesis=='H1_GLOBAL_SCALE':
            x[48]=.86;low[48]=.70;high[48]=1.10
            # One global size hypothesis, not per-frame resizing.
            for k,f in enumerate(TRAIN):
                i=f-7954;old=self.initial_positions[k]+x[k*3:k*3+3]
                x[k*3:k*3+3]=self.C[i]+.86*(old-self.C[i])-self.initial_positions[k]
        return x,low,high

    def project(self,points):
        # points: frame x point x xyz
        d=points-self.C[:,None,:]
        z=np.einsum('fpi,fi->fp',d,self.forward)
        return np.stack((960+self.focal*np.einsum('fpi,fi->fp',d,self.right)/z,
                         540-self.focal*np.einsum('fpi,fi->fp',d,self.up)/z),axis=-1)

    def outer(self,z,angle):
        rr=np.interp(z,self.profile_z,self.profile_r)
        mix=np.interp(z,self.profile_z,self.profile_mix)
        sector=math.pi/4;local=(angle+sector/2)%sector-sector/2
        rr=rr*(1+mix*(1/np.cos(local)-1))
        return np.array([rr*np.cos(angle),rr*np.sin(angle),z])

    def radial_gap(self,p,scale):
        z=p[...,2]/scale;theta=np.arctan2(p[...,1],p[...,0]);zc=np.clip(z,self.profile_z[0],self.profile_z[-1])
        rr=np.interp(zc,self.profile_z,self.profile_r)
        mix=np.interp(zc,self.profile_z,self.profile_mix)
        local=(theta+math.pi/8)%(math.pi/4)-math.pi/8
        rr*=1+mix*(1/np.cos(local)-1)
        radial=np.linalg.norm(p[...,:2],axis=-1)-scale*rr
        outside=(z<self.profile_z[0])|(z>self.profile_z[-1])
        # Approximate signed outer-wall gap used only by the optimization.
        return np.where(outside,np.sqrt(radial**2+(scale*(z-zc))**2),radial)

    def hand_local(self,side,curls,thumb):
        h=self.hand[side];suffix=side.upper();n=len(FRAMES)
        mats=np.zeros((n,len(self.names),4,4));mats[:,:,3,3]=1.
        hi=self.idx['hand.'+suffix];mats[:,hi,:3,:3]=h['restR'][hi]
        for digit in range(1,5):
            pos=np.broadcast_to(h['localheads'][self.idx[f'finger{digit}.1.{suffix}']],(n,3)).copy()
            for j,gain in enumerate((.65,1.,1.3),1):
                ix=self.idx[f'finger{digit}.{j}.{suffix}'];rot=rx(curls[digit-1]*gain*self.acquire)
                mats[:,ix,:3,:3]=rot@h['restR'][ix];mats[:,ix,:3,3]=pos
                pos=pos+np.einsum('fij,j->fi',rot,h['localdirs'][ix])
        pos=np.broadcast_to(h['localheads'][self.idx['thumb.1.'+suffix]],(n,3)).copy()
        sign=-1. if side=='l' else 1.
        for j,gain in enumerate((.5,.8,1.),1):
            ix=self.idx[f'thumb.{j}.{suffix}']
            rot=ry(sign*thumb*gain*self.acquire)@rx(.5*thumb*gain*self.acquire)
            mats[:,ix,:3,:3]=rot@h['restR'][ix];mats[:,ix,:3,3]=pos
            pos+=np.einsum('fij,j->fi',rot,h['localdirs'][ix])
        points=np.einsum('fbij,bkj->fki',mats,h['skin_points'])[:,:,:3]
        return mats,points

    def evaluate(self,x,full=False):
        p=self.unpack(x);scale=p['scale'];n=len(FRAMES)
        B=CubicSpline(POSE_KNOTS,self.initial_positions+p['position_delta'],axis=0,bc_type='natural')(FRAMES)
        angles=CubicSpline(ROT_KNOTS,p['rotation_delta'],axis=0,bc_type='natural')(FRAMES)
        R=rz(self.actor_yaw+angles[:,2])@ry(angles[:,1])@rx(angles[:,0])
        bowl=np.einsum('fij,vj->fvi',R,self.bv*scale)+B[:,None,:]
        hlocal=np.einsum('fji,fj->fi',R,self.head-B)/scale
        headgap=point_triangle_distance(hlocal,self.bt)*scale-self.radius
        pix=self.project(bowl);box=np.c_[pix.min(axis=1),pix.max(axis=1)]
        bones=self.base.copy();hands={};witness=[]
        for si,side in enumerate(('l','r')):
            suffix=side.upper();h=self.hand[side]
            angle,z=p['patch'][si];cb=self.outer(z,angle)*scale
            normal_local=unit(np.array([math.cos(angle),math.sin(angle),-.22]))
            Z=-np.einsum('fij,j->fi',R,normal_local)
            up=np.broadcast_to(np.array([0.,0.,1.]),Z.shape)
            Y=unit(up-Z*np.sum(up*Z,axis=1,keepdims=True));X=unit(np.cross(Y,Z))
            RH=np.stack((X,Y,Z),axis=-1)@rz(p['wrist_angles'][si,0])@rx(p['wrist_angles'][si,1])
            local,localpoints=self.hand_local(side,p['curl'][si],p['thumb'][si])
            contact=B+np.einsum('fij,j->fi',R,cb)
            Wtarget=contact-np.einsum('fij,fj->fi',RH,localpoints[:,1,:])
            baselineW=self.base[:,self.idx['hand.'+suffix],:3,3]
            Wtarget=self.acquire[:,None]*Wtarget+(1-self.acquire[:,None])*baselineW
            shoulder=self.base[:,self.idx['upper_arm.'+suffix],:3,3]
            delta=Wtarget-shoulder;reach=np.linalg.norm(delta,axis=1);direction=unit(delta)
            usable=np.clip(reach,.13001,1.10999);W=shoulder+direction*usable[:,None]
            along=(.62**2-.49**2+usable**2)/(2*usable)
            altitude=np.sqrt(np.maximum(0,.62**2-along**2))
            down=np.broadcast_to(np.array([0.,0.,-1.]),direction.shape)
            A=unit(down-direction*np.sum(down*direction,axis=1,keepdims=True));D=np.cross(direction,A)
            phi=CubicSpline(ROT_KNOTS,p['poles'][si],bc_type='natural')(FRAMES)
            elbow=shoulder+direction*along[:,None]+altitude[:,None]*(A*np.cos(phi[:,None])+D*np.sin(phi[:,None]))
            upper=self.idx['upper_arm.'+suffix];fore=self.idx['forearm.'+suffix]
            bones[:,upper,:3,:3]=frame_basis(elbow-shoulder,self.base[:,upper,:3,0]);bones[:,upper,:3,3]=shoulder
            raw=frame_basis(W-elbow,self.base[:,fore,:3,0]);turned=frame_basis(W-elbow,RH[:,:,0])
            bones[:,fore,:3,:3]=raw;bones[:,fore,:3,3]=elbow
            for name,rotation in [('forearm_twist_mid.',midpoint_rotation(raw,turned)),('forearm_twist_end.',turned)]:
                bi=self.idx[name+suffix];bones[:,bi,:3,:3]=rotation;bones[:,bi,:3,3]=elbow
            own=[self.idx[v] for v in self.names if v.startswith(('hand.','finger','thumb.')) and v.endswith('.'+suffix)]
            bones[:,own,:3,:3]=np.einsum('fij,fbjk->fbik',RH,local[:,own,:3,:3])
            translated=np.einsum('fij,fbj->fbi',RH,local[:,own][:,:,:3,3])+W[:,None,:]
            for j,bi in enumerate(own):bones[:,bi,:3,3]=translated[:,j]
            points=np.einsum('fbij,bkj->fki',bones,h['skin_points'])[:,:,:3]
            localbowl=np.einsum('fji,fkj->fki',R,points-B[:,None,:])
            gaps=self.radial_gap(localbowl[:,:4,:],scale)
            collision_gap=np.linalg.norm(points[:,7:,:]-self.head[:,None,:],axis=2)-self.radius
            wrist_flex=np.arccos(np.clip(np.sum(unit(W-elbow)*RH[:,:,1],axis=1),-1,1))
            projected=self.project(points);ew=self.project(np.stack((elbow,W),axis=1))
            wristpx=ew[:,1];elbowpx=ew[:,0];dpx=wristpx-elbowpx
            t=(1080-elbowpx[:,1])/np.where(abs(dpx[:,1])>1e-9,dpx[:,1],1e-9)
            cropx=elbowpx[:,0]+t*dpx[:,0]
            hand={'wrist_target':Wtarget,'wrist_actual':W,'shoulder':shoulder,'elbow':elbow,
                  'reach':reach,'ik_clamp':abs(reach-usable),'wrist_flex_radians':wrist_flex,
                  'points':points,'point_pixels':projected,'pad_proxy_gaps':gaps,
                  'head_clearance_sample':collision_gap,'forearm_pixels':ew,'crop_x':cropx,
                  'forearm_direction_px':unit(dpx),'contact_world':contact,'hand_rotation':RH}
            if full:hand['vertices']=np.einsum('fbij,bvj->fvi',bones,h['skin_vertices'])[:,:,:3]
            hands[side]=hand
        # A source-supported initial left-flank bowl/head occlusion witness.
        leftlocal=-np.einsum('fji,fj->fi',R,self.right);leftlocal[:,2]=0.;leftlocal=unit(leftlocal)
        witnesses=[]
        for i in range(n):
            a=math.atan2(leftlocal[i,1],leftlocal[i,0]);w=self.outer(0.,a)*scale
            witnesses.append(B[i]+R[i]@w)
        witnesses=np.array(witnesses);ray=unit(witnesses-self.C);d=self.head-self.C
        along=np.sum(d*ray,axis=1);perp2=np.sum(d*d,axis=1)-along**2
        inside=self.radius**2-perp2
        headnear=along-np.sqrt(np.maximum(inside,0))
        depth=np.linalg.norm(witnesses-self.C,axis=1)-headnear
        return {'bowl_position':B,'bowl_rotation':R,'bowl_vertices':bowl,'bowl_bbox':box,
                'bowl_pixels':pix,'head_gap':headgap,'bones':bones,'hands':hands,'scale':scale,
                'initial_occlusion_inside_squared':inside,'initial_occlusion_depth':depth,
                'bowl_witness':witnesses}

    def residuals(self,result,x):
        """Normalized image/continuity loss and named hard-constraint slacks."""
        residual=[];groups={};hards=[];names=[]
        def hard(name,value):
            v=np.asarray(value).ravel();hards.extend(v.tolist());names.extend([name]*len(v))
        hard('bowl_head_clearance', (result['head_gap']-.005)/.01)
        for side in ('l','r'):
            h=result['hands'][side]
            hard(side+'_arm_reach_upper',(1.1099-h['reach'][self.active])/.01)
            hard(side+'_arm_reach_lower',(h['reach'][self.active]-.1301)/.01)
            hard(side+'_pad_nonpenetration',(h['pad_proxy_gaps'][self.active,:]+.001)/.01)
            hard(side+'_pad_contact',(.006-h['pad_proxy_gaps'][self.active,:])/.01)
            hard(side+'_hand_head_clearance',(h['head_clearance_sample'][self.active,:].min(axis=1)-.003)/.01)
            hard(side+'_wrist_angle',(math.radians(100)-h['wrist_flex_radians'][self.active])/.1)
            # Source F7994: elbow extents leave the crop; no exact joint position claimed.
            hard(side+'_late_elbow_crop',(h['forearm_pixels'][-1,0,1]-1060.)/30.)
            target_x,tol=(710.,100.) if side=='l' else (1130.,90.)
            hard(side+'_late_crop_x_lower',(h['crop_x'][-1]-(target_x-tol))/tol)
            hard(side+'_late_crop_x_upper',((target_x+tol)-h['crop_x'][-1])/tol)
            direction=np.array([.83,-.56]) if side=='l' else np.array([-.48,-.88])
            hard(side+'_late_forearm_direction',(np.dot(h['forearm_direction_px'][-1],unit(direction))-math.cos(math.radians(24)))/.1)
        hard('source7954_head_over_left_bowl_inside',result['initial_occlusion_inside_squared'][0]/.02)
        hard('source7954_head_over_left_bowl_depth',(result['initial_occlusion_depth'][0]-.005)/.01)
        for f in TRAIN:
            i=f-7954;obs=self.obs[f];box=result['bowl_bbox'][i]
            center=(box[:2]+box[2:])*.5
            center_target=np.asarray(obs['cup']['estimated_center_px']);unc=obs['cup']['center_uncertainty_px']
            residual.extend(((center-center_target)/unc).tolist())
            # Full box is inferred; rightmost gold edge is visible at every train key.
            hard(f'source{f}_visible_right_edge_lower',(box[2]-obs['cup']['visible_bbox_px'][2]+18)/18)
            hard(f'source{f}_visible_right_edge_upper',(obs['cup']['visible_bbox_px'][2]+18-box[2])/18)
            hard(f'source{f}_minimum_visible_bowl_width',((box[2]-box[0])-(obs['cup']['visible_bbox_px'][2]-obs['cup']['visible_bbox_px'][0])+12)/20)
            residual.append((box[3]-obs['cup']['estimated_full_bbox_px'][3])/obs['cup']['bottom_uncertainty_px'])
            for side,label in [('l','screen_far_visible_finger_cluster_center_px'),('r','screen_near_visible_finger_cluster_center_px')]:
                target=obs['hands'][label]
                if target is not None:
                    projected=result['hands'][side]['point_pixels'][i,4]
                    residual.extend(((projected-target)/15.).tolist())
        # Coupled continuous world trajectory. No extra observations invented between keys.
        residual.extend((np.diff(result['bowl_position'],n=2,axis=0)/.014).ravel().tolist())
        for side in ('l','r'):
            residual.extend((np.diff(result['hands'][side]['wrist_actual'],n=2,axis=0)/.018).ravel().tolist())
        residual.extend((x[:15]/1.8).tolist())
        residual.extend((x[15:24]/3.).tolist())
        return np.asarray(residual),np.asarray(hards),names
