"""Procedurally authored facade, fragments, smoke and courtyard projection.

All geometry uses persistent seeded motifs and continuous camera offsets. No
reference raster is read, embedded, projected or converted into mesh geometry.
"""
import math
import random
from native import mix

def lerp(a,b,t):return a+(b-a)*t

def project(q,u,v):
    # A bilinear quadrilateral is sufficient for this deliberately illustrated
    # plane; converging edges carry the source's steep view down the facade.
    a,b,c,d=q
    return ((1-u)*(1-v)*a[0]+u*(1-v)*b[0]+u*v*c[0]+(1-u)*v*d[0],
            (1-u)*(1-v)*a[1]+u*(1-v)*b[1]+u*v*c[1]+(1-u)*v*d[1])

def patch(c,q,u0,v0,u1,v1,color,stroke=None,width=1):
    pts=[project(q,u0,v0),project(q,u1,v0),project(q,u1,v1),project(q,u0,v1)]
    c.path(pts,color,stroke,width)

def cloudy(c,x,y,rx,ry,color='777470',base='34333D',rings=7):
    # Nested native geometry gives a soft pigment edge without an image map.
    for k in range(rings):
        t=k/(rings-1)
        c.ellipse(x,y,rx*(1-.34*t),ry*(1-.34*t),mix(base,color,t*.58),None)

def facade(c,frame):
    if frame<=382:
        t=(frame-355)/27
        q=[(-60,-180),(475,-70),(670,720),(-75,610)]
        scroll=(frame-355)*.013
        cut=lerp(503,480,t)
        c.path([(0,0),(960,0),(960,540),(0,540)],'151C32',None)
        qback=[(510,-80),(760,-100),(990,650),(720,700)]
        cols,rows=5,11
    elif frame<=395:
        t=(frame-383)/12
        q=[(-80,-180),(427,-60),(716,720),(-180,610)]
        scroll=(frame-383)*.025+.14
        cut=lerp(390,353,t)
        c.path([(0,0),(960,0),(960,540),(0,540)],'141C32',None)
        qback=[(641,75),(969,-40),(1130,558),(787,593)]
        cols,rows=3,7
    else:
        t=(frame-413)/15
        q=[(-150,-180),(400,-100),(260,730),(-160,660)]
        scroll=(frame-413)*.027
        cut=lerp(425,455,t)
        c.path([(0,0),(960,0),(960,540),(0,540)],'151B2D',None)
        qback=[(570,100),(1010,30),(1000,650),(548,560)]
        cols,rows=3,8
    # Distant lit facade, subordinate to the foreground's sparse panel lines.
    c.path(qback,'343440',None)
    for j in range(24):
        for i in range(24):
            rng=random.Random(i*301+j*73+72)
            col=['747989','9F9690','6D738A','474F69'][rng.randrange(4)]
            if rng.random()<.4:col='393D53'
            patch(c,qback,(i+.17)/24,(j+.23)/24,(i+.77)/24,(j+.75)/24,col)
    for i in range(7):
        u=i/6;c.line([project(qback,u,0),project(qback,u,1)],'232839',1.1)
    for j in range(7):
        v=j/6;c.line([project(qback,0,v),project(qback,1,v)],'222638',2.5)
    # Foreground stone/metal field with a subtle large tonal falloff.
    c.path(q,'34333E',None)
    for i in range(32):
        u=i/32
        color=mix('252735','5C514D',.22+.43*math.exp(-((u-.78)/.28)**2))
        patch(c,q,u,0,(i+1)/32,1,color)
    for j in range(-3,rows+5):
        v=(j-scroll)/rows
        if v<-.3 or v>1.3:continue
        c.line([project(q,-.1,v),project(q,1.1,v)],'171927',1.5)
        c.line([project(q,-.1,v+.014),project(q,1.1,v+.014)],'48434B',.65)
    for i in range(cols+1):
        u=i/cols
        c.line([project(q,u,-.2),project(q,u,1.3)],'171B2B',1.6)
        c.line([project(q,u+.009,-.2),project(q,u+.009,1.3)],'6B6062',.45)
        # Projecting vertical mullion strips.
        if i not in (0,cols):
            patch(c,q,u-.012,-.2,u+.012,1.3,'3C3943','202132',1)
    # Larger recessed rectangles seen on the near wall.
    for j in range(-2,rows+3):
        v=(j-scroll)/rows
        for i in range(cols):
            u=(i+.16)/cols
            if (i+j)%3!=0:continue
            patch(c,q,u,v+.03,u+.48/cols,v+.72/rows,'353642','1A1D2E',.8)
            patch(c,q,u+.012,v+.04,u+.48/cols,v+.06,'4A454C')
    # Torn edge beside the vertical path, with a darker interior cavity.
    edge=[(cut+37,-40),(cut+78,-10),(cut+60,48),(cut+112,103),(cut+101,152),
          (cut+150,203),(cut+133,257),(cut+182,319),(cut+174,377),(cut+210,443),(cut+224,590)]
    c.path(edge+[(cut+300,590),(cut+186,-40)],'181B2A',None)
    for k in range(18):
        y=k*39-100-(frame%50)*4
        x=cut+56+(y+30)*.28
        c.path([(x-5,y),(x+25,y+12),(x+14,y+58),(x+31,y+62),(x+25,y+69),(x-6,y+51)],'484850','202231',1)
    return cut

def trajectory(c,frame,cut):
    if frame<=382:
        t=(frame-355)/27;end=(405-26*t,401-36*t);start=(cut+5,-70)
    elif frame<=395:
        t=(frame-383)/12;end=(350-52*t,355+37*t);start=(cut+5,-70)
    else:
        t=(frame-413)/15;end=(324-82*t,440+66*t);start=(cut+5,-90)
    # Gold impact path: broad translucent-looking bands authored as pigment,
    # then an actual HDR emission core for native composited glow.
    dx=end[0]-start[0];dy=end[1]-start[1];ll=math.hypot(dx,dy);nx=-dy/ll;ny=dx/ll
    for w,col in [(35,'7D6243'),(24,'AD8150'),(16,'DBA15B'),(10,'F6CB83'),(5.5,(2.0,1.42,.64,1))]:
        c.path([(start[0]+nx*w,start[1]+ny*w),(end[0]+nx*w,end[1]+ny*w),
                (end[0]-nx*w,end[1]-ny*w),(start[0]-nx*w,start[1]-ny*w)],col,None)
        c.ellipse(end[0],end[1],w,w*.9,col,None)
    # Streaming white streaks maintain a deterministic temporal phase.
    for i in range(15):
        tt=((i*.113+(frame-355)*.051)%1)
        x=start[0]+dx*tt;y=start[1]+dy*tt
        c.line([(x-8,y-33),(x-10,y-7),(x-4,y+17)],'FFF4D1',1.3)
    rng=random.Random(194)
    for i in range(30):
        a=rng.uniform(-2.7,-.5);r=rng.uniform(5,59);phase=(frame*.07+i*.137)%1
        x=end[0]+math.cos(a)*r*phase;y=end[1]+math.sin(a)*r*phase
        c.line([(x,y),(x+math.cos(a)*10,y+math.sin(a)*13)],(2.2,1.15,.33,1),.6)

def destruction(c,frame,cut):
    rng=random.Random(923)
    for i in range(22):
        y=(i*39-(frame-355)*5.2)%760-110
        x=cut+93+(y+90)*.31+rng.uniform(-15,50)
        r=rng.uniform(26,59)
        cloudy(c,x,y,r,r*1.7,'77736A','252B38',7)
    for i in range(108):
        rng=random.Random(704+i*301)
        y=((rng.uniform(-250,750)-(frame-355)*6.1)%1000)-180
        x=cut+90+(y+90)*.27+rng.uniform(-25,120)+(frame-355)*rng.uniform(.1,.6)
        r=rng.uniform(3,17)*(1.2 if 383<=frame<=395 else 1)
        a=rng.random()*math.tau+(frame-355)*rng.uniform(-.02,.02)
        pts=[]
        n=rng.randrange(4,7)
        for j in range(n):
            aa=a+j*math.tau/n;rr=r*rng.uniform(.65,1.4)
            pts.append((x+math.cos(aa)*rr,y+math.sin(aa)*rr))
        col=['69686B','595A63','848082','424652'][rng.randrange(4)]
        c.path(pts,col,'202433',1.25)
        center=(x+r*.15,y-r*.1)
        for j in range(0,n,2):c.line([pts[j],center,pts[(j+1)%n]],'272838',.9)
        if i%3==0:
            c.line([pts[0],(pts[0][0]+10,pts[0][1]-16)],'9C9A9A',.7)
    for i in range(16):
        rng=random.Random(i*47+13)
        x=cut+rng.uniform(-12,100);y=(rng.uniform(0,640)-(frame-355)*8)%640-50
        c.line([(x,y),(x+rng.uniform(-12,12),y-17)],'DADAE0',1.0)

def tree(c,x,y,s=1):
    c.ellipse(x,y+8*s,22*s,8*s,'353540',None)
    c.path([(x-3*s,y-3*s),(x+2*s,y-3*s),(x+3*s,y+11*s),(x-2*s,y+11*s)],'423C3F',None)
    for i in range(7):
        a=i*math.tau/7
        c.ellipse(x+math.cos(a)*11*s,y-10*s+math.sin(a)*7*s,13*s,11*s,
                  ['3C4A47','414F49','4D5651','364B4B'][i%4],None)

def courtyard(c,frame):
    t=(frame-396)/16
    c.path([(0,0),(960,0),(960,540),(0,540)],'1A2035',None)
    # Far tower above the plaza.
    far=[(610,-32),(1010,14),(963,237),(546,165)]
    c.path(far,'353C4D',None)
    for i in range(28):
        for j in range(13):
            color=['777475','505976','B8A798','667491'][(i*11+j*7)%4]
            patch(c,far,(i+.18)/28,(j+.12)/13,(i+.68)/28,(j+.65)/13,color)
    for i in range(29):c.line([project(far,i/28,0),project(far,i/28,1)],'242C43',.7)
    # Ground plane and its real converging tile lines.
    ground=[(557,154-50*t),(1008,228-54*t),(1040,645-110*t),(459,610-72*t)]
    c.path(ground,'555568',None)
    for j in range(16):
        for i in range(13):
            col=['5D5D71','656377','575A6D','606174'][(i*13+j*7)%4]
            patch(c,ground,(i+.035)/13,(j+.045)/16,(i+.95)/13,(j+.93)/16,col)
            if (i+j)%4==0:
                u=(i+.5)/13;v=(j+.5)/16;p=project(ground,u,v)
                c.ellipse(p[0],p[1],2.2,1,'454655',None)
    for j in range(17):c.line([project(ground,0,j/16),project(ground,1,j/16)],'3C4054',1.6)
    for i in range(14):c.line([project(ground,i/13,0),project(ground,i/13,1)],'3D4050',1.5)
    for u,v in [(.12,.01),(.3,.02),(.48,.03),(.67,.04),(.86,.05),(.19,.45),(.84,.49)]:
        x,y=project(ground,u,v);tree(c,x,y,1.0+v*.3)
    fx=756+44*t;fy=300-80*t
    c.ellipse(fx+4,fy+8,41,23,'373948',None,angle=.28)
    c.ellipse(fx,fy,39,24,'8D7C83','474954',1,angle=.28)
    c.ellipse(fx,fy-1,34,20,'427C98','6A889B',1,angle=.28)
    for i in range(4):c.ellipse(fx,fy-2,8+i*7,4+i*4,None,'6EACBA',.6,angle=.28)
    c.path([(fx-8,fy-4),(fx-3,fy-13),(fx+3,fy-11),(fx+7,fy+1),(fx,fy+7)],'A6B9C4',None)
    for i in range(9):
        a=(i-4)*.23;c.line([(fx+math.sin(a)*12,fy+2),(fx+math.sin(a)*17,fy-16-8*math.cos(a))],'8DB3C7',.6)
    # Square sculpture pedestal anchors the lower-right of this source shot.
    sx=750+80*t;sy=500-75*t
    c.path([(sx-59,sy-47),(sx+39,sy-25),(sx+65,sy+22),(sx-48,sy+5)],'3D4156',None)
    c.path([(sx-40,sy-31),(sx+27,sy-17),(sx+42,sy+12),(sx-31,sy+1)],'6D6A79','3E4053',1)
    c.path([(sx-2,sy-31),(sx+13,sy-47),(sx+25,sy-25),(sx+9,sy-9),(sx-5,sy-14)],'AFA9A1','5B5969',.8)
    for i in range(5):c.line([(sx+i*3,sy-17),(sx+10+i*3,sy-30)],'D1C9B7',.8)
    # Strong foreground wall, with blue reflections on the glazed recesses.
    q=[(-150,200),(527,-250),(417,700),(-320,1100)]
    c.path([(-200,-250),(527,-250),(417,700),(-320,1100)],'3B3947',None)
    scroll=t*.55
    for j in range(-2,8):
        for i in range(5):
            u0=i/5;v0=(j-scroll)/5
            patch(c,q,u0+.018,v0+.025,u0+.19,v0+.185,'2C314B','1B1E31',1.5)
            # Multiple strips mimic a soft reflected sky band, all mesh pigment.
            for k in range(9):
                u=u0+.04+k*.015
                col=mix('30344F','7782B1',math.sin(k*math.pi/8)*.55)
                patch(c,q,u,v0+.04,u+.015,v0+.17,col)
            patch(c,q,u0,v0,u0+.014,v0+.2,'59535A','202336',.8)
            patch(c,q,u0+.014,v0+.184,u0+.2,v0+.2,'4E4C57','222537',.8)
    c.path([(527,-140),(592,-112),(462,620),(417,654)],'242331','191D30',2)
    # A shorter beam remains behind the pair in the upper-left.
    x=315-62*t;y=129-34*t
    for w,col in [(18,'7C654A'),(12,'B68F5C'),(7,'F3CF93'),(3.5,(2.1,1.47,.69,1))]:
        c.path([(x+22-w,-80),(x+22+w,-80),(x+w,y),(x-w,y)],col,None)
        c.ellipse(x,y,w,w*.7,col,None)
    return x

def draw_environment(c,frame):
    if 396<=frame<=412:
        courtyard(c,frame)
    else:
        cut=facade(c,frame);destruction(c,frame,cut);trajectory(c,frame,cut)
    # Thin fast streaks are authored geometry, independent of the sharp actors.
    for i in range(11):
        rng=random.Random(17+i*101)
        x=rng.uniform(-60,1020);y=(rng.uniform(0,640)-(frame-355)*10)%640-50
        if 396<=frame<=412:dx,dy=38,-15
        else:dx,dy=-9,-47
        c.line([(x,y),(x+dx,y+dy)],'A6A7B3',.45)
