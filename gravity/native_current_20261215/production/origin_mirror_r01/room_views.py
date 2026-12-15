"""Native authored mirror room and reflected set with source-directed parallax."""
import math,random
from native import Canvas,mix
from support import Draw,keyed,gradient
from common import vec_key,subdraw,star,clip_canvas

INK='292330'
QUADS=[
 (3506,((303,-55),(785,-35),(785,470),(303,333))),
 (3513,((324,-55),(848,-45),(848,462),(324,356))),
 (3520,((345,-55),(860,-45),(860,450),(345,355))),
 (3528,((320,-55),(805,-45),(805,425),(320,367))),
 (3540,((290,-55),(842,-45),(842,480),(290,400))),
 (3558,((182,-70),(1120,-70),(1120,610),(182,460)))
]

def mirror_quad(f):
    return [vec_key(f,[(k,v[i]) for k,v in QUADS]) for i in range(4)]

def lamp(d,x,y,s=1):
    p=subdraw(d,x,y,s)
    p.ellipse(0,0,18,5,'75614C','3E3340',1,n=64)
    p.path([(-5,-5),(5,-5),(4,0),(-5,0)],'B39358',INK,.8)
    p.path([(-2,-143),(2,-143),(2,-3),(-2,-3)],'B7A06B','685344',.8)
    p.path([(-28,-176),(26,-176),(37,-119),(-36,-119)],(1.14,1.10,.66,1),'9A8957',1)
    for i in range(9):
        x0=-25+i*6.0;x1=-33+i*8.0;p.line([(x0,-174),(x1,-121)],'AA9A6A',.65)
    p.ellipse(0,-119,36,4,'F4E7A1','A99A69',.7,n=64)
    p.line('M -2 -116 L -2 -5','B5A174',.8)

def bottles(d,x,y,s=1):
    p=subdraw(d,x,y,s)
    for xx,yy,h,w in [(-22,0,38,11),(-9,2,51,13),(6,5,43,13),(18,7,35,12)]:
        p.path([(xx-w/2,yy-h),(xx+w/2,yy-h),(xx+w/2,yy),(xx-w/2,yy)],'D4CED0','5E515C',.8)
        p.path([(xx+1,yy-h),(xx+w/2,yy-h),(xx+w/2,yy),(xx+1,yy)],'AFA7B4',None)
        p.path([(xx-w*.26,yy-h-12),(xx+w*.26,yy-h-12),(xx+w*.26,yy-h),(xx-w*.26,yy-h)],'B29B75','6D5B4F',.6)

def card(d,x,y,s=1,logo=True):
    p=subdraw(d,x,y,s)
    p.path([(-25,-104),(27,-102),(54,1),(3,-6)],'8C818D','514553',1)
    p.path([(-25,-104),(27,-102),(12,10),(-45,-3)],'B5A7A2','5C4D5B',1.2)
    if logo:
        p.ellipse(-6,-49,10,12,'CBA46C',None,n=48)
        for j in range(10):
            a=j*math.tau/10;p.line([(-6+15*math.cos(a),-49+17*math.sin(a)),(-6+21*math.cos(a),-49+23*math.sin(a))],'C6A06A',.7)
        p.ellipse(-9,-50,1,1.4,'7F6952',None,n=20);p.ellipse(-3,-50,1,1.4,'7F6952',None,n=20)
        p.line('M -11 -44 Q -6 -39 -1 -44','8A6C50',.7)

def brush_stand(d,x,y,s=1):
    p=subdraw(d,x,y,s);p.ellipse(0,0,18,5,'9B8F9E','5E5161',.7,n=60)
    for i in range(5):
        xx=-6+i*3;p.path([(xx,-51),(xx+2,-51),(xx+2,-4),(xx,-4)],'B5ABB6','6E6172',.45)
    p.line('M -5 -5 Q 0 -1 7 -4','6C5D71',.6)

def actual_background(d,f):
    gradient(d,'574B5D','3B3344',(-300,-200,1400,800),60)
    rng=random.Random(3506)
    for i in range(22):
        x=rng.uniform(-200,1100);y=rng.uniform(-80,560)
        pts=[(x,y)]
        for j in range(7):pts.append((pts[-1][0]+rng.uniform(18,75),pts[-1][1]+rng.uniform(-22,7)))
        d.line(pts,'433A4B',rng.uniform(.35,.7))
    # Floor and dark side plinth visible beside the vanity.
    d.path([(-100,448),(200,427),(1010,549),(1010,780),(-100,780)],'AB7731',None)
    d.path([(-100,414),(70,440),(85,480),(-100,507)],'1F1D31',None)

def reflected_set(collection,f,quad):
    c=Canvas('MIRROR_NATIVE_REFLECTED_ROOM',collection,2,.08);d=Draw(c)
    gradient(d,'686570','504A58',(-200,-100,1300,700),45)
    # Shared native glass panels widen during the lateral/orbiting reframe.
    left=keyed(f,[(3506,565),(3513,530),(3520,415),(3528,320),(3540,290),(3558,150)])
    top=keyed(f,[(3506,159),(3513,155),(3520,114),(3528,80),(3540,62),(3558,55)])
    right=quad[1][0];bottom=keyed(f,[(3506,302),(3513,280),(3520,270),(3528,254),(3540,266),(3558,318)])
    tq=[(left,top),(right,top-65),(right,bottom),(left,bottom-9)]
    d.path(tq,'66686D','39313E',1.2)
    for i in range(7):
        t=i/6;x=left+(right-left)*t;yt=top-65*t;yb=bottom-9+9*t
        d.line([(x,yt),(x,yb)],'4C4050',1.8)
        d.line([(x+3,yt),(x+3,yb)],'858081',.65)
        if i<6:
            xx=left+(right-left)*(i+1)/6;yn=top-65*(i+1)/6
            d.path([(x+5,yt+4),(xx-4,yn+4),(xx-4,yn+17),(x+5,yt+64)],'727576',None)
            d.path([(x+5,yt+75),(xx-4,yn+27),(xx-4,yn+41),(x+5,yt+88)],'717477',None)
            d.path([(x+5,yb-13),(xx-5,yb-60),(xx-5,yb-42),(x+5,yb-2)],'6D7174',None)
    # Distant reflected cabinet, small objects, and a native ceiling plane.
    d.path([(quad[0][0]-10,112),(left,top),(left,bottom-9),(quad[0][0]-10,bottom-13)],'82757B','4C414C',1)
    if f<3526:
        x=keyed(f,[(3506,389),(3513,377),(3520,320),(3526,290)]);y=keyed(f,[(3506,228),(3513,226),(3520,222),(3526,220)])
        for k in range(4):
            d.path([(x,y+k*20),(x+144,y+k*20),(x+144,y+k*20+4),(x,y+k*20+4)],'A28B7E','69566A',.6)
            for j in range(6):
                xx=x+7+j*24;yy=y+k*20;d.path([(xx,yy-9),(xx+7,yy-9),(xx+6,yy),(xx+2,yy)],'776673',None)
        star(d,x+4,y-20,23,'B99A70')
    for x,y in [(405,28),(325,89),(617,84),(735,31),(467,116),(350,121)]:
        xx=keyed(f,[(3506,x),(3528,x-60),(3558,x-115)]);yy=keyed(f,[(3506,y),(3528,y-65),(3558,y-100)])
        d.path([(xx-6,yy),(xx+2,yy-3),(xx+10,yy),(xx+2,yy+4)],'DDDAD1','847B80',.5)
    d.path([(quad[0][0]-30,bottom-10),(right+60,bottom),(right+80,650),(quad[0][0]-40,600)],'5B4E5A','3A3041',1.2)
    for off in [43,83,121]:d.line([(quad[0][0]-30,bottom+off),(right+30,bottom+off+24)],'413447',1.0)
    # These duplicates are native reflected props, clipped to the mirror aperture.
    lx,ly,ls=vec_key(f,[(3506,(350,344,.95)),(3513,(358,336,.9)),(3520,(354,330,.72)),(3528,(298,315,.65)),(3558,(65,360,.9))]);lamp(d,lx,ly,ls)
    bx,by,bs=vec_key(f,[(3506,(398,344,.75)),(3513,(414,351,.82)),(3520,(430,369,.83)),(3528,(332,375,.70)),(3558,(50,480,1.05))]);bottles(d,bx,by,bs)
    cx,cy,cs=vec_key(f,[(3506,(694,402,1.0)),(3513,(727,419,1.0)),(3520,(741,420,.85)),(3528,(690,411,.65)),(3540,(730,447,.8)),(3558,(960,610,1.25))]);card(d,cx,cy,cs,False)
    bx,by,bs=vec_key(f,[(3506,(778,423,.72)),(3513,(823,424,.72)),(3520,(813,428,.72)),(3528,(749,414,.55)),(3540,(786,448,.66)),(3558,(1090,620,1.15))]);brush_stand(d,bx,by,bs)
    clip_canvas(c,quad);return c.mesh()

def reflected_counter_front(collection,f,quad):
    """Native foreground counter occludes the reflected hips and trousers."""
    c=Canvas('MIRROR_NATIVE_REFLECTED_COUNTER_OCCLUSION',collection,38,.06);d=Draw(c)
    yl,yr=vec_key(f,[(3506,(315,377)),(3513,(335,391)),(3520,(340,403)),(3528,(350,385)),(3540,(385,420)),(3558,(455,600))])
    left,right=quad[0][0],quad[1][0]
    d.path([(left-20,yl),(right+20,yr),(right+20,700),(left-20,700)],'6F5D6B','463746',1.2)
    d.line([(left-20,yl+5),(right+20,yr+5)],'A48F89',1.6)
    lx,ly,ls=vec_key(f,[(3506,(350,344,.95)),(3513,(358,336,.9)),(3520,(354,330,.72)),(3528,(298,315,.65)),(3558,(65,360,.9))]);lamp(d,lx,ly,ls)
    bx,by,bs=vec_key(f,[(3506,(398,344,.75)),(3513,(414,351,.82)),(3520,(430,369,.83)),(3528,(332,375,.70)),(3558,(50,480,1.05))]);bottles(d,bx,by,bs)
    cx,cy,cs=vec_key(f,[(3506,(694,402,1.0)),(3513,(727,419,1.0)),(3520,(741,420,.85)),(3528,(690,411,.65)),(3540,(730,447,.8)),(3558,(960,610,1.25))]);card(d,cx,cy,cs,False)
    bx,by,bs=vec_key(f,[(3506,(778,423,.72)),(3513,(823,424,.72)),(3520,(813,428,.72)),(3528,(749,414,.55)),(3540,(786,448,.66)),(3558,(1090,620,1.15))]);brush_stand(d,bx,by,bs)
    clip_canvas(c,quad);return c.mesh()

def frame_and_counter(d,f,quad):
    a,b,c,e=quad
    d.path([(a[0]-26,a[1]),a,e,(e[0]-26,e[1]+5)],'846235','302636',1.1)
    d.path([(a[0]-19,a[1]),(a[0]-11,a[1]),(e[0]-11,e[1]),(e[0]-19,e[1]+3)],'A47737',None)
    d.path([b,(b[0]+28,b[1]),(c[0]+28,c[1]+12),c],'6E512C','302636',1.3)
    d.path([(b[0]+7,b[1]),(b[0]+16,b[1]),(c[0]+16,c[1]+8),(c[0]+7,c[1]+3)],'98743C',None)
    d.path([e,c,(c[0]+28,c[1]+17),(e[0]-26,e[1]+15)],'85623E','302636',1.3)
    for off,col,w in [(0,'161A34',5),(6,'A78D58',1.3)]:d.line([(a[0]+off,a[1]),(e[0]+off,e[1]-off),(c[0]-off,c[1]-off),(b[0]-off,b[1])],col,w)
    qs=[(3506,((82,340),(303,333),(810,477),(495,645))), (3513,((83,352),(324,356),(918,525),(325,650))), (3520,((87,379),(345,355),(945,505),(420,650))), (3528,((60,395),(320,367),(855,455),(590,560))), (3540,((0,434),(290,400),(900,520),(900,625))), (3558,((-80,590),(182,460),(1150,590),(1100,740)))]
    p=[vec_key(f,[(k,v[i]) for k,v in qs]) for i in range(4)]
    d.path([(p[0][0],p[0][1]+7),(p[3][0],p[3][1]+4),(p[3][0],p[3][1]+180),(p[0][0]+8,p[0][1]+180)],'6A4A35',INK,1.2)
    d.path(p,'81717D','4F3D50',1.2)
    d.path([p[0],p[1],(p[1][0]+45,p[1][1]+21),(p[0][0]+93,p[0][1]+22)],'C28B38',None)
    d.line([p[0],p[3],p[2]],'AC8E7C',2)
    for t in [.25,.62,.84]:
        x=p[0][0]*(1-t)+p[3][0]*t;y=p[0][1]*(1-t)+p[3][1]*t
        d.line([(x,y),(x+12,y-17),(x+8,y-42),(x+31,y-59)],'5F4E62',.7)
    lx,ly,ls=vec_key(f,[(3506,(181,340,1.0)),(3513,(189,349,1.03)),(3520,(166,380,1.0)),(3528,(173,389,.82)),(3540,(125,421,1.16)),(3558,(-20,550,1.55))]);lamp(d,lx,ly,ls)
    bx,by,bs=vec_key(f,[(3506,(255,350,1.0)),(3513,(290,365,1.05)),(3520,(200,390,1.05)),(3528,(170,398,.9)),(3558,(-150,590,1.3))]);bottles(d,bx,by,bs)
    cx,cy,cs=vec_key(f,[(3506,(435,470,1.0)),(3513,(537,480,1.12)),(3520,(650,488,.95)),(3528,(635,454,.66)),(3540,(655,500,.9)),(3558,(920,700,1.4))]);card(d,cx,cy,cs,True)
    bx,by,bs=vec_key(f,[(3506,(521,538,1.05)),(3513,(633,531,1.1)),(3520,(720,495,.95)),(3528,(703,457,.7)),(3540,(736,504,.9)),(3558,(1060,740,1.4))]);brush_stand(d,bx,by,bs)
    px,py=vec_key(f,[(3506,(220,393)),(3513,(270,411)),(3520,(230,438)),(3528,(250,429)),(3558,(-200,640))]);d.path([(px-26,py-5),(px+23,py+6),(px+21,py+10),(px-28,py-1)],'B49481','503E50',.8)
    if 3524<=f<=3549:
        tx,ty=vec_key(f,[(3524,(919,485)),(3540,(978,532)),(3549,(1070,625))]);p=subdraw(d,tx,ty,.8)
        p.path([(-50,-126),(35,-121),(37,-28),(-48,-34)],'121F3F','514956',2)
        p.line('M -40 -116 L 26 -113 L 28 -39 L -40 -44','576985',1.4)
        p.ellipse(-7,-80,28,20,None,'9D803F',2,n=56)
        p.path([(-29,-86),(17,-82),(4,-30),(-13,-31)],'B2924C','4E4339',1.4)
        p.path([(-11,-31),(1,-30),(1,-7),(-11,-7)],'A78848','4E4339',1)
        p.path([(-23,-8),(14,-8),(14,6),(-23,6)],'392E35','1D1E2D',1)

def close_background(d,f):
    gradient(d,'5E6167','504E56',(-200,-100,1200,700),65)
    shift=keyed(f,[(3559,0),(3591,-8),(3677,0),(3718,-28)])
    for i in range(-1,6):
        x=63+i*220+shift;d.path([(x,0),(x+215,-10),(x+215,490),(x,490)],mix('65696A','7C7570',max(0,1-i/4)*.28),'4E464E',2)
        d.path([(x+9,164),(x+211,53),(x+211,69),(x+9,183)],'6F7172',None)
        d.path([(x+9,240),(x+211,122),(x+211,144),(x+9,265)],'6B6E71',None)
        d.path([(x+9,439),(x+211,325),(x+211,351),(x+9,463)],'676C70',None)
    d.path([(-100,491),(1100,491),(1100,800),(-100,800)],'625351','493C47',1.5)
    d.line([(-100,506),(1100,506)],'50434F',1.3)
    for x,w,h in [(157,34,44),(205,24,15),(783,36,23),(837,14,33)]:d.path([(x,491),(x,491-h),(x+w,491-h),(x+w,491)],'5B5159',None)
