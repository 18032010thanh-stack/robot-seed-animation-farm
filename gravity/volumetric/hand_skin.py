"""One-time connected skin construction for the Gravity V1 actor.

This is an asset-build operation, never an animation-frame operation.  The
source volumes are authored in a neutral, spread-finger bind pose.  A native
Blender voxel union removes their buried caps.  Barycentric skin transfer
and a short normalized weight diffusion preserve the existing bone rig.
The final arm/hand is one fixed mesh, with one continuous outline surface.

No images, foreign assets, render calls or source-frame contours are used.
"""
from __future__ import annotations

import math
import time

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


VOXEL_SIZE = .0045


def _normalized(weights):
    weights = {name: max(0., float(value)) for name, value in weights.items()
               if value > 1.e-8}
    total = sum(weights.values())
    if total <= 0.:
        raise RuntimeError('Connected hand has an unweighted vertex')
    return {name: value / total for name, value in weights.items()}


def _barycentric(point, a, b, c):
    u, v, p = b-a, c-a, point-a
    uu, uv, vv = u.dot(u), u.dot(v), v.dot(v)
    denominator = uu*vv - uv*uv
    if abs(denominator) < 1.e-16:
        return (1., 0., 0.)
    y = (vv*p.dot(u)-uv*p.dot(v))/denominator
    z = (uu*p.dot(v)-uv*p.dot(u))/denominator
    values = [max(0., 1.-y-z), max(0., y), max(0., z)]
    total = sum(values)
    return tuple(value/total for value in values)


def connected_arm_hand(sources, rig, collection, material, suffix, wrist,
                       forearm_direction, palm_direction):
    """Union authored bind volumes and return a weighted, manifold skin.

    ``sources`` must have identity local transforms in rig coordinates.
    They are consumed after a successful build.  Original source triangles
    remain in memory just long enough to transfer their exact bone weights.
    A voxel-size guard rejects silent geometry explosion rather than
    letting a full render discover it.
    """
    started = time.monotonic()
    verts, faces, triangles, source_weights = [], [], [], []
    wrist = Vector(wrist)
    forearm_length=Vector(forearm_direction).length
    forearm_direction = Vector(forearm_direction).normalized()
    elbow=wrist-forearm_direction*forearm_length
    palm_direction = Vector(palm_direction).normalized()
    hand_name, forearm_name = 'hand.'+suffix, 'forearm.'+suffix
    for source in sources:
        source.data.calc_loop_triangles()
        offset = len(verts)
        names = {group.index: group.name for group in source.vertex_groups}
        for vertex in source.data.vertices:
            point = vertex.co.copy()
            verts.append(point)
            weight = {names[g.group]: g.weight for g in vertex.groups
                      if g.group in names and g.weight > 0.}
            # Blend ownership through the wrist in the source cage before
            # transferring. The union therefore cannot retain a hard
            # forearm/palm transform seam at the old capped surfaces.
            if source.get('gravity_geometry_role') == 'skinned_joint_loft':
                along = (point-wrist).dot(forearm_direction)
                owned_forearm=weight.get(forearm_name,0.)
                if along > -.065 and owned_forearm>0.:
                    t = max(0., min(1., (along+.065)/.065))
                    transfer=owned_forearm*.5*t*t*(3.-2.*t)
                    weight[forearm_name]=owned_forearm-transfer
                    weight[hand_name]=weight.get(hand_name,0.)+transfer
            forearm_weight=weight.pop(forearm_name,0.)
            if forearm_weight:
                progress=max(0.,min(1.,(point-elbow).dot(forearm_direction)/forearm_length))
                progress=progress*progress*(3.-2.*progress)
                if progress<.5:
                    weight[forearm_name]=forearm_weight*(1.-2.*progress)
                    weight['forearm_twist_mid.'+suffix]=forearm_weight*2.*progress
                else:
                    weight['forearm_twist_mid.'+suffix]=forearm_weight*(2.-2.*progress)
                    weight['forearm_twist_end.'+suffix]=forearm_weight*(2.*progress-1.)
            source_weights.append(_normalized(weight))
        faces.extend(tuple(offset+i for i in polygon.vertices)
                     for polygon in source.data.polygons)
        triangles.extend(tuple(offset+i for i in tri.vertices)
                         for tri in source.data.loop_triangles)
    tree = BVHTree.FromPolygons(verts, triangles, all_triangles=True)
    mesh = bpy.data.meshes.new('GravityConnectedSkinWork.'+suffix)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    work = bpy.data.objects.new('GravityConnectedSkinWork.'+suffix, mesh)
    collection.objects.link(work)
    bpy.ops.object.select_all(action='DESELECT')
    work.select_set(True)
    bpy.context.view_layer.objects.active = work
    remesh = work.modifiers.new('One-time neutral bind union', 'REMESH')
    remesh.mode = 'VOXEL'
    remesh.voxel_size = VOXEL_SIZE
    remesh.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    smooth = work.modifiers.new('One-time skin surface relaxation', 'SMOOTH')
    smooth.factor = .32
    smooth.iterations = 2
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    if len(work.data.vertices) > 125000:
        raise RuntimeError('Connected skin exceeded the bounded 125k vertices per arm')
    bm = bmesh.new()
    bm.from_mesh(work.data)
    # Voxelizing intersecting polygon caps can leave a tiny isolated cell.
    # Remove only sub-voxel specks; a detached anatomical component is a
    # build failure, never silently discarded to improve a component count.
    bm.verts.ensure_lookup_table()
    seen=set();parts=[]
    for start in bm.verts:
        if start in seen:continue
        todo=[start];part=[]
        while todo:
            vertex=todo.pop()
            if vertex in seen:continue
            seen.add(vertex);part.append(vertex)
            todo.extend(edge.other_vert(vertex) for edge in vertex.link_edges
                        if edge.other_vert(vertex) not in seen)
        parts.append(part)
    parts.sort(key=len,reverse=True)
    removed_speck_vertices=0
    for part in parts[1:]:
        if len(part)>32:
            raise RuntimeError('Neutral hand union left a detached anatomical component')
        removed_speck_vertices+=len(part)
        bmesh.ops.delete(bm,geom=part,context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(work.data)
    bm.free()
    work.data.update()
    euler=len(work.data.vertices)-len(work.data.edges)+len(work.data.polygons)
    # A non-spherical Euler value is retained as a candidate topology
    # warning. Voxel-size bridges require image review and must not be
    # mislabeled anatomical approval merely because the surface is closed.
    weights = []
    distances = []
    for vertex in work.data.vertices:
        nearest, normal, face_index, distance = tree.find_nearest(vertex.co)
        if face_index is None:
            raise RuntimeError('Connected skin transfer could not find its authored cage')
        tri = triangles[face_index]
        bary = _barycentric(nearest, *(verts[i] for i in tri))
        values = {}
        for index, influence in zip(tri,bary):
            for name,value in source_weights[index].items():
                values[name] = values.get(name,0.)+value*influence
        weights.append(_normalized(values))
        distances.append(float(distance))
    neighbors = [set() for _ in work.data.vertices]
    for edge in work.data.edges:
        a,b = edge.vertices
        neighbors[a].add(b)
        neighbors[b].add(a)
    # Three 0.4-weight diffusion steps cover only a few voxel rows. This
    # removes abrupt nearest-surface decisions at webbing while preserving
    # long phalanx ownership and the original elbow blending region.
    for _ in range(3):
        following=[]
        for i, linked in enumerate(neighbors):
            if not linked:
                following.append(weights[i]);continue
            values={name:value*.6 for name,value in weights[i].items()}
            for j in linked:
                for name,value in weights[j].items():
                    values[name]=values.get(name,0.)+value*.4/len(linked)
            following.append(_normalized(values))
        weights=following
    work.name='GravityArmHand.'+suffix
    work.data.name=work.name+'Mesh'
    work.parent=rig
    work.matrix_parent_inverse=Matrix.Identity(4)
    work.data.materials.append(material)
    for polygon in work.data.polygons:
        polygon.use_smooth=True
    groups={}
    for index,weight in enumerate(weights):
        for name,value in weight.items():
            if name not in groups:
                groups[name]=work.vertex_groups.new(name=name)
            groups[name].add([index],value,'REPLACE')
    outline = work.vertex_groups.new(name='GravityOutlineWeight')
    for index,point in enumerate(work.data.vertices):
        # Weight sum is semantic and remains fixed in bind space. Fingers
        # need a fine line; the arm keeps the established wide silhouette.
        skin_weights=weights[index]
        digit_weight=sum(v for k,v in skin_weights.items()
                         if k.startswith(('finger','thumb.')))
        hand_weight=skin_weights.get(hand_name,0.)
        value=max(.27,1.-.73*digit_weight-.48*hand_weight)
        outline.add([index],value,'REPLACE')
    deform=work.modifiers.new('GravityArmature','ARMATURE')
    deform.object=rig
    # The source has compressible drawn elbows and knuckles. Linear
    # blending avoids the radial bulge and reversed inside cells produced
    # by dual-quaternion inflation in these tightly bent candidate poses.
    deform.use_deform_preserve_volume=False
    work['gravity_geometry_role']='connected_arm_palm_webbing_five_digits'
    work['gravity_skin_build']='native_voxel_union_once_in_neutral_bind'
    work['gravity_voxel_size']=VOXEL_SIZE
    work['gravity_outline_thickness_hint']=.022
    work['gravity_outline_vertex_group']='GravityOutlineWeight'
    work['gravity_reference_image_inputs']=0
    work['gravity_visual_status']='CANDIDATE_NOT_REVIEWED'
    work['gravity_weight_transfer_max_distance']=max(distances,default=0.)
    work['gravity_removed_voxel_speck_vertices']=removed_speck_vertices
    work['gravity_closed_skin_euler_characteristic']=euler
    work['gravity_build_seconds']=time.monotonic()-started
    for source in sources:
        old_mesh=source.data
        bpy.data.objects.remove(source,do_unlink=True)
        if old_mesh.users==0:bpy.data.meshes.remove(old_mesh)
    work.select_set(False)
    return work
