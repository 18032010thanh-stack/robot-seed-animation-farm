"""V1 R11 + R10E authored art on a skinned, nonplanar 3D support surface.

This candidate is confined to the authored RISE shot. It does not replace
the volumetric runtime. It imports the retained V1 Canvas and R11 drawing
with the recorded R10C neck/head-boundary, R10D garment ownership and R10E
shared hem/shoulder-section corrections. One
shared R10D head-phase control drives the early art and native rig while
retaining the previous torso warp. This candidate
preserves those authored colours/UVs/contours and binds native triangles to
the existing 58-bone actor. No image, texture, or external asset is accepted.

The support is a shared piecewise-planar surface, sampled from the actual
3D pose. Splitting all art triangles against the same support triangles
preserves their original painter order without flattening the character.
The real armature deforms the art, and the real perspective camera creates
depth/parallax. A hidden support actor may still cast room/contact shadows.
"""
from __future__ import annotations

import hashlib
import inspect
import json
import math
import resource
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

import native_canvas
from character_native import draw_character, wide_layout
from volumetric.camera import BASE_LENS, BASE_POSITION, BASE_TARGET, basis, ray_plane
from volumetric.character import _rise_targets, _skeleton, _hand_bones

VERSION = 'gravity_v1_r11_r10e_garment_r10d_head_on_skinned_depth_support_candidate_1'
GRID = 16.
LAYER_SEPARATION = .000012
BOUNDS = (352., 72., 640., 368.)

# Bone, anatomical front radius, soft screen influence width. Radii give
# depth to the supporting construction, not a replacement drawn silhouette.
SUPPORT = (
    ('head', .46, 41.), ('neck', .135, 18.),
    ('chest', .19, 28.), ('spine.upper', .19, 31.),
    ('spine.lower', .22, 34.), ('garment.hem', .27, 31.),
    ('upper_arm.L', .115, 15.), ('forearm.L', .085, 13.), ('hand.L', .070, 11.),
    ('upper_arm.R', .115, 16.), ('forearm.R', .085, 13.), ('hand.R', .070, 11.),
    ('thigh.L', .125, 17.), ('shin.L', .110, 16.), ('foot.L', .075, 11.),
    ('thigh.R', .125, 17.), ('shin.R', .110, 16.), ('foot.R', .075, 11.),
)
DOMAINS = {
    'head': ('head',),
    'body': ('neck', 'chest', 'spine.upper', 'spine.lower', 'garment.hem'),
    'arm_l': ('upper_arm.L', 'forearm.L', 'hand.L'),
    'arm_r': ('upper_arm.R', 'forearm.R', 'hand.R'),
    'leg_l': ('thigh.L', 'shin.L', 'foot.L'),
    'leg_r': ('thigh.R', 'shin.R', 'foot.R'),
}
_drawing_lines, _drawing_start = inspect.getsourcelines(draw_character)
_LOWER_ART_END = _drawing_start+next(i for i, line in enumerate(_drawing_lines)
                                    if 'One broad folded shirt front bridges' in line)


class _AuthoredCanvas(native_canvas.Canvas):
    """Read the V1 drawing's retained semantic warp domains."""
    def _emit(self, triangles, color, matrix, clips, name):
        obj = super()._emit(triangles, color, matrix, clips, name)
        if obj is None:
            return None
        current = inspect.currentframe().f_back
        domain = None; callsite = None
        try:
            while current:
                filename = Path(current.f_code.co_filename).name
                if filename == 'head_native.py':
                    domain = 'head'
                if current.f_code.co_name == 'draw_character':
                    callsite = current.f_lineno
                    if domain is None:
                        if callsite < _LOWER_ART_END:
                            centre = sum(v.co.x for v in obj.data.vertices)/len(obj.data.vertices)
                            domain = 'leg_l' if centre < 462. else 'leg_r'
                        else:
                            group = current.f_locals.get('warp_group', 'torso')
                            domain = {'left': 'arm_l', 'right': 'arm_r'}.get(group, 'body')
                    break
                current = current.f_back
        finally:
            del current
        if domain not in DOMAINS:
            raise RuntimeError('Unclassified V1 clean-up surface')
        obj['gravity_art_anatomical_domain'] = domain
        obj['gravity_v1_art_callsite_line'] = callsite or 0
        return obj


def _project(camera, point):
    right, up, forward = basis(camera)
    delta = Vector(point)-camera.location
    depth = delta.dot(forward)
    if depth <= 0:
        raise ValueError('Hybrid support behind design camera')
    focal = 960.*camera.data.lens/camera.data.sensor_width
    return Vector((480.+focal*delta.dot(right)/depth,
                   270.-focal*delta.dot(up)/depth)), depth


def _design_camera(scene):
    data = bpy.data.cameras.new('V1HybridDesignCamera')
    obj = bpy.data.objects.new('V1HybridDesignCamera', data)
    scene.collection.objects.link(obj)
    data.type = 'PERSP'; data.sensor_fit = 'HORIZONTAL'; data.sensor_width = 36.
    data.lens = BASE_LENS
    obj.location = BASE_POSITION
    obj.rotation_euler = (BASE_TARGET-obj.location).to_track_quat('-Z', 'Y').to_euler()
    obj['gravity_role'] = 'construction_only_camera_not_a_flat_render_layer'
    return obj


def _barycentric(point, triangle):
    a, b, c = (Vector(q) for q in triangle)
    point = Vector(point)
    denominator = (b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y)
    if abs(denominator) < 1.e-12:
        raise ValueError('Degenerate source triangle')
    wa = ((b.y-c.y)*(point.x-c.x)+(c.x-b.x)*(point.y-c.y))/denominator
    wb = ((c.y-a.y)*(point.x-c.x)+(a.x-c.x)*(point.y-c.y))/denominator
    return wa, wb, 1.-wa-wb


def _nearest(point, a, b):
    direction = b-a
    t = max(0., min(1., (point-a).dot(direction)/max(1.e-10, direction.length_squared)))
    return a+direction*t, t


def _support_data(actor, design_camera, frame):
    """Read both the actual bone pose and the V1 authored pose controls.

    The source clean-up is a corrective design on the authored 3D pose.
    Any actual rig delta is projected before binding, and is also active
    afterwards through the Armature modifier. The rig is never decoration.
    """
    rig = actor['rig']
    targets = _rise_targets(frame)
    authored, markers, residuals = _skeleton(targets)
    for side in ('l', 'r'):
        _hand_bones(authored, markers, side, targets['hand_curl'], 'rise')
    definitions = []
    for name, radius, sigma in SUPPORT:
        pb = rig.pose.bones[name]
        if name == 'head':
            actual_a = actual_b = rig.matrix_world@pb.head
            wanted_a = wanted_b = Vector(markers['head'])
        else:
            actual_a, actual_b = rig.matrix_world@pb.head, rig.matrix_world@pb.tail
            wanted_a, wanted_b = authored[name][:2]
        aa, da = _project(design_camera, actual_a)
        ab, db = _project(design_camera, actual_b)
        wa, dwa = _project(design_camera, wanted_a)
        wb, dwb = _project(design_camera, wanted_b)
        definitions.append({'bone': name, 'radius': radius, 'sigma': sigma,
                            'a': aa, 'b': ab, 'da': da, 'db': db,
                            'wanted_a': wa, 'wanted_b': wb,
                            'actual_a': actual_a, 'actual_b': actual_b})
    return definitions


def _field(point, definitions):
    """Smooth anatomical depth and semantic weights at one design point."""
    point = Vector(point)
    scored = []
    for item in definitions:
        near, t = _nearest(point, item['wanted_a'], item['wanted_b'])
        distance = (point-near).length
        energy = (distance/item['sigma'])**2
        # Exponential weights keep nearby controls coherent without an
        # anonymous closest-union surface or a single actor-wide plane.
        weight = math.exp(-.5*min(energy, 80.))
        actual = item['a'].lerp(item['b'], t)
        displacement = actual-near
        depth = item['da']+(item['db']-item['da'])*t
        depth -= item['radius']*math.exp(-.5*energy)
        scored.append((weight, item['bone'], depth, displacement))
    scored.sort(reverse=True, key=lambda q: q[0])
    # Limited local influence avoids a far limb carrying the whole head.
    chosen = scored[:4]
    total = sum(q[0] for q in chosen)
    if total < 1.e-15:
        raise ValueError('Unsupported drawing point')
    weights = {name: weight/total for weight, name, depth, delta in chosen}
    depth = sum(weight*depth for weight, name, depth, delta in chosen)/total
    displacement = sum((delta*weight for weight, name, depth, delta in chosen), Vector((0., 0.)))/total
    return depth, weights, displacement


def _support_grid(definitions, design_camera):
    x0, y0, x1, y1 = BOUNDS
    nx, ny = math.ceil((x1-x0)/GRID), math.ceil((y1-y0)/GRID)
    points = {}
    forward = basis(design_camera)[2]
    for iy in range(ny+1):
        for ix in range(nx+1):
            point = Vector((x0+ix*GRID, y0+iy*GRID))
            depth, weights, delta = _field(point, definitions)
            projected = point+delta
            world = ray_plane(design_camera, projected.x, projected.y,
                              design_camera.location+forward*depth, forward)
            points[ix, iy] = {'xy': point, 'world': world, 'weights': weights,
                              'depth': depth, 'delta': delta}
    cells = {}
    for iy in range(ny):
        for ix in range(nx):
            q = [points[ix, iy], points[ix+1, iy], points[ix+1, iy+1], points[ix, iy+1]]
            cells[ix, iy] = [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    return cells, points


def _candidate_cells(triangle, cells):
    x0, y0, x1, y1 = BOUNDS
    minimum_x, minimum_y, maximum_x, maximum_y = native_canvas._bounds(triangle)
    if minimum_x < x0-1.e-5 or minimum_y < y0-1.e-5 or maximum_x > x1+1.e-5 or maximum_y > y1+GRID+1.e-5:
        raise ValueError('Source art leaves declared hybrid support bounds')
    i0 = max(0, math.floor((minimum_x-x0)/GRID))
    i1 = math.floor((maximum_x-x0)/GRID)
    j0 = max(0, math.floor((minimum_y-y0)/GRID))
    j1 = math.floor((maximum_y-y0)/GRID)
    for j in range(j0, j1+1):
        for i in range(i0, i1+1):
            for support in cells.get((i, j), ()):
                yield support


def _skin_inverse(rig, point, weights, skin):
    matrix = Matrix(((0.,)*4,)*4)
    for name, weight in weights.items():
        matrix += skin[name]*weight
    determinant = abs(matrix.to_3x3().determinant())
    guarded = False
    if determinant < .08:
        # Opposing bones at a folded elbow can make an equal LBS blend
        # singular. Keep one anatomical owner over the corrective seam;
        # never invert an almost-zero matrix and hide enormous bind points.
        owner = max(weights, key=weights.get); previous = weights[owner]
        rest = max(1.e-12, 1.-previous)
        adjusted = {name: weight*.25/rest for name, weight in weights.items() if name != owner}
        adjusted[owner] = .75 if adjusted else 1.
        weights.clear(); weights.update(adjusted)
        matrix = Matrix(((0.,)*4,)*4)
        for name, weight in weights.items():
            matrix += skin[name]*weight
        determinant = abs(matrix.to_3x3().determinant()); guarded = True
    if determinant < .08:
        raise ValueError('Ill-conditioned hybrid anatomical skin after semantic owner guard')
    local = rig.matrix_world.inverted()@point
    return matrix.inverted()@local, determinant, guarded


def _semantic_weights(point, definitions, domain):
    allowed = set(DOMAINS[domain])
    selected = [item for item in definitions if item['bone'] in allowed]
    return _field(point, selected)[1]


def _lift_object(obj, actor, camera, cells, frame, definitions):
    """Clip native art against common support facets and retain every UV."""
    rig = actor['rig']
    original = obj.data
    uv_names = [layer.name for layer in original.uv_layers]
    vertices, faces, weights, uv_rows, source_xy = [], [], [], [], []
    skin = {item[0]: rig.pose.bones[item[0]].matrix@rig.data.bones[item[0]].matrix_local.inverted() for item in SUPPORT}
    determinant_min = 1.
    order = int(obj.get('canvas_order', 0))
    maximum_projection_error = 0.
    source_area = 0.; retained_area = 0.
    guarded_vertices = 0; maximum_bind_coordinate = 0.
    domain = obj['gravity_art_anatomical_domain']
    for poly in original.polygons:
        if len(poly.vertices) != 3:
            raise ValueError('Native art output is not triangulated')
        triangle = [(original.vertices[i].co.x, -original.vertices[i].co.y) for i in poly.vertices]
        if abs(native_canvas._area(triangle)) < 1.e-9:
            continue
        source_area += abs(native_canvas._area(triangle))
        old_uv = {name: [original.uv_layers[name].data[index].uv.copy() for index in poly.loop_indices]
                  for name in uv_names}
        for support in _candidate_cells(triangle, cells):
            polygon = native_canvas._clip_convex(triangle, [tuple(q['xy']) for q in support])
            if len(polygon) < 3 or abs(native_canvas._area(polygon)) < 1.e-9:
                continue
            normal = (support[1]['world']-support[0]['world']).cross(support[2]['world']-support[0]['world']).normalized()
            for n in range(1, len(polygon)-1):
                clipped = (polygon[0], polygon[n], polygon[n+1])
                retained_area += abs(native_canvas._area(list(clipped)))
                face = []
                for point in clipped:
                    bary = _barycentric(point, [q['xy'] for q in support])
                    delta = sum((q['delta']*w for q, w in zip(support, bary)), Vector((0., 0.)))
                    projected = Vector(point)+delta
                    world = ray_plane(camera, projected.x, projected.y, support[0]['world'], normal)
                    # Equal support facets, with tiny native painter order.
                    view_ray = (world-camera.location).normalized()
                    world -= view_ray*(order*LAYER_SEPARATION)
                    # Original semantic art domains prevent a hand from
                    # inheriting a nearby projected knee's skin weights.
                    wm = _semantic_weights(point, definitions, domain)
                    bind, determinant, guarded = _skin_inverse(rig, world, wm, skin)
                    determinant_min = min(determinant_min, determinant)
                    guarded_vertices += int(guarded)
                    maximum_bind_coordinate = max(maximum_bind_coordinate, max(abs(value) for value in bind))
                    face.append(len(vertices)); vertices.append(bind); weights.append(wm); source_xy.append(tuple(projected))
                    original_bary = _barycentric(point, triangle)
                    uv_rows.append({name: sum((uv*w for uv, w in zip(values, original_bary)), Vector((0., 0.)))
                                    for name, values in old_uv.items()})
                    reconstructed = _project(camera, world)[0]
                    maximum_projection_error = max(maximum_projection_error, (reconstructed-projected).length)
                faces.append(tuple(face))
    mesh = bpy.data.meshes.new(original.name+'SkinnedDepth')
    mesh.from_pydata([tuple(p) for p in vertices], [], faces); mesh.update()
    for material in original.materials:
        mesh.materials.append(material)
    for name in uv_names:
        layer = mesh.uv_layers.new(name=name)
        for loop in mesh.loops:
            layer.data[loop.index].uv = uv_rows[loop.vertex_index][name]
    obj.data = mesh
    if original.users == 0:
        bpy.data.meshes.remove(original)
    obj.matrix_world = Matrix.Identity(4)
    obj.parent = rig; obj.matrix_parent_inverse = Matrix.Identity(4)
    groups = {}
    for index, wm in enumerate(weights):
        for name, weight in wm.items():
            if name not in groups:
                groups[name] = obj.vertex_groups.new(name=name)
            groups[name].add([index], weight, 'REPLACE')
    arm = obj.modifiers.new('V1 genuine skeletal illustration deformation', 'ARMATURE')
    arm.object = rig; arm.use_deform_preserve_volume = False
    obj['gravity_hybrid_version'] = VERSION
    obj['gravity_geometry_role'] = 'V1_illustration_surface_bound_to_3D_skeleton'
    obj['gravity_source_frame'] = int(frame)
    obj['gravity_raster_inputs'] = 0
    obj['gravity_reference_pixels'] = 0
    obj['gravity_source_art_module'] = 'gravity/character_native.py'
    obj['gravity_source_art_lineage'] = 'V1 R11 + R10C + R10D shared head control + R10E common garment section'
    obj['gravity_native_uv_layers_preserved'] = uv_names
    for name in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'):
        if hasattr(obj, name):
            setattr(obj, name, False)
    return {'object': obj.name, 'vertices': len(vertices), 'triangles': len(faces),
            'minimum_inverse_skin_determinant': determinant_min,
            'projection_error_design_pixels': maximum_projection_error,
            'source_area_design_pixels2': source_area,
            'retained_area_design_pixels2': retained_area,
            'relative_area_error': abs(retained_area-source_area)/max(source_area, 1.e-9),
            'anatomical_domain': domain, 'guarded_skin_vertices': guarded_vertices,
            'maximum_absolute_bind_coordinate_m': maximum_bind_coordinate,
            'uv_layers': uv_names, 'source_xy': source_xy}


def build_frame(scene, actor, frame, design_camera=None):
    """Build one pose-corrected native illustration on actual rig depth."""
    if not 8058 <= frame <= 8117:
        raise ValueError('Hybrid clean-up support is authored only for RISE8058–8117')
    if actor['current_frame'] != frame or actor['current_shot'] != 'rise':
        raise ValueError('Pose the actual actor at this source frame before art construction')
    camera = design_camera or _design_camera(scene)
    definitions = _support_data(actor, camera, frame)
    cells, grid_points = _support_grid(definitions, camera)
    canvas = _AuthoredCanvas((0, 0, 960, 540), 2,
                                  name=f'V1HybridRise_F{frame:06d}', scene=scene)
    _, controls = wide_layout(frame)
    # The head construction point is obtained from the shared 3D target,
    # while the R11 design radius remains the approved illustration gauge.
    _, expected_markers, _ = _skeleton(_rise_targets(frame))
    head_xy, _ = _project(camera, expected_markers['head'])
    controls['Skull'] = (head_xy.x, head_xy.y, controls['Skull'][2])
    draw_character(canvas, frame, controls)
    stats = canvas.finalize()
    if stats['render_layers'] or stats['opacity_groups']:
        raise RuntimeError('Hybrid art must remain in the real shared scene depth pass')
    objects = [obj for obj in canvas.collection.all_objects if obj.type == 'MESH']
    details = [_lift_object(obj, actor, camera, cells, frame, definitions) for obj in objects]
    depths = [q['depth'] for q in grid_points.values()]
    receipt = {'version': VERSION, 'frame': frame, 'source_frame_range': [8058, 8117],
               'native_art_objects': len(objects), 'native_art_triangles_before': stats['triangles'],
               'native_art_triangles_after': sum(row['triangles'] for row in details),
               'native_art_vertices_after': sum(row['vertices'] for row in details),
               'bone_count': len(actor['rig'].data.bones), 'skinned_art_objects': len(objects),
               'support_grid_spacing_design_pixels': GRID,
               'support_depth_range_m': [min(depths), max(depths)],
               'support_depth_span_m': max(depths)-min(depths),
               'max_reprojection_error_design_pixels': max(row['projection_error_design_pixels'] for row in details),
               'max_relative_art_area_error': max(row['relative_area_error'] for row in details),
               'minimum_inverse_skin_determinant': min(row['minimum_inverse_skin_determinant'] for row in details),
               'guarded_skin_vertices': sum(row['guarded_skin_vertices'] for row in details),
               'maximum_absolute_bind_coordinate_m': max(row['maximum_absolute_bind_coordinate_m'] for row in details),
               'semantic_art_domains': {name: sum(row['anatomical_domain'] == name for row in details) for name in DOMAINS},
               'source_art_modified': True,
               'source_art_lineage': 'V1 R11 + R10C + R10D shared head control + R10E common garment section',
               'source_art_correction_receipt': 'qa/r10e_integrated_native.json',
               'isolated_art_candidate': 'research/rise_art_r10e/candidate_receipt.json',
               'isolated_head_candidate': 'research/rise_head_motion_r10d/candidate_receipt.json',
               'reference_pixels': 0, 'raster_inputs': 0,
               'status': 'NATIVE_HYBRID_CANDIDATE_NOT_VISUAL_APPROVAL',
               'limits': ['V1 R11 + R10E authored art is confined to this shot and its modest camera motion.',
                          'Support depth is inferred; a large novel camera rotation needs a new drawing/view.',
                          'Rig-edit response, actual room occlusion and source-frame clips require verification.']}
    return {'objects': objects, 'collection': canvas.collection, 'receipt': receipt,
            'details': details, 'design_camera': camera}


def visibility_keys(objects, frame, first, last):
    for obj in objects:
        for f, hidden in ((first-1, True), (frame-1, True), (frame, False), (frame+1, True), (last+1, True)):
            obj.hide_render = hidden; obj.hide_viewport = hidden
            obj.keyframe_insert(data_path='hide_render', frame=f)
            obj.keyframe_insert(data_path='hide_viewport', frame=f)
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'CONSTANT'


def hide_support_from_camera(scene, actor):
    """The skinned construction remains available for room/shadow support."""
    owned = set(actor['objects'])
    # Ownership is semantic, not a name prefix. The retained face module
    # names its surfaces GravityFace_* and its crown GravityHeadCurl.
    # Testing only Face* left a second expression visible over the art.
    owned |= {child for obj in tuple(owned) for child in obj.children_recursive
              if not child.get('gravity_hybrid_version')}
    owned |= {obj for obj in scene.objects if obj.get('gravity_face_version')
              or obj.get('gravity_outline_source') in {q.name for q in actor['objects']}}
    for obj in owned:
        obj.visible_camera = False
        obj['gravity_role_in_hybrid'] = 'hidden_camera_3D_pose_shadow_contact_support'
    # Freestyle must not draw the camera-hidden construction hands over art.
    scene.render.use_freestyle = False
    visible_features = [obj.name for obj in scene.objects
                        if obj.get('gravity_face_version') and obj.visible_camera]
    if visible_features:
        raise RuntimeError('Construction facial features remain camera-visible: '+','.join(visible_features))
    return {'camera_hidden_objects': len(owned), 'rig_retained': actor['rig'].name,
            'camera_hidden_facial_objects': sum(bool(obj.get('gravity_face_version')) for obj in owned),
            'shadow_support_retained': True, 'head_and_limbs_bound_to_art': True}


def source_identity():
    gravity = Path(native_canvas.__file__).resolve().parent
    paths = [gravity/'character_native.py', gravity/'head_native.py', gravity/'native_canvas.py',
             gravity/'rise_head_track.py', Path(__file__)]
    return {path.relative_to(gravity).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}


def bake_illustration(scene, camera, actor, frames, pose_callback=None):
    """Build requested native art states after the caller has baked the rig.

    ``frames`` may be only the three risk keys. The receipt then explicitly
    rejects any full-shot animation claim. ``pose_callback(frame)`` may be
    the driver's existing scene setter; otherwise this function sets the
    actual RISE pose itself. Geometry, not source images, is embedded.
    """
    from .character import set_pose
    source_frames = sorted(set(int(frame) for frame in frames))
    if not source_frames or source_frames[0] < 8058 or source_frames[-1] > 8117:
        raise ValueError('Native V1 hybrid art is scoped to F8058–8117')
    started = time.monotonic(); states = {}; design = None
    for frame in source_frames:
        scene.frame_set(frame)
        if pose_callback is not None:
            pose_callback(frame)
        else:
            set_pose(actor, frame, 'rise')
        bpy.context.view_layer.update()
        root = actor['rig'].matrix_world.copy()
        expected_head = Vector(_rise_targets(frame)['head'])
        world_head = root@actor['rig'].pose.bones['head'].head
        root_error = max(abs(root[r][c]-float(r == c)) for r in range(4) for c in range(4))
        if root_error > 1.e-6 or (world_head-expected_head).length > 1.e-5:
            raise RuntimeError(f'RISE source root/world pose mismatch before art bake F{frame}')
        state = build_frame(scene, actor, frame, design_camera=design)
        design = state['design_camera']
        visibility_keys(state['objects'], frame, source_frames[0], source_frames[-1])
        states[frame] = {'objects': state['objects'], 'receipt': state['receipt'],
                         'expected_root': [list(row) for row in root], 'expected_head': list(world_head)}
    hidden = hide_support_from_camera(scene, actor)
    full_shot = source_frames == list(range(8058, 8118))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mib = peak/(1024.*1024.) if sys.platform == 'darwin' else peak/1024.
    receipt = {'version': VERSION, 'profile': 'V1_HYBRID_ILLUSTRATION',
               'source_frames': source_frames, 'art_animation_scope': 'FULL_60_FRAME_SHOT' if full_shot else 'RISK_KEYS_ONLY',
               'full_art_animation_complete': full_shot, 'full_scene_animation_complete': False,
               'objects': sum(len(row['objects']) for row in states.values()),
               'vertices': sum(row['receipt']['native_art_vertices_after'] for row in states.values()),
               'triangles': sum(row['receipt']['native_art_triangles_after'] for row in states.values()),
               'build_seconds': time.monotonic()-started, 'process_peak_rss_mib': peak_mib,
               'hidden_support': hidden, 'reference_pixels': 0, 'image_inputs': 0,
               'source_identity': source_identity(),
               'frames': {frame: row['receipt'] for frame, row in states.items()},
               'status': 'CANDIDATE_REQUIRES_ACTUAL_GITHUB_IMAGE_AND_MOTION_QA'}
    result = {'states': states, 'actor': actor, 'receipt': receipt, 'design_camera': design}
    actor['hybrid_illustration'] = result
    actor['surface_receipts']['hybrid_illustration'] = receipt
    scene.frame_set(source_frames[0]); bpy.context.view_layer.update()
    return result


def verify_native_animation(state, scene):
    """Check native root/world head and exact art-state visibility only."""
    rig = state['actor']['rig']; result = []
    for frame, row in state['states'].items():
        scene.frame_set(frame); bpy.context.view_layer.update()
        root_error = max(abs(rig.matrix_world[r][c]-row['expected_root'][r][c]) for r in range(4) for c in range(4))
        head_error = (rig.matrix_world@rig.pose.bones['head'].head-Vector(row['expected_head'])).length
        if root_error > 1.e-6 or head_error > 1.e-5:
            raise RuntimeError(f'Hybrid native animation root/world head mismatch F{frame}')
        if any(obj.hide_render for obj in row['objects']):
            raise RuntimeError(f'Native art state missing at F{frame}')
        if any(not obj.hide_render for other_frame, other in state['states'].items()
               if other_frame != frame for obj in other['objects']):
            raise RuntimeError(f'Native art states mixed at F{frame}')
        if any(obj.visible_camera for obj in scene.objects if obj.get('gravity_face_version')):
            raise RuntimeError(f'Construction facial features are visible over hybrid art at F{frame}')
        result.append({'frame': frame, 'root_matrix_max_error': root_error,
                       'world_head_error_m': head_error, 'visible_art_objects': len(row['objects'])})
    state['receipt']['native_animation_checks'] = result
    return result
