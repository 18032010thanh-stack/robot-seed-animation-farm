"""POST-only connected massif, expanding shelf and owned shock/dust repair.

Native vertices, volume shaders and saved keys. No reference raster is read.
The PRE scene and camera are preserved by the entry's exact-state gate.
"""
from __future__ import annotations
import math
import random

import bpy
from mathutils import Vector

from research.mountain_landscape_v1 import environment as base
from research.mountain_landscape_v1.geometry import Mesh, bough_tree
from research.mountain_landscape_r02 import clouds
from volumetric.materials import linear_rgba

POST = base.POST
TAU = math.tau
PREFIX = 'MOUNTAIN POST R02 '


def only_post(obj):
    base.animate_visibility(obj, pre=False, post=True)
    obj['native_semantic_scope'] = 'PART11_015 source21716-21744 only'


def hidden_post(obj):
    # Objects such as the original forest had no visibility Action. Without
    # explicit PRE anchors, a first hidden key at21716 extrapolates backwards.
    pre_hidden=bool(obj.hide_render)
    for frame in (21646,21713):
        obj.hide_render=pre_hidden
        obj.keyframe_insert(data_path='hide_render',frame=frame)
    for frame in POST:
        obj.hide_render = True
        obj.keyframe_insert(data_path='hide_render', frame=frame)
    for curve in obj.animation_data.action.fcurves:
        if curve.data_path=='hide_render':
            for key in curve.keyframe_points:key.interpolation='CONSTANT'


def stage_height(x, y, stage):
    height = base.terrain_height(x, y)
    relief = (2.8*math.sin(x*.29+y*.15)+2.3*math.cos(y*.32-x*.08))
    relief *= base.smooth(.3, 10., height)
    if stage == 0:
        return height
    return max(0., height*(.86 if stage == 1 else .47)+relief*(1. if stage == 1 else .6))


def shape_object(name, collection, materials, points_by_stage, faces, face_mats):
    mesh = Mesh()
    mesh.indexed(points_by_stage[0], faces, face_mats)
    obj = mesh.object(PREFIX+name, collection, materials)
    obj.shape_key_add(name='Intact connected support')
    for label, points in zip(('Fractured attached support', 'Collapsed attached support'), points_by_stage[1:]):
        key = obj.shape_key_add(name=label)
        for datum, point in zip(key.data, points):
            datum.co = point
    only_post(obj)
    for frame in POST:
        fracture = base.signal([(21716,0.),(21720,.12),(21728,.60),(21735,1.),(21744,0.)], frame)
        collapse = base.signal([(21716,0.),(21735,0.),(21744,1.)], frame)
        for label, value in (('Fractured attached support',fracture), ('Collapsed attached support',collapse)):
            key = obj.data.shape_keys.key_blocks[label]
            key.value = value
            key.keyframe_insert(data_path='value', frame=frame)
    return obj


def connected_massif(collection, materials):
    # A single welded, closed core supplies material behind every crag. The
    # polar sampling is merely topology: visible crags use irregular XY cells.
    rng = random.Random(21735020)
    points = [(1.8,3.)]
    sectors, rings = 84, 15
    for j in range(1,rings+1):
        for i in range(sectors):
            a = i*TAU/sectors + .025*math.sin(i*1.7+j*.83)
            radius = 108.*j/rings*(1.+.027*math.sin(a*5+j))
            points.append((1.8+radius*math.cos(a), 3.+radius*math.sin(a)))
    faces=[];mats=[]
    for i in range(sectors):
        faces.append((0,1+i,1+(i+1)%sectors));mats.append(0)
    for j in range(rings-1):
        a=1+j*sectors;b=a+sectors
        for i in range(sectors):
            q=(i+1)%sectors
            faces.extend(((a+i,b+i,b+q),(a+i,b+q,a+q)))
            mats.extend((1 if rng.random()<.24 else 0,2 if rng.random()<.18 else 0))
    lower_start=len(points)
    points.extend(points[-sectors:])
    outer=1+(rings-1)*sectors
    for i in range(sectors):
        q=(i+1)%sectors
        faces.append((outer+i,lower_start+i,lower_start+q,outer+q));mats.append(2)
    faces.append(tuple(range(len(points)-1,lower_start-1,-1)));mats.append(2)
    stages=[[(x,y,stage_height(x,y,k) if n<lower_start else -.5)
             for n,(x,y) in enumerate(points)] for k in range(3)]
    core=shape_object('closed connected fractured core',collection,materials,stages,faces,mats)
    crags=[];root_depth=[]
    # Unequal, nonconcentric cells share the same changing support. Their
    # deep feet stay inside the closed core; only the separate debris can fly.
    for j in range(12):
        for i in range(13):
            x=-75+i*12.4+rng.uniform(-3.8,3.8)
            y=-68+j*12.3+rng.uniform(-3.8,3.8)
            if math.hypot(x-1.8,y-3)>76:continue
            n=rng.choice((5,6,7));a0=rng.random()*TAU
            footprint=[]
            for p in range(n):
                a=a0+p*TAU/n
                footprint.append((x+math.cos(a)*rng.uniform(6.1,9.5),
                                  y+math.sin(a)*rng.uniform(6.1,9.5)))
            strata=[]
            cap_offsets=[rng.uniform(-2.7,4.1) for _ in range(n)]
            for stage in range(3):
                top=[]
                for p,(xx,yy) in enumerate(footprint):
                    if stage==0:z=base.terrain_height(xx,yy)+.07
                    else:
                        z=stage_height(x,y,stage)+cap_offsets[p]*(1. if stage==1 else .62)
                        z+=2.2 if stage==1 else .9
                    top.append((xx,yy,max(.1,z)))
                floor=min(stage_height(xx,yy,stage) for xx,yy in footprint)*.48-1.6
                strata.append([(xx,yy,floor) for xx,yy in footprint]+top)
                root_depth.append(min(stage_height(xx,yy,stage)-floor for xx,yy in footprint))
            pf=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
            pf.extend((p,(p+1)%n,(p+1)%n+n,p+n) for p in range(n))
            pm=[2,0]+[2 if (p+i+j)%4==0 else 1 for p in range(n)]
            obj=shape_object(f'attached irregular crag {len(crags):03d}',collection,materials,strata,pf,pm)
            obj['root_support']='deep overlap with connected core at all three authored states'
            crags.append(obj)
    return [core]+crags, {'connected_core':core.name,'attached_crags':len(crags),
        'minimum_authored_root_burial_world':min(root_depth),
        'independent_radial_ring_lift_removed':True,'loose_debris_owner_unchanged':True}


def expanding_shelf(collection, materials):
    # A closed continuous scarp replaces thin disconnected plates. Elliptic
    # depth is required by the wide front face in the fixed source camera.
    sectors=144;rings=11;coords=[(0.,0.,0.)]
    for j in range(1,rings+1):
        q=j/rings
        for i in range(sectors):
            a=TAU*i/sectors
            rough=1.+.035*math.sin(a*9+.3)+.022*math.sin(a*17)
            coords.append((q*rough*math.cos(a),q*rough*math.sin(a),q))
    lower_start=len(coords);coords.extend(coords[-sectors:])
    faces=[];mats=[]
    for i in range(sectors):faces.append((0,i+1,(i+1)%sectors+1));mats.append(0)
    for j in range(rings-1):
        a=1+j*sectors;b=a+sectors
        for i in range(sectors):
            k=(i+1)%sectors
            faces.extend(((a+i,b+i,b+k),(a+i,b+k,a+k)))
            mats.extend((0 if (i+2*j)%7 else 1,1 if (i+3*j)%9==0 else 0))
    outer=1+(rings-1)*sectors
    for i in range(sectors):
        k=(i+1)%sectors;faces.append((outer+i,lower_start+i,lower_start+k,outer+k));mats.append(1 if i%5 else 2)
    faces.append(tuple(range(len(coords)-1,lower_start-1,-1)));mats.append(2)
    mesh=Mesh();mesh.indexed([(x,y,-.4) for x,y,q in coords],faces,mats)
    obj=mesh.object(PREFIX+'connected expanding shelf and deep front scarp',collection,materials)
    obj.shape_key_add(name='Buried shelf basis')
    phases=[(21716,90.,1.10,.25),(21720,105.,1.22,2.1),
            (21728,146.,1.50,7.3),(21735,195.,1.82,12.),(21744,265.,1.86,13.5)]
    keys=[]
    for frame,radius,stretch,height in phases:
        key=obj.shape_key_add(name=f'Connected shelf source{frame}')
        for n,((x,y,q),datum) in enumerate(zip(coords,key.data)):
            angle=math.atan2(y,x)
            ridge=(.32+.62*base.smooth(.13,.70,q))
            ridge+=.11*math.sin(angle*11+q*7)+.065*math.sin(angle*23-q*13)
            z=max(.08,height*ridge) if n<lower_start else -.4
            datum.co=(x*radius,y*radius*stretch,z)
        keys.append(key)
    for frame in POST:
        weights=[0.]*len(phases)
        for j in range(len(phases)-1):
            a,b=phases[j][0],phases[j+1][0]
            if a<=frame<=b:
                u=(frame-a)/(b-a);weights[j]=1-u;weights[j+1]=u;break
        for key,weight in zip(keys,weights):
            key.value=weight;key.keyframe_insert(data_path='value',frame=frame)
    only_post(obj)
    return obj,{'closed_connected_surface':True,'phases_world':[list(p) for p in phases],
                'bottom_world_z':-.4,'independent_plate_row_gaps':0,
                'front_depth_is_source_constrained_camera_hypothesis':True}


def foreground_heat(material, state):
    """Add an owned ground response under the separate foreground dust echo."""
    t=material.node_tree;n=t.nodes;l=t.links
    # The old landscape heat owner is upstream of the one AO/contact mix.
    contact=next(node for node in n if node.bl_idname=='ShaderNodeMixRGB' and
                 node.blend_type=='MULTIPLY' and abs(node.inputs[0].default_value-.32)<1e-5)
    old=contact.inputs[1].links[0].from_socket
    for link in list(contact.inputs[1].links):l.remove(link)
    geo=n.new('ShaderNodeNewGeometry');offset=n.new('ShaderNodeVectorMath');offset.operation='SUBTRACT'
    offset.inputs[1].default_value=(0,-415.,0);l.new(geo.outputs['Position'],offset.inputs[0])
    stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.,.73,0.)
    l.new(offset.outputs[0],stretch.inputs[0]);length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(stretch.outputs[0],length.inputs[0])
    radius=n.new('ShaderNodeValue');radius.name='Owned foreground echo radius'
    divide=n.new('ShaderNodeMath');divide.operation='DIVIDE';l.new(length.outputs['Value'],divide.inputs[0]);l.new(radius.outputs[0],divide.inputs[1])
    fall=n.new('ShaderNodeMapRange');fall.clamp=True;fall.interpolation_type='SMOOTHSTEP'
    fall.inputs['From Min'].default_value=.25;fall.inputs['From Max'].default_value=1.55
    fall.inputs['To Min'].default_value=.42;fall.inputs['To Max'].default_value=0.;l.new(divide.outputs[0],fall.inputs['Value'])
    mix=n.new('ShaderNodeMixRGB');mix.name='Owned dust echo ground response';l.new(fall.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);mix.inputs[2].default_value=linear_rgba('a17962')
    l.new(mix.outputs[0],contact.inputs[1])
    for frame in POST:
        original=base.signal([(21716,8),(21720,31),(21724,65),(21728,95),(21735,151),(21744,219)],frame)
        radius.outputs[0].default_value=max(3.,58.*(original/151.)**1.3)
        radius.outputs[0].keyframe_insert(data_path='default_value',frame=frame)


def post_forest(state, collection):
    rng=random.Random(21735021);field=state['field_nodes']['warm'].id_data
    material=base.landscape_material('POST R02 dark blue crown and owned heat',field,'2b4267',forest=True)
    foreground_heat(material,state)
    palette=[linear_rgba(c) for c in ('223655','293f60','304766','263d5c','364a65','2c4162')]
    objects=[];mesh=Mesh();count=0;hill_count=0;radius_range=[100.,0.];summed=0.
    def add(x,y,hill):
        nonlocal mesh,count,hill_count,summed
        z=base.terrain_height(x,y) if hill else .1*math.sin(x*.035)*math.sin(y*.032)
        h=rng.uniform(.70,1.05) if hill else rng.uniform(.90,1.55)
        width=rng.uniform(.34,.48) if hill else rng.uniform(.53,.86)
        if hill and z>42:h*=.7;width*=.84
        pigment=palette[rng.randrange(len(palette))]
        bough_tree(mesh,(x,y,z),h,width,rng,pigment,math.hypot(x,y))
        count+=1;hill_count+=bool(hill);summed+=math.pi*width*width
        radius_range[0]=min(radius_range[0],width);radius_range[1]=max(radius_range[1],width)
        if count%900==0:
            obj=mesh.object(PREFIX+f'post grove batch {len(objects):03d}',collection,[material]);only_post(obj)
            objects.append(obj);mesh=Mesh()
    for j in range(204):
        y=-105+j*1.04
        for i in range(210):
            x=-109+i*1.04+rng.uniform(-.45,.45);yy=y+rng.uniform(-.45,.45)
            if base.terrain_height(x,yy)<.7 or base.exposed_channel(x,yy):continue
            if rng.random()>.85+.10*math.sin(x*.13)*math.cos(yy*.11):continue
            add(x,yy,True)
    step=2.10
    for j in range(310):
        y=-535+j*step
        for i in range(296):
            x=-310+i*step+rng.uniform(-.95,.95);yy=y+rng.uniform(-.95,.95)
            if math.hypot(x,yy)<103:continue
            density=.82+.14*math.sin(x*.047+math.sin(yy*.021))*math.cos(yy*.039)
            if rng.random()>density:continue
            add(x,yy,False)
    if mesh.faces:
        obj=mesh.object(PREFIX+f'post grove batch {len(objects):03d}',collection,[material]);only_post(obj);objects.append(obj)
    groundmat=base.landscape_material('POST R02 grounded forest response',field,'1f3150')
    foreground_heat(groundmat,state)
    old=bpy.data.objects['MOUNTAIN forest ground shadow receiver']
    ground=old.copy();ground.animation_data_clear();ground.data=old.data.copy();ground.name=PREFIX+'ground under expanding shelf and forest'
    ground.data.materials.clear();ground.data.materials.append(groundmat);collection.objects.link(ground);only_post(ground)
    return objects+[ground],{'genuine_trees':count,'hill_trees':hill_count,'base_trees':count-hill_count,
        'crown_radius_range_world':radius_range,'base_placement_step_world':step,
        'summed_crown_circle_area_not_union_or_visual_coverage':summed,
        'old_tree_data_changed':0,'heat_clearance_source_field_preserved':True}


def ray_to_horizontal(scene,u,v,z):
    cam=scene.camera;f=1920*cam.data.lens/cam.data.sensor_width
    ray=cam.matrix_world.to_quaternion()@Vector(((u-960)/f,(540-v)/f,-1))
    origin=cam.matrix_world.translation
    return origin+ray*((z-origin.z)/ray.z)


def shock_rings(scene,collection):
    scene.frame_set(21735);bpy.context.view_layer.update()
    material=bpy.data.materials['MOUNTAIN shock wave luminous edge']
    specs=[('upper suspended wave',16.,[(298,600),(1622,600),(960,574),(960,626)],1.),
           ('lower foreground echo',8.,[(202,713),(1714,713),(960,639),(960,789)],.64)]
    objects=[];receipts=[]
    for name,height,guides,alpha in specs:
        left,right,top,bottom=[ray_to_horizontal(scene,*p,height) for p in guides]
        cx=(left.x+right.x)/2;cy=(top.y+bottom.y)/2
        rx=(right.x-left.x)/2;ry=abs(top.y-bottom.y)/2
        # Sparse construction anchors establish one finite world ellipse.
        # Subsequent expansion follows the retained source-event radius law.
        if alpha==1.:mat=material
        else:
            mat=bpy.data.materials.new(PREFIX+name+' pigment');mat.use_nodes=True;t=mat.node_tree;t.nodes.clear()
            em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=linear_rgba('fff4cf');em.inputs[1].default_value=3.2
            tr=t.nodes.new('ShaderNodeBsdfTransparent');mix=t.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=alpha
            out=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(tr.outputs[0],mix.inputs[1]);t.links.new(em.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
        mesh=Mesh();segments=256;width=.105
        for i in range(segments):
            a=i*TAU/segments
            for offset,dz in ((-width,-.035),(width,-.035),(width,.035),(-width,.035)):
                mesh.vertex((cx+(rx+offset)*math.cos(a),cy+(ry+offset)*math.sin(a),height+dz))
        for i in range(segments):
            for j in range(4):mesh.faces.append((i*4+j,((i+1)%segments)*4+j,((i+1)%segments)*4+(j+1)%4,i*4+(j+1)%4));mesh.materials.append(0)
        obj=mesh.object(PREFIX+name,collection,[mat]);obj.shape_key_add(name='Observed source21735 world ellipse')
        expanded=obj.shape_key_add(name='World expansion with fixed line width')
        for i,datum in enumerate(expanded.data):
            a=(i//4)*TAU/segments;datum.co.x+=rx*2*math.cos(a);datum.co.y+=ry*2*math.sin(a)
        expanded.slider_min=-.5;expanded.slider_max=1.
        for frame in POST:
            original=base.signal([(21716,8),(21720,31),(21724,65),(21728,95),(21735,151),(21744,219)],frame)
            growth=(original/151.)**1.3
            expanded.value=(growth-1.)/2;expanded.keyframe_insert(data_path='value',frame=frame)
        only_post(obj);objects.append(obj)
        receipts.append({'owner':name,'world_center':[cx,cy,height],'radii_at21735':[rx,ry],
                         'source21735_sparse_guides_px':guides,'fixed_line_half_width':width,
                         'emission_strength_unchanged':3.2,'expansion_power':1.3,
                         'depth_is_a_construction_hypothesis_not_unique_source_recovery':True})
    return objects,receipts


def dust_volume(collection,name,center,scale,density,emission):
    # Closed ellipsoid envelope; a real participating medium, not a planar
    # transparent ring. Native generated coordinates own finite edge falloff.
    mesh=Mesh();segments=72;latitudes=24
    mesh.vertex((0,0,-1))
    for j in range(1,latitudes):
        a=-math.pi/2+math.pi*j/latitudes
        for i in range(segments):
            b=TAU*i/segments
            mesh.vertex((math.cos(a)*math.cos(b),math.cos(a)*math.sin(b),math.sin(a)))
    top=len(mesh.vertices);mesh.vertex((0,0,1))
    for i in range(segments):
        mesh.faces.append((0,1+(i+1)%segments,1+i));mesh.materials.append(0)
    for j in range(latitudes-2):
        for i in range(segments):
            a=1+j*segments+i;b=1+j*segments+(i+1)%segments
            mesh.faces.append((a,b,b+segments,a+segments));mesh.materials.append(0)
    last=1+(latitudes-2)*segments
    for i in range(segments):
        mesh.faces.append((last+i,last+(i+1)%segments,top));mesh.materials.append(0)
    mat=bpy.data.materials.new(PREFIX+name+' medium');mat.use_nodes=True;t=mat.node_tree;t.nodes.clear();n=t.nodes;l=t.links
    coord=n.new('ShaderNodeTexCoord');shift=n.new('ShaderNodeVectorMath');shift.operation='SUBTRACT';shift.inputs[1].default_value=(.5,.5,.5);l.new(coord.outputs['Generated'],shift.inputs[0])
    length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(shift.outputs[0],length.inputs[0])
    edge=n.new('ShaderNodeMapRange');edge.clamp=True;edge.interpolation_type='SMOOTHSTEP';edge.inputs['From Min'].default_value=.12;edge.inputs['From Max'].default_value=.50;edge.inputs['To Min'].default_value=1.;edge.inputs['To Max'].default_value=0.;l.new(length.outputs['Value'],edge.inputs['Value'])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4.5;noise.inputs['Detail'].default_value=2.;noise.inputs['Roughness'].default_value=.62;l.new(coord.outputs['Generated'],noise.inputs['Vector'])
    texture=n.new('ShaderNodeMath');texture.operation='MULTIPLY';l.new(noise.outputs['Fac'],texture.inputs[0]);l.new(edge.outputs['Result'],texture.inputs[1])
    amount=n.new('ShaderNodeValue');amount.name='Source-timed dust envelope amount'
    gate=n.new('ShaderNodeMath');gate.operation='MULTIPLY';l.new(texture.outputs[0],gate.inputs[0]);l.new(amount.outputs[0],gate.inputs[1])
    den=n.new('ShaderNodeMath');den.operation='MULTIPLY';den.inputs[1].default_value=density;l.new(gate.outputs[0],den.inputs[0])
    power=n.new('ShaderNodeMath');power.operation='MULTIPLY';power.inputs[1].default_value=emission;l.new(gate.outputs[0],power.inputs[0])
    volume=n.new('ShaderNodeVolumePrincipled');volume.inputs['Color'].default_value=linear_rgba('ce9675');volume.inputs['Anisotropy'].default_value=.18
    volume.inputs['Emission Color'].default_value=linear_rgba('e6aa7e');l.new(den.outputs[0],volume.inputs['Density']);l.new(power.outputs[0],volume.inputs['Emission Strength'])
    out=n.new('ShaderNodeOutputMaterial');l.new(volume.outputs['Volume'],out.inputs['Volume'])
    obj=mesh.object(PREFIX+name,collection,[mat]);obj.location=center;only_post(obj)
    for frame in POST:
        progress=base.signal([(21716,.05),(21720,.22),(21728,.62),(21735,1.),(21744,1.25)],frame)
        obj.scale=(scale[0]*progress,scale[1]*progress,scale[2]*(.35+.65*min(1.,progress)))
        obj.keyframe_insert(data_path='scale',frame=frame)
        amount.outputs[0].default_value=base.signal([(21716,.10),(21720,.36),(21728,.72),(21735,1.),(21744,.66)],frame)
        amount.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    return obj


def post_clouds(scene,collection):
    scene.frame_set(21735);bpy.context.view_layer.update()
    materials=[clouds.material('POST R02 curved lobe body','849edb','637fc2'),
               clouds.material('POST R02 finite cloud side','708bcb','5c77ba')]
    pale=base.simple_material('POST R02 restrained cloud facet','91aae2');materials.append(pale)
    lobes=[(-.49,-.08,.10,.21),(-.34,.0,.17,.34),(-.12,.05,.23,.44),
           (.12,.02,.20,.34),(.32,-.04,.17,.28),(.48,-.07,.10,.20)]
    objects=[]
    banks=[('left high bank',(-22,274),560,142,1530,26),
           ('left middle bank',(270,347),750,140,1565,24),
           ('left lower bank',(351,411),530,101,1590,22),
           ('right high bank',(1855,249),470,172,1540,30),
           ('right middle bank',(1400,349),440,108,1570,23),
           ('right low bank',(1330,397),310,105,1600,21)]
    for name,center,width,height,depth,thickness in banks:
        outline=clouds.lobe_outline(center,width,height,lobes)
        obj=clouds.volume(scene,collection,'POST '+name,outline,depth,thickness,materials)
        only_post(obj);objects.append(obj)
    # Open gestures and genuine negative spaces at source scale. No closed
    # racetrack ribbon or enormous repeated four-layer cloud wall is retained.
    paths=[('upper left open crown',[(249,-31,7),(278,54,45),(339,72,66),(410,29,34),(506,-36,2)],1660,15),
           ('upper left hanging tongue',[(247,183,1),(305,167,24),(352,138,33),(406,111,23),(448,80,2)],1650,13),
           ('central open hook',[(795,272,1),(845,245,20),(922,223,28),(1001,230,1)],1570,11),
           ('central lower shard',[(813,278,2),(870,288,19),(955,271,17),(1009,250,1)],1565,9),
           ('long right open sweep',[(1195,170,3),(1245,125,43),(1350,109,36),(1512,100,18),(1792,56,1)],1750,14),
           ('long right return strand',[(1245,240,1),(1364,204,25),(1550,155,13),(1779,75,1)],1740,12),
           ('right low open band',[(1190,322,1),(1318,298,16),(1512,279,16),(1704,239,2)],1730,11),
           ('central lower tongue',[(636,355,1),(749,331,9),(892,313,17),(1040,287,1)],1595,9)]
    for name,knots,depth,thickness in paths:
        obj=clouds.wisp(scene,collection,'POST '+name,knots,depth,thickness,materials)
        only_post(obj);objects.append(obj)
    return objects,{'finite_cloud_volumes':len(objects),'placement_reference_frame':21735,
                    'shared_R02_lobe_and_open_path_methods':True,'camera_parenting':False,
                    'exact_cloud_continuity_and_softness_unapproved':True}


def patch(scene,state):
    scene.frame_set(21646);bpy.context.view_layer.update()
    collection=bpy.data.collections.new('MOUNTAIN POST R02 connected destruction and shock owners')
    scene.collection.children.link(collection)
    hidden=[state['terrain'],*state['trees'],*state['post_clouds'],*state['rings'],state['dust'],
            bpy.data.objects['MOUNTAIN forest ground shadow receiver']]
    hidden.extend(item['object'] for item in state['fragments']+state['shelves'])
    for obj in hidden:hidden_post(obj)
    field=state['field_nodes']['warm'].id_data
    rockmats=[base.landscape_material('POST R02 warm attached top',field,'a77f69',bare=True),
              base.landscape_material('POST R02 rust fracture scarp',field,'735266',bare=True),
              base.landscape_material('POST R02 deep contact facet',field,'41415b')]
    core,core_receipt=connected_massif(collection,rockmats)
    shelf,shelf_receipt=expanding_shelf(collection,rockmats)
    forest,forest_receipt=post_forest(state,collection)
    rings,ring_receipt=shock_rings(scene,collection)
    dust=[dust_volume(collection,'foreground warm shock envelope',(0,-415,10),(125,108,26),.012,.011),
          dust_volume(collection,'shelf attached airborne dust mantle',(0,-130,12),(195,220,20),.004,.0032),
          dust_volume(collection,'massif warm suspended plume',(0,-8,28),(65,54,52),.007,.0045)]
    cloud_objects,cloud_receipt=post_clouds(scene,collection)
    for obj in collection.objects:
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:key.interpolation='CONSTANT' if curve.data_path=='hide_render' else 'LINEAR'
    return {'collection':collection,'added':[obj.name for obj in collection.objects],
            'old_hidden_post':[obj.name for obj in hidden],'core':core,'shelf':shelf,'rings':rings,
            'receipt':{'massif':core_receipt,'shelf':shelf_receipt,'forest':forest_receipt,
                       'shock_rings':ring_receipt,'dust_volume_objects':[obj.name for obj in dust],
                       'clouds':cloud_receipt,'source_cut_and_original_camera_and_event_field_unchanged':True}}
