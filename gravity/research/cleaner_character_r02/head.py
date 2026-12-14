"""Source-specific elderly cleaner head, authored native geometry only.

Z up, local front -Y. A configurable parent root keeps stage placement
independent from head view/expression. Native facial artwork follows the
curved scalp; the nose, ears, skull and rear hair are actual 3D surfaces.
"""
from __future__ import annotations
import math
import bpy
from mathutils import Matrix,Vector
import native_canvas
from volumetric.materials import make_toon,add_outline,linear_rgba

VERSION='GRAVITY_V1_ELDERLY_CLEANER_HEAD_R02'
from . import support
INK='191724'
PALETTE={'skin':('796b54','9d8a66','b3a17b','bdad86','c9bb97'),
         'hair':('20222e','303541','495460','667779','9baca1'),
         'coat':('242322','403c2f','57503e','6b624a','817758')}


def _empty(name,collection,parent=None):
    obj=bpy.data.objects.new(name,None);collection.objects.link(obj)
    obj.empty_display_type='PLAIN_AXES';obj.empty_display_size=.04;obj.parent=parent
    return obj


def _mesh(name,vertices,faces,material,collection,parent,outline=.0):
    data=bpy.data.meshes.new(name+'_mesh');data.from_pydata(vertices,[],faces);data.update()
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);obj.parent=parent
    obj.data.materials.append(material)
    for face in data.polygons:face.use_smooth=True
    obj['gravity_cleaner_owner']=VERSION;obj['gravity_reference_image_inputs']=0
    result=[obj]
    if outline:result.append(add_outline(obj,outline))
    return obj,result


def _ellipsoid(name,center,radii,material,collection,parent,outline=.003,segments=48,rings=24):
    vertices=[(center[0],center[1],center[2]+radii[2])]
    for j in range(1,rings):
        a=math.pi*j/rings
        for i in range(segments):
            b=2*math.pi*i/segments
            vertices.append((center[0]+radii[0]*math.sin(a)*math.cos(b),
                center[1]+radii[1]*math.sin(a)*math.sin(b),center[2]+radii[2]*math.cos(a)))
    vertices.append((center[0],center[1],center[2]-radii[2]));bottom=len(vertices)-1
    faces=[]
    for i in range(segments):faces.append((0,1+i,1+(i+1)%segments))
    for j in range(rings-2):
        for i in range(segments):
            a=1+j*segments+i;b=1+j*segments+(i+1)%segments
            faces.append((a,a+segments,b+segments,b))
    for i in range(segments):faces.append((bottom,bottom-segments+(i+1)%segments,bottom-segments+i))
    return _mesh(name,vertices,faces,material,collection,parent,outline)


def _curve(name,points,material,collection,parent,radius=.001,cyclic=False):
    data=bpy.data.curves.new(name+'_curve','CURVE');data.dimensions='3D';data.resolution_u=2
    data.bevel_depth=radius;data.bevel_resolution=2;data.resolution_u=2
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points):p.co=(*co,1.)
    spline.use_cyclic_u=cyclic
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);obj.parent=parent;data.materials.append(material)
    obj['gravity_cleaner_owner']=VERSION;obj['gravity_role']='native_surface_detail'
    return obj


def _flat(name,color):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial')
    emission=nodes.new('ShaderNodeEmission');emission.inputs['Color'].default_value=linear_rgba(color)
    diffuse=nodes.new('ShaderNodeBsdfDiffuse');diffuse.inputs['Color'].default_value=linear_rgba(color)
    diffuse.inputs['Roughness'].default_value=1.
    rays=nodes.new('ShaderNodeLightPath');mix=nodes.new('ShaderNodeMixShader')
    links=mat.node_tree.links;links.new(rays.outputs['Is Camera Ray'],mix.inputs[0])
    links.new(diffuse.outputs[0],mix.inputs[1]);links.new(emission.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],out.inputs['Surface'])
    mat['gravity_reference_image_inputs']=0
    mat['gravity_surface_color']='native authored matte field; noncamera rays use diffuse'
    return mat


def _front_depth(x,z,radius,offset=0.):
    return support.front_depth(x,z,radius,offset)


def _head_volume(radius,material,collection,parent):
    segments,rings=64,64
    vertices=[support.point(radius,1.,0.)];faces=[]
    for j in range(1,rings):
        z=math.cos(math.pi*j/rings)
        for i in range(segments):
            vertices.append(support.point(radius,z,math.tau*i/segments))
    vertices.append(support.point(radius,-1.,0.));bottom=len(vertices)-1
    for i in range(segments):faces.append((0,1+i,1+(i+1)%segments))
    for j in range(rings-2):
        for i in range(segments):
            a=1+j*segments+i;b=1+j*segments+(i+1)%segments
            faces.append((a,a+segments,b+segments,b))
    for i in range(segments):faces.append((bottom,bottom-segments+(i+1)%segments,bottom-segments+i))
    obj,items=_mesh('Cleaner R02 broad cranium continuous cheek jaw',vertices,faces,material,collection,parent,radius*.020)
    shade=_flat('Cleaner R02 rear skull authored shadow','292432');obj.data.materials.append(shade)
    for face in obj.data.polygons:
        c=sum((obj.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
        if c.y>radius*.70 and c.z<radius*.80:face.material_index=1
    return obj,items


def _connected_nose(radius,material,collection,parent):
    vertices=[];faces=[];segments=40
    for z,width,front,back in support.NOSE_SECTIONS:
        for i in range(segments):
            a=math.tau*i/segments
            vertices.append((radius*width*math.cos(a),radius*((front+back)/2+(back-front)/2*math.sin(a)),radius*z))
    for j in range(len(support.NOSE_SECTIONS)-1):
        for i in range(segments):
            a=j*segments+i;b=j*segments+(i+1)%segments;faces.append((a,a+segments,b+segments,b))
    faces.append(tuple(range(segments)))
    faces.append(tuple((len(support.NOSE_SECTIONS)-1)*segments+i for i in reversed(range(segments))))
    return _mesh('Cleaner R02 connected hooked nasal bridge and bulb',vertices,faces,material,collection,parent,0.)


class FaceCanvas(native_canvas.Canvas):
    semantic='detail'
    depth_layer=0
    def _emit(self,triangles,color,matrix,clips,name):
        # Bound native triangle size before curving the surface. This reuses
        # the V1 vector emitter without any raster or compositor cards.
        refined=[]
        stack=list(triangles)
        while stack:
            tri=stack.pop();edges=[math.dist(tri[i],tri[(i+1)%3]) for i in range(3)]
            longest=max(range(3),key=edges.__getitem__)
            if edges[longest]>4.:
                a,b,c=tri[longest],tri[(longest+1)%3],tri[(longest+2)%3]
                m=((a[0]+b[0])*.5,(a[1]+b[1])*.5)
                stack.extend(((a,m,c),(m,b,c)))
            else:refined.append(tri)
        obj=super()._emit(refined,color,matrix,clips,name)
        if obj:
            obj['cleaner_face_semantic']=self.semantic;obj['cleaner_face_depth_layer']=self.depth_layer
        return obj


def _draw_face(p):
    # Positions are authored local anatomical controls. They are not a
    # recovered image contour, alpha mask or per-frame traced mesh.
    p.semantic='age_spots';p.depth_layer=0
    for x,y,a,b in [(-23,-77,3.1,1.8),(25,-69,3.8,2.8),(49,-52,3.2,2.0),(-65,40,1.2,1.2),(56,37,1.3,1.4)]:
        p.el(x,y,a,b,'b79c7680',None)
    p.semantic='forehead_wrinkles';p.depth_layer=1
    for path,width in [([-23,-75,(-12,-82,1,-82,13,-76)],.75),
        ([-35,-61,(-17,-70,2,-70,23,-63)],.8),([-43,-49,(-20,-57,3,-57,31,-51)],.85)]:
        p.line(path,'73634a',width)
    p.semantic='brow_root_wrinkles';p.depth_layer=1
    p.line([-10,-36,(-4,-44,1,-42,5,-33),(7,-25,5,-20,6,-14)],'6b5944',.9)
    p.line([-13,-34,(-18,-24,-16,-17,-13,-11)],'6b5944',.85)
    for side in (-1,1):
        x=side*38
        p.semantic='eye_open_'+str(side);p.depth_layer=1
        p.path([x-13,5,(x-6,-3,x+5,-4,x+14,4),(x+5,12,x-6,12,x-13,5),'Z'],'c9c7a8','514437',.9)
        p.depth_layer=2;p.el(x+1,5,5.2,5.8,'806947',None)
        p.depth_layer=3;p.el(x+1,5,2.8,4.4,'22201e',None)
        p.depth_layer=4;p.el(x-1,3,1.7,1.6,'e9ead5',None)
        p.depth_layer=5;p.line([x-15,4,(x-6,-6,x+6,-5,x+15,4)],'4a3b31',1.7)
        p.semantic='eye_closed_'+str(side);p.depth_layer=5
        p.line([x-15,3,(x-6,10,x+7,10,x+15,3)],'463a31',1.6)
        p.semantic='eye_sockets';p.depth_layer=1
        p.line([x-15,13,(x-7,19,x+7,18,x+14,12)],'86704e',.65)
    p.semantic='brow_left';p.depth_layer=7
    brow=[-8,-28,(-11,-41,-24,-45,-34,-37),(-47,-28,-56,-22,-70,-16),
          (-75,-17),(-70,-10),(-78,-8),(-67,-4),(-72,1),(-61,-3),
          (-51,-8,-38,-21,-28,-25),(-21,-28,-15,-23,-8,-28),'Z']
    p.path(brow,'d5e6dd',INK,1.7)
    p.depth_layer=8;p.line([-69,-10,(-55,-15,-39,-31,-28,-31),(-19,-32,-16,-27,-11,-29)],'8faeae',1.2)
    p.line([-63,-5,(-50,-14,-37,-26,-27,-27)],'b8d6d0',1.1)
    p.semantic='brow_right';p.depth_layer=7
    mirrored=[-brow[0],brow[1]+1]
    for item in brow[2:]:
        mirrored.append(item if isinstance(item,str) else tuple(-v if i%2==0 else v+1 for i,v in enumerate(item)))
    p.path(mirrored,'d5e6dd',INK,1.7)
    p.depth_layer=8;p.line([11,-28,(16,-28,19,-31,28,-30),(39,-30,55,-14,69,-9)],'8faeae',1.2)
    p.line([27,-26,(37,-25,50,-13,63,-4)],'b8d6d0',1.1)
    p.semantic='cheek_wrinkles';p.depth_layer=1
    for side in (-1,1):
        for path in [[57,16,(65,15,70,19,76,21)],[57,29,(64,42,65,55,59,68)],
                     [66,32,(72,45,70,58,65,66)],[25,37,(34,43,37,52,38,62)]]:
            q=[side*path[0],path[1]]
            q.extend(tuple(side*v if i%2==0 else v for i,v in enumerate(item)) for item in path[2:])
            p.line(q,'7d6a4f',.75)
    p.semantic='muzzle_wrinkles';p.depth_layer=1
    p.line([-24,28,(-28,40,-30,52,-25,65)],'776147',1.)
    p.line([23,32,(34,40,37,51,35,62)],'776147',.9)
    p.line([-21,62,(-9,57,3,62,18,60),(24,59,27,60,29,63)],'6c573e',1.5)
    p.line([-22,61,(-26,64,-25,69,-22,70)],'6c573e',.8)
    p.line([27,62,(31,65,30,69,28,70)],'6c573e',.8)
    p.line([-9,77,(2,86,13,83,20,76)],'7b684d',.8)
    p.semantic='nasal_bridge';p.depth_layer=1
    p.line([-17,19,(-23,28,-21,36,-15,40)],'736045',1.)


def _rear_hair(radius,material,collection,parent):
    vertices=[];faces=[];rows,cols=16,48
    for j in range(rows+1):
        z=-.71+.83*j/rows
        for i in range(cols+1):
            theta=.28+(math.pi-.56)*i/cols
            vertices.append(support.point(radius,z,theta,radius*.012))
    for j in range(rows):
        for i in range(cols):
            a=j*(cols+1)+i;faces.append((a,a+1,a+cols+2,a+cols+1))
    return _mesh('Cleaner R02 continuous rear horseshoe hair',vertices,faces,material,collection,parent)


def build_head(scene,collection=None,radius=.22,root_transform=None,view='front',style=None):
    """Return root/orientation/objects/controls; root is placement, not view.

    ``radius`` is half the bald cranium height. Total height includes a slight
    ear offset; the nose projects forward. Frontal face looks toward local-Y.
    ``root_transform`` is an optional 4x4 matrix in world coordinates.
    """
    if radius<=0:raise ValueError('Positive native head radius required')
    if collection is None:
        collection=bpy.data.collections.new('Cleaner elderly head');scene.collection.children.link(collection)
    root=_empty('Cleaner head placement',collection)
    if root_transform is not None:root.matrix_world=Matrix(root_transform)
    orient=_empty('Cleaner head view control',collection,root)
    style=dict(style or {})
    unknown=set(style)-{'palettes','light_direction'}
    if unknown:raise ValueError('Unknown cleaner material style controls: '+str(sorted(unknown)))
    palettes=dict(PALETTE);palettes.update(style.get('palettes',{}))
    direction=tuple(style.get('light_direction',(-.55,-.8,.7)))
    # Native camera-independent authored fields replace the observed smooth
    # volume sheen. These are surface colors, without screen-space masks.
    materials={'skin':_flat('Cleaner R02 matte drawn skin','b1a17b'),
               'hair':_flat('Cleaner R02 matte gray blue hair','303446'),
               'coat':_flat('Cleaner R02 matte olive cloth','665e48')}
    ink=_flat('Cleaner facial warm ink','524230');hairline=_flat('Cleaner gray blue hair strokes','809195')
    skin=materials['skin'];objects=[]
    skull,items=_head_volume(radius,skin,collection,orient);objects+=items
    hair,items=_rear_hair(radius,materials['hair'],collection,orient);objects+=items
    for side in (-1,1):
        # Actual oblong ears and a recessed concha stay visible in profile.
        center=(side*radius*.88,radius*.15,-radius*.18)
        normal=Vector((side*.75,-.66,0)).normalized()
        tangent=Vector((-normal.y,normal.x,0))
        ear_rotation=Matrix(((tangent.x,-normal.x,0),
                             (tangent.y,-normal.y,0),(0,0,1)))
        ear,items=_ellipsoid('Cleaner large ear '+str(side),center,
            (radius*.185,radius*.087,radius*.42),skin,collection,orient,radius*.014,36,20)
        for obj in items:
            for vertex in obj.data.vertices:
                vertex.co=Vector(center)+ear_rotation @ (vertex.co-Vector(center))
            obj.data.update()
        objects+=items
        def ear_point(x,z):
            y=-radius*.087*math.sqrt(max(.02,1-(x/(radius*.185))**2-(z/(radius*.42))**2))-.0004
            return Vector(center)+ear_rotation @ Vector((x,y,z))
        points=[]
        for j in range(25):
            t=-.4+math.pi*1.6*j/24
            points.append(ear_point(side*radius*.11*math.cos(t),radius*.25*math.sin(t)+radius*.035))
        objects.append(_curve('Cleaner ear helix '+str(side),points,ink,collection,orient,radius*.004))
        points=[ear_point(side*radius*.03,radius*v) for v in (.12,.05,-.02,-.10)]
        objects.append(_curve('Cleaner ear concha '+str(side),points,ink,collection,orient,radius*.003))
    nose,items=_connected_nose(radius,skin,collection,orient);objects+=items
    points=[]
    for i in range(33):
        a=math.pi*i/32
        points.append((radius*.16*math.cos(a),radius*(-1.215-.075*math.sin(a)),radius*(-.29-.035*math.sin(a))))
    objects.append(_curve('Cleaner R02 lower hooked nose contour',points,ink,collection,orient,radius*.012))
    for side in (-1,1):
        objects.append(_curve('Cleaner R02 nostril '+str(side),[(side*radius*x,radius*y,radius*z) for x,y,z in
            ((.105,-1.25,-.235),(.155,-1.245,-.275),(.174,-1.215,-.29))],ink,collection,orient,radius*.008))
    p=FaceCanvas((-100,-100,200,200),name='Cleaner authored facial geometry',scene=scene,tolerance=.12)
    _draw_face(p);p.finalize()
    face_objects=list(p.collection.all_objects)
    controls={'eye_open':[],'eye_closed':[],'brows':[]}
    for obj in face_objects:
        obj.parent=orient;obj.location=(0,0,0)
        semantic=obj['cleaner_face_semantic'];offset=radius*(.0035+.0015*obj['cleaner_face_depth_layer'])
        for vertex in obj.data.vertices:
            z=vertex.co.y*radius/100.;x=support.facial_x(vertex.co.x*radius/100.,z,radius)
            vertex.co=(x,_front_depth(x,z,radius,offset),z)
        obj.data.update();obj['gravity_cleaner_owner']=VERSION;obj['gravity_native_surface_role']='curved_facial_ink'
        if semantic.startswith('eye_open'):controls['eye_open'].append(obj)
        if semantic.startswith('eye_closed'):controls['eye_closed'].append(obj);obj.hide_render=True
        if semantic.startswith('brow_'):controls['brows'].append(obj)
        # Face ink does not create independent floating cast shadows; the
        # actual head, ears, nose and hair remain physical ray contributors.
        for flag in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'):
            setattr(obj,flag,False)
        obj['gravity_ink_ray_role']='camera_surface_detail_on_physical_head'
    # Move the native art collection under the requested asset collection.
    scene.collection.children.unlink(p.collection);collection.children.link(p.collection)
    objects+=face_objects
    # Staggered strands follow the same support without independent bands.
    for band in range(4):
        for index in range(23):
            theta=.35+(math.pi-.70)*(index+.24*(band%2))/23
            z=-.60+band*.18+.025*math.sin(index*2.17+band)
            points=[support.point(radius,z+.055*j/4,theta+.025*j/4,radius*.018) for j in range(5)]
            objects.append(_curve('Cleaner R02 short gray hair strand',points,hairline,collection,orient,radius*.0032))
    state={'version':VERSION,'root':root,'orientation':orient,'objects':objects,'controls':controls,
        'skull':skull,'nose':nose,'hair':hair,'radius':radius,'materials':materials,'collection':collection,
        'reference_image_inputs':0,'G1':False,'G2':False,'G3':False}
    set_head_view(state,view=view)
    set_expression(state,blink=0.)
    return state


def set_head_view(state,view='front',yaw=None,pitch=0.,roll=0.,frame=None):
    views={'front':0.,'source_front':-.18,'profile_left':-math.pi/2,'profile_right':math.pi/2}
    if view not in views:raise ValueError('Unknown cleaner head view')
    obj=state['orientation'];obj.rotation_mode='XYZ';obj.rotation_euler=(float(pitch),float(roll),views[view] if yaw is None else float(yaw))
    if frame is not None:obj.keyframe_insert('rotation_euler',frame=frame)
    return {'yaw':obj.rotation_euler.z,'pitch':obj.rotation_euler.x,'roll':obj.rotation_euler.y}


def set_expression(state,blink=0.,brow_raise=0.,frame=None):
    """Native visibility states now; continuous eyelid deformation is pending."""
    blink=max(0.,min(1.,float(blink)))
    for name,objects in (('eye_open',state['controls']['eye_open']),('eye_closed',state['controls']['eye_closed'])):
        for obj in objects:
            obj.hide_render=(blink>=.5) if name=='eye_open' else (blink<.5)
            if frame is not None:obj.keyframe_insert('hide_render',frame=frame)
    for obj in state['controls']['brows']:
        obj.location.z=float(brow_raise)*state['radius']*.04
        if frame is not None:obj.keyframe_insert('location',frame=frame)
    return {'blink_state':'closed' if blink>=.5 else 'open','continuous_blink_verified':False}
