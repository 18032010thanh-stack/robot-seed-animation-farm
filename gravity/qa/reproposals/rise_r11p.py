"""R11 P: separate native shaft, detached chain and shoulder-edge scatter.

O/O2 showed that reassigning nine old plume parents to one endpoint fan
removes needed middle-chain support and deposits late grains on the arm.
Keep O2 joined-shaft geometry. Replace only the8090-97assembly plume with
independent stable native grain families in coarse source-observed regions.
The previously reviewed field through8089 and body/window/bone/circle/label
systems stay unchanged. The8090-91phase transition and later retirement are
authored assumptions that still require actual-frame and motion validation.
No source pixels, image inputs, shared canvas/head edits, or claims about
original production technology are used.
"""
import math
import random
import struct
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


# Lower, unequal groups observed during8071–8083. These are authored centres,
# not extracted pixels; jitter/trajectories remain deterministic for all frames.
_DUST_CLUSTERS=((404,287,4.5,4),(426,298,5.5,5),(441,311,6,4),
                (461,307,7,4.5),(486,299,8,3.5),(508,291,7,4),(529,282,4,6))


# Profile coordinates are per-island CanvasUV, not scene coordinates. The
# radial alpha reaches zero at.84: all hexagonal boundary edges lie outside
# that radius, so the geometry itself cannot create a hard polygon rim.
_DUST_PROFILE_STOPS=(
    ((0,1),(.36,.97),(.60,.50),(.73,.12),(.84,0)),
    ((0,1),(.36,1),(.50,.92),(.65,.38),(.77,.07),(.84,0)),
    ((0,.62),(.22,.56),(.45,.31),(.66,.11),(.84,0)),
)
_DUST_PROFILE_SUPPORT=(1.0,1.75,2.05)
_DUST_TONES=((219,225,237,156),(231,237,245,207),
             (247,250,255,237),(255,255,255,255))


def _particle_profile(p,tone,level,kind):
    """One native UV shader per tone/opacity/profile batch; no image nodes."""
    rgb=tuple(v/255 for v in _DUST_TONES[tone][:3])
    opacity=_DUST_TONES[tone][3]/255*level/32
    stops=[]
    for radius,alpha in _DUST_PROFILE_STOPS[kind]:
        # A low-opacity cooler fringe, independently sized from the core.
        fringe=smooth((radius-.38)/.46)
        color=tuple(v*(1-fringe*.10) for v in rgb)
        stops.append((radius,(*color,opacity*alpha)))
    return p.grad((0,0,1),stops)


# Late grains have a cool compact core and a short edge rolloff in the actual
# source8093. These are coarse material/footprint choices, not pixel samples
# or a per-source-grain reconstruction. Early body/window profiles stay C/K.
_M_PLUME_TONES=((180,217,246,211),(197,229,252,241),
                (216,242,255,252),(235,250,255,255))
_M_PLUME_STOPS=(
    ((0,1),(.42,1),(.61,.85),(.74,.18),(.84,0)),
    ((0,1),(.40,1),(.59,.94),(.70,.26),(.84,0)),
    ((0,.87),(.38,.83),(.56,.66),(.69,.18),(.84,0)),
)


def _m_plume_weight(frame):
    # Start after the already-reviewed curved8089 field. Do not return to
    # the early diffuse profile while these same parents become the arrow.
    return smooth((frame-8089)/3)


def _m_plume_profile(p,tone,level,kind,frame,side=0,tail=False):
    weight=_m_plume_weight(frame)
    if not weight:return _particle_profile(p,tone,level,kind)
    old=_DUST_PROFILE_STOPS[kind];new=_M_PLUME_STOPS[kind]
    late_tones=_O_RIGHT_TONES if side else _M_PLUME_TONES
    def value(stops,radius):
        for (a,x),(b,y) in zip(stops,stops[1:]):
            if radius<=b:return clamp(x+(y-x)*(radius-a)/(b-a))
        return stops[-1][1]
    stops=[]
    for radius in sorted({r for r,_ in old+new}):
        old_fringe=smooth((radius-.38)/.46)
        new_fringe=smooth((radius-.55)/.29)
        old_rgb=tuple(v/255*(1-old_fringe*.10) for v in _DUST_TONES[tone][:3])
        new_rgb=tuple(v/255*(1-new_fringe*.035) for v in late_tones[tone][:3])
        old_alpha=_DUST_TONES[tone][3]/255*level/32*value(old,radius)
        new_alpha=late_tones[tone][3]/255*level/32*value(new,radius)
        if tail:
            chalk_tone=late_tones[max(2,tone)]
            goal=tuple(v/255*(1-new_fringe*.035) for v in chalk_tone[:3])
            new_rgb=tuple(a+(b-a)*weight for a,b in zip(new_rgb,goal))
            new_alpha+=(chalk_tone[3]/255*level/32*value(new,radius)-new_alpha)*weight
        rgba=tuple(a+(b-a)*weight for a,b in zip(old_rgb,new_rgb))
        stops.append((radius,(*rgba,old_alpha+(new_alpha-old_alpha)*weight)))
    return p.grad((0,0,1),stops)


def _m_plume_offset(frame,kind,dx,dy):
    # Source late beads are narrow cross-column, with an irregular vertical
    # extent. Preserve their random six-edge outline and longitudinal scale;
    # reduce only the broad profile-dependent cross-column footprint.
    weight=_m_plume_weight(frame)
    across=(.82,.72,.64)[kind]
    return dx*(1+(across-1)*weight),dy*(1+.02*weight)


# Coarse source shaft guides. Top/connected lengths and color evidence are
# recorded inqa/rise_plume_assembly_audit.json. These are four-point native
# curves, not source masks or extracted pixel/particle-centroid meshes.
_O_SHAFT_A=(
    [414.6,218.0,(413.7,226.8,414.3,249.0,415.4,271.5)],
    [494.6,216.6,(494.9,228.0,494.7,251.0,493.0,270.0)],
)
_O_SHAFT_B=(
    [415.3,218.5,(414.8,227.0,413.8,251.0,415.4,271.5)],
    [494.7,216.6,(496.2,235.0,491.5,253.0,493.0,270.0)],
)
_O_RIGHT_TONES=((209,211,239,211),(222,224,247,241),
                (237,239,254,252),(250,251,255,255))
_O_SHAFT_TONES=(('d1e2fd','edfbff','b4d4ef','c2dff8'),
                ('dfe1f9','f6f7ff','c6cae5','d8def3'))


def _o_shaft_screen(frame,side):
    a,b=_O_SHAFT_A[side],_O_SHAFT_B[side]
    t=smooth(frame-8093)
    q=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,
       tuple(x+(y-x)*t for x,y in zip(a[2],b[2]))]
    if frame>=8095:
        old_end=b[2][-2:];target=_ARROW_TIPS[8098][side]
        settle=smooth((min(frame,8098)-8095)/3)
        dx,dy=(target[j]-old_end[j] for j in (0,1))
        v=list(q[2]);v[2]+=dx*.5*settle;v[3]+=dy*.5*settle
        v[4]+=dx*settle;v[5]+=dy*settle;q[2]=tuple(v)
    if frame>=8098:
        dx,dy=(a-b for a,b in zip(_ARROW_TIPS[frame][side],_ARROW_TIPS[8098][side]))
        q=_map_path(q,lambda x,y:(x+dx,y+dy))
    return q














def _o_shaft_core(p,q,width,side,reveal_windows):
    """Narrow partial-coverage core; reused chalk supplies the dominant edge.

    Existing chalk's gray tone/holes were visible as a regular ladder. A
    narrow partially transparent core supports some of the connected material
    without filling every pore as an opaque white lozenge. Its beginning
    tapers over a few native pixels. A single nonoverlapping ribbon sits on
    its own canvas layer; no coplanar UV islands are introduced.
    """
    points,_=_flatten(q)
    if len(points)<2:return
    lengths=[math.dist(a,b) for a,b in zip(points,points[1:])]
    total=sum(lengths);windows=((0.,1.),) if reveal_windows is None else reveal_windows
    normals=[];distance=0.;left=[];right=[]
    for j,(x,y) in enumerate(points):
        prev=points[max(0,j-1)];nxt=points[min(len(points)-1,j+1)]
        dx,dy=nxt[0]-prev[0],nxt[1]-prev[1];length=max(1e-8,math.hypot(dx,dy))
        nx,ny=-dy/length,dx/length;u=distance/max(total,1e-8)
        radius=width*.5*(.78+.16*math.sin(u*9.4+side*.9)+.06*math.cos(u*27.1))
        radius*=smooth(u/.04)
        left.append((x+nx*radius,y+ny*radius));right.append((x-nx*radius,y-ny*radius))
        if j<len(lengths):distance+=lengths[j]
    triangles=[];travel=0.
    def point(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
    for j,length in enumerate(lengths):
        if length<=1e-8:continue
        for lo,hi in windows:
            start=max(travel,lo*total);end=min(travel+length,hi*total)
            if end<=start:continue
            aa,bb=(start-travel)/length,(end-travel)/length
            a=point(left[j],left[j+1],aa);b=point(right[j],right[j+1],aa)
            c=point(right[j],right[j+1],bb);d=point(left[j],left[j+1],bb)
            for tri in ((a,b,c),(a,c,d)):
                area=sum(tri[k][0]*tri[(k+1)%3][1]-tri[(k+1)%3][0]*tri[k][1] for k in range(3))
                if abs(area)>1e-10:triangles.append(tri)
        travel+=length
    if not triangles:return
    a,b,c,d,e,f=p.c.matrix
    def transform(v):return a*v[0]+c*v[1]+e,b*v[0]+d*v[1]+f
    p._emit([tuple(transform(v) for v in tri) for tri in triangles],
            'd5eaffb3' if side==0 else 'e3e7fcb3',p.c.matrix,p.c.clips,'arrow_native_core')


def _o_draw_shaft(p,frame,side,reveal_windows):
    q=_map_path(_o_shaft_screen(frame,side),lambda x,y:_world(frame,x,y))
    width=2.20 if side==0 else 2.50
    _o_shaft_core(p,q,width*.68,side,reveal_windows)
    windows=((0.,1.),) if reveal_windows is None else reveal_windows
    # The first few pixels are the tapered core, not a square full-width cap.
    edges=tuple((max(.035,lo),hi) for lo,hi in windows if hi>max(.035,lo))
    draw_chalk_path(p,q,width,seed=125+side,reveal_windows=edges,
                    tones=_O_SHAFT_TONES[side])



# Assembly phase has three separately authored roles. The joined shaft is
# O2 geometry. These sparse chain/scatter families replace the failed act
# of pulling nine unrelated Mparents down to a mature-arrowtip ring.
# Coordinates describe coarse source-observed envelopes, never per-pixel
# source centroids. All native identities and outlines remain stable.
_P_SCATTER_POLYGONS=(
    ((403.5,258.0),(425.5,257.5),(426.0,264.0),(418.0,272.0),(405.0,269.0)),
    ((486.0,257.0),(500.0,257.0),(512.0,266.0),(510.0,275.0),(493.0,277.0),(486.0,270.0)),
)
_P_SCATTER_COUNTS=(13,18)
_P_CHAIN_COUNTS=(14,10)


def _p_spaced_scatter(side):
    polygon=_P_SCATTER_POLYGONS[side];count=_P_SCATTER_COUNTS[side]
    xmin=min(v[0] for v in polygon);xmax=max(v[0] for v in polygon)
    ymin=min(v[1] for v in polygon);ymax=max(v[1] for v in polygon)
    edges=tuple(zip(polygon,polygon[1:]+polygon[:1]));points=[];serial=1+side*217
    for j in range(count):
        candidates=[]
        while len(candidates)<96:
            x=xmin+(xmax-xmin)*_i_inverse(serial,2)
            y=ymin+(ymax-ymin)*_i_inverse(serial,3);serial+=1
            clearance=min(((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/
                          math.dist(a,b) for a,b in edges)
            if clearance>=.65:candidates.append((x,y,clearance))
        if not points:q=max(candidates,key=lambda v:v[2])
        else:q=max(candidates,key=lambda v:min((v[0]-x)**2+(v[1]-y)**2 for x,y in points))
        points.append(q[:2])
    return tuple(points)


_P_SCATTER_LAYOUT=None


def _p_arc_point(q,u):
    points,_=_flatten(q);lengths=[math.dist(a,b) for a,b in zip(points,points[1:])]
    target=clamp(u)*sum(lengths);travel=0.
    for a,b,length in zip(points,points[1:],lengths):
        if target<=travel+length:
            t=(target-travel)/max(length,1e-10)
            return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
        travel+=length
    return points[-1]


def _p_chain_grain(frame,side,j):
    count=_P_CHAIN_COUNTS[side];identity=300+side*20+j
    phase=identity*2.399963229728653+.41
    u=.025+.83*(j+.65+.18*math.sin(phase))/(count+.2)
    x,y=_p_arc_point(_o_shaft_screen(frame,side),u)
    bend=1-smooth((frame-8090)/3)
    late=1-smooth((frame-8093)/2)
    if side==0:
        x-=4.8*math.sin(math.pi*clamp(u/.70))*bend
        x+=(1.0*math.sin(u*18.0+.3)+1.25*smooth((u-.60)/.18))*late
    else:x+=(.75*math.sin(u*17.0+.2)+1.0*smooth((u-.63)/.18))*late
    # u is actual shaft arclength, not a target-y or Bezierparameter.
    # The same authored chain fraction is consumed monotonically as the
    # connected material reaches it; it never moves down into a tail fan.
    consumed=0.
    for f in range(8090,frame+1):
        windows=_ARROW_SHAFT_REVEAL.get(f,((0.,1.),))
        consumed=max(consumed,max((min(smooth((u-lo+.01)/.04),
                                          smooth((hi-u+.005)/.055))
                                      for lo,hi in windows),default=0.))
    presence=smooth((frame-8089)/2)*(1-consumed)
    radius=.90+(.95 if j%5==2 else .65)*abs(math.sin(j*2.17+.8+side))
    level=round((28+(j*7)%5)*presence)
    return identity,x,y,radius,.22*math.sin(phase),.66,1.10,level,2+(j%4==0)


def _p_scatter_grain(frame,side,j,point):
    count=_P_SCATTER_COUNTS[side];identity=400+side*30+j
    phase=identity*2.399963229728653+.71
    x,y=point;centre=(415.0,265.3) if side==0 else (498.5,266.7)
    contract=1-.22*smooth((frame-8094)/3)
    x=centre[0]+(x-centre[0])*contract+.40*math.sin(phase+(frame-8090)*.24)
    y=centre[1]+(y-centre[1])*contract+.30*math.cos(phase+(frame-8090)*.19)
    # Source left forearm specks diminish before its edge cloud. Right
    # loose shoulder cluster is stronger8092-94 and mostly gone by8097.
    if side==0:
        y+=2.3*(1-smooth((frame-8090)/3))*smooth((point[1]-264)/5)
        death=8095.4+2.2*((j*7+3)%count)/(count-1)
        if point[1]>269:death=min(death,8094.6)
    else:death=8095.1+1.9*((j*7+3)%count)/(count-1)
    presence=smooth((frame-8089)/2)*(1-smooth((frame-(death-1.0))/1.0))
    radius=.85+.57*abs(math.sin(j*1.93+.5+side))
    if j in (0,6):radius*=1.13
    level=round((26+(j*11)%7)*presence)
    return identity,x,y,radius,.7*math.sin(phase),.83,1.0,level,2+(j%3==0)


def _p_assembly_particles(p,frame):
    if not 8090<=frame<=8097:return
    global _P_SCATTER_LAYOUT
    if _P_SCATTER_LAYOUT is None:_P_SCATTER_LAYOUT=tuple(_p_spaced_scatter(s) for s in (0,1))
    batches={};identities={};records=[]
    for side in (0,1):
        records.extend((side,1,'chain',_p_chain_grain(frame,side,j)) for j in range(_P_CHAIN_COUNTS[side]))
        records.extend((side,0,'scatter',_p_scatter_grain(frame,side,j,point))
                       for j,point in enumerate(_P_SCATTER_LAYOUT[side]))
    for side,kind,family,row in records:
        identity,x,y,radius,angle,across,along,level,tone=row
        if level<=0:continue
        level=min(32,level);phase=identity*2.399963229728653
        centre=_world(frame,x,y);contour=[];uv=[]
        ca,sa=math.cos(angle),math.sin(angle)
        for j in range(6):
            theta=phase+j*math.pi/3
            edge=.84+.18*math.sin(identity*.71+j*2.4)+.07*math.cos(identity*.37+j*1.9)
            dx=math.cos(theta)*radius*edge*across;dy=math.sin(theta)*radius*edge*along
            contour.append(_world(frame,x+dx*ca-dy*sa,y+dx*sa+dy*ca))
            uv.append((math.cos(theta),math.sin(theta)))
        key=(side,tone,level,kind);tris,tex=batches.setdefault(key,([],[]))
        tris.extend((centre,contour[j],contour[(j+1)%6]) for j in range(6))
        tex.extend(((0,0),uv[j],uv[(j+1)%6]) for j in range(6))
        identities.setdefault(key,[]).append((identity,0))
    a,b,c,d,e,f=p.c.matrix
    def transform(v):return a*v[0]+c*v[1]+e,b*v[0]+d*v[1]+f
    for (side,tone,level,kind),(tris,uv) in sorted(batches.items()):
        gradient=_m_plume_profile(p,tone,level,kind,frame,side,True)
        obj=_emit_particle_batch(p,[tuple(transform(v) for v in t) for t in tris],uv,
                                 gradient,identities[(side,tone,level,kind)])
        if obj is not None:
            obj['particle_profile']='R11P_separate_chain_and_edge_scatter'
            obj['particle_family_scope']='chain300-329;leftscatter400-412;rightscatter430-447'


def _particle_depth_layers(triangles,identities):
    """Stable ID-ordered layers only where the actual island triangles overlap.

    All six triangles of a native grain share a layer. Intersections use the
    actual authored triangle support, not circle radii or reference pixels.
    A later semantic ID is in front of an earlier ID whenever they overlap;
    depth order therefore cannot flip merely because an unrelated island is
    added to another part of the field. Longest-path depth avoids that risk
    of an unconstrained greedy graph coloring.
    """
    if len(triangles)!=len(identities)*6 or len(set(identities))!=len(identities):
        raise ValueError('Native particle depth identities must match six-triangle islands')
    # Blender stores mesh coordinates as float32. Test the exact support
    # that will be stored, so a double-only gap cannot hide a rounded overlap.
    def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
    stored=[tuple((f32(x),f32(y)) for x,y in tri) for tri in triangles]
    islands=[stored[j*6:(j+1)*6] for j in range(len(identities))]
    boxes=[]
    for island in islands:
        points=[p for tri in island for p in tri]
        boxes.append((min(p[0] for p in points),min(p[1] for p in points),
                      max(p[0] for p in points),max(p[1] for p in points)))
    def triangle_overlap(a,b):
        # Strict separating-axis test for two convex triangles. Touching
        # boundaries alone do not create a positive-area UV ambiguity.
        for polygon in (a,b):
            for u,v in zip(polygon,polygon[1:]+polygon[:1]):
                dx,dy=v[0]-u[0],v[1]-u[1]
                aa=[-dy*p[0]+dx*p[1] for p in a]
                bb=[-dy*p[0]+dx*p[1] for p in b]
                if max(aa)<=min(bb)+1e-10 or max(bb)<=min(aa)+1e-10:
                    return False
        return True
    order=sorted(range(len(identities)),key=lambda j:identities[j])
    layers=[0]*len(identities);edges=[]
    for position,j in enumerate(order):
        box=boxes[j]
        for k in order[:position]:
            other=boxes[k]
            if box[2]<=other[0] or other[2]<=box[0] or box[3]<=other[1] or other[3]<=box[1]:
                continue
            if not any(triangle_overlap(a,b) for a in islands[j] for b in islands[k]):
                continue
            edges.append((k,j))
            layers[j]=max(layers[j],layers[k]+1)
        if layers[j]>=8:
            raise RuntimeError('Particle overlap needs more than eight guarded depth layers')
    return tuple(layers),tuple(edges)


def _emit_particle_batch(p,triangles,uv_triangles,gradient,identities):
    """Attach each irregular grain's local UVs to the native mesh batch."""
    if p.c.clips:
        raise RuntimeError('R09c particle UV islands require the actual unclipped rise layer')
    if len(triangles)!=len(uv_triangles):
        raise ValueError('Particle geometry/UV triangle counts differ')
    layers,overlaps=_particle_depth_layers(triangles,identities)
    if not p.layer_step>0:raise RuntimeError('Native particle layer gap must be positive')
    depth_step=p.layer_step/8.
    obj=p._emit(triangles,gradient,p.c.matrix,[], 'chalk_dust')
    if obj is None or len(obj.data.polygons)!=len(triangles):
        raise RuntimeError('Particle UV map cannot be assigned after omitted or clipped triangles')
    layer=obj.data.uv_layers.get('CanvasUV')
    if layer is None:raise RuntimeError('Native CanvasUV layer is missing')
    for face,tri,uv in zip(obj.data.polygons,triangles,uv_triangles):
        area=sum(tri[i][0]*tri[(i+1)%3][1]-tri[(i+1)%3][0]*tri[i][1] for i in range(3))
        # native_canvas._emit reverses positive y-down winding for +Z.
        if area>0:uv=tuple(reversed(uv))
        if len(face.loop_indices)!=3:raise RuntimeError('Particle face is not a triangle')
        for loop,value in zip(face.loop_indices,uv):layer.data[loop].uv=value
    # Unique native triangle vertices make this a Z-only edit. Each whole
    # island stays planar; the maximum offset is7/8 of one canvas layer,
    # leaving a full1/8 gap to the next material batch or chalk object.
    for face in obj.data.polygons:
        depth=layers[face.index//6]*depth_step
        for vertex in face.vertices:obj.data.vertices[vertex].co.z=depth
    obj.data.update()
    obj['particle_depth_scheme']='stable_ID_positive_area_overlap_layers_L2'
    obj['particle_depth_step']=depth_step
    obj['particle_depth_max_layer']=max(layers,default=0)
    obj['particle_depth_overlap_pair_count']=len(overlaps)
    obj['particle_depth_ID_layers']=','.join(f'{a}:{b}@{z}' for (a,b),z in zip(identities,layers))
    obj['particle_profile']='R09c_native_UV_core_fringe'
    obj['particle_islands']=len(triangles)//6
    return obj



# Coarse authored screen-space regions: centre x/y plus two spread scales.
# They are not a per-pixel trace or a source component/centroid point cloud.
# Source8077/8083 dark-cloth QA shows unequal patches from left fold to hem
# and right leg. Existing C radius/profile controls are deliberately separate.
_DUST_FIELD_8077=((404.5,294.0,5.6,7.0),(430.5,300.8,6.0,7.0),
                  (449.0,313.7,6.5,4.3),(465.0,299.0,7.0,7.4),
                  (489.5,301.0,8.5,7.3),(517.0,302.0,7.2,7.0),
                  (529.0,286.7,4.0,6.5))
_DUST_FIELD_8083=((405.5,294.0,5.7,7.3),(430.5,301.0,6.3,7.5),
                  (452.0,313.0,6.7,4.8),(468.0,304.0,8.4,7.4),
                  (493.5,298.0,8.5,7.3),(518.0,298.0,8.3,7.3),
                  (531.0,279.8,3.8,8.4))
# Five strongest faint onset marks observed at8071. Their correspondence to
# these existing native IDs is an authored assumption, not observed tracking.
_DUST_ONSET={1:(432.5,307.5),56:(402.5,318.5),61:(434.0,316.5),
             63:(446.0,325.5),85:(443.0,338.0)}
# Early column grains become an off-axis cloud, not points on a shaft.
# The third region crosses the dark face edge; its size/opacity is authored
# from visual inspection, excluded from automatic skin-free QA measurements.
_DUST_UPPER_AREAS=((398.5,234.8,6.2,8.0,.46),
                   (415.0,242.5,8.0,6.4,.39),
                   (492.5,234.5,7.0,9.5,.34))
_DUST_UPPER_GROUP=(0,0,2,0,1,2,1,0,2,1,0,2,1,0)
# Three loose groups span the dark monitor and wall gap. This supplies the
# source's separated window-side specks; the original x>=434 label targets
# could not place them there before convergence.
_DUST_LABEL_AREAS=((422.0,194.5,3.5,3.7,.62),
                   (440.5,190.5,4.0,5.8,.52),
                   (463.0,180.0,7.8,8.0,.40))
_DUST_LABEL_GROUP=(0,1,2,1,0,2,0,1,2,2)


def _particle_field(frame,i,ci,start,phase):
    """Return authored early position/opacity and a bounded C blend weight."""
    weight=1-smooth((frame-8083)/6)
    if weight<=0:return 0.0,0.0,1.0,0.0
    old_x,old_y,old_sx,old_sy=_DUST_CLUSTERS[ci]
    nx=(start[0]-old_x)/old_sx;ny=(start[1]-old_y)/old_sy
    t=smooth((frame-8077)/6)
    a,b=_DUST_FIELD_8077[ci],_DUST_FIELD_8083[ci]
    cx,cy,sx,sy=(v+(w-v)*t for v,w in zip(a,b))
    x=cx+nx*sx+.7*math.sin(phase+(frame-8071)*.14)
    y=cy+ny*sy+.6*math.cos(phase*1.3+(frame-8071)*.11)
    opacity=1.0
    if i in _DUST_ONSET:
        onset_x,onset_y=_DUST_ONSET[i];release=smooth((frame-8071)/6)
        x=onset_x+(x-onset_x)*release
        y=onset_y+(y-onset_y)*release
    cloud=None
    if 146<=i<160:cloud=_DUST_UPPER_AREAS[_DUST_UPPER_GROUP[i-146]]
    elif 188<=i<198:cloud=_DUST_LABEL_AREAS[_DUST_LABEL_GROUP[i-188]]
    if cloud is not None:
        qx,qy,qw,qh,cloud_alpha=cloud
        # Vertical and lateral goals come from different cloud areas; there
        # is no common curve/shaft x coordinate before the chalk formation.
        gx=qx+nx*qw+.8*math.sin(phase*1.7)
        gy=qy+ny*qh+.8*math.cos(phase*.7)
        release=smooth((frame-8077)/6)
        x+=(gx-x)*release;y+=(gy-y)*release
        opacity+= (cloud_alpha-opacity)*release
    return x,y,opacity,weight

# Sparse manually observed plume bends in source screen units (960x540).
# Six guide points describe a continuous region, not a list of image pixels.
# Individual ID correspondence and interpolation are authored assumptions.
_E_LEFT_GUIDES={
    8083:((411.,254.),(398.,248.),(402.,241.),(411.,236.),(400.,228.),(407.,222.)),
    8087:((417.,265.),(416.,253.),(403.,245.),(407.,233.),(417.,226.),(413.,220.)),
    8089:((418.,266.),(414.,251.),(407.,242.),(411.,232.),(415.,225.),(413.,218.)),
    8092:((416.,266.),(416.,253.),(412.,242.),(413.,233.),(414.,224.),(414.,218.)),
}
_E_RIGHT_GUIDES={
    8083:((508.,268.),(502.,260.),(498.,251.),(495.,240.),(493.,231.),(477.,222.)),
    8087:((505.,275.),(500.,263.),(495.,249.),(495.,238.),(493.,228.),(496.,220.)),
    8089:((501.,275.),(497.,263.),(493.,250.),(495.,240.),(493.,229.),(495.,219.)),
    8092:((497.,275.),(495.,263.),(494.,250.),(494.,240.),(494.,229.),(494.,219.)),
}
_E_WINDOW_AREAS={
    8083:((427.,196.,7.5,3.5),(445.,193.,4.8,5.),(466.,185.,6.5,5.5)),
    8087:((441.,192.,4.5,5.5),(459.,191.,5.8,7.5),(479.,197.,4.8,6.)),
    8089:((441.,191.5,4.5,5.5),(459.,190.,5.8,7.),(478.,195.,5.2,6.)),
    8092:((440.,191.,5.,9.),(459.,186.,9.,10.),(478.,190.,9.,10.)),
}
# Unequal inter-clump spacing; two IDs share each loose clump, with different
# offsets and footprints. No new RNG draws or duplicate particle islands.
_E_LEFT_SAMPLES=(.025,.105,.155,.245,.305,.395,.435,.505,.585,.635,.735,.815,.905,.985)
_E_RIGHT_SAMPLES=(.035,.155,.325,.455,.625,.805,.975)


def _e_key(frame,keys):
    frames=sorted(keys)
    if frame<=frames[0]:return keys[frames[0]]
    for a,b in zip(frames,frames[1:]):
        if frame<=b:
            t=smooth((frame-a)/(b-a))
            return tuple(tuple(x+(y-x)*t for x,y in zip(u,v)) for u,v in zip(keys[a],keys[b]))
    return keys[frames[-1]]


def _e_curve(points,u):
    """A small Catmull-Rom guide gives a bend without a faceted path."""
    q=clamp(u)*(len(points)-1);j=min(len(points)-2,int(q));t=q-j
    p0=points[max(0,j-1)];p1=points[j];p2=points[j+1];p3=points[min(len(points)-1,j+2)]
    return tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
                 for a,b,c,d in zip(p0,p1,p2,p3))


# Coarse source-observed cloud envelopes in960x540screen coordinates.
# Point locations below are generated from low-discrepancy candidates; none
# is a measured image centroid. Child islands may extend beyond the envelope.
_I_WINDOW_ENVELOPES=(
    ((431.,182.),(446.,182.),(446.,199.),(433.,201.)),
    ((449.,180.),(474.,179.),(482.,188.),(480.,207.),(454.,210.),(448.,196.)),
    ((484.,192.),(494.,191.),(498.,204.),(491.,209.),(483.,204.)),
)
_I_MONITOR_IDS=(189,194,197,203,205,215)
_I_HEAD_IDS=(190,199,202,214)
_I_BRIGHT_PARENTS=(189,194,200,205,211)


def _i_weight(frame):
    return smooth((frame-8083)/4)*(1-smooth((frame-8089)/3))


def _i_inverse(n,base):
    result=0.;power=1./base
    while n:
        n,digit=divmod(n,base);result+=digit*power;power/=base
    return result


def _i_window_layout():
    """Spaced, deterministic composition; independent of body Gaussian seeds.

    Each parent chooses among128new Halton candidates. Boundary clearance
    prevents the brightest cores from escaping upward. Maximin selection
    spreads coverage within an envelope instead of piling profiles together.
    The layout is generated once, not resampled per frame.
    """
    groups=(_I_MONITOR_IDS,
            tuple(i for i in range(188,218) if i not in _I_MONITOR_IDS+_I_HEAD_IDS),
            _I_HEAD_IDS)
    result={};all_points=[]
    for group,(polygon,parents) in enumerate(zip(_I_WINDOW_ENVELOPES,groups)):
        xmin=min(p[0] for p in polygon);xmax=max(p[0] for p in polygon)
        ymin=min(p[1] for p in polygon);ymax=max(p[1] for p in polygon)
        edges=tuple(zip(polygon,polygon[1:]+polygon[:1]))
        chosen=[];serial=1+group*137
        # Fixed permutation balances existing profile classes without a new
        # random draw or a position list for individual source particles.
        order=sorted(parents,key=lambda i:((i-188)*17+7)%31)
        for identity in order:
            candidates=[]
            while len(candidates)<128:
                u=_i_inverse(serial,2);v=_i_inverse(serial,3);serial+=1
                point=(xmin+(xmax-xmin)*u,ymin+(ymax-ymin)*v)
                clearance=min(((b[0]-a[0])*(point[1]-a[1])-
                               (b[1]-a[1])*(point[0]-a[0]))/
                              math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in edges)
                if clearance>=1.2:candidates.append(point)
            def score(point):
                if not chosen:
                    # First member starts away from envelope boundaries.
                    return min(((b[0]-a[0])*(point[1]-a[1])-
                                (b[1]-a[1])*(point[0]-a[0]))/
                               math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in edges)
                return min((point[0]-q[0])**2+(point[1]-q[1])**2
                           for q in all_points)
            point=max(candidates,key=score)
            result[identity]=point;chosen.append(point);all_points.append(point)
    return result


_I_WINDOW_LAYOUT=_i_window_layout()


def _i_window(frame,i,phase,x,y,opacity):
    weight=_i_weight(frame)
    if not weight:return x,y,opacity
    px,py=_I_WINDOW_LAYOUT[i]
    # Shared slow drift preserves empty-space control. Small bounded phase
    # motion avoids a rigid translation without collapsing parent spacing.
    drift=smooth((frame-8087)/2)
    px+=.5*drift+.15*math.sin(phase+(frame-8087)*.15)
    py+=.5*drift+.15*math.cos(phase*1.2+(frame-8087)*.13)
    x+=(px-x)*weight;y+=(py-y)*weight
    if i in _I_BRIGHT_PARENTS:opacity=min(1.,opacity+.08*weight)
    return x,y,opacity


def _i_primary_scale(frame,i):
    return 1.+.12*_i_weight(frame) if i==194 else 1.


def _e_upper_field(frame,i,ci,start,birth,phase):
    """Position, opacity, shape controls; zero outside the bounded plume edit."""
    weight=smooth((frame-8080)/3)*(1-smooth((frame-8091)/3))
    weight*=smooth((frame-birth)/2.5)
    if i<146 or weight<=0:return None
    nx=(start[0]-_DUST_CLUSTERS[ci][0])/_DUST_CLUSTERS[ci][2]
    ny=(start[1]-_DUST_CLUSTERS[ci][1])/_DUST_CLUSTERS[ci][3]
    growth=smooth((frame-8083)/4)
    if i<188:
        j=i-146;side=0 if j%3!=2 else 1
        rank=(j//3)*2+j%3 if side==0 else j//3
        samples=_E_LEFT_SAMPLES if side==0 else _E_RIGHT_SAMPLES
        group=rank//2;member=rank%2
        u=samples[group]+(.010 if member else -.013)+.009*math.sin(phase+(frame-8083)*.17)
        guides=_e_key(frame,_E_LEFT_GUIDES if side==0 else _E_RIGHT_GUIDES)
        x,y=_e_curve(guides,u)
        # The early region has real lateral breadth; its later crooked
        # centreline remains independent of the terminal straight arrow.
        spread=(3.9-2.6*growth) if side==0 else (4.4-2.1*growth)
        x+=spread*(.62*nx+.30*math.sin(phase*1.4))
        y+=1.5*ny+.45*math.cos(phase+(frame-8083)*.11)
        xa,ya=_e_curve(guides,u-.025);xb,yb=_e_curve(guides,u+.025)
        angle=math.atan2(yb-ya,xb-xa)+.55*math.sin(phase*1.3)
        opacity=(.54+.42*growth)*(.72+.28*(.5+.5*math.sin(phase*1.7)))
    else:
        group=(i-188)%3
        x,y,sx,sy=_e_key(frame,_E_WINDOW_AREAS)[group]
        x+=nx*sx+.7*math.sin(phase+(frame-8083)*.15)
        y+=ny*sy+.7*math.cos(phase*1.2+(frame-8083)*.13)
        angle=phase+.30*math.sin((frame-8083)*.16)
        opacity=(.35+.54*growth)*(.72+.28*(.5+.5*math.sin(phase*1.7)))
        # A few existing bright-core IDs carry the source's compact white
        # clumps; the diffuse/small profiles retain their weaker alpha.
        if i%11 in (2,4,7):
            opacity=(.58+.42*growth)*(.88+.12*(.5+.5*math.sin(phase*1.7)))
        # Keep the same E handover timing after8089. Region and opacity
        # refinements return continuously to the existing8092 state.
        handover=smooth((frame-8089)/3)
        e_alpha=(.37+.50*growth)*(.67+.33*(.5+.5*math.sin(phase*1.7)))
        opacity+=(e_alpha-opacity)*handover
        x,y,opacity=_i_window(frame,i,phase,x,y,opacity)
    # Footprint refinement is phase-specific: no new anisotropy at8083,
    # only moderate aspect changes once the actual late plume develops.
    # Keep E's later handover unchanged rather than retiming chalk reveal.
    mode=(i*7)%13
    e_major=1.85 if mode<4 else (1.28 if mode<9 else .84)
    e_minor=.65 if mode<4 else (.83 if mode<9 else 1.12)
    shape_growth=smooth((frame-8083)/6)
    major=1+((1.42 if mode<4 else (1.18 if mode<9 else .94))-1)*shape_growth
    minor=1+((.88 if mode<4 else (.94 if mode<9 else 1.05))-1)*shape_growth
    shape_return=smooth((frame-8089)/3)
    major+=(e_major-major)*shape_return;minor+=(e_minor-minor)*shape_return
    angle*=shape_growth+(1-shape_growth)*shape_return
    return x,y,opacity,weight,angle,major,minor


def _l_window_child_support(frame,i):
    """Coarse fragments outlive layout return while the observed 5/0 gathers.

    Parent lifetime/arrival remains authoritative. This bounded envelope is
    only for the middle-wall family; it does not retime parents or glyphs.
    Values are authored from the visible coarse cloud, not source particles.
    """
    if frame<=8090 or i<188 or i in _I_MONITOR_IDS+_I_HEAD_IDS:
        return _i_weight(frame)
    if frame>=8096:return 0.
    # Coarse detached pieces remain visible at8094, with only a small
    # non-glyph residue at8095. Parent death still clips every child.
    keys=((8090,_i_weight(8090)),(8091,.82),(8092,.88),
          (8093,.84),(8094,.64),(8095,.22),(8096,0.))
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if frame<=b:return x+(y-x)*smooth((frame-a)/(b-a))
    return 0.


def _window_subfragments(frame,i,r,phase,level,tone):
    """Bounded compound footprint for an existing window parent only.

    A semantic parent may have a small core neighbour and/or a detached chip.
    Parent birth/arrival/death remain unchanged. Middle-wall child support
    is separated from the layout return by L. The deterministic
    identity selector makes54maximum window islands, not54new particles.
    """
    if i<188 or frame<=8083 or frame>=8096:return ()
    growth=_l_window_child_support(frame,i)
    mode=(i-188)%5
    parts=2 if mode==0 else (1 if mode in (1,3) else 0)
    result=[]
    for part in range(1,parts+1):
        alpha=.90 if part==1 else .76
        child_level=max(0,min(32,round(level*growth*alpha)))
        if not child_level:continue
        angle=phase+part*2.11+.15*math.sin((frame-8083)*.20+phase)
        distance=min(2.6,max(1.4,r*(1.10 if part==1 else 1.75)))
        # These design-unit caps correspond to a few native pixels. They
        # do not alter the parent radius or any body/arrow dust footprint.
        child_radius=min(1.15,max(.62,r*(.74 if part==1 else .56)))
        ox=distance*math.cos(angle);oy=distance*math.sin(angle)
        aspect=.65+.35*abs(math.sin(i*.31+part))
        result.append((part,ox,oy,child_radius,angle,aspect,child_level,max(2,tone)))
    return result


def _j_window_fragment(frame,i,part,radius,level):
    """Correct fine-pixel support only; keep centre/shape/identity/timing."""
    if i in _I_HEAD_IDS:return radius,level
    weight=_l_window_child_support(frame,i)
    if weight<=0:return radius,level
    monitor=i in _I_MONITOR_IDS
    # Source fine highlights typically occupy3–4native pixels across,
    # versus I's weak2–3pixel child islands. This bounded scale/floor acts
    # only on existing small children, not30parent cores or the full field.
    goal=min(1.50 if monitor else 1.55,
             max(.90,radius*(1.32 if monitor else 1.34)))
    radius+=(goal-radius)*weight
    # Detached second chips were deliberately weaker inG. A modest extra
    # gain helps them survive pixel integration; oldzero-level children
    # are still omitted upstream, so no onset/end or island count changes.
    gain=(.12 if part==1 else .20) if monitor else (.18 if part==1 else .28)
    level=min(32,max(1,round(level*(1+gain*weight))))
    return radius,level


# Six parents without a Gchild get one detached visible flake. Six existing
# middle-wall compounds receive one supporting lobe near child1. Budgets
# derive from the coarse missing coverage, not a source-centroid list.
_K_DETACHED_IDS=(192,195,200,207,210,217)
_K_LOBED_IDS=(191,193,196,204,208,213)


def _k_detached_offset(i,phase):
    """Find an interior offset with room from other fixed Iparent centres."""
    px,py=_I_WINDOW_LAYOUT[i];polygon=_I_WINDOW_ENVELOPES[1]
    edges=tuple(zip(polygon,polygon[1:]+polygon[:1]));candidates=[]
    for j in range(36):
        angle=phase+j*2.399963229728653
        distance=3.15+.55*(.5+.5*math.sin(i*.61+j*1.7))
        ox,oy=distance*math.cos(angle),distance*math.sin(angle)
        point=(px+ox,py+oy)
        clearance=min(((b[0]-a[0])*(point[1]-a[1])-
                       (b[1]-a[1])*(point[0]-a[0]))/
                      math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in edges)
        if clearance<1.15:continue
        separation=min(math.hypot(point[0]-q[0],point[1]-q[1])
                       for identity,q in _I_WINDOW_LAYOUT.items() if identity!=i)
        candidates.append((separation,ox,oy,angle))
    if not candidates:raise RuntimeError('No valid middle-wall native flake offset')
    _,ox,oy,angle=max(candidates)
    return ox,oy,angle


def _k_window_visibility(x,y,ox,oy):
    # Added islands are specifically middle-wall details. A few original
    # parents still cross the lower field in8084 or converge above it in8091;
    # preserve those tracks without adding new lobes outside this region.
    margin=min(x+ox-449.,482.-x-ox,y+oy-178.,213.-y-oy)
    return smooth(margin/2.)


def _k_window_subfragments(frame,i,r,phase,level,tone,x,y):
    parts=list(_window_subfragments(frame,i,r,phase,level,tone))
    if frame<=8083 or frame>=8096:return parts
    growth=_l_window_child_support(frame,i)
    if i in _K_DETACHED_IDS:
        ox,oy,angle=_k_detached_offset(i,phase)
        presence=_k_window_visibility(x,y,ox,oy)
        child_level=max(0,min(32,round(level*growth*.79*presence)))
        if child_level:
            # Values are pre-J: that unchanged fine-support helper produces
            # radiusabout1.33–1.47 at peak. Aspect avoids long thin slivers.
            radius=.99+.11*abs(math.sin(i*.73))
            aspect=.80+.15*abs(math.sin(phase))
            parts.append((3,ox,oy,radius,angle,aspect,child_level,max(2,tone)))
    elif i in _K_LOBED_IDS:
        first=next((part for part in parts if part[0]==1),None)
        if first is not None:
            _,ox,oy,_,angle,_,child_level,child_tone=first
            turn=angle+.90+.25*math.sin(phase)
            distance=.65+.18*abs(math.sin(i*.43))
            ox+=distance*math.cos(turn);oy+=distance*math.sin(turn)
            presence=_k_window_visibility(x,y,ox,oy)
            child_level=max(0,min(32,round(child_level*.78*presence)))
            if child_level:
                radius=.69+.08*abs(math.sin(i*.41))
                parts.append((4,ox,oy,radius,turn,.90,child_level,child_tone))
    return parts


def _particles(p,frame):
    if not 8071<=frame<=8097:return
    rng=random.Random(8071)
    bone_points=_flatten(LEFT_BONE)[0]+_flatten(RIGHT_BONE)[0]
    arrow_paths=(_flatten(ARROW_L)[0],_flatten(ARROW_R)[0])
    arrow_points=arrow_paths[0]+arrow_paths[1]
    batches={};identities={}
    # Same218 identities and RNG draws as R09b. Core/fringe support is
    # assigned by stable identity; there is no global radius/count increase.
    for i in range(218):
        if i<146:
            birth=8070.2+11*rng.random()**.72
            end=8089.5+rng.uniform(0,4.2);arrival=end
            target=bone_points[rng.randrange(len(bone_points))]
            ci=rng.randrange(len(_DUST_CLUSTERS))
        elif i<188:
            birth=8076+rng.uniform(0,6.5)
            end=8093+rng.uniform(0,4.5)
            arrival_draw=rng.random()
            point_draw=rng.randrange(len(arrow_points))
            j=i-146;side=0 if j%3!=2 else 1
            # Fourteen existing grains now reach the observed window/left
            # column by8083. Remaining grains feed unequal lower clumps;
            # they are not extra particles or complete chalk shafts.
            early=j<14
            if early:
                birth=min(birth,8077.0+(j%5)*.37)
                arrival=8081.4+arrival_draw*2.0
                v=.08+.57*((point_draw%31)/30)
            else:
                arrival=8088+arrival_draw*5
                v=.38+.62*((point_draw%37)/36)
            q=ARROW_L if side==0 else ARROW_R
            target=(q[0]+(q[-1][-2]-q[0])*v,q[1]+(q[-1][-1]-q[1])*v)
            ci=0 if side==0 else 5
        else:
            # Ten rather than six of the same30 label grains take the
            # earlier route. Source8083 has sparse upper grains already.
            early=i<198
            birth=(8074.5+rng.uniform(0,2)) if early else (8079+rng.uniform(0,4))
            end=8094+rng.uniform(0,3.8)
            arrival=(8083+rng.uniform(0,2)) if early else (8087+rng.uniform(0,4))
            target=(rng.uniform(434,488),rng.uniform(178,202))
            ci=rng.choice((1,2,4))
        cx,cy,sx,sy=_DUST_CLUSTERS[ci]
        start=(cx+max(-2,min(2,rng.gauss(0,1)))*sx,
               cy+max(-2,min(2,rng.gauss(0,1)))*sy)
        radius=rng.uniform(.28,1.20)*(1.38 if rng.random()<.12 else 1)
        phase=rng.uniform(0,2*math.pi);stretch=rng.uniform(.54,1.18)
        shape=[rng.uniform(.68,1.18) for _ in range(6)]
        tone=rng.choices(range(4),weights=(.29,.34,.28,.09))[0]
        if frame<birth or frame>end:continue
        u=clamp((frame-birth)/(arrival-birth))
        t=u**1.6 if i<146 else smooth(u)
        scatter=1-t
        x=start[0]*(1-t)+target[0]*t+scatter*math.sin(phase+u*4)*4
        y=start[1]*(1-t)+target[1]*t+scatter*math.cos(phase+u*3)*3
        if 146<=i<188:
            # Source lower columns remain crooked, discontinuous clumps at
            #8091/8093. Their offset settles before the mature8098 anchors.
            loose=1-smooth((frame-8093)/3)
            lower=clamp((target[1]-232)/35)
            x+=loose*(1.3+2.9*lower)*math.sin(phase+u*1.7)
            y+=loose*(.7+1.5*lower)*math.cos(phase*1.3)
        if 146<=i<188:
            # Vertical arrival is not lateral settling. Keep the same rise
            # and lifetime, but retain an irregular upper cloud at8083.
            # This extra dispersion is exactly zero from8089; R09b's later
            # off-axis lower clumps and mature anchors remain unchanged.
            lateral=1-smooth((frame-8083)/6)
            rise_presence=smooth((frame-birth)/3)
            x+=lateral*rise_presence*(7.5*math.sin(phase)+3.0*math.sin(phase*2.1+i))
            y+=lateral*rise_presence*2.7*math.cos(phase*1.3)
        field_x,field_y,field_alpha,field_weight=_particle_field(frame,i,ci,start,phase)
        if field_weight:
            x+=(field_x-x)*field_weight;y+=(field_y-y)*field_weight
        field_opacity=1+(field_alpha-1)*field_weight
        upper=_e_upper_field(frame,i,ci,start,birth,phase)
        shape_weight=0.;shape_angle=0.;shape_major=1.;shape_minor=1.
        if upper is not None:
            ex,ey,ea,ew,shape_angle,shape_major,shape_minor=upper
            x+=(ex-x)*ew;y+=(ey-y)*ew
            field_opacity+=(ea-field_opacity)*ew
            shape_weight=ew
        kind=0 if i%11<2 else (1 if i%11<8 else 2)
        r=radius*(.70+.30*smooth((frame-8071)/12))*_DUST_PROFILE_SUPPORT[kind]
        # Source8071 remains faint; its support must nevertheless survive
        # pixel integration. Birth/death alter opacity, not the grain radius.
        visibility=.22+.78*smooth((frame-8071)/5)
        visibility*=min(1,(end-frame)*1.25)*(.55+.45*smooth((frame-birth)*1.1))
        visibility*=field_opacity
        if 146<=i<188 and frame>=8090:
            # Phase handoff: preserve the previously reviewed8089field, then
            # retire the old plume family over two actual sourceframes.
            visibility*=1-smooth((frame-8089)/2)
        level=max(0,min(32,round(visibility*32)))
        if not level:continue
        contour=[];uv=[]
        for j in range(6):
            theta=phase+j*math.pi/3
            dx=math.cos(theta)*r*shape[j];dy=math.sin(theta)*r*shape[j]*stretch
            if shape_weight:
                ca=math.cos(shape_angle*shape_weight);sa=math.sin(shape_angle*shape_weight)
                major=1+(shape_major-1)*shape_weight;minor=1+(shape_minor-1)*shape_weight
                along=dx*major;across=dy*minor
                dx,dy=along*ca-across*sa,along*sa+across*ca
            if 146<=i<188:
                dx,dy=_m_plume_offset(frame,kind,dx,dy)
            primary_scale=_i_primary_scale(frame,i)
            contour.append(_world(frame,x+dx*primary_scale,y+dy*primary_scale))
            uv.append((math.cos(theta),math.sin(theta)))
        centre=_world(frame,x,y)
        profile=(2 if (i-146)%3==2 else 1) if 146<=i<188 and _m_plume_weight(frame)>0 else 0
        key=(tone,level,kind,profile)
        tri,tex=batches.setdefault(key,([],[]))
        tri.extend((centre,contour[j],contour[(j+1)%6]) for j in range(6))
        tex.extend(((0,0),uv[j],uv[(j+1)%6]) for j in range(6))
        identities.setdefault(key,[]).append((i,0))
        children=list(_k_window_subfragments(frame,i,r,phase,level,tone,x,y))
        for part,ox,oy,child_r,child_angle,aspect,child_level,child_tone in children:
            if part<=4:child_r,child_level=_j_window_fragment(frame,i,part,child_r,child_level)
            cx=x+ox;cy=y+oy;vertices=[];child_uv=[]
            for j in range(6):
                theta=child_angle+j*math.pi/3
                edge=shape[(j+2*part)%6]*(.82+.18*math.sin(i*.71+j*2.4+part))
                vertices.append(_world(frame,cx+math.cos(theta)*child_r*edge,
                                       cy+math.sin(theta)*child_r*edge*aspect))
                child_uv.append((math.cos(theta),math.sin(theta)))
            origin=_world(frame,cx,cy);key=(child_tone,child_level,1,profile if part==5 else 0)
            child_tri,child_tex=batches.setdefault(key,([],[]))
            child_tri.extend((origin,vertices[j],vertices[(j+1)%6]) for j in range(6))
            child_tex.extend(((0,0),child_uv[j],child_uv[(j+1)%6]) for j in range(6))
            identities.setdefault(key,[]).append((i,part))
    a,b,c,d,e,f=p.c.matrix
    def transform(v):return a*v[0]+c*v[1]+e,b*v[0]+d*v[1]+f
    for (tone,level,kind,profile),(tri,uv) in sorted(batches.items()):
        gradient=(_m_plume_profile(p,tone,level,kind,frame,(profile-1)%2,profile>=3) if profile else
                  _particle_profile(p,tone,level,kind))
        obj=_emit_particle_batch(p,[tuple(transform(v) for v in t) for t in tri],uv,gradient,identities[(tone,level,kind,profile)])
        if obj is not None:
            if profile:
                obj['particle_profile']='R11O2_actual_trajectory_first_capture'
                obj['particle_profile_phase_weight']=_m_plume_weight(frame)
            ids=identities[(tone,level,kind,profile)]
            if len(ids)*6!=len(tri):raise RuntimeError('Native fragment identity/island mismatch')
            obj['particle_identity_scheme']='stable_parent_id:fragment_id'
            obj['particle_parent_fragment_ids']=','.join(str(parent)+':'+str(part) for parent,part in ids)
            obj['particle_child_islands']=sum(part>0 for parent,part in ids)
    _p_assembly_particles(p,frame)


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


# Source-native pixel landmarks (1920x1080); y is the TOP of each streak.
# Each key is(frame,x,top,length). Early thin marks partly overlap the bone:
# unmeasurable intervals use adjacent trajectory interpolation, not an image.
# Unequal arrivals replace the former common8107 stop at y350 design units.
_PRESSURE_TRACKS=(
    (.55,.93,((8100,1002.5,542,10),(8101,1003.9,550,14),(8103,1004,605,14),
              (8104,1004.5,638,25),(8105,1004.5,692,27),(8106,1005.4,702,28),
              (8107,1005.5,703,28),(8108,1004.4,705,26),(8110,1006.4,707,26),(8114,1007,710,26))),
    (.53,.96,((8101,1033.1,522,12),(8102,1033.5,534,15),(8103,1033.6,556,12),
              (8104,1033.9,595,26),(8105,1034,634,27),(8106,1035,687,29),
              (8107,1035.4,704,27),(8108,1033.9,704,27),(8111,1036.4,707,27),(8114,1037,710,26))),
    (.48,.88,((8102,1044.5,571,8),(8103,1044.5,589,10),(8104,1044.7,608,23),
              (8105,1045,647,27),(8106,1045.5,698,28),(8107,1046.2,704,27),
              (8108,1044.5,704,27),(8111,1046.8,707,27),(8114,1047,710,26))),
    (.46,.80,((8102,1026.5,577,7),(8103,1026.5,580,7),(8104,1026.5,598,11),
              (8105,1027.4,616,22),(8106,1028,672,29),(8107,1028.4,701,29),
              (8108,1026.6,704,27),(8111,1029.5,707,27),(8114,1030,710,26))),
    (.48,.92,((8102,776.5,572,7),(8103,776.8,574,11),(8104,774,587,8),
              (8105,774.1,620,11),(8106,773.2,646,23),(8107,773.1,692,29),
              (8108,775.7,704,27),(8110,777.2,706,27),(8114,776.5,710,25))),
    (.51,.85,((8104,768,578,13),(8105,768,620,13),(8106,766.5,658,26),
              (8107,766.5,704,27),(8108,769.7,707,24),(8110,771.3,708,25),(8114,771,711,24))),
    (.49,.83,((8104,801.7,588,20),(8105,802,624,24),(8106,800.5,674,28),
              (8107,800.5,704,27),(8108,803.9,704,28),(8110,805.4,706,27),(8114,805,710,25))),
    (.55,.95,((8102,819,601,16),(8103,819.5,628,20),(8104,816.5,666,24),
              (8105,816.5,703,26),(8106,815.6,704,26),(8107,815.5,705,26),
              (8108,818,705,27),(8110,819.4,707,25),(8114,819.5,711,24))),
    (.43,.77,((8103,839.6,586,6),(8104,838,603,10),(8105,836.5,627,20),
              (8106,835.5,665,25),(8107,836,704,27),(8108,837.5,705,27),
              (8110,839,707,27),(8114,839.5,711,24))),
)


def _key_value(frame,keys):
    if frame<=keys[0][0]:return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if frame<=b[0]:
            t=(frame-a[0])/(b[0]-a[0])
            return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return keys[-1][1:]


def _pressure(p,frame):
    if not 8100<=frame<=8114:return
    opacity=_key_value(frame,((8100,.62),(8105,.69),(8106,.60),(8107,.40),
                              (8109,.35),(8111,.27),(8112,.18),(8113,.10),(8114,.035)))[0]
    for width,strength,keys in _PRESSURE_TRACKS:
        if frame<keys[0][0]:continue
        x,y,length=_key_value(frame,keys)
        # White, unequal, narrow marks. Camera inverse uses measured SCREEN
        # landmarks without changing the camera or following the impact body.
        start=_world(frame,x*.5,y*.5)
        end=_world(frame,(x+.15)*.5,(y+length)*.5)
        alpha=round(255*opacity*strength)
        p.line([*start,end],'f8faff'+f'{alpha:02x}',width)


# Normalized arc-length windows of the unchanged full geometry. R08's
# growing intervals overlapped before8092; these keep the actually visible
# shaft/cap gaps. The circle opening lies at the bottom, not the right.
_LEFT_REVEAL={
    8085:((.012,.06),),
    8086:((0,.13),(.24,.31),(.79,.88),(.96,1)),
    8087:((0,.18),(.24,.34),(.49,.54),(.74,.90),(.96,1)),
    8088:((0,.34),(.36,.44),(.47,.57),(.71,.92),(.96,1)),
    8089:((0,.44),(.46,.62),(.69,1)),
    8090:((0,.66),(.68,1)),
}
_RIGHT_REVEAL={
    8085:((.39,.42),(.61,.64),(.70,.73)),
    8086:((.125,.155),(.36,.43),(.60,.65),(.69,.76)),
    8087:((.105,.16),(.33,.43),(.59,.65),(.69,.79)),
    8088:((.075,.17),(.29,.44),(.47,.51),(.58,.67),(.69,.86)),
    8089:((.055,.175),(.25,.445),(.47,.55),(.575,.675),(.69,.93)),
    8090:((.035,.18),(.22,.447),(.46,.56),(.57,.675),(.688,.945)),
    8091:((.02,.19),(.208,.45),(.456,.565),(.57,.68),(.684,.975)),
}
_CIRCLE_REVEAL={
    8085:(),8086:((.43,.66),),8087:((.32,.82),),8088:((.31,.97),),
    8089:((.30,1),(0,.10)),8090:((.29,1),(0,.18)),8091:((.285,1),(0,.215)),
}
_ARROW_SHAFT_REVEAL={
    8090:((.02,.035),),
    8091:((0,.035),),
    8092:((0,.105),),
    8093:((0,.35),),
    8094:((0,.68),(.72,.735),(.90,.92)),
    8095:((0,.98),),
}
_ARROW_HEAD_REVEAL={
    8090:(),8091:(),8092:(),8093:(),8094:(),
    8095:((.44,.46),(.53,.56)),
    8096:((.26,.48),(.53,.63)),
    8097:((.03,.495),(.51,.98)),
}


def draw_rise_fx(p,frame):
    if not 8058<=frame<=8117:raise ValueError('Effect belongs to source8058–8117')
    _particles(p,frame)
    if frame>=8085:
        bone_l,bone_r,hip,small_joint=_posed_bones(frame)
        tones=('e2e7f0','fafcfd','bac5d9','dbe3f0')
        left=_LEFT_REVEAL.get(frame)
        right=_RIGHT_REVEAL.get(frame)
        circle=_CIRCLE_REVEAL.get(frame)
        small=_windows(frame,[(.56,8088,.52)],8092)
        draw_chalk_path(p,bone_l,2.05,seed=118,reveal_windows=left,tones=tones)
        draw_chalk_path(p,bone_r,2.15,seed=119,reveal_windows=right,tones=tones)
        draw_chalk_path(p,hip,1.95,seed=120,reveal_windows=circle,tones=tones)
        draw_chalk_path(p,small_joint,1.65,seed=121,reveal_windows=small,tones=tones)
    if frame>=8090:
        draw_force_label(p,432,202,'×50',34,source_frame=frame)
        shaft=_ARROW_SHAFT_REVEAL.get(frame)
        head=_ARROW_HEAD_REVEAL.get(frame)
        def arrow(q,base,index):
            if frame<8098:return q
            x,y=_world(frame,*_ARROW_TIPS[frame][index]);dx=x-base[0];dy=y-base[1]
            return _map_path(q,lambda a,b:(a+dx,b+dy))
        _o_draw_shaft(p,frame,0,shaft)
        _o_draw_shaft(p,frame,1,shaft)
        draw_chalk_path(p,arrow([408,262.5,(415,271.2),(422,262.5)],(415,271.2),0),2.05,seed=127,reveal_windows=head)
        draw_chalk_path(p,arrow([487,261,(494,269),(501,261)],(494,269),1),2.05,seed=128,reveal_windows=head)
    _pressure(p,frame)
