"""Small native read/check utilities; no renderer, setters or image inputs."""
import math
from collections import Counter
import numpy as np
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from research.cup_contact_reassessment_r10d.inspect_native import triangle_crossings


def frame_from_ring(points):
    center=sum(points,Vector())/len(points)
    x=(points[0]-center).normalized(); z=(points[6]-center).normalized()
    y=z.cross(x).normalized(); z=x.cross(y).normalized()
    chart=((points[0]-center).dot(x),(points[6]-center).dot(x),(points[6]-center).dot(z))
    F=Matrix(((x.x,y.x,z.x),(x.y,y.y,z.y),(x.z,y.z,z.z)))
    error=max((p-(center+F@Vector((chart[0]*math.cos(j*math.tau/24)+chart[1]*math.sin(j*math.tau/24),0.,chart[2]*math.sin(j*math.tau/24))))).length for j,p in enumerate(points))
    assert error<1.e-6
    return center,F,chart,error


def mesh_geometry(obj,transform=None,space=None):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh=ev.to_mesh(); mesh.calc_loop_triangles()
    # Tiny staged actors can lose 20 micrometres in rig coordinates when
    # float32 inverse(world) @ identical_world cancels a large translation.
    # Compose the read-only basis change in float64; do not alter the mesh.
    if space is not None:
        assert transform is None
        T=Matrix(np.linalg.solve(np.asarray(space.matrix_world,dtype=float),np.asarray(ev.matrix_world,dtype=float)).tolist())
    else:T=(transform@ev.matrix_world) if transform is not None else ev.matrix_world
    points=[T@v.co for v in mesh.vertices]; faces=[tuple(t.vertices) for t in mesh.loop_triangles]
    ev.to_mesh_clear(); return points,faces


def crossing_gate(points,triangles,other_points=None,other_triangles=None):
    same=other_points is None
    op=points if same else other_points; ot=triangles if same else other_triangles
    a=BVHTree.FromPolygons(points,triangles,all_triangles=True)
    b=a if same else BVHTree.FromPolygons(op,ot,all_triangles=True)
    count=coplanar=0; witnesses=[]; spans=Counter()
    for i,j in a.overlap(b):
        if same and (i>=j or set(triangles[i])&set(ot[j])): continue
        hits,coincident=triangle_crossings([tuple(points[q]) for q in triangles[i]],[tuple(op[q]) for q in ot[j]])
        coplanar+=int(coincident)
        if hits:
            count+=1
            rings=sorted({q//24 for q in triangles[i]})
            spans['-'.join(map(str,rings))]+=1
            if len(witnesses)<12:
                witnesses.append({'triangles':[i,j],'arm_ring_ids':rings,'points':[list(p) for p in hits]})
    return {'proper_crossing_pairs':count,'coplanar_pairs_not_counted':coplanar,'arm_ring_pair_counts':dict(spans),'witnesses':witnesses}


def skin_weights(obj,rig):
    names={g.index:g.name for g in obj.vertex_groups}
    return [{names[g.group]:g.weight for g in v.groups if names[g.group] in rig.data.bones} for v in obj.data.vertices]


def inverse_skin(rig,weights,points):
    matrices={p.name:p.matrix@p.bone.matrix_local.inverted() for p in rig.pose.bones}
    out=[]; determinants=[]
    for point,weight in zip(points,weights):
        blend=Matrix(((0.,)*4,)*4); total=sum(weight.values())
        assert total>0
        for name,value in weight.items():
            M=matrices[name]
            for r in range(4):
                for c in range(4): blend[r][c]+=M[r][c]*value/total
        determinant=abs(blend.to_3x3().determinant())
        assert determinant>1.e-10, 'Singular saved-pose linear skin operator'
        determinants.append(determinant)
        out.append(Vector(np.linalg.solve(np.asarray(blend,dtype=float),[*point,1.])[:3]))
    return out,min(determinants)


def samples(points,triangles):
    edges={tuple(sorted((a,b))) for tri in triangles for a,b in zip(tri,tri[1:]+tri[:1])}
    return list(points)+[(points[a]+points[b])*.5 for a,b in sorted(edges)]+[sum((points[q] for q in tri),Vector())/3 for tri in triangles]


def quantiles(values):
    return np.quantile(np.asarray(values,dtype=float),[0,.5,.95,1.]).tolist()
