"""Semantic gesture and view registration; no reference pixels or frame tracking."""
import math

REVISION = 'FIRST60_ALARM_WINDOW_CONTINUITY_R03'
ALARM_SCOPE = (1593, 1648)
WINDOW_SCOPE = (1677, 1706)
CHANGED_RANGES = ((1594, 1648), (1686, 1687))
ALARM_HOLD_LAST = 1612
ALARM_CURL_FIRST = 1613
ALARM_LIFT_SETTLED = 1614
CAMERA_PIVOT = (960, 540)
CAMERA_KEYS = (
    (1677,734,475,.47,0), (1680,734,475,.47,0),
    (1682,960,540,.47,0), (1685,960,540,.63,0),
    (1688,960,540,1,0), (1706,960,540,1.15,0),
)
FRONT_KEYS = (
    (1682,2460,380,.90,0), (1683,1830,380,.95,0),
    (1684,1000,390,1.02,0), (1685,1010,410,1.12,-4),
)
FRONT_PIVOT = (960,270)
FRONT_NECK = (960,350)
BACK_PIVOT = (820,820)
BACK_NECK = (820,690)
# Same character: normalize different authored view units using neck-to-crown.
FRONT_NECK_TO_CROWN = 165
BACK_NECK_TO_CROWN = 290
CONTACT_SCREEN_SHIFT = (-2,24)


def keyed(frame, keys):
    if frame <= keys[0][0]: return keys[0][1:]
    if frame >= keys[-1][0]: return keys[-1][1:]
    for a,b in zip(keys,keys[1:]):
        if a[0] <= frame <= b[0]:
            t=(frame-a[0])/(b[0]-a[0])
            return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    raise AssertionError(frame)


def project(point, pivot, pose):
    x,y,scale,angle=pose; a=math.radians(angle)
    dx=(point[0]-pivot[0])*scale;dy=(point[1]-pivot[1])*scale
    return (x+dx*math.cos(a)+dy*math.sin(a),
            y-dx*math.sin(a)+dy*math.cos(a))


def root_from_anchor(anchor, pivot, target, scale, angle):
    offset=project(anchor,pivot,(0,0,scale,angle))
    return (target[0]-offset[0],target[1]-offset[1],scale,angle)


def back_root_keys():
    front=keyed(1685,FRONT_KEYS); camera=keyed(1685,CAMERA_KEYS)
    front_neck=project(project(FRONT_NECK,FRONT_PIVOT,front),CAMERA_PIVOT,camera)
    contact=(front_neck[0]+CONTACT_SCREEN_SHIFT[0],front_neck[1]+CONTACT_SCREEN_SHIFT[1])
    apparent_scale=front[2]*camera[2]*FRONT_NECK_TO_CROWN/BACK_NECK_TO_CROWN*1.03
    keys=[]
    # The source holds the back-contact drawing for two frames before the push.
    # Derive roots from the shared anatomical anchor and unchanged camera.
    for frame in (1686,1687):
        cx,cy,cs,ca=keyed(frame,CAMERA_KEYS)
        assert ca == 0
        local=(CAMERA_PIVOT[0]+(contact[0]-cx)/cs,
               CAMERA_PIVOT[1]+(contact[1]-cy)/cs)
        keys.append((frame,*root_from_anchor(BACK_NECK,BACK_PIVOT,local,apparent_scale/cs,-4)))
    # Preserve the existing close framing after the intentional F1688 push-in.
    keys.extend(((1688,820,840,.95,0),(1706,820,840,1.02,0)))
    return tuple(keys)


def landmarks(frame):
    camera=keyed(frame,CAMERA_KEYS)
    if frame<=1685:
        actor=keyed(frame,FRONT_KEYS);neck=FRONT_NECK;pivot=FRONT_PIVOT;view='front'
    else:
        actor=keyed(frame,back_root_keys());neck=BACK_NECK;pivot=BACK_PIVOT;view='back_with_profile_head'
    return {'view':view,'root_pose':list(actor),'camera_pose':list(camera),
            'neck_screen':list(project(project(neck,pivot,actor),CAMERA_PIVOT,camera))}
