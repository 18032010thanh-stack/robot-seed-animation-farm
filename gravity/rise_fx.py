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
    if not 8071<=frame<=8095:return
    rng=random.Random(8071)
    bone_points=_flatten(LEFT_BONE)[0]+_flatten(RIGHT_BONE)[0]
    arrow_points=_flatten(ARROW_L)[0]+_flatten(ARROW_R)[0]
    batches=[[],[],[]]
    for i in range(96):
        birth=8070+rng.uniform(0,5)
        end=8091+rng.uniform(0,5)
        start=(rng.uniform(397,538),rng.uniform(278,314))
        if i<60:target=bone_points[rng.randrange(len(bone_points))]
        elif i<82:target=arrow_points[rng.randrange(len(arrow_points))]
        else:target=(rng.uniform(434,488),rng.uniform(178,202))
        radius=rng.uniform(.18,.70)
        phase=rng.uniform(0,2*math.pi)
        if frame<birth or frame>end:continue
        u=clamp((frame-birth)/(end-birth));t=smooth(u)
        x=start[0]*(1-t)+target[0]*t+(1-t)*math.sin(phase+u*5)*8
        y=start[1]*(1-t)+target[1]*t+(1-t)*math.cos(phase+u*4)*5
        r=radius*(.6+.4*math.sin(math.pi*u))
        batches[i%3].extend([((x-r,y),(x,y-r*1.7),(x+r,y)),
                             ((x-r,y),(x+r,y),(x,y+r*1.2))])
    a,b,c,d,e,f=p.c.matrix
    def transform(v):return a*v[0]+c*v[1]+e,b*v[0]+d*v[1]+f
    for tri,col in zip(batches,['edf1f0b0','e8edf2d0','d5e2f28f']):
        if tri:p._emit([tuple(transform(v) for v in t) for t in tri],col,p.c.matrix,p.c.clips,'chalk_dust')


def draw_rise_fx(p,frame):
    if not 8058<=frame<=8117:raise ValueError('Effect belongs to source8058–8117')
    _particles(p,frame)
    if frame>=8085:
        reveal=smooth((frame-8084)/8)
        draw_chalk_path(p,LEFT_BONE,1.7,seed=118,progress=reveal)
        draw_chalk_path(p,RIGHT_BONE,1.75,seed=119,progress=reveal)
        draw_chalk_path(p,HIP_CIRCLE,1.7,seed=120,progress=smooth((frame-8086)/5))
        draw_chalk_path(p,SMALL_CIRCLE,1.0,seed=121,progress=smooth((frame-8086)/5))
    if frame>=8090:
        draw_force_label(p,432,202,'×50',34,source_frame=frame)
        shaft=smooth((frame-8089)/6)
        head=smooth((frame-8094)/4)
        draw_chalk_path(p,ARROW_L,1.7,seed=125,progress=shaft)
        draw_chalk_path(p,ARROW_R,1.7,seed=126,progress=shaft)
        draw_chalk_path(p,[410,258,(415,265),(421,258)],1.7,seed=127,progress=head)
        draw_chalk_path(p,[489,262,(494,269),(500,261)],1.7,seed=128,progress=head)
    # Brief vertical pressure/vibration marks observed near the contact. Onset
    # is bounded between8100 and8106; do not claim exact matching until G2.
    if 8101<=frame<=8114:
        alpha=smooth((frame-8100)/5)*(1-smooth((frame-8110)/5))
        color='e0d7c4'+f'{round(alpha*180):02x}'
        for x,y,h in [(391,335,8),(395,338,7),(517,337,8),(521,334,7)]:
            p.line([x,y,(x+.2,y+h)],color,.6)
