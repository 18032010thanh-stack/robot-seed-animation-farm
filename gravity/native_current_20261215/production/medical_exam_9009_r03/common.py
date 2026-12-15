"""Native examination-group primitives; no raster or source media inputs."""
from pathlib import Path
import importlib.util
import math
import sys
import bpy
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parents[1]
FIRST,LAST=9009,9387
INK='#252034'

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value

M=module('medical_exam_frozen_common',ROOT/'medical_arrival_8744_r03/common.py')
E,P,V,WHITE=M.E,M.P,M.V,M.WHITE
group,pose,smooth=M.group,M.pose,M.smooth
centered_to_scene,strip,soft=M.centered_to_scene,M.strip,M.soft

# The old environment uses a `common` import. Bind it explicitly to its frozen
# dependency during loading, then restore this module. No ambient module lookup.
_saved=sys.modules.get('common')
sys.modules['common']=M
try:R=module('medical_exam_frozen_room_parts',ROOT/'medical_arrival_8744_r03/environment.py')
finally:
    if _saved is None:sys.modules.pop('common',None)
    else:sys.modules['common']=_saved

def show(objects,ranges):
    changes={FIRST-1:True,LAST+1:True}
    for a,b in ranges:changes[a]=False;changes[b+1]=True
    for ob in objects:
        if ob.type not in {'MESH','CURVE','FONT'}:continue
        for frame,hidden in sorted(changes.items()):
            ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=frame)
        for curve in ob.animation_data.action.fcurves:
            if curve.data_path=='hide_render':
                for key in curve.keyframe_points:key.interpolation='CONSTANT'

def static_import(objects):
    """Keep a reused static master, without replaying its historical animation."""
    for ob in objects:
        if ob.animation_data:ob.animation_data_clear()
        if ob.data and ob.data.animation_data:ob.data.animation_data_clear()
    return objects

def mat(color):
    painter=E.Draw('EXAM_NATIVE_MATERIALS')
    return painter.materials[painter.mat(color)]

def mesh(name,vertices,faces,color,parent=None):
    data=bpy.data.meshes.new(name+'_MESH');data.from_pydata(vertices,[],faces);data.update()
    ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob)
    data.materials.append(mat(color));ob.parent=parent
    return ob

def empty(name,parent=None):
    ob=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(ob);ob.parent=parent
    return ob

def box(name,center,dimensions,color,parent=None):
    x,y,z=center;a,b,c=[v/2 for v in dimensions]
    verts=[(x+sx*a,y+sy*b,z+sz*c) for sz in [-1,1] for sy in [-1,1] for sx in [-1,1]]
    ob=mesh(name,verts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],color,parent)
    # Different native material planes keep the volume legible without a texture.
    ob.data.materials.append(mat('#67657a'));ob.data.materials.append(mat('#c5bba2'))
    for index,poly in enumerate(ob.data.polygons):poly.material_index=0 if index in [1,3] else 1 if index in [2,4] else 2
    return ob

def tube(name,points,radius,color,parent=None):
    curve=bpy.data.curves.new(name+'_CURVE','CURVE');curve.dimensions='3D'
    curve.resolution_u=12;curve.bevel_depth=radius;curve.bevel_resolution=2
    spline=curve.splines.new('POLY');spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points):p.co=(*co,1)
    ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob)
    curve.materials.append(mat(color));ob.parent=parent
    return ob

def plane_import(objects,origin=(480,270),parent=None):
    """Convert newly drawn E geometry into a local camera-facing design rig."""
    objects=set(objects);bpy.context.view_layer.update()
    shift=Matrix.Diagonal((.5,.5,.5,1)) @ Matrix.Translation((-2*origin[0],-(1080-2*origin[1]),0))
    for ob in objects:
        if ob.parent not in objects:
            world=ob.matrix_world.copy();ob.parent=parent
            ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=shift @ world
    return objects

def scene_pose(root,keys,cut_after=()):
    """Animate native 3D roots with explicit camera intent at true cut keys."""
    for f,x,y,s,rx,rz in keys:
        root.location=(2*x,1080-2*y,400);root.scale=(2*s,2*s,2*s)
        root.rotation_euler=(math.radians(rx),0,math.radians(rz))
        root.keyframe_insert('location',frame=f);root.keyframe_insert('scale',frame=f)
        root.keyframe_insert('rotation_euler',frame=f)
    smooth(root)
    for curve in root.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            if round(key.co.x) in cut_after:key.interpolation='CONSTANT'

