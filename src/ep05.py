"""WILLFORGE EP05 Boxing — reconstructed evaluator, NOT original R02 source.
Counter anchors and chapters derived from saved R02 review, motion authored
using original EP01/EP04 rig dimensions. No reference frame is used as artwork.
"""
from src.recovery_motion import *
STARTS=(0.,15.5,24.5,35.5)
SKILLS={1:('FIRST ROUND','JAB / CROSS','FAST COMBO'),30:('QUIT','FOOTWORK','COUNTER COMBO'),100:('LEFT','HOOK / CROSS','SLIP AND STRIKE'),365:('LEFT','COMBINATIONS','LIGHTNING COMBO')}
BASES={1:(0,0,0),30:(5,1450,5310),100:(5,4932,18239),365:(5,17130,65249)}
RATES={1:(1.18,1.35,2.18),30:(0,1.21,2.02),100:(0,1.65,2.39),365:(0,1.55,2.87)}
def cadence(name,day,t):
    i=NAMES.index(name)
    return phase(t,RATES[day][i],0.08 if i==0 else .21,offset=i*.5,tempo=.021 if day==1 and i==2 else 0)
def counter(name,day,t):
    i=NAMES.index(name);q=cadence(name,day,t)
    return BASES[day][i]+(min(5,int(q)) if i==0 and day==1 else 0 if i==0 else int(q))
def boxing(name,day,t):
    idx=NAMES.index(name);q=cadence(name,day,t);num=int(q);u=q-num
    # Each integer phase completes a punch and returns to the guard.
    extension=smooth((u-.08)/.20)*(1-smooth((u-.39)/.46))
    load=.5-.5*cos(2*pi*u)
    step=sin(2*pi*q*.5)
    sway=(5+5*(day>=30))*step
    if day>=100:sway+=15*sin(2*pi*q*.5+.7)*(1-extension)
    root=(sway+11*extension,SOLE-143+12*load+3*sin(2*pi*q+1))
    p=torso(root,.07+.12*extension+(.12*step if day>=100 else 0))
    # One staggered stance, contact fixed during guard. Forward foot pivots
    # only in the footwork chapters with continuous displacement.
    for k,dx in [('l',-37),('r',31)]:
        swing=0
        if day>=30:
            swing=6*sin(2*pi*q*.5+(pi if k=='l' else 0))
        leg(p,k,(dx+swing,SOLE),1)
    active='r' if num%2==0 else 'l'
    for k in SIDES:
        s=p['shoulder_'+k]
        # Guard target just in front of chin, bent elbow behind hand.
        guard=add(s,(52 if k=='r' else 45,-24 if k=='r' else -13))
        if k==active:
            # Reach keeps wrist within exact two-bone chain; hook trajectory
            # changes height/arc rather than accelerating a single pose.
            reach=add(s,(146,(-4 if num%3 else -29)))
            if day>=100 and num%3==1:
                reach=add(s,(119,-61+39*sin(pi*u)))
            if day==365 and num%4==3:reach=add(s,(128,-45))
            aim(p,k,blend(guard,reach,extension),-1)
        else:aim(p,k,guard,-1)
    return record(name,SKILLS[day][idx],p,('ankle_l','ankle_r'),gloves=True,impact=(.27<=u<.34),phase=q)
def actor(name,day,t):
    if name=='motivation':
        if day>=100:return None
        if day==30:
            if t>=2.8:return None
            p=turn_walk(t)
            return record(name,'WALK AWAY',p,phone=False,turned=t>=.38)
        if counter(name,1,t)>=5:
            a,b=0.,t
            for _ in range(24):
                m=(a+b)/2
                if counter(name,1,m)>=5:b=m
                else:a=m
            old=boxing(name,1,b)['world'];u=smooth((t-b)/.65)
            p=pose_blend(old,rest_pose(t),u)
            return record(name,'FIRST ROUND',p,() if u<1 else ('ankle_l','ankle_r'),gloves=u<.7)
    return boxing(name,day,t)
def evaluate_frame(n): return frame(n,STARTS,actor,counter)
if __name__=='__main__':
    from tools.audit_recovery import run
    run('05')
