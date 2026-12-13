"""Physical stages, meters. Blender 4.3. Camera optics use vertical film gate."""
import bpy,math,random,os,time
from math import sin,cos,pi,radians as rad
from mathutils import Vector
from functools import lru_cache
from bpy_extras.object_utils import world_to_camera_view
D=bpy.data
O=bpy.ops
def lin(c):
    if type(c)!=str:return c
    return tuple((int(c[j:j+2],16)/255)**2.2 for j in (0,2,4))+(1,)
def start(samp=5,h=1920):
    global S,C
    O.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    S.render.engine='CYCLES'
    S.cycles.samples=samp
    S.cycles.use_denoising=True
    S.cycles.max_bounces=5
    S.cycles.diffuse_bounces=2
    S.cycles.glossy_bounces=3
    S.cycles.use_adaptive_sampling=False
    S.cycles.sample_clamp_indirect=5
    S.render.resolution_percentage=100
    S.render.resolution_x=int(h*9/16)
    S.render.resolution_y=h
    S.render.fps=24
    S.render.image_settings.file_format='PNG'
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.world=D.worlds.new('Ambient')
    S.world.use_nodes=True
    C=D.objects.new('Camera',D.cameras.new('Super 35 portrait'))
    S.collection.objects.link(C)
    C.data.sensor_fit='VERTICAL'
    C.data.sensor_height=36
    C.data.clip_start=.035
    S.camera=C
    random.seed(42)
    mat.cache_clear()
def world(col='b3d4f9',power=.45):
    n=S.world.node_tree.nodes.get('Background')
    n.inputs[0].default_value=lin(col)
    n.inputs[1].default_value=power
def look(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(p,t,lens=24,focus=None):
    C.location=p
    look(C,t);C.data.lens=lens
    C.data.dof.use_dof=bool(focus)
    if focus:C.data.dof.focus_distance=focus[0];C.data.dof.aperture_fstop=focus[1]
    bpy.context.view_layer.update()
def project(p):
    q=world_to_camera_view(S,C,Vector(p))
    return [q.x*540,(1-q.y)*960,q.z]
@lru_cache(None)
def mat(c,rough=.5,metal=0,noise=0,glow=0):
    m=D.materials.new(str(c)+(' | lit' if glow else ''))
    m.use_nodes=True
    n=m.node_tree.nodes;wire=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=lin(c)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if glow:
        bs.inputs['Emission Color'].default_value=lin(c)
        bs.inputs['Emission Strength'].default_value=glow
    if noise:
        a=n.new('ShaderNodeTexNoise');a.location=(-620,180)
        a.inputs['Scale'].default_value=noise
        a.inputs['Detail'].default_value=5
        co=n.new('ShaderNodeTexCoord');co.location=(-900,190)
        wire(co.outputs['Object'],a.inputs[0])
        r=n.new('ShaderNodeValToRGB');r.location=(-315,260)
        for e,b,f in zip(r.color_ramp.elements,(.28,.72),(.48,1.22)):
            e.position=b;e.color=tuple(v*f for v in lin(c)[:3])+(1,)
        wire(a.outputs[0],r.inputs[0]);wire(r.outputs[0],bs.inputs[0])
        b=n.new('ShaderNodeBump');b.location=(-230,-180)
        b.inputs['Strength'].default_value=.28;b.inputs['Distance'].default_value=.05/noise
        wire(a.outputs[0],b.inputs['Height']);wire(b.outputs[0],bs.inputs['Normal'])
    return m
def mesh(name,vs,fs,c=None):
    me=D.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    o=D.objects.new(name,me);S.collection.objects.link(o)
    if c!=None: me.materials.append(mat(c) if type(c)==str else c)
    return o
def finish(o,p,r,b):
    o.location=p
    if r:o.rotation_euler=r
    if b:
        m=o.modifiers.new('Machined edge','BEVEL');m.width=b;m.segments=3;m.harden_normals=True
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o
def box(p,d,c,b=0,r=None,name='Panel'):
    x,y,z=(v/2 for v in d)
    vs=[(a*x,i*y,j*z) for j in (-1,1) for a,i in ((-1,-1),(1,-1),(1,1),(-1,1))]
    fs=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    return finish(mesh(name,vs,fs,c),p,r,b)
def cyl(p,ra,h,c,r=None,b=0,n=24,rb=None,name='Round'):
    vs=[(a*cos(i*2*pi/n),a*sin(i*2*pi/n),z) for a,z in ((ra,-h/2),(ra if rb==None else rb,h/2)) for i in range(n)]
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    ob=finish(mesh(name,vs,fs,c),p,r,b)
    for f in list(ob.data.polygons)[2:]:f.use_smooth=True
    return ob
def rod(a,b,d,c,n=12,rb=None):
    v=Vector(b)-Vector(a)
    return cyl((Vector(b)+Vector(a))*.5,d,v.length,c,v.to_track_quat('Z','Y').to_euler(),0,n,rb)
def light(p,t,power,size,col='fffff4',w=0):
    l=D.lights.new('Softbox','AREA')
    o=D.objects.new('Softbox',l);S.collection.objects.link(o);o.location=p;look(o,t)
    l.energy=power;l.color=lin(col)[:3];l.size=size
    if w:l.shape='RECTANGLE';l.size_y=w
    return o
def sunny():
    world('dce7fa',1.25)
    l=D.lights.new('Afternoon','SUN');l.energy=4.6;l.angle=.09;l.color=lin('fff0d6')[:3]
    o=D.objects.new('Afternoon',l);S.collection.objects.link(o);o.location=(-5,-4,8);look(o,(0,0,0))
    tree=S.world.node_tree;ns=tree.nodes
    a=ns.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=6
    r=ns.new('ShaderNodeValToRGB')
    for e,x,c in zip(r.color_ramp.elements,[.48,.69],['7ba9ee','ffffff']):e.position=x;e.color=lin(c)
    tree.links.new(ns.new('ShaderNodeTexCoord').outputs['Normal'],a.inputs[0]);tree.links.new(a.outputs[0],r.inputs[0])
    tree.links.new(r.outputs[0],ns['Background'].inputs[0]);ns['Background'].inputs[1].default_value=1.55
U=random.uniform
def tree(x,y,h=7,fine=False):
    bark=mat('615246',.82,0,3)
    a=Vector((x,y,0));o=a+Vector((.18,0,.43*h))
    rod(a,o,h*.042,bark,12,h*.028)
    vs=[];fs=[]
    for j in range(13):
        t=j*2.4
        p=o+Vector((cos(t)*U(.1,.34),sin(t)*U(.1,.34),U(.15,.47)))*h
        rod(o,p,h*.017,bark,7,.018)
        for k in range(7):
            b=p+Vector((U(-1,1),U(-1,1),U(-.65,.9)))*h*.115
            rod(p,b,.036,bark,5,.012)
            for i in range(188 if fine else 105):
                l=b+Vector((U(-1,1),U(-1,1),U(-1,1)))*h*.105
                d=Vector((U(-1,1),U(-1,1),U(-1,1)))*h*.023
                e=Vector((U(-1,1),U(-1,1),U(-1,1)))*h*.019
                if fine:d*=.73;e*=.367
                m=len(vs);vs.extend([l-d,l+e,l+d,l-e]);fs.append((m,m+1,m+2,m+3))
    ob=mesh('Leaf canopy',vs,fs)
    for c in ['4f7521','647d25','304d18','8b9c31','335c20']:ob.data.materials.append(mat(c,.84))
    for f in ob.data.polygons:f.material_index=random.randrange(5)
def park():
    sunny()
    box((0,9,-.1),(90,74,.19),mat('688538',.82,0,1.7))
    for i in range(-6,8):box((0,2.3*i,.002),(2.12,2.29,.04),mat('b9afa3',.77,0,3),.009)
    box((0,10,0),(85,5,.04),'525865')
    for p in [(-2,3,6),(2.5,5,7),(5,4,6),(-6,6,6),(0,15,8),(-5,13,5),(4,12,6)]:tree(*p)
    for x in range(-18,19,6):
        box((x,20,2),(5.8,5,4),'bead95')
        for j in (-1.6,0,1.6):box((x+j,17.45,2),(1,.2,1.65),'364450')
    cam((.3,-2,1.5),(.12,4,1.75),32)
def shutter():
    sunny()
    box((-4,3,-.12),(24,70,.22),mat('999591',.9,0,3))
    box((-5,3,-.02),(6,70,.022),mat('3b4046',.8,0,6))
    for i in range(-2,9):
        box((-1.975,3*i,.02),(.14,2.98,.12),'c8beb3',.018)
        box((-5,3*i,0),(.09,1.6,.008),'fffedc')
    for i in range(5):tree(-9,5*i,6)
    concrete=mat('bebcba',.68,0,2)
    box((3,5,2.8),(5,14,5.6),mat('666870',.69,0,3))
    for y in (0,5.7,11.8):
        box((.34,y,2.8),(.38,.39,5.6),concrete,.01)
    box((.36,2.82,2.43),(.23,5.22,4.86),mat('33343c',.47,.33,4),.025)
    for i in range(54):box((.231,2.82,.05+i*.09),(.019,5.2,.083),mat('494953',.41,.32,5),.005)
    for y in [-1.51,-.28]:box((.32,y,1.32),(.45,.09,2.64),'131620',.01)
    box((.37,-.895,1.3),(.25,1.19,2.6),mat('171920',.29,.49))
    for z in [1.04,1.16]:rod((.24,-.46,z),(.16,-.46,z),.044,mat('aaaab1',.36,.8))
    box((.34,4,5.6),(.81,16,.32),'282a32')
    cam((-1.02,-2.32,1.38),(-.35,0,1.49),21)
def save(key):
    os.makedirs('export',exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('export/'+key+'.blend'),compress=True)
def shoot(key):
    print('CYCLES',key,flush=True)
    os.makedirs('export',exist_ok=True)
    S.render.filepath=os.path.abspath('export/'+key+'.png')
    O.render.render(write_still=True)
if __name__=='__main__':
    for k in ('park','shutter'):
        start(6);globals()[k]();save(k);shoot(k)
