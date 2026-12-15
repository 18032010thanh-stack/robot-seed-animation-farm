"""Native worn metal, gravity dial, water and chamber props; no image maps."""
import math,random
from drawing import Actor,INK
from common import pose,lerp,keyed,clamp,ease,mix,arc,gradient,chip,radial,bilinear,subquad

def stencil(d,text,x,y,s,color='353045'):
    # Small purpose-built glyph contours, avoiding external font dependencies.
    glyphs={
      '1':['M 7 1 L 7 29 L 12 29 L 12 0 L 10 0 Z','M 0 8 L 5 3 L 5 11 L 2 14 Z'],
      '0':['M 7 0 Q 0 1 0 9 L 0 21 Q 0 29 7 30 L 7 25 Q 5 24 5 20 L 5 10 Q 5 6 7 5 Z','M 9 0 Q 17 1 17 9 L 17 21 Q 17 29 9 30 L 9 25 Q 12 25 12 20 L 12 10 Q 12 6 9 5 Z'],
      'G':['M 7 0 L 7 5 L 4 8 L 4 23 L 8 26 L 12 26 L 12 20 L 8 20 L 8 15 L 17 15 L 17 30 L 6 30 L 0 25 L 0 6 Z','M 9 0 L 17 0 L 17 5 L 9 5 Z'],
      'M':['M 0 30 L 0 0 L 5 0 L 12 14 L 20 0 L 25 0 L 25 30 L 20 30 L 20 11 L 13 24 L 10 24 L 5 12 L 5 30 Z'],
      'i':['M 2 11 L 7 11 L 7 30 L 2 30 Z','M 2 2 L 7 2 L 7 7 L 2 7 Z'],
      'K':['M 0 0 L 5 0 L 5 12 L 16 0 L 23 0 L 10 14 L 24 30 L 17 30 L 5 17 L 5 30 L 0 30 Z'],
      'o':['M 10 8 Q 0 8 0 19 Q 0 30 10 30 Q 20 30 20 19 Q 20 8 10 8 L 10 13 Q 15 13 15 19 Q 15 25 10 25 Q 5 25 5 19 Q 5 13 10 13 Z'],
      'I':['M 0 0 L 18 0 L 18 5 L 12 5 L 12 25 L 18 25 L 18 30 L 0 30 L 0 25 L 6 25 L 6 5 L 0 5 Z'],
      'f':['M 7 30 L 7 14 L 2 14 L 2 9 L 7 9 L 7 6 Q 7 0 15 0 L 20 1 L 20 6 L 16 5 Q 12 5 12 9 L 18 9 L 18 14 L 12 14 L 12 30 Z']}
    widths={'1':14,'0':19,'G':19,'M':29,'i':12,'K':27,'o':23,'I':22,'f':23}
    for ch in text:
        a=pose(d,x,y,s)
        for p in glyphs.get(ch,[]):a.path(p,color,None)
        x+=widths.get(ch,18)*s

def hazard(d,q,count=12):
    d.path(q,'3B333A','4E4348',1)
    for i in range(count):
        u=i/count
        d.path([bilinear(q,u,1),bilinear(q,u+.055,1),bilinear(q,u+.11,0),bilinear(q,u+.055,0)],'B58A29',None)

def panel_wear(d,seed=33,ceiling=False):
    rng=random.Random(seed)
    for i in range(115):
        x=rng.uniform(-40,1000);y=rng.uniform(-30,590)
        chip(d,x,y,rng.uniform(4,21),rng.choice(['6A5552','755C54','84695B','5D4F53']),rng,rng.uniform(1.1,3))
    seams=[((-120,139),(846,-40)),((562,97),(940,644)),((-150,353),(1100,71))] if ceiling else [((-40,330),(1040,145)),((255,-30),(235,580)),((710,-40),(735,610))]
    for a,b in seams:
        d.line([a,b],'493A3F',6.8);d.line([(a[0]+4,a[1]+5),(b[0]+4,b[1]+5)],'8B7568',2.2)
        for i in range(28):
            t=rng.uniform(0,1);x=lerp(a[0],b[0],t);y=lerp(a[1],b[1],t)
            chip(d,x+rng.uniform(-14,14),y+rng.uniform(-15,15),rng.uniform(3,14),rng.choice(['BA8E6E','CB9E73','986B50','B27949']),rng,1.9)
            if i%7==0:chip(d,x,y,9,'9D4F23',rng,1.4)
    for i in range(28):
        x=rng.uniform(-20,980);y=rng.uniform(20,530)
        d.line([(x,y),(x+rng.uniform(20,90),y-rng.uniform(2,19))],rng.choice(['9B8174','A88E7C','51434B']),rng.uniform(.35,1.2))
    for i in range(16):
        x=rng.uniform(0,980);y=rng.uniform(-20,570)
        d.ellipse(x,y,8,2,'4D3E42',None,n=30);d.ellipse(x,y+2,8,2,'8A6D60',None,n=30)

def gauge_background(d,f):
    cool=ease((f-1036)/3)
    gradient(d,mix('5C4942','272638',cool),mix('453C40','151E35',cool))
    d.path([(-20,83),(970,-70),(978,41),(-20,185)],mix('3D3032','30283A',cool),'252132',4)
    d.path([(256,10),(724,-44),(753,542),(244,590)],mix('4B3939','242337',cool),'242132',4)
    for p in [[(-10,310),(960,159)],[(-10,329),(960,177)]]:d.line(p,'5B4A4B',2.1)
    hazard(d,[(-60,98),(227,50),(225,129),(-50,185)],11)
    hazard(d,[(750,-5),(1040,-35),(1033,43),(752,80)],11)
    rng=random.Random(401)
    for i in range(100):
        x=rng.uniform(-20,1000);y=lerp(317,160,x/960)+rng.uniform(-18,18)
        chip(d,x,y,rng.uniform(2,10),mix('9A8174','4C4D64',cool),rng,1.5)
    for x,y in [(271,526),(736,503),(271,49),(728,24)]:d.ellipse(x,y,11,12,'302638','40303B',2,n=40)

def gauge(d,f):
    sc=lerp(1,1.055,(f-1034)/19);a=pose(d,480,270,sc,0,(480,270))
    # Backplate and thick ochre bezel, with the native dial surface inset.
    a.ellipse(484,277,227,225,'171C30',None,n=144)
    a.ellipse(480,270,220,219,'CE9026','322534',2.5,n=144)
    a.ellipse(480,265,218,212,'E5AF3E',None,n=144)
    a.ellipse(480,270,187,187,'4B3D42',None,n=144)
    a.ellipse(480,270,183,184,'E4DCD2','534048',1.5,n=144)
    # Quiet native concentric pigment layers approximate the ivory light field.
    for i in range(30,0,-1):
        t=i/30;a.ellipse(466,246,158*t,158*t,mix('F0E5CC','E4DCD2',t),None,n=96)
    rng=random.Random(83)
    for i in range(20):
        ang=rng.uniform(0,math.tau);rr=rng.uniform(198,212)
        a.ellipse(480+math.cos(ang)*rr,270+math.sin(ang)*rr,rng.uniform(3,10),rng.uniform(2,5),rng.choice(['D29B34','E9B953','D19A31']),None,angle=ang,n=24)
    for j in range(31):
        ang=math.radians(135+j*9);r0=169 if j%5 else 152;r1=179
        if j in (1,2,3,4,6,7,8,9,21,22,23,24):continue
        a.line([(480+r0*math.cos(ang),270+r0*math.sin(ang)),(480+r1*math.cos(ang),270+r1*math.sin(ang))],'3C3045',2.0 if j%5==0 else 1.2)
    arc(a,480,270,154,154,math.radians(7),math.radians(46),'6489C4',5)
    stencil(a,'100',550,286,1.4,'38304E');stencil(a,'G',471,365,.9,'5C5066')
    a.ellipse(579,395,4.3,4.4,'D6A035','403446',1.5,n=32)
    angle=keyed(f,[(1034,135),(1035,135),(1036,138),(1037,202),(1038,405),(1039,404),(1040,405),(1053,405)])
    if f in (1037,1038):
        start=135 if f==1037 else 199;end=angle
        fan=[(480,270)]+[(480+174*math.cos(math.radians(lerp(start,end,i/50))),270+174*math.sin(math.radians(lerp(start,end,i/50)))) for i in range(51)]
        a.path(fan,'D0CBC5',None)
        arc(a,480,270,178,178,math.radians(start),math.radians(end),'FAF4E5',3)
    an=math.radians(angle);ux=math.cos(an);uy=math.sin(an);nx=-uy;ny=ux
    a.path([(480-32*ux+4*nx,270-32*uy+4*ny),(480-32*ux-4*nx,270-32*uy-4*ny),(480+8*ux-5*nx,270+8*uy-5*ny),(480+182*ux,270+182*uy),(480+7*ux+5*nx,270+7*uy+5*ny)],'31304C','29233B',1)
    a.ellipse(480,270,22,22,'AD7C27','302538',2,n=64)
    a.ellipse(477,266,17,17,'E9BB57',None,n=64);a.ellipse(480,270,5.5,5.5,'906321','4B352B',1.3,n=32)
    a.line('M 476 272 L 484 268','48302D',1.2)
    if 1038<=f<=1045:
        rng=random.Random(487)
        for i in range(9):
            xx=575+rng.uniform(-12,12)+(f-1038)*rng.uniform(-1,1);yy=390+rng.uniform(-9,10)+(f-1038)*rng.uniform(1,3)
            a.ellipse(xx,yy,1,2.4,'FFD16D',None,n=12)
    if 1038<=f<=1042:
        for i in range(28):
            an=math.tau*i/28+.1
            a.line([(480+240*math.cos(an),270+240*math.sin(an)),(480+650*math.cos(an),270+650*math.sin(an))],'7F8798',.45)

def nozzle_background(d,f):
    gradient(d,'5F4745','8A6555')
    panel_wear(d,33,True)

def droplet(d,x,y,rx,ry):
    d.ellipse(x,y-ry*.15,rx,ry,'9B958E','625464',.65,n=64)
    d.ellipse(x-rx*.1,y+ry*.2,rx*.83,ry*.77,'F4DFB3',None,n=64)
    arc(d,x+1,y-1,rx*.68,ry*.72,math.radians(220),math.radians(323),'F1C36C',2.2)
    d.ellipse(x-rx*.19,y+ry*.16,rx*.19,ry*.12,'FFFFEF',None,angle=.4,n=24)

def nozzle(d,f):
    d.path('M 418 -45 L 564 -50 L 564 86 Q 560 107 491 116 Q 418 114 418 86 Z','7C6059','604B60',1.5)
    d.path('M 418 -45 L 448 -45 L 447 92 Q 465 108 489 108 L 489 116 Q 418 114 418 86 Z','745B57',None)
    d.ellipse(491,87,73,34,'80655D','5D485C',1.4,n=88)
    d.path('M 444 88 Q 444 66 491 66 Q 540 66 540 88 L 511 232 Q 507 239 490 239 Q 474 238 471 232 Z','80655E','604A60',1.6)
    d.path('M 445 91 L 459 94 L 481 231 L 471 231 Z','745B56',None)
    d.ellipse(491,231,20,8,'6B5251','594359',1,n=40)
    if 1054<=f<=1069:
        t=(f-1054)/15;droplet(d,489,lerp(248,258,t),lerp(15,21,t),lerp(18,23,t))
    else:
        if f<=1113:
            yy=keyed(f,[(1110,252),(1111,252),(1112,254),(1113,282)])
            if f==1113:d.path('M 491 231 L 472 278 Q 489 290 506 278 Z','9B958E','625464',.65)
            droplet(d,489,yy,23,26)
        if f>=1114:droplet(d,491,235,8.1,7.7)

def poster(d):
    # The screen picture is authored geometry: sun, two clouds, hills and face.
    q=[(378,97),(578,81),(581,211),(376,221)]
    d.path([(367,88),(589,67),(596,225),(364,237)],'4E4048','51404B',3)
    d.path(q,'3798B1','786453',1.2)
    # Perspective warp makes each illustration contour live inside the glass.
    a=Actor(d,warp=lambda x,y:bilinear(q,x/200,y/140))
    for i in range(28):a.path([(0,i*5),(200,i*5),(200,i*5+5.1),(0,i*5+5.1)],mix('2B86A8','81CFD1',i/35),None)
    a.path('M 0 102 Q 35 80 84 96 Q 133 94 154 91 Q 184 92 200 98 L 200 140 L 0 140 Z','54AA3C',None)
    a.path('M 0 119 Q 54 94 103 111 Q 164 92 200 98 L 200 140 L 0 140 Z','359F38',None)
    a.ellipse(106,89,18,18,'EFA500',None,n=64)
    a.ellipse(101,86,3.7,5.3,'FFF9CE',None,n=32);a.ellipse(112,86,3.6,5.3,'FFF9CE',None,n=32)
    a.ellipse(102,87,1.5,2.2,'3C392C',None,n=24);a.ellipse(112,87,1.5,2.2,'3C392C',None,n=24)
    a.path('M 102 95 Q 106 99 111 95 Q 108 102 104 100 Z','755329',None)
    a.ellipse(29,31,14.5,17,'E9D325',None,n=64)
    for i in range(12):
        an=math.tau*i/12;a.line([(29+19*math.cos(an),31+20*math.sin(an)),(29+25*math.cos(an),31+27*math.sin(an))],'E5CB27',1.7)
    a.ellipse(24,29,1.2,1.8,'7A5D2B',None,n=20);a.ellipse(32,27,1.3,1.8,'7A5D2B',None,n=20)
    a.line('M 23 35 Q 29 41 35 34','7A5D2B',1.5)
    for cx,cy,ss in [(61,41,.7),(149,32,1)]:
        a.ellipse(cx-10*ss,cy,10*ss,9*ss,'DFEDDC',None,n=32);a.ellipse(cx+1*ss,cy-5*ss,12*ss,12*ss,'DFEDDC',None,n=32);a.ellipse(cx+13*ss,cy,9*ss,9*ss,'DFEDDC',None,n=32)
    a.path('M 0 16 L 17 31 L 98 140 L 61 140 L 0 59 Z',mix('B9D8CB','6CABAA',.4),None)
    a.path('M 0 9 L 4 13 L 115 140 L 111 140 Z','8DC4B5',None)
    for p in ['M 83 53 L 79 60','M 91 47 L 88 53','M 132 52 L 134 60']:a.line(p,'E3F0DB',1.5)
    d.ellipse(369,229,2,2,'9F8C61',None,n=20);d.ellipse(588,216,1.5,1.5,'9F8C61',None,n=20)

def chamber_wide(d,f):
    gradient(d,'343145','514755')
    rng=random.Random(292)
    # The front wall is partitioned into real metal panels with seams and bolts.
    for row in range(4):
        for col in range(9):
            x0=175+col*91;y0=-50+row*116-col*1.9
            q=[(x0,y0),(x0+91,y0-2),(x0+91,y0+116),(x0,y0+118)]
            d.path(q,rng.choice(['4C4655','514A58','554B58','454452']),'34303F',1)
            for i in range(26):
                xx=rng.uniform(x0,x0+91);yy=rng.uniform(y0,y0+116)
                chip(d,xx,yy,rng.uniform(1.4,6),rng.choice(['575260','59505D','403B4B','685B66']),rng,1.3)
            for i in range(15):
                xx=x0+i*6.1;yy=y0+116+rng.uniform(-1.8,1.8)
                chip(d,xx,yy,rng.uniform(1,2.9),'AA9186',rng,1.8)
            for i in range(6):
                xx=x0+rng.uniform(3,87);yy=y0+rng.uniform(9,100)
                d.line([(xx,yy),(xx+1,yy+rng.uniform(10,45))],'6E4D40',rng.uniform(1,2.4))
    d.path([(-60,65),(180,183),(174,414),(-80,410)],'655452','383341',1.2)
    for y in [104,218,327,409]:d.line([(-40,y-50),(178,y)],'342E3C',1.2)
    for x in [0,78,149]:d.line([(x,25),(x-8,416)],'39313E',1.3)
    for i in range(160):
        chip(d,rng.uniform(-30,175),rng.uniform(112,414),rng.uniform(1,7),rng.choice(['806C65','9D8070','5F4C51']),rng,1.3)
    # Main corner seam, scuffed vertical uprights and pipe hangers.
    for x in [174,270,592,713,804,900]:
        d.path([(x-4,-30),(x+4,-30),(x+4,416),(x-4,416)],'423A48','322D3D',.7)
        for y in range(5,420,30):d.ellipse(x,y,1.4,1.6,'9D8478',None,n=12)
    # Left service window with bevelled thickness and two small floor steps.
    d.path([(-55,199),(85,225),(83,325),(-56,321)],'A07F63','3D3341',2)
    d.path([(-50,215),(71,237),(69,308),(-48,302)],'3D3543','5D4B4C',2)
    d.path([(-20,219),(60,239),(60,305),(-15,302)],'665B5D','3C3342',1.4)
    d.path([(-50,416),(68,420),(190,417),(189,425),(-50,444)],'D38227','5E3D38',1.2)
    d.path([(-40,421),(67,423),(68,432),(-39,437)],'BE6F23','5B3C38',1)
    # The picture and faded paint mark are visible source landmarks.
    poster(d)
    stencil(d,'MiKoIf',609,223,.60,'82717D')
    hazard(d,[(597,252),(710,249),(710,259),(597,265)],12)
    d.ellipse(765,248,11,10,'9B8A89','4A3B4D',1.8,n=48)
    d.line('M 765 248 L 758 251','49404C',2.5)
    # Electrical conduit includes three parallel bends, not a single line.
    for off in (0,2,4):
        d.line([(791+off,-30),(803+off,286),(796+off,293),(609,298+off)],'797078',.75)
    # Long olive horizontal pipe and its valve, with shadow below it.
    d.line([(176,336),(837,328)],'3B3544',9)
    d.line([(176,328),(837,320)],'2B353C',9)
    d.line([(176,327),(837,319)],'687453',6)
    d.line([(176,325),(837,317)],'87926D',1.1)
    for x in [300,527,779]:
        y=327-(x-176)/661*8;d.path([(x-3,y-7),(x+3,y-7),(x+3,y+8),(x-3,y+8)],'4D494C','2D303B',1)
    d.ellipse(701,322,15,15,None,'383743',3,n=44)
    d.line('M 690 311 L 712 333','383743',2);d.line('M 690 333 L 712 311','383743',2)
    # Orange hanging towel, source-specific folded lower edge and vertical pleats.
    d.path('M 379 322 L 419 321 L 419 334 L 423 335 L 421 371 L 410 373 L 401 378 L 390 374 L 379 374 Z','4B424D',None)
    d.path('M 377 320 L 419 320 L 419 333 L 422 334 L 420 369 L 409 372 L 400 375 L 389 371 L 377 372 Z','E28517','5B4848',1)
    for x in [381,385,390,396,402,409,416]:d.line([(x,321),(x,370+(4 if x==402 else 0))],'936128',.7)
    d.line('M 378 322 L 378 370','FFB64B',1)
    # Work bench with angled steel supports, small block and a ribbed tin cup.
    d.path('M 226 380 L 362 380 L 362 386 L 224 386 Z','987B67','4B3C4C',1)
    for p in ['M 234 386 L 249 407 L 249 416 L 245 416 L 230 389 Z','M 345 386 L 351 412 L 352 417 L 347 417 L 337 387 Z']:
        d.path(p,'685862','413744',1)
    d.path('M 248 379 L 248 375 L 286 375 L 286 379 Z','8F7663','51404B',.8)
    d.path('M 317 370 L 327 370 L 327 379 L 317 379 Z','58928F','37444C',.8)
    for x in [320,323,326]:d.line([(x,371),(x,377)],'84B3AB',.7)
    # Lower wall vent and thin right-side shelf are present in the empty shot.
    d.path('M 728 353 L 765 353 L 766 393 L 729 393 Z','79716B','3B3443',1.5)
    d.path('M 732 358 L 761 358 L 762 389 L 733 389 Z','272837','9B8D7D',1)
    d.line('M 870 375 L 1020 375','302B3B',5)
    d.line('M 951 377 L 951 427','38303F',3)
    # Hand-drawn wall doodles and tally marks, from the observed left wall.
    d.ellipse(107,315,6,8,None,'B38D27',.8,n=28)
    for i in range(10):
        a=math.tau*i/10;d.line([(107+9*math.cos(a),315+11*math.sin(a)),(107+12*math.cos(a),315+14*math.sin(a))],'B38D27',.6)
    d.path('M 125 339 L 125 326 L 132 317 L 139 328 L 138 339 Z',None,'A76B28',.8)
    for yy in range(351,404,7):
        for xx in range(85,141,6):
            d.line([(xx,yy),(xx-1,yy+4)],'C29C80',.5);d.line([(xx-2,yy+2),(xx+2,yy+1)],'C29C80',.5)
    # Floor geometry with correct low eye height, wide rings and local cracking.
    d.path([(-40,415),(736,418),(960,435),(1050,625),(-40,625)],'77625E','49404B',1.2)
    for i in range(20):
        yy=418+i*10.5;d.path([(-50,yy),(1040,yy+13),(1040,yy+24),(-50,yy+11)],mix('897264','504954',i/25),None)
    for x in range(-200,1250,96):d.line([(480+(x-480)*.36,420),(x,610)],'A28B7C',.45)
    for yy in [432,455,490,535,590]:d.line([(-60,yy),(1020,yy+8)],'A48D7D',.55)
    for r in [80,130,195,270,360]:d.ellipse(307,486,r,r*.19,None,'C9AC8D',.85,n=120)
    d.ellipse(169,484,75,13,None,'4C3C40',1.8,n=100)
    for p in ['M 96 482 L 77 472 L 37 473 L -20 462','M 112 488 L 132 506 L 118 521 L 72 547','M 220 480 L 257 461 L 276 455 L 280 447','M 225 486 L 246 500 L 305 504 L 334 512','M 180 489 L 187 499 L 177 501 L 185 514']:
        d.line(p,'443741',1.2)
    for i in range(50):
        xx=rng.uniform(227,352);yy=rng.uniform(470,491)
        d.line([(xx,yy),(xx+rng.uniform(1,5),yy+rng.uniform(-2,2))],'574640',.8)
    if f>=1124:d.ellipse(307,477,lerp(9,20,ease((f-1124)/16)),3,'535461','443C4B',.6,n=56)
    # Native drifting flecks become visible in the cold settled room.
    if f>1123:
        for i in range(25):
            xx=rng.uniform(70,890);yy=(rng.uniform(-10,270)+(f-1120)*rng.uniform(.6,2))%290
            d.ellipse(xx,yy,rng.uniform(.6,1.6),rng.uniform(.6,1.5),'C8C5B5',None,n=12)

def draw_room_background(c,f):
    if 1034<=f<=1053:gauge_background(c,f)
    elif 1054<=f<=1069 or 1110<=f<=1119:nozzle_background(c,f)
    elif 1120<=f<=1140:chamber_wide(c,f)

def draw_room_props(c,f):
    if 1034<=f<=1053:gauge(c,f)
    elif 1054<=f<=1069 or 1110<=f<=1119:nozzle(c,f)

