"""Literal verified rest-chart/inverse-skin functions; runtime math only."""
import math
import numpy as np
from mathutils import Matrix,Vector

def frame_from_ring(points):
    center=sum(points,Vector())/len(points)
    x=(points[0]-center).normalized(); z=(points[6]-center).normalized()
    y=z.cross(x).normalized(); z=x.cross(y).normalized()
    chart=((points[0]-center).dot(x),(points[6]-center).dot(x),(points[6]-center).dot(z))
    F=Matrix(((x.x,y.x,z.x),(x.y,y.y,z.y),(x.z,y.z,z.z)))
    error=max((p-(center+F@Vector((chart[0]*math.cos(j*math.tau/24)+chart[1]*math.sin(j*math.tau/24),0.,chart[2]*math.sin(j*math.tau/24))))).length for j,p in enumerate(points))
    assert error<1.e-6
    return center,F,chart,error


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
