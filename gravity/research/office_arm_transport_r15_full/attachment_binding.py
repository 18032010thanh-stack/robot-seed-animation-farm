"""Pose-independent gold attachment coordinates on the retained arm chart.

Bind once to the old rest mesh. Evaluate the same triangle/barycentric
coordinates and metric normal/tangent offsets on the C1 mesh. This does not
make buried artwork visible by pushing it outside the suit.
"""
import math
import numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from research.cup_contact_reassessment_r10d.inspect_native import barycentric

VERSION='V1_OFFICE_FIXED_ARM_CHART_ATTACHMENTS_STUDY_1'


def _frame(points,tri,sign=1):
    a,b,c=(points[k] for k in tri)
    tangent=(b-a).normalized(); normal=(b-a).cross(c-a).normalized()*sign
    second=normal.cross(tangent).normalized()
    return Matrix((tangent,second,normal)).transposed()


def bind(arm_points,arm_triangles,attachment_points):
    """Retain actual rest placement including signed authored embedding."""
    pts=[Vector(p) for p in arm_points]; tree=BVHTree.FromPolygons(pts,arm_triangles,all_triangles=True)
    volume=sum(pts[a].dot(pts[b].cross(pts[c])) for a,b,c in arm_triangles)/6.
    sign=1 if volume>0 else -1
    records=[]
    for p in attachment_points:
        p=Vector(p); q,_,index,distance=tree.find_nearest(p); tri=arm_triangles[index]
        weights=barycentric(tuple(q),[tuple(pts[k]) for k in tri]); assert weights is not None
        F=_frame(pts,tri,sign); offset=F.transposed()@(p-q)
        station=sum(w*(k//24) for k,w in zip(tri,weights))
        sectors=[k%24 for k in tri]
        if max(sectors)-min(sectors)>12: sectors=[x+24 if x<12 else x for x in sectors]
        theta=sum(w*x for x,w in zip(sectors,weights))*math.tau/24.
        records.append({'arm_triangle':int(index),'arm_vertices':list(tri),'barycentric':list(weights),
            'rest_tangent_binormal_normal_offset_m':list(offset),'normal_orientation':sign,
            'longitudinal_ring_coordinate':station,'unwrapped_circumferential_angle_rad':theta,
            'nearest_distance_m':distance,'rest_normal':list(F.col[2])})
    result={'version':VERSION,'source_arm_signed_volume_m3':volume,'vertex_count':len(records),
        'coordinates_are_fixed_across_poses':True,'offsets_preserve_old_authored_placement':True,'vertices':records}
    restored,_=evaluate(pts,result)
    result['rest_roundtrip_max_m']=max((a-Vector(b)).length for a,b in zip(restored,attachment_points))
    assert result['rest_roundtrip_max_m']<2.e-6
    return result


def evaluate(arm_points,binding):
    pts=[Vector(p) for p in arm_points]; result=[]; frames=[]
    for row in binding['vertices']:
        ids=row['arm_vertices']; q=sum((pts[k]*w for k,w in zip(ids,row['barycentric'])),Vector())
        F=_frame(pts,ids,row['normal_orientation'])
        result.append(q+F@Vector(row['rest_tangent_binormal_normal_offset_m']))
        frames.append({'anchor':q,'normal':F.col[2].copy(),'frame':F})
    return result,frames


def classify_points(points,arm_points,arm_triangles):
    """Independent three-direction parity, with disagreements explicit."""
    vertices=[Vector(p) for p in arm_points]; tree=BVHTree.FromPolygons(vertices,arm_triangles,all_triangles=True)
    directions=[np.asarray(Vector(d).normalized(),dtype=float) for d in ((.317,.547,.775),(-.739,.411,.534),(.251,-.912,.323))]
    tri=np.asarray(vertices,dtype=float)[np.asarray(arm_triangles)];e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0]
    raydata=[]
    for direction in directions:
        pv=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,pv)
        raydata.append((direction,pv,det))
    low=np.min(np.asarray(vertices),axis=0); high=np.max(np.asarray(vertices),axis=0)
    results=[]
    for value in points:
        p=Vector(value); _,_,index,distance=tree.find_nearest(p)
        outside_box=bool(np.any(np.asarray(p)<low) or np.any(np.asarray(p)>high)); parity=[]
        if outside_box: parity=[False]*3
        elif distance<2.e-6: parity=[None]*3
        else:
            # Vectorized float64 ray/triangle intersections avoid repeatedly
            # re-hitting one nearly tangent BVH face after a float32 nudge.
            # Merge a shared-edge hit once; no geometry changes or fake sign.
            tv=np.asarray(p,dtype=float)-tri[:,0];qv=np.cross(tv,e1)
            for direction,pv,det in raydata:
                valid=np.abs(det)>1.e-12;inv=np.divide(1.,det,out=np.zeros_like(det),where=valid)
                u=np.einsum('ij,ij->i',tv,pv)*inv;v=(qv@direction)*inv;t=np.einsum('ij,ij->i',e2,qv)*inv
                distances=np.sort(t[valid&(u>=-1.e-9)&(v>=-1.e-9)&(u+v<=1.+1.e-9)&(t>1.e-8)])
                hits=0;last=-1.
                for travel in distances:
                    if travel-last>1.e-7:hits+=1;last=travel
                parity.append(bool(hits%2))
        ambiguous=len(set(parity))>1
        signed=0. if parity[0] is None else (-distance if sum(parity)>=2 else distance)
        results.append({'signed_distance_m':signed,'distance_m':distance,'parity_inside':parity,
            'classification_ambiguous':ambiguous,'nearest_triangle':int(index)})
    return results


def ray_order(origin,targets,frames,arm_points,arm_triangles):
    tree=BVHTree.FromPolygons([Vector(p) for p in arm_points],arm_triangles,all_triangles=True)
    origin=Vector(origin); rows=[]
    for p,frame in zip(targets,frames):
        p=Vector(p); delta=p-origin; length=delta.length; direction=delta/length
        q,n,face,distance=tree.ray_cast(origin,direction,max(0.,length-2.e-6))
        front=frame['normal'].dot(origin-frame['anchor'])>0
        rows.append({'anchor_faces_camera':bool(front),'skin_precedes_attachment':q is not None,
            'skin_ahead_of_attachment_m':0. if q is None else length-distance,
            'first_skin_triangle':None if q is None else int(face)})
    return rows
