"""Native authored dial close-up; reuses the frozen origin hub emblem.

The visible dial markings and needle timing are authored for source2770..2819.
No image data or font asset is read by the production scene.
"""
import math,random
from native import mix
from support import Draw,keyed,gradient,arc,chip,clamp
from art import emblem

INK='4D391B'
DIGITS={
 '1': [[(0,16),(16,0),(29,0),(29,76),(15,76),(15,19),(8,27),(0,16)]],
 '5': [[(0,0),(14,0),(14,28),(29,28),(43,41),(43,64),(31,76),(0,76),(0,63),(27,63),(30,59),(30,46),(25,41),(0,41),(0,0)],[(18,0),(43,0),(43,13),(18,13)]],
 '4': [[(27,0),(40,3),(40,39),(49,39),(49,52),(40,52),(40,76),(27,76),(27,53),(0,53),(0,41),(27,0)],[(27,21),(15,39),(27,39)]],
 '6': [[(12,0),(42,0),(42,13),(17,13),(13,18),(13,29),(30,29),(43,42),(43,63),(30,76),(13,76),(0,63),(0,13),(12,0)],[(13,42),(13,59),(18,64),(27,64),(30,59),(30,46),(25,42)]],
 '0': [[(12,0),(30,0),(43,13),(43,63),(30,76),(12,76),(0,63),(0,13),(12,0)],[(13,17),(13,59),(18,64),(24,64),(30,59),(30,17),(25,13),(18,13)]]
}

def glyph(d,ch,x,y,s=1,face='A78A45'):
    center=d.points([(x,y)])[0];p=Draw(d.c,center[0],center[1],d.sx*s,d.sy*s,angle=d.angle);shapes=DIGITS[ch]
    p.path(shapes[0],INK,None)
    if ch=='5':p.path(shapes[1],INK,None)
    elif len(shapes)>1:p.path(shapes[1],face,None)
    # Stencil interruptions are visible in the source dial numerals.
    if ch in ('0','6'):
        p.path([(20,-2),(23,-2),(23,78),(20,78)],face,None)

def number(d,text,x,y,s=1,face='A78A45'):
    xx=x
    for ch in text:glyph(d,ch,xx,y,s,face);xx+=s*(38 if ch=='1' else 49)

def params(f):
    return keyed(f,[(2770,480),(2790,488),(2819,520)]),keyed(f,[(2770,270),(2790,260),(2819,230)]),keyed(f,[(2770,1),(2790,1.035),(2819,1.17)])

def needle_angle(f):
    # Ordered counterclockwise travel follows the observed100 ->5 ->1 sweep.
    return math.radians(keyed(f,[(2770,45),(2790,45),(2794,24),(2798,-11),(2801,-52),(2805,-129),(2808,-199),(2811,-225),(2819,-225)]))

def active_number(f):
    return '100' if f<=2791 else '5' if 2804<=f<=2805 else '1' if f>=2810 else None

def glow_params(f):
    active=active_number(f)
    if not active:return None
    cx,cy,s=params(f);x,y,rx,ry={'100':(207,199,65,66),'5':(-188,-219,44,50),'1':(-210,204,41,54)}[active]
    return cx+x*s,cy+y*s,rx*s,ry*s

def dial(d,f):
    cx,cy,s=params(f);q=Draw(d.c,cx,cy,s)
    # Warm dial pigment is native concentric geometry with a soft upper light.
    gradient(d,'F0D995','806A36',(-180,-80,1140,620),100)
    for r,col,w in [(488,'241C13',5),(424,'554523',3.6),(420,'A28B50',1.2)]:q.ellipse(0,0,r,r,None,col,w,n=180)
    # The source contains a sparse, non-uniform series of long and short marks.
    for deg in range(-170,181,10):
        a=math.radians(deg);inner=393 if deg%30==0 else 405
        q.line([(inner*math.cos(a),inner*math.sin(a)),(421*math.cos(a),421*math.sin(a))],INK,5 if deg%30==0 else 3.5)
    for deg in [0,176]:
        a=math.radians(deg);q.line([(369*math.cos(a),369*math.sin(a)),(430*math.cos(a),430*math.sin(a))],INK,12)
    number(q,'5',-210,-255,1,'CFB575')
    number(q,'46',236,-40,.98,'B59A56')
    number(q,'1',-225,163,1.03,'998149')
    number(q,'100',135,165,1.0,'A38B4E')
    # Only the clipped lower fragment of the upper numeral is visible.
    q.path([(-51,-294),(-15,-294),(-15,-274),(-26,-249),(-51,-249),(-51,-263),(-31,-263),(-27,-272),(-51,-272)],INK,None)
    active=active_number(f)
    a=needle_angle(f);ca,sa=math.cos(a),math.sin(a)
    def rot(x,y):return (x*ca-y*sa,x*sa+y*ca)
    q.path([rot(-100,-8),rot(-100,8),rot(71,16),rot(360,1),rot(374,0),rot(67,-17)],'152438','101A2A',1.6)
    q.line([rot(59,-15),rot(365,0)],'2D3948',1.0)
    bx,by=rot(-100,0);q.ellipse(bx,by,28,28,'283449','172135',2,n=90)
    # Same native emblem family as the origin337 macro, at the smaller hub scale.
    q.ellipse(0,0,56,56,'995D05','59422A',1.6,n=128)
    for k in range(30,0,-1):
        r=k*1.76;q.ellipse(0,0,r,r,mix('C78A0E','A86805',(k/30)**1.5),None,n=96)
    rng=random.Random(2770)
    for i in range(23):
        aa=rng.uniform(0,math.tau);rr=rng.uniform(8,45)
        chip(q,math.cos(aa)*rr,math.sin(aa)*rr,rng.uniform(2,8),mix('9C6103','C28A0A',rng.random()),rng)
    q.ellipse(0,0,53,53,None,'887852',1,n=120)
    for aa,bb in [(3.6,3.91),(.7,.9)]:arc(q,0,0,54,54,aa,bb,'A6A398',1.1)
    emblem(d,cx,cy,.42*s)
    return {'dial_center':[cx,cy],'dial_scale':s,'needle_angle_degrees':math.degrees(a),'active_number':active}
