"""Source-specific chamber floor and walls, shared across observed views."""
import math,random
from mathutils import Vector
from native import Canvas,mix
from support import Draw,arc,chip,gradient,floor_illumination,lerp,keyed,ease,clamp

CRACKS=[
[(384,217),(379,193),(375,174),(376,151),(370,133),(370,114),(359,80)],
[(359,229),(344,218),(333,211),(322,201),(309,194),(301,177),(287,173)],
[(354,240),(322,230),(297,228),(270,219),(227,197)],
[(353,255),(319,259),(302,265),(280,260),(252,270),(231,267),(208,270)],
[(357,266),(332,279),(315,286),(307,296),(296,307)],
[(368,278),(353,299),(334,312),(317,321),(307,338)],
[(384,283),(379,307),(381,321),(372,336),(369,350),(374,369)],
[(397,282),(405,311),(422,334),(434,356),(439,372),(453,384),(460,398)],
[(406,276),(416,289),(429,293),(440,309),(457,324)],
[(421,261),(439,267),(450,267),(468,275),(489,278)],
[(423,245),(449,239),(463,241),(480,237),(520,231)],
[(422,238),(451,229),(469,226),(484,219),(511,215),(523,204),(539,199)],
[(405,219),(418,196),(430,183),(438,166),(453,149)],
[(399,216),(402,197),(411,190),(410,184),(418,177),(422,159),(428,156)],
]

def floor_art(d,paper=True,full=True):
    d.path([(-900,-1700),(1800,-1700),(1800,1700),(-900,1700)],'A18A83',None)
    rng=random.Random(2217)
    for i in range(165):
        x=rng.uniform(-180,1120);y=rng.uniform(-400,900)
        chip(d,x,y,rng.uniform(11,57),mix('958080','B59482',rng.random()),rng,rng.uniform(.7,1.9))
    # Deliberately irregular, interrupted chalk/pigment circles in one world.
    for j,r in enumerate([53,104,155,206,256,307,358]):
        col=mix('B79A8F','D1AF96',.6 if j%3 else .3)
        for k,(a,b) in enumerate([(0,.72),(.74,1.49),(1.51,2.72),(2.76,3.7),(3.73,4.8),(4.84,math.tau)]):
            arc(d,450,210,r,r,a,b,col,1.0 if j<3 else 1.45,steps=48)
    for a,b in [((126,210),(793,216)),((448,-160),(455,565)),((192,31),(704,414)),((168,428),(710,12))]:d.line([a,b],'BEA494',.85)
    for i in range(90):
        a=rng.uniform(0,math.tau);r=rng.uniform(90,370);x=450+math.cos(a)*r;y=210+math.sin(a)*r
        length=rng.uniform(8,50);ang=rng.uniform(0,math.tau)
        d.line([(x,y),(x+math.cos(ang)*length,y+math.sin(ang)*length)],mix('776C70','DEC0AB',rng.random()),rng.uniform(.25,.95))
    for i in range(5):arc(d,388,250,36+i*28,33+i*27,0,math.tau,mix('A18A83','73656D',.14),.5)
    for i,p in enumerate(CRACKS):
        d.line([(x+.65,y-.75) for x,y in p],'D7B29D',1.65)
        d.line(p,'5C4F54',1.2 if i%3 else 1.6)
        tip=p[-1];prev=p[-2];d.path([prev,tip,(prev[0]+.7,prev[1]+.7)],'594D51',None)
    d.ellipse(388,250,36.5,33.4,'91827F','64585E',1.7)
    arc(d,388,250,36.2,33.2,3.05,5.9,'D7B69D',1.4)
    d.ellipse(388,251,33.8,30.7,'A18B81',None)
    for y in [239,261]:
        d.ellipse(382,y,7.3,4.8,'85736D',None,angle=-.05)
        d.ellipse(382.5,y-.25,5.3,3.2,'B09B88',None)
        d.ellipse(393,y,4.7,4.6,'7C6C6B',None)
        d.ellipse(393,y-.25,3.0,3.25,'B6A18F',None)
        for j in range(5):
            x=398.8+1.9*math.sin(j*.65);yy=y-4.4+j*1.9
            d.ellipse(x,yy,1.2 if j<3 else .85,1.15,'D4B99D','6B5C60',.32,n=14)
    rng=random.Random(905)
    for i in range(105):
        yy=rng.uniform(178,240);xx=430+rng.uniform(-1,1)*(yy-170)*.39
        if i%5==0:xx+=rng.uniform(0,20)
        chip(d,xx,yy,rng.uniform(.7,2.4),'61545A',rng)
        d.line([(xx-1,yy-.9),(xx+.8,yy-1.1)],'BEA38B',.5)
    if paper:
        pts=[(513,286),(564,271),(585,343),(533,356)]
        d.path([(x+2.5,y+3) for x,y in pts],'716375',None)
        d.path(pts,'E0CFA2','5C5362',1.25)
        d.path([(585,343),(566,348),(580,322)],'EADBB4',None)
    if full:
        # A long scar becomes foreground at the low angle, attached to the floor.
        d.line([(-100,760),(90,630),(183,561),(231,504),(298,465)],'5D5057',2.2)
        d.line([(90,630),(81,586),(62,552)],'62545C',1.2)

def edge_panels(d):
    rng=random.Random(743)
    for x,xx,col in [(-100,90,'40425F'),(810,1070,'53516A')]:
        d.path([(x,-1000),(xx,-1000),(xx,1000),(x,1000)],col,'28273D',2)
        d.line([(xx-5,-1000),(xx-5,1000)],'858090',1.5)
        for i in range(120):
            y=-350+i*8
            for j in range(6):
                px=x+j*15+4
                d.line([(px,y),(px+4,y+4),(px+1,y+7)],'77717D',.5)
        for i in range(70):
            yy=rng.uniform(-600,700);px=rng.uniform(x,xx)
            chip(d,px,yy,rng.uniform(1,7),'A68B83',rng,1.6)
    # The left hatch edge and pipe are the same authored plan features.
    d.line([(88,-600),(88,250),(88,900)],'29283D',5)
    d.line([(92,-600),(92,250),(92,900)],'71687B',1.8)
    d.path([(64,230),(110,230),(110,263),(64,263)],'696275','302A41',1.5)
    d.ellipse(88,247,16,16,'716A7C','302D46',1.3)
    d.ellipse(88,247,13,13,'565266','99909A',.8)
    for a in range(0,360,24):
        t=math.radians(a);d.line([(88+13*math.cos(t),247+13*math.sin(t)),(88+16*math.cos(t),247+16*math.sin(t))],'3C354D',.6)
    d.path([(66,-120),(151,-120),(151,94),(66,94)],'625560','332C3F',2)
    d.path([(71,-110),(146,-110),(146,89),(71,89)],'776750','B89155',1)
    d.path([(72,55),(142,55),(146,59),(146,86),(72,86)],'C88832','403144',1.7)
    d.path([(76,57),(140,57),(140,83),(76,83)],'E8AA4D',None)
    for r in [83,93,104,119]:arc(d,-57,400,r,r,0,math.tau,'2B2940',2 if r==119 else 1.2)
    for a in range(0,360,20):
        t=math.radians(a);d.ellipse(-57+111*math.cos(t),400+111*math.sin(t),3.5,3.5,'25283D',None,n=16)
    for y in [-40,193,370,560]:d.line([(875,y),(1050,y)],'252639',2)
    for y in range(410,450,5):d.line([(875,y),(1040,y+12)],'252739',2.5)
    # Source yellow gravity sign seen at the far edge in overhead shots.
    d.line('M 958 85 L 945 85 L 934 96 L 934 117 L 948 117 L 948 107 L 941 107','B69A33',5)
    d.path([(935,136),(950,121),(963,129),(949,145)],'C19636',None)

def wall_art(d):
    gradient(d,'262840','303049',(-650,-300,1650,650),42)
    rng=random.Random(506)
    for i in range(95):
        x=rng.uniform(-600,1650);y=rng.uniform(-200,600)
        chip(d,x,y,rng.uniform(20,80),mix('292D49','655264',rng.random()*.35),rng,rng.uniform(.6,2))
    for k in range(44,0,-1):
        t=k/44;d.ellipse(-20,400,310*t,250*t,mix('806157','303049',t**.6),None,n=60)
    for x in [-250,160,510,850,1190]:
        d.line([(x,-300),(x,650)],'21273D',2)
        d.line([(x+2,-300),(x+2,650)],'6E5A65',.8)
        for y in range(-200,600,14):
            if rng.random()<.8:chip(d,x+rng.uniform(-4,4),y,rng.uniform(.8,4),'A18375',rng,1.6)
    for y in [45,279,520]:
        d.line([(-650,y),(1650,y)],'23253C',2.2)
        d.line([(-650,y+2),(1650,y+2)],'6A5663',.6)
    # Bottom dark plinth and a partial right equipment panel.
    d.path([(-650,520),(1650,520),(1650,650),(-650,650)],'232135',None)
    d.path([(765,364),(1020,364),(1020,520),(765,520)],'30304A','1D2034',3)
    d.path([(780,381),(880,381),(880,476),(780,476)],'141C32',None)
    # Native caged lamp, softened by the same background compositor as the wall.
    lamp=Draw(d.c,-58,0)
    lamp.ellipse(158,425,38,47,'78614E',None)
    lamp.ellipse(158,425,22,31,'B59777',None)
    lamp.ellipse(158,424,13,24,'C9AE87',None)
    lamp.path([(132,395),(142,382),(173,382),(185,395),(178,453),(167,467),(148,467),(137,453)],None,'3B3548',2)
    lamp.line('M 148 390 L 147 457 M 172 390 L 173 456 M 134 442 L 182 442','40364A',2)
    lamp.line([(158,382),(158,312)],'2B2A40',3)

def build_world(collection,frame):
    floor=Canvas('ORIGIN_FIXED_WORLD_FLOOR',collection,0,.095);floor_art(Draw(floor));fo=floor.mesh();floor_illumination(fo)
    edge=Canvas('ORIGIN_FIXED_WORLD_EDGE_PANELS',collection,1,.13);edge_panels(Draw(edge));eo=edge.mesh()
    wall=Canvas('ORIGIN_FIXED_WORLD_BACK_WALL',collection,0,.17);wall_art(Draw(wall));wo=wall.mesh();wo.rotation_euler=(math.pi/2,0,0);wo.location=(0,500,600)
    return [fo,eo,wo]

def camera_pose(camera,f):
    camera.data.type='ORTHO';camera.data.clip_end=5000;camera.data.clip_start=.1
    if 2025<=f<=2104:
        t=(f-2025)/79;camera.data.ortho_scale=lerp(990,960,ease(t));camera.location=(480,-270,1400);camera.rotation_euler=(0,0,0)
    elif 2173<=f<=2281:
        # A physical dolly toward the floor, then low-angle orbit/recession.
        # This gives the source-observed foreground growth and wall parallax.
        camera.data.type='PERSP';camera.data.sensor_fit='HORIZONTAL';camera.data.sensor_width=36
        elev=math.radians(keyed(f,[(2173,65),(2184,65),(2190,65),(2195,52),(2200,34),(2203,25),(2207,2),(2211,0)]))
        target=Vector((450,keyed(f,[(2173,-150),(2190,-210)]),keyed(f,[(2173,10),(2190,50),(2200,106),(2203,108),(2207,35),(2211,39)])))
        distance=keyed(f,[(2173,1042),(2180,760),(2185,440),(2190,180),(2195,250),(2200,540),(2203,650),(2207,350),(2211,250),(2281,250)])
        camera.data.lens=keyed(f,[(2173,50),(2190,37.5),(2281,37.5)])
        camera.location=target+Vector((0,-math.cos(elev)*distance,math.sin(elev)*distance))
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    else:
        camera.location=(480,-270,100);camera.rotation_euler=(0,0,0);camera.data.ortho_scale=960
    # update matrix_world before camera-space native overlays are parented.
    import bpy
    bpy.context.view_layer.update()
