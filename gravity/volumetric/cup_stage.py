"""Bounded source-shot staging candidate for Gravity F7954--7994.

Pure geometry/math: this module imports no bpy, images or reference pixels.
Seven manually annotated source keys constrain a perspective camera and a
continuous bowl/grip blocking path. This is not a recovered original camera
or a visual/contact approval. A proper warm dispenser hatch and its reveals
are still missing from the wide-view chamber surface transfer.

Integration: apply actor_transform to the whole actor; set the character's
local head yaw to head_yaw; consume *_actor grip/bowl coordinates before that
transform. Camera and props consume world coordinates directly. Do not apply
actor_world_yaw to head_world_yaw a second time.
"""
from __future__ import annotations

import math

VERSION = "gravity_cup_stage_r01"
FRAME_START, FRAME_END = 7954, 7994
IMAGE_SIZE = (1920, 1080)
LENS_MM, SENSOR_WIDTH_MM = 58.0, 36.0
HEAD_RADIUS, HEAD_OUTLINE_THICKNESS = .57, .027
ACTOR_WORLD_OFFSET = (-1.30, 1.0, 0.0)
HEAD_ACTOR = (0.0, 0.0, 2.84)
WALL_INWARD = (.12022655, -.99274648, 0.0)
WALL_RIGHT = (.99274648, .12022655, 0.0)
_HATCH_UPPER_RIGHT = (-1.25089339, 1.73793251, 3.37438734)
_HATCH_HEIGHT, _HATCH_WIDTH = 1.05910410, .78

# Move the standing actor away from the dispenser after taking the bowl.
# Head rise is a small neck/posture target, not a whole-body Z translation;
# ankles stay on the floor. The source close crop cannot verify foot pose.
_RETREAT = ((7954, 0., 0.), (7964, .02, 0.), (7969, .10, .02),
            (7974, .26, .05), (7984, .38, .07), (7994, .40, .07))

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

# World camera azimuth is measured from +Y toward +X. Looking obliquely along
# the candidate left wall makes a square/portrait hatch appear narrow. The
# 0.25-rad view change makes it less foreshortened, as the source does.
# These angles/depths are inferred and require background-parallax review.
# frame, camera azimuth, camera downward elevation, actor yaw relative view,
# head yaw relative view, bowl camera-depth offset from head centre.
_STAGING = (
    (7954, -1.30, .120, .35, .64, .12),
    (7959, -1.28, .125, .35, .64, .08),
    (7964, -1.25, .130, .34, .63, .02),
    (7969, -1.20, .145, .23, .52, -.20),
    (7974, -1.12, .170, .08, .34, -.40),
    (7984, -1.06, .180, .00, .25, -.45),
    (7994, -1.05, .180, .00, .24, -.45),
)

# Approximate palm anchors, NOT the visible fingertip-cluster centres.
# The far palm is occluded at7959/7964; its point is a blocking inference.
# Initial palms are below the crop; source has no visible hand at7954.
# frame, near-palm x/y, far-palm x/y, finger curl, grasp weight.
_GRIPS = (
    (7954, 1060., 1330., 1190., 1380., .12, 0.),
    (7959, 1230., 730., 1220., 620., .65, .60),
    (7964, 1280., 713., 1240., 590., .92, 1.),
    (7969, 1198., 846., 1094., 825., .90, 1.),
    (7974, 1061., 840., 955., 804., .87, 1.),
    (7984, 1037., 877., 928., 877., .84, 1.),
    (7994, 1030., 904., 918., 911., .84, 1.),
)


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _mul(a, value):
    return tuple(x * value for x in a)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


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


def cup_stage_state(frame):
    """Return real camera/world staging and actor-local integration targets."""
    if isinstance(frame, bool) or frame != int(frame) or not FRAME_START <= frame <= FRAME_END:
        raise ValueError("Cup stage is authored only for integer source frames7954--7994")
    frame = int(frame)
    cx, cy, head_radius, cup_x, cup_y = _sample(_SOURCE, frame)
    azimuth, elevation, body_view_yaw, head_view_yaw, bowl_depth_offset = _sample(_STAGING, frame)
    near_x, near_y, far_x, far_y, curl, grasp = _sample(_GRIPS, frame)
    retreat, head_rise = _sample(_RETREAT, frame)
    actor_offset = _add(ACTOR_WORLD_OFFSET, _mul(WALL_INWARD, retreat))
    head_actor = _add(HEAD_ACTOR, (0.0, 0.0, head_rise))
    actor_yaw = body_view_yaw - azimuth
    head_world = _add(actor_offset, head_actor)
    camera = _camera_fit(head_world, (cx, cy, head_radius), azimuth, elevation)
    bowl_depth = camera["head_camera_coordinates"][2] + bowl_depth_offset
    bowl_world = _unproject(camera, cup_x, cup_y, bowl_depth)
    to_actor = lambda point: _yaw(_sub(point, actor_offset), -actor_yaw)
    near_palm = _unproject(camera, near_x, near_y, bowl_depth - .13)
    far_palm = _unproject(camera, far_x, far_y, bowl_depth + .04)
    # Wrists lie below palms in this upright grip; source occlusion makes
    # precise wrist positions uncertain. Mesh contact is a separate gate.
    wrist_near = _add(near_palm, (0.0, 0.0, -.13))
    wrist_far = _add(far_palm, (0.0, 0.0, -.13))
    hatch_center = _sub(_sub(_HATCH_UPPER_RIGHT, _mul(WALL_RIGHT, _HATCH_WIDTH*.5)),
                        (0.0, 0.0, _HATCH_HEIGHT*.5))
    required_hatch = {"center": hatch_center, "normal": WALL_INWARD,
                      "right": WALL_RIGHT, "up": (0.0, 0.0, 1.0),
                      "width": _HATCH_WIDTH, "height": _HATCH_HEIGHT, "depth": .16,
                      "upper_right_world": _HATCH_UPPER_RIGHT,
                      "status": "REAL_HATCH_REVEAL_FRAME_BOLTS_REQUIRED",
                      "fit": "initial right edge fitted; later background perspective remains approximate"}
    result = {
        "version": VERSION, "source_frame": frame, "camera": camera,
        "actor_transform": {"translation": actor_offset, "yaw_z": actor_yaw},
        "actor_world_offset": actor_offset, "actor_world_yaw": actor_yaw,
        "actor_offset": actor_offset, "actor_yaw": actor_yaw,
        "head_position_actor": head_actor, "head_world_center": head_world,
        "head_yaw": head_view_yaw - body_view_yaw,
        "head_world_yaw": head_view_yaw - azimuth, "head_pitch": .04,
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
                             "wrist_world": wrist_near, "wrist_actor": to_actor(wrist_near)},
                  "far": {"palm_world": far_palm, "palm_actor": to_actor(far_palm),
                            "wrist_world": wrist_far, "wrist_actor": to_actor(wrist_far)},
                  "hand_curl": curl, "contact_status": "UNVERIFIED_SOURCE_OCCLUSION_AND_MESH_CONTACT"},
        "source_targets": {"head_center_px": (cx, cy), "head_radius_mean_px": head_radius,
                           "bowl_center_estimate_px": (cup_x, cup_y),
                           "head_annotation_uncertainty_px": 8, "bowl_uncertainty_px": 40},
        "architecture": {
            "status": "MISSING_CUP_HATCH_REVEAL_AND_FOREGROUND_RIB_GEOMETRY",
            "candidate_wall_point": (.57483268, 1.95903704, 0.0),
            "candidate_wall_inward_normal": WALL_INWARD,
            "hatch_height_estimate": _HATCH_HEIGHT, "hatch_width_estimate": _HATCH_WIDTH,
            "note": "Wide P-window center z~1.73 does not establish the cup dispenser near z~2.8. Existing authored surface transfer cannot certify this oblique close view."},
        "visual_status": "CANDIDATE_NOT_REVIEWED",
        "limitations": ["Camera azimuth/elevation and prop depth are inferred, not uniquely solved.",
                        "Head silhouette fit is mathematical; facial pose, body occlusion and motion require GitHub renders.",
                        "Occluded palms and cup back surface are blocking estimates; no contact PASS.",
                        "Actor transform must be consumed with the camera; camera-only integration will misframe the shot."]}
    result["hatch_upper_right_projected_px"] = projected_pixel(result, _HATCH_UPPER_RIGHT)
    result["hatch_lower_right_projected_px"] = projected_pixel(
        result, _sub(_HATCH_UPPER_RIGHT, (0.0, 0.0, _HATCH_HEIGHT)))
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

