"""Authored native drop, gauge, chalk and chamber insert drawings."""
import math,random
from native import mix,path_points
from support import Draw,arc,chip,gradient,keyed,ease,clamp,lerp

def macro_background(d,f,second=False):
    gradient(d,'27253F','303653',(-300,-200,1260,740),48)
    rng=random.Random(665)
    for i in range(180):
        x=rng.uniform(-150,1110);y=rng.uniform(-100,650)
        chip(d,x,y,rng.uniform(9,46),mix('292B49','4D425B',rng.random()*.8),rng,rng.uniform(.5,1.5))
    zoom=keyed(f,[(1945,1),(1996,1.4),(2024,1.5)]) if not second else 1.25
    shift=(zoom-1)*-120
    for x in [200+shift,825+shift]:
        d.line([(x,-100),(x,680)],'20243D',3)
        for i in range(44):
            yy=i*15-50;chip(d,x+rng.uniform(-6,6),yy,rng.uniform(2,7),'796575',rng,1.1)
    d.path([(-200,126),(1200,133),(1200,190),(-200,188)],'25243C',None)
    d.path([(180+shift,185),(246+shift,185),(246+shift,390),(180+shift,390)],'27263F',None)
    for i in range(30):
        x=rng.uniform(-100,1000);y=rng.uniform(210,600)
        d.line([(x,y),(x+rng.uniform(7,50),y-rng.uniform(3,25))],'53536A',.65)
    lx=keyed(f,[(1945,150),(1956,145),(1976,118),(1996,15),(2024,-45)]) if not second else 110
    ly=keyed(f,[(1945,410),(1956,450),(1996,530),(2024,550)]) if not second else 560
    for r in range(55,10,-3):d.ellipse(lx,ly,r,r*1.1,mix('D4A935','30334D',(r/55)**.6),None)
    d.ellipse(lx,ly,39,48,'A49416',None)
    d.path([(lx-25,ly-40),(lx+19,ly-40),(lx+22,ly+24),(lx-27,ly+24)],'D8C927',None)
    d.line([(lx+18,ly-42),(lx+20,ly+38)],'49435A',4)
    d.line([(lx-42,ly+25),(lx+35,ly+25)],'454058',4)
    d.path([(lx-42,ly-45),(lx-29,ly-68),(lx+27,ly-63),(lx+46,ly-44)],'262840',None)
    if second:
        d.path([(-100,-120),(1100,-120),(1100,215),(-100,215)],'654D4D',None)
        for i in range(80):chip(d,rng.uniform(-100,1100),rng.uniform(-80,215),rng.uniform(10,54),mix('54434D','89634F',rng.random()),rng,2)
        d.line([(-80,97),(1100,210)],'282A3F',7)
        d.line([(550,-100),(618,221)],'292B43',9)
        d.path([(-100,217),(1100,217),(1100,261),(-100,261)],'262A43',None)
        if f==2170:
            # The source shows an exited drop as a soft vertical streak only.
            d.path([(514,313),(543,313),(543,800),(514,800)],'686879',None)
            d.ellipse(528.5,313,14.5,13,'686879',None)

def attached_drop(d,cx,cy,rx,ry,small=False):
    p=Draw(d.c,cx,cy,rx/100,ry/110)
    p.path('M -47 -120 L 45 -120 C 73 -89 98 -57 101 -11 C 105 51 69 100 7 110 C -43 115 -90 81 -97 31 C -102 -18 -79 -77 -47 -120 Z','66666F','343247',.55)
    p.ellipse(-23,14,74,96,'F0CEA2',None,angle=-.24)
    p.ellipse(2,8,82,94,None,'A1A9AE',2.7)
    arc(p,0,7,80,94,-1.25,.42,'D69B51',10)
    for a in [-1.25,.42]:p.ellipse(80*math.cos(a),7+94*math.sin(a),5.0,5.0,'D69B51',None,n=24)
    p.ellipse(-39,22,15.0,10,'F8F1E9',None,angle=.83)
    p.ellipse(-35,25,11,7,'FFFDF7',None,angle=.83)

def free_drop(d,x,y,rx,ry):
    p=Draw(d.c,x,y,rx/23,ry/25)
    p.ellipse(0,0,23,25,'6D6A78','2D2945',1.35,angle=-.16)
    p.ellipse(-4.7,-5,18.4,19.8,'F2D1A5',None,angle=.32)
    arc(p,0,1,17,18,.14,1.42,'DDA358',3.0,steps=32)
    p.ellipse(16.8,3.4,1.5,1.5,'DDA358',None,n=16)
    p.ellipse(2.6,18.8,1.5,1.5,'DDA358',None,n=16)
    p.ellipse(-6,-10,4.5,3.1,'FFFDF1',None,angle=-.7,n=32)

def macro_params(f):
    rx=keyed(f,[(1945,32),(1956,43),(1976,81),(1996,94),(2006,101),(2008,114),(2012,181),(2016,310),(2023,520),(2024,550)])
    ry=rx*keyed(f,[(1945,1.03),(1996,1.13),(2012,1.05),(2023,1.2)])
    cx=keyed(f,[(1945,499),(1996,493),(2012,487),(2023,491)])
    cy=keyed(f,[(1945,113),(1956,137),(1976,176),(1996,214),(2006,216),(2012,224),(2023,255)])
    return cx,cy,rx,ry

def macro_foreground(d,f):
    if f<=2024:
        cx,cy,rx,ry=macro_params(f)
        top=cy-1.09*ry
        d.path([(cx-rx*.95,-500),(cx+rx*.95,-500),(cx+rx*.72,top+ry*.25),(cx-rx*.76,top+ry*.25)],'4A3946',None)
        attached_drop(d,cx,cy,rx,ry)
    else:
        cx=529
        cy=keyed(f,[(2127,241),(2145,246),(2160,247.5),(2167,261),(2169,312),(2172,760)])
        r=keyed(f,[(2127,38),(2145,44),(2160,50),(2167,50),(2172,50)])
        d.path([(457,-250),(598,-250),(564,213),(494,213)],'403541','292940',.6)
        if f<2168:attached_drop(d,cx,cy,r,r*.88,True)
        elif f<=2169:
            # Last two attached frames: the neck narrows while the bulb descends.
            yy=289 if f==2168 else 313;top=195 if f==2168 else 191;half=10 if f==2168 else 5
            d.path(f'M {529-half} {top} L {529+half} {top} C 548 {top+27} 575 {yy-25} 574 {yy+9} C 572 {yy+34} 552 {yy+45} 529 {yy+45} C 502 {yy+44} 481 {yy+28} 483 {yy-4} C 484 {yy-30} 511 {top+24} {529-half} {top} Z','66666F','343247',.8)
            d.ellipse(516,yy,33,43,'F0CEA2',None,angle=-.23)
            arc(d,529,yy-3,31,38,-1.17,.65,'D69B51',5.3,steps=40)
            for a in [-1.17,.65]:d.ellipse(529+31*math.cos(a),yy-3+38*math.sin(a),2.65,2.65,'D69B51',None,n=20)
            d.ellipse(507,yy+1,5.3,10,'FFFDF7',None,angle=-.22,n=36)
        else:
            attached_drop(d,529,220,16,16.5,True)

def polygon_ring(d,x,y,r,inner,n,color,angle=-math.pi/2):
    outside=[(x+r*math.cos(angle+i*math.tau/n),y+r*math.sin(angle+i*math.tau/n)) for i in range(n)]
    inside=[(x+inner*math.cos(angle+i*math.tau/n),y+inner*math.sin(angle+i*math.tau/n)) for i in range(n)]
    for i in range(n):d.path([outside[i],outside[(i+1)%n],inside[(i+1)%n],inside[i]],color,None)

def emblem(d,x,y,s):
    p=Draw(d.c,x,y,s)
    polygon_ring(p,0,0,88,77,6,'603200')
    # Authored source emblem: M / mirrored K I K / open hexagon O.
    p.path([(-36,-23),(-36,-54),(-27,-63),(-13,-63),(0,-50),(13,-63),(27,-63),(36,-54),(36,-23),(19,-23),(19,-43),(0,-25),(-19,-43),(-19,-23)],'603200',None)
    p.path([(-58,-21),(-46,-21),(-46,-9),(-29,-22),(-17,-22),(-38,0),(-56,0)],'603200',None)
    p.path([(-58,2),(-38,2),(-17,24),(-29,24),(-46,10),(-46,25),(-58,25)],'603200',None)
    p.path([(58,-21),(46,-21),(46,-9),(29,-22),(17,-22),(38,0),(56,0)],'603200',None)
    p.path([(58,2),(38,2),(17,24),(29,24),(46,10),(46,25),(58,25)],'603200',None)
    p.path([(-12,-19),(12,-19),(12,-13),(6,-13),(6,17),(12,17),(12,23),(-12,23),(-12,17),(-6,17),(-6,-13),(-12,-13)],'603200',None)
    p.path([(-17,29),(17,29),(26,38),(26,53),(14,64),(2,64),(2,55),(13,55),(17,50),(17,42),(10,37),(-10,37),(-17,42),(-17,50),(-13,55),(-2,55),(-2,64),(-14,64),(-26,53),(-26,38)],'603200',None)

STENCIL={
 'G': [[(22,2),(6,2),(0,8),(0,30),(6,36),(22,36),(22,19),(12,19),(12,24),(17,24),(17,30),(7,30),(6,28),(6,10),(8,8),(22,8),(22,2)]],
 'x': [[(0,10),(5,8),(11,17),(18,8),(23,12),(16,23),(24,35),(18,38),(11,29),(5,38),(0,34),(7,23),(0,10)]],
 '1': [[(1,10),(11,0),(17,0),(17,38),(10,38),(10,10),(6,14),(1,10)]],
 '0': [[(5,0),(17,0),(23,7),(23,31),(17,38),(5,38),(0,31),(0,7),(5,0)],[(7,7),(7,31),(16,31),(16,7),(7,7)]]
}

def stencil(d,text,x,y,scale=1):
    cursor=x
    for ch in text:
        if ch==' ':cursor+=scale*10;continue
        p=Draw(d.c,cursor,y,scale)
        shapes=STENCIL[ch]
        p.path(shapes[0],'C1E4D6','091F22',1.5)
        if ch=='0':p.path(shapes[1],'9C867E','091F22',1.0)
        # Native gaps create the observed stencil interruptions.
        if ch in ('0','G'):p.path([(11,-2),(12.6,-2),(12.6,40),(11,40)],'A08A82',None)
        cursor+=scale*(26 if ch!='1' else 20)

def gauge(d,f):
    gradient(d,'A38C76','A58A85',(-200,-100,1160,640),50)
    rng=random.Random(2149)
    for i in range(55):
        x=rng.uniform(-80,1040);y=rng.uniform(-100,630);d.line([(x,y),(x+rng.uniform(-20,20),y+rng.uniform(10,39))],'8F7B73',rng.uniform(.5,1.1))
    cx,cy=480,keyed(f,[(2105,263),(2126,270)])
    r=keyed(f,[(2105,164),(2126,171)])
    d.path([(cx-130,cy+20),(cx+149,cy+34),(cx+189,660),(cx-200,660)],'927B85',None)
    d.path([(cx-6,cy+12),(cx+15,cy-7),(873,640),(814,640)],'201C32',None)
    d.ellipse(cx,cy,r,r,'B87500','41303C',1.1)
    for k in range(45,0,-1):
        rr=r*k/45;d.ellipse(cx,cy,rr,rr,mix('BC8005','9E5B00',(k/45)**2),None)
    p=Draw(d.c,cx,cy,r/171)
    rng=random.Random(2114)
    for i in range(56):
        a=rng.uniform(0,math.tau);rr=rng.uniform(25,145)
        chip(p,math.cos(a)*rr,math.sin(a)*rr,rng.uniform(8,29),mix('915000','C68A07',rng.random()),rng,1.2)
    for rad in [160,166,171]:arc(p,0,0,rad,rad,0,math.tau,'6A471F',.75)
    for a in range(0,360,9):
        t=math.radians(a);p.line([(161*math.cos(t),161*math.sin(t)),(169*math.cos(t),169*math.sin(t))],'6F4C31',.8)
    for a,b in [(3.7,3.96),(.7,.94)]:arc(p,0,0,164,164,a,b,'8C9490',3)
    emblem(d,cx,cy,r/171*1.15)
    for a in range(-30,390,20):
        ang=math.radians(a);rr=520;p1=(cx+rr*math.cos(ang),cy+rr*math.sin(ang));p2=(cx+(rr-25)*math.cos(ang),cy+(rr-25)*math.sin(ang));d.line([p1,p2],'312A3D',3)
    stencil(d,'G x100',65,keyed(f,[(2105,438),(2126,423)]),2.05)

GLYPHS={
 '2':'M 0 7 C 2 -3 16 -2 17 6 C 18 11 12 17 0 28 L 18 28',
 '0':'M 8 0 C -3 0 -2 28 8 29 C 20 29 20 0 8 0',
 'K':'M 1 0 L 1 29 M 18 0 L 1 16 L 19 29',
 'M':'M 0 29 L 1 0 L 11 20 L 21 0 L 23 29',
 '/':'M 2 29 L 15 0',
 'H':'M 1 0 L 1 29 M 20 0 L 20 29 M 1 15 L 20 15'
}

def chalk_path(d,p,seed=1,dissolve=0,reveal=1,color='E3E7DB'):
    rng=random.Random(seed)
    parts=p if not isinstance(p,str) else __import__('re').findall(r'[Mm][^Mm]*',p)
    if not isinstance(parts[0],str):parts=[parts]
    for part in parts:
        pts=path_points(part,16);lengths=[0]
        for a,b in zip(pts,pts[1:]):lengths.append(lengths[-1]+math.dist(a,b))
        total=lengths[-1]*reveal
        for i in range(max(0,int(total/.56))):
            t=i*.56;j=0
            while j<len(lengths)-2 and lengths[j+1]<t:j+=1
            q=(t-lengths[j])/(lengths[j+1]-lengths[j] or 1)
            x=lerp(pts[j][0],pts[j+1][0],q)+rng.uniform(-.8,.8)+rng.uniform(-5,5)*dissolve
            y=lerp(pts[j][1],pts[j+1][1],q)+rng.uniform(-.8,.8)+rng.uniform(-5,5)*dissolve
            if rng.random()<.16*dissolve:continue
            d.ellipse(x,y,rng.uniform(.75,1.6),rng.uniform(.65,1.35),mix(color,'9EA1A4',rng.random()*.35),None,n=8)

def chalk(d,f):
    if f<2207:return
    dis=clamp((f-2269)/12)
    reveal=clamp((f-2203)/6)
    chalk_path(d,'M 562 -30 L 560 112',887,dis,reveal)
    chalk_path(d,'M 551 102 L 560 116 L 569 103',888,dis,clamp((f-2208)/3))
    text='200 KM/H';x=600;y=108
    for i,ch in enumerate(text):
        if ch==' ':x+=13;continue
        p=Draw(d.c,x,y,1.5)
        local=GLYPHS[ch]
        parts=__import__('re').findall(r'[Mm][^Mm]*',local)
        r=clamp((f-2212-i*1.3)/7)
        for j,part in enumerate(parts):chalk_path(d,p.points(part),221+i*3+j,dis,r)
        x+=(24 if ch!='M' else 28)*1.5

def streaks(d,f,kind='zoom'):
    rng=random.Random(779)
    amount=1 if kind=='zoom' else .8
    for i in range(48):
        a=rng.uniform(0,math.tau);r=rng.uniform(110,510);length=rng.uniform(15,100)
        start=2010 if f<=2024 else 2025 if f<=2029 else 2092 if f<=2096 else 2173
        r+=max(0,f-start)*3.5
        x=480+math.cos(a)*r;y=270+math.sin(a)*r*.7
        xx=480+math.cos(a)*(r+length);yy=270+math.sin(a)*(r+length)*.7
        d.line([(x,y),(xx,yy)],mix('8E7B82','E3CBAE',rng.random()),rng.uniform(.25,1.1)*amount)

def impact(d,f):
    d.path([(-100,-100),(1060,-100),(1060,320),(-100,320)],'25233F',None)
    gradient(d,'696456','756E61',(-100,320,1060,650),24)
    cx,cy=485,422
    if f==2267:
        for k in range(28,0,-1):
            t=k/28;d.path([(cx-27*t,cy),(cx+27*t,cy),(cx+2,170)],mix('F4E4B4','716956',t),None)
    rng=random.Random(2267+f)
    authored=[(335,146,24,1),(244,214,16,1),(0,219,12,1),(120,296,11,1),(386,317,8,1),(604,215,7,1),(618,296,7,1),(960,110,5,1),(960,194,4,1),(960,299,5,1),(827,384,6,1),(238,288,6,0),(960,235,6,0),(0,371,7,0)]
    for ex,ey,w,light in authored:
        if f==2268:ey=cy+(ey-cy)*.62
        dx,dy=ex-cx,ey-cy;length=math.hypot(dx,dy);vx,vy=dx/length,dy/length
        d.path([(cx+vx*22,cy+vy*22),(ex-vy*w/2,ey+vx*w/2),(ex+vy*w/2,ey-vx*w/2)],'F1E5BC' if light else '1E1B34',None)
    for i in range(33):
        a=rng.uniform(0,math.pi);start=rng.uniform(22,75);length=rng.uniform(80,690);w=rng.uniform(.4,6)
        vx,vy=math.cos(a),math.sin(a)*.38
        tip=(cx+vx*start,cy+vy*start);end=(cx+vx*(start+length),cy+vy*(start+length))
        d.path([tip,(end[0]-vy*w/2,end[1]+vx*w/2),(end[0]+vy*w/2,end[1]-vx*w/2)],'F1E5BC' if i%4 else '1E1B34',None)
    d.ellipse(cx,cy,178,16,'BAB7A6','F2E9C9',1.5)
    d.ellipse(cx,cy+3,127,13,None,'F2E9C9',2)
    d.ellipse(cx,cy+6,68,12,'DFD8C1','F2E9C9',2)
    if f==2267:
        d.path([(cx-33,cy-5),(cx-7,cy-99),(cx-2,cy-100),(cx-7,cy-66),(cx-17,cy-17),(cx+7,cy-21),(cx+8,cy-84),(cx+20,cy-33),(cx+24,cy-79),(cx+20,cy-22),(cx+33,cy-6)],'29243F',None)
        d.path([(cx-4,cy-24),(cx+3,cy-147),(cx+14,cy-147),(cx+6,cy-25)],'F2E5BD',None)
    d.line([(cx-24,cy-1),(cx-16,cy+2),(cx-18,cy+6),(cx+1,cy+7),(cx-8,cy+11),(cx+2,cy+17),(cx+40,cy+20),(cx+42,cy+27)],'26223F',1.5)
    if f==2268:d.path([(cx-15,cy-2),(cx-40,cy-16),(cx+34,cy-16),(cx+14,cy-4),(cx+28,cy+3),(cx-20,cy+6)],'D8D2BD',None)
    for i in range(11):
        x=rng.uniform(120,780);d.line([(cx+(-1 if i%2 else 1)*25,cy+rng.uniform(-9,9)),(x,cy+rng.uniform(-20,17))],'242138',.7)
    chalk(d,f)

def residual(d,f):
    cx,cy=480,422
    d.ellipse(cx,cy,188,13,'8D8184','D3C9BB',.9)
    for p in [ [(60,430),(283,428),(466,423),(442,414)],[(152,410),(386,417),(466,420)],[(506,412),(493,421),(602,419),(707,405)],[(493,427),(623,433),(760,437)],[(493,427),(502,438),(505,445)],[(597,422),(771,424)] ]:d.line(p,'342C3D',1)
    chalk(d,f)
