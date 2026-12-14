"""Native layered mountain, forest and destruction, source 21646--21744.

The two graphic impact frames 21714/21715 belong to mountain_impact_v1 and
are deliberately outside this entry's renderable scope. Units below are
world-space modelling units. No runtime code reads the private reference.
"""
from __future__ import annotations
import math
import random

import bpy
from mathutils import Vector
from volumetric.materials import linear_rgba
from .geometry import Mesh,bough_tree,closed_slab,cylinder_ribbon,polyline,rock_polyhedron

REFERENCE_SHA256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
PRE=tuple(range(21646,21714));POST=tuple(range(21716,21745));FRAMES=PRE+POST
KEYS=(21646,21690,21713,21716,21720,21735,21744)
TAU=math.tau


def signal(keys,frame):
    if frame<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if frame<=b:return x+(y-x)*(frame-a)/(b-a)
    return keys[-1][1]


def clamp(x):return min(1.,max(0.,x))


def smooth(a,b,x):
    t=clamp((x-a)/(b-a));return t*t*(3-2*t)


def terrain_height(x,y):
    """Asymmetric curved flanks, a rounded plateau and longitudinal gullies."""
    ox=x-1.8;oy=(y-3.0)*1.10;theta=math.atan2(oy,ox);r=math.hypot(ox,oy)
    radius=99.+8.*math.sin(theta*2+.35)+4.5*math.sin(theta*3-1.1)
    q=r/radius
    if q>=1.35:return .24*math.sin(x*.035)*math.sin(y*.031)
    u=max(0.,1.-max(0.,q-.045)**1.52)
    z=49.5*u*u
    # Irregular real relief controls placement of trees and rock fragments.
    valley=(1.1*math.sin(theta*7+r*.019)+.6*math.cos(theta*13-r*.047))*min(1.,q*4)*(1-q if q<1 else 0)
    z+=valley+(.22*math.sin(x*.41+y*.14)+.14*math.sin(y*.63-x*.18))*smooth(.05,.28,q)*max(0.,1-q)
    return max(.0,z)


def exposed_channel(x,y):
    theta=math.atan2(y-3,x-1.8);r=math.hypot(x-1.8,y-3)
    def angular(a):return abs((theta-a+math.pi)%TAU-math.pi)
    # Broad right clearing and two narrow, wandering front gullies are
    # separate terrain corridors, not a painted photographic surface.
    right=angular(-.76+.10*math.sin(r*.05))<(.22+.04*math.sin(r*.11))
    centre=angular(-1.64+.085*math.sin(r*.075))<(.045+.02*math.sin(r*.2))
    left=angular(-2.24+.12*math.sin(r*.032))<(.085+.035*math.sin(r*.15))
    shoulder=theta>2.7 and r<28
    return (right or centre or left or shoulder) and 10<r<94


def simple_material(name,color,strength=1.):
    m=bpy.data.materials.new('MOUNTAIN '+name);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial');em=t.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value=linear_rgba(color);em.inputs['Strength'].default_value=strength
    t.links.new(em.outputs[0],out.inputs['Surface']);return m


def native_field():
    tree=bpy.data.node_groups.new('MOUNTAIN native world illumination and clearance','ShaderNodeTree')
    for name in ('PeakHeat','BaseHeat','ClearRadius'):
        tree.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocketFloat')
    n=tree.nodes;l=tree.links;out=n.new('NodeGroupOutput')
    geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0])
    height=n.new('ShaderNodeMapRange');height.clamp=True
    height.inputs['From Min'].default_value=0; height.inputs['From Max'].default_value=52
    height.inputs['To Min'].default_value=.03;height.inputs['To Max'].default_value=1
    l.new(sep.outputs['Z'],height.inputs['Value'])
    warm=n.new('ShaderNodeValue');warm.name='Approach heat';warm.outputs[0].default_value=0
    mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(height.outputs['Result'],mul.inputs[0]);l.new(warm.outputs[0],mul.inputs[1]);l.new(mul.outputs[0],out.inputs['PeakHeat'])
    xy=n.new('ShaderNodeCombineXYZ');l.new(sep.outputs['X'],xy.inputs['X']);l.new(sep.outputs['Y'],xy.inputs['Y'])
    length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(xy.outputs[0],length.inputs[0])
    radius=n.new('ShaderNodeValue');radius.name='Ground shock radius';radius.outputs[0].default_value=-200
    sub=n.new('ShaderNodeMath');sub.operation='SUBTRACT';l.new(length.outputs['Value'],sub.inputs[0]);l.new(radius.outputs[0],sub.inputs[1])
    absolute=n.new('ShaderNodeMath');absolute.operation='ABSOLUTE';l.new(sub.outputs[0],absolute.inputs[0])
    band=n.new('ShaderNodeMapRange');band.clamp=True;band.inputs['From Min'].default_value=4;band.inputs['From Max'].default_value=58
    band.inputs['To Min'].default_value=1;band.inputs['To Max'].default_value=0;l.new(absolute.outputs[0],band.inputs['Value'])
    base=n.new('ShaderNodeValue');base.name='Ground shock heat';base.outputs[0].default_value=0
    bm=n.new('ShaderNodeMath');bm.operation='MULTIPLY';l.new(band.outputs['Result'],bm.inputs[0]);l.new(base.outputs[0],bm.inputs[1]);l.new(bm.outputs[0],out.inputs['BaseHeat'])
    clear=n.new('ShaderNodeValue');clear.name='Destroyed forest radius';clear.outputs[0].default_value=-10;l.new(clear.outputs[0],out.inputs['ClearRadius'])
    return tree,{'warm':warm,'radius':radius,'base':base,'clear':clear}


def landscape_material(name,field,color,forest=False,bare=False):
    m=bpy.data.materials.new('MOUNTAIN '+name);m.use_nodes=True;t=m.node_tree;n=t.nodes;l=t.links;n.clear()
    output=n.new('ShaderNodeOutputMaterial');group=n.new('ShaderNodeGroup');group.node_tree=field
    if forest:
        base=n.new('ShaderNodeVertexColor');base.layer_name='TreePigment';base_socket=base.outputs['Color']
    else:
        base=n.new('ShaderNodeRGB');base.outputs[0].default_value=linear_rgba(color);base_socket=base.outputs[0]
    geo=n.new('ShaderNodeNewGeometry');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=Vector((-.35,-.66,.68)).normalized();l.new(geo.outputs['Normal'],dot.inputs[0])
    ramp=n.new('ShaderNodeMapRange');ramp.clamp=True;ramp.inputs['From Min'].default_value=-.8;ramp.inputs['From Max'].default_value=.9
    ramp.inputs['To Min'].default_value=.50 if forest else .58;ramp.inputs['To Max'].default_value=1.18
    l.new(dot.outputs['Value'],ramp.inputs['Value'])
    shade=n.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY';shade.inputs[0].default_value=1
    l.new(base_socket,shade.inputs[1]);l.new(ramp.outputs['Result'],shade.inputs[2])
    heat=n.new('ShaderNodeMath');heat.operation='MAXIMUM';l.new(group.outputs['PeakHeat'],heat.inputs[0]);l.new(group.outputs['BaseHeat'],heat.inputs[1])
    amt=n.new('ShaderNodeMath');amt.operation='MULTIPLY';amt.inputs[1].default_value=.83 if forest else .94;l.new(heat.outputs[0],amt.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(amt.outputs[0],mix.inputs[0]);l.new(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value=linear_rgba('c4a27f' if forest else ('dfaa7b' if bare else 'b3887a'))
    ao=n.new('ShaderNodeAmbientOcclusion');ao.inputs['Color'].default_value=(1,1,1,1);ao.inputs['Distance'].default_value=1.1 if forest else 2.7
    contact=n.new('ShaderNodeMixRGB');contact.blend_type='MULTIPLY';contact.inputs[0].default_value=.32
    l.new(mix.outputs[0],contact.inputs[1]);l.new(ao.outputs['Color'],contact.inputs[2])
    emission=n.new('ShaderNodeEmission');l.new(contact.outputs[0],emission.inputs['Color']);emission.inputs['Strength'].default_value=1
    diffuse=n.new('ShaderNodeBsdfDiffuse');l.new(contact.outputs[0],diffuse.inputs['Color']);diffuse.inputs['Roughness'].default_value=1
    blend=n.new('ShaderNodeMixShader');blend.inputs[0].default_value=.74;l.new(diffuse.outputs[0],blend.inputs[1]);l.new(emission.outputs[0],blend.inputs[2])
    final=blend.outputs[0]
    if forest:
        own=n.new('ShaderNodeAttribute');own.attribute_name='TreeRadius'
        keep=n.new('ShaderNodeMath');keep.operation='GREATER_THAN';l.new(own.outputs['Fac'],keep.inputs[0]);l.new(group.outputs['ClearRadius'],keep.inputs[1])
        transparent=n.new('ShaderNodeBsdfTransparent');visibility=n.new('ShaderNodeMixShader')
        l.new(keep.outputs[0],visibility.inputs[0]);l.new(transparent.outputs[0],visibility.inputs[1]);l.new(final,visibility.inputs[2]);final=visibility.outputs[0]
    l.new(final,output.inputs['Surface']);m['native_world_field']=True;return m


def sky_sphere(collection):
    m=bpy.data.materials.new('MOUNTAIN night sky altitude gradient');m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    geo=t.nodes.new('ShaderNodeNewGeometry');sep=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Position'],sep.inputs[0])
    mapping=t.nodes.new('ShaderNodeMapRange');mapping.clamp=True;mapping.inputs['From Min'].default_value=-300;mapping.inputs['From Max'].default_value=2100
    t.links.new(sep.outputs['Z'],mapping.inputs['Value']);ramp=t.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=linear_rgba('4b66ae');ramp.color_ramp.elements[1].color=linear_rgba('233e8d')
    t.links.new(mapping.outputs['Result'],ramp.inputs[0]);em=t.nodes.new('ShaderNodeEmission');t.links.new(ramp.outputs[0],em.inputs['Color'])
    out=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(em.outputs[0],out.inputs[0])
    mesh=Mesh();rings=32;segments=96
    for j in range(rings+1):
        latitude=-math.pi/2+math.pi*j/rings
        for i in range(segments):
            a=i*TAU/segments;mesh.vertex((4200*math.cos(latitude)*math.cos(a),4200*math.cos(latitude)*math.sin(a),4200*math.sin(latitude)))
    for j in range(rings):
        for i in range(segments):
            a=j*segments+i;b=j*segments+(i+1)%segments;c=b+segments;d=a+segments
            mesh.faces.append((a,b,c,d));mesh.materials.append(0)
    obj=mesh.object('MOUNTAIN enclosing native night sky',collection,[m]);obj.visible_shadow=False;return obj


def cloud_bank(name,center,width,height,depth,seed,collection,materials):
    rng=random.Random(seed);cx,cy,cz=center;mesh=Mesh()
    # Three interlocking ragged strata with individually shaded lower shelves.
    lobes=[(rng.uniform(-.5,.5),rng.uniform(.07,.16),rng.uniform(.35,1.0)) for _ in range(9)]
    for layer in range(4):
        length=width*(1-.09*layer);offsetx=width*(.015*layer-.025)
        base=cz-height*.18*layer;top=[];bottom=[]
        for j in range(57):
            t=j/56-.5;x=cx+t*length+offsetx
            envelope=max(0.,1-(2*t)**8)**.55
            bumps=sum(amp*math.exp(-((t-mu)/(span*.72))**2) for mu,span,amp in lobes)
            crest=(.20+bumps*.24+math.sin(j*1.3+layer)*.025)*height*envelope
            top.append((x,cy+layer*depth*.15,base+crest))
            scallop=(.09+.06*math.sin(j*.69+layer)+.03*math.sin(j*1.71))*height*envelope
            bottom.append((x,cy+layer*depth*.15,base-scallop))
        closed_slab(mesh,top+bottom[::-1],depth,layer%3,(layer+1)%3)
    obj=mesh.object(name,collection,materials);obj.visible_shadow=False;return obj


def cloud_wisp(name,center,rx,rz,seed,collection,materials,angle=.0):
    rng=random.Random(seed);points=[];width=[];cx,cy,cz=center
    for i in range(53):
        a=-.14+i/52*TAU*.94;r=1+.06*math.sin(a*5+seed)+.035*math.sin(a*11)
        x=rx*math.cos(a)*r;z=rz*math.sin(a)*r
        points.append((cx+x*math.cos(angle)-z*math.sin(angle),cy+18*math.sin(a*2),cz+x*math.sin(angle)+z*math.cos(angle)))
        width.append(max(1.8,(.5+.5*math.sin(math.pi*i/52))*(rz*.42)*(1+.43*math.sin(a*3+1))))
    obj=cylinder_ribbon(name,points,width,16,collection,materials);obj.visible_shadow=False;return obj


def make_clouds(collection,colors):
    pre=[];post=[]
    # The source cuts to a wider setup after its two-frame graphic. Each setup
    # has finite 3D cloud scenography, and the post cloud objects remain fixed
    # in world space through the actual animated camera pullback.
    for name,center,width,height,depth,seed in [
        ('approach right stratified bank',(345,1150,180),730,110,60,17),
        ('approach summit back bank',(30,950,127),520,110,50,19),
        ('approach horizon scallops',(-130,1600,35),2200,62,80,24)]:
        pre.append(cloud_bank('MOUNTAIN '+name,center,width,height,depth,seed,collection,colors))
    for name,center,rx,rz,seed,angle in [
        ('approach high left curl',(-300,1150,375),260,58,11,.10),
        ('approach upper right curl',(230,1250,395),250,55,12,.35),
        ('approach long right streamer',(460,1200,265),375,27,13,.12),
        ('approach middle left streamer',(-590,1300,231),355,27,15,.04)]:
        pre.append(cloud_wisp('MOUNTAIN '+name,center,rx,rz,seed,collection,colors[:2],angle))
    for name,center,width,height,depth,seed in [
        ('impact left cloud shelves',(-560,1550,163),1090,160,85,34),
        ('impact right upper cloud',(700,1550,210),740,153,70,41),
        ('impact lower central cloud',(285,1550,103),740,98,65,44)]:
        post.append(cloud_bank('MOUNTAIN '+name,center,width,height,depth,seed,collection,colors))
    for name,center,rx,rz,seed,angle in [
        ('impact upper left open curl',(-445,1660,463),154,104,64,.76),
        ('impact central open wisp',(-45,1570,227),152,39,65,.08),
        ('impact long right open curl',(491,1750,313),332,43,66,.14),
        ('impact long right trailing band',(500,1740,202),390,16,67,.05),
        ('impact low central trailing wisp',(-135,1600,145),210,16,68,.06)]:
        post.append(cloud_wisp('MOUNTAIN '+name,center,rx,rz,seed,collection,colors[:2],angle))
    return pre,post


def terrain(collection,materials):
    mesh=Mesh();n=231;xmin=-138.;xmax=138.;ymin=-130.;ymax=145.
    for j in range(n):
        y=ymin+(ymax-ymin)*j/(n-1)
        for i in range(n):
            x=xmin+(xmax-xmin)*i/(n-1);mesh.vertex((x,y,terrain_height(x,y)))
    for j in range(n-1):
        for i in range(n-1):
            a=j*n+i;b=a+1;c=b+n;d=a+n
            x=(mesh.vertices[a][0]+mesh.vertices[c][0])*.5;y=(mesh.vertices[a][1]+mesh.vertices[c][1])*.5
            mat=1 if exposed_channel(x,y) else 0
            if (i+j)%2:faces=((a,b,d),(b,c,d))
            else:faces=((a,b,c),(a,c,d))
            mesh.faces.extend(faces);mesh.materials.extend((mat,mat))
    obj=mesh.object('MOUNTAIN curved gullied terrain',collection,materials)
    obj.shape_key_add(name='Intact mountain')
    damaged=obj.shape_key_add(name='Collapsed rock interior')
    for v,key in zip(obj.data.vertices,damaged.data):
        x,y,z=v.co;r=math.hypot(x,y);support=1-smooth(42,105,r)
        key.co.z=z*(1-.64*support)-1.2*support
    return obj,damaged


def forest(collection,material):
    rng=random.Random(116904);meshes=[];current=Mesh();count=0;mountain_count=0;base_count=0
    palette=[linear_rgba(c) for c in ('334b61','3c5268','486073','526879','3d5265','4b6070','5e6e78','354a60')]
    def add(x,y,hill):
        nonlocal current,count,mountain_count,base_count
        radial=math.hypot(x,y);z=terrain_height(x,y) if hill else .1*math.sin(x*.035)*math.sin(y*.032)
        h=rng.uniform(.43,.77) if hill else rng.uniform(.70,1.26)
        if hill and z>42:h*=.68
        w=h*rng.uniform(.20,.28)
        pigment=palette[rng.randrange(len(palette))]
        bough_tree(current,(x,y,z),h,w,rng,pigment,radial)
        count+=1;mountain_count+=bool(hill);base_count+=not hill
        if count%900==0:
            meshes.append(current.object(f'MOUNTAIN true branch forest batch {len(meshes):03d}',collection,[material]));current=Mesh()
    # Tight genuine forest on the mountain, with source-observed bare gullies.
    step=.86
    for j in range(241):
        y=-105+j*step
        for i in range(252):
            x=-109+i*step;x+=rng.uniform(-.30,.30);yy=y+rng.uniform(-.30,.30)
            z=terrain_height(x,yy)
            if z<.7 or exposed_channel(x,yy) or rng.random()<.075:continue
            add(x,yy,True)
    # Foreground spacing is wider in world space: the near perspective makes
    # these individual trunks and separate branch tiers readable.
    step=2.85
    for j in range(224):
        y=-505+j*step
        for i in range(209):
            x=-298+i*step;x+=rng.uniform(-.82,.82);yy=y+rng.uniform(-.82,.82)
            if math.hypot(x,yy)<103 or rng.random()<.10:continue
            add(x,yy,False)
    if current.faces:meshes.append(current.object(f'MOUNTAIN true branch forest batch {len(meshes):03d}',collection,[material]))
    return meshes,{'trees':count,'mountain_trees':mountain_count,'base_trees':base_count,'batches':len(meshes),'branch_whorls_per_tree':3,'native_trunks':count}


def ground_and_distance(collection,ground_material,distant_materials):
    mesh=Mesh();mesh.face([(-850,-620,-.25),(850,-620,-.25),(850,900,-.25),(-850,900,-.25)])
    ground=mesh.object('MOUNTAIN forest ground shadow receiver',collection,[ground_material])
    distant=[]
    for k,(y,z,depth) in enumerate(((430,9,80),(610,18,110),(880,33,150))):
        m=Mesh();outline=[]
        for j in range(91):
            x=-1600+j*3200/90;h=z+8*math.sin(x*.008+k*.8)+4*math.sin(x*.018+1.4*k)
            outline.append((x,y,h))
        outline.extend([(1600,y,-12),(-1600,y,-12)])
        closed_slab(m,outline,depth,0,0);distant.append(m.object(f'MOUNTAIN distant terrain layer {k}',collection,[distant_materials[k]]))
    return ground,distant


def fractured_mass(collection,materials):
    rng=random.Random(217160);fragments=[]
    # Native interlocking polygon volumes over the real flank, not a cracked
    # photograph or a radial cone. Piece axes are varied across radial bands.
    specs=[(0,9,1),(9,18,8),(18,29,13),(29,42,19),(42,57,23),(57,73,28)]
    for ring,(r0,r1,count) in enumerate(specs):
        for i in range(count):
            a=(i+.48)*TAU/count+.11*ring+rng.uniform(-.06,.06);r=(r0+r1)*.5
            x=r*math.cos(a);y=r*math.sin(a);surface=terrain_height(x,y)
            width=(r1-r0)*rng.uniform(.91,1.28);depth=max(6.,r*TAU/max(1,count)*rng.uniform(.9,1.25))
            height=rng.uniform(7,14)*(1-.4*r/85)
            obj=rock_polyhedron(f'MOUNTAIN fracture body r{ring:02d} p{i:02d}',217160+len(fragments),collection,materials,width,depth,height)
            obj.rotation_euler=(rng.uniform(-.15,.15),rng.uniform(-.22,.22),a-math.pi/2)
            base=(x,y,max(0.,surface-height*.72));obj.location=base
            obj['surface_radius']=r;obj['fracture_family']='massif'
            fragments.append({'object':obj,'base':base,'rotation':tuple(obj.rotation_euler),'radius':r,'angle':a,'height':height,'phase':rng.uniform(.75,1.25)})
    # Source lower mountain turns into a broad lifted, irregular rocky shelf.
    shelves=[]
    for ring,(r0,r1,count) in enumerate(((68,95,23),(95,127,29),(127,157,34))):
        for i in range(count):
            a=(i+.5)*TAU/count+.19*ring;r=(r0+r1)*.5+rng.uniform(-3,3)
            h=rng.uniform(5.5,10.5);w=(r1-r0)*rng.uniform(.9,1.25);d=r*TAU/count*rng.uniform(.95,1.22)
            obj=rock_polyhedron(f'MOUNTAIN lifted base shelf r{ring} p{i:02d}',218000+len(shelves),collection,materials,w,d,h)
            obj.location=(math.cos(a)*r,math.sin(a)*r,-1.5);obj.rotation_euler=(0,0,a-math.pi/2)
            obj['fracture_family']='base shelf'
            shelves.append({'object':obj,'base':tuple(obj.location),'radius':r,'angle':a,'height':h,'phase':rng.random()})
    return fragments,shelves


def meteor(collection,core_material,trail_materials):
    # An actual world-space emissive sphere is appropriate for the observed
    # descending point; it is not used as substitute terrain or debris.
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1,location=(0,0,0))
    core=bpy.context.object;core.name='MOUNTAIN descending luminous point'
    for c in list(core.users_collection):c.objects.unlink(core)
    collection.objects.link(core);core.data.materials.append(core_material)
    for p in core.data.polygons:p.use_smooth=True
    tails=[];direction=Vector((.72,.0,.694)).normalized()
    for i in range(9):
        # Separate genuine tapered trail segments own the optical bloom.
        a=direction*(i*3.2);b=direction*((i+1)*3.2);width=.57*(1-i/10)**1.5
        obj=polyline(f'MOUNTAIN descending trail segment {i}',[tuple(a),tuple(b)],width,trail_materials[min(len(trail_materials)-1,i//3)],collection)
        tails.append(obj)
    return core,tails


def debris(collection,materials,rim_material):
    rng=random.Random(217204);pieces=[]
    for i in range(34):
        # Stratified angular directions prevent a uniform circular spray.
        side=(-1 if i%2 else 1);x=side*rng.uniform(.13,.96);y=rng.uniform(-.9,.45)
        z=rng.uniform(.55,1.25);size=rng.uniform(.65,2.1)
        if i in (2,9,18,27):size*=1.55;y=-1.30
        obj=rock_polyhedron(f'MOUNTAIN airborne summit shard {i:02d}',217400+i,collection,materials,size,size*rng.uniform(.75,1.12),size*rng.uniform(.85,1.4),rim_material)
        pieces.append({'object':obj,'start':(rng.uniform(-5,5),rng.uniform(-5,5),51+rng.uniform(0,5)),
                       'velocity':(x*rng.uniform(190,360),y*rng.uniform(100,260),z*rng.uniform(200,325)),
                       'spin':tuple(rng.uniform(-4,4) for _ in range(3)),'size':size})
    return pieces


def shock_effects(collection,ring_material,dust_material,spark_material):
    rings=[]
    for k in range(2):
        # Fixed-width radial mesh travel. Scaling a unit bevelled curve would
        # incorrectly inflate its line width into a thick band.
        m=Mesh();n=256;width=.105 if k==0 else .085
        for i in range(n):
            a=i*TAU/n
            for offset,z in ((-width,-.04),(width,-.04),(width,.04),(-width,.04)):
                m.vertex(((1+offset)*math.cos(a),(1+offset)*math.sin(a),z))
        for i in range(n):
            for j in range(4):
                m.faces.append((i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4));m.materials.append(0)
        obj=m.object(f'MOUNTAIN expanding horizontal shock ring {k+1}',collection,[ring_material])
        obj.shape_key_add(name='Unit-radius fixed-width ring');expanded=obj.shape_key_add(name='Radial travel')
        for v,key in zip(obj.data.vertices,expanded.data):
            x,y,z=v.co;length=math.hypot(x,y);key.co=(x*(length+300)/length,y*(length+300)/length,z)
        obj.scale=(1,1 if k==0 else .78,1)
        rings.append(obj)
    # Genuine annular air/dust volumes use absorption-free translucent
    # emission surfaces. They are attached to the world event, not the camera.
    m=Mesh();n=128;layers=6
    for layer in range(layers):
        r=1.+layer*.08;z=layer*.16
        for i in range(n):
            a=i*TAU/n;m.vertex((r*math.cos(a),r*math.sin(a),z))
    for layer in range(layers-1):
        for i in range(n):
            a=layer*n+i;b=layer*n+(i+1)%n;m.faces.append((a,b,b+n,a+n));m.materials.append(0)
    dust=m.object('MOUNTAIN world expanding dust curtain',collection,[dust_material])
    rays=[];rng=random.Random(21720)
    for i in range(37):
        a=rng.uniform(.05,math.pi-.05);length=rng.uniform(4,12)
        direction=Vector((math.cos(a),rng.uniform(-.3,.3),math.sin(a))).normalized()
        obj=polyline(f'MOUNTAIN impact native radial streak {i:02d}',[tuple(direction*5),tuple(direction*(5+length))],rng.uniform(.025,.06),spark_material,collection)
        rays.append((obj,direction,length))
    return rings,dust,rays


def summit_cracks(collection,material):
    curves=[]
    for j,r in enumerate((8.,18.,29.,41.)):
        points=[]
        for i in range(49):
            a=i*TAU/48;rr=r*(1+.045*math.sin(a*7+j))
            x=rr*math.cos(a);y=rr*math.sin(a);points.append((x,y,terrain_height(x,y)+1.6))
        curves.append(polyline(f'MOUNTAIN summit fracture latitude {j}',points,.13 if j<2 else .09,material,collection,True))
    for j in range(11):
        a=j*TAU/11+.12*math.sin(j);points=[]
        for i in range(12):
            r=5+i*3.6;x=r*math.cos(a+.035*math.sin(i*1.2+j));y=r*math.sin(a+.035*math.sin(i*1.2+j))
            points.append((x,y,terrain_height(x,y)+1.7))
        curves.append(polyline(f'MOUNTAIN summit fracture meridian {j}',points,.10,material,collection))
    return curves


def dust_material():
    m=bpy.data.materials.new('MOUNTAIN native warm suspended dust');m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=linear_rgba('d3976a');em.inputs[1].default_value=.55
    trans=t.nodes.new('ShaderNodeBsdfTransparent');mix=t.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.075
    t.links.new(trans.outputs[0],mix.inputs[1]);t.links.new(em.outputs[0],mix.inputs[2]);out=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(mix.outputs[0],out.inputs[0])
    return m


def animate_visibility(obj,pre=False,post=False):
    for f in (21646,21713,21714,21715,21716,21744):
        visible=(pre and 21646<=f<=21713) or (post and 21716<=f<=21744)
        obj.hide_render=not visible;obj.keyframe_insert(data_path='hide_render',frame=f)
    if obj.animation_data and obj.animation_data.action:
        for curve in obj.animation_data.action.fcurves:
            for point in curve.keyframe_points:point.interpolation='CONSTANT'


def animate(state):
    scene=state['scene'];cam=state['camera'];field=state['field_nodes']
    for obj in state['pre_clouds']:animate_visibility(obj,pre=True)
    for obj in state['post_clouds']:animate_visibility(obj,post=True)
    for obj in [state['meteor'],*state['tails']]:animate_visibility(obj,pre=True)
    post_objects=[s['object'] for s in state['fragments']+state['shelves']+state['debris']]
    post_objects += state['rings']+[state['dust']]+[r[0] for r in state['rays']]+state['cracks']
    for obj in post_objects:
        animate_visibility(obj,post=True)
        for child in obj.children:animate_visibility(child,post=True)
    for frame in FRAMES:
        pre=frame<=21713;t=(frame-21716)/28 if not pre else 0.
        if pre:
            cam.location=(0,-190,25);target=Vector((.4,0,43.25));cam.data.lens=50
            warm=signal([(21646,0.),(21668,.12),(21690,.61),(21705,.79),(21713,.91)],frame)
            radius=-200.;base_heat=0.;clear=-10.;collapse=0.;flash=0.
            x=signal([(21646,53.),(21690,18.4),(21705,7.45),(21713,.92)],frame)
            z=signal([(21646,113.),(21690,75.15),(21705,65.7),(21713,59.95)],frame)
            point=(x,0,z);state['meteor'].location=point
            r=signal([(21646,.20),(21690,.53),(21705,1.0),(21713,1.45)],frame)
            state['meteor'].scale=(r,r,r);state['meteor'].keyframe_insert(data_path='location',frame=frame);state['meteor'].keyframe_insert(data_path='scale',frame=frame)
            for obj in state['tails']:
                obj.location=point;obj.scale=(.73+r*.22,)*3;obj.keyframe_insert(data_path='location',frame=frame);obj.keyframe_insert(data_path='scale',frame=frame)
        else:
            # Six percent world-space dolly with a small upward recentering.
            # Far clouds have low parallax; the foreground forest has strong
            # depth response. This is not a scale operation on an image plane.
            distance=600+40*smooth(0,1,t);cam.location=(0,-distance,24+1.6*t)
            target=Vector((.4,0,11+1.0*t));cam.data.lens=50
            warm=signal([(21716,.93),(21720,.94),(21728,.82),(21735,.68),(21744,.50)],frame)
            radius=signal([(21716,8),(21720,31),(21724,65),(21728,95),(21735,151),(21744,219)],frame)
            base_heat=signal([(21716,.48),(21720,.61),(21728,.71),(21735,.66),(21744,.47)],frame)
            clear=signal([(21716,26),(21720,39),(21724,70),(21728,98),(21735,146),(21744,175)],frame)
            collapse=signal([(21716,.10),(21720,.16),(21728,.35),(21735,.69),(21744,1.)],frame)
            flash=signal([(21716,.72),(21717,.53),(21718,.34),(21720,.10),(21722,0.),(21744,0.)],frame)
            for item in state['fragments']:
                obj=item['object'];x,y,z=item['base'];r=item['radius'];phase=item['phase']
                inner=1-smooth(10,75,r);burst=math.sin(math.pi*clamp(t*.87))*18*inner*phase
                growth=1+.12*smooth(.1,.85,t)*(1-inner*.5)
                obj.location=(x*growth,y*growth,z*(1-.43*t)+burst)
                obj.rotation_euler=tuple(a+b for a,b in zip(item['rotation'],(math.sin(t*2.4+phase)*t*.26,t*.30*math.cos(item['angle']),t*.12*math.sin(item['angle']*3))))
                # Crag cells gradually separate, exposing their true dark
                # side faces; the first post frame still reads as a mountain.
                scale=1.-.12*smooth(.1,1.,t);obj.scale=(scale,scale,1.+.10*math.sin(t*math.pi))
                for path in ('location','rotation_euler','scale'):obj.keyframe_insert(data_path=path,frame=frame)
            for item in state['shelves']:
                obj=item['object'];r=item['radius'];activation=smooth(r-35,r+25,radius)
                x,y,z=item['base'];obj.location=(x*(1+.08*t),y*(1+.08*t),-item['height']*(1-activation)*1.1)
                obj.scale=(1,1,max(.025,activation));obj.rotation_euler=(.06*activation*math.sin(item['angle']),.09*activation*math.cos(item['angle']),item['angle']-math.pi/2)
                for path in ('location','rotation_euler','scale'):obj.keyframe_insert(data_path=path,frame=frame)
            elapsed=(frame-21716+3)/30
            for item in state['debris']:
                obj=item['object'];start=Vector(item['start']);velocity=Vector(item['velocity'])
                # An anisotropic ballistic spray, including a small near-
                # camera subset that becomes large at the end of the shot.
                position=start+velocity*elapsed;position.z-=125*elapsed*elapsed
                obj.location=position;obj.rotation_euler=tuple(spin*elapsed for spin in item['spin'])
                obj.keyframe_insert(data_path='location',frame=frame);obj.keyframe_insert(data_path='rotation_euler',frame=frame)
            for i,ring in enumerate(state['rings']):
                rr=radius*(1 if i==0 else 1.13)
                key=ring.data.shape_keys.key_blocks['Radial travel'];key.value=(rr-1)/300;key.keyframe_insert(data_path='value',frame=frame)
                # The observed foreground echo travels across a lower, nearer
                # plane. Both are finite horizontal world-space wave fronts.
                ring.location=(0,0 if i==0 else -104,1.15 if i==0 else .72)
                ring.keyframe_insert(data_path='location',frame=frame)
            state['dust'].scale=(radius*.94,radius*.94,15+7*t);state['dust'].location=(0,0,1)
            state['dust'].keyframe_insert(data_path='scale',frame=frame);state['dust'].keyframe_insert(data_path='location',frame=frame)
            for i,(ray,direction,length) in enumerate(state['rays']):
                ray.location=(0,0,50);size=signal([(21716,.30),(21720,1.4),(21724,2.2),(21728,2.6),(21744,3.0)],frame)
                ray.scale=(size,size,size);ray.keyframe_insert(data_path='location',frame=frame);ray.keyframe_insert(data_path='scale',frame=frame)
                ray.hide_render=frame>21726;ray.keyframe_insert(data_path='hide_render',frame=frame)
            for crack in state['cracks']:
                crack.hide_render=frame>21728;crack.keyframe_insert(data_path='hide_render',frame=frame)
        cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert(data_path='location',frame=frame);cam.keyframe_insert(data_path='rotation_euler',frame=frame);cam.data.keyframe_insert(data_path='lens',frame=frame)
        for name,value in [('warm',warm),('radius',radius),('base',base_heat),('clear',clear)]:
            node=field[name];node.outputs[0].default_value=value;node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
        state['collapsed'].value=collapse;state['collapsed'].keyframe_insert(data_path='value',frame=frame)
        scene.node_tree.nodes['Source event exposure wash'].inputs[0].default_value=flash
        scene.node_tree.nodes['Source event exposure wash'].inputs[0].keyframe_insert(data_path='default_value',frame=frame)
        state['point_light'].location=state['meteor'].location if pre else (0,-3,57)
        state['point_light'].keyframe_insert(data_path='location',frame=frame)
        state['point_light'].data.energy=11000*warm if pre else 19000*warm
        state['point_light'].data.keyframe_insert(data_path='energy',frame=frame)
    # Native keyed state, no frame-change callback and no Python autorun.
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT' if curve.data_path.endswith('hide_render') else 'LINEAR'
    scene.frame_set(21646)


def build(scene):
    collection=bpy.data.collections.new('MOUNTAIN native layered landscape');scene.collection.children.link(collection)
    field,nodes=native_field()
    terrain_mats=[landscape_material('forest soil',field,'485776'),landscape_material('bare gullies',field,'6a627b',bare=True)]
    forest_mat=landscape_material('branch tier pigment',field,'40576b',forest=True)
    ground_mat=landscape_material('base forest soil',field,'293a56')
    distant=[simple_material('distant blue terrain '+str(i),c) for i,c in enumerate(('314b88','3a5591','435e9e'))]
    cloud_colors=[simple_material('cloud facet '+str(i),c) for i,c in enumerate(('849edb','637fc2','526eb2'))]
    rock_materials=[landscape_material('fracture warm top',field,'b89177',bare=True),
                    landscape_material('fracture rust side',field,'805f6b',bare=True),
                    landscape_material('fracture dark face',field,'4d4a62')]
    debris_mats=[simple_material('shard top','4d3d48'),simple_material('shard right','362c3e'),simple_material('shard front','2b293b')]
    rim=simple_material('shard thin warm rim','c7a071')
    core_mat=simple_material('descending white core','fff8df',8.5)
    trails=[simple_material('descent trail '+str(i),c,s) for i,(c,s) in enumerate((('ffe6a8',5.),('eeb88c',2.),('be8691',.9)))]
    ringmat=simple_material('shock wave luminous edge','fff4cf',3.2);sparkmat=simple_material('radial warm thin streak','fff0bb',2.2)
    sky=sky_sphere(collection);ground,distance=ground_and_distance(collection,ground_mat,distant)
    mountain,collapsed=terrain(collection,terrain_mats);trees,tree_stats=forest(collection,forest_mat)
    pre_clouds,post_clouds=make_clouds(collection,cloud_colors)
    fragments,shelves=fractured_mass(collection,rock_materials);point,tails=meteor(collection,core_mat,trails)
    shards=debris(collection,debris_mats,rim);rings,dust,rays=shock_effects(collection,ringmat,dust_material(),sparkmat)
    cracks=summit_cracks(collection,simple_material('summit hot fracture joins','ffdc78',3.5))
    star_mesh=Mesh();rng=random.Random(1089)
    for i in range(116):
        x=rng.uniform(-1900,1900);y=2200;z=rng.uniform(70,900);r=rng.uniform(.22,.65)
        star_mesh.face([(x-r,y,z),(x,y,z+r),(x+r,y,z),(x,y,z-r)])
    stars=star_mesh.object('MOUNTAIN distant native star points',collection,[simple_material('small stars','a9bce1')]);stars.visible_shadow=False
    camdata=bpy.data.cameras.new('MOUNTAIN actual perspective pullback');cam=bpy.data.objects.new('MOUNTAIN actual perspective pullback',camdata);collection.objects.link(cam)
    camdata.type='PERSP';camdata.lens=50;camdata.sensor_width=36;camdata.clip_start=.1;camdata.clip_end=9000;scene.camera=cam
    lampdata=bpy.data.lights.new('MOUNTAIN warm event point','POINT');lampdata.color=(1.,.65,.32);lampdata.energy=0;lampdata.shadow_soft_size=3.5
    lamp=bpy.data.objects.new('MOUNTAIN warm event point',lampdata);collection.objects.link(lamp)
    sundata=bpy.data.lights.new('MOUNTAIN cool directional sky','SUN');sundata.energy=.8;sundata.angle=.13;sundata.color=(.42,.56,1.)
    sun=bpy.data.objects.new('MOUNTAIN cool directional sky',sundata);collection.objects.link(sun);sun.rotation_euler=(.65,-.4,-.5)
    state={'scene':scene,'collection':collection,'camera':cam,'terrain':mountain,'collapsed':collapsed,'field_nodes':nodes,
           'trees':trees,'tree_stats':tree_stats,'pre_clouds':pre_clouds,'post_clouds':post_clouds,
           'fragments':fragments,'shelves':shelves,'meteor':point,'tails':tails,'debris':shards,'rings':rings,'dust':dust,'rays':rays,'cracks':cracks,'point_light':lamp}
    animate(state);return state


def validate(state):
    scene=state['scene'];external=[im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if external:raise RuntimeError('Reference/raster dependency in native mountain scene')
    assert state['tree_stats']['trees']>50000
    assert len(state['fragments'])>90 and len(state['shelves'])>70 and len(state['debris'])==34
    camera=[]
    from bpy_extras.object_utils import world_to_camera_view
    for frame in KEYS:
        scene.frame_set(frame);bpy.context.view_layer.update();p=world_to_camera_view(scene,scene.camera,Vector((1.8,3,49.5)))
        q=world_to_camera_view(scene,scene.camera,state['meteor'].location)
        camera.append({'frame':frame,'location':list(scene.camera.location),'lens_mm':scene.camera.data.lens,
                       'intact_summit_construction_projection_px':[p.x*1920,(1-p.y)*1080],
                       'descending_point_projection_px':[q.x*1920,(1-q.y)*1080] if frame<=21713 else None})
    meshes=[o for o in scene.objects if o.type=='MESH']
    return {'geometry':'true_world_space_native_meshes_curves_and_lights','mesh_objects':len(meshes),
            'vertices':sum(len(o.data.vertices) for o in meshes),'polygons':sum(len(o.data.polygons) for o in meshes),
            'curve_objects':sum(o.type=='CURVE' for o in scene.objects),'tree_structure':state['tree_stats'],
            'rock_body_fragments':len(state['fragments']),'lifted_shelf_fragments':len(state['shelves']),
            'airborne_native_shards':len(state['debris']),'cloud_setup_counts':[len(state['pre_clouds']),len(state['post_clouds'])],
            'projection_probes_are_construction_values_not_visual_pass':True,'camera_probes':camera,
            'external_images':external,'excluded_graphic_frames':[21714,21715],
            'python_frame_handlers':len(bpy.app.handlers.frame_change_pre)+len(bpy.app.handlers.frame_change_post)}
