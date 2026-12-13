"""Literal V1 fixed-chart binding primitives, without QA/solver imports."""
import math
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
VERSION="V1_OFFICE_FIXED_ARM_CHART_ATTACHMENTS_STUDY_1"

def sub(a, b): return tuple(x-y for x, y in zip(a, b))

def dot(a, b): return sum(x*y for x, y in zip(a, b))

def barycentric(point, triangle):
    a, b, c = triangle
    e, f, q = sub(b, a), sub(c, a), sub(point, a)
    ee, ef, ff, qe, qf = dot(e, e), dot(e, f), dot(f, f), dot(q, e), dot(q, f)
    denominator = ee*ff-ef*ef
    if abs(denominator) < 1.e-24: return None
    v, w = (ff*qe-ef*qf)/denominator, (ee*qf-ef*qe)/denominator
    return (1.-v-w, v, w)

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
