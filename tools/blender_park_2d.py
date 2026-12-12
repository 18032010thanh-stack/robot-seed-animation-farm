"""Flat layered park illustration in Blender, no volumetric models or AI images.
All scenery is made from screen-aligned 2D mesh paths and emission shaders.
The approved EP02 overlay is packed in the .blend and composited in Blender.
"""
import bpy, math, random, json, hashlib
from pathlib import Path
OUT=Path("out/blender_demo").resolve();OUT.mkdir(parents=True,exist_ok=True)
W,H=1080,1920
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.cycles.use_preview_denoising=False
s.cycles.max_bounces=8
s.cycles.transparent_max_bounces=16
s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=0
s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
s.render.threads_mode='FIXED';s.render.threads=4
bpy.ops.object.camera_add(location=(0,0,30))
cam=bpy.context.object;cam.name='Orthographic 2D portrait camera';cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=19.2;s.camera=cam
s.world=bpy.data.worlds.new('Black outside frame');s.world.color=(0,0,0)
def rgb(h):
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
cache={}
def flat(h):
    if h in cache:return cache[h]
    m=bpy.data.materials.new('Flat fill #'+h);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
    e=n.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*rgb(h),1)
    o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs['Surface']);cache[h]=m
    return m
def group(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
skycol=group('01 - Atmospheric flat gradient')
farcol=group('02 - Distant tree silhouettes')
midcol=group('03 - Park woodland and foliage')
pathcol=group('04 - Footpath and park furniture')
lampcol=group('05 - Warm flat lamp glows')
floorcol=group('06 - Foreground court')
seq=0
def poly(name,pts,m,col,z=None,uv=None):
    global seq
    seq+=1
    zz=(seq*.002 if z is None else z)
    d=bpy.data.meshes.new(name);d.from_pydata([((x-540)*.01,(960-y)*.01,zz) for x,y in pts],[],[tuple(range(len(pts)))]);d.update()
    o=bpy.data.objects.new(name,d);col.objects.link(o);d.materials.append(flat(m) if isinstance(m,str) else m)
    if uv:
        u=d.uv_layers.new(name='Illustration UV')
        for i,k in enumerate(uv):u.data[i].uv=k
    return o
def rect(n,x,y,w,h,m,c,z=None,uv=False):
    return poly(n,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],m,c,z,[(0,1),(1,1),(1,0),(0,0)] if uv else None)
def ellipse(n,x,y,rx,ry,m,c,z=None,num=40):
    return poly(n,[(x+rx*math.cos(i*math.tau/num),y+ry*math.sin(i*math.tau/num)) for i in range(num)],m,c,z)
def smoothshape(points,steps=8):
    # Closed Catmull-Rom curves are tessellated as genuine planar vector fills.
    a=[];N=len(points)
    for i in range(N):
        p0,p1,p2,p3=[points[j%N] for j in (i-1,i,i+1,i+2)]
        for k in range(steps):
            t=k/steps;t2=t*t;t3=t2*t
            a.append(tuple(.5*((2*p1[d])+(-p0[d]+p2[d])*t+(2*p0[d]-5*p1[d]+4*p2[d]-p3[d])*t2+(-p0[d]+3*p1[d]-3*p2[d]+p3[d])*t3) for d in (0,1)))
    return a
def contour(n,pts,m,c):
    return poly(n,smoothshape(pts),m,c)
def stroke(n,pts,width,m,c):
    for i,((x,y),(u,v)) in enumerate(zip(pts,pts[1:])):
        dx,dy=u-x,v-y;l=math.hypot(dx,dy)
        if l==0:continue
        a,b=-dy/l*width/2,dx/l*width/2
        poly(n+' segment '+str(i),[(x+a,y+b),(u+a,v+b),(u-a,v-b),(x-a,y-b)],m,c)
    for x,y in pts:ellipse(n+' cap',x,y,width/2,width/2,m,c,num=18)
def gradient(n,stops):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;n.clear()
    uv=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB')
    r.color_ramp.elements.remove(r.color_ramp.elements[1])
    for i,(p,h) in enumerate(stops):
        a=r.color_ramp.elements[0] if i==0 else r.color_ramp.elements.new(p);a.position=p;a.color=(*rgb(h),1)
    r.color_ramp.interpolation='EASE'
    e=n.new('ShaderNodeEmission');o=n.new('ShaderNodeOutputMaterial')
    nt.links.new(uv.outputs['UV'],sep.inputs[0]);nt.links.new(sep.outputs['Y'],r.inputs[0]);nt.links.new(r.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],o.inputs[0])
    return m
def transparent_fill(name,h,opacity):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;n.clear()
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb(h),1)
    t=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=opacity
    out=n.new('ShaderNodeOutputMaterial');nt.links.new(t.outputs[0],mx.inputs[1]);nt.links.new(e.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0]);return m
def halo(name,x,y,rx,ry,h,opacity,col):
    # Radial opacity gives a painted 2D light halo, not volumetric light.
    m=bpy.data.materials.new(name+' material');m.use_nodes=True;nt=m.node_tree;n=nt.nodes;n.clear()
    uv=n.new('ShaderNodeTexCoord');d=n.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.inputs[1].default_value=(.5,.5,0)
    r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=0;r.color_ramp.elements[0].color=(opacity,opacity,opacity,1);r.color_ramp.elements[1].position=.5;r.color_ramp.elements[1].color=(0,0,0,1);r.color_ramp.interpolation='EASE'
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb(h),1);t=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');o=n.new('ShaderNodeOutputMaterial')
    nt.links.new(uv.outputs['UV'],d.inputs[0]);nt.links.new(d.outputs['Value'],r.inputs[0]);nt.links.new(r.outputs[0],mx.inputs[0]);nt.links.new(t.outputs[0],mx.inputs[1]);nt.links.new(e.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0])
    rect(name,x-rx,y-ry,2*rx,2*ry,m,col,uv=True)
# Clean empty top for existing type. Only the lower scene carries detail.
rect('Night gradient',-2,-2,1084,1924,gradient('Cool dusk gradient',[(0,'070909'),(.18,'101816'),(.32,'182522'),(.43,'152020'),(.55,'101617'),(.68,'080b0c'),(.82,'060707'),(1,'060606')]),skycol,uv=True)
halo('Distant atmospheric green-grey haze',540,1170,730,430,'263a34',.22,skycol)
# Distant flat silhouettes: subtle irregular horizon and tree crowns.
rng=random.Random(513)
for k in range(12):
    x=-80+k*112+rng.uniform(-24,24);base=1370+rng.uniform(-12,15);top=1060+rng.uniform(-50,125);rx=rng.uniform(66,106)
    contour('Far canopy '+str(k),[(x-rx,base-84),(x-rx*1.05,top+78),(x-rx*.72,top+24),(x-rx*.25,top+7),(x+rx*.2,top),(x+rx*.72,top+38),(x+rx,top+96),(x+rx*.87,base-55),(x+rx*.2,base-25)],'141f1e' if k%3==0 else '111c1b',farcol)
    poly('Distant trunk '+str(k),[(x-9,base),(x-6,top+98),(x+5,top+95),(x+12,base)],'111918',farcol)
contour('Distant hedge band',[(-45,1440),(-45,1340),(60,1310),(140,1327),(205,1309),(320,1334),(410,1317),(520,1334),(610,1307),(720,1328),(840,1310),(950,1327),(1120,1308),(1120,1450)],'14231f',farcol)
# The side trees use broad silhouette contours instead of polygonal 3D spheres.
def tree(n,x,base,height,width,palette):
    top=base-height;rx=width/2
    trunk,body,highlight,shadow=palette
    poly(n+' trunk',[(x-20,base),(x-9,base-height*.52),(x-6,top+height*.25),(x+8,top+height*.23),(x+13,base-height*.48),(x+22,base)],trunk,midcol)
    stroke(n+' left fork',[(x,base-height*.37),(x-31,base-height*.56),(x-rx*.50,top+height*.30)],10,trunk,midcol)
    stroke(n+' right fork',[(x+3,base-height*.46),(x+35,base-height*.58),(x+rx*.49,top+height*.32)],8,trunk,midcol)
    pts=[(x-rx*.90,top+height*.50),(x-rx,top+height*.32),(x-rx*.78,top+height*.18),(x-rx*.50,top+height*.10),(x-rx*.23,top+height*.015),(x+rx*.12,top),(x+rx*.32,top+height*.08),(x+rx*.60,top+height*.10),(x+rx*.87,top+height*.23),(x+rx,top+height*.39),(x+rx*.79,top+height*.53),(x+rx*.43,top+height*.58),(x+rx*.10,top+height*.54),(x-rx*.22,top+height*.61),(x-rx*.62,top+height*.57)]
    contour(n+' canopy silhouette',pts,body,midcol)
    contour(n+' upper canopy flat tone',[(x-rx*.82,top+height*.27),(x-rx*.57,top+height*.12),(x-rx*.23,top+height*.018),(x+rx*.10,top+.02*height),(x+rx*.37,top+height*.12),(x+rx*.63,top+height*.14),(x+rx*.77,top+height*.25),(x+rx*.38,top+height*.23),(x+rx*.08,top+height*.27),(x-rx*.21,top+height*.24),(x-rx*.52,top+height*.31)],highlight,midcol)
    contour(n+' lower flat shadow',[(x-rx*.81,top+height*.45),(x-rx*.36,top+height*.49),(x,top+height*.46),(x+rx*.38,top+height*.50),(x+rx*.78,top+height*.47),(x+rx*.48,top+height*.56),(x+rx*.1,top+height*.53),(x-rx*.22,top+height*.59),(x-rx*.60,top+height*.56)],shadow,midcol)
    poly(n+' trunk narrow edge',[(x-20,base),(x-9,base-height*.44),(x-5,base-height*.39),(x-11,base)],'29302a',midcol)
# The center stays open; silhouette framing concentrated at the margins.
tree('Middle left tree',310,1425,345,245,('222b25','1b2b25','21332b','16241f'))
tree('Middle right tree',790,1420,315,235,('212b25','192923','203129','15221e'))
tree('Left framing tree',5,1450,510,350,('282e26','1c2d25','263a2f','16241d'))
tree('Right framing tree',1080,1452,488,330,('282e26','1c2e26','273b30','17251f'))
# Layered low shrubs, not a wall of objects.
def shrub(n,x,y,w,h,base,top):
    contour(n,[(x-w/2,y),(x-w/2,y-h*.46),(x-w*.32,y-h*.83),(x-w*.12,y-h*.66),(x+w*.07,y-h),(x+w*.28,y-h*.72),(x+w*.48,y-h*.42),(x+w/2,y)],base,midcol)
    contour(n+' upper tone',[(x-w*.45,y-h*.43),(x-w*.32,y-h*.78),(x-w*.12,y-h*.64),(x+w*.08,y-h*.96),(x+w*.27,y-h*.69),(x+w*.42,y-h*.40),(x+w*.07,y-h*.61),(x-w*.19,y-h*.39)],top,midcol)
for k,(x,y,w,h) in enumerate([(-20,1430,160,92),(100,1427,175,85),(292,1432,150,59),(395,1435,120,48),(720,1434,150,50),(840,1430,164,72),(1000,1430,190,92),(1110,1435,160,90)]):
    shrub('Near shrub '+str(k),x,y,w,h,'1b2b23','23362b')
# Flat path strip. A low bench and bin remain visually subordinate behind fence.
rect('Lawn strip',-2,1428,1084,145,'15221c',pathcol)
rect('Park walkway',-2,1474,1084,71,'232a28',pathcol)
rect('Path upper edging',-2,1474,1084,3,'333c34',pathcol)
rect('Path lower edging',-2,1543,1084,3,'394039',pathcol)
for x in range(20,1080,160):stroke('Paving seam',[(x,1505),(x-13,1542)],1,'29332e',pathcol)
# Bench (front-on 2D vector), centered with breathing room, behind fence.
ellipse('Bench contact shadow',540,1505,127,10,'151d19',pathcol)
for x in (444,636):
    rect('Bench leg',x,1434,9,68,'353b32',pathcol)
    rect('Bench back support',x,1395,7,49,'353b32',pathcol)
for j in range(3):
    rect('Bench back slat',427,1394+j*11,226,8,'464238',pathcol)
    rect('Bench slat thin highlight',427,1394+j*11,226,1,'565044',pathcol)
rect('Bench seat',419,1434,242,12,'514b3d',pathcol)
rect('Bench underside',424,1446,232,4,'2b2c25',pathcol)
# A small park bin on one side of the path, not next to character's body.
ellipse('Bin ground shadow',716,1518,27,5,'151d19',pathcol)
poly('Park bin',[(697,1464),(735,1464),(730,1516),(702,1516)],'252f29',pathcol)
rect('Bin lid',694,1459,44,6,'353e36',pathcol)
for x in (706,715,724):rect('Bin slat',x,1471,2,37,'343d34',pathcol)
# Main lamps echo the original L-shaped stylized fixture, warm painted illumination.
def lamp(n,x,y,base,scale,near=True):
    hh=scale
    # Small flat radial glows and cones. No volumetrics or real cast shadows.
    halo(n+' atmospheric halo',x+36*hh,y+23*hh,160*hh,150*hh,'a57439',.12 if near else .08,lampcol)
    poly(n+' light cone',[(x+25*hh,y+13*hh),(x+49*hh,y+13*hh),(x+116*hh,base),(x-51*hh,base)],transparent_fill(n+' soft beam','ae824b',.052 if near else .036),lampcol)
    ellipse(n+' pool on path',x+25*hh,base-8,94*hh,14*hh,transparent_fill(n+' pool','b58e56',.09),lampcol)
    stroke(n+' post',[(x,base),(x,y+21*hh),(x+3*hh,y+8*hh),(x+14*hh,y),(x+47*hh,y)],10*hh,'3b3e32',lampcol)
    stroke(n+' narrow highlight',[(x+3*hh,base-2),(x+3*hh,y+23*hh),(x+8*hh,y+9*hh),(x+18*hh,y+3*hh),(x+41*hh,y+3*hh)],2*hh,'55503d',lampcol)
    rect(n+' housing',x+26*hh,y-4*hh,30*hh,14*hh,'424235',lampcol)
    rect(n+' luminous strip',x+30*hh,y+8*hh,20*hh,5*hh,'dac397',lampcol)
    halo(n+' glow',x+40*hh,y+10*hh,46*hh,40*hh,'d7b780',.22 if near else .13,lampcol)
lamp('Distant path lamp',395,1240,1445,.48,False)
lamp('Distant right path lamp',667,1257,1445,.43,False)
lamp('Left park lamp',150,1050,1570,1.,True)
lamp('Right park lamp',925,1050,1570,1.,True)
# Foreground: 2D floor gradient, soft edging and sparse flat surface accents.
rect('Court floor',-2,1572,1084,350,gradient('Floor dark fade',[(0,'070808'),(.34,'0e1311'),(.78,'1a211d'),(1,'222923')]),floorcol,uv=True)
rect('Court rear edge',0,1571,1080,3,'373c32',floorcol)
halo('Left pavement warm light',174,1590,190,95,'796441',.11,floorcol)
halo('Right pavement warm light',948,1590,175,90,'796441',.10,floorcol)
for x in (120,465,800):stroke('Subtle pavement seam',[(x,1690),(x+100,1690)],1.1,'1b211d',floorcol)
# Render original exact foreground over the 2D vector scene, sRGB-like blend.
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear()
r=nt.nodes.new('CompositorNodeRLayers')
im=bpy.data.images.load(str(OUT/'foreground.png'),check_existing=False);im.name='Exact EP02 frame 1131 and demo branding';im.alpha_mode='STRAIGHT';im.pack()
i=nt.nodes.new('CompositorNodeImage');i.image=im
# Match the original rasterizer's dark-background alpha semantics rather than
# expanding the glow by mixing the two images in linear light.
g0=nt.nodes.new('CompositorNodeGamma');g0.inputs[1].default_value=1/2.2
g1=nt.nodes.new('CompositorNodeGamma');g1.inputs[1].default_value=1/2.2
mix=nt.nodes.new('CompositorNodeMixRGB');mix.blend_type='MIX';mix.use_alpha=False
g2=nt.nodes.new('CompositorNodeGamma');g2.inputs[1].default_value=2.2
co=nt.nodes.new('CompositorNodeComposite')
nt.links.new(r.outputs['Image'],g0.inputs[0]);nt.links.new(i.outputs['Image'],g1.inputs[0])
nt.links.new(i.outputs['Alpha'],mix.inputs[0]);nt.links.new(g0.outputs[0],mix.inputs[1]);nt.links.new(g1.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],g2.inputs[0]);nt.links.new(g2.outputs[0],co.inputs[0])
for node,loc in [(r,(-640,120)),(i,(-640,-120)),(g0,(-400,120)),(g1,(-400,-120)),(mix,(-160,120)),(g2,(70,120)),(co,(280,120))]:node.location=loc
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
s['design']='Midnight Park 2D - flat vector layers, no volumetric geometry'
s['foreground']='EP02 Evolution frame 1131, original Skia rig and UI'
s['brand']='WILLFORGE - demo only'
s.render.filepath='//PARK_2D_PREVIEW.png'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'PARK_2D_SCENE.blend'),compress=True)
s.render.filepath=str(OUT/'PARK_2D_PREVIEW.png')
bpy.ops.render.render(write_still=True)
p=OUT/'PARK_2D_PREVIEW.png'
report={'blender':bpy.app.version_string,'engine':s.render.engine,'resolution':[W,H],'objects':len(s.objects),'mesh_objects':sum(o.type=='MESH' for o in s.objects),'physical_lights':sum(o.type=='LIGHT' for o in s.objects),'all_meshes_planar':all(max(v.co.z for v in o.data.vertices)-min(v.co.z for v in o.data.vertices)<1e-6 for o in s.objects if o.type=='MESH'),'camera':'orthographic','foreground_frame':1131,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
assert report['all_meshes_planar'] and report['physical_lights']==0
(OUT/'park_2d_receipt.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report),flush=True)
