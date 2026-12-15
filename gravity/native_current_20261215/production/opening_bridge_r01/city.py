"""Manually staged native city projections, crowd silhouettes and cracked stone."""
import math,random
from drawing import Actor,INK
from common import pose,lerp,ease,keyed,clamp,mix,bilinear,subquad,gradient,chip,drifting_dust,arc

def glass_quad(d,q,cols,rows,seed=1,lit=.2,light=None):
    rng=random.Random(seed);d.path(q,'343B53','222438',1.5)
    pal=light or ['F2D591','BBBDAD','BBD6D9','BEA880','82A1B6','C7BEF1']
    for r in range(rows):
        for col in range(cols):
            u=(col+.11)/cols;v=(r+.12)/rows;u1=(col+.85)/cols;v1=(r+.85)/rows
            color=rng.choice(pal) if rng.random()<lit else rng.choice(['1B2B43','27354C','31445B','25304A','34465C'])
            d.path(subquad(q,u,v,u1,v1),color,None)
            if col%5==0 and r%7==0:
                d.path(subquad(q,u,v,u+.045/cols,v1),'577081',None)
    for u in [i/cols for i in range(cols+1)]:d.line([bilinear(q,u,0),bilinear(q,u,1)],'555264',.5)
    for v in [i/rows for i in range(rows+1)]:d.line([bilinear(q,0,v),bilinear(q,1,v)],'626071',.45)

def tree(d,x,y,r,seed=1,lit=False):
    rng=random.Random(seed)
    d.path([(x-r*.04,y+r*1.9),(x+r*.1,y+r*1.9),(x+r*.1,y+r*.5),(x+r*.46,y-r*.03),(x+r*.32,y-r*.1),(x,y+r*.6),(x-r*.37,y-r*.17),(x-r*.49,y),(x-r*.08,y+r*.7)],'473E45',None)
    for i in range(100):
        a=rng.uniform(0,math.tau);rr=r*math.sqrt(rng.random());xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr*.75
        col=rng.choice(['1C3037','293F43','344C4E','42514A','566351'] if not lit else ['285451','367B75','428D7F','78A68B','467565'])
        chip(d,xx,yy,rng.uniform(r*.13,r*.29),col,rng,1.3,'263240')

def fountain(d,x,y,r):
    d.ellipse(x,y,r,r*.23,'333C4F','151E31',2)
    d.ellipse(x,y-5,r*.9,r*.19,'527E88','9CC9C8',2)
    d.ellipse(x,y-7,r*.76,r*.14,'55AEB6',None)
    d.path([(x-r*.2,y-8),(x-r*.14,y-28),(x+r*.15,y-28),(x+r*.2,y-8)],'A0C4C9','355E6F',1)
    d.ellipse(x,y-28,r*.25,r*.07,'B4DDDC',None)
    for i in range(15):
        a=i/14;xx=x-r*.68+a*r*1.36
        d.line(f'M {xx} {y-5} Q {x+math.cos(a*math.pi)*r*.3} {y-r*.55} {x} {y-29}', '95DBE0',.65)

def flag(d,x,y,w,h,frame,angle=0):
    a=pose(d,x,y,1,angle);phase=(frame-854)*.21
    def p(u,v):return (u*w,v*h+math.sin(u*math.tau+phase)*h*.08+u*h*.17)
    a.line([(-8,h*1.4),(0,-5)],'171C2C',3)
    for i in range(20):
        u=i/20;v=(i+1)/20
        col=mix('28447E','5879B7',.48+.35*math.sin(u*math.tau+phase))
        a.path([p(u,0),p(v,0),p(v,1),p(u,1)],col,None)
        a.path([p(u,.4),p(v,.4),p(v,.54),p(u,.54)],mix('B69B5E','F2D781',.6+.2*math.sin(u*math.tau+phase)),None)
        a.line([p(u,0),p(u,1)],'3E5D97',.35)
    a.path([p(i/40,0) for i in range(41)]+[p(i/40,1) for i in range(40,-1,-1)],None,'1A1D2C',2.2)

def fractured_bronze(d,x,y,s=1,seed=4):
    a=pose(d,x,y,s);rng=random.Random(seed)
    # Ragged remaining vertical masses, with genuine gaps between the strips.
    strips=[
      'M -180 20 L -219 -118 L -229 -295 L -197 -239 L -185 -173 L -168 -247 L -142 -180 L -130 -52 L -101 36 Z',
      'M -113 39 L -151 -70 L -145 -260 L -112 -214 L -92 -308 L -73 -234 L -61 -268 L -47 -123 L -42 28 Z',
      'M -22 38 L -42 -165 L -25 -286 L -6 -235 L 19 -316 L 38 -261 L 55 -116 L 38 40 Z',
      'M 51 34 L 72 -193 L 95 -281 L 112 -241 L 131 -304 L 139 -210 L 126 -95 L 105 37 Z',
      'M 114 28 L 132 -104 L 157 -161 L 158 -230 L 187 -289 L 182 -202 L 206 -238 L 178 -121 L 157 21 Z']
    for i,p in enumerate(strips):
        a.path(p,['85787E','95888C','7D707C','9A898D','857580'][i],'514552',.8)
    for p in ['M -194 -224 L -171 -155 L -161 -71 L -142 27 L -132 -48 L -162 -189 Z','M -93 -222 L -87 -76 L -66 30 L -57 -83 L -73 -210 Z','M 29 -249 L 26 -74 L 41 28 L 48 -112 Z','M 141 -176 L 127 -41 L 136 24 L 156 -96 Z']:a.path(p,'615969',None)
    for i in range(18):
        chip(a,rng.uniform(-165,165),rng.uniform(-250,12),rng.uniform(3,12),rng.choice(['393747','706573','B29B91']),rng,.5)

def slabs(d,t=0,near=False):
    # Tile plane and broken edges retain perspective at both ends of the walk.
    y=lerp(225,300,t)
    d.path([(-100,y+20),(970,y+15),(1070,620),(-120,620)],'6B6268',None)
    points=[
        [(-70,y+18),(60,y+5),(244,y+56),(171,y+108),(-50,y+140)],
        [(50,y+9),(256,y-4),(412,y+48),(372,y+92),(230,y+54)],
        [(266,y+45),(411,y+38),(548,y+99),(567,y+190),(407,y+247),(219,y+209),(184,y+98)],
        [(625,y+55),(759,y+39),(971,y+43),(1031,y+165),(865,y+191),(772,y+147),(564,y+177),(553,y+92)],
        [(-40,y+155),(177,y+91),(225,y+205),(408,y+245),(421,y+284),(216,y+319),(-40,y+310)],
        [(452,y+292),(563,y+189),(769,y+151),(952,y+234),(996,y+333),(508,y+360)]]
    cols=['858188','8A8184','898286','726468','69616A','62555C']
    for i,q in enumerate(points):
        d.path(q,cols[i],'484256',1.2)
        for a,b in zip(q,q[1:]):
            if a[1]>y+40:
                d.path([a,b,(b[0]+2,b[1]+15),(a[0]+2,a[1]+15)],'B09B86','625564',.9)
        a,b,c,e=q[0],q[1],q[2],q[-1]
        for u in (.25,.5,.75):d.line([(lerp(a[0],b[0],u),lerp(a[1],b[1],u)),(lerp(e[0],c[0],u),lerp(e[1],c[1],u))],'6F6872',.6)
    rng=random.Random(343)
    for i in range(55):
        xx=rng.uniform(-20,1000);yy=rng.uniform(y+35,610)
        chip(d,xx,yy,rng.uniform(1.1,6.5),rng.choice(['61555C','A59183','78686D']),rng,1.5)
    # Raised cracked slab behind the actor, never used as a generic flat ground.
    d.path([(318,y-2),(612,y-2),(615,y+32),(603,y+63),(574,y+67),(498,y+48),(412,y+52),(370,y+31),(321,y+28)],'81737A','4D4353',1.5)
    d.path([(318,y-2),(370,y+8),(370,y+31),(321,y+28)],'B5A18D','6D5D65',1)
    d.line([(612,y-2),(602,y+43),(603,y+63)],'3D3449',1.3)

def rubble_scene(d,f):
    t=ease((f-946)/38)
    gradient(d,'1D2B40','4D505D')
    glass_quad(d,[(-90,-80),(195,-15),(252,315),(-70,370)],22,27,20,.045)
    glass_quad(d,[(208,-20),(376,-100),(449,282),(258,311)],15,27,21,.16)
    glass_quad(d,[(440,-100),(592,-120),(605,295),(457,305)],18,30,22,.54)
    glass_quad(d,[(592,-45),(682,45),(738,324),(617,304)],10,24,23,.22)
    # Rounded turquoise tower and its lit horizontal rim bands.
    glass_quad(d,[(745,-60),(824,-50),(858,290),(756,299)],12,33,24,.2,['D9C8A2','B1C7C5'])
    for yy in [-30,17,65]:d.line([(744,yy),(770,yy-9),(807,yy-7),(830,yy+1)],'60C8CF',1.6)
    glass_quad(d,[(684,213),(1010,139),(1040,353),(658,360)],25,10,25,.42,['D1C29E','BBAF91'])
    fractured_bronze(d,480,lerp(244,316,t),1.4)
    flag(d,746,116,91,52,f,-.05)
    d.line('M 744 112 L 746 355','1B1C2A',2.8)
    d.line('M 858 144 Q 886 119 903 136 Q 922 112 944 121 L 960 82','C6D2E3',2)
    slabs(d,t)
    # Bent lamp is a dominant source landmark, including its flared base.
    a=pose(d,lerp(275,229,t),lerp(290,377,t),1,0)
    a.path('M -40 -5 L -5 -95 L 27 -91 L 40 -1 L 25 7 Z','726B71','423B4F',1.8)
    a.path('M -5 -95 L 74 -348 L 95 -343 L 27 -91 Z','8F8580','413B50',2)
    a.path('M 8 -93 L 85 -345 L 91 -344 L 21 -91 L 14 4 L 0 0 Z','5D5865','423B4F',.8)
    a.ellipse(5,13,46,11,'5B535F',None,n=40)
    # Ground shadow follows the walking body, with articulated leg notches.
    if t>.3:
        d.ellipse(480,lerp(392,512,t),37,18,'292431',None)
        d.path([(450,lerp(376,490,t)),(461,412),(473,407),(479,467),(488,407),(501,413),(510,487)],'2B2634',None)
        d.path([(451,478),(428,460),(438,449),(458,455),(466,474)],'2B2634',None)
        d.path([(495,478),(520,461),(512,448),(492,454),(485,473)],'2B2634',None)

def rubble_occlusion(d,f):
    t=ease((f-946)/38);y=lerp(225,416,t)
    # Only the leading foreground slab occludes the advancing actor.
    d.path([(-100,y+39),(252,y+30),(339,y-3),(466,y-1),(544,y+25),(581,y+96),(664,y+70),(1020,y+117),(1040,660),(-100,660)],'777075',None)
    for p in [[(-10,y+41),(216,y+91),(371,y+176),(419,y+246)],[(581,y+96),(568,y+171),(585,y+201),(759,y+247),(953,y+310)],[(0,y+242),(216,y+238),(419,y+246),(423,y+284)]]:
        d.line(p,'3B354A',1.5);d.line([(x+2,yy+4) for x,yy in p],'A28D79',2.2)
    for i in range(8):d.line([(-100+i*160,y+20),(190+i*170,680)],'66616A',.55)

def plaza_high(d,f):
    t=ease((f-854)/61)
    gradient(d,'333C4B','30303B')
    q=[(-430,-150),(1190,-480),(1360,760),(-420,660)]
    for r in range(18):
        for c in range(20):
            qq=subquad(q,c/20,r/18,(c+1)/20,(r+1)/18)
            d.path(qq,mix('565862','69666A',((r*3+c*7)%11)/16),'303A47',1.1)
            d.path(subquad(q,(c+.09)/20,(r+.11)/18,(c+.91)/20,(r+.89)/18),None,'777578',.6)
            if (r+c)%4==0:d.path(subquad(q,(c+.34)/20,(r+.38)/18,(c+.66)/20,(r+.62)/18),'3F4851',None)
    glass_quad(d,[(-100,-230),(230,-180),(270,61),(-60,201)],14,12,300,.16)
    tree(d,lerp(500,416,t),lerp(18,-14,t),100,32)
    tree(d,1024,140,98,37)
    fountain(d,985,159,110)
    # Shattered bronze shadow fills the lower background, as in the high view.
    d.path('M -80 495 L 24 427 L 68 273 L 127 330 L 142 246 L 220 302 L 254 167 L 290 283 L 341 212 L 359 324 L 409 259 L 471 328 L 548 242 L 590 319 L 639 200 L 704 301 L 728 229 L 761 352 L 805 276 L 858 422 L 970 397 L 1050 590 Z','37343D',None)
    rng=random.Random(633)
    for i in range(45):
        chip(d,rng.uniform(-50,1030),rng.uniform(240,610),rng.uniform(6,27),rng.choice(['4E4A50','44424B','5D575A']),rng,1.7)
    # Thin plaza lamps and tree planters preserve camera height cues.
    for x,y,s in [(250,108,.6),(82,285,.9),(855,387,1.3)]:
        d.line([(x,y),(x+10*s,y-86*s)],'343140',4*s)
        d.path([(x-2*s,y-94*s),(x+18*s,y-93*s),(x+17*s,y-75*s),(x,y-76*s)],'B4A782','4B4552',1)

def city_portrait(d,f):
    gradient(d,'202A3A','65574E')
    glass_quad(d,[(-80,-100),(308,-75),(317,423),(-110,427)],14,19,84,.1,['8D8371','B6AB8E'])
    glass_quad(d,[(281,-82),(643,-20),(629,390),(304,426)],19,19,85,.2,['C4BDA3','A19D8F'])
    glass_quad(d,[(625,-105),(1039,-70),(1037,419),(644,401)],17,23,86,.13,['C9C2AC','A7B6B2'])
    tree(d,65,317,116,2);tree(d,811,256,145,3)
    d.path([(-30,437),(95,401),(270,440),(407,421),(603,443),(765,402),(1000,434),(1010,640),(-40,640)],'66514C',None)
    rng=random.Random(981)
    for i in range(50):
        chip(d,rng.uniform(-20,1000),rng.uniform(425,650),rng.uniform(7,44),rng.choice(['7D665C','4C4347','6C5752','8F7162']),rng,1.5)
    for p in ['M 55 489 L 89 499 L 104 461 L 127 482 L 148 469 L 188 496','M 256 459 L 296 472 L 323 448 L 345 471','M 657 445 L 685 463 L 714 449 L 727 472 L 754 478','M 841 500 L 865 487 L 890 508 L 906 479']:
        d.line(p,'D9B36B',3.4)

def crowd_person(d,x,y,s,phase):
    a=pose(d,x,y,s)
    a.path('M -5 -22 Q -8 -15 -8 -8 L -7 11 L 6 11 L 8 -8 Q 7 -16 5 -22 Z','080A12',None)
    a.ellipse(0,-28,5,6.5,'080A12',None,n=24)
    for sign in (-1,1):
        xx=sign*(13+math.sin(phase+sign)*3);yy=-41+math.cos(phase+sign)*6
        a.path([(-4*sign,-18),(xx*.75,-25),(xx,yy),(xx+sign*3,yy),(xx+sign*4,-25),(5*sign,-8)],'080A12',None)
        a.ellipse(xx+sign*1.5,yy,2.5,3.5,'080A12',None,n=18)

def left_crowd_building(d,f):
    q=[(-75,-125),(290,-6),(278,578),(-89,735)]
    d.path(q,'444457','25263B',2)
    for r in range(7):
        for c in range(4):
            u0=(c+.12)/4;v0=(r+.13)/7;u1=(c+.86)/4;v1=(r+.73)/7
            win=subquad(q,u0,v0,u1,v1)
            light=(r+c)%3!=0
            d.path(win,'F3D58F' if light else '222C40','26283F',1.3)
            if light:
                # Map each silhouette through the actual window quadrilateral.
                w=math.dist(win[0],win[1]);h=math.dist(win[0],win[3])
                for j in range(2+(r+c)%2):
                    uu=(j+1)/(3+(r+c)%2);px,py=bilinear(win,uu,.91)
                    crowd_person(d,px,py,min(w*.08,h*.018),f*.22+j+r)
            d.path(subquad(q,c/4,(r+.76)/7,(c+1)/4,(r+.84)/7),'585364','282A40',1.4)
    for u in [i/4 for i in range(5)]:
        d.path(subquad(q,u-.024,0,u+.025,1),'575164','28283F',1)
    glass_quad(d,[(290,-6),(365,-100),(363,448),(278,578)],8,22,66,.12)

def wide_city(d,f):
    gradient(d,'1C2B41','344956')
    for p in ['M 320 40 Q 423 18 515 63 Q 646 41 756 83 L 763 102 Q 641 79 541 102 Q 444 68 315 81 Z','M 345 164 Q 439 130 514 168 L 636 144 L 680 171 L 526 185 Z']:
        d.path(p,'253B50',None)
    # Distant avenue and its warm moving traffic pools.
    d.path([(416,335),(461,335),(593,620),(332,620)],'202D3A',None)
    for i in range(23):
        z=i/22;y=335+(z*z)*270;w=4+z*49
        d.line([(437-w,y),(441+w,y)],'77614F',max(.5,z*3))
        d.ellipse(440+math.sin(i*4)*w*.3,y,w*.7,max(.5,z*2.8),'AA7B46',None,n=24)
        for side in (-1,1):d.path([(440+side*w*.75,y-1),(440+side*w*.75+2+z*3,y-1),(440+side*w*.75+2+z*3,y+1+z*2),(440+side*w*.75,y+1+z*2)],'F3CF80',None)
    for x in [365,400,450,500,535]:d.line([(440,335),(x,610)],'4F5360',.65)
    for q,co,ro,se,li in [
      ([(382,187),(431,183),(435,368),(380,382)],9,25,101,.43),
      ([(433,188),(527,188),(526,389),(435,376)],13,22,102,.43),
      ([(547,165),(598,147),(611,372),(544,380)],11,25,103,.5),
      ([(595,147),(650,155),(656,372),(611,373)],9,23,104,.44),
      ([(656,144),(717,105),(731,404),(656,387)],12,30,105,.43),
      ([(501,250),(678,252),(696,413),(503,405)],17,18,106,.47)]:glass_quad(d,q,co,ro,se,li)
    # Colossal glass facade on the right establishes the low canyon perspective.
    glass_quad(d,[(700,-190),(1019,-200),(1090,582),(787,438)],45,53,109,.015)
    d.path([(722,-164),(739,-172),(818,452),(799,443)],'41485B',None)
    glass_quad(d,[(555,343),(631,341),(632,400),(555,405)],8,8,110,.05)
    d.path([(581,351),(606,350),(607,375),(581,378)],None,'8DE2E5',1.3)
    arc(d,601,365,6,6,math.pi*.2,math.pi*1.8,'AEE6E9',1)
    # Plaza tiles, crater and retained central fountain.
    q=[(474,394),(824,390),(1120,610),(490,610)]
    for r in range(10):
        for c in range(13):
            d.path(subquad(q,c/13,r/10,(c+1)/13,(r+1)/10),'747179','34374A',.85)
            d.path(subquad(q,(c+.15)/13,(r+.16)/10,(c+.85)/13,(r+.84)/10),None,'A09A93',.4)
    fountain(d,635,415,43)
    for x,y,s in [(585,394,23),(772,397,25),(899,453,39),(372,425,30),(337,493,47),(298,564,58)]:tree(d,x,y,s,int(x),x<400)
    d.ellipse(721,452,115,29,'4B3C41','A18C7A',2)
    fractured_bronze(d,698,427,.30)
    rng=random.Random(78)
    for i in range(48):chip(d,rng.uniform(611,854),rng.uniform(438,474),rng.uniform(2,9),'9D8A7B',rng,1.6,'4D424C')
    for p in ['M 617 449 L 628 454 L 636 447 L 646 457 L 654 447 L 660 459 L 671 452','M 706 458 L 713 451 L 721 460 L 727 450 L 739 455 L 747 447','M 775 453 L 785 448 L 791 458 L 802 447 L 812 455']:
        d.line(p,(2.5,1.4,.30,1),1.5)
    left_crowd_building(d,f)
    flag(d,374,169,109,64,f,.22)
    d.line('M 321 257 L 374 163','171A2A',3)
    # Street furniture, birds, and foreground suspended wire.
    for x,y,s in [(531,453,.6),(654,503,1.1),(910,585,1.5),(438,357,.4)]:
        d.line([(x,y+50*s),(x,y-50*s)],'272638',2*s)
        d.path([(x-4*s,y-55*s),(x+5*s,y-55*s),(x+4*s,y-45*s),(x-4*s,y-45*s)],'D7CFA9','3B3443',.6)
    for i in range(10):
        xx=650+i*24+(f-916)*1.3;yy=230+math.sin(i*3)*31;wing=4+math.sin((f-916)*.4+i)*3
        d.path([(xx-7,yy-wing),(xx,yy),(xx+7,yy-wing+2),(xx+2,yy+3),(xx-2,yy+3)],'182235',None)
    d.line([(-100,-60),(1010,165)],'151E2D',3.5)

def lamp_scene(d,f):
    gradient(d,'19283E','3C4757')
    glass_quad(d,[(-100,-20),(112,27),(91,580),(-100,580)],9,25,200,.11,['DEC896','C9C3A5'])
    glass_quad(d,[(114,-95),(786,-50),(805,600),(106,610)],31,26,201,.04,['7B8191'])
    # Pale wall art behind the gridded glazing is explicitly geometric.
    d.path('M 476 245 Q 467 191 499 160 Q 529 146 570 178 L 610 221 L 588 270 L 618 314 L 641 340 L 634 374 Q 601 388 580 358 L 557 355 L 559 424 L 603 472 L 581 515 L 527 464 L 501 424 L 462 487 L 426 477 L 434 415 L 462 365 L 447 307 Z','626E83',None)
    # Restore mullions over the drawn architectural relief.
    for x in range(114,815,25):d.line([(x,-80),(x+17,600)],'32394E',3)
    for y in range(-60,621,32):d.line([(110,y),(810,y-20)],'363D51',3)
    tree(d,887,297,133,40)
    # Perspective metal post and the warm three-sided lantern housing.
    d.path('M 376 203 L 444 212 L 413 600 L 347 600 Z','89734D','26283B',2.6)
    d.path('M 386 214 L 406 217 L 377 600 L 358 600 Z','625646','303044',1.2)
    d.path('M 231 -80 L 501 -63 L 496 214 L 219 199 Z','6D5943','242438',3)
    d.path('M 501 -63 L 603 -22 L 587 217 L 496 235 L 496 214 Z','8B724D','2F2B3A',2)
    d.path('M 259 -26 L 363 -15 L 351 173 L 245 167 Z','C4985F','3E3541',1.8)
    d.path('M 378 -13 L 489 -5 L 481 187 L 367 176 Z','BD925D','3E3541',1.8)
    d.path('M 512 8 L 541 17 L 527 194 L 502 198 Z','B88C51','493B42',1.5)
    d.path('M 555 20 L 587 28 L 574 188 L 540 195 Z','C5995B','493B42',1.5)
    d.path('M 219 184 L 494 208 L 587 200 L 586 219 L 496 235 L 218 203 Z','78624B','353142',2)
    # The bright bead is matched to the following overhead nozzle cut.
    dropy=keyed(f,[(1070,238),(1080,244),(1081,247),(1090,276),(1093,335)])
    d.ellipse(491,dropy,10.5,12,'B0A596','524652',1)
    d.ellipse(490,dropy-2,8.6,9.6,'F2D8A1',None)
    arc(d,491,dropy,10,10,0,math.pi,'D7B170',1.8)
    d.ellipse(488,dropy-5,2.5,1.8,'FFFFE7',None,n=24)

def draw_environment(c,f):
    if 854<=f<=915:plaza_high(c,f)
    elif 916<=f<=945:wide_city(c,f)
    elif 946<=f<=984:rubble_scene(c,f)
    elif 985<=f<=1033 or 1094<=f<=1109:city_portrait(c,f)
    elif 1070<=f<=1093:lamp_scene(c,f)

def draw_foreground(c,f):
    if 946<=f<=984:rubble_occlusion(c,f)
    if f<1034 or 1070<=f<=1109:drifting_dust(c,f,919,32 if f<=945 else 20)

