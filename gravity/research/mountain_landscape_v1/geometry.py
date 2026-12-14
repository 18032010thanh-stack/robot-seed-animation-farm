"""Small native 3D mesh constructors for the V1 mountain family.

All positions are world coordinates. No image, contour extraction, raster
conversion, camera-facing scene card or reference sampling is supported.
"""
from __future__ import annotations
from array import array
import math
import random

import bpy
from mathutils import Vector


class Mesh:
    def __init__(self):
        self.vertices=[];self.faces=[];self.materials=[];self.pigment=[];self.radius=[]

    def vertex(self,point,color=None,radius=None):
        index=len(self.vertices);self.vertices.append(tuple(point))
        if color is not None:self.pigment.extend(color)
        if radius is not None:self.radius.append(radius)
        return index

    def face(self,points,material=0):
        ids=[self.vertex(p) for p in points];self.faces.append(ids);self.materials.append(material)

    def indexed(self,points,faces,materials=None,color=None,radius=None):
        offset=len(self.vertices)
        for p in points:self.vertex(p,color,radius)
        for i,f in enumerate(faces):
            self.faces.append(tuple(offset+j for j in f));self.materials.append(materials[i] if materials else 0)

    def object(self,name,collection,materials):
        data=bpy.data.meshes.new(name+' geometry');data.from_pydata(self.vertices,[],self.faces);data.update()
        for material in materials:data.materials.append(material)
        data.polygons.foreach_set('material_index',self.materials)
        if self.pigment:
            if len(self.pigment)!=len(self.vertices)*4:raise ValueError('Incomplete native pigment attribute')
            attribute=data.color_attributes.new(name='TreePigment',type='FLOAT_COLOR',domain='POINT')
            attribute.data.foreach_set('color',array('f',self.pigment))
        if self.radius:
            if len(self.radius)!=len(self.vertices):raise ValueError('Incomplete tree radial ownership')
            attribute=data.attributes.new(name='TreeRadius',type='FLOAT',domain='POINT')
            attribute.data.foreach_set('value',array('f',self.radius))
        obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
        return obj


def closed_slab(mesh,outline,depth,material_top=0,material_side=1):
    """An irregular X/Z outline extruded in Y; finite volume cloud scenery."""
    points=[(x,y,z) for x,y,z in outline]+[(x,y+depth,z+.035*depth) for x,y,z in outline]
    n=len(outline);faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    mesh.indexed(points,faces,[material_top,material_top]+[material_side]*n)


def polyline(name,points,radius,material,collection,cyclic=False):
    data=bpy.data.curves.new(name+' native curve','CURVE');data.dimensions='3D';data.resolution_u=1
    data.bevel_depth=radius;data.bevel_resolution=0
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points):p.co=(*co,1.)
    spline.use_cyclic_u=cyclic;data.materials.append(material)
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);return obj


def bough_tree(mesh,base,height,width,rng,color,radial):
    """Three separated, jagged branch whorls and a genuine exposed trunk.

    Each whorl has alternating long/short branch tips and an irregular
    shoulder. The geometry is neither a single cone nor a crossed image card.
    """
    x,y,z=base;rotation=rng.random()*math.tau;lean=(rng.uniform(-.06,.06),rng.uniform(-.05,.05))
    tw=width*.075
    trunk=[(x+math.cos(rotation+i*math.tau/3)*tw,y+math.sin(rotation+i*math.tau/3)*tw,z+t)
           for t in (0,height*.82) for i in range(3)]
    mesh.indexed(trunk,[(0,1,4,3),(1,2,5,4),(2,0,3,5)],color=color,radius=radial)
    for tier,(fraction,spread) in enumerate(((.27,1.),(.48,.79),(.69,.53))):
        h=height*fraction;tip_z=min(height,height*(fraction+.37))
        points=[(x+lean[0]*height,y+lean[1]*height,z+tip_z)]
        for j in range(8):
            a=rotation+j*math.tau/8+tier*.37
            r=width*spread*(1. if j%2==0 else .62)*rng.uniform(.90,1.08)
            points.append((x+math.cos(a)*r+lean[0]*h,y+math.sin(a)*r+lean[1]*h,z+h-rng.uniform(0,.045)*height))
        faces=[(0,j+1,(j+1)%8+1) for j in range(8)]
        faces.append(tuple(range(8,0,-1)))
        mesh.indexed(points,faces,color=color,radius=radial)


def rock_polyhedron(name,seed,collection,materials,width=1.,depth=1.,height=1.,edge_material=None):
    """Closed asymmetric seven-sided rock with a clipped, uneven upper face."""
    rng=random.Random(seed);n=7;points=[]
    for layer in (0,1):
        for j in range(n):
            angle=j*math.tau/n+(.13 if layer else 0)
            rad=rng.uniform(.74,1.10)
            points.append((math.cos(angle)*width*.5*rad+(height*.04 if layer else 0),
                           math.sin(angle)*depth*.5*rad,
                           (rng.uniform(.67,1.02) if layer else rng.uniform(-.03,.07))*height))
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
    face_mats=[2,0]+[(1 if j in (0,1,5,6) else 2) for j in range(n)]
    mesh=Mesh();mesh.indexed(points,faces,face_mats);obj=mesh.object(name,collection,materials)
    if edge_material:
        # A limited broken upper rim, not an all-edge wire cage.
        rim=polyline(name+' light-facing rim',points[n:n+4],max(.012,width*.004),edge_material,collection)
        rim.parent=obj
    return obj


def cylinder_ribbon(name,points,widths,depth,collection,materials):
    """A finite 3D wind ribbon with true holes between separate curled spans."""
    mesh=Mesh();verts=[]
    for i,(point,width) in enumerate(zip(points,widths)):
        before=Vector(points[max(0,i-1)]);after=Vector(points[min(len(points)-1,i+1)])
        tangent=(after-before).normalized();side=Vector((-tangent.z,0,tangent.x)).normalized()
        p=Vector(point)
        verts.extend([tuple(p+side*width*.5),tuple(p-side*width*.5),
                      tuple(p+side*width*.5+Vector((0,depth,0))),tuple(p-side*width*.5+Vector((0,depth,0)))])
    faces=[];mats=[]
    for i in range(len(points)-1):
        k=i*4;j=k+4
        faces.extend([(k,j,j+1,k+1),(k+2,k+3,j+3,j+2),(k,k+2,j+2,j),(k+1,j+1,j+3,k+3)])
        mats.extend([0,1,0,1])
    faces.extend([(0,1,3,2),tuple(range((len(points)-1)*4,len(points)*4))]);mats.extend([1,1])
    mesh.indexed(verts,faces,mats);return mesh.object(name,collection,materials)
