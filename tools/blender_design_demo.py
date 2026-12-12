"""Build and render genuine editable Blender 3D backgrounds for EP02.
Usage: blender -b -t 4 --python tools/blender_design_demo.py
The original EP02 transparent foreground is composited in Blender, unmodified.
"""
import bpy, math, random, os, json, hashlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
OUT=Path("out/blender_demo").resolve()
OUT.mkdir(parents=True,exist_ok=True)
W,H=1080,1920
def sr(c):
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
def color(h):
    h=h.lstrip('#');return sr(tuple(int(h[i:i+2],16)/255 for i in (0,2,4)))
def mat(name,h,emission=0.,rough=.8,metal=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color(h),1)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    p.inputs["Emission Color"].default_value=(*color(h),1)
    p.inputs["Emission Strength"].default_value=emission
    return m
def em(name,h,strength=1.):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;n.clear();p=n.new("ShaderNodeEmission");p.inputs["Color"].default_value=(*color(h),1);p.inputs["Strength"].default_value=strength
    o=n.new("ShaderNodeOutputMaterial");m.node_tree.links.new(p.outputs[0],o.inputs["Surface"]);return m
def mesh(name,vs,fs,m):
    d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update()
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
def box(name,loc,dims,m):
    x,y,z=loc;a,b,c=[v/2 for v in dims]
    vs=[(x+i*a,y+j*b,z+k*c) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    return mesh(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def cyl(name,a,b,r,m,verts=12):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=d.length,location=(a+b)/2)
    o=bpy.context.object;o.name=name;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def ico(name,loc,scale,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m);return o
def lamp(name,x,y,h,warm,pole,power=90):
    # Actual lamp geometry and actual point source, not painted light cones.
    cyl(name+" post",(x,y,0),(x,y,h),.065,pole)
    box(name+" foot",(x,y,.06),(.23,.23,.12),pole)
    cyl(name+" bracket",(x,y,h),(x+.27,y,h+.03),.045,pole)
    box(name+" housing",(x+.29,y,h+.015),(.34,.24,.12),pole)
    box(name+" luminous underside",(x+.29,y,h-.052),(.25,.16,.026),warm)
    data=bpy.data.lights.new(name+" warm light",'POINT');data.color=(1,.62,.28);data.energy=power;data.shadow_soft_size=.23
    o=bpy.data.objects.new(name+" warm light",data);bpy.context.collection.objects.link(o);o.location=(x+.29,y,h-.18)
def tree(name,x,y,h,rng,wood,leaves):
    cyl(name+" trunk",(x,y,0),(x,y,h*.82),.075*h,wood,10)
    for j in range(3):
        a=rng.uniform(0,math.tau);dx=math.cos(a)*h*.30;dy=math.sin(a)*h*.23
        cyl(name+" branch",(x,y,h*.42),(x+dx,y+dy,h*.77),.035*h,wood,9)
    for j in range(8):
        a=rng.uniform(0,math.tau);rr=rng.uniform(.10,.43)*h
        ico(name+" canopy",(x+math.cos(a)*rr,y+math.sin(a)*rr*.7,h*rng.uniform(.69,1.02)),
            (h*rng.uniform(.24,.43),h*rng.uniform(.22,.35),h*rng.uniform(.22,.36)),leaves[j%len(leaves)])
def bench(name,x,y,metal,wood):
    for dx in (-.7,.7):
        box(name+" leg",(x+dx,y,.23),(.09,.55,.46),metal)
        cyl(name+" back support",(x+dx,y+.2,.32),(x+dx,y+.31,.98),.04,metal,8)
    for i in range(4):box(name+" seat",(x,y-.23+i*.14,.49),(1.78,.12,.065),wood)
    for i in range(3):box(name+" back",(x,y+.31,.68+i*.13),(1.78,.065,.105),wood)
def sky(cam):
    # Screen-aligned plane behind all geometry. Explicit UV gradient keeps
    # top of screen clean and preserves EP01 contrast.
    rotation=cam.rotation_euler.to_quaternion()
    forward=rotation@Vector((0,0,-1));right=rotation@Vector((1,0,0));up=rotation@Vector((0,1,0))
    center=cam.location+forward*145
    vs=[tuple(center+right*x+up*z) for x,z in [(-7,-11),(7,-11),(7,11),(-7,11)]]
    m=bpy.data.materials.new("Night sky gradient");m.use_nodes=True;nt=m.node_tree;n=nt.nodes;n.clear()
    uv=n.new("ShaderNodeTexCoord");sep=n.new("ShaderNodeSeparateXYZ");ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for j,(pos,h) in enumerate([(0.0,"101b24"),(.27,"233744"),(.40,"1c2b38"),(.57,"10171f"),(.75,"080b0e"),(1.0,"060606")]):
        e=ramp.color_ramp.elements[0] if j==0 else ramp.color_ramp.elements.new(pos);e.position=pos;e.color=(*color(h),1)
    ramp.color_ramp.interpolation="EASE"
    shader=n.new("ShaderNodeEmission");out=n.new("ShaderNodeOutputMaterial")
    nt.links.new(uv.outputs["UV"],sep.inputs["Vector"]);nt.links.new(sep.outputs["Y"],ramp.inputs[0]);nt.links.new(ramp.outputs[0],shader.inputs["Color"]);nt.links.new(shader.outputs[0],out.inputs["Surface"])
    o=mesh("Atmospheric night backdrop",vs,[(0,1,2,3)],m)
    layer=o.data.uv_layers.new(name="Sky UV")
    for i,uvco in enumerate([(0,0),(1,0),(1,1),(0,1)]):layer.data[i].uv=uvco
def building_layer(tag,y,n,rng,wall,roof,window_mats,h_range,w_range,lit_prob,accents=None):
    # Window meshes grouped by material to keep scene lightweight.
    batches=[([],[]) for _ in window_mats]
    x=-8.3
    for k in range(n):
        width=rng.uniform(*w_range);h=rng.uniform(*h_range);depth=rng.uniform(1.4,2.7);cx=x+width/2;cy=y+rng.uniform(-1.3,1.3)
        box(f"{tag} block {k:02d}",(cx,cy,h/2),(width,depth,h),wall)
        box(f"{tag} parapet {k:02d}",(cx,cy,h+.04),(width+.07,depth+.04,.08),roof)
        if rng.random()<.45:
            box(f"{tag} roof services {k:02d}",(cx+width*.12,cy,h+.26),(width*.34,depth*.43,.44),roof)
        if accents and rng.random()<.28:
            box(f"{tag} roofline {k:02d}",(cx,cy-depth/2-.025,h-.035),(width*.87,.035,.035),accents)
        cols=max(1,int(width/.39));rows=max(1,int(h/.47))
        for i in range(cols):
            for j in range(rows):
                if rng.random()>lit_prob:continue
                xx=cx-width/2+(i+.5)*width/cols;zz=.23+(j+.5)*(h-.47)/rows
                ww=min(.12,width/cols*.32);hh=.17 if tag!="Far" else .13
                yy=cy-depth/2-.012
                vs,fs=batches[rng.choices(range(len(window_mats)),weights=[5,3,2])[0]];idx=len(vs)
                vs.extend([(xx-ww/2,yy,zz-hh/2),(xx+ww/2,yy,zz-hh/2),(xx+ww/2,yy,zz+hh/2),(xx-ww/2,yy,zz+hh/2)]);fs.append((idx,idx+1,idx+2,idx+3))
        x+=width+rng.uniform(.06,.25)
        if x>8.6:break
    for i,(vs,fs) in enumerate(batches):
        if fs:mesh(tag+" window group "+str(i),vs,fs,window_mats[i])
def scene_for(key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rng=random.Random({"A":125,"B":126,"C":127}[key]);s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.use_preview_denoising=False
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.055
    s.cycles.sample_clamp_indirect=2.0
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.film_transparent=False
    s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
    s.world=bpy.data.worlds.new("Night environment");s.world.use_nodes=True
    s.world.node_tree.nodes.get("Background").inputs[0].default_value=(*color("536a82"),1)
    s.world.node_tree.nodes.get("Background").inputs[1].default_value=.55
    angle=math.radians(7.5);direction=Vector((0,math.cos(angle),-math.sin(angle)))
    target=Vector((0,0,6.1/math.cos(angle)))
    bpy.ops.object.camera_add(location=target-direction*30)
    cam=bpy.context.object;cam.name="EP02 portrait locked camera";cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=19.2;cam.data.clip_end=250;s.camera=cam
    bpy.context.view_layer.update()
    test=world_to_camera_view(s,cam,Vector((0,0,0)))
    # Fit exact EP01 ground horizon y=1570 to projection.
    target.z+=(test.y-(1-1570/H))*19.2/math.cos(angle)
    cam.location=target-direction*30;bpy.context.view_layer.update()
    sky(cam)
    ground=mat("Dark asphalt", "171e24",.035,.52 if key=="C" else .86)
    path=mat("Park paving", "2a3034",.045,.64)
    border=mat("Stone edging","3d4549",.025,.78)
    grass=mat("Shadowed lawn","142323",.055,.93)
    pole=mat("Powder-coated steel","3b4245",.13,.45,.25)
    warm=em("Warm lamp emissive","ffd9a0",2.2)
    wood=mat("Dark warm wood","43382a",.10,.8)
    leaves=[mat("Canopy "+str(i),c,.12,.95) for i,c in enumerate(["152b2c","1b3130","233938"])]
    trunk=mat("Tree bark","292c2b",.08,.92)
    box("Asphalt court",(0,17,-.075),(40,85,.15),ground)
    box("Park grass behind court",(0,10,.005),(35,15,.035),grass)
    box("Walkway behind fence",(0,5.6,.027),(28,1.75,.04),path)
    for y in [4.68,6.51]:box("Path curb",(0,y,.057),(28,.095,.09),border)
    # A soft actual area light establishes the cool architectural fill.
    light=bpy.data.lights.new("Cool city ambient",'AREA');light.energy=650;light.shape='DISK';light.size=22;light.color=(.49,.65,1.)
    o=bpy.data.objects.new("Cool city ambient",light);bpy.context.collection.objects.link(o);o.location=(0,-3,13);o.rotation_euler=(Vector((0,12,0))-o.location).to_track_quat('-Z','Y').to_euler()
    far=mat("Far blue grey facades","20303b",.27,.85)
    f_roof=mat("Far roof silhouettes","202e39",.40)
    near=mat("Near city facade","14232c",.16,.86)
    n_roof=mat("Near roof","14212b",.20)
    wins=[em("Window amber","9c7047",.85),em("Window pale blue","597283",.85),em("Window dim","344a56",.85)]
    skyline=em("Subtle roof edge","6c9aaf",.8)
    if key=="A":
        building_layer("Far",35,18,rng,far,f_roof,wins,(2.4,4.6),(.8,1.9),.29)
        building_layer("Mid",21,15,rng,near,n_roof,wins,(1.5,3.6),(1.0,2.1),.24)
        for i,x in enumerate([-4.0,3.75]):lamp("Front lamp "+str(i),x,3.8,3.25,warm,pole,92)
        for i,x in enumerate([-5.2,-1.9,1.9,5.5]):lamp("Distant lamp "+str(i),x,13.5,2.45,warm,pole,24)
        for i,x in enumerate([-5.2,5.2]):tree("Edge tree "+str(i),x,8.6,2.0,rng,trunk,leaves)
        bench("Quiet park bench",-2.6,7.2,pole,wood)
    elif key=="B":
        building_layer("Far",39,17,rng,far,f_roof,wins,(2.8,5.1),(.8,1.8),.10)
        for i,x in enumerate([-5.7,-3.9,-1.8,1.6,3.7,5.7]):tree("Distant tree "+str(i),x,16+rng.uniform(-1.5,1.5),rng.uniform(2.2,3.2),rng,trunk,leaves)
        for i,x in enumerate([-5.1,5.1]):tree("Framing tree "+str(i),x,7.8,3.7,rng,trunk,leaves)
        for i,x in enumerate([-3.5,3.5]):lamp("Park lantern "+str(i),x,3.5,3.0,warm,pole,110)
        bench("Center park bench",.0,6.9,pole,wood)
        for i,x in enumerate([-4.7,-3.8,3.7,4.7]):ico("Low shrub "+str(i),(x,6.9,.36),(.75,.5,.5),leaves[i%3])
    else:
        building_layer("Far",38,19,rng,far,f_roof,wins,(3.0,5.4),(.8,1.9),.29,skyline)
        building_layer("Mid",23,16,rng,near,n_roof,wins,(1.8,3.8),(1.0,2.05),.24,skyline)
        # Low receding promenade and restrained park details.
        box("Distant promenade",(0,13.2,.07),(22,1.9,.12),path)
        for y in [12.25,14.15]:box("Promenade curb",(0,y,.16),(22,.08,.12),border)
        for i,x in enumerate([-5.4,-2.9,0.,2.9,5.4]):lamp("Promenade light "+str(i),x,13.4,2.5,warm,pole,32)
        for i,x in enumerate([-4.2,3.9]):lamp("Foreground light "+str(i),x,3.8,3.45,warm,pole,112)
        for i,x in enumerate([-5.1,5.2]):tree("Edge tree "+str(i),x,8.1,2.55,rng,trunk,leaves)
        bench("Park bench",-2.3,7.5,pole,wood)
        for i,x in enumerate([-4.9,4.9]):ico("Planting "+str(i),(x,7,.35),(1,.55,.55),leaves[1])
    # Camera composition uses exact production overlay. Pack the PNG (not the font).
    # Render 3D scene + Alpha Over in Blender compositor, with no AI-generated textures.
    s.use_nodes=True;nt=s.node_tree;nt.nodes.clear()
    render=nt.nodes.new('CompositorNodeRLayers')
    image=bpy.data.images.load(str(OUT/"foreground.png"),check_existing=False);image.name="Original EP02 pose & UI / demo branding";image.pack()
    img=nt.nodes.new('CompositorNodeImage');img.image=image
    glare=nt.nodes.new('CompositorNodeGlare');glare.glare_type='FOG_GLOW';glare.quality='MEDIUM';glare.threshold=.7;glare.size=7
    # Image node provides straight RGB. Explicit RGB mix with PNG alpha
    # avoids the distro Alpha Over node's incorrect straight-alpha handling.
    image.alpha_mode='STRAIGHT'
    over=nt.nodes.new('CompositorNodeMixRGB');over.blend_type='MIX';over.use_alpha=False
    nt.links.new(render.outputs['Image'],glare.inputs[0]);nt.links.new(img.outputs['Alpha'],over.inputs[0])
    nt.links.new(glare.outputs[0],over.inputs[1]);nt.links.new(img.outputs[0],over.inputs[2])
    co=nt.nodes.new('CompositorNodeComposite');nt.links.new(over.outputs[0],co.inputs[0])
    render.location=(-620,120);glare.location=(-390,120);img.location=(-390,-120);over.location=(-100,120);co.location=(150,120)
    s.render.filepath=str(OUT/f"{key}_preview.png")
    # Open .blend in camera view; all scenery, materials, lights editable.
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=="VIEW_3D":a.spaces.active.region_3d.view_perspective='CAMERA'
    s["demo_variant"]={"A":"Urban Night","B":"Midnight Park","C":"Cinematic City"}[key]
    s["foreground_origin"]="STICKMAN_SERIES_MASTER_V2 / EP02 Evolution frame 1131"
    s["note"]="Blender-rendered 3D scene, composited with exact Skia foreground. Demo only."
    s.render.threads_mode='FIXED';s.render.threads=min(4,os.cpu_count() or 2)
    # Relative output path for portable .blend.
    s.render.filepath="//"+f"{key}_preview.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f"{key}_scene.blend"),compress=True)
    s.render.filepath=str(OUT/f"{key}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("DEMO_RENDER_DONE",key,flush=True)
    return {"variant":key,"blender":bpy.app.version_string,"engine":s.render.engine,"objects":len(s.objects),"lights":sum(o.type=="LIGHT" for o in s.objects),"camera":"ORTHO","resolution":[W,H],"frame":1131,"source_overlay":True,"image_sha256":hashlib.sha256((OUT/f"{key}_preview.png").read_bytes()).hexdigest()}
results=[]
for k in os.environ.get("PREVIEW_VARIANT","ABC"):
    results.append(scene_for(k))
(OUT/("blender_render_receipt_"+os.environ.get("PREVIEW_VARIANT","ABC")+".json")).write_text(json.dumps(results,indent=2))
print(json.dumps(results),flush=True)
