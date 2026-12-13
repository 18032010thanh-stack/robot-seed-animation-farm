"""CUP R10D construction candidate derived from the retained V1 cage.

Shared topology is constructed from the actual V1 pose controls and baked
as native armature/shape keys by family.py. No primitive union, remesh,
reference images, screen coordinates or rendering. The palm and all five
digits share boundary vertices; no detached skin hides a failed junction.
"""
from __future__ import annotations

import math
import time
from collections import Counter, defaultdict

import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree


from research.cup_construction_r10d.sweep import frame as sweep_frame, tangents, sample, transport

VERSION = 'R10E_FIXED_ROOT_CHART_BUFFER_CAPABLE_HAND_1'


def _ease(t):
    t = max(0., min(1., t))
    return t*t*(3.-2.*t)


def _normalized(values):
    values = {k: max(0., float(v)) for k, v in values.items() if v > 1.e-9}
    total = sum(values.values())
    if total <= 0.:
        raise RuntimeError('Unweighted anatomical cage vertex')
    return {k: v/total for k, v in values.items()}


def _frame(axis, preferred):
    y = Vector(axis).normalized()
    x = Vector(preferred)-y*Vector(preferred).dot(y)
    if x.length < 1.e-8:
        x = Vector((0., 1., 0.))-y*y.y
    x.normalize()
    z = x.cross(y).normalized()
    return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))


def build_connected_hand(arm, rig, collection, material, suffix,
                         wrist, elbow, hand_basis, finger_specs,
                         palm_length=.065, surface_support=None, return_buffers=False):
    """Consume an open-ended 20-section arm and append an explicit hand.

    The input arm may still have its end cap; that cap alone is discarded.
    Finger specs and all rest bones are used verbatim. Geometry is authored
    in the hand/forearm frame, not a camera frame. The final mesh includes
    semantic volar pad groups for evaluated-surface contact diagnostics.
    """
    started = time.monotonic()
    wrist, elbow = Vector(wrist), Vector(elbow)
    axis = (wrist-elbow).normalized()
    forearm_length = (wrist-elbow).length
    basis = hand_basis.copy()
    inv_basis = basis.transposed()
    arm_sides = 20
    if len(arm.data.vertices) % arm_sides:
        raise ValueError('R06 arm cage requires 20-vertex section rings')
    final_ring = len(arm.data.vertices)-arm_sides
    final_ids = set(range(final_ring, len(arm.data.vertices)))
    names = {group.index: group.name for group in arm.vertex_groups}
    vertices, weights, semantic, faces, roles = [], [], [], [], []
    hand_name = 'hand.'+suffix
    fore_name = 'forearm.'+suffix
    twist_mid = 'forearm_twist_mid.'+suffix
    twist_end = 'forearm_twist_end.'+suffix

    def add_vertex(point, weight, groups=None):
        index = len(vertices)
        vertices.append(Vector(point))
        weights.append(_normalized(weight))
        semantic.append(dict(groups or {}))
        return index

    def add_face(ids, role):
        if len(set(ids)) != len(ids):
            raise RuntimeError('Repeated vertex in cage face')
        faces.append(tuple(ids))
        roles.append(role)

    # Retain the original arm sections, with a single rest-shape flattening
    # toward the wrist. It is a geometric profile, not a bone-length change.
    for vertex in arm.data.vertices:
        point = vertex.co.copy()
        progress = max(0., min(1., (point-elbow).dot(axis)/forearm_length))
        radial = point-(elbow+axis*((point-elbow).dot(axis)))
        taper = _ease((progress-.55)/.45)
        if not arm.get('gravity_wrist_profile_already_flattened'):
            point += basis.col[0]*(radial.dot(basis.col[0])*(-.0625*taper))
            point += basis.col[2]*(radial.dot(basis.col[2])*(-.442857142857*taper))
        weight = {names[g.group]: g.weight for g in vertex.groups
                  if names.get(g.group) in rig.data.bones}
        fore_weight = weight.pop(fore_name, 0.)
        if fore_weight:
            hand_blend = .5*_ease((progress-.82)/.18)
            weight[hand_name] = weight.get(hand_name, 0.)+fore_weight*hand_blend
            fore_weight *= 1.-hand_blend
            twist = _ease(progress)
            if twist < .5:
                weight[fore_name] = fore_weight*(1.-2.*twist)
                weight[twist_mid] = fore_weight*2.*twist
            else:
                weight[twist_mid] = fore_weight*(2.-2.*twist)
                weight[twist_end] = fore_weight*(2.*twist-1.)
        add_vertex(point, weight)
    removed_caps = 0
    for poly in arm.data.polygons:
        if set(poly.vertices) == final_ids:
            removed_caps += 1
            continue
        add_face(poly.vertices, 'arm')
    if removed_caps != 1:
        raise RuntimeError('Could not identify exactly one arm wrist cap')

    # Eight intervals across four metacarpal columns. The even columns are
    # web valleys; odd columns meet the retained proximal finger axes.
    finger_local = [[inv_basis@(Vector(p)-wrist) for p in spec[1]]
                    for spec in finger_specs[:4]]
    centers_x = [p[0].x for p in finger_local]
    starts_y = [p[0].y for p in finger_local]
    root_radius = [float(spec[2]) for spec in finger_specs[:4]]
    boundaries = [centers_x[0]-root_radius[0]]
    boundaries += [(a+b)*.5 for a, b in zip(centers_x, centers_x[1:])]
    boundaries += [centers_x[-1]+root_radius[-1]]
    columns = []
    for i in range(4):
        columns.extend((boundaries[i], centers_x[i]))
    columns.append(boundaries[-1])
    width = max(abs(x) for x in boundaries)
    row_fraction = (0., .24, .49, .73, 1.)
    row_half_width = (.048, .054, .066, .079, width)
    dorsal_depth = (.021, .018, .014, .011, .010)
    volar_depth = (.021, .019, .015, .012, .011)
    grid = {}
    transition_vertices = set()

    def root_y(column):
        if column % 2:
            return starts_y[column//2]
        adjacent = []
        if column > 0:
            adjacent.append(starts_y[column//2-1])
        if column < 8:
            adjacent.append(starts_y[column//2])
        return min(adjacent)-.012

    def palm_weight(row, column, at_root=False):
        tail = (.5, .20, 0., 0., 0.)[row]
        value = {hand_name: 1.-tail, twist_end: tail}
        if at_root:
            adjacent = ([column//2] if column % 2 else
                        [i for i in (column//2-1, column//2) if 0 <= i < 4])
            for index in adjacent:
                value[f'finger{index+1}.1.{suffix}'] = .16/len(adjacent)
            value[hand_name] -= .16
        return value

    def palm_point(row, column, depth_slot):
        endpoint_y = root_y(column)
        if endpoint_y <= 1.e-5:
            raise RuntimeError(f'Nonpositive palm-column endpoint: {suffix} column {column}: {endpoint_y}')
        # The first two transverse rows have a common physical Y. Their
        # X columns are ordered; widening between straight transverse
        # rows cannot fold. Once full width is reached, every remaining
        # column keeps exactly its root X and increases Y to its own web
        # or MCP endpoint. This is a discrete injective chart, not only
        # a continuous map approximated by overly coarse chord triangles.
        common_y = min(root_y(c) for c in range(9))
        y = (0., .24*common_y, .49*common_y,
             .49*common_y+.5*(endpoint_y-.49*common_y), endpoint_y)[row]
        widen = (0., .45, 1., 1., 1.)[row]
        if depth_slot == 1:
            wrist_x = -.045 if column == 0 else .045
        else:
            ring_id = 11+column if depth_slot == 0 else 9-column
            wrist_x = (inv_basis@(vertices[final_ring+ring_id]-wrist)).x
        x = wrist_x*(1.-widen)+columns[column]*widen
        u = max(-1., min(1., x/width))
        if column % 2:
            root_depth = finger_local[column//2][0].z
        else:
            adjacent = [i for i in (column//2-1, column//2) if 0 <= i < 4]
            root_depth = sum(finger_local[i][0].z for i in adjacent)/len(adjacent)
        center_depth = root_depth*(row/4.)**2
        if depth_slot == 1:
            z = 0.
        else:
            arch = .75+.25*(1.-u*u)
            if row == 4 and column % 2 == 0:
                arch *= .60
            z = (-dorsal_depth[row] if depth_slot == 0 else volar_depth[row])*arch
        center = wrist+basis@Vector((x, y, center_depth))
        # The shared MCP controls already carry the contact solution.
        # Dorsal and volar sheets use one midpoint and positive thickness.
        # No independent per-vertex ray shift may reverse this patch.
        return center+basis.col[2]*z

    for row in range(5):
        for column in range(9):
            for depth_slot in (0, 2):
                key = row, column, depth_slot
                if row == 0:
                    # Exact correspondence to the retained arm tail ring.
                    ring_id = 11+column if depth_slot == 0 else 9-column
                    grid[key] = final_ring+ring_id
                else:
                    groups = {'GravityPadPalm': 1.} if depth_slot == 2 and row in (2, 3) else {}
                    grid[key] = add_vertex(palm_point(row, column, depth_slot),
                                           palm_weight(row, column, row == 4), groups)
                    if row in (1, 4):
                        transition_vertices.add(grid[key])
        for column in (0, 8):
            key = row, column, 1
            if row == 0:
                grid[key] = final_ring+(10 if column == 0 else 0)
            else:
                grid[key] = add_vertex(palm_point(row, column, 1),
                                       palm_weight(row, column, row == 4))
    # Web-center vertices belong to the two neighboring ports. Sharing
    # this edge creates the valley, instead of four fingers on a palm cap.
    for column in (2, 4, 6):
        grid[4, column, 1] = add_vertex(palm_point(4, column, 1),
                                      palm_weight(4, column, True))
        transition_vertices.add(grid[4, column, 1])
    for row in range(4):
        for column in range(8):
            for depth_slot in (0, 2):
                # A resting opposed thumb emerges through the thenar
                # volar patch, not through a lateral window facing away
                # from its controls. The actual shared port is retained.
                thumb_patch_columns = (0, 1) if suffix == 'L' else (6, 7)
                if depth_slot == 2 and row in (1, 2) and column in thumb_patch_columns:
                    continue
                add_face((grid[row, column, depth_slot], grid[row, column+1, depth_slot],
                          grid[row+1, column+1, depth_slot], grid[row+1, column, depth_slot]),
                         'dorsal_palm' if depth_slot == 0 else 'volar_palm')
    thumb_column = 0 if suffix == 'L' else 8
    for column in (0, 8):
        for row in range(4):
            for depth_slot in (0, 1):
                add_face((grid[row, column, depth_slot], grid[row+1, column, depth_slot],
                          grid[row+1, column, depth_slot+1], grid[row, column, depth_slot+1]),
                         'palm_side')

    def connect(old, new, role):
        if len(old) != len(new):
            raise RuntimeError('Cage port size mismatch')
        for j in range(len(old)):
            k = (j+1) % len(old)
            add_face((old[j], new[j], new[k], old[k]), role)

    port_transitions=[]
    def append_digit(port, spec, index, thumb=False):
        bone_names, source_points, radius = spec
        points = [Vector(p) for p in source_points]
        # Port order is semantic and constant across every source frame.
        # Only the opposite side thumb uses reversed topology, not a
        # pose-dependent projected-area heuristic.
        port_center = sum((vertices[i] for i in port), Vector())/len(port)
        normal = Vector()
        for j in range(8):
            normal += (vertices[port[j]]-port_center).cross(vertices[port[(j+1)%8]]-port_center)
        if normal.length < 1.e-9:
            raise RuntimeError('Collapsed digit port')
        initial_axis = -normal.normalized() if thumb else (points[1]-points[0]).normalized()
        # The thenar port supplies the thumb's skin boundary. Its authored
        # joint controls remain real V1 bones, not a disconnected surface.
        bridge = False
        # A finger MCP is the forward apex of a scalloped web port; its
        # centroid is behind that apex. Starting its first section at the
        # centroid sends the dorsal root backwards through the palm.
        # Keep the actual authored MCP for fingers. The thenar thumb
        # starts at its shared volar patch centre.
        if thumb:
            points = [port_center]+points[1:]
        knot_axes = tangents(points, first=initial_axis)
        first_frame = sweep_frame(initial_axis, basis.col[0] if not thumb else basis.col[1])
        projected = [vertices[i]-port_center for i in port]
        xy = [(p.dot(first_frame.col[0]), p.dot(first_frame.col[2])) for p in projected]
        sine = sum(math.sin(math.atan2(z,x)-j*math.pi/4.) for j,(x,z) in enumerate(xy))
        cosine = sum(math.cos(math.atan2(z,x)-j*math.pi/4.) for j,(x,z) in enumerate(xy))
        phase = math.atan2(sine,cosine) if thumb else 5.*math.pi/4.
        port_offsets = [first_frame.transposed() @ p for p in projected]
        rows, axes = [], [initial_axis]
        for curve_segment in range(len(points)-1):
            segment = max(0, curve_segment-int(bridge))
            fractions = (.12,.34,.64,.85,1.) if segment == 0 else (.12,.32,.60,.84,1.)
            if segment == 2:
                fractions = (.12,.32,.60,.84,.94)
            for t in fractions:
                center, axis = sample(points,knot_axes,curve_segment,t)
                rows.append((curve_segment,segment,t,center)); axes.append(axis)
        frames = transport(axes,first_frame)[1:]
        # Build a ruled patch to the first section entirely beyond the
        # port plane. Rotating each partially formed ring independently
        # cuts a corner through the neighbouring palm sheet. Matching
        # corresponding boundary vertices in world space avoids that.
        port_plane = max((vertices[i]-port_center).dot(initial_axis) for i in port)
        port_target, port_target_t = None, None
        for row, section_frame in zip(rows,frames):
            curve_segment, segment, t, center = row
            if curve_segment != 0 or t < .34:
                continue
            radius_here=radius*(1.-.12*(segment+t)/3.)
            ring=[]
            for j in range(8):
                angle=phase+j*math.pi/4.; sine=math.sin(angle)
                ring.append(center+section_frame.col[0]*(radius_here*math.cos(angle))+
                            section_frame.col[2]*(radius_here*sine*(.42 if sine<0. else .50)))
            if min((p-port_center).dot(initial_axis) for p in ring)>port_plane+.001:
                port_target,port_target_t=ring,t
                break
        if port_target is None:
            raise RuntimeError(f'Digit does not leave its authored port plane: {suffix} {index}')
        port_transitions.append({'digit':index,'fraction':port_target_t,
            'minimum_plane_clearance_m':min((p-port_center).dot(initial_axis) for p in port_target)-port_plane})
        old = port
        for (curve_segment,segment,t,center), frame in zip(rows,frames):
            in_bridge = bridge and curve_segment == 0
            progress = 0. if in_bridge else (segment+t)/3.
            r = radius*(1.-.12*progress)
            if segment == 2 and t > .60:
                r *= math.sqrt(max(.04,1.-((t-.60)/.40)**2))
            weight = {bone_names[segment]:1.}
            if segment > 0 and t < .25:
                blend=.5*(1.-t/.25)
                weight={bone_names[segment]:1.-blend,bone_names[segment-1]:blend}
            if segment < 2 and t > .75:
                blend=.5*((t-.75)/.25)
                weight={bone_names[segment]:1.-blend,bone_names[segment+1]:blend}
            if in_bridge:
                weight={hand_name: .75-.50*t, bone_names[0]: .25+.50*t}
            elif segment == 0 and t < .38:
                digit=.25+.75*_ease(t/.38)
                weight={k:v*digit for k,v in weight.items()}; weight[hand_name]=1.-digit
            current=[]
            for j in range(8):
                theta=phase+j*math.pi/4.
                sin_theta=math.sin(theta)
                depth_scale=.42 if sin_theta<0. else .50
                offset=Vector((r*math.cos(theta),0.,r*sin_theta*depth_scale))
                if bridge and curve_segment == 0:
                    # Ordered correspondence from each authored port
                    # vertex to its transported section, with C1 blending.
                    offset=port_offsets[j].lerp(offset,_ease(t))
                point=center+frame@offset
                # Every port needs an ordered opening transition. At the
                # packed MCP chart an immediate full-radius section is
                # wider than its neighbour spacing by up to 0.55 mm.
                # Continue the actual shared web boundary to the first
                # valid full section, without moving joints or shrinking
                # any declared finger radius. The former thumb-only
                # branch left the same construction defect in fingers.
                if curve_segment == 0 and t <= port_target_t:
                    point=vertices[port[j]].lerp(port_target[j],t/port_target_t)
                groups={}
                if sin_theta>.30:
                    groups['GravityPadThumb' if thumb else f'GravityPadFinger{index}']=1.
                vertex=add_vertex(point,weight,groups); current.append(vertex)
                if segment==0 and t<.25:transition_vertices.add(vertex)
            connect(old,current,'thumb' if thumb else f'finger{index}')
            old=current
        tip=add_vertex(points[-1],{bone_names[-1]:1.},
                       {'GravityPadThumb' if thumb else f'GravityPadFinger{index}':.5})
        for j in (0,2,4,6):
            add_face((old[j],old[(j+1)%8],old[(j+2)%8],tip),
                     'thumb_tip' if thumb else f'finger{index}_tip')

    for index in range(4):
        j = index*2
        port = [grid[4, j, 0], grid[4, j+1, 0], grid[4, j+2, 0],
                grid[4, j+2, 1], grid[4, j+2, 2], grid[4, j+1, 2],
                grid[4, j, 2], grid[4, j, 1]]
        append_digit(port, finger_specs[index], index+1)
    c = 0 if suffix == 'L' else 6
    thumb_port = [grid[1, c, 2], grid[2, c, 2], grid[3, c, 2],
                  grid[3, c+1, 2], grid[3, c+2, 2], grid[2, c+2, 2],
                  grid[1, c+2, 2], grid[1, c+1, 2]]
    thumb_name = finger_specs[4][0][0]
    for index in thumb_port:
        weights[index] = _normalized({**{k: v*.85 for k, v in weights[index].items()},
                                      thumb_name: .15})
        transition_vertices.add(index)
    append_digit(thumb_port, finger_specs[4], 5, thumb=True)

    # Only tagged transition vertices diffuse. Centers of phalanges, palm,
    # and arm sections remain explicit Dirichlet weight anchors.
    neighbors = defaultdict(set)
    for ids in faces:
        for a, b in zip(ids, ids[1:]+ids[:1]):
            neighbors[a].add(b)
            neighbors[b].add(a)
    for _ in range(2):
        following = [dict(w) for w in weights]
        for i in transition_vertices:
            linked = neighbors[i]
            if not linked:
                continue
            allowed = set(weights[i])
            values = {k: v*.85 for k, v in weights[i].items()}
            for j in linked:
                for key, value in weights[j].items():
                    if key in allowed:
                        values[key] = values.get(key, 0.)+.15*value/len(linked)
            following[i] = _normalized(values)
        weights = following

    # Remove the unused interior of the omitted thumb port, never an
    # anatomical disconnected component. The cage topology is explicit.
    used = sorted({i for face in faces for i in face})
    remap = {old: new for new, old in enumerate(used)}
    vertices = [vertices[i] for i in used]
    weights = [weights[i] for i in used]
    semantic = [semantic[i] for i in used]
    faces = [tuple(remap[i] for i in face) for face in faces]
    if return_buffers:
        all_weights = [{**w, **s} for w, s in zip(weights, semantic)]
        return {'points': vertices, 'faces': faces, 'weights': weights,
                'all_weights': all_weights, 'regions': roles,'port_transitions':port_transitions}
    mesh = bpy.data.meshes.new('GravityArmHand.'+suffix+'Mesh')
    mesh.from_pydata([tuple(v) for v in vertices], [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    nonmanifold = sum(not edge.is_manifold for edge in bm.edges)
    signed_volume = bm.calc_volume(signed=True)
    if signed_volume < 0.:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    if nonmanifold:
        raise RuntimeError(f'Explicit hand cage has {nonmanifold} nonmanifold edges')
    euler = len(mesh.vertices)-len(mesh.edges)+len(mesh.polygons)
    if euler != 2:
        raise RuntimeError(f'Explicit hand cage must be genus zero; Euler={euler}')
    obj = bpy.data.objects.new('GravityArmHand.'+suffix, mesh)
    collection.objects.link(obj)
    obj.parent = rig
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.data.materials.append(material)
    groups = {}
    for index, weight in enumerate(weights):
        for key, value in weight.items():
            if key not in rig.data.bones:
                raise RuntimeError('Cage references missing bone '+key)
            if key not in groups:
                groups[key] = obj.vertex_groups.new(name=key)
            groups[key].add([index], value, 'REPLACE')
        for key, value in semantic[index].items():
            if key not in groups:
                groups[key] = obj.vertex_groups.new(name=key)
            groups[key].add([index], value, 'REPLACE')
    for poly in mesh.polygons:
        poly.use_smooth = True
    face_role = mesh.attributes.new('gravity_surface_region', 'INT', 'FACE')
    role_ids = {role: i for i, role in enumerate(dict.fromkeys(roles))}
    for i, role in enumerate(roles):
        face_role.data[i].value = role_ids[role]
    deform = obj.modifiers.new('GravityArmature', 'ARMATURE')
    deform.object = rig
    deform.use_deform_preserve_volume = False
    subdivision = obj.modifiers.new('Anatomical cage subdivision', 'SUBSURF')
    subdivision.subdivision_type = 'CATMULL_CLARK'
    subdivision.levels = 1
    subdivision.render_levels = 1
    obj['gravity_geometry_role'] = 'connected_arm_palm_webbing_five_digits'
    obj['gravity_skin_build'] = VERSION
    obj['gravity_outline_method'] = 'native_visible_contour_no_inflated_hull'
    obj['gravity_outline_thickness_hint'] = .022
    obj['gravity_closed_skin_euler_characteristic'] = euler
    obj['gravity_reference_image_inputs'] = 0
    obj['gravity_visual_status'] = 'PRIVATE_CANDIDATE_NOT_RENDERED'
    obj['gravity_build_seconds'] = time.monotonic()-started
    obj['gravity_base_vertex_count'] = len(mesh.vertices)
    obj['gravity_base_face_count'] = len(mesh.polygons)
    obj['gravity_hand_ports'] = 5
    obj['gravity_diffusion_steps'] = 2
    obj['gravity_diffusion_transition_vertices'] = len(transition_vertices)
    obj['gravity_surface_region_names'] = list(role_ids)
    old_mesh = arm.data
    bpy.data.objects.remove(arm, do_unlink=True)
    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)
    return obj


def fit_rest_nails(nails, skin):
    """Attach the retained nail ribbons to the evaluated rest skin once."""
    bpy.context.view_layer.update()
    evaluated = skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    tree = BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],
                               [tuple(p.vertices) for p in mesh.polygons])
    max_distance = 0.
    for nail in nails:
        for vertex in nail.data.vertices:
            point, normal, index, distance = tree.find_nearest(vertex.co)
            if index is None:
                raise RuntimeError('Nail cannot locate rest finger surface')
            vertex.co = point+normal*.0015
            max_distance = max(max_distance, float(distance))
        nail.data.update()
        nail['gravity_rest_surface_attachment'] = VERSION
        nail['gravity_rest_attachment_max_distance'] = max_distance
    evaluated.to_mesh_clear()
    return max_distance
