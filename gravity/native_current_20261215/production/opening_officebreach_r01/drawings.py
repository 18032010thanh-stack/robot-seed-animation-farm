"""Native authored actors, debris, camera-view city and graphic impact.

Every contour is a semantic shape authored after private source inspection.
No source raster, generated image, texture or frame is read by production.
"""
import math,random
from native import mix
from support import Draw,keyed,ease,lerp,clamp,gradient,chip
from face_art import medium_hero,smile_actor,arching_hero,front_flying_hero

INK='25243B'

class GhostDraw(Draw):
    def path(self,p,fill=None,stroke=INK,width=1,closed=True):
        if fill is not None:fill=mix(fill,'514C60',.79)
        if stroke is not None:stroke=mix(stroke,'514C60',.86)
        return super().path(p,fill,stroke,width,closed)

def cloud(d,x,y,s,color):
    q=Draw(d.c,x,y,s)
    q.path('M -220 45 Q -208 19 -170 23 Q -160 -3 -123 11 Q -114 -27 -79 -13 Q -65 -43 -33 -21 Q -10 -58 24 -36 Q 57 -58 78 -27 Q 106 -39 127 -13 Q 160 -25 182 7 Q 219 10 220 43 Q 166 70 106 64 Q 61 91 18 70 Q -29 85 -72 68 Q -143 82 -220 45 Z',color,None)

def office_debris(d,f,low=False):
    if not low and f<1840:return
    if low and f<1878:return
    start=1878 if low else 1840
    rng=random.Random(809 if low else 733)
    age=f-start
    center=(480,238) if low else (keyed(f,[(1840,470),(1847,505),(1855,555),(1862,580)]),keyed(f,[(1840,320),(1847,260),(1855,150),(1862,118)]))
    # Reproducible moving fragments, with a coherent ballistic fan, not noise per frame.
    for i in range(36 if low else 54):
        born=rng.randrange(0,7);t=age-born
        a=rng.uniform(-math.pi,0);v=rng.uniform(3,15);r=rng.uniform(2,9)
        if t<0:continue
        x=center[0]+math.cos(a)*v*t*.72;y=center[1]+math.sin(a)*v*t+.38*t*t
        if not -60<x<1020 or not -70<y<600:continue
        q=Draw(d.c,x,y,1,angle=t*.12+i)
        q.path([(-r,-r*.45),(r*.65,-r*.7),(r,r*.32),(-r*.35,r)],rng.choice(['636B8D','B9B5BE','777C9C','3B486A']),INK,.55)
        q.line([(-r,-r*.45),(r,r*.32),(-r*.35,r)],'303B59',.4)
    if not low and 1840<=f<=1847:
        a=clamp((f-1839)/3);r=25+age*11
        for j in range(17):
            an=math.tau*j/17+.18;rr=r*(1 if j%2 else .6)
            d.path([(center[0]+math.cos(an-.016)*rr*.45,center[1]+math.sin(an-.016)*rr*.45),(center[0]+math.cos(an)*rr*2,center[1]+math.sin(an)*rr*2),(center[0]+math.cos(an+.016)*rr*.45,center[1]+math.sin(an+.016)*rr*.45)],'CFD2D0',None)
    if low:
        for i in range(7):
            x=440+i*12+math.sin(i*3)*8;y=keyed(f,[(1878,620),(1884,310)])+i*9
            d.path([(x-1,y+55),(x+1,y-60),(x+3,y+55)],'B0B5CB',None)

def low_feet(d,f,anchor):
    # The opening and feet share the same projected world anchor.
    x,y=anchor;q=Draw(d.c,x,y)
    q.path('M -14 -2 L -3 1 L -5 24 L -8 46 L -16 49 L -20 43 L -19 27 Z','ECEBE7',INK,1)
    q.path('M -12 1 L -7 2 L -10 24 L -11 42 L -18 45 L -17 28 Z','B9B3CB',None)
    q.path('M 2 2 L 15 5 L 17 28 L 15 50 L 8 54 L 4 48 L 4 28 Z','E9E8E4',INK,1)
    q.path('M 10 5 L 15 6 L 17 28 L 15 49 L 11 50 L 10 27 Z','B6AEC8',None)
    q.line([(-17,31),(-7,34)],'C8AC65',2.4);q.line([(5,34),(16,34)],'C8AC65',2.4)
    q.path('M -17 47 L -8 46 L -9 54 L -20 60 L -27 59 L -26 56 Z','E4E2E5',INK,.8)
    q.path('M 7 51 L 14 50 L 18 57 L 17 63 L 11 66 L 6 63 L 5 58 Z','DEDCE4',INK,.8)
    q.line('M -26 57 L -20 57 L -10 52 M 6 59 L 14 60 L 17 57','9290A9',.7)

def blue_panes(d,f):
    t=ease((f-1885)/17);gradient(d,'17203F','11172F')
    # Slanted window transom and pillars match the low camera angle behind the face.
    x=lerp(240,170,t);w=lerp(48,55,t)
    d.path([(x-10,-120),(x+w,-120),(x+w+5,650),(x-20,650)],'292A40',None)
    d.path([(845,-120),(885,-120),(925,650),(878,650)],'292A40',None)
    y=lerp(248,258,t)
    d.path([(-100,y+5),(1060,y-75),(1060,y+6),(-100,y+65)],'292A40',None)
    d.line([(-50,y+59),(1010,y+2)],'32334D',1.4)
    rng=random.Random(786)
    for i in range(48):
        xx=x+rng.uniform(-8,w);yy=rng.uniform(-80,620);rr=rng.uniform(1,4)
        d.path([(xx,yy),(xx+rr*3,yy+rr),(xx+rr*2,yy+rr*2),(xx,yy+rr)],rng.choice(['20263B','36354A','23253A']),None)
    for i in range(18):
        xx=rng.uniform(-50,1010);yy=y+30-(xx/960)*62
        d.line([(xx,yy),(xx+rng.uniform(8,45),yy-9)],'343448',.9)

def impact(d,f):
    inv=f==1905;bg='D5CCB2' if inv else'202233';fg='25273B' if inv else'F0E6CC'
    d.path([(-200,-200),(1160,-200),(1160,740),(-200,740)],bg,None)
    cx,cy=489+(f-1903)*18,407-(f-1903)*8
    rng=random.Random(1903)
    for j in range(78):
        a=math.tau*j/78+rng.uniform(-.025,.025);r=rng.uniform(55,210);R=rng.uniform(650,1200);w=rng.uniform(.0004,.0035) if j%5 else rng.uniform(.006,.017)
        d.path([(cx+math.cos(a)*r,cy+math.sin(a)*r),(cx+math.cos(a-w)*R,cy+math.sin(a-w)*R),(cx+math.cos(a+w)*R,cy+math.sin(a+w)*R)],fg,None)
    # Distinct upward head, trapezius, bent elbows, compressed abdomen and skirt.
    q=Draw(d.c,(f-1903)*10,-(f-1903)*10)
    q.path('M 542 156 Q 547 140 563 143 Q 582 145 590 161 Q 599 184 584 204 L 574 214 L 572 221 L 585 238 Q 617 225 650 234 Q 700 230 723 250 Q 741 265 742 287 Q 742 315 728 339 L 718 346 L 717 357 L 729 371 Q 738 379 730 387 Q 726 392 718 386 L 713 379 L 712 398 Q 711 410 704 410 L 698 405 Q 695 414 689 410 L 682 407 Q 677 405 677 393 Q 670 390 674 381 L 684 354 L 681 336 L 681 309 L 680 292 L 616 295 L 603 344 L 597 397 L 586 437 L 590 460 L 573 563 L 510 563 L 499 520 L 470 564 L 401 564 L 439 472 L 469 416 L 469 401 L 471 389 L 463 358 L 460 312 L 457 285 L 449 285 L 438 311 L 427 326 L 419 327 L 412 347 L 410 356 Q 415 361 408 368 L 403 374 L 392 379 Q 384 380 386 370 Q 380 366 387 359 L 397 348 L 401 319 L 403 285 Q 405 264 424 250 L 448 238 Q 469 227 487 234 L 500 236 L 516 223 L 526 215 L 521 208 L 520 201 L 530 180 L 537 168 Z','F0E6CC','25273B' if inv else None,1.2)
    q.ellipse(552,171,6.5,10.5,'1C1D2A',None,n=48)
    q.ellipse(553.5,166.8,2,2.7,'FEF8E6',None,n=24)
    q.line([(542,155),(564,161)],'1C1D2A',2.5)
    q.path([(488,385),(491,405),(509,411),(491,414),(486,431),(485,415),(469,409),(485,407)],'25273B' if inv else'FAF0D8',None)

def flight_sky(d,f):
    t=clamp((f-1906)/12);gradient(d,'26384F','4C6777')
    cloud(d,770,15-t*100,.9,'25384D');cloud(d,90,470,.8,'33465D')
    cloud(d,860,65-t*80,.35,'90776E');cloud(d,320,-180+t*220,.75,'34475B')
    # A changing wall projection carries the camera orbit independently of actor scale.
    if f<=1913:
        u=clamp((f-1906)/7)
        a=(lerp(-200,-250,u),lerp(-200,180,u));b=(lerp(700,5,u),lerp(-180,180,u));c=(lerp(810,440,u),740);e=(-250,740)
        d.path([a,b,c,e],'514C60',None)
        for j in range(25):
            v=j/24
            top=(lerp(a[0],b[0],v),lerp(a[1],b[1],v));bot=(lerp(e[0],c[0],v),740)
            d.line([top,bot],mix('3C3B52','716D80',.3+v*.3),1.7 if j%3 else 3)
        for j in range(32):
            v=j/31
            l=(lerp(a[0],e[0],v),lerp(a[1],740,v));r=(lerp(b[0],c[0],v),lerp(b[1],740,v))
            d.line([l,r],'45465E',.9)
        for j in range(6):
            v=(j+.5)/7
            d.line([(lerp(a[0],b[0],v),lerp(a[1],b[1],v)),(lerp(e[0],c[0],v),740)],'60566B',9)
    if 1909<=f<=1916:
        q=Draw(d.c,(f-1912)*-9,0)
        q.line('M 744 -20 L 742 14 L 731 32 L 714 47 L 708 68 L 676 84 L 691 102 L 648 120 L 653 137 L 635 155 L 637 173 L 620 190','B5CEE3',2.4)
        q.line('M 744 -20 L 742 14 L 731 32 L 714 47 L 708 68 L 676 84 L 691 102 L 648 120 L 653 137 L 635 155 L 637 173 L 620 190','E7EBF2',.7)
    rng=random.Random(732)
    for j in range(50):
        a=rng.uniform(0,math.tau);r=rng.uniform(170,700);length=rng.uniform(15,100);cx,cy=480,245
        d.line([(cx+math.cos(a)*r,cy+math.sin(a)*r),(cx+math.cos(a)*(r+length),cy+math.sin(a)*(r+length))],rng.choice(['718795','657B8A','577181']),rng.uniform(.25,.8))

def roof_sky(d,f):
    t=ease((f-1919)/25);gradient(d,'2C4052','3C5865')
    # Large observed storm masses; warm openings and the diagonal searchlight.
    d.path([(430,94),(604,-80),(950,-80),(558,180)],'64798A',None)
    cloud(d,820,259+t*70,1.02,'283A50');cloud(d,738,407+t*70,1.0,'354B60')
    d.path('M 697 262 Q 714 253 724 267 Q 735 281 757 271 Q 793 250 831 265 Q 849 286 817 292 L 754 296 L 713 283 Z','9F8170',None)
    d.path('M 625 396 Q 657 365 704 356 Q 752 342 745 365 Q 736 400 703 419 Q 655 444 625 424 Z','A08373',None)
    d.path('M 553 392 L 568 380 L 583 391 L 594 385 L 630 420 L 604 437 L 576 434 Z','A78973',None)
    cloud(d,257,452+t*80,.59,'293D53')
    d.line('M 134 457 Q 150 425 181 420 Q 191 398 217 399 Q 229 389 237 405 Q 243 418 252 414 Q 283 397 309 403','B7CADA',2.5)
    # Persistent building at the right, with perspective roof and window rhythm.
    x=lerp(820,850,t)
    d.path([(x,104),(970,62),(980,570),(x+45,570)],'584D61','313A56',1)
    d.path([(x-6,102),(895,-8),(990,-8),(990,68),(x+8,123)],'244752','273A4E',1)
    d.path([(x+10,322),(990,287),(990,570),(x+45,570)],'493344','2C3045',1)
    for row in range(4):
        for col in range(3):
            xx=x+33+col*43+row*2;yy=326+row*65-col*9
            d.path([(xx,yy),(xx+23,yy-5),(xx+25,yy+33),(xx+2,yy+37)],'B2AFAD','32394E',1)
            d.path([(xx+3,yy+2),(xx+20,yy-1),(xx+22,yy+29),(xx+5,yy+32)],'2E3B48',None)
    for yy in [105,321]:d.path([(x-9,yy),(1000,yy-45),(1000,yy-36),(x-8,yy+8)],'4E536D','2D334E',.8)
    rng=random.Random(912)
    for j in range(55):
        x=rng.uniform(-20,980);y=rng.uniform(-20,560)+t*rng.uniform(-20,15);r=rng.uniform(.7,1.8)
        d.ellipse(x,y,r*2.4,r*2.4,'5C7380',None,n=16);d.ellipse(x,y,r*.7,r*.7,'C0C6C3',None,n=16)

def background(d,f):
    if f<=1902:blue_panes(d,f)
    elif f<=1905:impact(d,f)
    elif f<=1918:flight_sky(d,f)
    else:roof_sky(d,f)

def flight_actor(d,f):
    # Shaft endpoints are manually authored projection landmarks. Geometry carries
    # its changing width, ridges and concrete end continuously across the orbit.
    if f<=1908:
        arching_hero(GhostDraw(d.c,20+(f-1906)*5,100+(f-1906)*12,.94))
    bx=keyed(f,[(1906,447),(1909,369),(1912,280),(1913,-50),(1914,180),(1915,265),(1918,405)])
    by=keyed(f,[(1906,630),(1909,640),(1912,610),(1913,480),(1914,242),(1915,182),(1918,205)])
    tx=keyed(f,[(1906,482),(1909,526),(1912,526),(1913,494),(1914,475),(1915,470),(1918,489)])
    ty=keyed(f,[(1906,122),(1909,126),(1912,154),(1913,250),(1914,263),(1915,265),(1918,306)])
    w=keyed(f,[(1906,22),(1912,13),(1915,15),(1918,13)])
    dx,dy=tx-bx,ty-by;length=math.hypot(dx,dy);nx,ny=-dy/length,dx/length
    d.path([(bx+nx*w,by+ny*w),(tx+nx*w*.5,ty+ny*w*.5),(tx-nx*w*.5,ty-ny*w*.5),(bx-nx*w,by-ny*w)],'6C7185','7E899B',.8)
    for v in [-.72,0,.72]:d.line([(bx+nx*w*v,by+ny*w*v),(tx+nx*w*.5*v,ty+ny*w*.5*v)],'B3BAC8',.6)
    if f>=1913:
        s=keyed(f,[(1913,1.7),(1914,1.55),(1915,1.45),(1918,1.15)]);q=Draw(d.c,bx,by,s,angle=math.atan2(dy,dx)+math.pi/2)
        q.path('M -65 -45 L 45 -63 L 74 -19 L 61 40 L -52 43 L -78 8 Z','484A63','252D48',1.5)
        q.path('M -65 -45 L 45 -63 L 25 -19 L -78 8 Z','777489','34384F',1)
        q.path('M 45 -63 L 74 -19 L 61 40 L 25 -19 Z','313D59','30334F',1)
        for j in range(6):
            xx=-48+j*19;q.line([(xx,36),(xx-5,52),(xx+9,55)],'252D45',2)
        for a,b in [((-64,-43),(-7,-4)),((-7,-4),(25,-19)),((-7,-4),(-34,41)),((25,-19),(45,-60))]:q.line([a,b],'31364F',.7)
        if f<=1915:
            vx,vy=dx/length,dy/length
            for v in [-.72,0,.72]:d.line([(bx-vx*180+nx*w*v,by-vy*180+ny*w*v),(tx+nx*w*.5*v,ty+ny*w*.5*v)],'A5AFBE',.75)
    if f<=1913:
        s=keyed(f,[(1906,1),(1909,.62),(1912,.34),(1913,.29)])
        angle=math.radians(keyed(f,[(1906,0),(1909,-18),(1912,-58),(1913,-18)]))
        cx=keyed(f,[(1906,450),(1912,486),(1913,463)]);cy=keyed(f,[(1906,235),(1912,215),(1913,258)])
        x=cx-s*(450*math.cos(angle)-235*math.sin(angle));y=cy-s*(450*math.sin(angle)+235*math.cos(angle))
        q=Draw(d.c,x,y,s,angle=angle);arching_hero(q)
    else:
        s=keyed(f,[(1914,.70),(1918,.62)]);cx=keyed(f,[(1914,459),(1915,450),(1918,480)]);cy=keyed(f,[(1914,265),(1915,266),(1918,295)])
        front_flying_hero(Draw(d.c,cx,cy,s,angle=math.radians(keyed(f,[(1914,-38),(1918,0)]))))
    # Thin white paper/metal chips remain distinct from the actor's silhouette.
    rng=random.Random(625)
    for i in range(7):
        x=rng.uniform(80,870)+(f-1906)*rng.uniform(-4,4);y=rng.uniform(30,490)-(f-1906)*4
        q=Draw(d.c,x,y,1,angle=i*.7+f*.03)
        q.path([(-7,0),(1,-2),(12,1),(1,2)],'D3D7E4','7D879F',.35)

def foreground(d,f):
    if f<=1902:medium_hero(d,f)
    elif f<=1905:return
    elif f<=1918:flight_actor(d,f)
    else:
        smile_actor(d,f)
        rng=random.Random(653)
        for j in range(4):
            x=(rng.uniform(-60,980)+(f-1919)*9)%1100-60;y=rng.uniform(160,540)-(f-1919)*5
            q=Draw(d.c,x,y,1,angle=(f-1919)*.10+j)
            q.path([(-10,-3),(10,-2),(9,4),(-8,3)],'DADCD8','2E3247',1.1)
