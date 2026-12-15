"""Source-observed native chamber architecture for entry and reverse views.

The palette, floor-ring family and procedural pigment continue origin_drop_r01.
The room is a physical native mesh world, including a real circular opening,
open vault leaf, side window, observation window, pipes and wall monitor.
"""
import math,random
import bpy
from mathutils import Vector,Matrix
from native import mix,rgba
from support import keyed,lerp,ease,clamp
from geometry import Batch

INK='25243A';CX=430;CZ=152;R=152

def clip_half(poly,a,b,inside=True):
    if not poly:return []
    def side(p):return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    out=[];q=poly[-1];dq=side(q);iq=dq>=-1e-7 if inside else dq<=1e-7
    for p in poly:
        dp=side(p);ip=dp>=-1e-7 if inside else dp<=1e-7
        if ip!=iq:
            t=dq/(dq-dp);out.append((q[0]+(p[0]-q[0])*t,q[1]+(p[1]-q[1])*t))
        if ip:out.append(p)
        q,dq,iq=p,dp,ip
    return out

HOLE=[(CX+R*math.cos(i*math.tau/96),CZ+R*math.sin(i*math.tau/96)) for i in range(96)]

def subtract_hole(poly):
    current=poly;out=[]
    for a,b in zip(HOLE,HOLE[1:]+HOLE[:1]):
        piece=clip_half(current,a,b,False)
        if len(piece)>2:out.append(piece)
        current=clip_half(current,a,b,True)
        if not current:break
    return out

def wall_color(x,z,view='front'):
    if view=='front':
        v=math.exp(-((x-880)/390)**2-((z-160)/230)**2)
        return mix('2D334F','82706E',v*.85)
    v=math.exp(-((x-240)/250)**2-((z-150)/210)**2)
    return mix('29314D','877363',v*.9)

def wall(b,y,view='front'):
    rng=random.Random(2655 if view=='front' else 2738)
    xmin,xmax=-100,1100 if view=='front' else 850;zmax=650
    def poly(p,c,offset=0):
        pieces=subtract_hole(p) if view=='front' else[p]
        for q in pieces:b.poly([(x,y+offset,z) for x,z in q],c)
    for x in range(-100,1200,100):
        for z in range(0,700,100):
            xx=min(x+100,xmax);zz=min(z+100,zmax)
            if xx<=x or zz<=z:continue
            poly([(x,z),(xx,z),(xx,zz),(x,zz)],wall_color((x+xx)/2,(z+zz)/2,view))
    # Native pigment flecks retain irregular islands rather than a tiled raster.
    for i in range(430):
        x=rng.uniform(xmin,xmax);z=rng.uniform(2,zmax);r=rng.uniform(3,18);n=rng.randrange(5,10)
        p=[(x+math.cos(j*math.tau/n)*r*rng.uniform(.55,1.1),z+math.sin(j*math.tau/n)*r*rng.uniform(.6,1.2)) for j in range(n)]
        col=mix(wall_color(x,z,view),rng.choice(['282F49','4D4B63','88736B','686074']),rng.uniform(.12,.50))
        poly(p,col,-.08 if view=='front' else .08)
    for x in range(-100,1201,100):
        if x>xmax:continue
        spans=[(0,zmax)]
        if view=='front' and abs(x-CX)<R:
            h=math.sqrt(R*R-(x-CX)**2);spans=[(0,max(0,CZ-h)),(CZ+h,zmax)]
        for za,zb in spans:
            if zb>za:b.rod((x,y-.11,za),(x,y-.11,zb),.45,INK,4)
        for z in range(15,640,24):
            if view=='front' and (x-CX)**2+(z-CZ)**2<R*R:continue
            if rng.random()<.60:
                w=rng.uniform(.6,2.0);poly([(x-w,z),(x+2*w,z+.5),(x+.5*w,z+3),(x-w,z+1.5)],rng.choice(['B7A18C','7E747D','4D4C63']),-.20 if view=='front' else .20)
    for z in [0,100,200,300,400,500,600]:
        spans=[(xmin,xmax)]
        if view=='front' and abs(z-CZ)<R:
            w=math.sqrt(R*R-(z-CZ)**2);spans=[(xmin,CX-w),(CX+w,xmax)]
        for xa,xb in spans:b.rod((xa,y-.11,z),(xb,y-.11,z),.40,INK,4)
    b.box(((xmin+xmax)/2,y-2,9),(xmax-xmin,4,18),'343046',.5)

def ring(b,c,normal,outer,inner,width,color,segments=120):
    center=Vector(c);n=Vector(normal).normalized();u=n.cross(Vector((0,0,1)))
    if u.length<.01:u=n.cross(Vector((0,1,0)))
    u.normalize();v=n.cross(u)
    for i in range(segments):
        a=i*math.tau/segments;aa=(i+1)*math.tau/segments
        q=[center+n*width/2+(u*math.cos(t)+v*math.sin(t))*r for r,t in [(outer,a),(outer,aa),(inner,aa),(inner,a)]]
        b.poly(q,color)
        if width:
            for r in [inner,outer]:
                p=center+(u*math.cos(a)+v*math.sin(a))*r;pp=center+(u*math.cos(aa)+v*math.sin(aa))*r
                b.poly([p+n*width/2,pp+n*width/2,pp-n*width/2,p-n*width/2],mix(color,'20253D',.3))

def vault(b):
    c=Vector((CX,-6,CZ));n=Vector((0,-1,0))
    ring(b,c,n,197,179,9,'24283F')
    for i in range(26):
        a=i*math.tau/26;aa=(i+1)*math.tau/26
        if i%2==0:
            p=[]
            for r,t in [(197,a),(197,aa),(180,aa-.035),(180,a-.035)]:p.append((CX+math.cos(t)*r,-11,CZ+math.sin(t)*r))
            b.poly(p,'C28C10')
    ring(b,(CX,-13,CZ),n,180,157,12,'444862')
    ring(b,(CX,-23,CZ),n,158,151,16,'272E49')
    for i in range(22):
        a=i*math.tau/22;x=CX+math.cos(a)*168;z=CZ+math.sin(a)*168
        b.rod((x,-20,z),(x,-23,z),2.8,'26283E',8)
    # Native hall beyond the actual opening, including pale rails and window.
    b.box((430,200,170),(570,8,340),'989BA6',.5)
    b.box((430,191,112),(550,5,75),'759192',.5)
    b.box((430,184,132),(550,6,5),'B8B5BB',.3)
    b.box((430,184,107),(550,6,5),'ACA6AD',.3)
    b.box((485,183,280),(100,7,63),'6B8299',.8)
    b.box((485,178,280),(87,5,50),'BDD7DE',.4)
    b.box((430,176,39),(190,8,4),'857A83',.4)
    for x in [352,508]:b.box((x,176,20),(5,8,38),'647479',.2)
    b.box((342,167,16),(24,21,32),'81899B',.4)
    for x in range(333,353,4):b.rod((x,155,2),(x,155,28),.55,'5D657D',4)
    # Thick open steel leaf, not a flat ellipse pasted on the wall.
    theta=math.radians(-99);rot=Matrix.Rotation(theta,3,'Z');center=Vector((238,0,170))+rot@Vector((195,0,0));normal=-(rot@Vector((0,-1,0)));u=rot@Vector((1,0,0));v=Vector((0,0,1))
    radius=195;thickness=60
    for side in [-1,1]:
        capcenter=center+normal*(thickness/2*side)
        p=[capcenter+(u*math.cos(i*math.tau/120)+v*math.sin(i*math.tau/120))*radius for i in range(120)]
        b.poly(p,'48465E' if side<0 else '5D596B')
    for i in range(120):
        a=i*math.tau/120;aa=(i+1)*math.tau/120;p=center+(u*math.cos(a)+v*math.sin(a))*radius;q=center+(u*math.cos(aa)+v*math.sin(aa))*radius
        col=mix('3D405B','716778',(math.cos(a)*.5+.5)*.5)
        b.poly([p+normal*30,q+normal*30,q-normal*30,p-normal*30],col)
    for rr in [185,194]:ring(b,center+normal*30,normal,rr+1,rr-1,0,'25283F',120)
    for k in [-2,0,2]:
        z=k*40;w=math.sqrt(radius*radius-z*z);b.rod(center+normal*31+u*(-w)+v*z,center+normal*31+u*w+v*z,.5,'2D2B42',4)
    for k in [0]:
        x=k*47;h=math.sqrt(radius*radius-x*x);b.rod(center+normal*31+u*x-v*h,center+normal*31+u*x+v*h,.4,'353146',4)
    wheel=center+normal*35+u*(-45)
    ring(b,wheel,normal,50,43,7,'2A2C43',80);ring(b,wheel+normal*5,normal,43,39,0,'7B737D',80)
    for i in range(8):
        a=i*math.tau/8;end=wheel+(u*math.cos(a)+v*math.sin(a))*39
        b.rod(wheel+normal*7,end+normal*7,2.3,'34344C',6)
    b.rod(wheel-normal*2,wheel+normal*12,7,'40435B',8)
    for z in [45,305]:b.box((242,-4,z),(15,16,35),'46445B',.65)

def side_window(b):
    # Window into the observation corridor seen on the entrance wall.
    y=-5;x=910;z=210
    b.box((x,y,z),(182,12,132),'8F8177',.8)
    b.box((x,y-8,z),(166,6,116),'353246',.8)
    b.box((x,y-12,z),(148,2,99),'66616E',.2)
    b.poly([(x-72,y-14,z-47),(x-72,y-14,z+20),(x-8,y-14,z-47)],'A3A0A7')
    b.poly([(x-72,y-14.2,z+8),(x-72,y-14.2,z+16),(x-12,y-14.2,z-47),(x-20,y-14.2,z-47)],'CED0CD')
    b.poly([(x+74,y-14,z+49),(x+50,y-14,z+49),(x+74,y-14,z+22)],'23263E')
    for xx in [-82,82]:
        for zz in [-54,54]:b.rod((x+xx,y-8,z+zz),(x+xx,y-15,z+zz),2.6,'27263D',8)
    b.box((910,-120,4),(190,150,8),'C88D2A',.8)
    b.box((910,-120,9),(186,146,3),'3B3C54',.3)

def observation_window(b):
    y=-1093;x=465;z=315;w=240;h=124
    b.box((x,y,z),(w+18,10,h+18),'5C586C',.8)
    b.box((x,y+6,z),(w+7,3,h+7),'292D45',.7)
    b.box((x,y+9,z),(w,3,h),'42677E',.4)
    b.poly([(x-w/2+5,y+11,z+h/2-5),(x+w/2-5,y+11,z+h/2-5),(x+w/2-5,y+11,z-h/2+6)],'355B75')
    b.poly([(x-w/2+9,y+12,z+h/2-15),(x-w/2+9,y+12,z+h/2-29),(x+35,y+12,z-h/2+7),(x+52,y+12,z-h/2+7)],'B1C5CE')
    b.rod((x-w/2,y+12,z-17),(x+w/2,y+12,z-17),.7,'223F59',4)
    b.box((x-12,y+15,z+21),(16,3,33),'20283F',.8)
    b.box((x-12,y+17,z+21),(10,1,25),'D8DDE5',.3)
    for sign in [-1,1]:
        xx=x+sign*83;zz=z-h/2-16;b.box((xx,y+3,zz),(64,5,16),'253047',.3)
        for i in range(5):
            xx0=xx-31+i*13;b.poly([(xx0,y+6,zz-7),(xx0+8,y+6,zz-7),(xx0+19,y+6,zz+7),(xx0+11,y+6,zz+7)],'B28F2A')
    # Small physical gauge belongs to this room; close-up is the same emblem family.
    ring(b,(465,y+9,218),(0,1,0),33,0,4,'B79D60',96)
    ring(b,(465,y+12,218),(0,1,0),30,27,0,'D2B785',96)
    b.rod((465,y+15,218),(478,y+15,200),1.3,'31334B',6)
    b.rod((465,y+12,218),(465,y+17,218),4.5,'A77A2F',10)

def pipes(b):
    y=-1088
    for x in [168,176,190,205,219]:
        b.rod((x,y,20),(x,y,620),1.8,'353246',6)
        b.rod((x-1,y+2,20),(x-1,y+2,620),.40,'82747D',4)
    for x,col in [(125,'5C6B5B'),(135,'866044'),(147,'4C5E6D')]:
        b.rod((x,y,0),(x,y,560),2.2,col,6)
        for z in [80,210,340,470]:b.box((x,y+2,z),(9,6,4),'413B50',.4)
    for x,z in [(130,120),(150,165),(230,145)]:
        ring(b,(x,y+8,z),(0,1,0),10,7.5,2,'673E3E',40)
        b.rod((x-8,y+10,z),(x+8,y+10,z),.8,'462E3C',4)
        b.rod((x,y+10,z-8),(x,y+10,z+8),.8,'462E3C',4)
    ring(b,(225,y+7,156),(0,1,0),9,0,4,'CBA675',40)
    b.rod((225,y+10,156),(221,y+10,160),.8,'343146',4)
    for z in [34,48]:b.rod((-95,y,z),(845,y,z),2.0,'3A384D',6)

def side_walls(b):
    rng=random.Random(2739)
    for side in [0,1]:
        for y in range(-1100,0,100):
            x=-100 if side==0 else 850 if y<-600 else 1100
            for z in range(0,700,100):
                b.poly([(x,y,z),(x,y+100,z),(x,y+100,z+100),(x,y,z+100)],mix('2B334E','45465F',rng.random()*.4))
                b.rod((x,y,z),(x,y+100,z),.45,'22253B',4);b.rod((x,y,z),(x,y,z+100),.45,'22253B',4)
    # Monitor on the side wall: native drawing, not an image texture.
    x=847;y=-930;z=310
    b.box((x,y,z),(8,270,250),'242A3D',1.0)
    b.poly([(x-5,y-126,z-116),(x-5,y+126,z-116),(x-5,y+126,z+116),(x-5,y-126,z+116)],'3E95B1')
    b.poly([(x-6,y-126,z-116),(x-6,y+126,z-116),(x-6,y+126,z-8),(x-6,y+30,z+14),(x-6,y-27,z+6),(x-6,y-126,z-25)],'268749')
    for cy,cz,ry,rz,col in [(y+35,z+35,25,22,'E6D48F'),(y-50,z+48,23,10,'C0D4D4')]:
        p=[(x-7,cy+math.cos(i*math.tau/72)*ry,cz+math.sin(i*math.tau/72)*rz) for i in range(72)];b.poly(p,col)
    for cy in [y+27,y+42]:
        p=[(x-8,cy+math.cos(i*math.tau/24)*2, z+37+math.sin(i*math.tau/24)*4) for i in range(24)];b.poly(p,'4D4B3F')

def floor(b):
    rng=random.Random(2217)
    for x in range(-100,1100,50):
        for y in range(-1250,250,50):
            t=.35+.14*math.sin(x*.017+y*.009)
            col=mix('8C7C7D','B69B86',t);halfwidth=R*(1+max(0,-y)/500);light=max(0,1-abs(x+25-CX)/halfwidth)
            b.poly([(x,y,0),(x+50,y,0),(x+50,y+50,0),(x,y+50,0)],mix(col,'B4ABA4',light*.35))
    for j,r in enumerate([155,256,358]):
        for k in range(160):
            a=k*math.tau/160;aa=(k+1)*math.tau/160
            if k%41==0:continue
            p=(514+math.cos(a)*r,-790+math.sin(a)*r,.12);q=(514+math.cos(aa)*r,-790+math.sin(aa)*r,.12)
            b.rod(p,q,.55 if j<3 else .8,mix('B79A8F','D1AF96',.65),4)
    for x in range(-100,1100,250):b.rod((x,-1250,.10),(x,240,.1),.25,'AC998D',4)
    for y in range(-1200,250,250):b.rod((-100,y,.10),(1100,y,.1),.25,'AC998D',4)

def build_environment(collection,view='front'):
    b=Batch();floor(b);b.mesh(collection,'CARRY_NATIVE_FLOOR',.11)
    b=Batch();wall(b,0,'front');vault(b);side_window(b);wall(b,-1100,'rear');observation_window(b);pipes(b);side_walls(b)
    # Native ceiling panels and suspended cable routes establish the reverse angle.
    for x in range(-100,1100,100):
        for y in range(-1100,100,100):
            b.poly([(x,y,650),(x+100,y,650),(x+100,y+100,650),(x,y+100,650)],'252C44')
    for x in [300,650]:
        last=(x,-1090,500)
        for j in range(1,25):
            y=-1090+j*38;z=500-65*math.sin(j/24*math.pi);p=(x,y,z);b.rod(last,p,1.1,'1F2337',6);last=p
    return b.mesh(collection,'CARRY_NATIVE_CHAMBER_ARCHITECTURE',.10)

def camera_pose(camera,frame):
    camera.data.type='PERSP';camera.data.sensor_fit='HORIZONTAL';camera.data.sensor_width=36;camera.data.lens=33.75;camera.data.clip_start=1;camera.data.clip_end=6000
    elev=math.radians(4)
    if frame<=2737:
        camera.location=(492,-1100,109);direction=Vector((0,math.cos(elev),math.sin(elev)))
        camera.data.lens=keyed(frame,[(2655,33.75),(2737,34.8)])
    else:
        camera.location=(514,-220,85);direction=Vector((0,-math.cos(elev),math.sin(elev)))
    camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
