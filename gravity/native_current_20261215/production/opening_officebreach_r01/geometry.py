"""Source-specific native office world and concrete/shaft geometry.

This is new authored geometry for source1835..1884, not an earlier office audit.
All repeated furnishings are batched into a few meshes, with no raster inputs.
"""
import math,random
import bpy
from mathutils import Vector,Matrix
from native import rgba,mix
from support import keyed,ease,lerp,clamp

INK='24263F'

class Batch:
    def __init__(self):self.verts=[];self.faces=[];self.colors=[]
    def poly(self,p,color):
        if len(p)<3:return
        a=len(self.verts);self.verts.extend([tuple(x) for x in p]);self.faces.append(tuple(range(a,a+len(p))));self.colors.append(rgba(color))
    def rod(self,a,b,r,color=INK,n=6):
        a,b=Vector(a),Vector(b);v=b-a
        if v.length<1e-7:return
        z=v.normalized();u=z.cross(Vector((0,0,1)))
        if u.length<.01:u=z.cross(Vector((0,1,0)))
        u.normalize();w=z.cross(u)
        p=[a+r*(u*math.cos(i*math.tau/n)+w*math.sin(i*math.tau/n)) for i in range(n)]
        q=[x+v for x in p]
        for i in range(n):self.poly([p[i],p[(i+1)%n],q[(i+1)%n],q[i]],color)
        self.poly(p,color);self.poly(list(reversed(q)),color)
    def box(self,c,s,color,edge=.009,rot=None):
        x,y,z=c;dx,dy,dz=[v/2 for v in s]
        p=[Vector((a,b,d)) for d in [-dz,dz] for b in [-dy,dy] for a in [-dx,dx]]
        if rot:p=[rot@v for v in p]
        p=[v+Vector(c) for v in p]
        faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        for j,f in enumerate(faces):
            col=tuple(v*k if i<3 else v for i,v in enumerate(rgba(color)) for k in [(.68,1.07,.93,.79,.86,.73)[j]])
            self.poly([p[k] for k in f],col)
        if edge:
            for a,b in [(0,1),(1,3),(3,2),(2,0),(4,5),(5,7),(7,6),(6,4),(0,4),(1,5),(2,6),(3,7)]:self.rod(p[a],p[b],edge,INK)
    def mesh(self,collection,name,pigment=.07):
        me=bpy.data.meshes.new(name+'_mesh');me.from_pydata(self.verts,[],self.faces);me.update()
        ca=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER');values=[]
        for p,c in zip(me.polygons,self.colors):values.extend(c*len(p.loop_indices))
        ca.data.foreach_set('color',values)
        ma=bpy.data.materials.new(name+'_pigment');ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear();n=nt.nodes;l=nt.links
        attr=n.new('ShaderNodeVertexColor');attr.layer_name='Pigment';out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');base=attr.outputs['Color']
        if pigment:
            co=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5.5;noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.7;l.new(co.outputs['Object'],noise.inputs[0])
            ramp=n.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=1-pigment;ramp.inputs['To Max'].default_value=1+pigment*.3;l.new(noise.outputs['Fac'],ramp.inputs[0])
            mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;l.new(base,mul.inputs[1]);l.new(ramp.outputs[0],mul.inputs[2]);base=mul.outputs[0]
        l.new(base,em.inputs['Color']);l.new(em.outputs[0],out.inputs['Surface']);me.materials.append(ma)
        obj=bpy.data.objects.new(name,me);collection.objects.link(obj);obj['native_geometry']=True;obj['external_image_inputs']=0;return obj

def camera_world(camera,f,low=False):
    camera.data.type='PERSP';camera.data.sensor_fit='HORIZONTAL';camera.data.sensor_width=36;camera.data.lens=27.75 if not low else 23.5
    camera.data.clip_start=.02;camera.data.clip_end=600
    if not low:
        elev=math.radians(keyed(f,[(1835,2.3),(1842,2.3),(1851,9),(1862,14)]))
        yaw=math.radians(keyed(f,[(1835,-20),(1851,-20),(1862,-22)]))
        c=Vector((2.8,-3.1,2.4));direction=Vector((math.sin(yaw)*math.cos(elev),math.cos(yaw)*math.cos(elev),math.sin(elev)))
        camera.location=c;camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        camera.rotation_euler.rotate_axis('Z',math.radians(keyed(f,[(1835,0),(1843,0),(1851,-1.5),(1862,-5)])))
    else:
        elev=math.radians(keyed(f,[(1863,18),(1873,18),(1884,22.5)]));camera.location=(0,0,1.3)
        yaw=math.radians(-28)
        direction=Vector((math.sin(yaw)*math.cos(elev),math.cos(yaw)*math.cos(elev),math.sin(elev)));camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()

def window_sky(b,x=-5.2,length=65,bottom=1.6,top=5.1,colors=('536F77','9B9697')):
    rng=random.Random(655)
    for k in range(30):
        z=lerp(bottom,top,k/30);zz=lerp(bottom,top,(k+1)/30)
        b.poly([(x,-8,z),(x,length,z),(x,length,zz+.002),(x,-8,zz+.002)],mix(colors[0],colors[1],k/29))
    # Opaque authored cloud bands and native distant window points, all world anchored.
    for y in range(-2,64,12):
        p=[]
        for i in range(43):
            u=i/42;yy=y-5+u*14;z=2.3+.45*math.sin(u*math.pi)+.12*math.sin(u*math.pi*5)
            p.append((x+.006,yy,z))
        p.extend([(x+.006,y+9,2.1),(x+.006,y-5,2.1)]);b.poly(p,'3F5867')
    for i in range(1650):
        y=rng.uniform(-7,length);z=rng.uniform(bottom,bottom+.40);s=rng.uniform(.008,.024)
        b.poly([(x+.01,y-s,z-s),(x+.01,y+s,z-s),(x+.01,y+s,z+s),(x+.01,y-s,z+s)],rng.choice(['B6B7AA','A5A695','6B7B86','C7B997']))
    for j in range(18):
        y=j*3.4-5;h=rng.uniform(.20,.65);b.box((x+.06,y,bottom+h/2),(0.06,.38,h),'343547',.005)

def lamp(b,x,y,z=1.18):
    b.box((x,y,z+.025),(.42,.31,.05),'D1B884',.009)
    b.box((x,y,z+.48),(.052,.052,.90),'C9B885',.006)
    b.rod((x,y,z+.91),(x+.27,y,z+.91),.025,'8A7F6C')
    top=[(x+.20,y-.11,z+.95),(x+.34,y-.11,z+.95),(x+.34,y+.11,z+.95),(x+.20,y+.11,z+.95)]
    bot=[(x+.10,y-.26,z+.57),(x+.45,y-.26,z+.57),(x+.45,y+.26,z+.57),(x+.10,y+.26,z+.57)]
    for j in range(4):
        b.poly([top[j],top[(j+1)%4],bot[(j+1)%4],bot[j]],['C5B585','544950','9E8C69','746454'][j]);b.rod(top[j],bot[j],.007)
    for j in range(4):b.rod(bot[j],bot[(j+1)%4],.008)

def chair(b,x,y,angle=0):
    rot=Matrix.Rotation(angle,3,'Z')
    def q(p):return Vector((x,y,0))+rot@Vector(p)
    def box(p,s,col,edge=.009):b.box(q(p),s,col,edge,rot)
    box((0,0,.82),(.74,.74,.13),'263C45')
    box((0,.36,1.44),(.72,.12,1.18),'B29159')
    for xx in [-.43,.43]:
        box((xx,0,1.14),(.09,.94,.09),'CBB58A');box((xx,.24,.93),(.06,.06,.46),'B2956D')
    b.rod(q((0,0,.1)),q((0,0,.81)),.045,'49444F')
    for a in range(0,360,72):
        t=math.radians(a);end=(math.cos(t)*.48,math.sin(t)*.48,.1);b.rod(q((0,0,.15)),q(end),.028,'514C55')
        box((end[0],end[1],.07),(.12,.12,.10),'343544',.004)

def deep_office(collection,f):
    b=Batch();rng=random.Random(922)
    # Source has a warm checker floor and cool ceiling, receding past many cubicles.
    for yy in range(-6,66):
        for xx in range(-6,11):
            c='9E8C91' if (xx+yy)%2 else 'B39B7E'
            b.poly([(xx,yy,0),(xx+1,yy,0),(xx+1,yy+1,0),(xx,yy+1,0)],c)
    window_sky(b)
    for y in range(-6,66,2):
        b.box((-5,y,3.5),(.12,.11,3.2),'52536D',.007)
        b.box((-4.97,y+1,1.85),(.12,2,.12),'45465C',.008)
    for y in [8,24,40,56]:b.box((-4.3,y,2.55),(1,1,5.1),'343C5F',.015)
    b.box((2.5,65,2.55),(15,.2,5.1),'252E4F',.01)
    b.box((10,30,2.55),(.2,72,5.1),'444A65',.01)
    hole=f>=1848
    for ix in range(-8,15):
        xx=ix*.8
        for iy in range(-6,62):
            yy=iy*1.1
            if hole and .8<xx<3.3 and -.1<yy<2.5:continue
            col=rng.choice(['28335F','2A3661','2D3864','26315B'])
            b.poly([(xx,yy,5.1),(xx+.8,yy,5.1),(xx+.8,yy+1.1,5.1),(xx,yy+1.1,5.1)],col)
            b.rod((xx,yy,5.085),(xx+.8,yy,5.085),.008,'17223F')
            b.rod((xx,yy,5.085),(xx,yy+1.1,5.085),.008,'17223F')
            if ix in [-3,3,9] and iy%7==3:
                b.box((xx+.40,yy+.55,5.07),(.58,.70,.04),'929EB8' if iy<8 else 'DFE3DD',.008)
            if ix%7==1 and iy%9==1:
                for rr in [.24,.19,.14,.09]:
                    for p,q in [((xx+.4-rr,yy+.55-rr,5.075),(xx+.4+rr,yy+.55-rr,5.075)),((xx+.4+rr,yy+.55-rr,5.075),(xx+.4+rr,yy+.55+rr,5.075)),((xx+.4+rr,yy+.55+rr,5.075),(xx+.4-rr,yy+.55+rr,5.075)),((xx+.4-rr,yy+.55+rr,5.075),(xx+.4-rr,yy+.55-rr,5.075))]:b.rod(p,q,.007,'1C294E')
    # A single two-sided cubicle unit is repeated in depth; no per-object rebuild.
    for row in range(16):
        y=0 if row==0 else 6+(row-1)*4.1
        for side in [0,1]:
            xa,xb=(-5,1) if side==0 else (5.0,9.7);warm=side==0
            desk='D6C3C6' if warm else 'BBC4D9';wall='CCB59F' if warm else '7B89A7'
            first=warm and row==0
            table_y=y+(2.1 if first else 1.1);table_z=1.45 if first else 1.16;depth=5.8 if first else 3.8
            back=y+(5.05 if first else 3.05)
            b.box(((xa+xb)/2,table_y,table_z),(xb-xa,depth,.10),desk,.012)
            b.box(((xa+xb)/2,back,1.82 if first else 1.58),(xb-xa,.07,.74 if first else 1.04),wall,.012)
            for x in [xa+.08,xb-.08]:b.box((x,table_y,table_z/2),(.08,depth-.1,table_z),'737288' if warm else '344463',.009)
            b.box((xa+.55,y+2.95,1.78),(.24,.02,.28),'D5CBD1',.008)
            if row%2==0:b.box((xb-.6,y+2.95,1.75),(.18,.02,.22),'D7CCD0',.006)
            if row<10:lamp(b,.1 if first else xb-1.3,1.3 if first else y+2.5,table_z+.05)
            b.box((xb-.4,y+2.3,1.29),(.13,.13,.24),'6F7865',.006)
            chair(b,2.4 if first else xb+.45 if warm else xa-.60,y+.25,0 if warm else math.pi)
    if hole:
        # The void reveals the next storey, with exposed grid edges and a tilted tile.
        b.poly([(0.8,-.1,5.2),(3.3,-.1,5.2),(3.3,2.5,5.2),(.8,2.5,5.2)],'18233F')
        for x in [1.0,2.9]:b.rod((x,-.1,5.1),(x,2.5,5.1),.035,'6D7388')
        b.box((2.7,1.8,5.12),(.7,.9,.08),'8F97AD',.012,Matrix.Rotation(.5,3,'X'))
    return b.mesh(collection,'OFFICE_DEEP_AUTHORED_WORLD',.10)

def blue_room(collection,f):
    b=Batch();rng=random.Random(136)
    # New angle in an open window bay, with the hero's feet through its ceiling.
    for x in range(-11,12):
        for y in range(-1,19):
            b.poly([(x,y,0),(x+1,y,0),(x+1,y+1,0),(x,y+1,0)],'1C2D54' if (x+y)%2 else '263861')
            b.poly([(x,y,5),(x+1,y,5),(x+1,y+1,5),(x,y+1,5)],rng.choice(['29375D','2C3A63','31416B']))
            b.rod((x,y,4.99),(x+1,y,4.99),.009,'152344');b.rod((x,y,4.99),(x,y+1,4.99),.009,'152344')
    for x in [-6,-4,-2,0,2,4,6,8,10]:
        for k in range(25):
            z=k/25*5;b.poly([(x,12,z),(x+2,12,z),(x+2,12,z+.21),(x,12,z+.21)],mix('587177','354D62',k/24))
        b.box((x,11.95,2.5),(.13,.15,5),'344B76',.012)
    b.box((2,11.88,1.2),(18,.15,.13),'40577F',.01)
    window_sky(b,x=-6,length=12,bottom=.0,top=5,colors=('405B70','3A4F63'))
    for y in range(-2,14,2):
        b.box((-5.92,y,2.5),(.13,.14,5),'344B76',.010)
    b.box((-5.87,5,1.2),(.14,18,.14),'40577F',.010)
    b.box((-2.3,14,2.5),(3.2,8,5),'344367',.012)
    b.box((-3.95,12.4,2.5),(.14,4,3.1),'405174',.01)
    for i in range(780):
        x=rng.uniform(-6,10);z=rng.uniform(.4,1.05);s=.014
        b.poly([(x,11.8,z),(x+s,11.8,z),(x+s,11.8,z+s),(x,11.8,z+s)],rng.choice(['A1A99D','B5AB91','768A92']))
    # Broken opening exactly around the world point used to project the feet.
    b.poly([(-3.98,6.5,4.975),(-3.30,6.5,4.975),(-3.30,7.2,4.975),(-3.98,7.2,4.975)],'17223E')
    return b.mesh(collection,'OFFICE_BLUE_WINDOW_BAY',.08)

def shaft_world(collection,f,low=False):
    b=Batch()
    if low:
        t=clamp((f-1876)/8);base=Vector((-3.63,6.83,lerp(-6,1.4,t)));tip=base+Vector((0,.15,8.5));radius=.32
    else:
        z=keyed(f,[(1847,-3),(1851,2.25),(1862,2.4)]);base=Vector((.6,2.3,z));tip=base+Vector((2.6,0,6.9));radius=.28
    axis=(tip-base).normalized();rot=axis.to_track_quat('Z','Y').to_matrix();length=(tip-base).length
    b.box((base+tip)/2,(radius*2,radius*1.5,length),'6E6D7F',.018,rot)
    for x in [-.18,0,.18]:
        off=rot@Vector((x,0,0));b.rod(base+off,tip+off,.012,'9690A0')
    b.box(base-rot@Vector((0,0,.65)),(1.8,1.5,1.8),'555166',.025,rot)
    for j in range(6):
        off=rot@Vector((-.7+j*.27,.7,-.3));end=base+off+rot@Vector((.2,.25,-1.4))
        b.rod(base+off,end,.025,'2B2C46')
    return b.mesh(collection,'OFFICE_RISING_NATIVE_SHAFT',.13)
