"""EP02 overlay on the accepted EP01 procedural rig; no changes to base motion.py."""
from __future__ import annotations
from math import sin, cos, pi, hypot, sqrt, dist, isfinite
from pathlib import Path
from bisect import bisect_right
import json
from . import motion as base

CONFIG=json.loads((Path(__file__).resolve().parents[1]/"data/ep02_timeline.json").read_text())
FPS=CONFIG["fps"]; N_FRAMES=CONFIG["frame_count"]; DURATION=N_FRAMES/FPS
CHAPTERS=CONFIG["chapters"]; CENTRES=base.CENTRES
BAR_Y=base.BAR_Y; UPPER_ARM=base.UPPER_ARM; LOWER_ARM=base.LOWER_ARM
s=base.smooth; ramp=base.ramp; mix=base.mix

def track(u, keys):
    if u<=keys[0][0]:return keys[0][1]
    if u>=keys[-1][0]:return keys[-1][1]
    # Monotone cubic with continuous velocity, including stationary endpoints.
    slopes=[(y-x)/(b-a) for (a,x),(b,y) in zip(keys,keys[1:])]
    m=[0.]
    for l,r in zip(slopes,slopes[1:]):
        m.append(2*l*r/(l+r) if l*r>0 else 0.)
    m.append(0.)
    for i,((a,x),(b,y)) in enumerate(zip(keys,keys[1:])):
        if a<=u<=b:
            q=(u-a)/(b-a); q2=q*q; q3=q2*q
            v=(2*q3-3*q2+1)*x+(q3-2*q2+q)*(b-a)*m[i]+(-2*q3+3*q2)*y+(q3-q2)*(b-a)*m[i+1]
            return min(max(x,y),max(min(x,y),v))
    raise AssertionError(u)

def elbow_projected(shoulder,hand,side,theta):
    """Continuous elbow branch, with a depth component during rollover.
    3D bone lengths stay exact; projected lengths naturally shorten."""
    sx,sy=shoulder; hx,hy=hand
    dx,dy=hx-sx,hy-sy; d=hypot(dx,dy)
    if not abs(UPPER_ARM-LOWER_ARM)<d<UPPER_ARM+LOWER_ARM:
        raise ValueError(("unreachable",shoulder,hand,d))
    ex,ey=dx/d,dy/d
    a=(UPPER_ARM**2-LOWER_ARM**2+d*d)/(2*d)
    h=sqrt(max(0,UPPER_ARM**2-a*a))
    direction=-1 if side=="l" else 1
    # A single branch rotates continuously from outward at hang to inward
    # at support. No min-x/max-x switch when crossing bar height.
    px,py=-ey*direction,ex*direction
    # During turnover the perpendicular projection changes direction.
    # Limit its inward component so the white elbow stays outside the torso.
    # Remaining bend lives in depth; both bone lengths remain exact.
    co=cos(theta)
    inward=-direction*h*px
    if inward>1e-9:
        co=min(co,max(0.,min(1.,(direction*a*ex-12.)/inward)))
    ez=h*sqrt(max(0.,1.-co*co))
    return (sx+a*ex+h*co*px,sy+a*ey+h*co*py),ez

def hang(name,t,lift=0,kick=0,strain=0,state="dead_hang"):
    # Exact EP01 low-hang proportions and leg silhouette as starting pose.
    original=base._hanging(name,.5,(0.,1.))
    p=dict(original["points"]); x=CENTRES[name]
    # Small purposeful asymmetry, without scaling the approved body.
    sway=sin(t*3.0)*1.1+kick*(3 if name=="obsession" else 1)
    for k,(xx,yy) in list(p.items()):
        if k.startswith(("wrist_","elbow_")):continue
        p[k]=(xx+sway,yy-lift)
    for side,sgn in (("l",-1),("r",1)):
        # Keep legs compact through turnover; restore EP01 silhouette at hang.
        kx,ky=p["knee_"+side]; ax,ay=p["ankle_"+side]
        p["knee_"+side]=(kx+sgn*6*kick,ky-20*kick)
        p["ankle_"+side]=(ax+sgn*12*kick,ay-33*kick)
    depth={}
    theta=.83*sin(pi*min(1,max(0,lift/276)))
    for side,sgn in (("l",-1),("r",1)):
        w=(x+sgn*70.,BAR_Y); p["wrist_"+side]=w
        el,z=elbow_projected(p["shoulder_"+side],w,side,theta)
        p["elbow_"+side]=el;depth[side]=z
    rec=base._record(name,state,p,True,True,strain)
    rec["elbow_depth"]=depth
    # Bar overlays the narrow torso/hip only during turnover and support.
    rec["bar_front"]=max(0,min(1,(lift-136)/30))
    rec["lift"]=lift
    return rec

def rep(name,t,lock,rise,hold,down,successful=True,amplitude=276.):
    start=lock-rise
    if t<lock:
        u=base.clamp((t-start)/rise)
        if successful:
            lift=track(u,((0,0),(.16,15),(.50,125),(.69,184),(.87,246),(1,276)))
        else:
            lift=track(u,((0,0),(.18,18),(.60,amplitude*.78),(.87,amplitude),(1,amplitude)))
        kick=sin(pi*u)**2
        state=("high_pull" if lift<139 else "turnover") if successful else "failed_pull"
    elif t<=lock+hold:
        lift=276. if successful else amplitude+2*sin((t-lock)*20)*sin(pi*base.clamp((t-lock)/max(hold,.001)))
        kick=0. if successful else .22
        state="top_support" if successful else "failed_transition"
    else:
        u=base.clamp((t-lock-hold)/down)
        lift=track(u,((0,276. if successful else amplitude),(.35,179. if successful else amplitude*.6),(.65,78. if successful else amplitude*.22),(1,0)))
        kick=sin(pi*u)*.42
        state="controlled_descent" if successful else "failed_descent"
    # Match endpoints: no residual knee kick at beginning/end of each rep.
    if not successful:
        if t<lock:kick*=.85
        elif t<=lock+hold:kick=.12*sin(pi*base.clamp((t-lock)/max(hold,.001)))
    strain=(.18+.50*min(1,lift/220)) if name=="obsession" else 0.
    if not successful and name=="obsession":strain=.25+.64*min(1,lift/160)
    return hang(name,t,lift,kick,strain,state)

# Per-chapter failed practice peaks (peak time, rise, hold, down, lift).
PRACTICE={
 1:{"motivation":[(1.35,.78,.1,.58,122),(3.45,.95,.20,.72,145)],
    "discipline":[(1.8,1.12,.15,.68,120),(4.15,1.25,.13,.72,160),(6.6,1.15,.16,.80,180)],
    "obsession":[(1.65,.98,.1,.65,157),(4.2,1.24,.13,.78,187)]},
 30:{"motivation":[],"discipline":[(13.7,1.25,.15,.8,182),(16.6,1.24,.14,.75,207)],"obsession":[]},
 100:{"motivation":[],"discipline":[],"obsession":[(32.25,1.03,.20,.68,197)]},
 365:{"motivation":[(48.6,1.15,.18,.82,143)],"discipline":[],"obsession":[(43.55,1.0,.24,.75,186)]}
}
# Success timing: count at locked-out support, before controlled descent.
DURATIONS={"discipline":(1.15,.22,.77),"obsession":(.98,.15,.63)}
def scheduled_pose(name,t,ch):
    day=ch["day"]
    for lock in ch["events"][name]:
        rise,hold,down=DURATIONS[name]
        if day==365 and name=="discipline" and lock==46.9:hold=.55;down=.98
        if lock-rise<=t<=lock+hold+down:
            return rep(name,t,lock,rise,hold,down)
    for lock,rise,hold,down,amp in PRACTICE[day][name]:
        if lock-rise<=t<=lock+hold+down:
            return rep(name,t,lock,rise,hold,down,False,amp)
    return hang(name,t,strain=.16 if name=="obsession" else 0)

def seat(t,phone=False):
    # Reuse approved sit/phone animation, but use the phone's day-30 pose
    # independently of EP01's chapter boundaries.
    phase=1.5+.95*sin(t*.7)
    return base._seated(17+phase if phone else phase,phone)

def stand(name,t):
    return base._rest(name,t,True)

def blend(a,b,t,a0,b0,state):
    r=base._blend(a,b,ramp(t,a0,b0),state)
    # Limb depth is relevant only with both hands planted.
    if r["contacts"]["left"]["active"] and r["contacts"]["right"]["active"]:
        r["elbow_depth"]=b.get("elbow_depth",{"l":0.,"r":0.})
        r["bar_front"]=b.get("bar_front",0)
    return r

def motivation(t,ch):
    day=ch["day"]
    if day==1:
        if t<4.35:return scheduled_pose("motivation",t,ch)
        if t<5.00:return blend(hang("motivation",4.35),stand("motivation",5.),t,4.35,5.,"release_land")
        if t<5.68:return blend(stand("motivation",5.),seat(5.68),t,5.,5.68,"sit_down")
        return seat(t)
    if day==30:return seat(t,True)
    if day==100:
        if t<28.7:return seat(t,True)
        if t<29.4:
            r=blend(seat(28.7,True),seat(29.4),t,28.7,29.4,"put_phone_away")
            if t<29.04:
                phone=dict(seat(28.7,True)["phone"]); q=ramp(t,28.7,29.04)
                phone["center"]=(mix(phone["center"][0],155,q),mix(phone["center"][1],1555,q))
                phone["size"]=(43*(1-.6*q),70*(1-.6*q));r["phone"]=phone
            return r
        return seat(t)
    if t<40.6:return seat(t)
    if t<41.65:return blend(seat(40.6),stand("motivation",41.65),t,40.6,41.65,"stand_up")
    if t<44.35:return stand("motivation",t)
    if t<45.18:return blend(stand("motivation",44.35),hang("motivation",45.18),t,44.35,45.18,"jump_grab")
    return scheduled_pose("motivation",t,ch)

def discipline(t,ch):
    day=ch["day"]
    release={1:7.65,30:20.43,100:32.22,365:49.0}[day]
    if day==30 and 14.78<=t<15.22:
        # Deliberate brief hang recovery rather than a jump in a continuous set.
        return hang("discipline",t)
    if t<release:return scheduled_pose("discipline",t,ch)
    if t<release+.67:
        return blend(hang("discipline",release),stand("discipline",release+.67),t,release,release+.67,"release_land")
    return stand("discipline",t)

def obsession(t,ch):
    day=ch["day"]
    release={1:8.25,30:18.1,100:33.45,365:44.60}[day]
    if t<release:return scheduled_pose("obsession",t,ch)
    if t<release+.72:
        return blend(hang("obsession",release,strain=.16),stand("obsession",release+.72),t,release,release+.72,"release_land")
    rec=stand("obsession",t)
    if day==365:
        # A restrained lean toward the winner after coming down; no injury.
        q=ramp(t,45.45,46.5)
        for k in ("head","neck","chest","shoulder_l","shoulder_r","elbow_l","elbow_r"):
            x,y=rec["points"][k];rec["points"][k]=(x-10*q,y+3*q)
        rec["state"]="recovery_look"
    return rec

def evaluate(t):
    if not isfinite(t):raise ValueError(t)
    t=base.clamp(t,0.,DURATION)
    ch=next((c for c in CHAPTERS if t<c["end"]),CHAPTERS[-1])
    day=ch["day"]
    fade_in=1. if day==1 else ramp(t,ch["start"],ch["start"]+.32)
    fade_out=1. if day==365 else 1-ramp(t,ch["end"]-.82,ch["end"]-.48)
    cards=[]
    for c in CHAPTERS[1:]:
        a=c["start"]-.53; b=c["start"]+.18
        if a<=t<=b:
            alpha=ramp(t,a,a+.14)*(1-ramp(t,b-.18,b))
            cards.append({"text":f"{c['day']} DAYS LATER","alpha":alpha})
    counts={n:bisect_right(ch["events"][n],t+1e-8) for n in CENTRES}
    actors=[motivation(t,ch),discipline(t,ch),obsession(t,ch)]
    for a in actors:a["counter"]=counts[a["name"]];a["day"]=day
    return {"time":t,"day":day,"scene_alpha":fade_in*fade_out,"counters":counts,"actors":actors,
            "detached_arms":[],"cards":cards,"weather":"rain" if day==100 else "snow" if day==365 else "none"}

def evaluate_frame(n):
    if not isinstance(n,int) or not 0<=n<N_FRAMES:raise ValueError(n)
    return evaluate(n/FPS)

def numeric_checks():
    max_contact=0.;max_bone=0.;max_step=0.;min_elbow_margin=1e9;states=set();previous=None
    for n in range(N_FRAMES):
        frame=evaluate_frame(n)
        for a in frame["actors"]:
            p=a["points"]; states.add(a["state"])
            assert a["line_width"]==base.LINE_WIDTH and a["head_radius"]==base.HEAD_RADIUS
            assert set(p)==set(base.POINT_NAMES) and all(isfinite(v) for pair in p.values() for v in pair)
            for side,key in (("l","left"),("r","right")):
                contact=a["contacts"][key]
                if contact["active"]:
                    w,e,sh=p["wrist_"+side],p["elbow_"+side],p["shoulder_"+side]
                    z=a.get("elbow_depth",{}).get(side,0.)
                    if a.get("lift",0)>130:
                        margin=(-1 if side=="l" else 1)*(e[0]-sh[0])
                        min_elbow_margin=min(min_elbow_margin,margin)
                    max_contact=max(max_contact,dist(w,contact["target"]))
                    max_bone=max(max_bone,abs(hypot(dist(e,sh),z)-UPPER_ARM),abs(hypot(dist(e,w),z)-LOWER_ARM))
        if previous and previous["day"]==frame["day"] and min(previous["scene_alpha"],frame["scene_alpha"])>.9:
            for a,b in zip(previous["actors"],frame["actors"]):
                max_step=max(max_step,max(dist(a["points"][k],b["points"][k]) for k in base.POINT_NAMES))
        previous=frame
    count_events=0
    for ch in CHAPTERS:
        for name,times in ch["events"].items():
            for k,t in enumerate(times,1):
                a=next(a for a in evaluate(t)["actors"] if a["name"]==name)
                assert a["state"]=="top_support" and a["lift"]>=275.9,(name,t,a["state"])
                assert evaluate(t-1e-4)["counters"][name]==k-1
                assert evaluate(t)["counters"][name]==k
                count_events+=1
    assert evaluate_frame(N_FRAMES-1)["counters"]==CONFIG["ending"]
    assert max_contact<1e-7 and max_bone<1e-6,(max_contact,max_bone)
    assert max_step<45.,max_step
    assert min_elbow_margin>0.,min_elbow_margin
    for n in (0,444,1536,2502,2814,2999):
        a=evaluate_frame(n);evaluate_frame(2999-n);assert a==evaluate_frame(n)
    return {"frames_checked":N_FRAMES,"successful_lockouts_checked":count_events,
            "max_active_contact_error_px":max_contact,"max_3d_arm_length_error_px":max_bone,
            "max_visible_frame_step_px":max_step,"min_turnover_elbow_outward_px":min_elbow_margin,"states":sorted(states),"ending":CONFIG["ending"],
            "visual_status":"not assessed by numeric checks"}

if __name__=="__main__":
    print(json.dumps(numeric_checks(),indent=2))
