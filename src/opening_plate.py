"""Independently authored editable cel geometry for the opening plate closeup.

Reference used for visual measurement only. All paths, materials and marks below
are authored vector/mesh geometry; no source pixels or raster textures are read.
"""
from __future__ import annotations
import argparse, math, random, sys, json
from pathlib import Path
import bpy

W,H=640,360

def colour(s):
    s=s.lstrip('#'); c=[int(s[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.,)

def mat(hexcode):
    name='CEL_'+hexcode
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=colour(hexcode)
    o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m

def line(name,points,z,col='#292a43',width=.5,closed=False,smooth=False,parent=None):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=width;c.bevel_resolution=2
    if smooth:
        sp=c.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
        for q,(x,y) in zip(sp.bezier_points,points):q.co=(x,H-y,0);q.handle_left_type='AUTO';q.handle_right_type='AUTO'
    else:
        sp=c.splines.new('POLY');sp.points.add(len(points)-1)
        for q,(x,y) in zip(sp.points,points):q.co=(x,H-y,0,1)
    sp.use_cyclic_u=closed
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location.z=z*10;c.materials.append(mat(col));o.parent=parent
    return o

def shape(name,points,z,col,outline=None,width=.6,smooth=False,parent=None):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.resolution_u=18
    if smooth:
        sp=c.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
        for q,(x,y) in zip(sp.bezier_points,points):q.co=(x,H-y,0);q.handle_left_type='AUTO';q.handle_right_type='AUTO'
    else:
        sp=c.splines.new('POLY');sp.points.add(len(points)-1)
        for q,(x,y) in zip(sp.points,points):q.co=(x,H-y,0,1)
    sp.use_cyclic_u=True
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location.z=z*10;c.materials.append(mat(col));o.parent=parent
    if outline:line(name+' contour',points,z+.01,outline,width,True,smooth,parent)
    return o

def ellipse(cx,cy,s=1,dx=0,dy=0,n=100):
    return [(cx+dx+s*(120*math.cos(i*math.tau/n)+66*math.sin(i*math.tau/n)),
             cy+dy+s*(-48*math.cos(i*math.tau/n)+151*math.sin(i*math.tau/n))) for i in range(n)]

def original_plate_rng():
    """Keep authored plate/trail detail unchanged when background detail grows."""
    rng=random.Random(923)
    for _ in range(130):
        rng.uniform(-100,670);rng.uniform(170,400);rng.uniform(10,110)
        rng.choice(['#afb0a0','#d6cfbc','#a8b076','#708d35','#839c4c','#ede1c7'])
    for _ in range(22):
        rng.uniform(-80,35);rng.uniform(68,110);rng.uniform(25,72)
        rng.choice(['#dfedf1','#eff5f4','#c2e0ee','#acd1e4'])
    for _ in range(42):
        rng.uniform(-20,660);rng.uniform(-20,380);rng.uniform(10,85)
        rng.choice(['#2076b2','#348fca','#459acb']);rng.uniform(.35,1.8)
    return rng

def screen_polygon_keys(obj, observations):
    """Native shape poses in640x360 source coordinates, at source_frame+1."""
    obj.shape_key_add(name='Basis')
    frames=sorted(observations)
    for f in range(62):
        lo=max(t for t in frames if t<=f);hi=min(t for t in frames if t>=f)
        fac=0 if hi==lo else (f-lo)/(hi-lo)
        pts=[(a[0]+(b[0]-a[0])*fac,a[1]+(b[1]-a[1])*fac)
             for a,b in zip(observations[lo],observations[hi])]
        key=obj.shape_key_add(name=f'Source background shape {f:02d}')
        for q,(x,y) in zip(key.data,pts):q.co=(x,H-y,0)
        if f>0:key.value=0;key.keyframe_insert(data_path='value',frame=f)
        key.value=1;key.keyframe_insert(data_path='value',frame=f+1)
        key.value=0;key.keyframe_insert(data_path='value',frame=f+2)

def native_late_stands(rng):
    """New native stadium continuation revealed near the end of this shot.

    Its source56 layout and reveal are independently observed. Fine crowd marks
    remain approximations; no image texture or source plane is created.
    """
    root=bpy.data.objects.new('Late stadium reveal control',None)
    bpy.context.collection.objects.link(root)
    shape('Late stadium crowd wedge',[(-200,-12),(950,162),(950,285),(-200,111)],
          3.1,'#a6a6af',parent=root)
    palette=['#c6c7c4','#768596','#a17478','#c6ad88','#7a9a97','#b9c4c6',
             '#d2cbb8','#7693b0','#a85165','#b6a9ae','#d3d6cc','#6c788d']
    verts=[];faces=[];mats=[]
    for row in range(51):
        for col in range(510):
            x=-190+col*2.25+rng.uniform(-.7,.7)
            y=20+x*.151+row*2.1+rng.uniform(-.5,.5)
            if y>141+x*.151:continue
            w=rng.uniform(.45,.9);h=rng.uniform(.8,1.4)
            start=len(verts)
            verts.extend([(x-w,H-y,0),(x+w,H-y,0),(x+w*.65,H-y+h,0),(x-w*.6,H-y+h,0)])
            faces.append((start,start+1,start+2,start+3));mats.append(rng.randrange(len(palette)))
    mesh=bpy.data.meshes.new('Native late crowd geometry');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new('Native late crowd geometry',mesh);bpy.context.collection.objects.link(obj)
    obj.location.z=31.4;obj.parent=root
    for col in palette:mesh.materials.append(mat(col))
    for face,index in zip(mesh.polygons,mats):face.material_index=index
    for i in range(15):
        y=10+i*9
        line(f'Late stand row {i}',[(-200,y-30.2),(950,y+143.45)],3.16,
             '#c3c2cb' if i%3 else '#777f91',rng.uniform(.45,.85),parent=root)
    for i,x in enumerate([-60,58,163,270,390,520,665,805]):
        line(f'Late stand aisle {i}',[(x,20+x*.151),(x-24,141+(x-24)*.151)],3.18,'#c4c4ce',2,parent=root)
        line(f'Late aisle edge {i}',[(x+4,20+x*.151),(x-20,141+(x-24)*.151)],3.19,'#777e91',.5,parent=root)
    shape('Late stadium dark concourse',[(-200,111),(950,285),(950,255),(-200,175)],3.22,'#35394b',parent=root)
    shape('Late stadium low running edge',[(-200,175),(950,255),(950,263),(-200,183)],3.23,'#a57964',parent=root)
    for i,x in enumerate(range(-160,950,58)):
        line(f'Late concourse column {i}',[(x,140+x*.145),(x,184+x*.069)],3.24,'#a6a2ad',1.2,parent=root)
        line(f'Late concourse rail {i}',[(x,178+x*.069),(x+52,182+(x+52)*.069)],3.25,'#ccc4ba',.7,parent=root)
    for i,x in enumerate([18,80,147,212,274,345,430,520,620]):
        top=5+x*.145
        line(f'Late flagpole {i}',[(x,top+11),(x,top-12)],3.27,'#858e97',.45,parent=root)
        shape(f'Late fixed flag {i}',[(x,top-12),(x+10,top-11),(x+10,top-6),(x,top-7)],
              3.28,['#748773','#b8a57b','#83958b'][i%3],parent=root)
    for f,x,y in [(0,900,400),(30,900,400),(40,760,320),(45,530,220),
                   (49,270,110),(52,100,35),(54,20,8),(55,0,0),(56,0,-9),
                   (58,-85,-16),(60,-150,-32),(61,-180,-33)]:
        root.location=(x,-y,0);root.keyframe_insert(data_path='location',frame=f+1)
    root['scope']='Native source56 stadium continuation; approximate crowd and reveal, not source pixels.'
    return root

def build(frame,output,resolution=(1920,1080),samples=16,blend=None):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
    scene.cycles.seed=1212;scene.cycles.use_denoising=False;scene.cycles.max_bounces=1
    scene.render.threads_mode='FIXED';scene.render.threads=1
    scene.render.resolution_x,scene.render.resolution_y=resolution;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.world.color=(0,0,0)
    cam=bpy.data.objects.new('Source-matched orthographic camera',bpy.data.cameras.new('Source-matched orthographic camera'))
    bpy.context.collection.objects.link(cam);cam.location=(320,180,900);cam.data.type='ORTHO';cam.data.ortho_scale=640;cam.data.clip_end=2000;scene.camera=cam
    sky=shape('Blue sky',[(-50,-80),(750,-80),(750,450),(-50,450)],0,'#2486c5')
    rng=random.Random(923)
    # Layered diagonal stadium and ground shapes directly designed for this shot.
    shadow=shape('Distant stand shadow',[(-400,-30),(1400,834),(1400,920),(-400,56)],1,'#66646b')
    wall=shape('Cream stadium parapet',[(-400,-13),(1400,851),(1400,900),(-400,64)],1.2,'#dad0b8')
    grass=shape('Grass in motion',[(-400,99),(1400,819),(1400,1600),(-400,1600)],1.4,'#6ea326')
    track=shape('Track in motion',[(-50,311),(540,602),(680,713),(-50,425)],1.6,'#bc5948')
    # Direct source ground/wall boundaries need their own changing projection.
    # A single moving/rotating cutout could not reproduce their observed wedge.
    boundaries={0:(179,.48,259,.40),15:(154,.48,244,.28),30:(130,.47,228,.22),
                45:(108,.35,214,.12),49:(98,.28,210,.10),54:(75,.20,199,.05),
                55:(70,.20,196,.06),56:(68,.18,187,.03),58:(55,.17,184,.04),
                60:(40,.15,176,.04),61:(36,.15,176,.03)}
    wall_keys={};grass_keys={};shadow_keys={}
    for f,(top,ts,bottom,bs) in boundaries.items():
        wall_keys[f]=[(-400,top-400*ts),(1400,top+1400*ts),
                      (1400,bottom+1400*bs),(-400,bottom-400*bs)]
        grass_keys[f]=[(-400,bottom-400*bs),(1400,bottom+1400*bs),(1400,1600),(-400,1600)]
        shadow_keys[f]=[(-400,top-400*ts-20),(1400,top+1400*ts-20),
                        (1400,bottom+1400*bs+3),(-400,bottom-400*bs+3)]
    for obj,keys in [(wall,wall_keys),(grass,grass_keys),(shadow,shadow_keys)]:screen_polygon_keys(obj,keys)
    for f,x,y in [(0,0,0),(15,-100,0),(30,-650,0),(45,-1000,0),(61,-1600,0)]:
        track.location=(x,y,16);track.keyframe_insert(data_path='location',frame=f+1)
    for i in range(235):
        x=rng.uniform(-100,1800); y=rng.uniform(170,400)+.48*x
        leng=rng.uniform(10,110); col=rng.choice(['#afb0a0','#d6cfbc','#a8b076','#708d35','#839c4c','#ede1c7'])
        shape(f'Ground streak {i}',[(x,y),(x+leng,y+leng*.49),(x+leng-5,y+leng*.49+1.8),(x-4,y+2)],2+i*.0001,col)
    for i in range(22):
        x=rng.uniform(-80,35);y=rng.uniform(68,110)+x*.48;length=rng.uniform(25,72)
        shape(f'Cloud stroke {i}',[(x,y),(x+length*.2,y-5),(x+length,y+length*.43),(x+length*.75,y+length*.46+7),(x+3,y+8)],2.5+i*.0001,rng.choice(['#dfedf1','#eff5f4','#c2e0ee','#acd1e4']),smooth=True)
    # The source's dark structure has a long diagonal motion tail. Keeping only
    # the old oval made it disappear too completely at the corrected parallax.
    shape('Scoreboard diagonal motion tail',[(159,190),(205,153),(278,176),
          (403,284),(335,261),(265,220)],2.66,'#2d3b55')
    for j in range(13):
        x=163+j*2.4;y=162+j*5.7;length=106+(j%4)*13
        shape(f'Scoreboard dark motion streak {j}',[(x,y),(x+length,y+length*.56),
              (x+length-19,y+length*.56+2),(x-15,y+1)],2.67+j*.0001,
              ['#26364f','#31435d','#43566b'][j%3])
    shape('Blurred scoreboard mass',[(169,208),(226,159),(285,182),(296,250),(239,254)],2.7,'#2c3953',smooth=True)
    for i in range(90):
        x=rng.uniform(-20,1800);y=rng.uniform(-20,380)+x*.25;length=rng.uniform(10,85)
        line(f'Atmosphere motion {i}',[(x,y),(x+length,y+length*.52)],3,rng.choice(['#2076b2','#348fca','#459acb']),rng.uniform(.35,1.8))
    rng=original_plate_rng()
    rig=bpy.data.objects.new('Plate stack motion control',None);bpy.context.collection.objects.link(rig)
    # Back plates have distinct rims and surfaces, not a single flattened disk.
    for j in range(5,0,-1):
        dx=j*12.1;dy=-j*.9;z=10+(5-j)*.15
        shape(f'Back plate {j}',ellipse(427,208,1,dx,dy),z,'#74717e','#2a2a43',.7,parent=rig)
        line(f'Back plate bright rim {j}',ellipse(427,208,.984,dx+.2,dy),z+.03,'#f2efb7',1.2,True,parent=rig)
        line(f'Back plate inner shadow {j}',ellipse(427,208,.953,dx,dy),z+.04,'#48445f',1.1,True,parent=rig)
        for k in range(16):
            ang=rng.uniform(-math.pi,math.pi); x=427+dx+120*math.cos(ang)+66*math.sin(ang); y=208+dy-48*math.cos(ang)+151*math.sin(ang)
            line(f'Back plate scratch {j} {k}',[(x,y),(x-6,y-9),(x-11,y-12)],z+.06,'#a4a0aa',.3,parent=rig)
    shape('Front steel disk',ellipse(427,208),11.1,'#55516e','#282940',.85,parent=rig)
    line('Front plate fine worn rim',ellipse(427,208,1.002),11.115,'#c4c2a7',.27,True,parent=rig)
    # Off-centre concentric projections deliberately follow the observed drawing.
    for k,s in enumerate([.89,.84,.70,.57,.43]):
        cx=393+34*s*s;cy=218-10*s*s
        col=['#4a4664','#4c4968','#504b6b','#524d70','#575271'][k]
        shape(f'Recess band {k}',ellipse(cx,cy,s),11.2+k*.02,col,parent=rig)
        line(f'Recess edge {k}',ellipse(cx,cy,s),11.21+k*.02,'#39374f',.35,True,parent=rig)
    # Worn metal facets and patches, clipped analytically within the front disk.
    for i in range(170):
        a=rng.uniform(0,math.tau);rr=math.sqrt(rng.random())*.91
        x=427+rr*(120*math.cos(a)+66*math.sin(a));y=208+rr*(-48*math.cos(a)+151*math.sin(a))
        sx=rng.uniform(.35,1.4);sy=rng.uniform(.5,1.9)
        col=rng.choice(['#3d3e5a','#3b3a55','#45425f','#56536e','#4b4863'])
        shape(f'Steel wear facet {i}',[(x-sx,y),(x-.5,y-sy),(x+sx*.5,y-sy*.6),(x+sx,y+sy*.2),(x,y+sy)],11.40+i*.00001,col,smooth=True,parent=rig)
        if i%3==0:line(f'Steel wear facet highlight {i}',[(x-sx*.6,y+sy*.8),(x+sx*.6,y+sy*.7)],11.403+i*.00001,'#77758b',.17,parent=rig)
    for group,(cx,cy,size,col) in enumerate([(445,278,31,'#777189'),(485,79,17,'#8c879a'),(337,89,13,'#8d889c'),(529,142,22,'#8d8799'),(340,129,10,'#654144'),(435,329,9,'#653e47'),(427,196,9,'#64404a')]):
        for i in range(28):
            x=cx+rng.uniform(-size*.45,size*.45);y=cy+rng.uniform(-size,size)
            r=rng.uniform(.4,1.45)
            shape(f'Wear patch {group} {i}',[(x-r,y),(x-r*.6,y-r*.8),(x+r*.2,y-r*1.3),(x+r,y-r*.3),(x+r*.45,y+r),(x-r*.5,y+r*1.4)],11.5+group*.001,col,smooth=True,parent=rig)
    # The large scraped region is a connected irregular scar, with original
    # steel visible through holes, rather than a cloud of square particles.
    scrape=[]
    for i in range(72):
        a=math.tau*i/72;rad=rng.uniform(.72,1.12)
        scrape.append((441+rad*(7*math.cos(a)-8*math.sin(a)),294+rad*28*math.sin(a)))
    shape('Wear patch connected lower scar',scrape,11.52,'#8b859a',parent=rig)
    for i in range(54):
        a=rng.uniform(0,math.tau);rr=math.sqrt(rng.random())
        x=441+rr*(6*math.cos(a)-7*math.sin(a));y=294+rr*26*math.sin(a)
        r=rng.uniform(.4,1.6)
        shape(f'Wear patch steel island {i}',[(x-r,y),(x,y-r*1.4),(x+r,y),(x+.2,y+r)],11.53,'#55516e',smooth=True,parent=rig)
    for i in range(35):
        a=rng.random()*math.tau;rr=rng.uniform(.70,.90)
        x=427+rr*(120*math.cos(a)+66*math.sin(a));y=208+rr*(-48*math.cos(a)+151*math.sin(a))
        line(f'Radial fine scratch {i}',[(x,y),(x-3,y-7)],11.6,rng.choice(['#8c879b','#bab7c1','#393950']),rng.uniform(.14,.36),parent=rig)
    # Hub and shaft geometry.
    hub=ellipse(391,217,.28);shape('Hub dark socket',hub,12,'#44425f','#292a43',.8,parent=rig)
    shape('Socket face',[(367,193),(383,186),(400,190),(410,201),(412,222),(401,235),(385,244),(369,235),(359,218)],12.1,'#a1a0b6','#3a3b53',.75,parent=rig)
    line('Socket rim highlight',[(368,194),(383,187),(399,191),(409,202),(410,218),(401,232)],12.2,'#e1dfe5',1.1,parent=rig)
    shaft=[(-40,339),(363,206),(372,207),(378,213),(380,224),(370,231),(-40,397)]
    bar=shape('Steel bar shaft',shaft,12.5,'#c3c2d1','#44415c',.7,parent=rig)
    reflection=shape('Bar reflected cream light',[(-40,340),(318,221),(331,220),(339,230),(337,243),(-40,395)],12.6,'#e7e7e0',parent=rig)
    # Thin whipping droplets / air strokes, all editable curves.
    for i in range(86):
        x=rng.uniform(150,370);y=rng.uniform(-80,158)
        line(f'Arc trail {i}',[(x-65,y-34),(x-11,y-4),(x+34,y+15),(x+62,y+57)],8+i*.0001,rng.choice(['#d5d4e0','#b4b4cd','#e2dce4']),rng.uniform(.2,.55),smooth=True)
    for i in range(45):
        x=rng.uniform(10,395);y=rng.uniform(180,305);r=rng.uniform(.5,1.6)
        pts=[(x+math.cos(a*math.tau/12)*r,y+math.sin(a*math.tau/12)*r*.7) for a in range(12)]
        shape(f'Fine glint {i}',pts,14,'#f0eef3',outline='#8d8ca2',width=.1)
    background_motion=bpy.data.objects.new('Native stadium travel',None);bpy.context.collection.objects.link(background_motion)
    air_motion=bpy.data.objects.new('Native trailing air bend',None);bpy.context.collection.objects.link(air_motion)
    for obj in list(scene.objects):
        if obj.type=='CURVE' and obj.location.z<40 and obj not in (sky,wall,grass,shadow,track):obj.parent=background_motion
        elif obj.name.startswith('Arc trail'):obj.parent=air_motion
    for f,x,y,angle in [(0,0,0,0),(15,-120,62,.06),(30,-250,128,.15),
                        (45,-390,140,.25),(52,-465,143,.32),(55,-500,145,.33),
                        (56,-505,147,.33),(58,-540,153,.335),(61,-600,165,.34)]:
        background_motion.location=(x,y,0);background_motion.rotation_euler.z=angle
        background_motion.keyframe_insert(data_path='location',frame=f+1);background_motion.keyframe_insert(data_path='rotation_euler',frame=f+1)
    late_stands=native_late_stands(random.Random(561223))
    # The late pale sky is part of the source's environment traversal, not a
    # global exposure correction applied to the plate.
    sn=sky.data.materials[0].node_tree.nodes;sl=sky.data.materials[0].node_tree.links
    se=next(n for n in sn if n.type=='EMISSION')
    st=sn.new('ShaderNodeTexCoord');ss=sn.new('ShaderNodeSeparateXYZ');sr=sn.new('ShaderNodeValToRGB')
    sl.new(st.outputs['Generated'],ss.inputs[0]);sl.new(ss.outputs['X'],sr.inputs[0]);sl.new(sr.outputs['Color'],se.inputs[0])
    for f,left,right in [(0,'#2382c4','#237fc3'),(30,'#217fc3','#579ad0'),
                         (45,'#719fc4','#c3d4da'),(55,'#91adc9','#ece8ce'),
                         (56,'#9bb8ce','#efead0'),(61,'#a4b6c9','#d2d6d4')]:
        for element,col in zip(sr.color_ramp.elements,[left,right]):
            element.color=colour(col);element.keyframe_insert(data_path='color',frame=f+1)
    for f,y,angle,ys in [(0,0,0,1),(30,-35,.08,.94),(45,-70,.14,.9),(61,-110,.20,.85)]:
        air_motion.location=(0,y,0);air_motion.rotation_euler.z=angle;air_motion.scale=(1,ys,1)
        for prop in ('location','rotation_euler','scale'):air_motion.keyframe_insert(data_path=prop,frame=f+1)
    # The short control animation is authored and stored natively; later shot
    # boundaries remain outside this prototype's declared range.
    pose_path=Path(__file__).with_name('opening_pose.json')
    poses=json.loads(pose_path.read_text())['keys']
    projection=bpy.data.objects.new('Projected disk face axes',None);bpy.context.collection.objects.link(projection)
    projection.parent=rig;projection.location=(427,H-208,0)
    projection.rotation_euler.z=math.atan2(48,120);projection.scale=(math.hypot(120,48),math.hypot(66,151),1)
    spin=bpy.data.objects.new('Native disk surface spin',None);bpy.context.collection.objects.link(spin);spin.parent=projection
    bpy.context.view_layer.update()
    for obj in list(scene.objects):
        if obj.name.startswith(('Steel wear facet','Wear patch','Radial fine scratch')):
            obj.parent=spin;obj.matrix_parent_inverse=spin.matrix_world.inverted()
    for pose in poses:
        f=pose['source_frame'];scale=pose['scale'];tx,ty=pose['translation_xy']
        rig.location=(tx,ty,0);rig.scale=(scale,scale,1)
        rig.keyframe_insert(data_path='location',frame=f+1);rig.keyframe_insert(data_path='scale',frame=f+1)
        # Dense reference inspection reveals stronger late rotation than the
        # first feature-flow fit, whose tracked detail leaves the frame.
        correction=max(0,(f-40)/21)*.73
        spin.rotation_euler.z=pose['surface_spin_radians']-correction;spin.keyframe_insert(data_path='rotation_euler',frame=f+1)
    # The bar changes its projected slope independently of the zoom. Shape keys
    # store that observed deformation in editable geometry rather than rotating
    # an entire static drawing. All points use manual image-space measurements.
    bar_anchors={
        0:[(-40,339),(363,206),(372,207),(378,213),(380,224),(370,231),(-40,397)],
        30:[(-40,313),(358,211),(370,212),(375,218),(376,231),(365,237),(-40,362)],
        49:[(-40,294),(358,215),(368,215),(374,221),(375,235),(364,242),(-40,343)],
        54:[(-40,282),(352,215),(361,214),(368,220),(369,234),(359,241),(-40,332)],
        55:[(-40,285),(353,220),(362,218),(369,223),(370,238),(360,246),(-40,335)],
        56:[(-40,280),(354,214),(362,213),(369,219),(370,233),(360,241),(-40,330)],
        58:[(-40,278),(334,222),(341,222),(349,230),(350,245),(341,257),(-40,334)],
        60:[(-40,269),(309,222),(318,224),(326,233),(327,254),(314,268),(-40,337)],
        61:[(-40,263),(287,222),(299,224),(307,234),(307,259),(294,274),(-40,337)]}
    highlight_anchors={
        0:[(-40,340),(318,221),(331,220),(339,230),(337,243),(-40,395)],
        30:[(-40,315),(312,222),(326,221),(334,230),(330,239),(-40,369)],
        45:[(-40,296),(305,224),(318,221),(326,229),(323,235),(-40,308)],
        61:[(-40,264),(220,235),(228,237),(225,241),(216,244),(-40,277)]}
    def interp_anchors(mapping,f):
        times=sorted(mapping)
        lo=max(t for t in times if t<=f);hi=min(t for t in times if t>=f)
        fac=0 if hi==lo else (f-lo)/(hi-lo)
        return [(a[0]+(b[0]-a[0])*fac,a[1]+(b[1]-a[1])*fac) for a,b in zip(mapping[lo],mapping[hi])]
    def keep_highlight_inside(points,outline):
        result=[]
        for x,y in points:
            hits=[]
            for a,b in zip(outline,outline[1:]+outline[:1]):
                if abs(a[0]-b[0])<1e-8:continue
                fac=(x-a[0])/(b[0]-a[0])
                if -.00001<=fac<=1.00001:hits.append(a[1]+fac*(b[1]-a[1]))
            if hits:y=max(min(hits)+.6,min(max(hits)-.6,y))
            result.append((x,y))
        return result
    for obj,mapping in [(bar,bar_anchors),(bpy.data.objects['Steel bar shaft contour'],bar_anchors),(reflection,highlight_anchors)]:
        obj.shape_key_add(name='Basis')
        for pose in poses:
            f=pose['source_frame'];s=pose['scale'];tx,ty=pose['translation_xy']
            key=obj.shape_key_add(name=f'Observed bar perspective {f:02d}')
            points=interp_anchors(mapping,f)
            if obj is reflection:points=keep_highlight_inside(points,interp_anchors(bar_anchors,f))
            for point,(x,y) in zip(key.data,points):
                point.co=((x-tx)/s,((H-y)-ty)/s,0)
            if f>0:key.value=0;key.keyframe_insert(data_path='value',frame=f)
            key.value=1;key.keyframe_insert(data_path='value',frame=f+1)
            key.value=0;key.keyframe_insert(data_path='value',frame=f+2)
    shaft_material=mat('#c3c2d1');shaft_emission=next(n for n in shaft_material.node_tree.nodes if n.type=='EMISSION')
    for f,col in [(0,'#c3c2d1'),(30,'#aaa8c0'),(45,'#9997b3'),(61,'#767795')]:
        shaft_emission.inputs[0].default_value=colour(col)
        shaft_emission.inputs[0].keyframe_insert(data_path='default_value',frame=f+1)
    for f,col in [(0,'#e7e7e0'),(30,'#d3d3d2'),(45,'#b8bac8'),(61,'#b3b2bd')]:
        material=reflection.data.materials[0];node=next(n for n in material.node_tree.nodes if n.type=='EMISSION')
        node.inputs[0].default_value=colour(col);node.inputs[0].keyframe_insert(data_path='default_value',frame=f+1)
    # Broad irregular metal shading remains procedural and editable. This is
    # independent material detail, with no raster sample fed to the renderer.
    plate_colours=['#55516e','#4a4664','#4c4968','#504b6b','#524d70','#575271']
    for hexcode in plate_colours:
        material=mat(hexcode);nodes=material.node_tree.nodes;links=material.node_tree.links
        emission=next(n for n in nodes if n.type=='EMISSION')
        coords=nodes.new('ShaderNodeTexCoord');noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=.085;noise.inputs['Detail'].default_value=2.2
        ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.25;ramp.color_ramp.elements[0].color=(.82,.82,.82,1)
        ramp.color_ramp.elements[1].position=.72;ramp.color_ramp.elements[1].color=(1.04,1.04,1.04,1)
        mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
        links.new(coords.outputs['Object'],noise.inputs['Vector']);links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        links.new(ramp.outputs['Color'],mix.inputs[2]);links.new(mix.outputs['Color'],emission.inputs[0])
        base=colour(hexcode)
        for f,fac in [(0,1),(30,.95),(45,.90),(61,.68)]:
            mix.inputs[1].default_value=tuple(c*fac for c in base[:3])+(1,)
            mix.inputs[1].keyframe_insert(data_path='default_value',frame=f+1)
    for animated in (rig,spin,background_motion,air_motion,late_stands,track):
        action=animated.animation_data.action
        if hasattr(action,'fcurves'):curves=list(action.fcurves)
        else:curves=[fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
        for fc in curves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    scene.frame_start=1;scene.frame_end=62;scene.frame_set(frame+1)
    # Render authored background separately for controlled defocus. The native
    # compositor retains editable source geometry; no reference image is loaded.
    bg=bpy.data.collections.new('Authored blurred background');scene.collection.children.link(bg)
    fg=bpy.data.collections.new('Authored sharp foreground');scene.collection.children.link(fg)
    for obj in list(scene.objects):
        if obj.type in ('CURVE','MESH'):
            target=bg if obj.location.z<40 else fg
            for collection in list(obj.users_collection):collection.objects.unlink(obj)
            target.objects.link(obj)
    scene.render.film_transparent=True
    background=scene.view_layers[0];background.name='Background'
    foreground=scene.view_layers.new('Foreground')
    background.layer_collection.children[fg.name].exclude=True
    background.layer_collection.children[bg.name].exclude=False
    foreground.layer_collection.children[bg.name].exclude=True
    foreground.layer_collection.children[fg.name].exclude=False
    if bpy.app.version >= (5,0,0):
        tree=bpy.data.node_groups.new('Independent plate compositing','CompositorNodeTree')
        scene.compositing_node_group=tree
        tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    else:
        scene.use_nodes=True;tree=scene.node_tree
    nodes=tree.nodes;nodes.clear();links=tree.links
    bn=nodes.new('CompositorNodeRLayers');bn.layer='Background'
    fn=nodes.new('CompositorNodeRLayers');fn.layer='Foreground'
    blur=nodes.new('CompositorNodeBlur')
    if bpy.app.version >= (5,0,0):
        blur.inputs['Size'].default_value[0]=30
        blur.inputs['Size'].default_value[1]=14
    else:
        blur.filter_type='GAUSS';blur.size_x=30;blur.size_y=14
    for f,bx,by in [(0,30,14),(30,36,14),(49,30,10),(54,24,8),(55,24,8),
                    (56,0,0),(57,8,3),(58,24,8),(60,24,8),(61,24,8)]:
        if bpy.app.version >= (5,0,0):
            blur.inputs['Size'].default_value[0]=bx;blur.inputs['Size'].default_value[1]=by
            blur.inputs['Size'].keyframe_insert(data_path='default_value',frame=f+1)
        else:
            blur.size_x=bx;blur.size_y=by
            blur.keyframe_insert(data_path='size_x',frame=f+1);blur.keyframe_insert(data_path='size_y',frame=f+1)
    over=nodes.new('CompositorNodeAlphaOver')
    if bpy.app.version >= (5,0,0):
        over.inputs['Factor'].default_value=1
        over_background=over.inputs['Background'];over_foreground=over.inputs['Foreground']
    else:
        over.inputs[0].default_value=1
        over_background=over.inputs[1];over_foreground=over.inputs[2]
    output_node=nodes.new('NodeGroupOutput' if bpy.app.version >= (5,0,0) else 'CompositorNodeComposite')
    links.new(bn.outputs['Image'],blur.inputs['Image']);links.new(blur.outputs['Image'],over_background)
    links.new(fn.outputs['Image'],over_foreground);links.new(over.outputs['Image'],output_node.inputs['Image'])
    scene['source_sha256']='5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04'
    scene['source_frame']=frame;scene['independent_authorship']=True
    scene['asset_origin']='Hand-authored editable vector/mesh geometry; no image textures'
    scene['visual_approved']=False
    scene['opening_motion_revision']='R04 source-anchored late hub trajectory and separate native background reveal; full motion QA pending'
    scene.frame_set(frame+1)
    scene.render.filepath=str(Path(output).resolve())
    if blend:
        Path(blend).parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(Path(blend).resolve()))
    Path(output).parent.mkdir(parents=True,exist_ok=True);bpy.ops.render.render(write_still=True)
    return scene

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--frame',type=int,default=0);p.add_argument('--output',required=True)
    p.add_argument('--blend');p.add_argument('--resolution',default='1920x1080');p.add_argument('--samples',type=int,default=16)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not 0<=a.frame<=61:raise ValueError('Opening plate prototype implements only frames0..61; do not pad the film')
    build(a.frame,a.output,tuple(map(int,a.resolution.split('x'))),a.samples,a.blend)
