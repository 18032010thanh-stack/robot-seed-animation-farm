"""Authored chalk/pressure effects for actual source frames8058–8117.

The timing audit is qa/rise_timing.md. This evaluates geometry from explicit
paths and deterministic trajectories. Source frames are never render inputs.
"""
import math
import random
from head_native import draw_chalk_path,draw_force_label,_flatten
from character_native import _world


def clamp(x):return max(0,min(1,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)

LEFT_BONE=[405.8,283.5,(406.4,280.8,401.5,280.8,401.4,284.4),
    (399.0,283.8,398.4,288.3,401.7,289.8),(403.3,291.0,405.2,289.4,405.6,289),
    (422.9,304),(423.8,305,423.2,307.7,425.6,308.1),
    (428.3,309.0,431.0,307.0,429,304.8),(432.5,304.5,431.2,300.5,428.8,301.5),
    (426,302,426,302.3,424.7,301.6),(409.2,287.8),
    (410.8,286,409.9,282.3,407.6,282.5),(406.7,282.4,406.2,282.8,405.8,283.5),'Z']
RIGHT_BONE=[451,299,(448,294,445,294.5,446,303.5),
    (445,309,449,317,455,316),(460,316,461,308,465,306.25),
    (472,304.5,482,302.8,490,300.5),(499,298.5,508,296,515,294),
    (519,292.5,522.6,291.1,526.8,289.5),(528.5,294,531.5,298,535,296),
    (538.5,296,540.5,292.8,538,288.5),(537.2,286.2,535,285,535,282.5),
    (537,279.5,535.6,271.3,531.2,271.4),(525.5,269.2,523,274.5,524.5,279.5),
    (522,280,518,282.7,515,284),(508,285.8,498,288.8,490,290.75),
    (483,293.2,472,296.2,465,298.5),(460,300.1,454,295.9,451,299),'Z']
HIP_CIRCLE=[450.75,290,(450.75,293.73,447.73,296.75,444,296.75),
    (440.27,296.75,437.25,293.73,437.25,290),
    (437.25,286.27,440.27,283.25,444,283.25),(447.73,283.25,450.75,286.27,450.75,290),'Z']
SMALL_CIRCLE=[436,301.5,(436,302.88,434.88,304,433.5,304),
    (432.12,304,431,302.88,431,301.5),(431,300.12,432.12,299,433.5,299),
    (434.88,299,436,300.12,436,301.5),'Z']
ARROW_L=[416,216,(415,233,416,255,415,271.2)]
ARROW_R=[494,216,(493,236,495,254,494,269)]


# Source screen landmarks; raw measurements/uncertainty: qa/reproposals/bone_r08_targets.json.
_BONE_NAMES=('large_circle', 'small_circle', 'left_near_cap_top', 'left_distal_tip', 'long_proximal_tip', 'far_cap_top', 'far_cap_bottom', 'shaft_near_upper', 'shaft_near_lower', 'shaft_mid_upper', 'shaft_mid_lower', 'shaft_far_upper', 'shaft_far_lower')
_BONE_BASE={'large_circle': [444.0, 290.0], 'small_circle': [433.5, 301.5], 'left_near_cap_top': [405.75, 281.0], 'left_distal_tip': [426.75, 309.0], 'long_proximal_tip': [455.0, 317.0], 'far_cap_top': [531.0, 270.5], 'far_cap_bottom': [534.75, 297.0], 'shaft_near_upper': [465.0, 298.5], 'shaft_near_lower': [465.0, 306.25], 'shaft_mid_upper': [490.0, 290.75], 'shaft_mid_lower': [490.0, 300.5], 'shaft_far_upper': [515.0, 284.0], 'shaft_far_lower': [515.0, 294.0]}
_BONE_SCREEN_KEYS={
    8098: ((444.0, 290.0), (433.5, 301.5), (405.75, 281.0), (426.75, 309.0), (455.0, 317.0), (531.0, 270.5), (534.75, 297.0), (465.0, 298.5), (465.0, 306.25), (490.0, 290.75), (490.0, 300.5), (515.0, 284.0), (515.0, 294.0)),
    8099: ((442.5, 296.0), (434.5, 308.0), (407.75, 280.0), (426.0, 313.5), (456.25, 322.0), (529.0, 269.0), (532.5, 295.0), (465.0, 302.75), (465.0, 310.25), (490.0, 292.5), (490.0, 302.5), (515.0, 283.5), (515.0, 293.75)),
    8100: ((444.5, 294.5), (433.5, 306.0), (407.5, 280.5), (426.0, 312.5), (457.5, 321.0), (530.0, 270.0), (535.75, 294.5), (465.0, 302.5), (465.0, 311.5), (490.0, 292.75), (490.0, 302.25), (515.0, 284.75), (515.0, 294.75)),
    8101: ((447.0, 292.5), (433.5, 304.5), (406.5, 281.5), (425.25, 312.0), (458.75, 318.5), (530.75, 271.0), (535.75, 295.0), (465.0, 301.25), (465.0, 312.0), (490.0, 292.5), (490.0, 302.0), (515.0, 285.5), (515.0, 294.75)),
    8102: ((447.5, 292.5), (433.5, 304.0), (405.75, 281.5), (425.75, 311.0), (458.5, 319.0), (530.75, 271.0), (535.0, 296.5), (465.0, 301.5), (465.0, 308.75), (490.0, 292.75), (490.0, 302.5), (515.0, 285.25), (515.0, 294.75)),
    8103: ((446.0, 293.5), (434.0, 305.0), (406.25, 281.5), (425.75, 311.5), (458.25, 319.0), (530.75, 271.0), (535.0, 296.5), (465.0, 302.0), (465.0, 309.25), (490.0, 293.25), (490.0, 303.0), (515.0, 285.5), (515.0, 295.0)),
    8104: ((446.0, 294.0), (433.5, 305.5), (404.5, 281.0), (426.0, 312.5), (458.5, 320.0), (531.0, 271.5), (535.0, 297.5), (465.0, 302.25), (465.0, 310.25), (490.0, 293.5), (490.0, 303.0), (515.0, 285.25), (515.0, 295.75)),
    8105: ((446.0, 294.0), (433.5, 305.5), (404.5, 281.5), (426.0, 313.0), (458.0, 320.5), (531.25, 271.5), (535.0, 298.0), (465.0, 302.75), (465.0, 310.25), (490.0, 293.75), (490.0, 303.0), (515.0, 285.5), (515.0, 296.25)),
    8106: ((445.5, 293.0), (434.0, 304.0), (399.0, 277.5), (426.25, 312.0), (457.75, 319.0), (531.75, 272.0), (535.75, 297.5), (465.0, 301.75), (465.0, 311.0), (490.0, 293.5), (490.0, 302.75), (515.0, 286.25), (515.0, 296.0)),
    8107: ((445.5, 292.5), (434.0, 303.5), (404.0, 282.5), (426.5, 312.0), (457.5, 319.0), (532.5, 273.0), (536.25, 297.5), (465.0, 301.75), (465.0, 310.75), (490.0, 293.5), (490.0, 302.75), (515.0, 286.5), (515.0, 296.5)),
    8108: ((445.5, 295.0), (434.5, 306.0), (405.25, 283.0), (426.25, 314.0), (457.5, 321.5), (530.75, 272.0), (535.75, 298.0), (465.0, 303.5), (465.0, 312.25), (490.0, 294.25), (490.0, 304.25), (515.0, 286.25), (515.0, 296.5)),
    8109: ((445.5, 295.0), (434.5, 306.0), (405.25, 283.5), (426.25, 314.0), (457.5, 321.5), (530.75, 272.5), (535.5, 298.5), (465.0, 303.5), (465.0, 312.5), (490.0, 294.5), (490.0, 304.75), (515.0, 286.5), (515.0, 296.75)),
    8110: ((446.0, 294.5), (433.5, 306.0), (405.75, 284.0), (426.5, 313.0), (457.25, 321.0), (532.25, 273.0), (536.0, 299.5), (465.0, 303.25), (465.0, 312.0), (490.0, 294.5), (490.0, 304.5), (515.0, 287.5), (515.0, 297.75)),
    8111: ((446.0, 294.5), (433.5, 306.0), (405.5, 284.0), (426.75, 313.0), (457.0, 321.0), (532.5, 273.5), (536.0, 300.0), (465.0, 303.25), (465.0, 310.75), (490.0, 295.0), (490.0, 304.75), (515.0, 287.75), (515.0, 298.0)),
    8112: ((444.5, 295.0), (434.5, 306.5), (406.0, 285.0), (426.5, 314.5), (457.25, 321.5), (532.5, 273.5), (536.5, 299.5), (465.0, 303.75), (465.0, 312.75), (490.0, 295.5), (490.0, 304.75), (515.0, 288.0), (515.0, 298.25)),
    8113: ((444.5, 295.0), (434.5, 307.0), (405.75, 285.0), (426.5, 314.5), (456.75, 322.0), (532.5, 274.0), (536.0, 299.5), (465.0, 303.75), (465.0, 312.75), (490.0, 296.0), (490.0, 304.75), (515.0, 288.5), (515.0, 298.75)),
    8114: ((445.0, 293.5), (434.0, 305.5), (406.25, 286.0), (427.0, 312.0), (456.5, 321.0), (533.5, 274.5), (537.25, 301.0), (465.0, 303.0), (465.0, 311.5), (490.0, 295.5), (490.0, 305.25), (515.0, 288.75), (515.0, 299.25)),
    8115: ((445.0, 294.0), (434.0, 305.5), (405.75, 286.5), (426.5, 312.5), (456.5, 321.5), (533.5, 275.0), (536.75, 301.5), (465.0, 303.25), (465.0, 311.75), (490.0, 296.0), (490.0, 305.5), (515.0, 289.0), (515.0, 299.75)),
    8116: ((446.0, 294.5), (433.5, 306.0), (404.75, 286.5), (427.25, 312.5), (456.5, 321.5), (533.5, 275.5), (537.0, 303.0), (465.0, 304.25), (465.0, 312.5), (490.0, 296.0), (490.0, 306.0), (515.0, 289.5), (515.0, 300.0)),
    8117: ((445.5, 294.5), (434.0, 306.0), (404.75, 286.5), (427.25, 314.0), (456.75, 322.0), (534.25, 275.5), (537.25, 303.5), (465.0, 304.25), (465.0, 312.5), (490.0, 296.5), (490.0, 306.25), (515.0, 289.75), (515.0, 300.25)),
}

_ARROW_TIPS={
    8098: ((415.5, 271.3), (494.5, 268.3)),
    8099: ((416.0, 270.8), (493.5, 267.3)),
    8100: ((416.0, 272.8), (494.25, 270.3)),
    8101: ((415.5, 274.8), (494.5, 272.3)),
    8102: ((415.5, 273.3), (495.0, 272.3)),
    8103: ((415.5, 273.3), (495.0, 272.3)),
    8104: ((414.75, 273.8), (495.0, 271.3)),
    8105: ((414.5, 273.8), (495.0, 271.3)),
    8106: ((415.0, 274.3), (495.0, 272.3)),
    8107: ((414.25, 274.8), (495.5, 272.3)),
    8108: ((415.0, 273.8), (495.0, 272.3)),
    8109: ((415.0, 273.8), (495.0, 272.3)),
    8110: ((415.0, 274.8), (495.5, 272.3)),
    8111: ((415.0, 274.8), (495.75, 272.3)),
    8112: ((415.0, 275.3), (495.5, 272.8)),
    8113: ((415.0, 275.8), (495.5, 273.3)),
    8114: ((415.5, 275.3), (496.0, 274.3)),
    8115: ((415.5, 275.8), (496.25, 274.8)),
    8116: ((415.0, 276.8), (496.25, 274.3)),
    8117: ((415.0, 277.3), (496.5, 274.8)),
}

def _map_path(q,fn):
    out=list(fn(q[0],q[1]))
    for part in q[2:]:
        if part=='Z':out.append(part)
        else:
            v=[]
            for i in range(0,len(part),2):v.extend(fn(part[i],part[i+1]))
            out.append(tuple(v))
    return out


def _lerp_point(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))


def _bone_targets(frame):
    if frame>=8098:
        target=dict(zip(_BONE_NAMES,_BONE_SCREEN_KEYS[frame]))
        if frame==8106:
            # A detached bright fleck was included by the source threshold
            # at this one tip; keep the persistent cap between adjacent poses.
            i=_BONE_NAMES.index('left_near_cap_top')
            target['left_near_cap_top']=_lerp_point(_BONE_SCREEN_KEYS[8105][i],_BONE_SCREEN_KEYS[8107][i],.5)
        return target
    early=dict(_BONE_BASE)
    early.update(large_circle=(442.5,288.5),small_circle=(431.5,303),
                 left_near_cap_top=(405.25,278.5),left_distal_tip=(426,307.5),
                 long_proximal_tip=(454.5,316),far_cap_top=(529.5,268.5),far_cap_bottom=(534,295),
                 shaft_near_upper=(465,296.25),shaft_near_lower=(465,303.25),
                 shaft_mid_upper=(490,290),shaft_mid_lower=(490,298.5),
                 shaft_far_upper=(515,282),shaft_far_lower=(515,292.25))
    t=smooth((frame-8087)/11)
    return {k:_lerp_point(early[k],_BONE_BASE[k],t) for k in _BONE_NAMES}


def _posed_bones(frame):
    targets=_bone_targets(frame)
    delta={k:tuple(targets[k][i]-_BONE_BASE[k][i] for i in (0,1)) for k in _BONE_NAMES}
    def left(x,y):
        t=clamp(((x-405.75)*21+(y-281)*28)/(21*21+28*28))
        dx,dy=_lerp_point(delta['left_near_cap_top'],delta['left_distal_tip'],t)
        return _world(frame,x+dx,y+dy)
    def shaft_delta(x,y):
        j=0 if x<490 else 1
        names=('near','mid','far');a,b=names[j:j+2];t=clamp((x-(465+25*j))/25)
        up=_lerp_point(_BONE_BASE['shaft_'+a+'_upper'],_BONE_BASE['shaft_'+b+'_upper'],t)[1]
        low=_lerp_point(_BONE_BASE['shaft_'+a+'_lower'],_BONE_BASE['shaft_'+b+'_lower'],t)[1]
        du=_lerp_point(delta['shaft_'+a+'_upper'],delta['shaft_'+b+'_upper'],t)
        dl=_lerp_point(delta['shaft_'+a+'_lower'],delta['shaft_'+b+'_lower'],t)
        return _lerp_point(du,dl,clamp((y-up)/(low-up)))
    def right(x,y):
        d=shaft_delta(x,y)
        if x<465:d=_lerp_point(delta['long_proximal_tip'],d,clamp((x-455)/10))
        if x>515:
            cap=_lerp_point(delta['far_cap_top'],delta['far_cap_bottom'],clamp((y-270.5)/26.5))
            d=_lerp_point(d,cap,clamp((x-515)/9))
        return _world(frame,x+d[0],y+d[1])
    def circle(q,name):
        dx,dy=delta[name]
        return _map_path(q,lambda x,y:_world(frame,x+dx,y+dy))
    return _map_path(LEFT_BONE,left),_map_path(RIGHT_BONE,right),circle(HIP_CIRCLE,'large_circle'),circle(SMALL_CIRCLE,'small_circle')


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
        bone_l,bone_r,hip,small_joint=_posed_bones(frame)
        tones=('e2e7f0','fafcfd','bac5d9','dbe3f0')
        left=_windows(frame,[(.03,8084.5,.22),(.49,8086,.27),(.83,8087,.28)])
        right=_windows(frame,[(.22,8088,.35),(.42,8084.5,.20),(.59,8084.2,.20),(.70,8084.8,.20),(.06,8088.5,.20)])
        circle={8085:[],8086:[(.44,.68)],8087:[(.25,.85)],
                8088:[(.12,.96)],8089:[(.02,.99)]}.get(frame)
        small=_windows(frame,[(.56,8088,.52)],8092)
        draw_chalk_path(p,bone_l,2.05,seed=118,reveal_windows=left,tones=tones)
        draw_chalk_path(p,bone_r,2.15,seed=119,reveal_windows=right,tones=tones)
        draw_chalk_path(p,hip,1.95,seed=120,reveal_windows=circle,tones=tones)
        draw_chalk_path(p,small_joint,1.65,seed=121,reveal_windows=small,tones=tones)
    if frame>=8090:
        draw_force_label(p,432,202,'×50',34,source_frame=frame)
        shaft=smooth((frame-8089)/6)
        head=smooth((frame-8094)/4)
        def arrow(q,base,index):
            if frame<8098:return q
            x,y=_world(frame,*_ARROW_TIPS[frame][index]);dx=x-base[0];dy=y-base[1]
            return _map_path(q,lambda a,b:(a+dx,b+dy))
        draw_chalk_path(p,arrow(ARROW_L,(415,271.2),0),1.95,seed=125,progress=shaft)
        draw_chalk_path(p,arrow(ARROW_R,(494,269),1),1.95,seed=126,progress=shaft)
        draw_chalk_path(p,arrow([408,262.5,(415,271.2),(422,262.5)],(415,271.2),0),2.05,seed=127,progress=head)
        draw_chalk_path(p,arrow([487,261,(494,269),(501,261)],(494,269),1),2.05,seed=128,progress=head)
    _pressure(p,frame)
