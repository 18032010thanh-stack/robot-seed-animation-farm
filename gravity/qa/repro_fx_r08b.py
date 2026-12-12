"""Authored chalk/pressure effects for actual source frames8058–8117.

The timing audit is qa/rise_timing.md. This evaluates geometry from explicit
paths and deterministic trajectories. Source frames are never render inputs.
"""
import math
import random
from head_native import draw_chalk_path,draw_force_label,_flatten


def clamp(x):return max(0,min(1,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)

LEFT_BONE=[401,286,(399,282,396,282,396,286),(394,290,398,292,402,290),
    (419,304),(422,307,423,310,425,311),(428,312,430,308,427,305),
    (430,305,430,302,427,301),(424,302,425,305,423,304),(406,288),
    (405,283,401,282,401,286),'Z']
RIGHT_BONE=[451,301,(447,294,444,299,446,307),(448,316,451,318,455,314),
    (460,309,462,308,467,307),(490,300,513,294,528,291),
    (531,293,535,296,538,292),(541,288,537,286,536,283),
    (539,279,536,274,533,274),(529,272,528,278,528,281),
    (507,285,480,292,457,298),(455,297,453,298,451,301),'Z']
HIP_CIRCLE=[445,290,(445,294,442,297,438,297),(434,297,431,293,431,289),
    (431,285,435,282,439,283),(443,283,445,286,445,290),'Z']
SMALL_CIRCLE=[431,307,(432,310,429,312,427,310),(425,308,427,305,429,305),
    (430,305,431,306,431,307),'Z']
ARROW_L=[416,216,(415,233,416,253,415,265)]
ARROW_R=[494,216,(493,236,495,254,494,269)]


def _particles(p,frame):
    if not 8071<=frame<=8097:return
    rng=random.Random(8071)
    bone_points=_flatten(LEFT_BONE)[0]+_flatten(RIGHT_BONE)[0]
    arrow_points=_flatten(ARROW_L)[0]+_flatten(ARROW_R)[0]
    batches=[[],[],[]]
    # Three populations stay in the cloth, rise into the arrows and collect
    # around the label. The source cloud grows in brightness/size before its
    # fragments join; it is not a fixed sparse sprinkle of identical points.
    for i in range(310):
        if i<175:
            birth=8070+rng.uniform(0,5);end=8089+rng.uniform(0,4)
            target=bone_points[rng.randrange(len(bone_points))]
            arrival=end
        elif i<240:
            birth=8072+rng.uniform(0,5);end=8093+rng.uniform(0,4)
            target=arrow_points[rng.randrange(len(arrow_points))]
            arrival=8088+rng.uniform(0,5)
        else:
            birth=8073+rng.uniform(0,7);end=8094+rng.uniform(0,4)
            target=(rng.uniform(434,488),rng.uniform(178,202))
            arrival=8083+rng.uniform(0,5)
        start=(rng.uniform(395,539),rng.uniform(276,317))
        radius=rng.uniform(.26,1.08)
        phase=rng.uniform(0,2*math.pi)
        if frame<birth or frame>end:continue
        u=clamp((frame-birth)/(arrival-birth))
        t=u**1.35 if i<175 else smooth(u)
        scatter=1-t
        x=start[0]*(1-t)+target[0]*t+scatter*math.sin(phase+u*5)*9
        y=start[1]*(1-t)+target[1]*t+scatter*math.cos(phase+u*4)*7
        r=radius*(.18+.82*smooth((frame-8071)/11))
        r*=min(1,(end-frame)*1.4)*min(1,(frame-birth)*1.4)
        contour=[(x-r*.85,y-r*.42),(x-r*.22,y-r),(x+r*.62,y-r*.72),
                 (x+r,y+r*.10),(x+r*.32,y+r*.87),(x-r*.68,y+r*.64)]
        batches[i%3].extend([((x,y),contour[j],contour[(j+1)%6]) for j in range(6)])
    a,b,c,d,e,f=p.c.matrix
    def transform(v):return a*v[0]+c*v[1]+e,b*v[0]+d*v[1]+f
    for tri,col in zip(batches,['eef2f6ef','f9fbffff','d8e0efde']):
        if tri:p._emit([tuple(transform(v) for v in t) for t in tri],col,p.c.matrix,p.c.clips,'chalk_dust')


def _windows(frame,seeds,complete=8092):
    """Expand observed separated chalk fragments along a stable final path."""
    if frame>=complete:return None
    out=[]
    for centre,onset,radius in seeds:
        if frame<=onset:continue
        r=radius*smooth((frame-onset)/(complete-onset))
        lo,hi=centre-r,centre+r
        if lo<0:out.append((1+lo,1));lo=0
        if hi>1:out.append((0,hi-1));hi=1
        out.append((lo,hi))
    return out


def _pressure(p,frame):
    if not 8100<=frame<=8114:return
    # The actual source streaks first cross the lower torso and then settle
    # at the contact around8107. Their endpoints differ; no four static ticks.
    streaks=[(381.0,8102,299,350,6.5),(384.5,8103,308,353,8),
             (389.0,8102,290,350,11),(404.0,8101,285,348,8.5),
             (412.0,8103,314,352,12),(420.0,8102,299,351,12.5),
             (500.5,8100,272,350,8),(507.0,8102,292,353,9.5),
             (514.0,8101,279,350,11),(519.0,8103,309,352,12),
             (524.0,8103,300,354,9)]
    fade=1-smooth((frame-8110)/5)
    for i,(x,birth,start,end,length) in enumerate(streaks):
        if frame<birth:continue
        travel=clamp((frame-birth)/(8107-birth))
        y=start+(end-start)*travel
        # Early moving marks are brighter; the late contact cluster fades.
        alpha=fade*(.75 if frame<=8107 else .58)*(1 if i%3 else .72)
        color='e7e0d8'+f'{round(alpha*255):02x}'
        p.line([x,y,(x+.10,y+length)],color,.47 if i%2 else .58)


def draw_rise_fx(p,frame):
    if not 8058<=frame<=8117:raise ValueError('Effect belongs to source8058–8117')
    _particles(p,frame)
    if frame>=8085:
        tones=('e2e7f0','fafcfd','bac5d9','dbe3f0')
        left=_windows(frame,[(.03,8084.5,.22),(.49,8086,.27),(.83,8087,.28)])
        right=_windows(frame,[(.22,8088,.35),(.42,8084.5,.20),(.59,8084.2,.20),(.70,8084.8,.20),(.06,8088.5,.20)])
        circle=_windows(frame,[(.56,8086,.52)],8091)
        draw_chalk_path(p,LEFT_BONE,2.05,seed=118,reveal_windows=left,tones=tones)
        draw_chalk_path(p,RIGHT_BONE,2.15,seed=119,reveal_windows=right,tones=tones)
        draw_chalk_path(p,HIP_CIRCLE,1.95,seed=120,reveal_windows=circle,tones=tones)
        draw_chalk_path(p,SMALL_CIRCLE,1.25,seed=121,reveal_windows=circle,tones=tones)
    if frame>=8090:
        draw_force_label(p,432,202,'×50',34,source_frame=frame)
        shaft=smooth((frame-8089)/6)
        head=smooth((frame-8094)/4)
        draw_chalk_path(p,ARROW_L,1.95,seed=125,progress=shaft)
        draw_chalk_path(p,ARROW_R,1.95,seed=126,progress=shaft)
        draw_chalk_path(p,[410,258,(415,265),(421,258)],1.7,seed=127,progress=head)
        draw_chalk_path(p,[489,262,(494,269),(500,261)],1.7,seed=128,progress=head)
    _pressure(p,frame)
