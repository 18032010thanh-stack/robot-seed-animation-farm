"""Private Gravity reclining-scene staging, NOT an approved actor or shot.

This bounded candidate supports F6857--6892. The cropped F6807 view has no
accepted calibration; it intentionally raises instead of silently using a
standing/orbit placeholder. No bpy, reference pixels or image files are used.

World gauge: slab width is world X, slab length away from its near edge is
world Y, world Z is vertical. All geometry remains fixed in this world. The
head uses the same .57m model radius as the preserved Gravity volume actor.
Only camera/support geometry and explicit source-derived pose constraints are
provided. These constraints are NOT yet a bone-length-consistent rig pose.
"""
from __future__ import annotations
import math

VERSION = 'gravity_reclining_private_mid_final_candidate_1'
SUPPORTED_FRAMES = (6857, 6892)
LENS_MM = 24.701397092014698
SENSOR_WIDTH = 36.0
FOCAL_PX = 1317.4078449074505
SLAB_WIDTH = 2.7839186801260367
SLAB_LENGTH = 6.699718430113733
SLAB_TOP_Z = .18
PAD_BOUNDS = (-1.28050191, 1.20514304, .34794570, 1.44833250)
PAD_TOP_Z = .31
HEAD_RADIUS = .57
HEAD_OUTER_RADIUS = .597
HEAD_CENTER_CAMERA_FIT = (-.6761251583022335, 1.5750005445054496, .88)
# A small contact correction is explicit, not hidden in the camera fit.
_head_edge_dy = HEAD_CENTER_CAMERA_FIT[1] - PAD_BOUNDS[3]
HEAD_CENTER_CONTACT = (HEAD_CENTER_CAMERA_FIT[0], HEAD_CENTER_CAMERA_FIT[1],
                       PAD_TOP_Z + math.sqrt(HEAD_RADIUS**2-_head_edge_dy**2))

# Camera position, right, and forward. The original pinhole convention used
# +Y down in camera coordinates; up here follows Blender camera +Y.
_KEYS = (
    (6857, (2.192910678347832, -2.9618872890267176, 2.756348501854925),
     (.9816134255494631, .1907224821340453, -.007747102017981511),
     (-.1773062937307169, .896028192703846, -.407057681518671)),
    (6892, (27.439243635529863, -22.83571656629914, 14.703365349961086),
     (.764858839298574, .6441837297843725, -.0042753044257868855),
     (-.6074143020868836, .7189591197346974, -.33785448016951575)),
)

# These are world points obtained by intersecting F6857 observation rays
# with declared candidate support/volume heights. They are not recovered
# internal joints. near_shoulder, hip and ankle represent observed regions.
SOURCE_MAPPED_LANDMARKS = {
    'near_shoulder_region': (.30683836322859714, 1.706612822060284, .57),
    'near_elbow_region': (.5891489994004142, 1.3592305799118454, .43),
    'near_wrist_junction': (-.08391208395249405, 1.362400352225912, .43),
    'near_hand_cluster': (-.22778147587815267, 1.239293268744024, .43),
    'far_wrist_junction': (-1.9692123483254043, 1.3963411141448474, .40),
    'far_fingertip': (-2.225764081027376, 1.3131642550008524, .38),
    'hip_seam': (.70833358891659, 1.923075075990869, .46),
    'visible_ankle_cuff': (1.2037063556921483, 2.336006208823759, .30),
    'visible_toe': (1.545894362015018, 2.1859778779379924, .27),
}


def _add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _mul(a, s):
    return tuple(x*s for x in a)


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _unit(v):
    length = math.sqrt(_dot(v, v))
    if length < 1.e-9:
        raise ValueError('Degenerate camera basis')
    return _mul(v, 1./length)


def _lerp(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def _project(camera, point):
    p = _sub(point, camera['position'])
    z = _dot(p, camera['forward'])
    if z <= 0:
        raise ValueError('Point behind camera')
    return (960+FOCAL_PX*_dot(p, camera['right'])/z,
            540-FOCAL_PX*_dot(p, camera['up'])/z, z)


def _sphere(camera, center, radius):
    p = _sub(center, camera['position'])
    x, y, z = (_dot(p, camera[k]) for k in ('right', 'up', 'forward'))
    den = z*z-radius*radius
    if den <= 0:
        raise ValueError('Camera inside sphere')
    return (960+FOCAL_PX*x*z/den, 540-FOCAL_PX*y*z/den,
            .5*FOCAL_PX*radius*(math.sqrt(x*x+den)+math.sqrt(y*y+den))/den)


def support_geometry():
    """Native primitives only; material references should reuse V1 assets."""
    xl, xr, yn, yf = PAD_BOUNDS
    return {
        'gray_slab': {'center': (0., SLAB_LENGTH*.5, SLAB_TOP_Z*.5),
                      'size': (SLAB_WIDTH, SLAB_LENGTH, SLAB_TOP_Z),
                      'top_z': SLAB_TOP_Z, 'bevel_radius_candidate': .018},
        'raised_gold_pad': {'center': ((xl+xr)*.5, (yn+yf)*.5, (PAD_TOP_Z+SLAB_TOP_Z)*.5),
                            'size': (xr-xl, yf-yn, PAD_TOP_Z-SLAB_TOP_Z),
                            'top_z': PAD_TOP_Z, 'bevel_radius_candidate': .015},
        'floor': {'point': (0., 0., 0.), 'normal': (0., 0., 1.)},
        'room': {'status': 'NOT_CALIBRATED',
                 'instruction': 'Fit V1 room/bench/window landmarks jointly; do not claim the cup room gauge is automatically this scene.'},
    }


def reclining_constraints():
    return {
        'rig_pose_ready': False,
        'head_center_world': HEAD_CENTER_CONTACT,
        'head_center_camera_fit_before_contact': HEAD_CENTER_CAMERA_FIT,
        'head_contact_point': (HEAD_CENTER_CONTACT[0], PAD_BOUNDS[3], PAD_TOP_Z),
        'head_contact_correction_z': HEAD_CENTER_CONTACT[2]-HEAD_CENTER_CAMERA_FIT[2],
        'head_radius': HEAD_RADIUS,
        'head_image_roll_degrees': -62.,
        'head_roll_status': 'image cue, not a world Euler angle; fit against face/curl after rig exists',
        'source_mapped_landmarks_world': SOURCE_MAPPED_LANDMARKS.copy(),
        'hand_posture': {'near': 'curled beside cheek', 'far': 'open relaxed extended beyond head'},
        'required_rig_work': ['Dedicated reclining target function, independent of cup.',
                              'Solve hidden shoulder, knee and second-leg depth with fixed bone lengths.',
                              'Fit garment around horizontal trunk and support contacts.',
                              'Keep genuine second leg and both hands; validate occlusion.'],
        'known_failure': 'Mapped contours/junctions are not bone centres and the held mapping misses final source wrist/hip/toe.',
    }


def chamber_state(frame):
    """Return a bounded staging candidate, never an accepted final shot."""
    if isinstance(frame, bool) or int(frame) != frame:
        raise ValueError('Integer global source frame required')
    if not SUPPORTED_FRAMES[0] <= frame <= SUPPORTED_FRAMES[1]:
        raise ValueError('F6807 initial view has no accepted calibration; this private candidate supports only6857--6892')
    t = (int(frame)-6857)/35.
    t = t*t*(3.-2.*t)
    a, b = _KEYS
    position = _lerp(a[1], b[1], t)
    forward = _unit(_lerp(a[3], b[3], t))
    raw_right = _lerp(a[2], b[2], t)
    right = _unit(_sub(raw_right, _mul(forward, _dot(raw_right, forward))))
    up = _unit(_cross(right, forward))
    camera = {'position': position, 'right': right, 'up': up, 'forward': forward,
              'target': _add(position, _mul(forward, 5.)), 'lens': LENS_MM,
              'sensor_width': SENSOR_WIDTH, 'shift_x': 0., 'shift_y': 0.,
              'interpolation_status': 'candidate smoothstep between only two calibrated keys; timing unverified'}
    slab = ((-SLAB_WIDTH*.5, 0., SLAB_TOP_Z), (SLAB_WIDTH*.5, 0., SLAB_TOP_Z),
            (SLAB_WIDTH*.5, SLAB_LENGTH, SLAB_TOP_Z), (-SLAB_WIDTH*.5, SLAB_LENGTH, SLAB_TOP_Z))
    return {'version': VERSION, 'source_frame': int(frame), 'camera': camera,
            'support': support_geometry(), 'actor_constraints': reclining_constraints(),
            'head_contact_projection': _sphere(camera, HEAD_CENTER_CONTACT, HEAD_OUTER_RADIUS),
            'slab_corners_projection': tuple(_project(camera, p) for p in slab),
            'held_landmark_projection': {name: _project(camera, p) for name, p in SOURCE_MAPPED_LANDMARKS.items()},
            'source_alignment': 'PARTIAL_CAMERA_SUPPORT_FIT_ACTOR_UNVERIFIED',
            'graphics_status': 'NOT_RENDERED', 'motion_status': 'NOT_RENDERED',
            'final_approved': False}
