"""CUP native surface-art candidate; no raster or reference-image inputs.

The first bounded proof is F7975. The retained native rigid-palm geometry,
58-bone pose, head relief, bowl and room remain the construction. Camera
surfaces use authored garment silhouettes and packed hand masses rather
than every construction edge. All art vertices bind to the actual rig in
non-planar 3D; there is no compositor character card.

Coordinates are authored half-resolution design controls from inspection.
They are not sampled pixels, image contours, or recovered hidden anatomy.
This first drawing does not certify other poses or continuous contact.
"""
from __future__ import annotations

import math
import bpy
from mathutils import Matrix, Vector
import native_canvas
from volumetric.materials import linear_rgba

VERSION = 'gravity_v1_cup_r11_packed_art_smooth_head_1'
FRAME = 7975
INK = '171426'
HAND_INK = '71606a'


class ArtCanvas(native_canvas.Canvas):
    domain = 'body'

    def _emit(self, triangles, color, matrix, clips, name):
        obj = super()._emit(triangles, color, matrix, clips, name)
        if obj is not None:
            obj['gravity_art_domain'] = self.domain
        return obj


def draw(canvas):
    """A connected collar, long sleeve action and two packed hand masses."""
    p = canvas
    cloth = p.grad((298, 438, 606, 446), ['666779', '8f8b9c', 'b0a3a9'])
    neck = p.grad((365, 372, 526, 391), ['737185', 'a8a0ad', 'c6b4b4'])
    skin = p.grad((450, 367, 561, 396), ['b3a5b1', 'c8b7bc', 'd5c1bd'])
    sleeve = p.grad((389, 455, 483, 489), ['858294', 'aaa1b2', 'bab0bc'])
    p.domain = 'body'
    body = [344, 368, (310, 371, 286, 373, 281, 398),
            (275, 430, 303, 465, 328, 500), (336, 521, 336, 545, 338, 568),
            (607, 568), (611, 514, 614, 458, 605, 419),
            (599, 392, 578, 381, 552, 373),
            (502, 366, 392, 365, 344, 368), 'Z']
    p.path(body, cloth, INK, 5.5)
    p.path([394, 309, (404, 337, 391, 351, 362, 362),
            (351, 365, 345, 373, 350, 384),
            (368, 411, 402, 425, 430, 438),
            (466, 454, 506, 432, 539, 406),
            (548, 390, 546, 367, 520, 351),
            (505, 340, 505, 323, 511, 311), 'Z'], neck, None)
    # One owner for the lower neck/shoulder contour. The retained head
    # owns the actual upper occlusion; no second neck primitive is shown.
    p.line([394, 310, (404, 337, 391, 351, 361, 363)], INK, 5.0)
    p.path([345, 368, (349, 389, 373, 417, 428, 441),
            (454, 455, 480, 453, 503, 442),
            (492, 458, 463, 475, 440, 467),
            (386, 449, 358, 424, 340, 396), 'Z'], '474857', None)
    p.line([345, 369, (345, 392, 374, 420, 428, 442),
            (455, 457, 482, 449, 502, 438)], INK, 3.3)
    p.line([414, 393, (429, 391, 443, 394, 450, 397)], '777184', 3.0)
    # The chest mark is native linework, kept deliberately subordinate.
    for x in (450, 463, 477):
        p.line([x+4, 486, (x, 505), (x+6, 505), (x+10, 486), (x+4, 486)],
               '5c5869', 3.7)
    p.line([496, 485, (487, 487, 486, 506, 493, 507),
            (501, 506), (502, 498), (496, 498)], '5c5869', 3.5)
    # Near upper sleeve: its surface joins the forearm mass instead of
    # exposing the construction rig's detached tee sleeve cap.
    p.domain = 'arm_r'
    p.path([554, 380, (582, 387, 601, 408, 603, 443),
            (609, 476, 604, 515, 592, 546), (564, 565),
            (541, 546, 528, 522, 520, 495),
            (507, 454, 518, 411, 554, 380), 'Z'], cloth, INK, 5.0)
    p.path([518, 426, (527, 455, 542, 481, 561, 484),
            (580, 469), (553, 428), (549, 413), 'Z'], 'c9bbc3', INK, 3.6)
    p.line([536, 470, (538, 497, 548, 518, 564, 530)], '817789', 3.2)
    p.line([558, 490, (562, 504)], '756c7f', 3.0)
    p.path([592, 439, (601, 465, 598, 504, 591, 523),
            (591, 498, 596, 470, 588, 444), 'Z'],
           p.grad((588, 448, 602, 448), ['e6cfb7a8', 'ffe0b000']), None)
    # Far sleeve/forearm overlaps the chest along the observed action line.
    p.domain = 'arm_l'
    p.line([339, 390, (359, 415, 373, 450, 380, 469)], INK, 3.5)
    p.path([347, 560, (361, 529, 374, 498, 393, 477),
            (419, 449, 447, 421, 469, 404),
            (486, 409, 491, 419, 500, 428),
            (479, 454, 456, 489, 440, 514),
            (426, 535, 409, 548, 394, 560), 'Z'], sleeve, INK, 5.0)
    p.path([380, 492, (412, 453, 443, 427, 468, 406),
            (476, 408, 481, 412, 486, 416),
            (456, 443, 429, 469, 401, 503), 'Z'], 'aaa2b4', None)
    p.line([399, 524, (418, 511, 433, 492, 442, 478)], '797186', 3.1)
    # Draw the hand union once, then thin internal flexion marks. There
    # are no opaque black slots between four cylinder fingers.
    _hand(p, 'hand_l', 449., 333., 1.0, skin)
    _hand(p, 'hand_r', 503., 334., 1.03, skin)


def _hand(p, domain, x, y, scale, fill):
    p.domain = domain

    def q(path):
        result = [x+scale*path[0], y+scale*path[1]]
        for item in path[2:]:
            if isinstance(item, str):
                result.append(item)
            else:
                result.append(tuple((x if i % 2 == 0 else y)+scale*v
                                    for i, v in enumerate(item)))
        return result

    outline = [9, 75, (4, 66, 1, 56, 2, 47),
               (-2, 43, -1, 36, 2, 31), (1, 25, 1, 19, 2, 13),
               (1, 8, 1, 3, 5, 2), (8, 0, 12, 2, 13, 5),
               (14, 2, 15, -1, 19, -1), (23, -1, 25, 1, 25, 5),
               (27, 1, 30, 0, 33, 1), (37, 2, 38, 5, 38, 9),
               (40, 5, 44, 5, 47, 7), (50, 9, 49, 14, 49, 19),
               (49, 25, 48, 30, 50, 35), (53, 39, 52, 44, 50, 49),
               (51, 62, 50, 76, 47, 85),
               (42, 88, 30, 90, 23, 88), (18, 84, 13, 79, 9, 75), 'Z']
    p.path(q(outline), fill, HAND_INK, 2.0)
    for i, x0 in enumerate((13., 25.7, 38.2)):
        # Wavy finger boundaries stop at the knuckle group. The palm
        # remains one broad volume and one shared rig control.
        p.line(q([x0, 8, (x0-1, 16, x0+1, 22, x0-.3, 28),
                  (x0-2, 32, x0-1, 37, x0+1.8, 42)]), HAND_INK+'c0', 1.45)
    for x0, start in ((12., 50), (23., 53), (34., 51)):
        p.line(q([x0, start, (x0+2, start+7, x0+3, start+12, x0+2, start+17)]),
               'b09aa66a', .9)
    # These small nail accents are subdued by the observed bowl spill.
    for x0, yy in ((6.7, 4.4), (19., 1.7), (31.5, 3.4), (43.5, 8.4)):
        p.line(q([x0-2.4, yy+6.3, (x0-3.5, yy+1, x0+3.7, yy+1, x0+3., yy+6.4)]),
               '9c87945c', .8)


def smooth_head_form_normal(head):
    """Keep head geometry but interpolate its analytic sphere form normal.

    The retained CORNER-domain GeometryNode Normal stores constant facet
    normals in this build. Normalizing the known pre-relief local position
    on POINT domain removes those facet bands without changing a vertex,
    head radius, relief depth, camera, palette or animated light field.
    """
    modifier = next((m for m in head.modifiers if m.type == 'NODES'
                     and m.node_group.get('gravity_depth_owner')), None)
    if modifier is None:
        raise RuntimeError('Expected retained CUP head relief')
    group = modifier.node_group.copy()
    group.name = 'CUP R11 smooth analytic pre-relief head form'
    store = next(n for n in group.nodes if n.bl_idname == 'GeometryNodeStoreNamedAttribute'
                 and n.inputs['Name'].default_value == 'gravity_pre_relief_normal')
    store.domain = 'POINT'
    position = group.nodes.new('GeometryNodeInputPosition')
    normal = group.nodes.new('ShaderNodeVectorMath')
    normal.operation = 'NORMALIZE'
    group.links.new(position.outputs['Position'], normal.inputs[0])
    group.links.new(normal.outputs['Vector'], store.inputs['Value'])
    modifier.node_group = group
    group['gravity_r11_owner'] = VERSION
    head['gravity_r11_form_normal'] = 'analytic_normalized_pre_relief_local_position_POINT'
    return {'geometry_changed': False, 'normal_attribute_domain': 'POINT',
            'source': 'analytic_unit_sphere_local_position_before_retained_relief',
            'original_relief_and_light_field_preserved': True}


def _weight(domain, xy):
    x, y = xy
    if domain.startswith('hand_'):
        side = domain[-1].upper()
        x0, y0, scale = ((449., 333., 1.) if side == 'L' else (503., 334., 1.03))
        u, v = (x-x0)/scale, (y-y0)/scale
        # The palm belongs rigidly to hand; the four visible digits bind
        # progressively to the existing named phalanges.
        if v > 43.:
            return {'hand.'+side: 1.}
        finger = max(1, min(4, int(max(0., u)/12.7)+1))
        joint = 3 if v < 12. else 2 if v < 27. else 1
        amount = max(.12, min(.92, (44.-v)/32.))
        return {'hand.'+side: 1.-amount, f'finger{finger}.{joint}.{side}': amount}
    if domain.startswith('arm_'):
        side = domain[-1].upper()
        if side == 'L':
            t = max(0., min(1., (x-365.)/115.))
        else:
            t = max(0., min(1., (535.-y)/105.))
        return {'forearm.'+side: .65+.35*t, 'upper_arm.'+side: .35*(1.-t)}
    neck = max(0., min(.7, (410.-y)/100.))
    return {'chest': 1.-neck, 'neck': neck}


def _depth(domain, xy, head_depth, order):
    x, y = xy
    if domain.startswith('hand_'):
        centre = 475. if domain.endswith('l') else 530.
        depth = head_depth-.412 + .020*((x-centre)/31.)**2 + .009*((y-375.)/52.)**2
        if domain.endswith('r'):
            depth -= .018
    elif domain.startswith('arm_'):
        centre = 443. if domain.endswith('l') else 561.
        depth = head_depth-.365 + .044*((x-centre)/115.)**2
    else:
        depth = head_depth-.245 + .080*((x-452.)/170.)**2 + .020*((y-426.)/170.)**2
    return depth-order*.000018


def _bind_objects(objects, rig, head, camera):
    origin = camera.matrix_world.translation.copy()
    rotation = camera.matrix_world.to_quaternion()
    right, up, forward = (rotation@Vector(v) for v in ((1,0,0),(0,1,0),(0,0,-1)))
    focal = 960.*camera.data.lens/camera.data.sensor_width
    head_depth = (head.matrix_world.translation-origin).dot(forward)
    inverse_root = rig.matrix_world.inverted()
    transforms = {b.name: b.matrix@rig.data.bones[b.name].matrix_local.inverted()
                  for b in rig.pose.bones}
    minimum, depths, bound_bones = 1., [], set()
    for obj in objects:
        domain = obj['gravity_art_domain']
        groups = {}
        for v in obj.data.vertices:
            xy = (v.co.x, -v.co.y)
            depth = _depth(domain, xy, head_depth, int(obj['canvas_order']))
            world = origin+forward*depth+right*((xy[0]-480.)*depth/focal)+up*((270.-xy[1])*depth/focal)
            weights = {k: w for k, w in _weight(domain, xy).items() if w > 1.e-8}
            matrix = Matrix(((0.,)*4,)*4)
            for name, w in weights.items():
                matrix += transforms[name]*w
            determinant = abs(matrix.to_3x3().determinant())
            if determinant < .08:
                owner = max(weights, key=weights.get)
                weights = {owner: 1.}; matrix = transforms[owner]
                determinant = abs(matrix.to_3x3().determinant())
            if determinant < .08:
                raise RuntimeError('Ill-conditioned CUP art inverse skin')
            v.co = matrix.inverted()@(inverse_root@world)
            for name, w in weights.items():
                group = groups.get(name)
                if group is None:
                    group = obj.vertex_groups.new(name=name); groups[name] = group
                group.add([v.index], w, 'REPLACE'); bound_bones.add(name)
            minimum = min(minimum, determinant); depths.append(depth)
        obj.parent = rig; obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_basis = Matrix.Identity(4)
        armature = obj.modifiers.new('CUP R11 actual skeletal deformation', 'ARMATURE')
        armature.object = rig; armature.use_deform_preserve_volume = False
        obj['gravity_r11_owner'] = VERSION
        obj['gravity_source_frame'] = FRAME
        obj['gravity_reference_image_inputs'] = 0
        obj['gravity_surface_role'] = 'nonplanar_native_art_bound_to_existing_rig'
        for name in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            setattr(obj, name, False)
    return {'objects': len(objects), 'vertices': sum(len(o.data.vertices) for o in objects),
            'minimum_inverse_skin_determinant': minimum,
            'camera_depth_range_m': [min(depths), max(depths)],
            'support_depth_span_m': max(depths)-min(depths),
            'bound_bones': sorted(bound_bones), 'reference_images': 0}


def _hide_body_construction(scene, rig, head):
    def within(obj, ancestor):
        p = obj
        while p:
            if p == ancestor:
                return True
            p = p.parent
        return False
    owned = {o for o in scene.objects if within(o, rig)}
    owned |= {o for o in scene.objects if o.get('gravity_outline_source') in {x.name for x in owned}}
    hidden = []
    for obj in owned:
        if obj.type not in {'MESH', 'CURVE'}:
            continue
        if within(obj, head) or obj.get('gravity_outline_source') == head.name:
            continue
        obj.visible_camera = False
        obj['gravity_r11_construction_role'] = 'retained_native_pose_shadow_support_camera_hidden'
        hidden.append(obj.name)
    # Only the source-aware artwork owns the new camera contours.
    scene.render.use_freestyle = False
    return hidden


def install(scene, rig, head, camera, frame):
    if frame != FRAME:
        raise ValueError('Initial CUP R11 art proof is authored at F7975 only')
    normal_receipt = smooth_head_form_normal(head)
    hidden = _hide_body_construction(scene, rig, head)
    canvas = ArtCanvas((0, 0, 960, 540), 2, name='CUP R11 authored art', scene=scene)
    draw(canvas); stats = canvas.finalize()
    if stats['render_layers'] or stats['opacity_groups']:
        raise RuntimeError('CUP art must share native scene depth, not composited cards')
    objects = [o for o in canvas.collection.all_objects if o.type == 'MESH']
    binding = _bind_objects(objects, rig, head, camera)
    bpy.context.view_layer.update()
    return {'objects': objects, 'receipt': {'version': VERSION,
            'frame': frame, 'draw_stats': stats, 'binding': binding,
            'head_normal': normal_receipt, 'camera_hidden_construction': hidden,
            'rig_or_link_lengths_changed': False,
            'contact_status': 'FROZEN_CONSTRUCTION_RETAINED_ART_SURFACE_CONTACT_UNAPPROVED',
            'new_representation': 'authored_garment_and_hand_cleanup_on_nonplanar_skinned_surfaces',
            'scope': 'ONE_FRAME_ART_PROOF_NO_FULL41_MOTION_CLAIM',
            'G1': False, 'G2': False, 'G3': False}}
