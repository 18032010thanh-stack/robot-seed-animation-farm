"""Physical chamber/window surfaces and the native foreground mop prop.

Observed vector paint is attached to inferred connected walls, floor and
thick reveal geometry. No image, rendered plate or compositor layer enters.
The V1 procedural paint, UV projection and volumetric NPR helpers are reused.
"""
import math,random
import bpy
from mathutils import Matrix,Vector
import native_canvas
import room_native as room
from volumetric import environment
from volumetric.camera import ray_plane,basis
from volumetric.materials import make_toon,add_outline,linear_rgba
from controls import DATA,FORWARD,UP,RIGHT,DESIGN_POSITION,mop

FRONT_DEPTH=2.6
BACK_DEPTH=4.16


class Paint(native_canvas.Canvas):
    surface='rear_left'
    def _emit(self,triangles,color,matrix,clips,name):
        obj=super()._emit(triangles,color,matrix,clips,name)
        if obj is not None:obj['window_surface']=self.surface
        return obj


def plane_at(camera,depth):
    forward=basis(camera)[2]
    return camera.location+forward*depth,forward


def point(camera,x,y,depth):
    p,n=plane_at(camera,depth);return ray_plane(camera,x,y,p,n)


def _transfer(canvas,camera,planes,role):
    materials=set();forward=basis(camera)[2]
    objects=[o for o in canvas.collection.all_objects if o.type=='MESH']
    for obj in objects:
        p,n=planes[obj['window_surface']];depths=[]
        # Monotone plane homothety is the retained chamber ordering rule;
        # it cannot invert dense strokes against coarse planar fill faces.
        amount=1-obj.get('canvas_order',0)*environment.PAINT_LAYER_FRACTION
        for v in obj.data.vertices:
            try:w=ray_plane(camera,v.co.x,-v.co.y,p,n)
            except ValueError as exc:
                raise ValueError(f'{obj.name} surface={obj["window_surface"]} design=({v.co.x},{-v.co.y}): {exc}') from exc
            w=camera.location+(w-camera.location)*amount
            v.co=w;depths.append((w-camera.location).dot(forward))
        attr=obj.data.attributes.new(name='ChamberDesignDepth',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',depths)
        for layer in obj.data.uv_layers:
            for loop in obj.data.loops:layer.data[loop.index].uv*=depths[loop.vertex_index]
        obj.matrix_world=Matrix.Identity(4);obj.data.update()
        obj['gravity_geometry_role']=role
        obj['gravity_source_pixels']=0
        for name in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            if hasattr(obj,name):setattr(obj,name,False)
        materials.update(obj.data.materials)
    visited=set()
    for mat in materials:environment._projective_uv(mat.node_tree,visited)
    return objects


def _wear(p,bounds,seed,amount=90):
    rng=random.Random(seed);x0,y0,x1,y1=bounds
    for i in range(amount):
        x=rng.uniform(x0,x1);y=rng.uniform(y0,y1)
        width=rng.uniform(.5,5.5);height=rng.uniform(.35,3.6)
        color=('827b88' if i%4==0 else '6d637a')+f'{rng.randrange(14,54):02x}'
        points=[(x-width,y),(x-width*.3,y-height),(x+width*.75,y-height*.6),
                (x+width,y+height*.2),(x+width*.1,y+height),(x-width*.7,y+height*.5)]
        room._poly(p,points,color)


def _wall(p,polygon,bounds,columns,rows,seed):
    p.c.save();p.c.new_path();p.c.move_to(*polygon[0])
    for xy in polygon[1:]:p.c.line_to(*xy)
    p.c.close_path();p.c.clip()
    fill=p.grad((bounds[0],bounds[1],bounds[2],bounds[3]),['343652','34334f','252d49'])
    room._poly(p,polygon,fill)
    room._material_wear(p,fill,.12,.48)
    room._painted_surface(p,fill,.28,(.027,.035))
    for i,(a,b) in enumerate(zip(columns,columns[1:])):
        pigment=p.grad((a,-40,b,320),['3a3b58','34334f','292e49'] if i%2 else ['30354f','38344f','2c324d'])
        room._poly(p,[(a,-100),(b,-100),(b,450),(a,450)],pigment)
        room._painted_surface(p,pigment,.20,(.041,.022))
    lines=[]
    for x in columns:lines.append([(x,-100),(x,bounds[3]+60)])
    for y in rows:lines.append([(bounds[0]-20,y),(bounds[2]+20,y+.006*(bounds[2]-bounds[0]))])
    room._batch_lines(p,lines,'202b48',1.6)
    room._batch_lines(p,[[(x+.9,y+.8) for x,y in q] for q in lines],'69647d45',.7)
    rng=random.Random(seed)
    for y in rows:
        for x in range(int(bounds[0]),int(bounds[2]),7):
            if rng.random()<.62:
                xx=x+rng.uniform(-2,2);yy=y+rng.uniform(-1.8,1.8)
                room._poly(p,[(xx,yy),(xx+rng.uniform(1,4),yy-.4),
                             (xx+rng.uniform(1,5),yy+rng.uniform(.6,2.4)),(xx-.6,yy+1.1)],
                           '8a7f8960' if rng.random()<.25 else '7467773a')
    _wear(p,bounds,seed+1,110)
    p.c.restore()


def _closed_mesh(scene,name,vertices,faces,material):
    mesh=bpy.data.meshes.new(name+'Mesh');mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    obj.data.materials.append(material);obj['gravity_native_closed_volume']=True
    obj['gravity_source_pixels']=0
    return obj


def _emission(name,color):
    mat=bpy.data.materials.new(name);mat.use_nodes=True;mat.node_tree.nodes.clear()
    e=mat.node_tree.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=linear_rgba(color)
    out=mat.node_tree.nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(e.outputs[0],out.inputs[0])
    mat['gravity_source_pixels']=0
    return mat


def _curve(scene,name,points,radius,material):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=radius
    data.bevel_resolution=2;data.use_fill_caps=True
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    for p,v in zip(spline.points,points):p.co=(*v,1)
    data.materials.append(material);obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj)
    obj['gravity_geometry_role']='native_chamber_pipe';obj['gravity_source_pixels']=0
    return obj


def build_stage(scene,camera):
    floor_p=Vector((0,0,0));floor_n=Vector((0,0,1))
    corner=ray_plane(camera,625,325,floor_p,floor_n)
    left=ray_plane(camera,40,373,floor_p,floor_n)
    right=ray_plane(camera,1000,445,floor_p,floor_n)
    left_n=(corner-left).cross(floor_n).normalized()
    right_n=(right-corner).cross(floor_n).normalized()
    planes={'rear_left':(corner,left_n),'rear_right':(corner,right_n),'floor':(floor_p,floor_n),
            'front':plane_at(camera,FRONT_DEPTH),'back_reveal':plane_at(camera,BACK_DEPTH)}
    p=Paint((0,0,960,540),2,name='WindowChamberPaint',scene=scene)
    p.surface='rear_left'
    _wall(p,[(-80,-100),(625,-100),(625,325),(-80,384)],(-80,-70,625,340),
          (-80,75,176,323,435,480,565,625),(172,298,324),8376)
    # Retain the observed gravity insignia as native broken painted arcs.
    room._elliptic_band(p,142,239,22,25,14,17,.15,5.95,'80704c99')
    p.box(137,236,27,7,'80704c99');p.box(145,246,14,7,'343551')
    # Wall pipe brackets and the two visible valve details belong to the wall.
    for y in (90,184,245,316):
        for x in (508,540):p.box(x-6,y,16,5,'282b48','43425b',.8)
    p.el(498,174,9,10,'252842','1c2542',1.4)
    p.el(498,173,5.6,6.6,'9c7a8a99',None)
    p.line([495,169,(501,176)],'29283f',2.7)
    p.el(548,224,11,13,'3a3653','292543',1.9)
    for a in (0,math.pi/2):
        p.line([548-8*math.cos(a),224-10*math.sin(a),
                (548+8*math.cos(a),224+10*math.sin(a))],'24253f',2.)
    p.surface='rear_right'
    _wall(p,[(625,-100),(1060,-100),(1060,464),(625,325)],(625,-60,1040,445),
          (625,653,668,715,765,840,930,1040),(175,318,349),8377)
    # Small scraped warning paint on the right plate, not invented words.
    for i in range(13):
        y=165+i*6.5;x=730-i*.20
        p.line([x,y,(x+28+(i%3)*3,y-1.5)],'a59b9b3d',.75)
    p.surface='floor'
    floor=[(-100,386),(625,325),(1100,477),(1100,900),(-100,900)]
    fill=p.grad((510,345,520,700),['39455e','3e4d68','27364e','1b283f'])
    room._poly(p,floor,fill);room._painted_surface(p,fill,.18,(.018,.033))
    room._soft_field(p,605,384,280,77,[(0,'71829b55'),(.48,'65789230'),(1,'65789200')])
    # Uneven connected paving and thin cracks. Every vertex lies on the floor.
    lines=[[(165,378),(530,361),(780,382)],[(326,420),(625,385),(964,422)],
           [(128,484),(492,439),(912,460)],[(485,356),(617,399),(705,475)],
           [(715,350),(643,380),(557,407),(534,425),(501,434)],
           [(625,385),(602,399),(645,416),(620,431)],[(477,382),(449,396),(475,408)]]
    room._batch_lines(p,lines,'8290a03b',.8)
    room._batch_lines(p,[[(x,y+1) for x,y in q] for q in lines],'1b2b4537',.7)
    stats=p.finalize();objects=_transfer(p,camera,planes,'native_chamber_wall_floor_paint')

    # Real pipe tubes stand proud of the wall instead of baking a pipe image.
    ink=_emission('WindowPipeInk','22263f');metal=_emission('WindowPipeMetal','42415b')
    pipes=[]
    paths=[[(431,-65),(431,312)],[(440,-65),(440,315)],
           [(510,-65),(510,260),(506,273),(494,279),(423,282)],
           [(519,-65),(519,324)],[(541,-65),(541,325)],[(550,-65),(550,326)],
           [(74,321),(478,310),(481,287)]]
    for i,path in enumerate(paths):
        pts=[ray_plane(camera,x,y,corner,left_n)-Vector(FORWARD)*.026 for x,y in path]
        depth=sum((q-camera.location).dot(Vector(FORWARD)) for q in pts)/len(pts)
        pipes.append(_curve(scene,f'WindowPipe_{i}_ink',pts,depth*.0018,ink))
        # Move inner color a little toward camera; both pieces are volumes.
        pipes.append(_curve(scene,f'WindowPipe_{i}_metal',[q-Vector(FORWARD)*depth*.0008 for q in pts],depth*.00095,metal))

    front=DATA['aperture_controls_8376']['front_opening']
    back=DATA['aperture_controls_8376']['rear_opening']
    fv=[point(camera,*xy,FRONT_DEPTH) for xy in front]
    bv=[point(camera,*xy,BACK_DEPTH) for xy in back]
    bevels=[]
    for i,color in enumerate(('35405a','354661','34445f','44516c')):
        j=(i+1)%4
        # A solid tapered wall section for each side of the aperture. The
        # adjacent faces share the exact front/rear edge coordinates.
        if i==2:
            # In the exact source the rear lower edge runs behind the
            # child's shirt/forearms. A single sloping wedge between both
            # observed edges cuts the visible torso at y520. Reconstruct a
            # stepped sill: recessed inner band behind the child, followed
            # by a forward return along the lower aperture edge. Both are
            # closed volumes, not a masked or camera-hidden window face.
            rear_front=[point(camera,*front[k],BACK_DEPTH) for k in (i,j)]
            quads=[(bv[i],bv[j],rear_front[1],rear_front[0]),
                   (rear_front[0],rear_front[1],fv[j],fv[i])]
            for part,quad in enumerate(quads):
                normal=(quad[1]-quad[0]).cross(quad[2]-quad[0]).normalized()
                # The band thickness goes away from the viewer. The return
                # thickness lies below the visible lower aperture boundary.
                if part==0:offset=Vector(FORWARD)*.065
                else:
                    if normal.dot(Vector(UP))>0:normal=-normal
                    offset=normal*.065
                verts=list(quad)+[v+offset for v in quad]
                obj=_closed_mesh(scene,f'WindowConnectedReveal_{i}_{part}',verts,
                  [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                  _emission(f'WindowRevealPaint_{i}_{part}',color))
                obj['gravity_geometry_role']='connected_thick_window_reveal'
                obj['gravity_window_sill']='source_occlusion_constrained_stepped_reconstruction'
                bevels.append(obj)
            continue
        side=(fv[j]-fv[i]).cross(bv[i]-fv[i]).normalized()
        thickness=.065
        verts=[fv[i],fv[j],bv[j],bv[i]]
        verts+= [v+side*thickness for v in verts]
        obj=_closed_mesh(scene,f'WindowConnectedReveal_{i}',verts,
           [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
           _emission(f'WindowRevealPaint_{i}',color))
        obj['gravity_geometry_role']='connected_thick_window_reveal';bevels.append(obj)
    front_p=Paint((0,0,960,540),2,name='WindowExteriorFaces',scene=scene);front_p.surface='front'
    for poly,color in [([(-200,-150),front[0],front[3],(-200,800)],'334057'),
        ([front[1],(1200,-150),(1200,800),front[2]],'29354e'),
        ([front[3],front[2],(1200,800),(-200,800)],'2b3a53')]:
        room._poly(front_p,poly,front_p.grad((0,200,950,650),[color,'202d45']))
    front_p.line([*front[3],front[2],(1100,513)],'192641',1.1)
    front_p.surface='back_reveal'
    front_p.line([*back[0],back[3],back[2],back[1]],'24314b',2.1)
    front_p.line([87,546,(764,412),(774,-80)],'66779580',1.5)
    frame_stats=front_p.finalize();frame_objects=_transfer(front_p,camera,planes,'native_window_frame_paint')

    # The reflection quad boundaries are real native glass-face markings,
    # clipped to its polygon. They naturally parallax with this glass plane.
    glass=Paint((0,0,960,540),2,name='WindowFrontGlass',scene=scene);glass.surface='front'
    glass.c.save();glass.c.new_path();glass.c.move_to(*front[0])
    for xy in front[1:]:glass.c.line_to(*xy)
    glass.c.close_path();glass.c.clip()
    room._poly(glass,front,'7487a009')
    for quad in DATA['glass_reflections_8376']:room._poly(glass,quad,'b5c5d270')
    glass.c.restore();glass_stats=glass.finalize()
    glass_planes=dict(planes);p0,n0=planes['front'];glass_planes['front']=(p0-n0*.004,n0)
    glass_objects=_transfer(glass,camera,glass_planes,'native_glass_diagonal_reflection')
    for o in glass_objects:o['gravity_glass_plane_depth_m']=FRONT_DEPTH
    return {'objects':objects+pipes+bevels+frame_objects+glass_objects,
            'planes':planes,'glass_objects':glass_objects,'reveal_objects':bevels,
            'stats':{'native_paint_triangles':stats['triangles']+frame_stats['triangles']+glass_stats['triangles'],
                     'pipe_volumes':len(pipes),'closed_reveal_sections':len(bevels),
                     'front_glass_depth_m':FRONT_DEPTH,'back_reveal_depth_m':BACK_DEPTH,
                     'floor_world_z':0,'floor_corner_world':list(corner),'source_pixels':0}}


def build_mop(scene):
    root=bpy.data.objects.new('WindowMopRoot',None);scene.collection.objects.link(root)
    wood=make_toon('WindowMopWood',('765537','a37d4d','cfa36b','d4b77c','e2c68c'),rim_strength=0)
    cap=make_toon('WindowMopCap',('211b30','30243d','44334c','4e3c52','584657'),rim_strength=0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.026,depth=1.8,location=(0,0,-.9))
    shaft=bpy.context.object;shaft.name='WindowMopWoodShaft';shaft.data.materials.append(wood)
    shaft.parent=root
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.034,location=(0,0,0))
    knob=bpy.context.object;knob.name='WindowMopDarkCap';knob.scale=(1.,.85,.98)
    knob.data.materials.append(cap);knob.parent=root
    objects=[shaft,knob]
    for obj in list(objects):
        hull=add_outline(obj,.0017);objects.append(hull)
        obj['gravity_geometry_role']='native_partial_foreground_mop';obj['gravity_source_pixels']=0
    return {'root':root,'cap':knob,'objects':objects,'depth_m':2.2}


def set_mop(prop,camera,frame,keyframe=False):
    state=mop(frame);prop['root'].location=point(camera,*state['screen_top'],prop['depth_m'])
    # A world-vertical wood handle with a small observed lean.
    prop['root'].rotation_euler=(0,state['tilt_radians'],0)
    if keyframe:
        prop['root'].keyframe_insert(data_path='location',frame=frame)
        prop['root'].keyframe_insert(data_path='rotation_euler',frame=frame)


def build_fx(scene,camera,frame):
    state=mop(frame);x,y=state['screen_top'];p=Paint((0,0,960,540),2,name=f'WindowContactFx_{frame}',scene=scene)
    p.surface='contact'
    if state['contact']>0:
        alpha=round(230*state['contact']);color='f5f2ee'+f'{alpha:02x}'
        p.el(x,y,10,10,None,color,1.1)
        for a,reach in ((.2,28),(1.8,35),(3.55,37),(5.0,28)):
            p.line([x+14*math.cos(a),y+14*math.sin(a),
                    (x+reach*math.cos(a),y+reach*math.sin(a))],color,1.05)
    if state['return_ring']>0:
        gain=state['return_ring'];color='bbc6dc'+f'{round(126*gain):02x}'
        p.el(x,y-1,19+5*(1-gain),19+5*(1-gain),None,color,.8)
        p.line([x-17,y+12,(x-9,y+19,x+9,y+22,x+21,y+8)],color,.65)
    stats=p.finalize();objects=_transfer(p,camera,{'contact':plane_at(camera,2.16)},'native_mop_contact_spark_and_ring')
    for obj in objects:obj['gravity_source_frame']=frame
    return {'objects':objects,'receipt':{'frame':frame,'mop':state,'objects':len(objects),'triangles':stats['triangles'],'source_pixels':0}}
