"""EP05 direction-aware motion primitives. Screen-right is heading 0°.
Head, chest, pelvis and foot headings are explicit independent channels;
walking starts only after all four have reached the new heading.
"""
from src.recovery_motion import *
TURN_DURATION=.72
def mirror(p):
    return {k:(-x,y) for k,(x,y) in p.items()}
def idle_right():
    p=torso((0,SOLE-158),.05)
    for k,dx in [('l',-18),('r',18)]:leg(p,k,(dx,SOLE))
    for k in SIDES:aim(p,k,add(p['shoulder_'+k],(-5 if k=='l' else 8,149)),1)
    return p
def phone_right():
    p=idle_right()
    aim(p,'r',add(p['shoulder_r'],(46,34)),-1)
    return p
def walk_right(t,phone=False):
    # Constant-direction steps built by IK; no mirrored knee/foot mismatch.
    stride=65.28;period=.68
    q=t/period
    p=torso((0,SOLE-151+2*cos(4*pi*q)),.10)
    for i,k in enumerate(SIDES):
        u=(q+i*.5)%1
        if u<.60:dx=stride/2-stride*u/.60;dy=0.
        else:
            w=(u-.60)/.40;dx=lerp(-stride/2,stride/2,smooth(w));dy=-26*sin(pi*w)
        leg(p,k,(dx,SOLE+dy),1)
        if phone and k=='r':aim(p,k,add(p['shoulder_'+k],(48,34)),-1)
        else:arm(p,k,pi/2-.34*sin(2*pi*(q+i*.5)),pi/2-.25*sin(2*pi*(q+i*.5)))
    return p
def depart(t,initial_x=0):
    # Turn in place: head leads, upper torso follows, pelvis & steps finish.
    # All x-projection uses one common facing transform per rigid group rather
    # than multiplying a blended whole figure by cos(theta).
    if t<=TURN_DURATION:
        h=smooth(t/.52)*pi
        c=smooth((t-.07)/.52)*pi
        b=smooth((t-.12)/.53)*pi
        f=smooth((t-.17)/.55)*pi
        base=phone_right()
        p={};root=base['pelvis']
        # chest and pelvis project as a connected chain; neck follows chest.
        p['pelvis']=root
        for k in ('chest','neck','head'):
            x,y=base[k];p[k]=(root[0]+(x-root[0])*cos(c),y)
        for side in SIDES:
            hip=base['hip_'+side];p['hip_'+side]=(root[0]+(hip[0]-root[0])*cos(b),hip[1])
            # turn step clears ground briefly, then heels replant facing left
            ax,ay=base['ankle_'+side];lift=14*sin(pi*smooth((t-(.24 if side=='l' else .36))/.27))
            destination=(ax*cos(f),ay-lift)
            p['knee_'+side],p['ankle_'+side]=ik(p['hip_'+side],destination,84,84,1 if cos(f)>=0 else -1)
            for key in ('shoulder','elbow','wrist'):
                k=key+'_'+side;x,y=base[k];p[k]=(p['chest'][0]+(x-base['chest'][0])*cos(c),y)
        p={k:(x+initial_x,y) for k,(x,y) in p.items()}
        return p,dict(head_yaw=h,torso_yaw=c,pelvis_yaw=b,foot_yaw=f,turned=t>=TURN_DURATION,velocity=0.)
    w=t-TURN_DURATION
    p=mirror(walk_right(w,True))
    # Blend initial gait from left-facing stationary phone pose.
    p=pose_blend(mirror(phone_right()),p,smooth(w/.20)) if w<.20 else p
    # The joint chains from pose_blend preserve lengths; walking starts only now.
    dx=initial_x-160*w
    return {k:(x+dx,y) for k,(x,y) in p.items()},dict(head_yaw=pi,torso_yaw=pi,pelvis_yaw=pi,foot_yaw=pi,turned=True,velocity=-160.)
def entry(t):
    p=walk_right(t,False);dx=-115+160*t
    return {k:(x+dx,y) for k,(x,y) in p.items()},dict(head_yaw=0.,torso_yaw=0.,pelvis_yaw=0.,foot_yaw=0.,turned=False,velocity=160.)
def final_pose(name,contact=True):
    p=torso((8,SOLE-137),.29) if contact else torso((1,SOLE-154),.08)
    for k,dx in [('l',-62),('r',39)]:leg(p,k,(dx,SOLE),1)
    # guard remains high through follow-through; no hands on hip, floor or back.
    aim(p,'r',add(p['shoulder_r'],(151,-12 if name=='obsession' else 9) if contact else (52,-19)),-1)
    aim(p,'l',add(p['shoulder_l'],(42,-22)),-1)
    return p
