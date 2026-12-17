"""WILLFORGE EP06 Squats — reconstruction, not original R02 commit.
Four chapter skills from actual R02 review. Fixed-length projected IK;
Day365 obsession tuck jumps and discipline pistol squats are distinct motions.
"""
from src.recovery_motion import *
STARTS=(0.,12.,22.,29.5)
SKILLS={1:('SQUATS','STANDARD','FAST SQUATS'),30:('QUIT','DEEP SQUATS','JUMP SQUATS'),100:('LEFT','SPLIT SQUATS','SWITCH JUMPS'),365:('LEFT','PISTOL SQUATS','TUCK JUMPS')}
BASES={1:(0,0,0),30:(4,1320,4680),100:(4,5200,17400),365:(4,19800,68300)}
RATES={1:(.91,1.40,2.48),30:(0,1.43,1.59),100:(0,1.10,1.58),365:(0,1.23,1.43)}
def cadence(name,day,t):
    i=NAMES.index(name)
    return phase(t,RATES[day][i],.16,offset=.6*i,tempo=.018 if i==2 and day==365 else 0)
def counter(name,day,t):
    i=NAMES.index(name);q=cadence(name,day,t)
    return BASES[day][i]+(min(4,int(q)) if i==0 and day==1 else 0 if i==0 else int(q))
def down_phase(u):
    if u<.49:return smooth(u/.49)
    return 1-smooth((u-.49)/.51)
def squat(name,day,t):
    i=NAMES.index(name);q=cadence(name,day,t);num=int(q);u=q-num
    skill=SKILLS[day][i];depth=down_phase(u)
    airborne= name=='obsession' and day>=30
    jump=0.;d=depth
    if airborne:
        # Load, extend, airborne / tuck, land. One continuous motion per cycle.
        if u<.32:d=smooth(u/.32)
        elif u<.48:d=1-smooth((u-.32)/.16)
        elif u<.88:
            a=(u-.48)/.40;jump=(48 if day==30 else 57 if day==100 else 113)*sin(pi*a)
            d=0.0 if day!=365 else .62*sin(pi*a)
        else:d=.34*sin(pi*(u-.88)/.12)
    h=161-(65 if day==1 else 94 if day==30 else 80 if day==100 else 104)*d
    root=(-26*d,SOLE-h-jump)
    p=torso(root,.03+.46*d)
    for k,dx in [('l',-10),('r',10)]:
        if day==100:
            # Split base and alternate with airborne switch; stable world foot targets.
            side=1 if k=='r' else -1
            if name=='discipline':dx=side*35
            else:
                # Smoothly swap positions during the airborne interval.
                flip=1-2*smooth((u-.48)/.40)
                dx=side*25*((-1)**num)*flip
        if day==365 and name=='discipline' and k=='r':
            # Unweighted leg extends forward during descent; no fictitious contact.
            hp=p['hip_r'];lift=1.92*d
            target=add(hp,(161*sin(lift),161*cos(lift)))
            leg(p,k,(target[0],min(SOLE,target[1])),1)
        elif day==365 and name=='obsession' and jump>0:
            # Explicit tuck: knees raised before extending for landing.
            z=jump/113
            leg(p,k,(dx+50*z,SOLE-jump-46*z),1)
        else:
            leg(p,k,(dx,SOLE-jump),1)
        sh=p['shoulder_'+k]
        # Hands move forward to counterbalance during loading and tuck.
        aim(p,k,add(sh,blend((12,143),(138,8),d)),-1)
    contacts=() if jump>1e-6 else ('ankle_l',) if day==365 and name=='discipline' and d>.03 else ('ankle_l','ankle_r')
    if day==365 and name=='discipline' and d<=.03:contacts=('ankle_l',)
    return record(name,skill,p,contacts,phase=q,airborne=jump>1e-6)
def actor(name,day,t):
    if name=='motivation':
        if day>=100:return None
        if day==30:
            if t>=2.8:return None
            return record(name,'WALK AWAY',turn_walk(t),phone=True,turned=t>=.38)
        if counter(name,1,t)>=4:
            a,b=0.,t
            for _ in range(24):
                m=(a+b)/2
                if counter(name,1,m)>=4:b=m
                else:a=m
            old=squat(name,1,b)['world'];u=smooth((t-b)/.65)
            p=pose_blend(old,rest_pose(t),u)
            return record(name,'SQUATS',p,() if u<1 else ('ankle_l','ankle_r'),phone=u>.85)
    return squat(name,day,t)
def evaluate_frame(n):return frame(n,STARTS,actor,counter)
if __name__=='__main__':
    from tools.audit_recovery import run
    run('06')
