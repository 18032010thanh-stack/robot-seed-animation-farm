"""Finite native cloud volumes from semantic lobes and open wind paths.

The sparse design coordinates specify groups and gesture, not a sampled source
contour. They are placed once on separated world Y depths and are never attached
to the camera. All curved outlines are evaluated into ordinary mesh vertices,
including front/back surfaces and side walls; no raster or full-frame card.
"""
from __future__ import annotations
import math
import random

import bpy
from mathutils import Vector
from research.mountain_landscape_v1 import environment as base
from research.mountain_landscape_v1.geometry import Mesh, closed_slab
from volumetric.materials import linear_rgba


def world_point(scene,u,v,depth):
    camera=scene.camera
    # A static placement ray through the frozen pre-shot camera. The generated
    # volumes subsequently live in world space with real Y extent/parallax.
    f=1920*camera.data.lens/camera.data.sensor_width
    direction=camera.matrix_world.to_quaternion()@Vector(((u-960)/f,(540-v)/f,-1))
    origin=camera.matrix_world.translation
    return origin+direction*((depth-origin.y)/direction.y)


def material(name,top,bottom):
    m=bpy.data.materials.new('MOUNTAIN R02 '+name);m.use_nodes=True
    tree=m.node_tree;tree.nodes.clear();n=tree.nodes;l=tree.links
    tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['Generated'],sep.inputs[0])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.05
    ramp.color_ramp.elements[0].color=linear_rgba(bottom)
    ramp.color_ramp.elements[1].position=.86;ramp.color_ramp.elements[1].color=linear_rgba(top)
    l.new(sep.outputs['Z'],ramp.inputs[0])
    em=n.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1.;l.new(ramp.outputs[0],em.inputs['Color'])
    out=n.new('ShaderNodeOutputMaterial');l.new(em.outputs[0],out.inputs['Surface'])
    return m


def volume(scene,collection,name,outline,depth,thickness,materials,front=0,side=1):
    compact=[]
    for point in outline:
        if not compact or (Vector(point)-Vector(compact[-1])).length>1e-7:compact.append(point)
    if len(compact)>2 and (Vector(compact[0])-Vector(compact[-1])).length<1e-7:compact.pop()
    outline=compact
    def orientation(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    for i,(a,b) in enumerate(zip(outline,outline[1:]+outline[:1])):
        for j in range(i+2,len(outline)):
            if i==0 and j==len(outline)-1:continue
            c=outline[j];d=outline[(j+1)%len(outline)]
            if orientation(a,b,c)*orientation(a,b,d)<-1e-8 and orientation(c,d,a)*orientation(c,d,b)<-1e-8:
                raise RuntimeError('Self-crossing semantic cloud outline: '+name)
    mesh=Mesh();points=[tuple(world_point(scene,u,v,depth)) for u,v in outline]
    closed_slab(mesh,points,thickness,front,side)
    obj=mesh.object('MOUNTAIN R02 '+name,collection,materials)
    obj.visible_shadow=False
    obj['native_semantic_role']='finite extruded curved cloud scenery'
    obj['fixed_world_y']=depth;obj['world_thickness']=thickness
    base.animate_visibility(obj,pre=True)
    return obj


def lobe_outline(center,width,height,lobes,samples=144,lower_flat=False):
    cx,cy=center;top=[];bottom=[]
    xmin=min(x-rx for x,z,rx,rz in lobes);xmax=max(x+rx for x,z,rx,rz in lobes)
    for i in range(samples+1):
        x=xmin+(xmax-xmin)*i/samples
        ranges=[]
        for lx,lz,rx,rz in lobes:
            q=(x-lx)/rx
            if abs(q)<=1.0000001:
                root=math.sqrt(max(0.,1-q*q));ranges.append((lz+rz*root,lz-rz*.69*root))
        if not ranges:raise ValueError('Disconnected semantic cloud lobe chain')
        ztop=max(p[0] for p in ranges);zbottom=min(p[1] for p in ranges)
        if lower_flat:zbottom=max(-.16,zbottom)
        top.append((cx+x*width,cy-ztop*height));bottom.append((cx+x*width,cy-zbottom*height))
    return top+bottom[::-1]


def curve_path(knots,steps=13):
    """Catmull-Rom -> cubic Bezier spans; evaluated to a true open 3D ribbon."""
    out=[]
    for i in range(len(knots)-1):
        p0=Vector(knots[max(0,i-1)]);p1=Vector(knots[i]);p2=Vector(knots[i+1]);p3=Vector(knots[min(len(knots)-1,i+2)])
        c1=p1+(p2-p0)/6;c2=p2-(p3-p1)/6
        for j in range(steps):
            t=j/steps;s=1-t;p=s*s*s*p1+3*s*s*t*c1+3*s*t*t*c2+t*t*t*p2
            out.append(tuple(p))
    out.append(tuple(knots[-1]));return out


def swept_outline(knots):
    points=curve_path(knots);left=[];right=[];limited=0;minimum_ratio=1.
    for i,(x,y,width) in enumerate(points):
        a=Vector(points[max(0,i-1)][:2]);b=Vector(points[min(len(points)-1,i+1)][:2]);t=(b-a).normalized()
        normal=Vector((-t.y,t.x));p=Vector((x,y))
        half=max(.6,width)*.5
        # A regular offset of a bend becomes singular at its local radius of
        # curvature. Bound it once using the three-point circumradius; do not
        # push vertices iteratively or accept self-crossing front caps.
        if 0<i<len(points)-1:
            va=p-a;vb=b-p;cross=abs(va.x*vb.y-va.y*vb.x)
            if cross>1e-8:
                radius=va.length*vb.length*(b-a).length/(2*cross)
                bound=.58*radius
                if half>bound:
                    limited+=1;minimum_ratio=min(minimum_ratio,bound/half);half=bound
        left.append(tuple(p+normal*half));right.append(tuple(p-normal*half))
    return left+right[::-1],{'curvature_bounded_samples':limited,'minimum_width_ratio':minimum_ratio}


def wisp(scene,collection,name,knots,depth,thickness,materials):
    outline,diagnostic=swept_outline(knots)
    obj=volume(scene,collection,name,outline,depth,thickness,materials)
    for key,val in diagnostic.items():obj[key]=val
    return obj


def build(scene,collection):
    scene.frame_set(21646);bpy.context.view_layer.update()
    body=material('cloud curved body','849edb','637fc2')
    side=material('cloud finite side','708bcb','5c77ba')
    pale=base.simple_material('R02 sparse cloud light facet','8aa3df')
    shade=base.simple_material('R02 sparse cloud blue facet','627fc3')
    materials=[body,side,pale,shade];objects=[];groups=[]
    # Overlapping rounded lobes create a scalloped silhouette. Their actual
    # outline is curved before meshing; there are no old angular 4-layer blocks.
    lobes=[(-.46,-.08,.11,.19),(-.31,.02,.19,.37),(-.09,.08,.22,.48),
           (.16,.015,.18,.32),(.34,-.04,.17,.27),(.48,-.07,.09,.18)]
    for name,center,width,height,depth,thickness in [
        ('summit rear lobe bank',(935,515),730,175,950,26),
        ('upper right lobe bank',(1635,414),760,145,1280,32),
        ('lower right lobe bank',(1630,565),740,118,1070,27),
    ]:
        outline=lobe_outline(center,width,height,lobes)
        objects.append(volume(scene,collection,name,outline,depth,thickness,materials))
        groups.append({'role':name,'design_center_px':center,'design_width_px':width,
                       'design_height_unit_px':height,'world_y':depth,'world_depth':thickness})
        # Three short, purposeful diagonal light/shade interruptions follow
        # actual lobes; they cannot turn into giant repeated sawtooth strata.
        for k,(x,z,rx,rz) in enumerate((lobes[1],lobes[2],lobes[4])):
            u=center[0]+x*width;v=center[1]-z*height
            wedge=[(u-rx*width*.73,v+rz*height*.18),
                   (u+rx*width*.72,v-rz*height*.53),
                   (u+rx*width*.47,v-rz*height*.08),
                   (u-rx*width*.65,v+rz*height*.35)]
            objects.append(volume(scene,collection,name+f' limited diagonal facet {k}',wedge,depth-.45,.18,materials,front=3,side=3))
    # Scalloped far horizon: a few broad crests among small low puffs, with
    # a restrained lower shelf. It remains behind the distant terrain.
    rng=random.Random(21646720);horizon=[]
    for i in range(29):
        x=-.59+i*.043
        tall=1.8 if i in (4,5,11,20,21,26) else 1.
        horizon.append((x,-.02,.029+rng.random()*.009,(.15+rng.random()*.09)*tall))
    outline=lobe_outline((960,723),2060,120,horizon,280,True)
    objects.append(volume(scene,collection,'far horizon scallop chain',outline,1600,38,materials))
    # The upper-left source gesture has a broad flattened lobe attached to
    # several airy strands. A single wide hairpin sweep is the wrong surface:
    # its offset develops a cusp. Use its actual semantic components instead.
    left_lobes=[(-.39,-.03,.18,.25),(-.15,.03,.23,.41),(.11,.02,.24,.43),(.35,-.06,.21,.28)]
    outline=lobe_outline((420,73),318,118,left_lobes,128)
    objects.append(volume(scene,collection,'upper left flattened crown lobe',outline,1150,17,materials))
    # Open wind gestures with distinct width changes. These do not close into
    # the nearly complete oval/racetrack ribbons seen in the baseline actual.
    wisps=[
        ('upper left open upper strand',[(-70,113,1.2),(62,58,24),(185,35,28),(331,26,34),(442,44,31)],1150,14),
        ('upper left open inner strand',[(-15,144,1.2),(110,120,24),(230,81,22),(330,67,2)],1147,12),
        ('upper left broken lower tongue',[(-65,207,10),(86,198,39),(232,155,33),(442,103,14),(589,75,1.2)],1140,13),
        ('middle left open tongue',[(-125,342,2),(71,322,8),(270,272,18),(398,249,35),(559,246,28),(710,235,1.2)],1300,12),
        ('middle left upper fragment',[(72,270,1.3),(235,247,9),(382,244,17),(534,227,17),(672,234,1.2)],1310,10),
        ('upper right offscreen sweep',[(1164,104,1.1),(1230,77,45),(1297,42,49),(1392,-2,19),(1547,-54,1.1)],1250,13),
        ('long right upper wisp',[(1104,251,1.1),(1250,225,27),(1450,187,32),(1689,152,31),(1865,133,1.1)],1200,12),
        ('long right open lower wisp',[(1430,286,1.1),(1573,270,19),(1754,231,18),(1956,184,11),(2110,167,1.1)],1210,10),
        ('far left faint drift',[(-95,509,1.1),(72,510,10),(200,499,4),(353,492,1.1)],1540,8),
        ('right mid faint drift',[(1080,500,1.1),(1257,481,7),(1444,466,4),(1570,452,1.1)],1510,8),
    ]
    for name,knots,depth,thickness in wisps:
        objects.append(wisp(scene,collection,name,knots,depth,thickness,materials))
        groups.append({'role':name,'open_native_path':True,'semantic_knots':len(knots),
                       'world_y':depth,'world_depth':thickness})
    return objects,{
        'mesh_objects':len(objects),'vertices':sum(len(o.data.vertices) for o in objects),
        'polygons':sum(len(o.data.polygons) for o in objects),
        'finite_world_depths':sorted(set(float(o['fixed_world_y']) for o in objects)),
        'analytic_bend_width_limits':{o.name:{'samples':int(o.get('curvature_bounded_samples',0)),
                                            'minimum_width_ratio':float(o.get('minimum_width_ratio',1.))}
                                      for o in objects if 'curvature_bounded_samples' in o},
        'converted_curve_geometry_is_fully_in_mesh_digest':True,
        'camera_parented_objects':0,'raster_inputs':0,'groups':groups,
        'pre_only_replacement':True,'visual_cloud_approval':False,
    }
