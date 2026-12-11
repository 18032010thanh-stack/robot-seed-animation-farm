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

def build(frame,output,resolution=(1920,1080),samples=16,blend=None):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
    scene.cycles.seed=1212;scene.cycles.use_denoising=False;scene.cycles.max_bounces=1
    scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.render.resolution_x,scene.render.resolution_y=resolution;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.world.color=(0,0,0)
    cam=bpy.data.objects.new('Source-matched orthographic camera',bpy.data.cameras.new('Source-matched orthographic camera'))
    bpy.context.collection.objects.link(cam);cam.location=(320,180,900);cam.data.type='ORTHO';cam.data.ortho_scale=640;cam.data.clip_end=2000;scene.camera=cam
    sky=shape('Blue sky',[(-50,-80),(750,-80),(750,450),(-50,450)],0,'#2486c5')
    rng=random.Random(923)
    # Layered diagonal stadium and ground shapes directly designed for this shot.
    shape('Distant stand shadow',[(-20,151),(670,483),(670,557),(-20,225)],1,'#66646b')
    shape('Cream stadium parapet',[(-30,165),(660,499),(660,541),(-30,208)],1.2,'#dad0b8')
    shape('Grass in motion',[(-10,246),(665,584),(665,700),(-10,700)],1.4,'#6ea326')
    shape('Track in motion',[(-50,311),(540,602),(680,713),(-50,425)],1.6,'#bc5948')
    for i in range(130):
        x=rng.uniform(-100,670); y=rng.uniform(170,400)+.48*x
        leng=rng.uniform(10,110); col=rng.choice(['#afb0a0','#d6cfbc','#a8b076','#708d35','#839c4c','#ede1c7'])
        shape(f'Ground streak {i}',[(x,y),(x+leng,y+leng*.49),(x+leng-5,y+leng*.49+1.8),(x-4,y+2)],2+i*.0001,col)
    for i in range(22):
        x=rng.uniform(-80,35);y=rng.uniform(68,110)+x*.48;length=rng.uniform(25,72)
        shape(f'Cloud stroke {i}',[(x,y),(x+length*.2,y-5),(x+length,y+length*.43),(x+length*.75,y+length*.46+7),(x+3,y+8)],2.5+i*.0001,rng.choice(['#dfedf1','#eff5f4','#c2e0ee','#acd1e4']),smooth=True)
    shape('Blurred scoreboard mass',[(169,208),(226,159),(285,182),(296,250),(239,254)],2.7,'#34415d',smooth=True)
    for i in range(42):
        x=rng.uniform(-20,660);y=rng.uniform(-20,380);length=rng.uniform(10,85)
        line(f'Atmosphere motion {i}',[(x,y),(x+length,y+length*.52)],3,rng.choice(['#2076b2','#348fca','#459acb']),rng.uniform(.35,1.8))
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
    # Off-centre concentric projections deliberately follow the observed drawing.
    for k,s in enumerate([.89,.84,.70,.57,.43]):
        cx=393+34*s*s;cy=218-10*s*s
        col=['#4a4664','#4c4968','#504b6b','#524d70','#575271'][k]
        shape(f'Recess band {k}',ellipse(cx,cy,s),11.2+k*.02,col,parent=rig)
        line(f'Recess edge {k}',ellipse(cx,cy,s),11.21+k*.02,'#39374f',.35,True,parent=rig)
    # Worn metal facets and patches, clipped analytically within the front disk.
    for i in range(170):
        a=rng.uniform(0,math.tau);rr=math.sqrt(rng.random())*.96
        x=427+rr*(120*math.cos(a)+66*math.sin(a));y=208+rr*(-48*math.cos(a)+151*math.sin(a))
        sx=rng.uniform(.8,4.5);sy=rng.uniform(.5,4)
        col=rng.choice(['#5b5774','#626079','#46425f','#706c84','#4b4863'])
        shape(f'Steel wear facet {i}',[(x-sx,y),(x-.5,y-sy),(x+sx,y-sy*.4),(x+sx*.4,y+sy)],11.40+i*.00001,col,parent=rig)
    for group,(cx,cy,size,col) in enumerate([(445,278,31,'#777189'),(485,79,17,'#8c879a'),(337,89,13,'#8d889c'),(529,142,22,'#8d8799'),(340,129,10,'#654144'),(435,329,9,'#653e47'),(427,196,9,'#64404a')]):
        for i in range(28):
            x=cx+rng.uniform(-size*.45,size*.45);y=cy+rng.uniform(-size,size)
            r=rng.uniform(.5,2.5)
            shape(f'Wear patch {group} {i}',[(x-r,y),(x+r*.2,y-r),(x+r,y+r),(x-r*.5,y+r*1.4)],11.5+group*.001,col,parent=rig)
    for i in range(35):
        a=rng.random()*math.tau;rr=rng.uniform(.72,.96)
        x=427+rr*(120*math.cos(a)+66*math.sin(a));y=208+rr*(-48*math.cos(a)+151*math.sin(a))
        line(f'Radial fine scratch {i}',[(x,y),(x-3,y-7)],11.6,rng.choice(['#8c879b','#bab7c1','#393950']),rng.uniform(.14,.36),parent=rig)
    # Hub and shaft geometry.
    hub=ellipse(391,217,.28);shape('Hub dark socket',hub,12,'#44425f','#292a43',.8,parent=rig)
    shape('Socket face',[(367,193),(383,186),(400,190),(410,201),(412,222),(401,235),(385,244),(369,235),(359,218)],12.1,'#a1a0b6','#3a3b53',.75,parent=rig)
    line('Socket rim highlight',[(368,194),(383,187),(399,191),(409,202),(410,218),(401,232)],12.2,'#e1dfe5',1.1,parent=rig)
    shaft=[(-40,339),(363,206),(372,207),(378,213),(380,224),(370,231),(-40,397)]
    shape('Steel bar shaft',shaft,12.5,'#c3c2d1','#44415c',.7,parent=rig)
    shape('Bar reflected cream light',[(-40,340),(318,221),(331,220),(339,230),(337,243),(-40,395)],12.6,'#e7e7e0',parent=rig)
    # Thin whipping droplets / air strokes, all editable curves.
    for i in range(44):
        x=rng.uniform(150,370);y=rng.uniform(-80,158)
        line(f'Arc trail {i}',[(x-65,y-34),(x-11,y-4),(x+34,y+15),(x+62,y+57)],8+i*.0001,rng.choice(['#d5d4e0','#b4b4cd','#e2dce4']),rng.uniform(.2,.55),smooth=True)
    for i in range(45):
        x=rng.uniform(10,395);y=rng.uniform(180,305);r=rng.uniform(.5,1.6)
        pts=[(x+math.cos(a*math.tau/12)*r,y+math.sin(a*math.tau/12)*r*.7) for a in range(12)]
        shape(f'Fine glint {i}',pts,14,'#f0eef3',outline='#8d8ca2',width=.1)
    # The short control animation is authored and stored natively; later shot
    # boundaries remain outside this prototype's declared range.
    for f,x,y,scale in [(0,0,0,1),(30,30,-1,1.015),(61,31,-3,1.47)]:
        rig.location=(x+(1-scale)*427,-y+(1-scale)*152,0);rig.scale=(scale,scale,1)
        rig.keyframe_insert(data_path='location',frame=f+1);rig.keyframe_insert(data_path='scale',frame=f+1)
    if rig.animation_data:
        action=rig.animation_data.action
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
        if obj.type=='CURVE':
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
    blur=nodes.new('CompositorNodeBlur');blur.filter_type='GAUSS';blur.size_x=30;blur.size_y=14
    over=nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1
    output_node=nodes.new('NodeGroupOutput' if bpy.app.version >= (5,0,0) else 'CompositorNodeComposite')
    links.new(bn.outputs['Image'],blur.inputs['Image']);links.new(blur.outputs['Image'],over.inputs[1])
    links.new(fn.outputs['Image'],over.inputs[2]);links.new(over.outputs['Image'],output_node.inputs['Image'])
    scene['source_sha256']='5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04'
    scene['source_frame']=frame;scene['independent_authorship']=True
    scene['asset_origin']='Hand-authored editable vector/mesh geometry; no image textures'
    scene['visual_approved']=False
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
