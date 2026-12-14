"""Distinct native CUP hand drawings with shared, open wrist boundaries.

One topology per hand is carried through the inherited pose family. Sparse
visible cap observations guide native correctives; no hidden anatomy is
recovered or claimed. The physical hand, thumb, link lengths and contacts
remain unchanged. All images stay outside this module and its dependencies.
"""
from __future__ import annotations

import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector
from research.cup_r11_art import art as inherited_art
from research.cup_r11_sequence import tracks
from research.cup_r12_layers import layers as support
from volumetric.garment_kinematic import _shape

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
VERSION = 'GRAVITY_V1_CUP_R13_DISTINCT_HANDS_OPEN_WRISTS_1'
KEYS = (7962, 7969, 7975, 7990, 7994)
ORIGIN = {'l': np.array((449., 333.)), 'r': np.array((503., 334.))}
SCALE = {'l': 1., 'r': 1.03}
CAPS = {'l': np.array(((5.5, 1.5), (18., -5.), (30., .5), (41.5, 12.5))),
        'r': np.array(((6., 9.), (18., -2.5), (30., -9.5), (43.5, -2.5)))}
RADII = {'l': (5.1, 5.5, 5.1, 4.5), 'r': (5.2, 5.9, 6., 5.7)}
OLD_MEAN_ORDER = {'l': 29.5, 'r': 41.5}


def observations():
    inherited = json.loads((GRAVITY/'research/cup_7975_canary_r10e/snapshot/source_observations.json').read_text())
    added = json.loads((HERE/'source_view_observations.json').read_text())
    return {**inherited['frames'], **added['frames']}


OBSERVATIONS = observations()


def target_caps(side, frame):
    row = OBSERVATIONS[str(frame)][side]
    if 'caps_px' in row:
        return np.array(row['caps_px'], dtype=float), row['caps_sigma_px']
    return np.array([p['point_px'] for p in row['points']], dtype=float), [p['sigma_px'] for p in row['points']]


def canonical_targets(side, frame):
    target, _ = target_caps(side, frame)
    x, y, sx, sy, degrees = tracks.hand_control(side, frame)
    angle = np.radians(degrees)
    c, s = np.cos(angle), np.sin(angle)
    return ((target*.5-np.array((x, y))) @ np.array(((c, -s), (s, c))))/np.array((sx, sy))


def deform_uv(uv, side, frame):
    if side == 'l' and frame < 7969:
        # The early far palm stays hidden. Its existing hooked-cap drawing
        # is retained byte-for-byte in the R12 scene, not replaced here.
        return uv.copy()
    delta = canonical_targets(side, frame)-CAPS[side]
    u, v = uv[:, 0], uv[:, 1]
    cap_y = np.interp(u, CAPS[side][:, 0], CAPS[side][:, 1])
    influence = np.clip((66.-v)/(66.-cap_y), 0., 1.)
    correction = np.column_stack([np.interp(u, CAPS[side][:, 0], delta[:, axis]) for axis in (0, 1)])
    return uv+influence[:, None]*correction


class HandCanvas(support.SharedSupportCanvas):
    part = 'fill'
    digit = -1

    def _emit(self, triangles, color, matrix, clips, name):
        obj = super()._emit(triangles, color, matrix, clips, name)
        if obj is not None:
            # Preserve the inherited semantic painter range: body/arms
            # occupy 1..23; these two twelve-component hands occupy 24..47.
            obj['canvas_order'] = int(obj['canvas_order'])+23
            obj['gravity_r13_part'] = self.part
            obj['gravity_r13_digit_order'] = self.digit
            obj['gravity_r13_outer_outline_closed'] = False
        return obj


def convert(path, side):
    origin, scale = ORIGIN[side], SCALE[side]
    result = [origin[0]+path[0]*scale, origin[1]+path[1]*scale]
    for item in path[2:]:
        result.append(item if isinstance(item, str) else tuple(origin[i % 2]+v*scale for i, v in enumerate(item)))
    return result


def outline(side):
    caps, radii = CAPS[side], RADII[side]
    if side == 'l':
        path = [2., 73., (-2., 67., -2., 58., 1., 50.),
                (-2., 43., 0., 36., 0., 30.)]
    else:
        path = [18., 109., (12., 96., 6., 86., 2., 76.),
                (-5., 66., -4., 54., 0., 45.)]
    x, y = caps[0]
    path.append((x-radii[0], y+10.))
    for index, ((x, y), radius) in enumerate(zip(caps, radii)):
        # Every apex is a real path endpoint retained by tessellation.
        path.append((x-radius, y+3., x-radius*.65, y, x, y))
        path.append((x+radius*.7, y, x+radius, y+3., x+radius, y+7.))
        if index < 3:
            nx, ny = caps[index+1]
            nr = radii[index+1]
            valley = max(y, ny)+11.
            path.append((x+radius, valley, nx-nr, valley, nx-nr, ny+9.))
    if side == 'l':
        path.extend(((47., 37., 44., 43., 46., 49.),
                     (50., 55., 47., 62., 44., 69.),
                     (44., 74., 43., 79., 42., 83.)))
    else:
        path.extend(((50., 36., 48., 42., 49., 48.),
                     (49., 60., 47., 72., 45., 83.),
                     (43., 91., 41., 99., 40., 104.)))
    return path


def draw_hand(canvas, side, fill):
    canvas.domain = 'hand_'+side
    path = outline(side)
    closure = path+([(35., 97.), (14., 83.), 'Z'] if side == 'l'
                    else [(40., 110.), (18., 110.), 'Z'])
    canvas.part, canvas.digit = 'palm_and_fingers_fill', -1
    canvas.path(convert(closure, side), fill, None)
    canvas.part = 'open_outer_outline'
    canvas.path(convert(path, side), None, inherited_art.HAND_INK, 1.8)

    caps = CAPS[side]
    for digit in range(3):
        x = (caps[digit, 0]+caps[digit+1, 0])*.5
        start = max(caps[digit, 1], caps[digit+1, 1])+10.
        end = (59., 63., 65.)[digit] if side == 'l' else (64., 69., 66.)[digit]
        canvas.part, canvas.digit = 'selected_finger_boundary', digit
        canvas.line(convert([x, start, (x-1.8, 28., x+1.4, 35., x-.5, 42.),
            (x-1.7, 50., x-1.3, end-3., x+1.5, end)], side), inherited_art.HAND_INK+'bc', 1.3)

    for digit, (x, y) in enumerate(caps):
        canvas.part, canvas.digit = 'nail_accent', digit
        canvas.line(convert([x-2.5, y+7., (x-3.2, y+2.3, x+3.1, y+2.3, x+2.6, y+7.)], side),
                    '9c87945c', .8)

    for digit, (x, y, lean) in enumerate(((17., 66., -1.5), (30., 70., 2.))):
        canvas.part, canvas.digit = 'palm_fold', -1
        canvas.line(convert([x, y, (x+lean, y+4., x+lean, y+7., x+lean*.5, y+10.)], side),
                    'b09aa65c', .8)
    canvas.part, canvas.digit = 'thumb_root_fold', -1
    thumb = ([44., 52., (47., 57., 47., 63., 42., 68.)] if side == 'l' else
             [2., 48., (-1., 55., 1., 62., 7., 68.)])
    canvas.line(convert(thumb, side), inherited_art.HAND_INK+'90', 1.15)


def install(scene, rig, head, camera):
    old = [o for o in scene.objects if o.get('gravity_r12_owner') == support.VERSION
           and o.get('gravity_art_domain') in {'hand_l', 'hand_r'}]
    if len(old) != 24:
        raise RuntimeError('Expected the two frozen twelve-component R12 frontal hands')
    for obj in old:
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    canvas = HandCanvas((0, 0, 960, 540), 2, name='CUP R13 distinct native hands', scene=scene)
    fill = canvas.grad((450, 367, 561, 396), ['b3a5b1', 'c8b7bc', 'd5c1bd'])
    for side in ('l', 'r'):
        draw_hand(canvas, side, fill)
    stats = canvas.finalize()
    objects = [o for o in canvas.collection.all_objects if o.type == 'MESH']
    if len(objects) != 24 or stats['render_layers'] or stats['opacity_groups']:
        raise RuntimeError('R13 hand drawing inventory/shared-depth contract differs')
    state = {'objects': objects, 'uv': {}, 'canonical': {}, 'owners': {}, 'offsets': {},
             'cap_vertices': {}, 'rig': rig, 'head': head, 'camera': camera, 'frames': []}
    ownership = set()
    for side in ('l', 'r'):
        group = sorted([o for o in objects if o['gravity_art_domain'] == 'hand_'+side],
                       key=lambda o: int(o['canvas_order']))
        for rank, obj in enumerate(group):
            xy = np.array([(v.co.x, -v.co.y) for v in obj.data.vertices])
            uv = (xy-ORIGIN[side])/SCALE[side]
            state['uv'][obj.name], state['canonical'][obj.name] = uv, xy
            state['offsets'][obj.name] = -OLD_MEAN_ORDER[side]*.000018-(rank-5.5)*support.ORDER_STEP_M
            if obj['gravity_r13_part'] == 'palm_and_fingers_fill':
                ids = [int(np.argmin(np.linalg.norm(uv-cap, axis=1))) for cap in CAPS[side]]
                if any(np.linalg.norm(uv[index]-cap) > 1.e-4 for index, cap in zip(ids, CAPS[side])):
                    raise RuntimeError('Authored cap apex is absent from the actual native mesh')
                state['cap_vertices'][side] = {'object': obj.name, 'indices': ids}
            owners, groups = [], {}
            for index, (point, local) in enumerate(zip(xy, uv)):
                if obj['gravity_r13_part'] == 'thumb_root_fold':
                    owner = 'thumb.1.'+side.upper()
                elif local[1] > 80.:
                    owner = 'forearm.'+side.upper()
                elif local[1] >= 45.:
                    owner = 'hand.'+side.upper()
                else:
                    digit = int(np.argmin(abs(CAPS[side][:, 0]-local[0])))+1
                    joint = 3 if local[1] < CAPS[side][digit-1, 1]+15. else 2 if local[1] < 30. else 1
                    owner = f'finger{digit}.{joint}.{side.upper()}'
                if owner not in rig.pose.bones:
                    raise RuntimeError('Expected actual retained bone: '+owner)
                ownership.add(owner)
                owners.append(owner)
                if owner not in groups:
                    groups[owner] = obj.vertex_groups.new(name=owner)
                groups[owner].add([index], 1., 'REPLACE')
            state['owners'][obj.name] = owners
            obj.parent = rig
            obj.matrix_parent_inverse = Matrix.Identity(4)
            obj.matrix_basis = Matrix.Identity(4)
            modifier = obj.modifiers.new('CUP native finger palm thumb wrist ownership', 'ARMATURE')
            modifier.object = rig
            modifier.use_deform_preserve_volume = False
            obj.shape_key_add(name='Basis', from_mix=False)
            for name in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'):
                setattr(obj, name, False)
            obj['gravity_r13_owner'] = VERSION
            obj['gravity_reference_image_inputs'] = 0
    state['receipt'] = {'version': VERSION, 'persistent_mesh_objects': 24,
        'vertices': sum(len(o.data.vertices) for o in objects), 'draw_stats': stats,
        'authored_source_frames': list(KEYS), 'near_far_same_outline': False,
        'outer_outline_closed_at_wrist': {'l': False, 'r': False},
        'actual_rig_bone_ownership': sorted(ownership),
        'retained_hook_view_changed': False, 'physical_rig_or_contact_changed': False,
        'source_image_inputs': 0, 'external_reference_images': 0,
        'G1': False, 'G2': False, 'G3': False}
    return state


def set_frame(state, frame):
    rig, head, camera = state['rig'], state['head'], state['camera']
    origin = camera.matrix_world.translation.copy()
    rotation = camera.matrix_world.to_quaternion()
    right, up, forward = (rotation @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    focal = 960.*camera.data.lens/camera.data.sensor_width
    head_depth = (head.matrix_world.translation-origin).dot(forward)
    inverse_root = rig.matrix_world.inverted()
    matrices = {b.name: (b.matrix @ rig.data.bones[b.name].matrix_local.inverted()).inverted()
                @ inverse_root for b in rig.pose.bones}
    for obj in state['objects']:
        side = obj['gravity_art_domain'][-1]
        uv = deform_uv(state['uv'][obj.name], side, frame)
        canonical = uv*SCALE[side]+ORIGIN[side]
        xy = tracks.positions({'domain': 'hand_'+side, 'xy': canonical}, frame)
        points = []
        for pixel, support_xy, owner in zip(xy, state['canonical'][obj.name], state['owners'][obj.name]):
            depth = inherited_art._depth('hand_'+side, support_xy, head_depth, 0)+state['offsets'][obj.name]
            world = origin+forward*depth+right*((pixel[0]-480.)*depth/focal) \
                    + up*((270.-pixel[1])*depth/focal)
            points.append(matrices[owner] @ world)
        _shape(obj, points, frame, 'cup_r13_hands', True)
        obj.hide_render = not tracks.visible('hand_'+side, frame)
        obj.hide_viewport = False
        obj.keyframe_insert(data_path='hide_render', frame=frame)
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'CONSTANT'
    bpy.context.view_layer.update()
    state['frames'].append({'frame': frame, 'far_view': 'retained_hooked_caps' if frame < 7969 else 'new_far_front',
        'near_view': 'new_near_front', 'cap_controls': {side: canonical_targets(side, frame).tolist()
            for side in ('l', 'r') if side != 'l' or frame >= 7969}})
