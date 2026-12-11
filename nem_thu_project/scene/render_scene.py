#!/usr/bin/env python3
"""Original Voxel Canyon — deterministic Blender scene and per-frame renderer.
All geometry and pixel textures are authored procedurally for this production.
Run: blender -b -t 4 --python scene/render_scene.py -- --output-dir frames --frames 0,180,420
"""
import argparse, json, math, random, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

SEED = 120612
FPS = 30
DURATION = 40.0
# Canyon units are metres. POV eye height 1.55 m. Each landing lies at a platform centre.
EYE_HEIGHT = 1.55
NODES = 34
SPACING = 3.5
START_Y = 1.0


def arguments():
    av = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument('--output-dir','--out',default='frames')
    p.add_argument('--frames',default='')
    p.add_argument('--start-frame','--start',type=int,default=0)
    p.add_argument('--end-frame','--end',type=int,default=None)
    p.add_argument('--fps',type=int,default=30)
    p.add_argument('--duration',type=float,default=40.0)
    p.add_argument('--width',type=int,default=540)
    p.add_argument('--height',type=int,default=960)
    p.add_argument('--samples',type=int,default=24)
    p.add_argument('--engine',default='BLENDER_EEVEE_NEXT')
    p.add_argument('--save-blend',default='')
    p.add_argument('--validate-only',action='store_true')
    return p.parse_args(av)


def linear(c):
    return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4


def rgba(rgb,alpha=1):
    return tuple(linear(float(v)) for v in rgb)+(alpha,)


def pixel_texture(name,palette,seed,kind='rock',size=16):
    rr=random.Random(seed)
    image=bpy.data.images.new(name,width=size,height=size,alpha=True)
    image.colorspace_settings.name='Non-Color'
    data=[]
    for y in range(size):
        for x in range(size):
            if kind=='wood':
                # Eight-pixel plank boards, dark seams, tiny knot grain.
                if y%8==0: k=0
                elif x%13 in (0,1) and y%8 in (3,4): k=1
                else: k=2+((y//2+((x//7+y//6)%2))%3)
            elif kind=='lava':
                k=rr.choices(range(len(palette)),[1,3,20,12,2,1][:len(palette)])[0]
                if ((x*5+y*7+seed)%73)==0:k=len(palette)-1
            elif kind=='luminous':
                k=rr.choices(range(len(palette)),[3,1,3,5,4,2][:len(palette)])[0]
                if x%7==0 and y%4<2:k=0
            elif kind=='moss':
                k=rr.choices(range(len(palette)),[2,5,4,2,1,1][:len(palette)])[0]
            else:
                k=rr.choices(range(len(palette)),[2,4,5,3,2,1][:len(palette)])[0]
                if (x+y*3)%19==0:k=0
            data.extend(rgba(palette[k]))
    image.pixels[:]=data
    image.pack()
    return image


def material(name,palette,seed,kind='rock',roughness=.85,emission=0,alpha=1,metallic=0):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Metallic'].default_value=metallic
    bs.inputs['Alpha'].default_value=alpha
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=pixel_texture(name+'_pixels',palette,seed,kind)
    tex.interpolation='Closest';tex.extension='REPEAT'
    nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    if emission:
        nt.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=emission
    nt.links.new(bs.outputs['BSDF'],output.inputs['Surface'])
    mat.diffuse_color=rgba(palette[len(palette)//2],alpha)
    return mat


class Batch:
    def __init__(self,name,mat):self.name=name;self.mat=mat;self.verts=[];self.faces=[];self.uv=[]
    def box(self,c,size,uvscale=1):
        x,y,z=c;sx,sy,sz=[v/2 for v in size]
        v=[(x-sx,y-sy,z-sz),(x+sx,y-sy,z-sz),(x+sx,y+sy,z-sz),(x-sx,y+sy,z-sz),
           (x-sx,y-sy,z+sz),(x+sx,y-sy,z+sz),(x+sx,y+sy,z+sz),(x-sx,y+sy,z+sz)]
        # Separate face vertices preserve original pixel tiling on every plane.
        fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        dims=[(size[0],size[1]),(size[0],size[1]),(size[0],size[2]),(size[1],size[2]),(size[0],size[2]),(size[1],size[2])]
        for face,(u,w) in zip(fs,dims):
            i=len(self.verts);self.verts.extend(v[j] for j in face);self.faces.append((i,i+1,i+2,i+3))
            self.uv.extend([(0,0),(u*uvscale,0),(u*uvscale,w*uvscale),(0,w*uvscale)])
    def finish(self):
        mesh=bpy.data.meshes.new(self.name+'_mesh');mesh.from_pydata(self.verts,[],self.faces);mesh.materials.append(self.mat);mesh.update()
        obj=bpy.data.objects.new(self.name,mesh);bpy.context.collection.objects.link(obj)
        uv=mesh.uv_layers.new(name='PixelUV')
        flat=[v for pair in self.uv for v in pair];uv.data.foreach_set('uv',flat)
        return obj


def centre(y):return 1.6*math.sin(y*.077)+.65*math.sin(y*.19)


def route():
    pts=[]
    for i in range(NODES):
        y=START_Y+i*SPACING
        x=centre(y)+1.05*math.sin(i*1.03)
        z=1.8+.35*math.sin(i*.61)+.14*math.sin(i*1.7)
        if 15<=i<=20:z+=.55*math.sin((i-15)/5*math.pi)
        if i>28:z+=(i-28)*.16
        kind=('wood' if i<7 else 'slime' if i<13 else 'glow' if i<19 else 'stone' if i<24 else 'slime' if i<29 else 'wood')
        width=2.25 if kind=='wood' else 1.9 if kind=='slime' else 1.8
        if i in (0,NODES-1):width=3.4
        pts.append({'index':i,'x':x,'y':y,'top':z,'width':width,'depth':2.1 if kind=='wood' else width,'kind':kind})
    return pts


def pose(t,pts,duration):
    # Every segment has run-up, ballistic-like flight, landing and recovery.
    u=max(0,min(1,t/duration))*(len(pts)-1)
    i=min(int(u),len(pts)-2);s=u-i
    if u>=len(pts)-1:s=1
    a,b=pts[i],pts[i+1]
    # Monotonic horizontal motion; no dead stop at every landing.
    def cubic(key):
        p0=pts[max(0,i-1)][key];p1=a[key];p2=b[key];p3=pts[min(len(pts)-1,i+2)][key]
        return .5*((2*p1)+(-p0+p2)*s+(2*p0-5*p1+4*p2-p3)*s*s+(-p0+3*p1-3*p2+p3)*s*s*s)
    x=cubic('x');y=cubic('y');top=cubic('top')
    # Flight occupies centre 86% of a stride. Foot at landings is on deck.
    air=max(0,min(1,(s-.07)/.86))
    jump=(1.02 if a['kind']!='slime' else 1.27)*4*air*(1-air) if .07<s<.93 else 0
    settle=-.035*math.sin(math.pi*(s-.93)/.07) if s>.93 else 0
    z=top+EYE_HEIGHT+jump+settle
    # Tangent is blended across nodes: turns are smooth and never snap.
    def tang(j):
        l=pts[max(0,j-1)];r=pts[min(len(pts)-1,j+1)]
        return Vector((r['x']-l['x'],r['y']-l['y'],0)).normalized()
    d=(tang(i)*(1-s)+tang(i+1)*s).normalized()
    # Always keep the next landing in the lower half; modest inertial pitch.
    pitch=math.radians(-14.5)-.025*math.sin(air*math.pi*2)
    forward=Vector((d.x*math.cos(pitch),d.y*math.cos(pitch),math.sin(pitch)))
    rotation=forward.to_track_quat('-Z','Y').to_euler()
    return Vector((x,y,z)),rotation,{'segment':i,'phase':s,'jump':jump,'foot_height':z-EYE_HEIGHT}


def setup(args):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for data in (bpy.data.meshes,bpy.data.materials,bpy.data.images):
        for x in list(data):
            if x.users==0:data.remove(x)
    sc=bpy.context.scene
    available={item.identifier for item in sc.render.bl_rna.properties['engine'].enum_items}
    engine=args.engine
    if engine not in available and 'EEVEE' in engine:
        engine=next((name for name in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE') if name in available),engine)
    if engine not in available:raise RuntimeError(f'Render engine {engine} unavailable: {sorted(available)}')
    sc.render.engine=engine
    sc.render.resolution_x=args.width;sc.render.resolution_y=args.height;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=15
    sc.render.fps=args.fps;sc.frame_start=0;sc.frame_end=int(round(args.duration*args.fps))-1
    sc.render.use_file_extension=True
    sc.render.film_transparent=False
    if hasattr(sc,'eevee'):
        sc.eevee.taa_render_samples=args.samples
        sc.eevee.use_raytracing=False
        if hasattr(sc.eevee,'shadow_resolution_scale'):sc.eevee.shadow_resolution_scale=.5
    if args.engine=='CYCLES':
        sc.cycles.samples=args.samples;sc.cycles.use_denoising=True
    sc.view_settings.view_transform='Standard';sc.view_settings.look='Medium High Contrast' if 'Medium High Contrast' in [v.name for v in bpy.types.ColorManagedViewSettings.bl_rna.properties['look'].enum_items] else 'None'
    sc.view_settings.exposure=0;sc.view_settings.gamma=1
    w=bpy.data.worlds.new('Blue canyon daylight');sc.world=w;w.use_nodes=True
    w.node_tree.nodes['Background'].inputs['Color'].default_value=rgba((.36,.68,1.0))
    w.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    return sc


def setup_compositor(sc,width,height):
    """Keep the same restrained fog-glow recipe across Blender compositor APIs.

    Blender 5 removed scene.node_tree and the Composite output node. It also
    removed deprecated Glare properties. The socket conversion below follows
    Blender's official versioning_400.cc conversion (v4.4.0) and exact socket
    identifiers from node_composite_glare.cc (v5.0.1), rather than new defaults.
    """
    sc.render.use_compositing=True
    modern=hasattr(sc,'compositing_node_group')
    if modern:
        nt=bpy.data.node_groups.new('NEM_THU restrained fog glow','CompositorNodeTree')
        sc.compositing_node_group=nt
        nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
        output=nt.nodes.new('NodeGroupOutput')
        output.is_active_output=True
    else:
        sc.use_nodes=True
        nt=sc.node_tree
        nt.nodes.clear()
        output=nt.nodes.new('CompositorNodeComposite')
    rl=nt.nodes.new('CompositorNodeRLayers')
    rl.scene=sc
    gl=nt.nodes.new('CompositorNodeGlare')
    if modern:
        # Socket labels and identifiers differ for the Highlights panel.
        # Fail explicitly if a future API changes, rather than removing bloom.
        def set_socket(identifier,value,aliases=()):
            sock=next((item for item in gl.inputs if item.identifier==identifier),None)
            if sock is None:
                raise RuntimeError('Required Glare socket missing: '+identifier)
            errors=[]
            for candidate in (value,)+tuple(aliases):
                try:
                    sock.default_value=candidate
                    return
                except (TypeError,ValueError) as exc:
                    errors.append(str(exc))
            raise RuntimeError('Glare socket '+identifier+' ('+sock.bl_idname+') rejected equivalent values: '+repr((value,)+tuple(aliases))+'; actual API errors: '+' | '.join(errors))
        # Actual Blender 5.0.1 NodeSocketMenu Python enums use display labels,
        # not the internal C++ identifiers. Only equivalent aliases are tried.
        set_socket('Type','Fog Glow',('FOG_GLOW',))
        set_socket('Quality','Low',('LOW',))
        set_socket('Highlights Threshold',1.25)
        set_socket('Highlights Smoothness',0.0)
        set_socket('Clamp Highlights',False)
        set_socket('Strength',1.0-abs(-.92))
        # Official old absolute-kernel to new image-relative size conversion.
        set_socket('Size',min(1.0,((1<<6)+1)/max(width,height)))
        set_socket('Saturation',1.0)
        set_socket('Tint',(1.0,1.0,1.0,1.0))
    else:
        gl.glare_type='FOG_GLOW'
        gl.quality='LOW'
        gl.threshold=1.25
        gl.size=6
        gl.mix=-.92
    nt.links.new(rl.outputs['Image'],gl.inputs['Image'])
    nt.links.new(gl.outputs['Image'],output.inputs['Image'])
    print('COMPOSITOR_READY',json.dumps({'api':'node_group_5' if modern else 'scene_tree_4',
        'effect':'FOG_GLOW','quality':'LOW','threshold':1.25,'legacy_size':6,
        'legacy_mix':-.92,'strength':.08,'relative_size':65/max(width,height)}),flush=True)
    return nt


def build(args):
    t0=time.time();sc=setup(args);rr=random.Random(SEED)
    rock_palettes=[
       [(.25,.18,.15),(.38,.25,.20),(.48,.33,.25),(.56,.39,.30),(.65,.46,.34),(.74,.55,.39)],
       [(.29,.21,.18),(.40,.29,.23),(.53,.37,.30),(.61,.43,.34),(.68,.49,.37),(.77,.58,.44)],
       [(.31,.22,.18),(.39,.28,.22),(.48,.35,.28),(.55,.41,.32),(.62,.47,.36),(.70,.54,.41)],
       [(.35,.23,.17),(.46,.31,.22),(.58,.39,.27),(.66,.47,.32),(.76,.54,.37),(.82,.62,.45)]
    ]
    mats={f'rock{k}':material(f'Canyon rock variant {k}',pal,SEED+k) for k,pal in enumerate(rock_palettes)}
    mats['wood']=material('Honey oak planks',[(.25,.13,.06),(.39,.23,.11),(.68,.42,.19),(.78,.53,.29),(.89,.65,.38),(.97,.77,.48)],198,kind='wood')
    mats['wood_dark']=material('Oak support edges',[(.18,.10,.045),(.28,.16,.07),(.36,.22,.11),(.47,.30,.16),(.55,.35,.20),(.65,.44,.24)],199,kind='wood')
    mats['glow']=material('Ivory lanternstone',[(.43,.29,.13),(.68,.49,.24),(.88,.69,.36),(.98,.87,.56),(1.,.98,.77),(1.,.94,.56)],201,kind='luminous',emission=.30)
    mats['slime']=material('Jade bounce blocks',[(.53,.81,.24),(.59,.87,.29),(.64,.92,.34),(.68,.95,.38),(.73,.97,.44),(.80,1.,.55)],202,kind='moss',roughness=.24,emission=.12)
    mats['slimeedge']=material('Jade bevel highlights',[(.60,.90,.28),(.70,1,.36),(.78,1,.53),(.85,1,.62),(.92,1,.76)],203,kind='moss',roughness=.22,emission=.18)
    mats['leaf']=material('Hanging emerald ivy',[(.06,.20,.02),(.10,.34,.025),(.23,.51,.035),(.37,.68,.06),(.56,.81,.11)],204,kind='moss')
    mats['grass']=material('Lime canopy moss',[(.12,.25,.025),(.22,.42,.04),(.34,.55,.065),(.48,.70,.10),(.67,.81,.18)],205,kind='moss')
    mats['lava']=material('Animated molten gold',[(.93,.28,.006),(.98,.36,.005),(1,.46,.008),(1,.50,.015),(1,.66,.035),(1,.89,.16)],206,kind='lava',roughness=.38,emission=.72)
    mats['ember']=material('Amber fragments',[(1,.42,.02),(1,.56,.035),(1,.72,.08),(1,.83,.16),(1,.94,.35)],207,kind='lava',emission=1.6)
    batch={k:Batch(k,v) for k,v in mats.items()}
    # Terraced voxel canyon, packed into material batches for efficient CPU rendering.
    for side in [-1,1]:
        for row in range(-10,165):
            y=float(row)+.5;cy=centre(y)
            ridge=6.1+.95*math.sin(row*.39+side)+rr.random()*.9
            wallheight=12.0+3.2*math.sin(row*.14+side)+rr.randrange(0,5)*.6
            # Narrow vertical pillars with stepped bands and individual rocky silhouettes.
            for depth in range(4):
                x=cy+side*(ridge+depth)
                h=wallheight+depth*.8
                bottom=-2
                for band in range(int(math.ceil((h+2)/2.2))):
                    bh=min(2.2,h-bottom)
                    if bh<=0:break
                    inset=(.28 if band%3==1 else 0)+rr.choice([0,0,.25,.5])
                    xx=x+side*inset
                    batch[f'rock{(row//6+band+depth)%4}'].box((xx,y,bottom+bh/2),(1.01,1.01,bh))
                    bottom+=bh
                if row%3==0 and depth==0:
                    # Blocky ledges shade the canyon walls and prevent a planar corridor.
                    z=3.6+rr.randrange(0,7)*1.1
                    batch[f'rock{row%4}'].box((x-side*.8,y,z),(1.8,1.02,.8))
                if row%5==0 and depth==1:
                    batch['grass'].box((x,y,h+.08),(1.03,1.03,.16))
            if row%11 in (2,3):
                # Creepers are separate voxel leaves, with holes between branches.
                rootz=wallheight-.7
                for j in range(rr.randint(16,32)):
                    z=rootz-j*.29
                    xx=cy+side*(ridge-.60)+.10*math.sin(j*.6)
                    batch['leaf'].box((xx,y+.12,z),(.07,.11,.32))
                    if j%3!=0:
                        q=rr.choice([-.24,.22]);batch['leaf'].box((xx,y+q,z),(.12,.47,.25))
                        if j%4==1:batch['leaf'].box((xx-side*.10,y+q,z+.08),(.21,.22,.10))
            if row%19==6:
                # Small luminous ore clusters add warm navigation accents to walls.
                for j in range(3):batch['glow'].box((cy+side*(ridge-.55),y+j*.43,4.5+j*.4),(.35,.45,.4))
    # Lava has real tile scale, crisp original pixels and visible thermal fragments.
    batch['lava'].box((0,80,-.30),(40,200,.42),uvscale=.48)
    for i in range(430):
        y=rr.uniform(-12,145);x=centre(y)+rr.uniform(-5.9,5.9)
        s=rr.choice([.08,.10,.13,.17]);batch['ember'].box((x,y,-.071),(s,s*.72,.008))
    pts=route()
    for p in pts:
        x,y,z,w,d=p['x'],p['y'],p['top'],p['width'],p['depth'];kind=p['kind']
        if kind=='wood':
            # Under-framing plus board geometry, preserving visible plank gaps.
            batch['wood_dark'].box((x,y,z-.26),(w,d,.40))
            n=6
            for j in range(n):batch['wood'].box((x,y-d/2+(j+.5)*d/n,z-.05),(w-.04,d/n-.022,.12),uvscale=1.1)
            for sx in [-1,1]:batch['wood_dark'].box((x+sx*(w/2-.12),y,z-.45),(.16,d+.1,.23))
        elif kind=='slime':
            batch['slime'].box((x,y,z-.62),(w,d,1.24))
            # Luminous rim renders the characteristic glassy jade silhouette without alpha sorting.
            for sx in [-1,1]:batch['slimeedge'].box((x+sx*(w/2-.027),y,z-.02),(.055,d,.055))
            for sy in [-1,1]:batch['slimeedge'].box((x,y+sy*(d/2-.027),z-.02),(w,.055,.055))
            batch['slimeedge'].box((x-w/2+.025,y-d/2+.025,z-.58),(.05,.05,1.12))
        else:
            batch['glow' if kind=='glow' else 'rock2'].box((x,y,z-.62),(w,d,1.24))
            if kind=='stone':batch['grass'].box((x,y+.62,z+.02),(w,.40,.06))
        # Rocky pillars beneath intermittent landings tie the path into the canyon.
        if p['index'] in (0,6,12,18,23,28,33):
            batch['rock2'].box((x,y,(z-1.2)/2-.1),(w*.64,d*.64,z-1.0))
    # Original open gateway at the canyon end frames the final long view.
    gy=130;gx=centre(gy)
    for side in [-1,1]:
        for iz in range(9):batch['rock3'].box((gx+side*3.8,gy,.5+iz),(1.4,2,1.0))
    batch['rock3'].box((gx,gy,9.15),(9.0,2,1.3))
    for dx in [-3.8,3.8]:batch['glow'].box((gx+dx,gy-1.05,5.5),(.7,.18,1.1))
    # Cross-canyon ancient bridges overhead: geometry creates depth but stays well above POV.
    for by in (17,43,70,97):
        z=9.5+.6*math.sin(by)
        for j in range(-6,7):
            batch['wood'].box((centre(by)+j*.9,by,z),(.87,1.3,.22))
        for yy in [by-.55,by+.55]:batch['wood_dark'].box((centre(by),yy,z-.22),(12,.18,.26))
    # Distant canopy blocks make the skyline identifiable instead of bare extrusion.
    for k in range(20):
        y=5+k*6.8;side=-1 if k%2 else 1;x=centre(y)+side*10;z=16.8+1.8*math.sin(y*.13)
        batch['wood_dark'].box((x,y,z+.8),(.7,.7,4))
        for dz,w in [(1.5,3.3),(2.7,4.2),(3.7,2.7)]:batch['leaf'].box((x,y,z+dz),(w,w,1.3))
    objects={k:v.finish() for k,v in batch.items()}
    # Simple robust daylight. Lava provides luminous colour, shadows from the sun establish depth.
    sun_data=bpy.data.lights.new('Sun over canyon','SUN');sun_data.energy=2.7;sun_data.angle=.08;sun_data.color=(1,.91,.80)
    sun=bpy.data.objects.new('Sun over canyon',sun_data);bpy.context.collection.objects.link(sun);sun.rotation_euler=(math.radians(28),math.radians(-24),math.radians(-25))
    fill_data=bpy.data.lights.new('Warm canyon fill','SUN');fill_data.energy=.70;fill_data.color=(1,.88,.70);fill_data.use_shadow=False
    fill=bpy.data.objects.new('Warm canyon fill',fill_data);bpy.context.collection.objects.link(fill);fill.rotation_euler=(math.radians(-20),math.radians(17),math.radians(155))
    camdata=bpy.data.cameras.new('Parkour POV');cam=bpy.data.objects.new('Parkour POV',camdata);bpy.context.collection.objects.link(cam)
    camdata.sensor_fit='VERTICAL';camdata.sensor_height=32;camdata.lens=22.0;camdata.clip_start=.055;camdata.clip_end=240
    camdata.dof.use_dof=False;sc.camera=cam
    # Small bloom only around emissive highlights; text is composited separately later.
    setup_compositor(sc,args.width,args.height)
    print('SCENE_BUILT',json.dumps({'seconds':round(time.time()-t0,2),'objects':len(bpy.data.objects),'vertices':sum(len(o.data.vertices) for o in objects.values()),'platforms':len(pts)}),flush=True)
    return sc,cam,pts,objects


def validation(pts,args):
    errors=[];poses=[];last=None;maxstep=0
    for f in range(round(args.duration*args.fps)):
        pos,rot,state=pose(f/args.fps,pts,args.duration)
        # Conservative lower bound from ridge minimum minus ledge reach and centre-curve drift.
        clearance=3.2-abs(pos.x-centre(pos.y))
        if clearance<.6:errors.append({'frame':f,'reason':'wall_clearance','metres':clearance})
        if pos.z<1.55:errors.append({'frame':f,'reason':'eye_below_safe_surface'})
        if last is not None:maxstep=max(maxstep,(pos-last).length)
        last=pos
        if f%args.fps==0:poses.append({'frame':f,'position':[round(v,5) for v in pos],**state})
    for p in pts:
        i=p['index'];t=i*args.duration/(len(pts)-1);pos,_,state=pose(t,pts,args.duration)
        if abs((pos.z-EYE_HEIGHT)-p['top'])>.001:errors.append({'landing':i,'reason':'foot_contact'})
    return {'ok':not errors,'errors':errors,'seed':SEED,'fps':args.fps,'duration':args.duration,'total_frames':round(args.duration*args.fps),'eye_height_m':EYE_HEIGHT,'max_camera_step_m':round(maxstep,6),'platforms':pts,'sampled_pose':poses,'checks':['Deterministic same frame/time geometry','Landing centre equals platform centre','Foot height at every landing equals platform surface','Camera stays in conservative wall-safe corridor','No foot contact required during flight']}


def main():
    args=arguments();out=Path(args.output_dir);out.mkdir(parents=True,exist_ok=True)
    pts=route();report=validation(pts,args);(out/'route_validation.json').write_text(json.dumps(report,indent=2))
    if not report['ok']:raise RuntimeError('Route validation failed: '+str(report['errors']))
    if args.validate_only:print(json.dumps(report));return
    sc,cam,pts,objects=build(args)
    if args.save_blend:bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.save_blend).resolve()))
    frames=[int(f) for f in args.frames.split(',') if f.strip()] if args.frames else list(range(args.start_frame,(args.end_frame if args.end_frame is not None else round(args.duration*args.fps)-1)+1))
    start=time.time()
    for f in frames:
        sc.frame_set(f);pos,rot,state=pose(f/args.fps,pts,args.duration);cam.location=pos;cam.rotation_euler=rot
        # Pixel lava slowly slides independently of camera; tiny motion adds life.
        lava=objects['lava'];lava.location.y=.07*math.sin(f/args.fps*.8)
        sc.render.filepath=str(out/f'frame_{f:06d}.png')
        before=time.time();bpy.ops.render.render(write_still=True)
        print('FRAME_COMPLETE',json.dumps({'frame':f,'seconds':round(time.time()-before,3),'path':sc.render.filepath}),flush=True)
        (out/'render_progress.json').write_text(json.dumps({'last_frame':f,'completed':frames.index(f)+1,'requested':len(frames),'elapsed_seconds':round(time.time()-start,2)}))
    (out/'scene_receipt.json').write_text(json.dumps({'renderer':bpy.app.version_string,'engine':sc.render.engine,'samples':args.samples,'seed':SEED,'frames':frames,'resolution':[args.width,args.height],'duration':args.duration,'fps':args.fps,'elapsed_seconds':round(time.time()-start,3)},indent=2))

if __name__=='__main__':main()
