"""Perspective camera and measured image-target conversion for Gravity.

No image data is loaded. The design camera uses V1's 960 x 540 landmark space.
Its first-view calibration is a candidate, not a recovered original camera.
"""
from math import atan2
import bpy
from mathutils import Vector, Matrix

WIDTH, HEIGHT = 960.0, 540.0
BASE_POSITION = Vector((0.0, -10.0, 2.6))
BASE_TARGET = Vector((0.0, 0.0, 0.8))
BASE_LENS = 37.5


def make_camera(scene):
    data = bpy.data.cameras.new('Gravity Perspective Candidate')
    obj = bpy.data.objects.new('Gravity Perspective Candidate', data)
    scene.collection.objects.link(obj)
    data.type = 'PERSP'
    data.sensor_width = 36.0
    data.sensor_fit = 'HORIZONTAL'
    data.lens = BASE_LENS
    data.clip_start = 0.03
    data.clip_end = 150.0
    obj.location = BASE_POSITION
    obj.rotation_euler = (BASE_TARGET - obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = obj
    obj['calibration'] = 'candidate_from_V1_landmarks_no_reference_pixels'
    return obj


def basis(camera):
    q = camera.rotation_euler.to_quaternion()
    return q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)), q @ Vector((0, 0, -1))


def ray(camera, x, y):
    right, up, forward = basis(camera)
    focal = WIDTH * camera.data.lens / camera.data.sensor_width
    direction = forward + right * ((x-WIDTH/2)/focal) + up * ((HEIGHT/2-y)/focal)
    return camera.location.copy(), direction


def ray_plane(camera, x, y, point, normal):
    origin, direction = ray(camera, x, y)
    normal, point = Vector(normal), Vector(point)
    denominator = direction.dot(normal)
    if abs(denominator) < 1e-9:
        raise ValueError('Camera ray parallel to candidate surface')
    distance = (point-origin).dot(normal) / denominator
    if distance <= 0:
        raise ValueError('Candidate surface behind camera')
    return origin + direction*distance


def projected_pixel(scene, camera, point):
    from bpy_extras.object_utils import world_to_camera_view
    p = world_to_camera_view(scene, camera, Vector(point))
    return [p.x*1920.0, (1.0-p.y)*1080.0, p.z]


def set_camera(camera, frame, shot='rise'):
    if shot == 'rise':
        from character_native import wide_camera
        cx, cy, width, _, _ = wide_camera(min(8117, max(8058, frame)))
        camera.location = BASE_POSITION
        camera.rotation_euler = (BASE_TARGET-camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.lens = BASE_LENS*960.0/width
        camera.data.shift_x = (cx-480.0)/width
        camera.data.shift_y = (270.0-cy)/width
    elif shot == 'cup':
        from .cup_stage import cup_state
        stage = cup_state(frame)
        state = stage['camera']
        camera.location = state['position']
        # Cup calibration includes the small source-constrained camera roll.
        # Keep the exact right/up/forward frame; a look-at with world-up would
        # silently change the measured vertical-edge vanishing point.
        right, up, forward = (Vector(state[k]) for k in ('right', 'up', 'forward'))
        camera.rotation_euler = Matrix((right, up, -forward)).transposed().to_euler()
        camera.data.lens = state['lens']
        camera.data.shift_x = state['shift_x']
        camera.data.shift_y = state['shift_y']
        camera['cup_stage_version'] = stage['version']
        camera['cup_required_actor_offset'] = stage['actor_offset']
        camera['cup_required_actor_yaw'] = stage['actor_yaw']
        camera['cup_calibration_status'] = 'fixed_hatch_three_key_candidate_nonunique_lens_and_metric_gauge'
    else:
        raise ValueError('No verified camera implementation for '+shot)
    camera['source_frame'] = frame
    camera['source_shot'] = shot
