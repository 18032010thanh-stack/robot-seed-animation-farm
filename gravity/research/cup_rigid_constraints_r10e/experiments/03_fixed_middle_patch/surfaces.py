"""Closed-surface feature distances and independent proper-crossing gates.

The optimizer uses all raw cage vertices plus face and edge quadrature.
Final native subdivision gates remain mandatory. Signed distances use a
nearest-feature pseudonormal, not the misleading nearest-face dot product.
"""
from __future__ import annotations

from collections import defaultdict,Counter,deque
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from research.cup_contact_reassessment_r10d.inspect_native import triangle_crossings,barycentric

_ORIENTED={}
_TOPOLOGY={}


def oriented_faces(points,faces):
    key=tuple(tuple(f) for f in faces)
    if key in _ORIENTED:return _ORIENTED[key]
    edges=defaultdict(list)
    for i,face in enumerate(faces):
        for a,b in zip(face,face[1:]+face[:1]):edges[tuple(sorted((a,b)))].append((i,1 if a<b else -1))
    if any(len(v)!=2 for v in edges.values()):raise ValueError('Surface must be closed manifold')
    neighbours=defaultdict(list)
    for edge,pair in edges.items():
        (i,a),(j,b)=pair
        neighbours[i].append((j,-a*b));neighbours[j].append((i,-a*b))
    signs={0:1};queue=deque([0])
    while queue:
        i=queue.popleft()
        for j,factor in neighbours[i]:
            value=signs[i]*factor
            if j not in signs:signs[j]=value;queue.append(j)
            elif signs[j]!=value:raise ValueError('Surface orientation is inconsistent')
    if len(signs)!=len(faces):raise ValueError('Expected connected closed skin')
    result=[tuple(f) if signs[i]>0 else tuple(reversed(f)) for i,f in enumerate(faces)]
    p=np.asarray(points,dtype=float);volume=0.
    for face in result:
        a=p[face[0]]
        for i in range(1,len(face)-1):volume+=float(np.dot(a,np.cross(p[face[i]],p[face[i+1]])))/6.
    if volume<0:result=[tuple(reversed(f)) for f in result]
    _ORIENTED[key]=result
    return result


class Surface:
    def __init__(self,points,faces,regions=None,orient=True):
        self.points=np.asarray(points,dtype=float)
        self.faces=oriented_faces(points,faces) if orient else faces
        self.triangles=[];self.regions=[]
        for i,face in enumerate(self.faces):
            for j in range(1,len(face)-1):
                self.triangles.append((face[0],face[j],face[j+1]))
                self.regions.append(regions[i] if regions is not None else 'solid')
        self.indices=np.asarray(self.triangles,dtype=np.int32)
        self.tree=BVHTree.FromPolygons([Vector(p) for p in self.points],self.triangles,all_triangles=True)
        tri=self.points[self.indices];normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        lengths=np.linalg.norm(normal,axis=1)
        self.normals=normal/np.maximum(lengths[:,None],1.e-16)
        self.vertex_normal=np.zeros_like(self.points)
        key=tuple(self.triangles)
        if key not in _TOPOLOGY:
            edges=np.sort(np.concatenate((self.indices[:,[0,1]],self.indices[:,[1,2]],self.indices[:,[2,0]])),axis=1)
            unique,inverse=np.unique(edges,axis=0,return_inverse=True)
            lookup={tuple(edge):i for i,edge in enumerate(unique)}
            opposite=np.asarray([[lookup[tuple(sorted((ids[(j+1)%3],ids[(j+2)%3])))] for j in range(3)] for ids in self.triangles])
            _TOPOLOGY[key]=(unique,inverse,opposite)
        self.edges,edge_inverse,self.opposite_edges=_TOPOLOGY[key]
        edge_normals=np.zeros((len(self.edges),3))
        np.add.at(edge_normals,edge_inverse,np.tile(self.normals,(3,1)))
        self.edge_normals=edge_normals/np.maximum(np.linalg.norm(edge_normals,axis=1)[:,None],1.e-16)
        for j in range(3):
            a=tri[:,(j+1)%3]-tri[:,j];b=tri[:,(j+2)%3]-tri[:,j]
            cosine=np.einsum('ij,ij->i',a,b)/np.maximum(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1),1.e-16)
            angle=np.arccos(np.clip(cosine,-1,1))
            np.add.at(self.vertex_normal,self.indices[:,j],self.normals*angle[:,None])
        self.vertex_normal/=np.maximum(np.linalg.norm(self.vertex_normal,axis=1)[:,None],1.e-16)
        self.volume=float(np.sum(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])))/6.)

    def signed_distances(self,points):
        points=np.asarray(points,dtype=float)
        queried=[self.tree.find_nearest(Vector(p)) for p in points]
        closest=np.array([tuple(row[0]) for row in queried]);index=np.array([row[2] for row in queried])
        distance=np.array([row[3] for row in queried]);ids=self.indices[index]
        tri=self.points[ids];e=tri[:,1]-tri[:,0];f=tri[:,2]-tri[:,0];q=closest-tri[:,0]
        dot=lambda a,b:np.einsum('ij,ij->i',a,b)
        ee=dot(e,e);ef=dot(e,f);ff=dot(f,f);qe=dot(q,e);qf=dot(q,f)
        denominator=np.maximum(ee*ff-ef*ef,1.e-30)
        v=(ff*qe-ef*qf)/denominator;w=(ee*qf-ef*qe)/denominator
        bary=np.stack((1.-v-w,v,w),axis=1);near=bary<2.e-5;counts=np.sum(near,axis=1)
        normal=self.normals[index].copy();edge_rows=np.nonzero(counts==1)[0];vertex_rows=np.nonzero(counts>=2)[0]
        edge=self.opposite_edges[index[edge_rows],np.argmax(near[edge_rows],axis=1)]
        normal[edge_rows]=self.edge_normals[edge]
        vertex=ids[vertex_rows,np.argmax(bary[vertex_rows],axis=1)]
        normal[vertex_rows]=self.vertex_normal[vertex]
        sign=np.where(dot(points-closest,normal)>=0.,1.,-1.)
        return sign*distance

    def samples(self,full=True):
        if not full:return self.points
        return np.concatenate((self.points,(self.points[self.edges[:,0]]+self.points[self.edges[:,1]])*.5,
            self.points[self.indices].mean(axis=1)))

    def closed_patch(self,predicate):
        """Cap a semantic digit's shared root for a self-contact volume.

        Only the original visible skin vertices are queried. The cap is
        a classifier boundary at its shared attachment, not added artwork.
        Independent full-skin triangle crossing remains the final gate.
        """
        chosen=[i for i,r in enumerate(self.regions) if predicate(r)]
        triangles=[self.triangles[i] for i in chosen]
        edges=defaultdict(list)
        for tri in triangles:
            for a,b in zip(tri,tri[1:]+tri[:1]):edges[tuple(sorted((a,b)))].append((a,b))
        boundary={e[0][0]:e[0][1] for e in edges.values() if len(e)==1}
        caps=[];points=self.points.tolist()
        while boundary:
            start=next(iter(boundary));loop=[start];cursor=boundary.pop(start)
            while cursor!=start:
                loop.append(cursor)
                if cursor not in boundary:raise ValueError('Non-simple semantic boundary')
                cursor=boundary.pop(cursor)
            # The attachment polygon contains almost-collinear boundary
            # triples. A boundary-vertex fan creates ill-conditioned sliver
            # triangles and an unstable nearest-feature sign in float BVH.
            # A root-centre fan keeps the same boundary and provides a
            # well-conditioned, explicit classifier cap. It is not visible
            # skin and never enters the render mesh.
            center=len(points);points.append(self.points[loop].mean(axis=0).tolist())
            for a,b in zip(loop,loop[1:]+loop[:1]):caps.append((b,a,center))
        ids=sorted({k for tri in triangles for k in tri})
        return Surface(points,triangles+caps,orient=True),np.array(ids,dtype=int)

    def crossing_gate(self,other=None):
        same=other is None;other=self if same else other
        counts=Counter();witnesses=[];coplanar=0
        for i,j in self.tree.overlap(other.tree):
            if same and (i>=j or set(self.triangles[i])&set(self.triangles[j])):continue
            hits,coincident=triangle_crossings(self.points[self.indices[i]],other.points[other.indices[j]])
            coplanar+=int(coincident)
            if hits:
                counts[self.regions[i]+'/'+other.regions[j]]+=1
                if len(witnesses)<12:witnesses.append({'triangles':[i,j],'points':[list(p) for p in hits]})
        return {'proper_crossing_pairs':sum(counts.values()),'region_pairs':dict(counts),
                'coplanar_pairs_not_counted':coplanar,'witnesses':witnesses}
