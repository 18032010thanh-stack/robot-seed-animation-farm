"""Native hatch handoff, F7904..7953, authored after all50 source frames.

No reference image is loaded by Blender. Paths are editable native geometry;
head turns, hatch swing, handoff and warm illumination have distinct timing.
"""
import importlib.util,math,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('hatch_frozen_lab_painter',ROOT/'lab_whitecoat_7523_r01/environment.py')
W=importlib.util.module_from_spec(sp);sp.loader.exec_module(W)
E=W.E;INK='#201927';SKIN='#CF9160'

def clamp(t):return max(0,min(1,t))
def key(frame,points):
    for (f,a),(g,b) in zip(points,points[1:]):
        if frame<=g:
            t=clamp((frame-f)/(g-f));return a+(b-a)*t
    return points[-1][1]

class Painter:
    def __init__(self,p,transform=lambda x,y:(x,y),scale=1):self.p=p;self.transform=transform;self.scale=scale
    def points(self,path):return [self.transform(x,y) for x,y in (E.lib.path(path) if isinstance(path,str) else path)]
    def shape(self,path,fill,z,stroke=INK,width=1.2,alpha=1):
        q=self.points(path)
        if fill:self.p.poly(q,fill,z,alpha=alpha)
        if stroke:self.p.stroke(q,stroke,width*self.scale,z+.02,closed=True,alpha=alpha)
    def line(self,path,color,width,z,alpha=1):
        if isinstance(path,str) and path.count('M')>1:
            for part in path.split('M'):
                if part.strip():self.line('M'+part,color,width,z,alpha)
            return
        self.p.stroke(self.points(path),color,width*self.scale,z,alpha=alpha)
    def ellipse(self,x,y,rx,ry,col,z,stroke=None,width=1,alpha=1,n=64):
        self.shape([(x+rx*math.cos(i*math.tau/n),y+ry*math.sin(i*math.tau/n)) for i in range(n)],col,z,stroke,width,alpha)

def quad(q,u,v):return tuple(q[0][i]*(1-u)*(1-v)+q[1][i]*u*(1-v)+q[2][i]*u*v+q[3][i]*(1-u)*v for i in range(2))
def stipple(d,q,seed,z,n,colors,alpha=.5):
    r=random.Random(seed)
    for i in range(n):
        u=r.random();v=r.random();w=r.uniform(.003,.027);h=r.uniform(.003,.032)
        points=[quad(q,clamp(u+a*w),clamp(v+b*h)) for a,b in [(-1,-.4),(-.4,-1),(.3,-.5),(1,.3),(.4,.4),(-.1,1),(-.7,.4)]]
        d.shape(points,r.choice(colors),z,None,alpha=alpha*r.uniform(.3,1))

def environment(frame):
    p=E.Draw('CLEANER_HATCH_NATIVE_ROOM');d=Painter(p)
    # The corridor recedes to the upper-left of the cleaner, not a flat wall.
    d.shape([(-80,-80),(1040,-80),(1040,650),(-80,650)],'#4E424F',-120,None)
    right=[(454,7),(1020,-68),(1020,348),(454,138)]
    lower=[(454,135),(1020,188),(1020,356),(454,208)]
    floor=[(454,207),(1020,355),(1020,620),(397,620)]
    d.shape(right,'#75606B',-118,INK,1.7);d.shape(lower,'#50656A',-117,INK,1.5);d.shape(floor,'#514A58',-116,None)
    d.line(lower[:2],'#30273E',5,-115.8)
    d.shape([(453,74),(514,70),(514,145),(453,137)],'#42394F',-115.5,'#27223A',3)
    for q in [[(595,77),(620,71),(618,155),(596,150)],[(679,64),(716,56),(716,169),(678,160)],[(883,29),(972,11),(972,198),(882,178)]]:
        d.shape(q,'#2E2847',-115.2,'#302744',3)
        for u in [.33,.5]:d.shape([quad(q,u,.1),quad(q,u+.04,.1),quad(q,u+.25,.9),quad(q,u+.21,.9)],'#A6B7C1',-115,None,alpha=.6)
    for u in [.07,.23,.4,.56,.73,.9]:
        d.line([quad(right,u,0),quad(right,u,1)],'#4E3E4D',1,-114.7)
        d.line([quad(lower,u,0),quad(lower,u,1)],'#364D54',1,-114.6)
    stipple(d,right,7913,-114.4,56,['#A38B87','#544957','#A7938D'],.28)
    stipple(d,lower,7914,-114.3,280,['#2E4A53','#78918E','#516A6D'],.42)
    for y in [270,363,468]:d.line([(405,y),(1030,y+7)],'#332C41',1.2,-114.0)
    d.line([(456,7),(552,1),(552,147)],'#33243E',1.3,-113.9)
    d.shape([(483,15),(498,15),(493,24),(480,23)],'#2D2545',-113.7,None)
    r=random.Random(7932)
    for i in range(95):
        x=r.uniform(466,1040);y=r.uniform(227,600);w=r.uniform(2,24)
        d.line([(x,y),(x+w*.6,y+3),(x+w,y-2)],'#302B3E',.65,-113.5,alpha=.28)
    # Native water streaks around the bucket's off-screen contact area.
    for i in range(31):
        ang=r.uniform(0,math.tau);rr=r.uniform(18,115);x=850+math.cos(ang)*rr;y=439+math.sin(ang)*rr*.21
        d.line([(850+math.cos(ang)*12,439+math.sin(ang)*3),(x,y)],'#A3A8B6',r.uniform(.6,2.0),-113.2,alpha=.43)
    # Foreground chamber door and its scarred vertical jamb.
    panel=[(-100,-100),(410,-100),(410,640),(-100,640)]
    d.shape(panel,'#3E416B',-108,None)
    for y in [96,225,469]:d.line([(-80,y),(413,y)],'#2C315B',1.2,-107.7)
    stipple(d,panel,7904,-107.4,135,['#535679','#272E55','#454C71'],.35)
    d.shape([(402,-80),(452,-80),(452,640),(410,640)],'#4A4969',-107.0,'#242541',2)
    for x in [410,451]:d.line([(x,-20),(x,620)],'#242645',3.0,-106.8)
    stipple(d,[(408,0),(447,0),(447,570),(409,570)],719,-106.5,64,['#A6A0B7','#615F82','#2E2E4C'],.85)
    for y in [15,76,137,200,260,321,381,443,508]:
        d.ellipse(429,y,7,9,'#333552',-106.2,'#292740',1.2)
        d.ellipse(427,y-2,4,5,'#6F7291',-106.0,n=24)
    # The warm band expands left across the same panel; it is light, not a
    # sliding door edge or a replacement texture.
    light=key(frame,[(7904,0),(7918,.01),(7920,.15),(7929,.72),(7935,1),(7953,1)])
    for i in range(14):
        x=414-light*(18+i*13)
        d.shape([(x,-40),(408,-40),(408,600),(x,600)],'#E6C595',-105.8+i*.004,None,alpha=.028*light)
    d.line([(67,262),(343,232)],'#69769A',1.5,-105.5,alpha=.35)
    d.line([(47,339),(270,313)],'#5B6792',1.3,-105.4,alpha=.35)
    # Small hatch swings down over7906–7908; retain the fixed hole and hinges.
    hole=[(249,323),(298,262),(306,441),(266,528)]
    d.shape(hole,'#67717C',-102,'#242638',2.3)
    inner=[(257,326),(294,278),(300,410),(265,487)]
    d.shape(inner,'#11131F',-101.8,None)
    t=key(frame,[(7904,0),(7905,.03),(7906,.5),(7907,.92),(7908,1),(7953,1)])
    closed=[(257,326),(294,278),(301,436),(268,518)]
    opened=[(265,410),(428,407),(431,495),(267,503)]
    lid=[(x+(xx-x)*t,y+(yy-y)*t) for (x,y),(xx,yy) in zip(closed,opened)]
    d.shape(lid,'#737782' if t<.5 else '#A19A8F',-101.5,'#343342',2.5)
    d.line([lid[2],lid[3]],'#484653',4,-101.3)
    for x,y in [(299,261),(304,442),(268,515)]:d.ellipse(x,y,3,4,'#A0A2AC',-101.1,'#4B4B5E',.6,n=20)
    p.flush()
    W.color_gradient(p,'#3E416B',[(0,'#333A60'),(.7,'#444773'),(1,'#343955')],noise=.05)
    W.color_gradient(p,'#514A58',[(0,'#383444'),(1,'#5F5460')],noise=.035)
    E.material_grain(p,['#75606B','#50656A','#4A4969'],73,.035)

def lean(frame):return key(frame,[(7904,0),(7927,0),(7933,-10),(7936,-11),(7942,-10),(7949,-3),(7953,-2)])
def actor_transform(frame,x,y):
    a=math.radians(lean(frame))*clamp((550-y)/220);dx=x-554;dy=y-490
    return 554+dx*math.cos(a)-dy*math.sin(a),490+dx*math.sin(a)+dy*math.cos(a)

def head(d,frame):
    front=key(frame,[(7904,0),(7910,0),(7913,1),(7917,1),(7919,0),(7953,0)])
    back=key(frame,[(7904,0),(7919,0),(7920,1),(7926,1),(7928,0),(7953,0)])
    parent=d
    d=Painter(parent.p,lambda x,y:parent.transform(x+24*front-back,y+6*front-9*back),parent.scale)
    # Skull, white horseshoe hair and the visible ear share a native silhouette.
    skull=E.lib.path('M430 150 C446 117 476 104 506 107 C546 107 575 133 578 169 Q583 203 562 228 L543 247 L511 260 Q480 270 455 250 L435 237 Q419 235 409 222 Q403 210 416 198 L429 191 Q423 172 430 150 Z')
    skull=[(455+(x-455)*(1-.55*front-.8*back) if x<455 and y>185 else x,y) for x,y in skull]
    d.shape(skull,SKIN,12,INK,5)
    d.shape('M430 150 C447 116 478 105 506 108 Q546 110 564 137 C537 105 491 106 456 124 Z','#674C3F',12.1,None)
    hair=E.lib.path('M530 185 Q552 195 578 178 L576 207 Q564 235 540 247 L529 222 Z')
    hair=[(578+(x-578)*(1-.65*front),y) for x,y in hair]
    d.shape(hair,'#D6BD89',12.2,INK,1.8)
    if back>.02:
        d.shape('M438 183 Q496 204 578 179 L574 210 Q556 240 514 246 Q470 245 449 227 Z','#D6BD89',12.3,INK,1.7,alpha=back)
    rng=random.Random(7920)
    for i in range(59):
        x=rng.uniform(540 if back<.5 else 450,574);y=rng.uniform(190,233)
        x=578+(x-578)*(1-.65*front)
        if ((x-546)/42)**2+((y-205)/38)**2<1:d.line([(x,y),(x-1,y+4)],'#6F624E',.7,12.5,alpha=.7)
    earx=527+(480-527)*back+39*front
    d.shape(f'M{earx} 181 C{earx-20} 181 {earx-14} 213 {earx-9} 231 Q{earx-4} 250 {earx+5} 238 Q{earx+17} 215 {earx+11} 193 Q{earx+6} 182 {earx} 181 Z',SKIN,13,INK,2.8)
    d.line(f'M{earx+4} 199 Q{earx-8} 189 {earx-6} 210 Q{earx+4} 211 {earx-1} 229','#6C422D',1.2,13.2)
    # A small gradual yaw is observable; the front-facing insert is brief.
    if back<.95:
        alpha=1-back
        ex=433+front*16;ey=185+front*15
        d.shape(f'M{ex-9} {ey} Q{ex-3} {ey-6} {ex+7} {ey} Q{ex+1} {ey+6} {ex-8} {ey+2} Z','#E5D9C5',13.5,INK,1.4,alpha)
        d.ellipse(ex,ey,3.4,5.0,'#25202A',13.6,alpha=alpha,n=25)
        profile_brow=[(413,165),(422,155),(436,157),(445,170),(440,173),(447,182),(436,179),(426,166)]
        front_brow=[(425,176),(439,168),(455,170),(469,179),(463,185),(449,180),(433,185),(424,185)]
        brow=[(x+(xx-x)*front,y+(yy-y)*front) for (x,y),(xx,yy) in zip(profile_brow,front_brow)]
        d.shape(brow,'#E6D5AE',14,INK,1.3,alpha)
        d.line([(ex-13,ey+8),(ex-3,ey+13),(ex+13,ey+17)],'#6F4935',.9,14.1,alpha=alpha)
        d.line('M421 197 Q410 207 416 219 Q421 225 433 224','#603B2E',1.7,14.2,alpha=alpha*(1-front))
        d.line('M435 230 Q443 242 458 238 M446 228 L447 244','#603B2E',1.4,14.2,alpha=alpha*(1-front))
        d.line([(ex+23,ey-1),(ex+34,ey-4)],'#A56840',.7,14.2,alpha=alpha)
        if front>.02:
            d.shape([(482,178),(490,171),(507,176),(522,185),(531,192),(523,193),(527,199),(514,193),(500,182),(485,183)],'#EADBBB',14.4,INK,1.3,alpha=front)
            d.shape('M490 205 Q504 195 516 206 Q504 216 490 205 Z','#E5D9C5',14.6,INK,1.4,alpha=front)
            d.ellipse(504,205,3.8,5,'#26212A',14.7,alpha=front,n=22)
            d.line('M463 208 Q450 230 466 236 Q479 241 488 227','#855034',1.4,14.8,alpha=front)
            d.ellipse(470,225,4,2.4,'#EEC38D',14.9,alpha=front,n=24)
            d.line('M448 243 Q468 262 496 240 M458 261 Q472 270 486 258','#683F2F',1.7,14.8,alpha=front)
        for x,y,dx,dy in [(452,215,8,4),(459,222,7,2),(464,231,2,12),(477,241,0,12),(470,153,-4,-8),(462,151,-4,-8)]:d.line([(x+front*5,y),(x+dx+front*5,y+dy)],'#99643E',.75,14.3,alpha=alpha)

def tube(d,points,widths,color,z,stroke=INK,sw=3):
    # Smooth the centreline while retaining its authored elbow/wrist points.
    samples=[];sizes=[]
    for i in range(len(points)-1):
        p0=points[max(0,i-1)];p1=points[i];p2=points[i+1];p3=points[min(len(points)-1,i+2)]
        for j in range(9):
            t=j/9
            samples.append(tuple(.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t*t*t) for k in range(2)))
            sizes.append(widths[i]+(widths[i+1]-widths[i])*t)
    points=samples+[points[-1]];widths=sizes+[widths[-1]]
    left=[];right=[]
    for i,(x,y) in enumerate(points):
        prev=points[max(0,i-1)];nxt=points[min(len(points)-1,i+1)];dx=nxt[0]-prev[0];dy=nxt[1]-prev[1];ln=max(.001,math.hypot(dx,dy));nx=-dy/ln;ny=dx/ln
        left.append((x+nx*widths[i]/2,y+ny*widths[i]/2));right.append((x-nx*widths[i]/2,y-ny*widths[i]/2))
    d.shape(left+right[::-1],color,z,stroke,sw)

def hand(d,x,y,angle,z,open_palm=False):
    a=math.radians(angle)
    h=Painter(d.p,lambda xx,yy:d.transform(x+xx*math.cos(a)-yy*math.sin(a),y+xx*math.sin(a)+yy*math.cos(a)))
    path='M-15 15 L-23 0 Q-28 -10 -21 -15 Q-17 -15 -13 -7 L-17 -23 Q-17 -31 -11 -30 L-5 -12 L-8 -27 Q-7 -35 -1 -30 L5 -12 L3 -24 Q5 -31 10 -24 L15 -7 Q23 -16 28 -10 L20 2 L20 16 Q5 24 -15 15 Z'
    if open_palm:path='M-22 12 L-34 1 Q-42 -8 -36 -12 Q-32 -13 -23 -5 L-28 -18 Q-28 -25 -23 -23 L-13 -8 L-15 -24 Q-12 -29 -8 -22 L0 -8 L1 -23 Q5 -26 8 -20 L13 -5 L21 -17 Q29 -17 25 -8 L18 13 Q-2 24 -22 12 Z'
    h.shape(path,SKIN,z,INK,2.2)
    h.line('M-13 -4 Q-5 -1 -2 7 M-5 -8 Q5 -3 8 6 M6 -7 Q14 -1 15 7','#6A432F',1,z+.1)

def bowl(d,x,y,z):
    d.shape([(x-48,y+5),(x-39,y+38),(x+44,y+38),(x+51,y+3)],'#AD8D51',z,INK,1.8)
    d.shape(f'M{x-42} {y+5} Q{x-38} {y-20} {x-8} {y-25} Q{x+27} {y-30} {x+43} {y-8} L{x+48} {y+5} Z','#D69744',z+.1,'#77512F',1.7)
    d.line(f'M{x-27} {y-7} Q{x-8} {y-19} {x+23} {y-10}','#F4BE73',1.8,z+.2)
    d.shape([(x-48,y+5),(x-11,y+10),(x+44,y+4),(x+44,y+38),(x-42,y+38)],'#C6A76D',z+.3,'#695135',1.6)
    d.line([(x-11,y+10),(x-5,y+36),(x+14,y+31),(x+44,y+38)],'#8F754C',1.5,z+.4)

def actor(frame):
    p=E.Draw('CLEANER_HATCH_NATIVE_ACTOR');d=Painter(p,lambda x,y:actor_transform(frame,x,y))
    # Long coat, torso, neckline, repaired elbow patch, and shoulder patch.
    d.shape('M535 231 Q577 222 603 249 Q646 278 664 357 Q683 433 678 552 L563 582 L529 469 L512 353 L500 278 Z','#6F4E2D',0,INK,6)
    d.shape('M507 274 Q525 273 539 302 L562 411 L534 450 L512 349 Z','#45414A',.2,INK,3)
    d.shape('M520 258 L540 246 Q558 282 566 306 Q554 336 535 312 Z',SKIN,.4,INK,3.2)
    d.shape('M552 235 Q582 230 605 257 Q590 253 582 275 L570 299 Z','#392A23',.6,None)
    d.shape('M590 265 L615 276 L631 321 L619 337 L603 320 Z','#222638',.8,'#463C31',1.1)
    for i in range(13):
        y=273+i*4.1;x=593+(y-273)*.28;d.line([(x-1,y),(x+3,y+2)],'#D9B36A',1.4,1.0)
    for path in ['M594 339 Q587 374 594 405','M632 416 L626 444','M579 454 L588 496','M646 479 L650 520','M557 318 Q552 330 555 340','M607 512 L622 517 L621 540 L606 538 Z']:
        d.line(path,'#49331F',1.3,1.1)
    # Mop remains a continuous diagonal under the supporting hand.
    d.line([(360,579),(490,260)],'#1C1925',15,3)
    d.line([(360,579),(490,260)],'#715634',9,3.1)
    for i in range(12):
        t=i/12;d.line([(363+126*t,572-309*t),(366+126*t,565-309*t)],'#C8A65C',7.5,3.2)
    tube(d,[(544,337),(527,456),(426,432)],[52,53,47],'#72502E',4,sw=3.8)
    d.shape('M501 414 L529 422 L530 467 L492 480 L485 450 Z','#AE8040',4.2,'#715831',1.5)
    for i in range(10):
        y=417+i*5.5;d.line([(494,y),(497,y+1.7)],'#D1AD71',1.1,4.3)
    d.ellipse(420,421,22,23,'#15131D',4.5,INK,2)
    hand(d,412,412,-13,5)
    # The active wrist follows the observed opening, rest, pickup and handoff.
    wx=key(frame,[(7904,325),(7905,327),(7906,363),(7907,400),(7909,427),(7919,427),(7921,466),(7924,493),(7928,423),(7932,388),(7935,382),(7940,382),(7943,350),(7945,324),(7947,352),(7951,415),(7953,426)])
    wy=key(frame,[(7904,291),(7905,291),(7906,298),(7907,339),(7909,414),(7919,414),(7921,488),(7924,521),(7928,477),(7932,454),(7935,451),(7940,451),(7945,458),(7947,457),(7951,428),(7953,417)])
    ex=key(frame,[(7904,422),(7909,498),(7924,570),(7933,498),(7945,473),(7953,497)])
    ey=key(frame,[(7904,373),(7909,477),(7924,463),(7933,493),(7945,488),(7953,478)])
    tube(d,[(566,271),(546,308),(ex,ey),(wx+12,wy+8)],[70,73,63,49],'#7B552E',6,sw=4)
    d.line([(553,313),(ex+13,ey-13)],'#52381F',1.5,6.1)
    if frame>=7909:
        d.shape([(ex-18,ey-24),(ex+8,ey-26),(ex+17,ey+19),(ex-16,ey+21)],'#A97C3C',6.2,'#70522B',1)
        for i in range(7):d.line([(ex-20,ey-20+i*6),(ex-15,ey-19+i*6)],'#D5B47D',1.2,6.3)
    angle=math.degrees(math.atan2(wy-ey,wx-ex))+88
    d.ellipse(wx+5,wy+4,25,19,'#15131D',7,INK,2)
    hand(d,wx,wy-7,angle,8,open_palm=frame>=7941 and frame<=7951)
    if 7923<=frame<=7945:
        bx=key(frame,[(7923,490),(7925,481),(7928,415),(7932,351),(7935,349),(7940,349),(7943,307),(7945,280)])
        by=key(frame,[(7923,540),(7925,525),(7928,464),(7932,426),(7935,424),(7940,424),(7945,431)])
        bowl(d,bx,by,9)
        if frame>=7930:
            for j in range(3):d.line([(bx-12+j*14,by-25),(bx-15+j*14,by-50),(bx-9+j*14,by-75)],'#DCC4A0',.65,9.6,alpha=.12)
    head(d,frame);p.flush();E.material_grain(p,['#6F4E2D','#7B552E','#72502E'],61,.02)

def build(frame):environment(frame);actor(frame)
