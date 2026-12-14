"""Sparse, authored CUP view controls; no image or pixel sampler.

These half-resolution landmarks were drawn by viewing the restored source.
They constrain the supported source camera only, not recovered hidden anatomy.
The early far hand changes drawing from hooked caps to the dorsal finger mass
at F7969, matching the observed turn. Rig controls remain continuous.
"""
from __future__ import annotations

import math
import numpy as np
from volumetric.cup_stage import _sample

START, END, REFERENCE = 7954, 7994, 7975
VERSION = 'GRAVITY_V1_CUP_R11_SOURCE_VIEW_COMPONENT_TRACKS_1'

# frame, origin x/y, horizontal/vertical scale, in-plane degrees.
# The same four-digit topology is used in every frontal view.
HANDS = {
    'r': ((7954, 552., 650., 1.20, 1.10, -7.),
          (7957, 552., 650., 1.20, 1.10, -7.),
          (7958, 477., 390., 1.40, .98, -18.),
          (7959, 575., 252., 1.30, 1.08, -4.),
          (7962, 615., 273., 1.38, 1.00, 0.),
          (7964, 616., 275., 1.38, 1.00, 0.),
          (7967, 588., 299., 1.30, 1.00, 0.),
          (7969, 554., 323., 1.30, 1.00, 0.),
          (7975, 503., 334., 1.03, 1.03, 0.),
          (7984, 492., 378., .99, .92, 0.),
          (7994, 485.5, 388.5, 1.00, .94, 0.)),
    'l': ((7954, 573., 668., 1.20, 1.05, 6.),
          (7957, 573., 668., 1.20, 1.05, 6.),
          (7958, 471., 395., 1.25, 1.00, -20.),
          (7959, 571., 238., 1.30, 1.04, 0.),
          (7962, 600., 239., 1.38, 1.03, 0.),
          (7964, 603., 242., 1.38, 1.03, 0.),
          (7967, 572., 271., 1.30, 1.03, 0.),
          (7968, 546., 292., 1.23, 1.02, 0.),
          (7969, 522.5, 319., 1.12, 1.00, 0.),
          (7975, 449., 333., 1.00, 1.00, 0.),
          (7984, 440., 378.5, 1.00, .90, 0.),
          (7994, 430.5, 390.5, 1.00, .91, 0.)),
}

# Neck-top left/right, inner shoulders left/right, outer shoulders,
# and the two bottom silhouette anchors. Key F7975 is exactly the new art
# canary, so this module does not silently replace its comparison result.
BODY_BASE = np.array(((394,309),(511,311),(344,368),(552,373),
                      (281,398),(605,419),(338,568),(607,568)), dtype=float)
BODY = (
    (7954, 350,400,485,411,320,466,481,485,264,515,526,540,316,700,550,700),
    (7959, 382,409,494,419,337,462,525,474,306,504,561,508,315,690,600,690),
    (7962, 381,426,503,432,330,467,553,472,307,510,593,514,320,690,624,690),
    (7969, 352,405,486,412,310,458,531,466,273,495,575,512,287,690,610,690),
    (7975, *BODY_BASE.ravel()),
    (7984, 402,306,507,307,348,352,554,356,289,381,602,386,331,568,602,568),
    (7994, 400,305,505,306,349,352,555,354,289,380,599,381,330,568,598,568),
)

# Forearm lower ends are hidden or cropped at several early frames.
# They are authored silhouette controls, explicitly not measured elbows.
ELBOWS = {
    'l': ((7954, 314,700), (7959, 453,550), (7962, 491,520),
          (7964, 490,525), (7969, 464,590), (7975,364,535),
          (7984,342,554), (7994,337,558)),
    'r': ((7954, 561,700), (7959, 654,558), (7962, 661,513),
          (7964, 665,522), (7969, 637,574), (7975,577,546),
          (7984,570,559), (7994,567,561)),
}


def value(keys, frame):
    if not START <= int(frame) <= END:
        raise ValueError('CUP sequence accepts source frames 7954..7994 only')
    return np.array(_sample(keys, float(frame)), dtype=float)


def hand_control(side, frame):
    return value(HANDS[side], frame)


def hand_point(side, frame, u, v, *, hook=False):
    x,y,sx,sy,angle = hand_control(side, frame)
    angle = math.radians(angle)
    u,v = sx*u, sy*v
    return np.array((x+u*math.cos(angle)-v*math.sin(angle),
                     y+u*math.sin(angle)+v*math.cos(angle)))


def art_wrist(side, frame):
    # The full far palm remains occluded in its early hooked view. Its
    # approximate wrist continues below the caps rather than collapsing.
    return hand_point(side, frame, 26., 83.)


def _radial(points, anchors):
    d = np.linalg.norm(points[:,None,:]-anchors[None,:,:], axis=2)
    return d*d*np.log(np.maximum(d, 1.e-9))


def _warp_weights(points, anchors):
    # Thin-plate interpolation only deforms existing authored native art.
    # It is never fitted to extracted image contours or texture samples.
    points, anchors = np.asarray(points)/300., np.asarray(anchors)/300.
    p = np.c_[np.ones(len(anchors)), anchors]
    matrix = np.block([[_radial(anchors, anchors)+np.eye(len(anchors))*1.e-9, p],
                       [p.T, np.zeros((3,3))]])
    query = np.c_[_radial(points, anchors), np.ones(len(points)), points]
    return query@np.linalg.inv(matrix)[:,:len(anchors)]


def prepare(domain, xy):
    xy = np.asarray(xy, dtype=float)
    if domain == 'body':
        return {'domain': domain, 'xy': xy, 'warp': _warp_weights(xy, BODY_BASE)}
    return {'domain':domain, 'xy':xy}


def positions(template, frame):
    domain, xy = template['domain'], template['xy']
    if domain == 'body':
        return template['warp']@value(BODY,frame).reshape(-1,2)
    if domain.startswith(('hand_', 'hook_')):
        side = domain[-1]
        if domain.startswith('hook_'):
            uv = xy
        else:
            origin, scale = ((449.,333.),1.) if side == 'l' else ((503.,334.),1.03)
            uv = (xy-np.asarray(origin))/scale
        control = hand_control(side,frame)
        angle = math.radians(control[4]); c,s = math.cos(angle),math.sin(angle)
        return (uv*np.asarray(control[2:4]))@np.array(((c,s),(-s,c)))+control[:2]
    if domain.startswith('arm_'):
        side = domain[-1]
        a0 = np.array((364.,535.) if side=='l' else (577.,546.))
        b0 = np.array((475.,416.) if side=='l' else (529.78,419.49))
        a,b = value(ELBOWS[side],frame),art_wrist(side,frame)
        v0,v = b0-a0,b-a
        axis0,axis = v0/np.linalg.norm(v0),v/np.linalg.norm(v)
        normal0,normal = np.array((-axis0[1],axis0[0])),np.array((-axis[1],axis[0]))
        q = xy-a0
        along = q@axis0/np.linalg.norm(v0)
        width = hand_control(side,frame)[2]/(1. if side=='l' else 1.03)
        return a+along[:,None]*v+(q@normal0)[:,None]*normal*width
    raise ValueError(domain)


def visible(domain, frame):
    # Original source: no hand/forearm enters through F7957; the first
    # compressed approach drawing occurs at F7958, then grips at F7959.
    if domain.startswith(('arm_', 'hand_', 'hook_')) and int(frame)<7958:
        return False
    if domain == 'hand_l': return int(frame)>=7969
    if domain == 'hook_l': return int(frame)<=7968
    return True
