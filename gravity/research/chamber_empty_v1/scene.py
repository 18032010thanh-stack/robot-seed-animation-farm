"""Native retained chamber, reflective depressed floor and physical window.

Every pigment, fracture, print and glint is Blender mesh/curve/material data.
Source images are never imported. Wall art is the retained V1 editable asset,
re-anchored once to this shot's first observed room view, then kept static.
"""
import math,random,sys
import bpy
from mathutils import Vector,Matrix
import native_canvas
import room_native
from volumetric import environment
from volumetric.camera import ray_plane,basis
from volumetric.materials import linear_rgba
from controls import *


class _EndWalls(Exception):pass


class WallCanvas(native_canvas.Canvas):
    def _emit(self,triangles,color,matrix,clips,name):
        frame=sys._getframe(1);line=0
        while frame:
            if frame.f_code.co_name=='draw_room' and frame.f_code.co_filename.endswith('room_native.py'):
                line=frame.f_lineno;break
            frame=frame.f_back
        if line>=1469:raise _EndWalls()
        # Use a real deep window, green rails, bench and orange pad below.
        if 1360<=line<=1406 or 1420<=line<=1468:return None
        obj=super()._emit(triangles,color,matrix,clips,name)
        if obj:obj['retained_room_source_line']=line
        return obj


def _collection(scene,name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c


def _mesh(collection,name,verts,faces,material):
    data=bpy.data.meshes.new(name+'_mesh');data.from_pydata(verts,[],faces);data.update()
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
    obj.data.materials.append(material);obj['gravity_reference_images']=0
    return obj


def _curve(collection,name,points,mat,radius=.008,cyclic=False):
    data=bpy.data.curves.new(name+'_curve','CURVE');data.dimensions='3D';data.resolution_u=2
    data.bevel_depth=radius;data.bevel_resolution=2
    s=data.splines.new('POLY');s.points.add(len(points)-1)
    for q,co in zip(s.points,points):q.co=(*co,1.)
    s.use_cyclic_u=cyclic
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);data.materials.append(mat)
    obj['gravity_reference_images']=0;return obj


def _flat(name,color):
    mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;n.clear()
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=linear_rgba(color)
    mat.node_tree.links.new(em.outputs[0],out.inputs[0]);return mat


def _opacity(mat,name,initial=1.):
    n,l=mat.node_tree.nodes,mat.node_tree.links;out=next(o for o in n if o.bl_idname=='ShaderNodeOutputMaterial')
    source=out.inputs['Surface'].links[0].from_socket;l.remove(out.inputs['Surface'].links[0])
    mix=n.new('ShaderNodeMixShader');mix.name=name;mix.inputs[0].default_value=initial
    trans=n.new('ShaderNodeBsdfTransparent');l.new(trans.outputs[0],mix.inputs[1]);l.new(source,mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
    return mix.inputs[0]


def _warm_material(mat):
    if mat.get('empty_chamber_warm'):return
    mat['empty_chamber_warm']=True;n,l=mat.node_tree.nodes,mat.node_tree.links
    # Source change is a warm spill stronger at the window/right wall. The
    # vault's far-left blue field stays cool. This is one shared material
    # event, not a per-frame image/brightness fit or camera-space relighting.
    for emission in [x for x in list(n) if x.bl_idname=='ShaderNodeEmission']:
        color=emission.inputs['Color'];source=color.links[0].from_socket if color.is_linked else None
        if source:l.remove(color.links[0])
        geom=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Position'],sep.inputs[0])
        ran=n.new('ShaderNodeMapRange');ran.clamp=True
        ran.inputs['From Min'].default_value=-6.;ran.inputs['From Max'].default_value=2.2
        ran.inputs['To Min'].default_value=.08;ran.inputs['To Max'].default_value=1.
        l.new(sep.outputs['X'],ran.inputs[0])
        strength=n.new('ShaderNodeValue');strength.name='EmptyRoomWarm';strength.outputs[0].default_value=0.
        factor=n.new('ShaderNodeMath');factor.operation='MULTIPLY';l.new(strength.outputs[0],factor.inputs[0]);l.new(ran.outputs[0],factor.inputs[1])
        gain=n.new('ShaderNodeMixRGB');gain.blend_type='MIX';gain.inputs[1].default_value=(1,1,1,1);gain.inputs[2].default_value=(3.65,1.82,.89,1)
        l.new(factor.outputs[0],gain.inputs[0])
        multiply=n.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1
        if source:l.new(source,multiply.inputs[1])
        else:multiply.inputs[1].default_value=color.default_value
        l.new(gain.outputs[0],multiply.inputs[2]);l.new(multiply.outputs[0],color)


def wall_planes(camera):
    up=Vector((0,0,1));corner=Vector(ground_point(790,300));left=Vector(ground_point(0,304));right=Vector(ground_point(1100,307))
    return {'left':(corner,(left-corner).cross(up).normalized()),
            'right':(corner,(right-corner).cross(up).normalized())}


def _hole_outside(poly,hole):
    # Convex aperture subtraction preserves both UV and color interpolation.
    parts=[];remaining=poly
    for a,b in zip(hole,hole[1:]+hole[:1]):
        def distance(v):return (b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0])
        outside=environment._clip(remaining,distance,False)
        if len(outside)>=3:parts.append(outside)
        remaining=environment._clip(remaining,distance,True)
        if not remaining:break
    return parts


def build_retained_walls(scene,camera):
    canvas=WallCanvas((0,0,960,540),2,name='EmptyRetainedV1Walls',scene=scene,layer_step=.003)
    try:room_native.draw_room(canvas)
    except _EndWalls:pass
    stats=canvas.finalize();planes=wall_planes(camera);objects=[];materials=set()
    h_inv=Matrix(WALL_H).inverted();hole=[]
    for x,y in WINDOW_OPENING:
        q=h_inv@Vector((x,y,1));hole.append((q.x/q.z,q.y/q.z))
    all_objects=list(canvas.collection.all_objects);anchor=max(o.get('canvas_order',0) for o in all_objects)
    forward=Vector(FORWARD)
    for obj in all_objects:
        mesh=obj.data;order=obj.get('canvas_order',0)
        if order<=1:obj.hide_render=True;continue
        uv_names=[u.name for u in mesh.uv_layers];color_specs=[(a.name,a.data_type,a.domain) for a in mesh.color_attributes]
        vertices=[];faces=[];values=[];depths=[]
        for polygon in mesh.polygons:
            poly=[]
            for li in polygon.loop_indices:
                loop=mesh.loops[li];v=mesh.vertices[loop.vertex_index].co;row=[v.x,-v.y]
                for uv in uv_names:row.extend(mesh.uv_layers[uv].data[li].uv)
                for name,kind,domain in color_specs:row.extend(mesh.color_attributes[name].data[li if domain=='CORNER' else loop.vertex_index].color)
                poly.append(tuple(row))
            for side,part in environment._pieces(poly):
                if side=='floor':continue
                point,normal=planes[side]
                for piece in (_hole_outside(part,hole) if side=='left' else [part]):
                    for j in range(1,len(piece)-1):
                        ids=[]
                        for row in (piece[0],piece[j],piece[j+1]):
                            x,y,w=warp(*row[:2]);p=ray_plane(camera,x,y,point,normal)
                            p=camera.location+(p-camera.location)*(1+(anchor-order)*environment.PAINT_LAYER_FRACTION)
                            depth=(p-camera.location).dot(forward)/w
                            ids.append(len(vertices));vertices.append(tuple(p));values.append(row[2:]);depths.append(depth)
                        faces.append(tuple(ids))
        if not faces:obj.hide_render=True;continue
        data=bpy.data.meshes.new(obj.name+'_static_empty_wall');data.from_pydata(vertices,[],faces);data.update()
        for mat in mesh.materials:data.materials.append(mat);materials.add(mat)
        attr=data.attributes.new(name='ChamberDesignDepth',type='FLOAT',domain='POINT');attr.data.foreach_set('value',depths)
        for i,name in enumerate(uv_names):
            uv=data.uv_layers.new(name=name)
            for loop in data.loops:
                k=loop.vertex_index;uv.data[loop.index].uv=(values[k][2*i]*depths[k],values[k][2*i+1]*depths[k])
        for i,(name,kind,domain) in enumerate(color_specs):
            attr=data.color_attributes.new(name=name,type=kind,domain=domain);offset=len(uv_names)*2+i*4
            for loop in data.loops:
                attr.data[loop.index if domain=='CORNER' else loop.vertex_index].color=values[loop.vertex_index][offset:offset+4]
        obj.data=data;obj.matrix_world=Matrix.Identity(4)
        obj['gravity_source']='retained_V1_editable_room_art';obj['gravity_scene_surface']='static native chamber wall'
        obj['gravity_source_pixels']=0
        obj.visible_diffuse=False;obj.visible_glossy=True;obj.visible_transmission=True;obj.visible_shadow=False
        objects.append(obj)
    visited=set()
    for mat in materials:environment._projective_uv(mat.node_tree,visited);_warm_material(mat)
    return {'objects':objects,'materials':materials,'planes':planes,'stats':stats,
            'wall_camera_homography':WALL_H,'source_pixels':0,'reflection_contributors':len(objects)}


def _prism(collection,name,front,offset,material):
    n=len(front);v=[tuple(p) for p in front]+[tuple(Vector(p)+Vector(offset)) for p in front]
    faces=[tuple(range(n)),tuple(range(n,2*n))[::-1]]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return _mesh(collection,name,v,faces,material)


def build_window(scene,camera,room,head_api):
    collection=_collection(scene,'Empty physical observation window');point,normal=room['planes']['left']
    # Inward normal faces the camera. All frame/reveal pieces have real depth.
    if normal.dot(camera.location-point)<0:normal=-normal
    project=lambda q:ray_plane(camera,*q,point,normal)
    outer=[project(q)+normal*.012 for q in WINDOW_OUTER]
    inner=[project(q)+normal*.013 for q in WINDOW_OPENING]
    metal=_flat('Empty observation frame','626b82');edge=_flat('Empty frame ink','27243d');_warm_material(metal)
    rear_material=_flat('Empty window corridor backing','62575e');_warm_material(rear_material)
    reveal_material=_flat('Empty deep window reveal','30304b');_warm_material(reveal_material)
    objects=[];depth=.72
    for i in range(4):
        j=(i+1)%4
        objects.append(_prism(collection,'Empty window metal '+str(i),[outer[i],outer[j],inner[j],inner[i]],normal*-.12,metal))
        objects.append(_mesh(collection,'Empty window reveal '+str(i),[inner[i],inner[j],inner[j]-normal*depth,inner[i]-normal*depth],[(0,1,2,3)],reveal_material))
    objects.append(_mesh(collection,'Empty far window backing',[p-normal*(depth+.12) for p in inner],[(0,1,2,3)],rear_material))
    for poly in (outer,inner):objects.append(_curve(collection,'Empty frame perimeter',poly,edge,.012,True))
    # The shared elderly character is physically behind the aperture. Its
    # lower face is hidden by the actual sill, not a camera-space crop.
    head_point=ray_plane(camera,575.,160.,point-normal*.35,normal)
    cleaner=head_api.build_head(scene,radius=.27,view='source_front')
    cleaner['root'].location=head_point
    cleaner['root']['gravity_source_identity']='bald elderly cleaner; PART05_005 far-window peek'
    cleaner['root']['gravity_window_sill_occlusion']='physical frame and wall aperture'
    # Native diagonal reflections on the glass plane; no bitmap/transmission
    # substitute. The aperture and rear backing remain actual geometry.
    glass_mat=_flat('Empty pale glass tint','78909c');glass_alpha=_opacity(glass_mat,'EmptyGlassAlpha',.065)
    front_glass=[p-normal*.035 for p in inner]
    objects.append(_mesh(collection,'Empty native glass tint',front_glass,[(0,1,2,3)],glass_mat))
    reflect=_flat('Empty glass diagonal reflection','bcb7b1');_opacity(reflect,'GlassReflectionOpacity',.43)
    for poly in [((521,109),(565,161),(572,162),(521,101)),((521,123),(546,161),(554,161),(521,114))]:
        verts=[ray_plane(camera,*q,point-normal*.032,normal) for q in poly]
        objects.append(_mesh(collection,'Empty diagonal glass reflection',verts,[(0,1,2,3)],reflect))
    return {'objects':objects,'outer_world':outer,'inner_world':inner,'normal':normal,
            'cleaner':cleaner,'cleaner_peak':head_point,'depth_m':depth,
            'head_source':'research/cleaner_character_v1/head.py','glass_alpha':glass_alpha}


def _floor_material(name,reflective=False):
    mat=bpy.data.materials.new(name);mat.use_nodes=True;n,l=mat.node_tree.nodes,mat.node_tree.links;n.clear()
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission')
    warm=n.new('ShaderNodeValue');warm.name='EmptyRoomWarm';warm.outputs[0].default_value=0
    color=n.new('ShaderNodeMixRGB');color.inputs[1].default_value=linear_rgba('566780' if reflective else '58677e');color.inputs[2].default_value=linear_rgba('aa897d' if reflective else 'aa8174')
    l.new(warm.outputs[0],color.inputs[0])
    geo=n.new('ShaderNodeNewGeometry');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=11.;noise.inputs['Detail'].default_value=3.;l.new(geo.outputs['Position'],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.70;ramp.inputs['To Max'].default_value=1.10;l.new(noise.outputs['Fac'],ramp.inputs[0])
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;l.new(color.outputs[0],tint.inputs[1]);l.new(ramp.outputs[0],tint.inputs[2]);l.new(tint.outputs[0],em.inputs[0])
    if reflective:
        glossy=n.new('ShaderNodeBsdfAnisotropic');glossy.inputs['Color'].default_value=(.86,.86,.86,1);glossy.inputs['Roughness'].default_value=.075
        mix=n.new('ShaderNodeMixShader');amount=n.new('ShaderNodeMapRange');amount.inputs['To Min'].default_value=.055;amount.inputs['To Max'].default_value=.73;l.new(warm.outputs[0],amount.inputs[0]);l.new(amount.outputs[0],mix.inputs[0]);l.new(em.outputs[0],mix.inputs[1]);l.new(glossy.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
        mat['gravity_reflection']='true Cycles glossy ray reflection of the actual static chamber'
    else:l.new(em.outputs[0],out.inputs[0])
    mat['gravity_source_pixels']=0;return mat


def build_floor(scene,camera):
    c=_collection(scene,'Empty chamber physical floor and basin');cx,cy=BASIN_CENTER;r=BASIN_RADIUS;n=192
    floor_mat=_floor_material('Empty cool to warm floor');bowl_mat=_floor_material('Empty real reflective depression',True)
    def rings(name,profile,material):
        vertices=[(cx+radius*math.cos(2*math.pi*i/n),cy+radius*math.sin(2*math.pi*i/n),z) for radius,z in profile for i in range(n)]
        faces=[]
        for j in range(len(profile)-1):
            for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        o=_mesh(c,name,vertices,faces,material)
        for p in o.data.polygons:p.use_smooth=True
        return o
    floor=rings('Native floor with a real circular opening',[(30.,0.),(r,0.)],floor_mat)
    bank=rings('Native sloped depression bank',[(r,0.),(r*.965,-.035),(r*.88,-.12),(r*.79,-.17)],bowl_mat)
    vertices=[(cx,cy,-.17)]+[(cx+r*.79*math.cos(2*math.pi*i/n),cy+r*.79*math.sin(2*math.pi*i/n),-.17) for i in range(n)]
    disk=_mesh(c,'Native flat reflective depression bottom',vertices,[(0,1+i,1+(i+1)%n) for i in range(n)],bowl_mat)
    ink=_flat('Empty basin and cracks dark ink','24243d');edge=_flat('Empty exposed crack edge','aab0bc');_warm_material(edge)
    objects=[floor,bank,disk]
    for scale,z,width in ((1.,.002,.007),(.80,-.162,.0045)):
        pts=[(cx+r*scale*math.cos(2*math.pi*i/256),cy+r*scale*math.sin(2*math.pi*i/256),z) for i in range(256)]
        objects.append(_curve(c,'Static depression contour',pts,ink,width,True))
    # The observed irregular fracture network is attached to the actual
    # floor; it is not a generic radial star, nor a screen-space matte.
    cracks=[[(265,369),(256,356),(248,354),(237,345),(225,342),(214,338)],
       [(316,368),(306,361),(309,348),(285,341),(297,334),(278,325),(288,319)],
       [(365,367),(389,357),(402,348),(390,339),(404,326),(428,319)],
       [(425,375),(476,353),(490,342),(507,335),(524,333),(520,329)],
       [(489,386),(598,371),(684,369),(756,358),(800,351),(847,339)],
       [(517,403),(670,410),(712,404),(782,412),(870,404),(960,409)],
       [(514,428),(639,451),(710,450),(812,468),(960,478)],
       [(471,454),(580,502),(669,505),(736,536),(960,560)],
       [(417,466),(472,540),(511,575)],[(284,467),(250,501),(200,534),(154,560)],
       [(164,440),(113,458),(61,464),(0,491)],[ (142,414),(69,412),(0,420)],
       [(215,376),(164,367),(130,357),(90,355),(84,352)],
       [(248,379),(199,360),(165,356),(143,349),(138,346)]]
    for i,path in enumerate(cracks):
        points=[]
        for x,y in path:
            q=Vector(ground_point(x,y,.003))
            if (q-Vector((cx,cy,0))).xy.length<r*.995:continue
            points.append(q)
        if len(points)<2:continue
        objects.append(_curve(c,'Native observed floor fracture '+str(i),points,ink,.012 if i<10 else .009))
        objects.append(_curve(c,'Native fracture bevel '+str(i),[q+Vector((-.009,.003,.003)) for q in points],edge,.004))
    # Long pale floor scratches, inherited V1 native line treatment.
    scratch=_flat('Empty pale floor scuff','a0a9ba');_opacity(scratch,'EmptyFloorScuffOpacity',.18);_warm_material(scratch)
    for path in [[(-80,369),(199,342),(466,341),(1020,377)],[(15,458),(223,406),(490,387),(1015,432)],
                 [(66,551),(277,449),(473,422),(1030,500)],[(386,304),(500,354),(711,540)],
                 [(605,312),(639,359),(813,540)],[(905,309),(861,375),(820,560)]]:
        objects.append(_curve(c,'Native floor surface scuff',[ground_point(x,y,.005) for x,y in path],scratch,.006))
    # Sparse irregular dark pigment on the observed right foreground area.
    # World-attached procedural polygons preserve parallax with the new view.
    rng=random.Random(8437);mottle=_flat('Empty right foreground mottling','25314b');_opacity(mottle,'EmptyMottlingOpacity',.63);_warm_material(mottle)
    for i in range(96):
        x=rng.uniform(475,1040);y=rng.uniform(438,620)
        if ((x-750)/340)**2+((y-533)/105)**2>1.:continue
        rx=rng.uniform(4,15);ry=rng.uniform(2,5)
        contour=[ground_point(x+rx*math.cos(j*math.pi/4)*rng.uniform(.7,1.2),y+ry*math.sin(j*math.pi/4)*rng.uniform(.7,1.2),.004) for j in range(8)]
        objects.append(_mesh(c,'Native floor mottle '+str(i),contour,[tuple(range(8))],mottle))
    return {'objects':objects,'collection':c,'floor':floor,'bank':bank,'disk':disk,'materials':[floor_mat,bowl_mat],
            'real_opening_radius_m':r,'basin_bottom_z':-.17,'reflection_source':'actual static native wall objects',
            'crack_paths':len(cracks)}


def build_room_props(scene,camera,room):
    c=_collection(scene,'Empty retained style pipes bench pad');objects=[]
    leftp,leftn=room['planes']['left'];rightp,rightn=room['planes']['right']
    if rightn.dot(camera.location-rightp)<0:rightn=-rightn
    if leftn.dot(camera.location-leftp)<0:leftn=-leftn
    ink=_flat('Empty prop ink','25233c');green=_flat('Empty rail olive paint','5e663f');_warm_material(green)
    for index,dy in enumerate((-3.5,0,3.5)):
        pts=[ray_plane(camera,x,y+dy,rightp+rightn*.08,rightn) for x,y in ((768,184),(1005,144))]
        objects.append(_curve(c,'Physical green rail ink '+str(index),pts,ink,.031))
        objects.append(_curve(c,'Physical green rail core '+str(index),[p+rightn*.012 for p in pts],green,.022))
    bench=_flat('Empty bench muted paint','76644e');_warm_material(bench)
    def wall_prism(name,poly,plane,normal,depth,mat):
        q=[ray_plane(camera,*p,plane+normal*.03,normal) for p in poly]
        objects.append(_prism(c,name,q,-normal*depth,mat));objects.append(_curve(c,name+' outline',q,ink,.011,True))
    wall_prism('Native shallow bench',[(838,240),(1060,230),(1060,238),(837,247)],rightp,rightn,.22,bench)
    wall_prism('Native bench left bracket',[(858,248),(868,247),(891,277),(883,280)],rightp,rightn,.12,bench)
    wall_prism('Native bench top block',[(873,231),(947,228),(947,235),(873,237)],rightp,rightn,.20,bench)
    for x in (790,842):
        points=[ray_plane(camera,x,y,rightp+rightn*.04,rightn) for y in (184,281)]
        objects.append(_curve(c,'Native rail bench support',points,ink,.022))
    skirting=_flat('Empty native wall skirting','303246');_warm_material(skirting)
    wall_prism('Native left chamber skirting',[(359,272),(742,272),(742,297),(359,300)],leftp,leftn,.10,skirting)
    wall_prism('Native right chamber skirting',[(786,272),(1060,285),(1060,304),(786,299)],rightp,rightn,.10,skirting)
    pad=_flat('Empty source orange floor pad','b47b37');_warm_material(pad)
    wall_prism('Native long orange pad',[(510,290),(779,290),(779,298),(510,301)],leftp,leftn,.25,pad)
    wall_prism('Native raised orange pad',[(520,280),(594,282),(594,291),(520,291)],leftp,leftn,.34,pad)
    for x in (551,):
        pts=[ray_plane(camera,x,y,leftp+leftn*.035,leftn) for y in (281,291)]
        objects.append(_curve(c,'Orange pad joint',pts,ink,.012))
    return {'objects':objects,'rails':3,'bench_prisms':3,'orange_pad_prisms':2}


def _sample(start,segments,steps=18):
    result=[Vector(start)];a=Vector(start)
    for values in segments:
        b,c,d=(Vector(values[i:i+2]) for i in (0,2,4))
        for j in range(1,steps+1):
            t=j/steps;u=1-t;result.append(a*u**3+b*(3*u*u*t)+c*(3*u*t*t)+d*t**3)
        a=d
    return result


def _surface_z(x,y):
    r=math.hypot(x-BASIN_CENTER[0],y-BASIN_CENTER[1])/BASIN_RADIUS
    profile=((0.,-.17),(.79,-.17),(.88,-.12),(.965,-.035),(1.,0.),(100.,0.))
    for (a,za),(b,zb) in zip(profile,profile[1:]):
        if a<=r<=b:return za+(zb-za)*(r-a)/(b-a)
    return 0.


def _surface_guide(camera,x,y,lift=.003):
    right,up,forward=basis(camera);f=960*camera.data.lens/camera.data.sensor_width
    d=forward+right*((x-480+960*camera.data.shift_x)/f)+up*((270-y+960*camera.data.shift_y)/f)
    origin=camera.location
    if d.z>=0:raise ValueError('Source floor effect guide must look down')
    lo=0.;hi=(origin.z+.3)/(-d.z)
    for _ in range(42):
        t=(lo+hi)*.5;q=origin+d*t
        if q.z>_surface_z(q.x,q.y):lo=t
        else:hi=t
    q=origin+d*((lo+hi)*.5);q.z+=lift;return q


def build_dark_prints(scene,camera,floor):
    c=_collection(scene,'Empty initial native foot impressions');objects=[]
    outlines=[((284,414),[(296,407,313,408,317,415),(319,420,309,423,305,427),
         (303,431,312,435,313,440),(308,448,281,452,260,455),
         (249,455,246,450,249,443),(252,438,266,433,268,426),(270,421,277,417,284,414)]),
       ((390,404),[(407,397,425,403,429,410),(432,416,424,421,426,425),
         (437,428,447,434,445,438),(438,444,416,444,398,441),
         (385,439,377,435,380,430),(386,425,395,424,391,419),(384,414,383,408,390,404)])]
    pigment=_flat('Empty compressed sole pigment','414961');alpha=_opacity(pigment,'DarkPrintAlpha',1.)
    ink=_flat('Empty foot impression crease','29283e');ink_alpha=_opacity(ink,'DarkPrintAlpha',1.)
    ridge=_flat('Empty print pale relief','7c889d');ridge_alpha=_opacity(ridge,'DarkPrintAlpha',1.)
    _warm_material(pigment);_warm_material(ridge)
    for index,(start,segments) in enumerate(outlines):
        chart=_sample(start,segments);points=[_surface_guide(camera,*q,.007) for q in chart[:-1]]
        objects.append(_mesh(c,'Native compressed sole '+str(index),points,[tuple(range(len(points)))],pigment))
        objects.append(_curve(c,'Native irregular foot rim '+str(index),points,ink,.005,True))
        rng=random.Random(8440+index)
        cx=sum(q.x for q in chart)/len(chart);cy=sum(q.y for q in chart)/len(chart)
        for j in range(24):
            edge=chart[round((len(chart)-2)*j/24.)];t=rng.uniform(.25,.72)
            end=Vector((cx,cy))*(1-t)+edge*t
            mid=(edge+end)*.5+Vector((rng.uniform(-2,2),rng.uniform(-2,2)))
            points=[_surface_guide(camera,*q,.010) for q in (edge,mid,end)]
            objects.append(_curve(c,'Native compressed print fold '+str(index)+' '+str(j),points,ink,.0027))
            if j%3==0:objects.append(_curve(c,'Native compressed print lit fold', [p+Vector((.003,0,.001)) for p in points],ridge,.0021))
    return {'objects':objects,'alpha_sockets':[alpha,ink_alpha,ridge_alpha],'source_states':'dark paired compressed impressions8437→fade8455'}


def build_late_prints(scene,end_camera,floor):
    c=_collection(scene,'Empty pale granular native footprints');objects=[]
    outlines=[((192,485),[(211,462,232,457,248,474),(259,487,254,500,268,504),
          (270,529,254,551,226,560),(208,573,169,579,159,559),
          (146,542,161,518,172,506),(180,495,185,492,192,485)]),
        ((377,489),[(367,472,370,451,387,444),(410,438,430,450,441,471),
          (457,483,464,512,461,530),(456,548,433,548,414,539),
          (396,532,377,523,373,508),(371,501,375,495,377,489)])]
    white=_flat('Empty pale print outline','e8e2db');outline_alpha=_opacity(white,'WhitePrintOutlineAlpha',0.)
    grain=_flat('Empty pale native print grains','e9e3d9');grain_alpha=_opacity(grain,'WhitePrintGrainAlpha',0.)
    grain_verts=[];grain_faces=[];world_profiles=[]
    rng=random.Random(8476)
    for index,(start,segments) in enumerate(outlines):
        points=[_surface_guide(end_camera,*q,.007) for q in _sample(start,segments,32)[:-1]];world_profiles.append(points)
        objects.append(_curve(c,'Native pale footprint contour '+str(index),points,white,.0018,True))
        for j in range(410):
            t=rng.random()*len(points);i=int(t);point=points[i].lerp(points[(i+1)%len(points)],t-i)
            tangent=(points[(i+1)%len(points)]-points[i]).normalized();normal=Vector((-tangent.y,tangent.x,0))
            point+=normal*rng.uniform(-.011,.011);point.z=_surface_z(point.x,point.y)+rng.uniform(.008,.012)
            radius=rng.uniform(.0017,.0044);start_index=len(grain_verts)
            for a in (0,2.1,4.2):grain_verts.append(tuple(point+Vector((radius*math.cos(a),radius*math.sin(a),0))))
            grain_faces.append((start_index,start_index+1,start_index+2))
    objects.append(_mesh(c,'Native individual chalk granules',grain_verts,grain_faces,grain))
    sparkle=_flat('Empty source glint','f3efdf');glint_alpha=_opacity(sparkle,'SourceGlintAlpha',0.)
    center=_surface_guide(end_camera,592,457,.014);right,up,forward=basis(end_camera)
    # Small native light-streak geometry is attached to this world contact;
    # it has no reference-image texture or full-frame compositing surface.
    for axis,length in ((right,.12),(up,.095)):
        objects.append(_curve(c,'Native basin glint',[center-axis*length,center,center+axis*length],sparkle,.002))
    sweep_mat=_flat('Empty surface polish streak','e8ded4');sweep_alpha=_opacity(sweep_mat,'SourceSweepAlpha',0.)
    for start,segments in [((101,483),[(148,467,206,454,277,461)]),((263,471),[(299,448,335,439,370,432)]),
                           ((474,418),[(491,408,511,397,532,391)])]:
        pts=[_surface_guide(end_camera,*q,.010) for q in _sample(start,segments,24)]
        objects.append(_curve(c,'Native brief basin polish curve',pts,sweep_mat,.0038))
    radial=[math.hypot(p.x-BASIN_CENTER[0],p.y-BASIN_CENTER[1])/BASIN_RADIUS for contour in world_profiles for p in contour]
    return {'objects':objects,'outline_alpha':outline_alpha,'grain_alpha':grain_alpha,
            'glint_alpha':glint_alpha,'sweep_alpha':sweep_alpha,'granules':len(grain_faces),
            'footprint_max_basin_radius_fraction':max(radial),'footprint_world_profiles':world_profiles,
            'source_states':'pale outline8476→granular contour8521; actual surface ray intersections'}


def set_events(scene,window,dark,late,frame,keyframe=False):
    s=state(frame)
    for mat in bpy.data.materials:
        if not mat.use_nodes:continue
        for node in mat.node_tree.nodes:
            if node.name.startswith('EmptyRoomWarm'):
                node.outputs[0].default_value=s['warm']
                if keyframe:node.outputs[0].keyframe_insert('default_value',frame=frame)
    for socket in dark['alpha_sockets']:
        socket.default_value=s['dark_print']
        if keyframe:socket.keyframe_insert('default_value',frame=frame)
    values={'outline_alpha':s['white_print']*(1-.82*s['granular']),
            'grain_alpha':s['white_print']*(.18+.82*s['granular']),
            'glint_alpha':s['glint'],'sweep_alpha':s['sweep']}
    for name,value in values.items():
        late[name].default_value=value
        if keyframe:late[name].keyframe_insert('default_value',frame=frame)
    cleaner=window['cleaner']['root'];cleaner.location=window['cleaner_peak']+Vector((0,0,-.70*(1-s['cleaner_peek'])))
    if keyframe:cleaner.keyframe_insert('location',frame=frame)
    return s
