"""Authored speech action beats in canonical body coordinates, no Blender import."""
import math

def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)

def keyed(frame, keys):
    if frame<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if frame<=b:
            t=smooth((frame-a)/(b-a))
            return x+(y-x)*t
    return keys[-1][1]

def arm_pose(frame):
    if not 854<=frame<=915:raise ValueError('Scoped acting repair854..915')
    shoulder=(390.,268.)
    wrist=(keyed(frame,[(854,310),(860,318),(867,324),(872,324),(879,310),(891,310),(897,312),(902,304),(908,480),(915,480)]),
           keyed(frame,[(854,500),(860,483),(867,465),(872,465),(879,500),(891,500),(897,447),(902,438),(908,420),(915,420)]))
    # Stable limb lengths, elbow directed outward. Camera warp is applied only
    # after this solve, to keep the entire arm attached during the camera push.
    upper,lower=172.,110.
    dx,dy=wrist[0]-shoulder[0],wrist[1]-shoulder[1]
    distance=math.hypot(dx,dy)
    if not abs(upper-lower)<distance<upper+lower:raise ValueError('Unreachable authored wrist')
    along=(upper*upper-lower*lower+distance*distance)/(2*distance)
    height=math.sqrt(max(0.,upper*upper-along*along))
    ux,uy=dx/distance,dy/distance
    elbow=(shoulder[0]+along*ux-height*uy,shoulder[1]+along*uy+height*ux)
    assert abs(math.dist(shoulder,elbow)-upper)<1e-7
    assert abs(math.dist(elbow,wrist)-lower)<1e-7
    return {'shoulder':shoulder,'elbow':elbow,'wrist':wrist,
            'chest_blend':smooth((frame-902)/6),'upper_length':upper,'lower_length':lower}
