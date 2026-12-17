"""Shared procedural recovery utilities. Original EP01/EP04 dimensions.
These functions are NEW, not recovered source from the inaccessible R02 commits.
Screen coordinates in native 1080x1920 canvas; y increases downward.
"""
from math import sin,cos,pi,hypot,atan2
from src.motion import HEAD_RADIUS,LINE_WIDTH,UPPER_ARM,LOWER_ARM,CENTRES,FULL_CHAINS,clamp,smooth
from src.ep04 import add,v,dist,ang,mixang,standing
FPS=60
N_FRAMES=3000
SOLE=1559.
GROUND=1570.
DAYS=(1,30,100,365)
NAMES=tuple(CENTRES)
SIDES=('l','r')
def lerp(a,b,u): return a+(b-a)*u
def blend(a,b,u):return tuple(lerp(x,y,u) for x,y in zip(a,b))
def ik(origin,target,l1,l2,branch):
    dx,dy=target[0]-origin[0],target[1]-origin[1]
    d=hypot(dx,dy)
    if d<1e-7:dx,dy,d=0,1,1
    if not abs(l1-l2)+1e-4<d<l1+l2-1e-4:
        new=min(l1+l2-1e-4,max(abs(l1-l2)+1e-4,d))
        dx,dy=dx*new/d,dy*new/d;d=new
        target=add(origin,(dx,dy))
    ex,ey=dx/d,dy/d
    a=(l1*l1-l2*l2+d*d)/(2*d);h=max(0,l1*l1-a*a)**.5
    elbow=(origin[0]+a*ex+branch*h*ey,origin[1]+a*ey-branch*h*ex)
    return elbow,target
def torso(root,lean):
    # lean positive: head/chest in front of pelvis (right).
    axis=(sin(lean),-cos(lean))
    s=add(root,(92*axis[0],92*axis[1]))
    n=add(s,(12*axis[0],12*axis[1]))
    h=add(s,(50*axis[0],50*axis[1]))
    p=dict(pelvis=root,chest=s,neck=n,head=h)
    for k,o in [('l',-6),('r',6)]:
        p['hip_'+k]=add(root,(o,0));p['shoulder_'+k]=add(s,(o,0))
    return p
def leg(p,k,ankle,front=1):
    p['knee_'+k],p['ankle_'+k]=ik(p['hip_'+k],ankle,84,84,front)
def arm(p,k,elbow_angle,forearm_angle):
    p['elbow_'+k]=add(p['shoulder_'+k],v(elbow_angle,UPPER_ARM))
    p['wrist_'+k]=add(p['elbow_'+k],v(forearm_angle,LOWER_ARM))
def aim(p,k,w,branch=-1):
    p['elbow_'+k],p['wrist_'+k]=ik(p['shoulder_'+k],w,UPPER_ARM,LOWER_ARM,branch)
def record(name,state,p,contacts=(),phone=False,**extra):
    pts={k:(CENTRES[name]+.76*x,y) for k,(x,y) in p.items()}
    a=dict(name=name,state=state,points=pts,world=p,chains=FULL_CHAINS,head_radius=HEAD_RADIUS,line_width=LINE_WIDTH,contacts=list(contacts),phone={'visible':phone},strain=0.,ground_contact=bool(contacts))
    if phone:a['phone'].update(center=(pts['wrist_r'][0]+9,pts['wrist_r'][1]-10),size=(32,49),angle=18)
    a.update(extra)
    return a
def rest_pose(t):
    p=torso((-10.,SOLE-158),.06)
    for k,dx in [('l',-16),('r',16)]:
        leg(p,k,(dx,SOLE))
    arm(p,'l',pi/2+.16,pi/2-.12)
    arm(p,'r',pi/2-.27,-.92)
    return p
def pose_blend(a,b,u):
    """Blend joint angles and root, preserving chain lengths."""
    root=blend(a['pelvis'],b['pelvis'],u)
    th=mixang(ang(a['pelvis'],a['chest']),ang(b['pelvis'],b['chest']),u)
    p=torso(root,th+pi/2)
    for k in SIDES:
        for st,mid,en,l1,l2 in [('hip','knee','ankle',84,84),('shoulder','elbow','wrist',77,78)]:
            j,m,e=(x+'_'+k for x in (st,mid,en))
            p[m]=add(p[j],v(mixang(ang(a[j],a[m]),ang(b[j],b[m]),u),l1))
            p[e]=add(p[m],v(mixang(ang(a[m],a[e]),ang(b[m],b[e]),u),l2))
    rise=max(0,max(y-SOLE for x,y in p.values()))
    return {k:(x,y-rise) for k,(x,y) in p.items()}
def turn_walk(t):
    # Start from forward-facing pose and rotate silhouette in 0.38s;
    # do not translate backwards before the turn.
    u=smooth(t/.38)
    base=rest_pose(t)
    if t<=.38:
        root=base['pelvis'][0];s=cos(pi*u)
        # Continuous projection of turning in depth.
        return {k:(root+(x-root)*s,y) for k,(x,y) in base.items()}
    w=t-.38
    gait=standing(-10-166*w,w,True)
    mirrored={k:(2*base['pelvis'][0]-x-166*w,y) for k,(x,y) in base.items()}
    # The turn's projected pose and initial stride are bridged, not popped.
    return {k:blend(mirrored[k],gait[k],smooth(w/.32)) for k in gait}
def phase(t,mean,amp=.15,offset=0.,tempo=0.):
    # Integrated continuously varying rate, never 3/4 repetitions then a dead pause.
    # A bounded oscillation perturbs cadence without discontinuities or zero velocity.
    return max(0.,t*mean+amp*(sin(2*pi*t/3.7+offset)-sin(offset))+tempo*t*t/2)
def count_curve(t,anchors):
    # Piecewise-linear phase reconstructed from observed second-scale counter values.
    # Event thresholds are integer crossings of the same phase that drives motion.
    if t<=0:return float(anchors[0])
    i=min(int(t),len(anchors)-2);f=t-i
    return lerp(anchors[i],anchors[i+1],f)
def chapter(n,starts):
    t=n/FPS
    idx=max(i for i,a in enumerate(starts) if t>=a)
    return t,DAYS[idx],t-starts[idx]
def frame(n,starts,actor_func,counter_func):
    assert 0<=n<N_FRAMES
    t,day,local=chapter(n,starts)
    actors=[a for name in NAMES if (a:=actor_func(name,day,local)) is not None]
    alpha=smooth(t/.22);cards=[]
    for i,start in enumerate(starts[1:],1):
        if start-.52<=t<start:
            alpha=min(alpha,1-smooth((t-start+.52)/.24))
            cards=[dict(text=f'{DAYS[i]} DAYS LATER',alpha=smooth((t-start+.32)/.12))]
        if start<=t<start+.38:
            alpha=min(alpha,smooth((t-start)/.38))
            cards=[dict(text=f'{DAYS[i]} DAYS LATER',alpha=1-smooth((t-start)/.38))]
    return dict(time=t,day=day,local=local,actors=actors,counters={k:counter_func(k,day,local) for k in NAMES},scene_alpha=alpha,cards=cards,weather='snow' if day==365 else 'rain' if day==100 else 'none')
