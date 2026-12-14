"""Bounded native support/layer repair for the existing CUP camera artwork.

The authored paths, palettes, motion controls and actual rig are inherited
unchanged. Filled triangles and strokes receive the same support sampling
bound, then a centered, millimetre-scale ordering within each art domain.
There are no image inputs and no globally advanced character surface.
"""
from __future__ import annotations

import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from research.cup_r11_art import art as retained_art
from research.cup_r11_sequence import surface as retained_surface, tracks
from volumetric.garment_kinematic import _shape

VERSION = 'GRAVITY_V1_CUP_R12_NATIVE_SHARED_SUPPORT_LAYERS_1'
ORDER_STEP_M = .0004
MAX_OFFSET_CHANGE_M = .0025
MAX_EDGE_DESIGN_PX = {'body': 8., 'arm_l': 8., 'arm_r': 8.,
                      'hand_l': 4., 'hand_r': 4., 'hook_l': 4.}


def refine(triangles, maximum):
    """Bisect long edges without moving any existing 2D path boundary."""
    result = []
    stack = [tuple(tuple(float(v) for v in p) for p in t) for t in triangles]
    limit = maximum * maximum
    while stack:
        tri = stack.pop()
        distances = [sum((tri[i][k]-tri[(i+1) % 3][k])**2 for k in (0, 1))
                     for i in range(3)]
        index = max(range(3), key=distances.__getitem__)
        if distances[index] <= limit:
            result.append(tri)
            continue
        a, b, c = (tri[(index+i) % 3] for i in range(3))
        middle = tuple((x+y)*.5 for x, y in zip(a, b))
        stack.extend(((a, middle, c), (middle, b, c)))
    return result


class SharedSupportCanvas(retained_art.ArtCanvas):
    def _emit(self, triangles, color, matrix, clips, name):
        if clips:
            raise RuntimeError('Inherited CUP paths unexpectedly use clipping')
        triangles = refine(triangles, MAX_EDGE_DESIGN_PX[self.domain])
        return super()._emit(triangles, color, matrix, clips, name)


def install(scene, rig, head, camera):
    old = [o for o in scene.objects
           if o.get('gravity_r11_owner') == retained_surface.VERSION]
    if len(old) != 56:
        raise RuntimeError('Expected exactly the frozen 56 CUP art meshes')
    for obj in old:
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    canvas = SharedSupportCanvas((0, 0, 960, 540), 2,
        name='CUP R12 shared curved support', scene=scene)
    retained_art.draw(canvas)
    retained_surface._hook(canvas)
    stats = canvas.finalize()
    if stats['render_layers'] or stats['opacity_groups']:
        raise RuntimeError('CUP repair requires actual shared scene depth')
    objects = [o for o in canvas.collection.all_objects if o.type == 'MESH']
    if len(objects) != 56:
        raise RuntimeError('Inherited CUP artwork object inventory changed')

    templates, canonical, owners, offsets = {}, {}, {}, {}
    domains = {}
    for obj in objects:
        domains.setdefault(obj['gravity_art_domain'], []).append(obj)
    ordering = {}
    max_offset = 0.
    for domain, group in domains.items():
        group.sort(key=lambda o: int(o['canvas_order']))
        mean = sum(int(o['canvas_order']) for o in group)/len(group)
        for rank, obj in enumerate(group):
            offset = -mean*.000018 - (rank-(len(group)-1)*.5)*ORDER_STEP_M
            original_offset = -int(obj['canvas_order'])*.000018
            change = offset-original_offset
            if abs(change) > MAX_OFFSET_CHANGE_M:
                raise RuntimeError('Centered painter offset exceeds the 2.5 mm bound')
            offsets[obj.name] = offset
            max_offset = max(max_offset, abs(change))
            obj['gravity_r12_support_offset_m'] = offset
            obj['gravity_r12_offset_change_m'] = change
        ordering[domain] = {'objects': len(group), 'mean_canvas_order': mean,
            'centered_layer_step_m': ORDER_STEP_M,
            'maximum_edge_design_pixels': MAX_EDGE_DESIGN_PX[domain]}

    for obj in objects:
        domain = obj['gravity_art_domain']
        xy = np.array([(v.co.x, -v.co.y) for v in obj.data.vertices])
        templates[obj.name] = tracks.prepare(domain, xy)
        weight_xy = xy if domain != 'hook_l' else xy+np.array((449., 333.))
        weight_domain = 'hand_l' if domain == 'hook_l' else domain
        names, groups = [], {}
        for index, point in enumerate(weight_xy):
            if domain == 'hook_l':
                digit = max(1, min(4, int(xy[index, 0]/14.4)+1))
                owner = f'finger{digit}.3.L'
            else:
                item = retained_art._weight(weight_domain, point)
                owner = max(item, key=item.get)
            names.append(owner)
            if owner not in groups:
                groups[owner] = obj.vertex_groups.new(name=owner)
            groups[owner].add([index], 1., 'REPLACE')
        owners[obj.name] = names
        canonical[obj.name] = weight_xy
        obj.parent = rig
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_basis = Matrix.Identity(4)
        modifier = obj.modifiers.new('CUP retained actual rig deformation', 'ARMATURE')
        modifier.object = rig
        modifier.use_deform_preserve_volume = False
        obj.shape_key_add(name='Basis', from_mix=False)
        for name in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'):
            setattr(obj, name, False)
        obj['gravity_r12_owner'] = VERSION
        obj['gravity_reference_image_inputs'] = 0
        obj['gravity_surface_role'] = 'native_nonplanar_skinned_art_source_camera_family'

    return {'objects': objects, 'templates': templates, 'canonical': canonical,
        'owners': owners, 'offsets': offsets, 'rig': rig, 'head': head, 'camera': camera,
        'frames': [], 'receipt': {'version': VERSION, 'draw_stats': stats,
            'persistent_mesh_objects': len(objects),
            'vertices': sum(len(o.data.vertices) for o in objects),
            'support': 'retained_analytic_curved_field_with_bounded_triangle_edges',
            'domain_ordering': ordering,
            'maximum_depth_offset_change_m': max_offset,
            'global_surface_translation_m': 0.,
            'paths_and_material_palette_changed': False,
            'head_normal_or_geometry_changed': False,
            'mesh_bank_per_frame': False, 'reference_image_inputs': 0,
            'contact_status': 'RETAINED_CONSTRUCTION_FAILURES_NOT_REPAIRED',
            'G1': False, 'G2': False, 'G3': False}}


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
    depth_range = [math.inf, -math.inf]
    for obj in state['objects']:
        template = state['templates'][obj.name]
        domain = template['domain']
        xy = tracks.positions(template, frame)
        points = []
        offset = state['offsets'][obj.name]
        for pixel, canonical, owner in zip(xy, state['canonical'][obj.name], state['owners'][obj.name]):
            depth = retained_art._depth('hand_l' if domain == 'hook_l' else domain,
                                        canonical, head_depth, 0)+offset
            world = origin+forward*depth+right*((pixel[0]-480.)*depth/focal) \
                    + up*((270.-pixel[1])*depth/focal)
            points.append(matrices[owner] @ world)
            depth_range[0] = min(depth_range[0], depth)
            depth_range[1] = max(depth_range[1], depth)
        _shape(obj, points, frame, 'cup_r12_layers', True)
        obj.hide_render = not tracks.visible(domain, frame)
        # Do not animate viewport exclusion: it previously caused stale
        # evaluated geometry after saved-scene reverse scrubbing.
        obj.hide_viewport = False
        obj.keyframe_insert(data_path='hide_render', frame=frame)
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'CONSTANT'
    bpy.context.view_layer.update()
    row = {'frame': frame, 'camera_depth_range_m': depth_range,
           'far_hand_view': 'hooked_distal_caps' if frame < 7969 else 'dorsal_packed_mass'}
    state['frames'].append(row)
    return row
