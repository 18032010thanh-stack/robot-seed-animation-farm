"""EP03 motion evaluator, absolute seconds, approved EP01/02 identity.
Stylized fictional animation; no training instruction. No image generation.
"""
from __future__ import annotations
from math import sin,cos,pi,hypot,dist,sqrt,isfinite,exp,atan2
from bisect import bisect_right
from pathlib import Path
import json
from . import motion as base
from .ep02 import track
CONFIG=json.loads((Path(__file__).resolve().parents[1]/"data/ep03_timeline.json").read_text())
FPS=base.FPS
# Remove source story frames 1506..2195 (Day100) completely.
CUT_START=1506/FPS;CUT_LENGTH=690/FPS
N_FRAMES=base.N_FRAMES-690;DURATION=N_FRAMES/FPS
def source_time(t):
    return t if t<CUT_START else t+CUT_LENGTH
CENTRES=base.CENTRES;G=base.GROUND_Y
DETACH=float("inf") # no amputation, no one-arm jump in this revision
smooth=base.smooth;clamp=base.clamp;mix=base.mix;ramp=base.ramp;pm=base.point_mix
STYLES={"single":(1,51.),"step":(1,49.),"double":(2,89.),"cross":(2,96.),"open":(2,91.),"triple":(3,113.),"cross_triple":(3,113.),"open_triple":(3,113.),"quad":(4,120.),"power_cross_quad":(4,142.),"power_open_quad":(4,142.),"one_arm":(1,69.)}
ONSET=CONFIG["onsets"]
def sequence(start,end,n,style,initial=()):
    # Landings chosen once, nearest measured onset only if cadence stays stable.
    # Initial common landings are shared between all three lanes.
    ends=list(initial);last=ends[-1] if ends else start
    n_left=n-len(ends)
    for k in range(1,n_left+1):
        goal=last+(end-last)*k/n_left
        near=min(ONSET,key=lambda x:abs(x-goal))
        q=near if abs(near-goal)<.047 and k!=n_left else goal
        ends.append(round(q,6))
    a=start;out=[]
    for i,b in enumerate(ends):
        st=style[i%len(style)] if isinstance(style,tuple) else style
        assert b-a>.27,(a,b,st)
        out.append(dict(start=a,end=b,style=st,turns=STYLES[st][0],index=i,
                        landing_frame=int(__import__("math").ceil(b*60-1e-9)),
                        onset=min(ONSET,key=lambda x:abs(x-b))))
        a=b
    return out
# EP01 is the cadence reference, not the old EP03's shared opening.
# These are phase periods from approved EP01 pose peaks, not count-only speedups.
def cadence(start,end,periods,style,alternate=False):
    a=start;out=[];i=0
    while True:
        duration=periods[min(i,len(periods)-1)]
        st=style[i%len(style)] if isinstance(style,tuple) else style
        # A change of hand topology gets a slower accent jump; the rope
        # passes the feet only after both hands finish crossing above the head.
        if out and ("cross" in st)!=("cross" in out[-1]["style"]):
            duration=max(duration,.44)
        b=round(a+duration,7)
        if b>end+1e-8:break
        out.append(dict(start=a,end=b,style=st,turns=STYLES[st][0],index=i,
            landing_frame=int(__import__("math").ceil(b*60-1e-9)),onset=min(ONSET,key=lambda v:abs(v-b))))
        a=b;i+=1
    # Finish crossover pairs with open hands; hold neutral pose thereafter.
    if alternate and len(out)%2:out.pop()
    return out
def periods(peaks):return tuple(round(b-a,6) for a,b in zip(peaks,peaks[1:]))
def finish_open(events):
    while events and "cross" in events[-1]["style"]:events.pop()
    return events
def burst():
    # Day365: distinct power leaps at the original music climax, then rapid
    # cross/open combinations. End with open hands so resting is continuous.
    return cadence(36.72,39.44,(.38,),"quad")+finish_open(
        cadence(39.44,49.83,(.44,.40,.34,.30,.28,.26,.25,.26,.28,.30,.26,.25),
            ("power_cross_quad","power_cross_quad","power_open_quad","power_open_quad")))
SCHEDULE={
 1:{"motivation":cadence(.12,4.86,periods(base.M_PEAKS),"single"),
    "discipline":cadence(.12,8.60,periods(base.D_PEAKS[1]),"single")+cadence(11.40,13.55,(.90,),"single"),
    "obsession":cadence(.12,7.80,periods(base.O_EARLY),"single")+cadence(10.50,14.45,(.45,),"single")},
 30:{"motivation":[],"discipline":cadence(16.30,18.00,(.45,),"step")+cadence(20.40,22.50,(.65,),"step"),
     "obsession":finish_open(cadence(16.30,23.35,periods(base.O_DAY30)[:10]+(.24,),
        ("cross_triple",)*5+("open_triple",)*5))},
 365:{"motivation":[],"discipline":cadence(36.72,40.80,(.65,),"double")+cadence(43.20,45.40,(.75,),"double"),
      "obsession":burst()}
}
def jump_amplitude(e):
    period=e["end"]-e["start"];st=e["style"]
    if st in ("single","step"):
        return min(57.,max(26.,period*112.))
    if st=="double":return min(76.,max(42.,period*155.))
    if st in ("cross","open"):return min(80.,max(45.,period*180.))
    if st=="quad":return min(110.,max(90.,period*290.))
    if st.startswith("power_"):return min(142.,max(92.,period*325.))
    return min(91.,max(65.,period*250.))
def rest_amount(name,t,day):
    events=SCHEDULE[day][name]
    previous=[e["end"] for e in events if e["end"]<=t]
    following=[e["start"] for e in events if e["start"]>t]
    if not previous:return 0.
    lo=max(previous);hi=min(following) if following else lo+100
    if hi-lo<.55:return 0.
    return ramp(t,lo,lo+.24)*(1-ramp(t,hi-.24,hi))
def vec_lerp(a,b,u):return tuple(mix(x,y,u) for x,y in zip(a,b))
def bezier(points,u):
    p=list(points)
    while len(p)>1:p=[vec_lerp(a,b,u) for a,b in zip(p,p[1:])]
    return p[0]
def catmull(points,n=5):
    # Smooth, closed-ish lobe used for the single-hand loop.
    out=[]
    for i in range(len(points)-1):
        a=points[max(0,i-1)];b=points[i];c=points[i+1];d=points[min(len(points)-1,i+2)]
        for j in range(n):
            u=j/n;u2=u*u;u3=u2*u
            out.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*u+(2*a[k]-5*b[k]+4*c[k]-d[k])*u2+(-a[k]+3*b[k]-3*c[k]+d[k])*u3) for k in range(2)))
    out.append(points[-1]);return out
def resample(points,n=65):
    out=[]
    for i in range(n):
        z=i/(n-1)*(len(points)-1);j=min(len(points)-2,int(z));out.append(vec_lerp(points[j],points[j+1],z-j))
    return out
def event_at(name,t,day):
    for i,e in enumerate(SCHEDULE[day][name]):
        if e["start"]<=t<e["end"]:return i,e
    return -1,None
def cycle(e,t):
    # Takeoff follows a short planted compression; then true airborne phase.
    if e is None:return 0.,0.,0.,pi
    u=clamp((t-e["start"])/(e["end"]-e["start"]))
    g=.19 if e["turns"]==1 else .13
    air=clamp((u-g)/(1-g))
    height=jump_amplitude(e)*sin(pi*air)**(1.5 if e["turns"]==4 else 2)
    compression=7*sin(pi*u/g)**2 if u<g else 3*sin(pi*air)**2
    # Turn exactly n revolutions during the air; rope moves very slightly
    # during anticipation. End phase and next start phase are identical.
    ang=pi+2*pi*e["turns"]*air if u>=g else pi-.10*sin(pi*u/g)
    return u,air,height,ang
def standing(name,t,e=None,prev_style=None,cross_override=None,one=False,transfer=0.,flinch=0.,rest=0.):
    x=CENTRES[name];style=e["style"] if e else ("one_arm" if one else "single")
    u,a,h,angle=cycle(e,t)
    g=.19 if not e or e["turns"]==1 else .13
    compression=(7*sin(pi*u/g)**2 if e and u<g else 3*sin(pi*a)**2 if e else 0.)
    # Small ankle/knee articulation in addition to vertical movement.
    power=style.startswith("power_")
    tuck=(4 if style in ("single","step") else 26 if power else 19 if style=="quad" else 9)*sin(pi*a)**2 if e else 0.
    dx=.9*sin(t*4.0)
    step=style=="step" and e is not None
    step_phase=(-1 if e and e["index"]%2 else 1)*sin(pi*a)**2
    feet={}
    for side,sign in (("l",-1),("r",1)):
        feet[side]=(x+sign*(25+(15 if style=="power_open_quad" else 5 if power else -7 if style=="quad" else 3)*sin(pi*a)**2)+(sign*step_phase*7 if step else 0.),
                    G-h-(max(0.,sign*step_phase)*12 if step else 0.))
    py=G-h-163.+compression+tuck+15*rest
    hy=py-162.;sy=hy+48.;sx=x+dx
    p={"head":(sx+flinch*8,hy+flinch*6),"neck":(sx,hy+38),"chest":(sx,sy),"pelvis":(sx,py),
       "shoulder_l":(sx-22,sy),"shoulder_r":(sx+22,sy),"hip_l":(sx-1,py),"hip_r":(sx+1,py)}
    for side in ("l","r"):
        p["ankle_"+side]=feet[side]
        p["knee_"+side]=base.two_bone(p["hip_"+side],feet[side],side,84.,84.)
    cross=1. if "cross" in style else 0.
    cross_styles=("cross","open","cross_triple","open_triple","quad","power_cross_quad","power_open_quad")
    if e and prev_style is not None and prev_style!=style and prev_style in cross_styles and style in cross_styles:
        cross=mix(1. if "cross" in prev_style else 0.,cross,smooth(u/.21))
    if cross_override is not None:cross=cross_override
    circ=sin(angle)*2.2
    left=(sx+mix(-88,31,cross),sy+103-10*cross+circ)
    right=(sx+mix(88,-31,cross),sy+103+8*cross-circ)
    if rest:
        left=pm(left,(sx-65,sy+125),rest);right=pm(right,(sx+65,sy+125),rest)
    if one:right=(sx+88,sy+103-circ)
    if transfer:
        right=(sx+88,sy+103)
        left=pm(left,right,transfer)
    for side,w in (("l",left),("r",right)):
        p["wrist_"+side]=w
        p["elbow_"+side]=base.two_bone(p["shoulder_"+side],w,side)
    state=("air_"+style if h>1e-6 else "ground_"+style) if e else ("transfer" if transfer else "ready")
    if one:state="air_one_arm" if h>1e-6 else "ground_one_arm"
    strain=(.94 if base.chapter(t)==365 else .78 if base.chapter(t)==30 else .90*ramp(t,3.3,4.7)) if name=="obsession" else 0.
    if rest>.01:state="recover"
    r=base._record(name,state,p,strain=strain,hidden=("arm_l",) if one else ())
    r.update(style=style,phase=mix(angle,0.,rest),cross=cross,jump_height=h,airborne=h>1e-6,
             ground_contact=h<=1e-6,transfer=transfer,one=one,turns=e["turns"] if e else 0,cycle_seconds=e["end"]-e["start"] if e else 0.)
    return r
def standard_rope(a,angle=None):
    p=a["points"];ang=a["phase"] if angle is None else angle
    l=(p["wrist_l"][0]-5,p["wrist_l"][1]+7)
    r=(p["wrist_r"][0]+5,p["wrist_r"][1]+7)
    co=cos(ang);si=sin(ang);cross=a.get("cross",0.);bulge=42*(1-2*cross)
    pts=[]
    for j in range(65):
        u=j/64;rad=235*sin(pi*u)**.60 if j not in (0,64) else 0.
        x=mix(l[0],r[0],u)-bulge*sin(2*pi*u)
        y=min(G-3,mix(l[1],r[1],u)+rad*co)
        pts.append((x,y,rad*si))
    pts[0]=(*l,0.);pts[-1]=(*r,0.)
    return pts
def one_rope(a,angle=None):
    p=a["points"];ang=a["phase"] if angle is None else angle
    w=p["wrist_r"];cx=p["pelvis"][0];wy=w[1]+7
    # A single continuous closed-lobe rope with both ends in the same hand.
    # Far return edge remains in virtual depth behind the body.
    xy=[(w[0]-5-cx,0),(120,58),(103,154),(63,230),(-58,230),(-106,176),(-121,103),(-90,32),(-12,-17),(55,-12),(w[0]+5-cx,0)]
    pts=[]
    for j,(x,r) in enumerate(resample(catmull(xy,8))):
        u=j/64
        depth=r*sin(ang)-(24*sin(pi*clamp((u-.55)/.45)) if u>.55 else 0.)
        pts.append((cx+x,min(G-3,wy+r*cos(ang)),depth))
    pts[0]=(w[0]-5,wy,0.);pts[-1]=(w[0]+5,wy,0.)
    return pts
def rope_for(a):
    if a.get("one"):pts=one_rope(a)
    else:
        pts=standard_rope(a)
        q=a.get("transfer",0.)
        if q:
            endpoints=(pts[0],pts[-1])
            pts=[vec_lerp(p,r,q) for p,r in zip(pts,one_rope(a))]
            pts[0],pts[-1]=endpoints
    return {"points":pts,"held":True,"handles":[pts[0][:2],pts[-1][:2]],"mode":"one_arm" if a.get("one") else "two_hands"}
def dropped_rope(name):
    x=CENTRES[name]
    # Rope on the ground beside the seated character, always same absolute position.
    pts=[(x+88+34*cos(2*pi*j/64),1567+5*sin(2*pi*j/64),-10.) for j in range(65)]
    pts[0]=(x+122,1567,-10.);pts[-1]=(x+116,1571,-10.)
    return {"points":pts,"held":False,"handles":[pts[0][:2],pts[-1][:2]],"mode":"dropped"}
def motivation(t,day):
    if day!=1:
        a=base._seated(t,day!=365);a["rope"]=dropped_rope("motivation");return a
    i,e=event_at("motivation",t,day)
    if t<SCHEDULE[1]["motivation"][-1]["end"]:
        a=standing("motivation",t,e);a["rope"]=rope_for(a);return a
    if t<SCHEDULE[1]["motivation"][-1]["end"]+.43:
        stop=SCHEDULE[1]["motivation"][-1]["end"];q=ramp(t,stop,stop+.43)
        a=standing("motivation",t,flinch=sin(pi*q));a["state"]="rope_snag"
        pts=standard_rope(a,pi+pi*q);dropped=dropped_rope("motivation")
        # Rope falls loose after the snag. Ends remain held until the last
        # fifth of this short release, then settle on the court.
        f=ramp(q,.72,1.)
        pts=[vec_lerp(p,r,f) for p,r in zip(pts,dropped["points"])]
        a["rope"]={"points":pts,"held":q<.72,"handles":[pts[0][:2],pts[-1][:2]],"mode":"snag_release"}
        return a
    stop=SCHEDULE[1]["motivation"][-1]["end"]+.43
    if t<stop+.60:
        a=base._blend(standing("motivation",stop),base._seated(stop+.60),ramp(t,stop,stop+.60),"sit_down")
    else:a=base._seated(t)
    a["rope"]=dropped_rope("motivation");return a
def discipline(t,day):
    i,e=event_at("discipline",t,day)
    a=standing("discipline",t,e,rest=rest_amount("discipline",t,day) if e is None else 0.)
    a["rope"]=rope_for(a);return a
def obsession(t,day):
    i,e=event_at("obsession",t,day)
    prev=SCHEDULE[day]["obsession"][i-1]["style"] if i>0 else ("cross_triple" if day==30 and i==0 else None)
    a=standing("obsession",t,e,prev_style=prev,rest=rest_amount("obsession",t,day) if e is None else 0.,cross_override=1. if day==30 and t<SCHEDULE[30]["obsession"][0]["start"] else None)
    a["rope"]=rope_for(a)
    if e and day in (30,365) and a["airborne"]:
        # Subframe rope positions, not additional physical ropes. Keep trails
        # shallow and dim so the fast rope does not become a strobing line.
        omega=2*pi*e["turns"]/((e["end"]-e["start"])*.87)
        a["rope"]["trails"]=[standard_rope(a,a["phase"]-omega*dt) for dt in (.003,.006)]
    return a
def detached(t):
    return []
def blood_particles(t,day):
    # Flat symbolic droplets inspired by EP01, anchored to actual wrist
    # positions at emission. Ballistic fall and persistent tiny floor marks.
    if day not in (30,365):return [],[]
    start=18.15 if day==30 else 36.95
    step=.62 if day==30 else .34
    drops=[];marks=[]
    count=max(0,int((t-start)/step)+1) if t>=start else 0
    for k in range(max(0,count-18),count):
        emit=start+k*step
        age=t-emit
        if age<0:continue
        side="l" if k%2==0 else "r"
        x,y=obsession(emit,day)["points"]["wrist_"+side]
        sign=-1 if side=="l" else 1
        vx=sign*(12+8*sin(k*1.77));vy=32+12*cos(k*1.29);acc=680.
        hit=(-vy+sqrt(vy*vy+2*acc*max(0,G+3-y)))/acc
        q=min(age,hit);xx=x+vx*q;yy=y+vy*q+.5*acc*q*q
        if age<hit:
            drops.append({"x":xx,"y":yy,"length":4+min(10.,(vy+acc*age)*.015),"radius":2.5 if day==30 else 3.1})
        else:
            marks.append({"x":xx,"y":G+3+(k%3)*2,"radius":3.2 if day==30 else 4.2})
    return drops,marks
def story_cards(t):
    # Use original EP01 fade function and duration, but omit its Day100 card.
    out=[v for v in base._cards(t) if v["text"]=="30 DAYS LATER"]
    if 23.55<=t<26.3:
        alpha=ramp(t,23.55,23.75)*(1-ramp(t,25.05,26.3))
        out.append({"text":"365 DAYS LATER","alpha":alpha})
    return out
def counts(t,day):
    return {n:(len(SCHEDULE[1]["motivation"]) if n=="motivation" and day!=1 else CONFIG["chapter_bases"][str(day)][i])+sum(e["end"]<=t+1e-9 for e in SCHEDULE[day][n]) for i,n in enumerate(CENTRES)}
def evaluate_story(t):
    day=base.chapter(t)
    assert day in (1,30,365),("removed chapter",day,t)
    c=counts(t,day);actors=[motivation(t,day),discipline(t,day),obsession(t,day)]
    for a in actors:a.update(day=day,counter=c[a["name"]])
    drops,marks=blood_particles(t,day)
    return {"time":t,"day":day,"scene_alpha":base._scene_alpha(t,day),"counters":c,"actors":actors,
            "detached_arms":[],"cards":[],"blood_drops":drops,"blood_marks":marks,
            "weather":"snow" if day==365 else "none"}
def evaluate(t):
    if not isfinite(t):raise ValueError(t)
    t=clamp(t,0,DURATION);f=evaluate_story(source_time(t));f["output_time"]=t
    f["cards"]=story_cards(t)
    return f
def evaluate_frame(n):
    if not isinstance(n,int) or not 0<=n<N_FRAMES:raise ValueError(n)
    return evaluate(n/FPS)
def y_at_x(points,x):
    ys=[]
    for a,b in zip(points,points[1:]):
        if min(a[0],b[0])-1e-7<=x<=max(a[0],b[0])+1e-7 and abs(b[0]-a[0])>1e-8:
            ys.append(mix(a[1],b[1],(x-a[0])/(b[0]-a[0])))
    return max(ys) if ys else -1e9
def numeric_checks():
    max_arm=0.;max_leg=0.;min_clear=1e9;max_floor=0.;max_step=0.;max_end=0.;prev=None;step_at=None
    turns={};landings=0;align=0
    for day,lanes in SCHEDULE.items():
        assert all(es for n,es in lanes.items() if n!="motivation")
        for n,es in lanes.items():
            for i,e in enumerate(es):
                if i:assert e["start"]>=es[i-1]["end"]-1e-8
                assert base.chapter(e["start"])==day
                assert base._scene_alpha(e["end"],day)>.05,(day,n,e["end"],base._scene_alpha(e["end"],day))
                landings+=1;align+=abs(e["end"]-e["onset"])<=.08
                g=.19 if e["turns"]==1 else .13
                for k in range(e["turns"]):
                    u=g+(1-g)*(k+.5)/e["turns"];t=mix(e["start"],e["end"],u)
                    a=next(a for a in evaluate_story(t)["actors"] if a["name"]==n)
                    assert a["airborne"],(n,t)
                    for side in ("l","r"):
                        x,y=a["points"]["ankle_"+side];clear=y_at_x(a["rope"]["points"],x)-y-11
                        min_clear=min(min_clear,clear)
                        assert clear>0.5,("rope clearance",day,n,e["style"],t,side,clear)
                    turns[e["style"]]=turns.get(e["style"],0)+1
                assert counts(e["end"]-1e-5,day)[n]+1==counts(e["end"],day)[n]
    for n in range(N_FRAMES):
        sc=evaluate_frame(n)
        assert not sc["detached_arms"]
        for arm in sc["detached_arms"]:
            pts=arm["points"];assert abs(dist(pts[0],pts[1])-77)<1e-6 and abs(dist(pts[1],pts[2])-78)<1e-6
        for a in sc["actors"]:
            p=a["points"];assert set(p)==set(base.POINT_NAMES);assert all(isfinite(v) for pair in p.values() for v in pair)
            assert a["head_radius"]==base.HEAD_RADIUS and a["line_width"]==base.LINE_WIDTH
            assert not a["hidden_limbs"]
            if "style" in a:
                for side in ("l","r"):
                    if "arm_"+side not in a["hidden_limbs"]:
                        max_arm=max(max_arm,abs(dist(p["shoulder_"+side],p["elbow_"+side])-77),abs(dist(p["elbow_"+side],p["wrist_"+side])-78))
                    max_leg=max(max_leg,abs(dist(p["hip_"+side],p["knee_"+side])-84),abs(dist(p["knee_"+side],p["ankle_"+side])-84))
                    max_floor=max(max_floor,p["ankle_"+side][1]-G)
            rope=a["rope"];assert all(isfinite(v) for pair in rope["points"] for v in pair)
            max_end=max(max_end,dist(rope["handles"][0],rope["points"][0][:2]),dist(rope["handles"][1],rope["points"][-1][:2]))
        if prev and prev["day"]==sc["day"] and sc["scene_alpha"]>.9 and prev["scene_alpha"]>.9:
            for a,b in zip(prev["actors"],sc["actors"]):
                for k in base.POINT_NAMES:
                    if a["name"]=="obsession" and k.endswith("_l") and (a["hidden_limbs"] or b["hidden_limbs"]):continue
                    delta=dist(a["points"][k],b["points"][k])
                    if delta>max_step:max_step=delta;step_at=(n,a["name"],k,a["state"],b["state"])
        prev=sc
    for f in (0,123,1131,1499,1506,1661,1750,2308):
        a=evaluate_frame(f);evaluate_frame(N_FRAMES-1-f);assert a==evaluate_frame(f)
    assert max_arm<1e-6 and max_leg<1e-6 and max_floor<=1e-6 and max_end<1e-7
    assert max_step<55.,(max_step,step_at)
    assert all(not a["hidden_limbs"] for a in evaluate_frame(N_FRAMES-1)["actors"])
    assert SCHEDULE[1]["obsession"][0]["end"]<SCHEDULE[1]["discipline"][0]["end"]
    assert min(e["end"]-e["start"] for e in SCHEDULE[30]["obsession"])<.17
    assert {e["turns"] for e in SCHEDULE[30]["obsession"]}=={3}
    assert SCHEDULE[30]["obsession"][0]["style"]=="cross_triple"
    assert {"cross_triple","open_triple"}=={e["style"] for e in SCHEDULE[30]["obsession"]}
    assert {e["turns"] for e in SCHEDULE[365]["obsession"]}=={4}
    assert {"power_cross_quad","power_open_quad"}.issubset({e["style"] for e in SCHEDULE[365]["obsession"]})
    assert {evaluate_frame(n)["day"] for n in range(N_FRAMES)}=={1,30,365}
    assert any(evaluate_frame(n)["blood_drops"] for n in range(1800,1900))
    for day in (30,365):
        for e in SCHEDULE[day]["obsession"]:
            ang0=cycle(e,e["start"])[3];ang1=cycle(e,e["end"])[3]
            assert abs((ang1-ang0)/(2*pi)-e["turns"])<1e-8
    return {"frames_checked":N_FRAMES,"removed_chapter":100,"cut_source_frames":[1506,2196],"landings":landings,"landings_near_measured_onset_80ms":align,
            "underfoot_passes_by_style":turns,"minimum_projected_sole_clearance_px":min_clear,
            "arm_bone_error_px":max_arm,"leg_bone_error_px":max_leg,"rope_endpoint_error_px":max_end,
            "max_ankle_ground_penetration_px":max_floor,"max_visible_frame_joint_delta_px":max_step,
            "amputation":False,"obsession_progression":{str(day):{"skills":sorted(set(e["style"] for e in SCHEDULE[day]["obsession"])),"jumps":len(SCHEDULE[day]["obsession"]),"rope_turns":sum(e["turns"] for e in SCHEDULE[day]["obsession"]),"fastest_cycle_seconds":round(min(e["end"]-e["start"] for e in SCHEDULE[day]["obsession"]),6)} for day in (1,30,365)},"cadence_reference":"EP01 M_PEAKS/D_PEAKS/O_EARLY/O_DAY30","ending":evaluate_frame(N_FRAMES-1)["counters"],
            "visual_status":"requires rendered motion review; 2D projected checks do not prove physical rope simulation"}
if __name__=="__main__":print(json.dumps(numeric_checks(),indent=2))
