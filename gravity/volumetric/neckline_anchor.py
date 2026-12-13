"""Bind the retained garment neckline to the continuous skin cage at REST.

This is a one-time anatomical asset operation. It has no source-frame or
camera input and adds no runtime push-out/deformation handler. The retained
U-shaped path keeps its lateral/up profile; skin depth and bone ownership
come from the same cage. Garment and ink binder share the anchored boundary.
"""
from __future__ import annotations
import json,math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import barycentric_transform

VERSION='gravity_private_r06_rest_neckline_anchor_1'

def _weights(obj,vertex):
    return {obj.vertex_groups[g.group].name:float(g.weight) for g in vertex.groups if g.weight>1e-9}


def _normalized(wm):
    total=sum(wm.values())
    if total<=0:raise ValueError('Empty surface attachment weights')
    return {n:v/total for n,v in wm.items() if v>1e-9}


def _assign(obj,index,wm):
    for group in obj.vertex_groups:
        group.remove([index])
    for name,weight in _normalized(wm).items():
        group=obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
        group.add([index],weight,'REPLACE')


def _blend(a,b,t):
    names=set(a)|set(b)
    return _normalized({n:a.get(n,0.)*(1.-t)+b.get(n,0.)*t for n in names})


def _basis(axis,preferred=(1.,0.,0.)):
    y=axis.normalized();x=Vector(preferred)-y*Vector(preferred).dot(y)
    if x.length<1e-6:x=Vector((0.,0.,1.))-y*y.z
    x.normalize();z=x.cross(y).normalized()
    return x,z


def bind_neckline_to_cage(garment,binder,cage,rig,clearance=.012):
    """Return a binding receipt, modifying only these private rest assets.

    The boundary is recovered exactly from the existing binder centres and
    matching garment vertices, not from visible image contours. Front/back
    rays preserve the U path's anatomical lateral/up coordinates. Two side
    bridges use outward lateral rays. A two-edge transition strip blends the
    new depth and semantic ownership into existing cloth; hem/sleeves beyond
    that strip remain untouched. Ink centres/weights equal the same cloth
    boundary after this operation.
    """
    if any(o.parent!=rig for o in (garment,binder,cage)):
        raise ValueError('Expected shared armature-local asset coordinates')
    if len(binder.data.vertices)%8:
        raise ValueError('Expected the retained8-sided neckline binder')
    original_pose_position=rig.data.pose_position
    rig.data.pose_position='REST';bpy.context.view_layer.update()
    try:
        dg=bpy.context.evaluated_depsgraph_get();ev=cage.evaluated_get(dg);em=ev.to_mesh()
        em.calc_loop_triangles();coords=[v.co.copy() for v in em.vertices]
        tris=[tuple(t.vertices) for t in em.loop_triangles]
        tree=BVHTree.FromPolygons(coords,tris,all_triangles=True)
        skinweights=[_weights(cage,v) for v in em.vertices]
        kdtree=KDTree(len(garment.data.vertices))
        for v in garment.data.vertices:kdtree.insert(v.co,v.index)
        kdtree.balance()
        centers=[];boundary=[]
        for first in range(0,len(binder.data.vertices),8):
            center=sum((v.co for v in binder.data.vertices[first:first+8]),Vector())/8
            _,index,distance=kdtree.find(center)
            if distance>1e-5:raise ValueError('Binder no longer identifies exact cloth boundary')
            centers.append(center);boundary.append(index)
        if len(centers)!=29 or boundary[0]!=boundary[-1]:
            raise ValueError('Expected retained28-point closed U neckline')
        right=(rig.data.bones['clavicle.R'].tail_local-rig.data.bones['clavicle.L'].tail_local).normalized()
        front=Vector((right.y,-right.x,0.)).normalized();up=front.cross(right).normalized()
        anchored={};anchors=[]
        for i,(point,vid) in enumerate(zip(centers[:-1],boundary[:-1])):
            if i<=12:outward=front
            elif i in (13,27):outward=right*(1 if i==13 else -1)
            else:outward=-front
            hit=tree.ray_cast(point+outward*.8,-outward,1.6)
            if hit[0] is None:
                # The shoulder end of an open U neckline can lie outside
                # the skin's cross-section. Keep that cloth rest offset;
                # collapsing it onto a narrower neck would erase the
                # broad clavicular shape. The nearest surface patch still
                # supplies shared anatomical deformation ownership.
                hit=tree.find_nearest(point)
                binding_mode='nearest_patch_with_preserved_cloth_rest_offset'
            else:
                binding_mode='anatomical_depth_ray_with_preserved_cloth_rest_offset'
            location,normal,tri_index,_=hit;tri=tris[tri_index]
            b=barycentric_transform(location,coords[tri[0]],coords[tri[1]],coords[tri[2]],
                                    Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
            bary=[max(0.,float(x)) for x in b];total=sum(bary);bary=[x/total for x in bary]
            weight={}
            for w,index in zip(bary,tri):
                for bone,value in skinweights[index].items():weight[bone]=weight.get(bone,0.)+w*value
            signed=(point-location).dot(normal)
            if signed>=clearance:
                point_new=point.copy()
            elif normal.dot(outward)>.15:
                point_new=point+outward*((clearance-signed)/normal.dot(outward))
            else:
                # Only a small rest clearance is imposed, never a frame
                # driven push-out. Its profile change is recorded below.
                point_new=point+normal*(clearance-signed)
            weight=_normalized(weight)
            anchored[vid]=(point_new,weight)
            delta=point_new-point
            anchors.append({'sample':i,'garment_vertex':vid,'triangle':tri_index,'triangle_vertices':list(tri),
                            'barycentric':bary,'rest_delta':list(delta),'delta_m':delta.length,
                            'binding_mode':binding_mode,'rest_offset_from_skin':list(point_new-location),
                            'lateral_delta_m':delta.dot(right),'up_delta_m':delta.dot(up),
                            'skin_normal_alignment':normal.dot(outward),'weights':weight})
        ev.to_mesh_clear()
        # Identify a local adjacency strip only once at rest. Deterministic
        # geodesic edge distance avoids a second independently posed collar.
        adjacency={v.index:set() for v in garment.data.vertices}
        for e in garment.data.edges:
            a,b=e.vertices;adjacency[a].add(b);adjacency[b].add(a)
        distance={index:0 for index in anchored};frontier=set(anchored)
        for d in (1,2):
            new=set()
            for index in frontier:
                for other in adjacency[index]:
                    if other not in distance:distance[other]=d;new.add(other)
            frontier=new
        originals={v.index:v.co.copy() for v in garment.data.vertices}
        original_weights={i:_weights(garment,garment.data.vertices[i]) for i in distance}
        for index,d in distance.items():
            if d==0:position,weights=anchored[index]
            else:
                point=originals[index]
                nearest=sorted(anchored,key=lambda k:(originals[k]-point).length_squared)[:3]
                inv=[1./max(1e-6,(originals[k]-point).length_squared) for k in nearest];total=sum(inv)
                delta=Vector();targetweights={}
                for k,v in zip(nearest,inv):
                    w=v/total;delta+=(anchored[k][0]-originals[k])*w
                    for n,boneweight in anchored[k][1].items():targetweights[n]=targetweights.get(n,0.)+w*boneweight
                amount=.60 if d==1 else .20
                position=point+delta*amount
                weights=_blend(original_weights[index],targetweights,amount)
            garment.data.vertices[index].co=position;_assign(garment,index,weights)
        # The binder's path and ownership now literally come from the same
        # cloth boundary. Only its existing native round pen is independent.
        path=[garment.data.vertices[i].co.copy() for i in boundary]
        pen=.007
        for ring,(point,vid) in enumerate(zip(path,boundary)):
            prev=path[ring-1 if ring else -2];nextp=path[(ring+1)%28]
            x,z=_basis(nextp-prev)
            weights=_weights(garment,garment.data.vertices[vid])
            for j in range(8):
                angle=2*math.pi*j/8
                binder.data.vertices[ring*8+j].co=point+(x*math.cos(angle)+z*math.sin(angle))*pen
                _assign(binder,ring*8+j,weights)
        garment.data.update();binder.data.update()
        result={'version':VERSION,'status':'REST_ATTACHMENT_CANDIDATE_VISIBILITY_CHECK_REQUIRED',
                'boundary_unique_vertices':len(anchored),'transition_vertices':len(distance)-len(anchored),
                'transition_edge_rings':2,'clearance_m':clearance,'rest_max_displacement_m':max(a['delta_m'] for a in anchors),
                'front_back_U_lateral_up_profile_max_change_m':max(max(abs(a['lateral_delta_m']),abs(a['up_delta_m'])) for a in anchors if a['sample'] not in (13,27)),
                'binder_centres_and_weights_shared_with_cloth':True,
                'surface_weights':'barycentric evaluated shared cage at REST, then copied to existing bone groups',
                'new_bones':0,'per_frame_pushout':False,'camera_or_frame_inputs':False,
                'skin_cage_modified':False,'anchors':anchors}
        for obj in (garment,binder):
            obj['gravity_neckline_anchor_version']=VERSION
            obj['gravity_neckline_anchor_status']='PRIVATE_REST_BIND_CANDIDATE'
            obj['gravity_neckline_anchor_receipt']=json.dumps(result,separators=(',',':'))
        return result
    finally:
        rig.data.pose_position=original_pose_position;bpy.context.view_layer.update()
