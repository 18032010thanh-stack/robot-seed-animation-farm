"""Bounded source-shot staging candidate for Gravity F7954--7994.

Pure geometry/math: this module imports no bpy, images or reference pixels.
Seven manually annotated head/prop keys and three hatch views constrain one
perspective camera, fixed rectangular hatch and continuous bowl/grip path.
This is a bounded reconstruction candidate, not a uniquely recovered camera
or a visual/contact approval. V1 room pigment is preserved for reprojection
onto the corrected shared3D wall, with a physical hatch and return wall.

Integration: apply actor_transform to the whole actor; set the character's
local head yaw to head_yaw; consume *_actor grip/bowl coordinates before that
transform. Camera and props consume world coordinates directly. Do not apply
actor_world_yaw to head_world_yaw a second time.
"""
from __future__ import annotations

import math

VERSION = "gravity_cup_stage_r04_fixed_hatch"
FRAME_START, FRAME_END = 7954, 7994
IMAGE_SIZE = (1920, 1080)
LENS_MM, SENSOR_WIDTH_MM = 26.80774205518759, 36.0
HEAD_RADIUS, HEAD_OUTLINE_THICKNESS = .57, .027
HEAD_ACTOR = (0.0, 0.0, 2.84)
WALL_INWARD = (.12022655, -.99274648, 0.0)
WALL_RIGHT = (.99274648, .12022655, 0.0)
_HATCH_CENTER = (-1.6380645172, 1.6910441555, 2.865837372472563)
_HATCH_HEIGHT, _HATCH_WIDTH = 1.112052138601111, 1.714390149227944

# One fixed, physically rectangular hatch. This bounded camera candidate is
# inferred from F7994 corners and F7954/F7969 visible edge segments, NOT a
# uniquely recovered lens/room. Height fixes a gauge using an inferred .07m
# head rise between the endpoints. Nearby lenses also fit noisy annotations.
# Hatch-local basis: X right, Y into wall, Z up. Each row contains camera
# position, camera right and camera forward in that basis. Their small roll
# is retained rather than silently resetting the vertical vanishing point.
_CAMERA_KEYS = (
    (7954, 3.341971061225065, -.779517330780861, -.066155364214191,
     .061562517464928, .998099902412790, -.002577061690982,
     -.997460007410926, .061429958557296, -.036054040098773),
    (7969, 3.097847936626711, -.832449527127439, -.031888799616666,
     .065676883683884, .997838970353842, -.001983984061918,
     -.996603751169086, .065496343883854, -.049911843219374),
    (7994, 3.793435186847250, -.844985920275831, .270046702579357,
     -.017171726311345, .999821839388395, .007837174075865,
     -.975672547080513, -.015042544527974, -.218716260775342),
)

# Source observations, not exact segmentation. Radius includes the visible
# black outline. Errors within 8 px are below the annotation precision.
# frame, head outline centre x/y, mean radius, cup estimated full centre x/y.
_SOURCE = (
    (7954, 875.5, 459.5, 369.00, 1286.0, 564.5),
    (7959, 922.0, 467.5, 390.25, 1315.0, 573.5),
    (7964, 918.5, 473.0, 414.75, 1318.0, 583.5),
    (7969, 892.5, 449.5, 402.00, 1177.0, 686.5),
    (7974, 904.0, 362.0, 329.50, 1023.0, 731.5),
    (7984, 947.0, 341.5, 301.25, 1003.5, 799.5),
    (7994, 935.0, 328.0, 314.00, 1001.5, 817.5),
)

# Camera heading is now constrained by the fixed hatch, independently of
# body/head pose. Initial source shows one near shoulder and a longer neck;
# the body turns toward camera while the same head remains attached.
# frame, body yaw relative view, head yaw relative view, head pitch,
# bowl camera-depth offset, shoulder Z, chest Z. Body heights are inferred
# from source silhouette/neck landmarks, not visible skeleton measurements.
_STAGING = (
    (7954, .95, .64, .04, .12, 1.98, 1.90),
    (7959, .92, .64, .04, .08, 1.98, 1.90),
    (7964, .85, .63, .04, .02, 1.98, 1.90),
    (7969, .65, .52, .04, -.20, 1.98, 1.90),
    (7974, .30, .34, .02, -.40, 1.98, 1.90),
    (7984, .04, .25, -.02, -.45, 1.98, 1.90),
    (7994, .00, .24, -.02, -.45, 1.98, 1.90),
)

# Approximate wrist/forearm-transition anchors, NOT nail or palm centres.
# Source nails show dorsal surfaces of BOTH hands at the front of the bowl.
# Occluded joint locations retain ~15--25px uncertainty. Earlier R03 wrongly
# treated these as palm points then lowered wrists a second time by .13m.
# frame, near wrist x/y, far wrist x/y, finger curl, grasp weight.
_GRIPS = (
    (7954, 1060., 1330., 1190., 1380., .12, 0.),
    (7959, 1230., 795., 1220., 725., .65, .60),
    (7964, 1280., 790., 1240., 740., .92, 1.),
    (7969, 1194., 842., 1098., 812., .90, 1.),
    (7974, 1061., 880., 955., 850., .87, 1.),
    (7984, 1037., 927., 928., 928., .84, 1.),
    (7994, 1036., 941., 918., 936., .84, 1.),
)


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _mul(a, value):
    return tuple(x * value for x in a)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _normalized(a):
    length = math.sqrt(_dot(a, a))
    if length < 1.e-10:
        raise ValueError('Degenerate cup camera/grip basis')
    return _mul(a, 1.0/length)


def _hatch_direction(point):
    return _add(_add(_mul(WALL_RIGHT, point[0]), _mul(WALL_INWARD, -point[1])),
                (0.0, 0.0, point[2]))


def _hatch_point(point):
    return _add(_HATCH_CENTER, _hatch_direction(point))


def _yaw(point, angle):
    c, s = math.cos(angle), math.sin(angle)
    x, y, z = point
    return (c * x - s * y, s * x + c * y, z)


def _sample(keys, frame):
    """Monotone cubic interpolation, C1 at keys without curve overshoot."""
    if frame <= keys[0][0]:
        return tuple(keys[0][1:])
    if frame >= keys[-1][0]:
        return tuple(keys[-1][1:])
    i = next(i for i in range(len(keys) - 1) if keys[i][0] <= frame <= keys[i + 1][0])
    h = keys[i + 1][0] - keys[i][0]
    t = (frame - keys[i][0]) / h
    result = []
    for j in range(1, len(keys[0])):
        slopes = [(b[j] - a[j]) / (b[0] - a[0]) for a, b in zip(keys, keys[1:])]
        def tangent(k):
            if k == 0:
                return slopes[0]
            if k == len(keys) - 1:
                return slopes[-1]
            before, after = slopes[k - 1], slopes[k]
            if before * after <= 0:
                return 0.0
            hp, hn = keys[k][0] - keys[k - 1][0], keys[k + 1][0] - keys[k][0]
            w1, w2 = 2 * hn + hp, hn + 2 * hp
            return (w1 + w2) / (w1 / before + w2 / after)
        a, b = keys[i][j], keys[i + 1][j]
        result.append((2*t**3 - 3*t*t + 1)*a + (t**3 - 2*t*t + t)*h*tangent(i)
                      + (-2*t**3 + 3*t*t)*b + (t**3 - t*t)*h*tangent(i + 1))
    return tuple(result)


def _camera_basis(azimuth, elevation):
    sa, ca = math.sin(azimuth), math.cos(azimuth)
    se, ce = math.sin(elevation), math.cos(elevation)
    return ((ca, -sa, 0.0), (sa * se, ca * se, ce),
            (sa * ce, ca * ce, -se))


def _sphere_projection(center_camera, radius):
    """Exact axis bounds of a sphere's perspective silhouette conic."""
    x, y, z = center_camera
    focal = IMAGE_SIZE[0] * LENS_MM / SENSOR_WIDTH_MM
    denominator = z*z - radius*radius
    cx = focal*x*z/denominator
    cy = focal*y*z/denominator
    rx = focal*radius*math.sqrt(x*x + z*z - radius*radius)/denominator
    ry = focal*radius*math.sqrt(y*y + z*z - radius*radius)/denominator
    return (960 + cx, 540 - cy, rx, ry)


def _camera_fit(center_world, target, azimuth, elevation):
    x_image, y_image, target_radius = target
    focal = IMAGE_SIZE[0] * LENS_MM / SENSOR_WIDTH_MM
    radius = HEAD_RADIUS + HEAD_OUTLINE_THICKNESS
    def camera_coordinates(z):
        factor = (z*z - radius*radius) / (focal*z)
        return ((x_image - 960)*factor, (540 - y_image)*factor, z)
    low, high = radius * 1.01, 30.0
    for _ in range(55):
        middle = (low + high)*.5
        _, _, rx, ry = _sphere_projection(camera_coordinates(middle), radius)
        if (rx + ry)*.5 > target_radius:
            low = middle
        else:
            high = middle
    coordinates = camera_coordinates((low + high)*.5)
    right, up, forward = _camera_basis(azimuth, elevation)
    offset = _add(_add(_mul(right, coordinates[0]), _mul(up, coordinates[1])),
                  _mul(forward, coordinates[2]))
    position = _sub(center_world, offset)
    return {"position": position, "target": _add(position, _mul(forward, 5.0)),
            "right": right, "up": up, "forward": forward,
            "head_camera_coordinates": coordinates,
            "lens_mm": LENS_MM, "lens": LENS_MM, "sensor_width_mm": SENSOR_WIDTH_MM,
            "shift_x": 0.0, "shift_y": 0.0,
            "head_outline_projection": _sphere_projection(coordinates, radius)}


def _unproject(camera, x, y, depth):
    focal = IMAGE_SIZE[0] * LENS_MM / SENSOR_WIDTH_MM
    return _add(camera["position"],
                _add(_add(_mul(camera["forward"], depth),
                          _mul(camera["right"], depth*(x - 960)/focal)),
                     _mul(camera["up"], depth*(540 - y)/focal)))


def _calibrated_camera(frame, head_target):
    values = _sample(_CAMERA_KEYS, frame)
    position = _hatch_point(values[:3])
    forward = _normalized(_hatch_direction(values[6:9]))
    right = _hatch_direction(values[3:6])
    right = _normalized(_sub(right, _mul(forward, _dot(right, forward))))
    up = _normalized(_cross(right, forward))
    coordinates = _camera_fit((0., 0., 0.), head_target, 0., 0.)['head_camera_coordinates']
    head_world = _add(position, _add(_add(_mul(right, coordinates[0]),
                                        _mul(up, coordinates[1])),
                                   _mul(forward, coordinates[2])))
    camera = {'position': position, 'target': _add(position, _mul(forward, 5.0)),
              'right': right, 'up': up, 'forward': forward,
              'head_camera_coordinates': coordinates,
              'lens_mm': LENS_MM, 'lens': LENS_MM, 'sensor_width_mm': SENSOR_WIDTH_MM,
              'shift_x': 0., 'shift_y': 0.,
              'head_outline_projection': _sphere_projection(coordinates, HEAD_RADIUS+HEAD_OUTLINE_THICKNESS),
              'calibration': 'fixed_rectangular_hatch_three_manual_keys_nonunique_metric_gauge'}
    return camera, head_world


def cup_stage_state(frame):
    """Return real camera/world staging and actor-local integration targets."""
    if isinstance(frame, bool) or frame != int(frame) or not FRAME_START <= frame <= FRAME_END:
        raise ValueError("Cup stage is authored only for integer source frames7954--7994")
    frame = int(frame)
    cx, cy, head_radius, cup_x, cup_y = _sample(_SOURCE, frame)
    body_view_yaw, head_view_yaw, head_pitch, bowl_depth_offset, shoulder_z, chest_z = _sample(_STAGING, frame)
    near_x, near_y, far_x, far_y, curl, grasp = _sample(_GRIPS, frame)
    camera, head_world = _calibrated_camera(frame, (cx, cy, head_radius))
    azimuth = math.atan2(camera['forward'][0], camera['forward'][1])
    actor_offset = (head_world[0], head_world[1], 0.0)
    head_actor = (0.0, 0.0, head_world[2])
    head_rise = head_actor[2]-HEAD_ACTOR[2]
    actor_yaw = body_view_yaw - azimuth
    bowl_depth = camera["head_camera_coordinates"][2] + bowl_depth_offset
    bowl_world = _unproject(camera, cup_x, cup_y, bowl_depth)
    to_actor = lambda point: _yaw(_sub(point, actor_offset), -actor_yaw)
    # Both wrists are in the camera-facing hemisphere of the bowl. The
    # observed lateral offset determines contact azimuth; dorsal orientation
    # is a separate normal and must never force an opposed/pinch grip.
    wrist_near = _unproject(camera, near_x, near_y, bowl_depth-.17)
    wrist_far = _unproject(camera, far_x, far_y, bowl_depth-.17)
    near_palm = _add(wrist_near, (0.0, 0.0, .105))
    far_palm = _add(wrist_far, (0.0, 0.0, .105))
    dorsal_world = _normalized(_sub(camera['position'], bowl_world))
    dorsal_actor = _yaw(dorsal_world, -actor_yaw)
    def contact_normal(wrist):
        local = _yaw(_sub(wrist, bowl_world), -actor_yaw)
        return _normalized((local[0], local[1], 0.0))
    body_targets = {'pelvis': (0., .12, 1.38),
                    'chest': (0., .08, chest_z+head_rise*.5),
                    'shoulder_l': (-.42, .08, shoulder_z+head_rise*.5),
                    'shoulder_r': (.42, .08, shoulder_z+head_rise*.5)}
    hatch_upper_right = _hatch_point((_HATCH_WIDTH*.5, 0., _HATCH_HEIGHT*.5))
    required_hatch = {"center": _HATCH_CENTER, "normal": WALL_INWARD,
                      "right": WALL_RIGHT, "up": (0.0, 0.0, 1.0),
                      "width": _HATCH_WIDTH, "height": _HATCH_HEIGHT, "depth": .16,
                      "upper_right_world": hatch_upper_right,
                      "status": "FIXED_RECTANGLE_CANDIDATE_NOT_RECOVERED_TRUTH",
                      "fit": "three source keys; hidden left corners7954/7969 inferred; lens and physical dimensions nonunique",
                      "return_wall_candidate": {'point': _hatch_point((-1.05, 0., 0.)),
                                                'normal': WALL_RIGHT,
                                                'status': 'inferred_perpendicular_return_not_camera_verified'}}
    result = {
        "version": VERSION, "source_frame": frame, "camera": camera,
        "actor_transform": {"translation": actor_offset, "yaw_z": actor_yaw},
        "actor_world_offset": actor_offset, "actor_world_yaw": actor_yaw,
        "actor_offset": actor_offset, "actor_yaw": actor_yaw,
        "body_targets_actor": body_targets,
        "body_targets_status": "source_neck_and_one_shoulder_staging_candidate_joint_centres_inferred",
        "head_position_actor": head_actor, "head_world_center": head_world,
        "head_yaw": head_view_yaw - body_view_yaw,
        "head_world_yaw": head_view_yaw - azimuth, "head_pitch": head_pitch,
        "bowl_position": bowl_world, "bowl_euler": (0.0, 0.0, actor_yaw),
        "bowl_position_actor": to_actor(bowl_world),
        "required_hatch": required_hatch,
        "wrists_local": {"l": to_actor(wrist_far), "r": to_actor(wrist_near)},
        "wrists_world": {"l": wrist_far, "r": wrist_near},
        "hand_side_contract": "l is actor-local -X/far grip; r is actor-local +X/near grip; anatomical names are model convention",
        "bowl": {"center_world": bowl_world, "center_actor": to_actor(bowl_world),
                 "rotation_euler_world": (0.0, 0.0, actor_yaw),
                 "suggested_outer_width": .44, "suggested_height": .28,
                 "camera_depth": bowl_depth, "grasp_weight": grasp,
                 "attachment": "wall_reach_then_two_hand_grip_candidate"},
        "grips": {"near": {"palm_world": near_palm, "palm_actor": to_actor(near_palm),
                             "wrist_world": wrist_near, "wrist_actor": to_actor(wrist_near),
                             "dorsal_normal_actor": dorsal_actor,
                             "contact_normal_actor": contact_normal(wrist_near),
                             "source_wrist_inference_px": (near_x, near_y)},
                  "far": {"palm_world": far_palm, "palm_actor": to_actor(far_palm),
                            "wrist_world": wrist_far, "wrist_actor": to_actor(wrist_far),
                            "dorsal_normal_actor": dorsal_actor,
                            "contact_normal_actor": contact_normal(wrist_far),
                            "source_wrist_inference_px": (far_x, far_y)},
                  "hand_curl": curl, "wrist_uncertainty_px": 25,
                  "contact_status": "BOTH_DORSAL_SURFACES_FACE_CAMERA_FRONT_HEMISPHERE_CANDIDATE_UNVERIFIED"},
        "source_targets": {"head_center_px": (cx, cy), "head_radius_mean_px": head_radius,
                           "bowl_center_estimate_px": (cup_x, cup_y),
                           "head_annotation_uncertainty_px": 8, "bowl_uncertainty_px": 40},
        "architecture": {
            "status": "FIXED_HATCH_WALL_AND_PERPENDICULAR_RETURN_CANDIDATE_REQUIRES_SOURCE_PARALLAX_REVIEW",
            "candidate_wall_point": _HATCH_CENTER,
            "candidate_wall_inward_normal": WALL_INWARD,
            "hatch_height_estimate": _HATCH_HEIGHT, "hatch_width_estimate": _HATCH_WIDTH,
            "note": "World location/orientation is a gauge preserving V1 room coordinates. The old11.12-degree room-plane relation is not source evidence. Reproject preserved authored pigment onto the chosen shared3D planes."},
        "visual_status": "CANDIDATE_NOT_REVIEWED",
        "limitations": ["Camera/lens, rectangle aspect and metric gauge are one bounded candidate, not uniquely solved.",
                        "Head silhouette fit is mathematical; facial pose, body occlusion and motion require GitHub renders.",
                        "Occluded palms and cup back surface are blocking estimates; no contact PASS.",
                        "Actor transform must be consumed with the camera; camera-only integration will misframe the shot."]}
    result["hatch_upper_right_projected_px"] = projected_pixel(result, hatch_upper_right)
    result["hatch_lower_right_projected_px"] = projected_pixel(
        result, _sub(hatch_upper_right, (0.0, 0.0, _HATCH_HEIGHT)))
    result['hatch_outer_corners_projected_px'] = {
        label: projected_pixel(result, _hatch_point((sx*_HATCH_WIDTH*.5, 0., sz*_HATCH_HEIGHT*.5)))
        for label, sx, sz in (('TL', -1, 1), ('TR', 1, 1), ('BR', 1, -1), ('BL', -1, -1))}
    return result


def cup_state(frame):
    """Stable integration API; all flat position/euler keys are world-space.

    Exceptions are explicitly suffixed *_actor or *_local. head_yaw is local
    to actor_yaw; head_world_yaw includes it. Apply actor_yaw around world Z
    before actor_offset, and keep floor feet at their existing local Z.
    """
    return cup_stage_state(frame)


def projected_pixel(state, world_point):
    """Read-only numeric projection helper for staging QA; never renders."""
    camera = state["camera"]
    delta = _sub(world_point, camera["position"])
    z = _dot(delta, camera["forward"])
    focal = IMAGE_SIZE[0]*LENS_MM/SENSOR_WIDTH_MM
    return (960 + focal*_dot(delta, camera["right"])/z,
            540 - focal*_dot(delta, camera["up"])/z, z)

