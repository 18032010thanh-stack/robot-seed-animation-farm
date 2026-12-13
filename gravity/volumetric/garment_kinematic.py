"""Approved V1 A+B garment construction, driven by the preserved skeleton.

The drawing is a rounded tee with a broad, quiet front drape.  Its four
openings, sleeve ports, weights and vertex order are fixed at construction.
Pose correctives follow anatomical shoulder/hip/knee controls; they do not
read a camera, reference pixels, a screen contour, or a cloth simulation.
Native shape keys preserve the corrections when a saved .blend is scrubbed.
This is a new candidate, never a claim of visual or contact approval.
"""
from __future__ import annotations

import json
import math

import bpy
import bmesh
from mathutils import Matrix, Vector

VERSION = 'gravity_v1_approved_foundation_kinematic_tee_r10_1'


def _ease(value):
    value = max(0., min(1., float(value)))
    return value*value*(3.-2.*value)


def _blend(a, b, amount):
    result = {name: weight*(1.-amount) for name, weight in a.items()}
    for name, weight in b.items():
        result[name] = result.get(name, 0.)+weight*amount
    return {name: weight for name, weight in result.items() if weight > 1.e-9}


def _layout(markers):
    """One semantic pattern in the current anatomical frame.

    The squat corrective supplies the loose material in front of the hips.
    It is driven by bilateral thigh flexion, so a standing bowl reach does
    not accidentally inherit a crouched hem just because its chest lowers.
    """
    p = {name: Vector(point) for name, point in markers.items()}
    pelvis, chest = p['pelvis'], p['chest']
    right = (p['shoulder_r']-p['shoulder_l']).normalized()
    front = Vector((right.y, -right.x, 0.)).normalized()
    up = front.cross(right).normalized()
    thigh_drop = sum(p['hip_'+s].z-p['knee_'+s].z for s in ('l', 'r'))*.5
    crouch = _ease((.42-thigh_drop)/.55)
    compression = _ease((.56-(chest.z-pelvis.z))/.30)*crouch
    us = [-1.+2.*i/16. for i in range(17)]
    rows = [i/8. for i in range(9)]
    vertices, faces, weights, regions, indices = [], [], [], [], {}

    def add(point, weight, region):
        vertices.append(Vector(point)); weights.append(weight); regions.append(region)
        return len(vertices)-1

    for panel, sign in (('front', 1.), ('back', -1.)):
        grid = []
        for ri, v in enumerate(rows):
            row = []
            for ci, u in enumerate(us):
                rounded = math.sqrt(max(0., 1.-u*u))
                # The collar is a continuous round scoop. The centre is
                # not pulled into a V by a spine/neck weight discontinuity.
                neck = (-.155+.265*min(1., abs(u)/.625)**2
                        if sign > 0 else .040+.070*abs(u))
                top = chest+right*(.445*u)+up*neck
                top += front*(sign*(.185*rounded+.065*abs(u)**6))
                hem = pelvis+right*(.350*u)+up*(-.100+.145*abs(u)**1.7)
                hem += front*(sign*.205*rounded)
                if sign > 0:
                    # Broad cloth bridges the flexed thighs.  Moving only
                    # the old hem down left it behind both trouser knees.
                    hem += front*(crouch*.365*rounded**1.2)
                    hem += up*(crouch*.105*(1.-u*u)-compression*.028)
                else:
                    hem += up*(-compression*.028)
                point = hem.lerp(top, v)
                # Two low-amplitude force folds, not dense simulated noise.
                fullness = .028*math.sin(math.pi*v)*(1.-u*u)
                fold = crouch*.014*math.sin(2.*math.pi*v+.5*u)
                fold *= math.sin(math.pi*v)*(1.-u*u)
                point += front*(sign*(fullness+fold))
                if v < .55:
                    wm = _blend({'garment.hem': 1.}, {'spine.lower': 1.}, v/.55)
                else:
                    wm = _blend({'spine.lower': 1.}, {'chest': 1.}, (v-.55)/.45)
                lateral = _ease((abs(u)-.40)/.60)*_ease((v-.58)/.42)
                suffix = 'L' if u < 0 else 'R'
                wm = _blend(wm, {'clavicle.'+suffix: .70, 'chest': .30}, lateral)
                if ri == 8 and abs(u) <= .625:
                    wm = {'chest': 1.}
                if panel == 'back' and ci in (0, 16) and ri <= 3:
                    index = indices['front'][ri][ci]
                else:
                    index = add(point, wm, 0 if sign > 0 else 1)
                row.append(index)
            grid.append(row)
        indices[panel] = grid
        for r in range(8):
            for c in range(16):
                quad = (grid[r][c], grid[r][c+1], grid[r+1][c+1], grid[r+1][c])
                faces.append(quad if sign > 0 else tuple(reversed(quad)))

    bridge = {}
    for c, u in enumerate(us):
        if abs(u) < .625:
            continue
        suffix = 'L' if u < 0 else 'R'
        point = (vertices[indices['front'][-1][c]]+vertices[indices['back'][-1][c]])*.5
        bridge[c] = add(point+up*.012, {'clavicle.'+suffix: .80, 'chest': .20}, 2)
    for c in (*range(3), *range(13, 16)):
        faces += [(indices['front'][-1][c], indices['front'][-1][c+1], bridge[c+1], bridge[c]),
                  (bridge[c], bridge[c+1], indices['back'][-1][c+1], indices['back'][-1][c])]

    cuffs = {}
    for side, c in (('l', 0), ('r', 16)):
        suffix = side.upper()
        loop = [indices['front'][r][c] for r in range(3, 9)]+[bridge[c]]
        loop += [indices['back'][r][c] for r in reversed(range(4, 9))]
        shoulder = p['shoulder_'+side]
        axis = (p['elbow_'+side]-shoulder).normalized()
        inside = chest-shoulder-up*.18
        inside -= axis*inside.dot(axis)
        inside.normalize()
        forward = axis.cross(inside).normalized()
        if forward.dot(front) < 0:
            forward = -forward
        # Proper open sleeves with clearance over the deltoid. The short
        # sleeve follows the upper arm rather than being pulled to chest.
        for j, index in enumerate(loop):
            angle = 2.*math.pi*j/len(loop)
            vertices[index] = shoulder+axis*.075+inside*(.153*math.cos(angle))+forward*(.151*math.sin(angle))
            weights[index] = {'clavicle.'+suffix: .25, 'upper_arm.'+suffix: .75}
        old = loop
        for distance, radius in ((.115, .151), (.160, .145), (.205, .140)):
            ring = []
            for j in range(len(loop)):
                angle = 2.*math.pi*j/len(loop)
                point = shoulder+axis*distance+inside*(radius*math.cos(angle))+forward*(radius*math.sin(angle))
                ring.append(add(point, {'upper_arm.'+suffix: 1.}, 3 if side == 'l' else 4))
            for j in range(len(loop)):
                k = (j+1) % len(loop)
                faces.append((old[j], old[k], ring[k], ring[j]))
            old = ring
        cuffs[suffix] = old

    neck = indices['front'][-1][3:14]+[bridge[13]]
    neck += list(reversed(indices['back'][-1][3:14]))+[bridge[3]]
    hem = indices['front'][0]+list(reversed(indices['back'][0][1:-1]))
    boundaries = {'GravityNeckBinding': neck,
                  'GravityCuffBinding.L': cuffs['L'], 'GravityCuffBinding.R': cuffs['R'],
                  'GravityHemBinding': hem}
    return vertices, faces, weights, regions, boundaries, {'crouch': crouch, 'compression': compression}


def _inverse_skin(rig, vertices, weights):
    transforms = {name: rig.pose.bones[name].matrix@rig.data.bones[name].matrix_local.inverted()
                  for wm in weights for name in wm}
    converted, minimum = [], 1.
    for point, wm in zip(vertices, weights):
        matrix = Matrix(((0.,)*4,)*4)
        for name, weight in wm.items():
            matrix += transforms[name]*weight
        determinant = abs(matrix.to_3x3().determinant())
        minimum = min(minimum, determinant)
        if determinant < 1.e-5:
            raise RuntimeError('Singular garment skin transform')
        converted.append(matrix.inverted()@point)
    return converted, minimum


def _object(name, vertices, faces, weights, material, actor, no_outline=False):
    mesh = bpy.data.meshes.new(name+'R10Mesh')
    mesh.from_pydata([tuple(p) for p in vertices], [], faces); mesh.update()
    bm = bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh); actor['collection'].objects.link(obj)
    obj.parent = actor['rig']; obj.matrix_parent_inverse = Matrix.Identity(4)
    mesh.materials.append(material)
    groups = {}
    for i, wm in enumerate(weights):
        for name, weight in wm.items():
            if name not in groups:
                groups[name] = obj.vertex_groups.new(name=name)
            groups[name].add([i], weight, 'REPLACE')
    for poly in mesh.polygons:
        poly.use_smooth = True
    modifier = obj.modifiers.new('Preserved skeleton garment deformation', 'ARMATURE')
    modifier.object = actor['rig']; modifier.use_deform_preserve_volume = False
    obj['gravity_garment_version'] = VERSION
    obj['gravity_reference_image_inputs'] = 0
    obj['gravity_no_camera_inputs'] = True
    obj['gravity_no_outline'] = no_outline
    obj['gravity_visual_status'] = 'R10_KINEMATIC_CANDIDATE_NEEDS_GITHUB_REVIEW'
    obj.shape_key_add(name='Basis', from_mix=False)
    return obj


def _tube(path, radius):
    from .garment_bake import tube_coords
    vertices = tube_coords(path, radius)
    faces = []
    for i in range(len(path)):
        for j in range(8):
            faces.append((i*8+j, i*8+(j+1)%8, ((i+1)%len(path))*8+(j+1)%8, ((i+1)%len(path))*8+j))
    return vertices, faces


def install(actor):
    """Replace only the old shirt and binding meshes; return persistent state."""
    if actor.get('garment_kinematic'):
        return actor['garment_kinematic']
    old = [obj for obj in actor['objects'] if obj.name == 'GravityShirt'
           or obj.name.startswith(('GravityNeckBinding', 'GravityCuffBinding.'))]
    for obj in old:
        actor['objects'].remove(obj)
        if obj in actor['outline_objects']:
            actor['outline_objects'].remove(obj)
        bpy.data.objects.remove(obj, do_unlink=True)
    positions, faces, weights, regions, boundaries, controls = _layout(actor['landmarks'])
    bind, minimum = _inverse_skin(actor['rig'], positions, weights)
    shirt = _object('GravityShirt', bind, faces, weights, actor['materials']['shirt'], actor)
    subdivision = shirt.modifiers.new('Quiet garment surface subdivision', 'SUBSURF')
    subdivision.levels = 1; subdivision.render_levels = 1
    solid = shirt.modifiers.new('Bounded R07 garment thickness', 'SOLIDIFY')
    solid.thickness = .008; solid.offset = 0.; solid.use_even_offset = False
    shirt['gravity_outline_thickness_hint'] = .012
    shirt['gravity_boundary_indices'] = json.dumps(boundaries)
    attribute = shirt.data.attributes.new('gravity_garment_region', 'INT', 'POINT')
    for item, region in zip(attribute.data, regions):
        item.value = region
    binders = []
    binder_weights = {}
    for name, ids in boundaries.items():
        radius = .006 if 'Neck' in name else .0045
        points, tube_faces = _tube([positions[i] for i in ids], radius)
        wm = [weights[i] for i in ids for _ in range(8)]
        points, _ = _inverse_skin(actor['rig'], points, wm)
        obj = _object(name, points, tube_faces, wm, actor['materials']['ink'], actor, True)
        obj['gravity_boundary_tube_radius'] = radius
        binders.append(obj); binder_weights[name] = wm
    actor['objects'] += [shirt, *binders]; actor['outline_objects'].append(shirt)
    actor['mesh_topology'] = {obj.name: (len(obj.data.vertices), len(obj.data.polygons)) for obj in actor['objects']}
    receipt = {'version': VERSION, 'profile': 'kinematic', 'vertices': len(bind), 'faces': len(faces),
               'bone_count': len(actor['rig'].data.bones), 'reference_image_inputs': 0,
               'camera_inputs': False, 'runtime_cloth_modifiers': 0, 'constant_topology': True,
               'openings': ['rounded_neck', 'left_sleeve', 'right_sleeve', 'hem'],
               'correctives': ['bilateral_thigh_flexion_front_drape', 'compressed_torso_hem',
                               'upper_arm_sleeve_follow', 'quiet_force_folds'],
               'minimum_inverse_skin_determinant': minimum,
               'animation': 'native_relative_pose_correctives_linear_at_source_frames',
               'status': 'CANDIDATE_NOT_VISUALLY_OR_CONTACT_APPROVED',
               'limits': ['Pattern depth and hidden back remain authored estimates.',
                          'Post-subdivision clearance and 101-frame motion require GitHub image review.']}
    state = {'shirt': shirt, 'binders': binders, 'boundaries': boundaries, 'weights': weights,
             'binder_weights': binder_weights, 'receipt': receipt, 'frames': set()}
    actor['garment_state'] = state; actor['garment_kinematic'] = state
    actor['surface_receipts']['garment_kinematic'] = receipt
    actor['structure_metrics']['garment_controls'] = receipt['correctives']
    actor['structure_metrics']['garment_topology'] = 'connected_tee_four_openings_pose_correctives'
    update_pose(actor, actor['current_frame'], actor['current_shot'])
    return state


def _shape(obj, points, frame, shot, keyframe):
    name = f'POSE_{shot.upper()}_F{frame:06d}'
    keys = obj.data.shape_keys
    key = keys.key_blocks.get(name)
    if key is None:
        key = obj.shape_key_add(name=name, from_mix=False)
    key.data.foreach_set('co', [value for point in points for value in point])
    for other in keys.key_blocks:
        if other.name != 'Basis':
            other.value = 0.
    key.value = 1.
    if keyframe:
        for f, value in ((frame-1, 0.), (frame, 1.), (frame+1, 0.)):
            key.value = value; key.keyframe_insert(data_path='value', frame=f)
        key.value = 1.
        if keys.animation_data and keys.animation_data.action:
            for curve in keys.animation_data.action.fcurves:
                for point in curve.keyframe_points:
                    point.interpolation = 'LINEAR'
    obj.data.update()


def update_pose(actor, frame, shot, keyframe=False):
    """Update native corrective values after set_pose; no topology mutation."""
    state = actor.get('garment_kinematic')
    if state is None:
        return None
    positions, faces, weights, regions, boundaries, controls = _layout(actor['landmarks'])
    if len(positions) != len(state['shirt'].data.vertices) or boundaries != state['boundaries']:
        raise RuntimeError('Kinematic garment changed its fixed pattern topology')
    points, minimum = _inverse_skin(actor['rig'], positions, state['weights'])
    arrays = {state['shirt'].name: points}
    for obj in state['binders']:
        ids = boundaries[obj.name]
        points, _ = _tube([positions[i] for i in ids], float(obj['gravity_boundary_tube_radius']))
        arrays[obj.name], _ = _inverse_skin(actor['rig'], points, state['binder_weights'][obj.name])
    for obj in [state['shirt'], *state['binders']]:
        _shape(obj, arrays[obj.name], frame, shot, keyframe)
    # The root's native outline helper owns distinct mesh datablocks.
    # Keep their shape coordinates/curves identical to the garment rather
    # than leaving an old shell in the bind pose when the cloth corrects.
    for obj in bpy.data.objects:
        source = obj.get('gravity_outline_source')
        if source in arrays:
            _shape(obj, arrays[source], frame, shot, keyframe)
    state['frames'].add(int(frame))
    state['receipt']['minimum_inverse_skin_determinant'] = min(
        state['receipt']['minimum_inverse_skin_determinant'], minimum)
    state['receipt']['authored_source_frames'] = sorted(state['frames'])
    state['receipt']['last_controls'] = controls
    actor['garment_kinematic_pose'] = dict(frame=int(frame), shot=shot, **controls)
    return actor['garment_kinematic_pose']
