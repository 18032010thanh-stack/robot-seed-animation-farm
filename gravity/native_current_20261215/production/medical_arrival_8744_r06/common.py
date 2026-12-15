"""Shared native medical-room primitives and sparse action controls."""
from pathlib import Path
import importlib.util
import math
import sys
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
FIRST, LAST = 8744, 9008

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

P = module('medical_arrival_existing_native', ROOT/'window_tv_push_8522_r02/art.py')
E, V = P.E, P.V
for path in [ROOT/'opening_r01', ROOT/'origin_drop_r01']:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
G = module('medical_arrival_existing_guard_identity', ROOT/'guard_pair_7692_r02/art.py')
N = sys.modules['native']
Draw = sys.modules['support'].Draw
WHITE = module('medical_arrival_existing_clinician', ROOT/'lab_whitecoat_7523_r01/actors.py')
INK = '#211e30'

def group(name, objects, pivot=(480,270)):
    return P.parent_group(name, objects, pivot)

def centered_to_scene(objects):
    """Convert an imported centered-world rig into the room's world space.

    Frozen TV/training drawing functions use (2*x-960, 540-2*y).
    This room uses (2*x, 1080-2*y). Translate only the imported top roots;
    preserve all local parenting, material geometry and child transforms.
    """
    objects=set(objects)
    bpy.context.view_layer.update()
    translation=Matrix.Translation((960,540,0))
    tops=[ob for ob in objects if ob.parent not in objects]
    worlds=[(ob,ob.matrix_world.copy()) for ob in tops]
    for ob,world in worlds:
        ob.matrix_world=translation @ world
    bpy.context.view_layer.update()
    return objects

def design_bounds(objects):
    """Actual evaluated bounds, used to reject the observed rig/camera errors."""
    bpy.context.view_layer.update()
    corners=[]
    for ob in objects:
        if ob.type not in {'MESH','CURVE','FONT'}:
            continue
        for corner in ob.bound_box:
            q=ob.matrix_world @ Vector(corner)
            corners.append((q.x/2,(1080-q.y)/2))
    if not corners:
        raise RuntimeError('No native geometry in bounded projection check')
    return [min(x for x,y in corners),min(y for x,y in corners),
            max(x for x,y in corners),max(y for x,y in corners)]

def smooth(owner):
    if owner.animation_data and owner.animation_data.action:
        for curve in owner.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'BEZIER'
                key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'

def pose(root, keys, cut_after=()):
    P.animate(root, [(f,x,y,s) for f,x,y,s,*rest in keys])
    for row in keys:
        if len(row) > 4:
            root.rotation_euler.z = -math.radians(row[4])
            root.keyframe_insert('rotation_euler', frame=row[0])
    smooth(root)
    if root.animation_data:
        for curve in root.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                if round(key.co.x) in cut_after:
                    key.interpolation = 'CONSTANT'
    return root

def show(objects, ranges):
    changes = {FIRST-1:True, LAST+1:True}
    for a,b in ranges:
        changes[a] = False
        changes[b+1] = True
    for ob in objects:
        if ob.type not in {'MESH','CURVE','FONT'}:
            continue
        for f,hidden in sorted(changes.items()):
            ob.hide_render = hidden
            ob.keyframe_insert('hide_render', frame=f)
        for curve in ob.animation_data.action.fcurves:
            if curve.data_path == 'hide_render':
                for key in curve.keyframe_points:
                    key.interpolation = 'CONSTANT'

def soft(name,x,y,rx,ry,color,alpha,z):
    d=E.Draw(name)
    d.ellipse(x,y,rx,ry,color,z,n=72)
    d.flush()
    for ob in d.objects:
        P.soft_alpha(ob,color,alpha,.01,.53)
    return d.objects

def canvas_mesh(name, draw, z):
    """Reuse frozen semantic guard paths once; convert their design units."""
    col=N.new_collection(name+'_COLLECTION')
    canvas=N.Canvas(name,col,0,.018)
    draw(Draw(canvas))
    ob=canvas.mesh()
    for v in ob.data.vertices:
        v.co.x *= 2
        v.co.y = 1080+2*v.co.y
        # The original Canvas camera is at Z100. Its path/stroke spacing is
        # only0.00012/0.00004. At this room's Z2000 camera those differences
        # approach ray float precision. Expand only this imported layer stack
        # before adding the world offset; preserve localXY and layer order.
        v.co.z = z + v.co.z*256.0
    ob['native_canvas_depth_adapter_gain']=256.0
    ob['native_canvas_local_XY_unchanged']=True
    return ob

def resample(points, count=32):
    pts=E.lib.path(points) if isinstance(points,str) else list(points)
    distances=[0.0]
    for a,b in zip(pts,pts[1:]):
        distances.append(distances[-1]+math.dist(a,b))
    out=[];j=0
    for k in range(count+1):
        s=distances[-1]*k/count
        while j<len(pts)-2 and distances[j+1]<s:
            j+=1
        t=(s-distances[j])/max(1e-9,distances[j+1]-distances[j])
        a,b=pts[j:j+2]
        out.append((a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t))
    return out

def strip(name, keys, widths, color, z, shade=None):
    """One continuous sleeve/limb, with matching keyed endpoint geometry.

    Input keys contain shoulder, elbow and wrist control coordinates. The
    mesh is built once. Shape keys interpolate the control poses; the cuff
    and hand use the same wrist schedule in the caller.
    """
    count=32
    def vertices(points, extra=0, low=-1, high=1):
        s,e,w=points
        center=resample([s,e,w],count)
        result=[]
        joint=math.dist(s,e)/max(1e-9,math.dist(s,e)+math.dist(e,w))
        for i,(x,y) in enumerate(center):
            a,b=center[max(0,i-1)],center[min(count,i+1)]
            dx,dy=b[0]-a[0],b[1]-a[1];length=max(1e-9,math.hypot(dx,dy))
            u=i/count
            r=widths[0]+(widths[1]-widths[0])*min(1,u/max(.01,joint))
            if u>joint:
                r=widths[1]+(widths[2]-widths[1])*(u-joint)/max(.01,1-joint)
            r+=extra
            for side in (low,high):
                result.append((2*(x-dy/length*r*side),1080-2*(y+dx/length*r*side),z))
        return result
    painter=E.Draw(name+'_MATERIALS')
    objects=[]
    layers=[('INK',2,-1,1,INK),('FILL',0,-1,1,color)]
    if shade:
        layers.append(('SHADE',0,.13,1,shade))
    for layer,extra,lo,hi,col in layers:
        shapes=[vertices(points,extra,lo,hi) for frame,points in keys]
        depth=z+.12*len(objects)
        shapes=[[(x,y,depth) for x,y,_ in values] for values in shapes]
        mesh=bpy.data.meshes.new(name+'_'+layer+'_MESH')
        mesh.from_pydata(shapes[0],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(count)])
        mesh.update()
        ob=bpy.data.objects.new(name+'_'+layer,mesh)
        bpy.context.collection.objects.link(ob)
        mesh.materials.append(painter.materials[painter.mat(col)])
        ob.shape_key_add(name='Basis')
        for index,((frame,_),coordinates) in enumerate(zip(keys,shapes)):
            key=ob.shape_key_add(name='ControlPose_'+str(frame))
            for vertex,co in zip(key.data,coordinates):vertex.co=co
            for j,(f,_) in enumerate(keys):
                key.value=1 if j==index else 0
                key.keyframe_insert('value',frame=f)
        smooth(ob.data.shape_keys)
        objects.append(ob)
    return objects

def circle_outline(d,x,y,rx,ry,color,z,width=2):
    d.ellipse(x,y,rx,ry,color,z,n=80)
    d.ring(x,y,rx,ry,INK,width,z+.03,n=80)
