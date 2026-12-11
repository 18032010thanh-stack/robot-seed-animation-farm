#!/usr/bin/env python3
"""Three original narrative stills. No animation or full-render entry point.

Actual scene rasterization is run by original-preview.yml on GitHub Actions.
Existing licensed prop masks are reused; new geometry is architecture,
characters, atmosphere and water only. No source-video image is embedded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import skia
from PIL import Image
from render import Renderer, paint, rgba, line_path

W, H = 1080, 1920
INK = (6, 19, 29)
IVORY = (224, 240, 241)
BLUE = (79, 196, 234)
AMBER = (255, 193, 108)
GOLD_BODY = (241, 217, 178)


def poly(c, points, color, alpha=1):
    c.drawPath(line_path(points, True), paint(color, alpha))


def linear(c, rect, stops, colors, alpha=1):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear(stops, [rgba(v, alpha) for v in colors]))
    c.drawRect(skia.Rect.MakeLTRB(*rect), p)


def path(c, points, color, width, alpha=1, blur=0):
    c.drawPath(line_path(points), paint(color, alpha, width, blur))


def mix(a, b, t):
    return tuple(round(x+(y-x)*t) for x, y in zip(a,b))


def ellipse(c, x, y, rx, ry, color, alpha=1, blur=0):
    c.drawOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),paint(color,alpha,blur=blur))


def ik(a, b, upper=125, lower=140, bend=1):
    """Analytic two-bone elbow with fixed lengths; unreachable targets fail."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    d = math.hypot(dx,dy)
    if not abs(upper-lower) < d < upper+lower:
        raise ValueError(f'Unreachable hand target: {a}, {b}, {d}')
    k = (upper*upper-lower*lower+d*d)/(2*d)
    h = math.sqrt(max(0,upper*upper-k*k))
    return (a[0]+k*dx/d-bend*h*dy/d, a[1]+k*dy/d+bend*h*dx/d)


class Original(Renderer):
    def __init__(self):
        super().__init__()
        self.rng = random.Random(365071)

    def limb(self,c,pts,width=28,color=IVORY,accent=BLUE,back=False):
        """Rounded articulated silhouette with a narrow lit edge, not neon tubes."""
        body=mix(color,INK,.22) if back else color
        path(c,[(x+5,y+6) for x,y in pts],INK,width+12,.60,3)
        path(c,pts,mix(accent,INK,.55),width+5)
        path(c,pts,body,width)
        path(c,[(x-3,y-3) for x,y in pts],mix(body,(255,255,255),.55),max(2,width*.13),.64)

    def wrist(self,c,p,q,accent,width=29):
        dx,dy=q[0]-p[0],q[1]-p[1];n=math.hypot(dx,dy)
        if not n:return
        x,y=q[0]-dx/n*19,q[1]-dy/n*19
        path(c,[(x-dy/n*width*.44,y+dx/n*width*.44),
                (x+dy/n*width*.44,y-dx/n*width*.44)],accent,10)

    def head(self,c,xy,r,color,accent,look=(.7,-.2),angle=0):
        x,y=xy
        c.save();c.translate(x,y);c.rotate(angle)
        ellipse(c,6,8,r+3,r*1.15,INK,.5,6)
        p=skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(-r,-r),(r,r)],
            [rgba(mix(color,(255,255,255),.46)),rgba(color),rgba(mix(color,accent,.35))]))
        c.drawOval(skia.Rect.MakeLTRB(-r,-r*1.12,r,r*1.12),p)
        # Face details remain minimal and legible in medium shots.
        ex=look[0]*r*.48;ey=look[1]*r*.32
        path(c,[(ex-7,ey-1),(ex+3,ey-3)],INK,4,.8)
        path(c,[(ex-2,ey+18),(ex+8,ey+18)],mix(INK,color,.3),2,.6)
        c.restore()

    def hand(self,c,p,angle,color,accent,open_hand=False):
        c.save();c.translate(*p);c.rotate(angle)
        c.drawRoundRect(skia.Rect.MakeLTRB(-14,-15,14,14),9,9,paint(mix(color,INK,.4)))
        c.drawRoundRect(skia.Rect.MakeLTRB(-12,-16,12,12),8,8,paint(color))
        # Four close fingers form one readable palm, with a separate thumb.
        for n in range(4):
            xx=-9+n*6
            path(c,[(xx,-8),(xx+(n-1.5)*2 if open_hand else xx,-25 if open_hand else -17)],color,5)
        path(c,[(9,6),(20,-4),(15,-12)],color,8)
        c.restore()

    def atmosphere(self,c,storm=False):
        sky=[(5,15,25),(32,62,77)] if storm else [(14,25,35),(64,86,91)]
        linear(c,(0,0,W,H),[(0,0),(0,H)],sky)
        self.radial(c,780,520,700,(54,105,121),.25 if storm else .22)
        self.radial(c,105,850,630,(231,169,96),.10 if storm else .29)
        # Layered cloud banks; no skyline from the previous reference scene.
        for k,(x,y,rx,ry) in enumerate([(160,530,430,75),(790,670,520,60),(380,710,600,56)]):
            ellipse(c,x,y,rx,ry,(18,36,49),.65,38)
        self.radial(c,780,310,210,(92,143,161),.10)

    def distant_canal(self,c,storm=False):
        # Low masonry warehouses on the far bank, grounded in real canal photos.
        blocks=[(-45,770,130,1005),(150,810,320,1005),(340,745,505,1005),
                (530,805,720,1005),(744,840,907,1005),(922,760,1120,1005)]
        for i,(x0,y0,x1,y1) in enumerate(blocks):
            poly(c,[(x0,y0),(x0+(x1-x0)*.5,y0-54),(x1,y0),(x1,y1),(x0,y1)],(19+i%2*4,38+i%2*4,50+i%2*4))
            for yy in range(y0+55,970,57):
                for xx in range(x0+24,x1-20,45):
                    c.drawRect(skia.Rect.MakeXYWH(xx,yy,12,24),paint((149,128,92),.15 if (xx+yy)%3 else .4))
        poly(c,[(0,981),(1080,986),(1080,1038),(0,1030)],(35,53,62))
        path(c,[(0,984),(1080,990)],(94,123,131),2,.36)
        # A stone bridge, arch cut against the dark canal opening.
        bridge=skia.Path();bridge.moveTo(-40,824);bridge.lineTo(475,869);bridge.lineTo(475,1050)
        bridge.lineTo(386,1050);bridge.cubicTo(386,890,124,885,111,1036)
        bridge.lineTo(-40,1036);bridge.close()
        c.drawPath(bridge,paint((32,51,62)))
        path(c,[(-40,824),(475,869)],(87,109,117),3,.55)
        for x in range(-30,480,47):
            yy=827+(x+40)*.088
            path(c,[(x,yy),(x-3,yy+38)],(14,31,43),2,.64)
        linear(c,(0,1030,W,H),[(0,1030),(0,H)],[(18,48,61),(5,24,39)])
        rng=random.Random(17)
        for i in range(290):
            y=rng.uniform(1050,1920);x=rng.uniform(-70,1130)
            length=rng.uniform(9,61)*(1+(y-1050)/1100)
            color=(66,116,133) if i%4 else (142,133,108)
            path(c,[(x,y),(x+length,y-rng.uniform(0,3))],color,rng.uniform(1,3),rng.uniform(.05,.27))
        self.radial(c,990,1260,470,(55,125,148),.15)
        # Fragmented amber lamp reflections, not a solid painted stripe.
        for i in range(45):
            y=1060+i*17;x=919+math.sin(i*1.7)*26
            length=12+i*.9
            path(c,[(x-length,y),(x+length,y)],AMBER,2+(i%3),.13*(1-i/60))

    def lamp(self,c,x,y,height=560):
        width=height*54/530
        self.asset(c,'lamp',(x,y,x+width,y+height),tint=(99,117,121))
        px=x+height*39/530;py=y+height*18/530
        self.radial(c,px,py,175,AMBER,.16)
        self.radial(c,px,py,34,AMBER,.5)
        path(c,[(px-10,py),(px+9,py)],(255,218,165),5)
        poly(c,[(px-13,py+7),(px+15,py+7),(px+220,py+height),(px-260,py+height)],AMBER,.018)

    def stone_texture(self,c,shape,color=(74,102,113),seed=8,density=850):
        rng=random.Random(seed)
        c.save();c.clipPath(line_path(shape,True))
        for i in range(density):
            x=rng.uniform(-100,1180);y=rng.uniform(1000,1970)
            c.drawCircle(x,y,rng.uniform(.4,1.7),paint(color,rng.uniform(.06,.28)))
        c.restore()

    def training_environment(self,c):
        self.atmosphere(c,False);self.distant_canal(c,False)
        self.asset(c,'fence',(-10,1060,1160,1240),tint=(87,120,130),alpha=.27)
        self.lamp(c,905,740,515)
        for x,y,s in [(10,1113,.8),(100,1130,.4),(690,1090,.6)]:
            self.asset(c,'shrub',(x,y,x+300*s,y+70*s),tint=(30,58,66))
        slab=[(-100,1327),(718,1136),(1150,1386),(1150,1735),(215,1882),(-100,1734)]
        poly(c,slab,(38,65,78))
        self.stone_texture(c,slab,density=1900)
        path(c,[(-100,1327),(718,1136),(1150,1386)],(109,138,145),5,.58)
        # Paving joints and wet patches follow the ground plane.
        for a,b in [((-100,1550),(904,1242)),((87,1792),(1130,1465)),
                    ((160,1266),(817,1784)),((480,1188),(1080,1600))]:
            path(c,[a,b],(13,35,49),3,.7)
            path(c,[(a[0],a[1]+2),(b[0],b[1]+2)],(89,114,124),1,.35)
        for x,y,rx in [(550,1510,150),(750,1720,155),(215,1620,120)]:
            ellipse(c,x,y,rx,14,(105,155,169),.10)
        # The same canal-side concrete stairwell returns during the rescue.
        for k in range(5):
            x=900+k*30;y=1410+k*88
            top=[(x-70,y),(x+135,y-43),(x+180,y-6),(x-23,y+41)]
            poly(c,[(x-23,y+41),(x+180,y-6),(x+180,y+52),(x-23,y+100)],(22,43,57))
            poly(c,top,(62-k*4,86-k*4,97-k*4))
            path(c,[top[2],top[3]],(144,164,165),3,.5)
        # Licensed bar; a small contact shadow attaches posts to the slab.
        ellipse(c,136,1485,60,10,INK,.56,7);ellipse(c,804,1485,65,10,INK,.6,7)
        self.asset(c,'bar',(125,745,815,1480),tint=(117,149,161))
        self.asset(c,'bar',(125,743,815,1478),tint=(177,197,198),alpha=.24)
        self.radial(c,470,1090,370,BLUE,.035)

    def trainee(self,c):
        # Fixed arms solve to two locked contacts on the licensed bar.
        Ls=(435,978);Rs=(505,978);Lh=(365,753);Rh=(575,753)
        Le=ik(Ls,Lh,bend=-1);Re=ik(Rs,Rh,bend=1)
        self.limb(c,[Ls,Le,Lh],27,back=True)
        self.limb(c,[(489,1170),(534,1282),(553,1397)],31,back=True)
        self.limb(c,[(553,1397),(580,1402)],25,back=True)
        self.limb(c,[(450,1170),(415,1285),(435,1410)],32)
        self.limb(c,[(435,1410),(408,1412)],25)
        self.limb(c,[(470,997),(470,1160)],52)
        self.limb(c,[(470,950),(470,1007)],28)
        self.limb(c,[Rs,Re,Rh],28)
        self.head(c,(469,903),46,IVORY,BLUE,look=(.45,-.65),angle=-7)
        self.wrist(c,Le,Lh,BLUE);self.wrist(c,Re,Rh,BLUE)
        self.hand(c,Lh,-7,IVORY,BLUE);self.hand(c,Rh,7,IVORY,BLUE)
        # The bar stays in front of the curled fingers at the actual contact.
        path(c,[(351,753),(379,753)],(156,185,194),8)
        path(c,[(561,753),(589,753)],(156,185,194),8)
        for x in [355,362,369,376,565,572,579,586]:
            path(c,[(x,749),(x+1,759)],IVORY,4)

    def coach(self,c):
        color=GOLD_BODY
        ellipse(c,816,1606,120,17,INK,.50,8)
        self.limb(c,[(814,1399),(884,1490),(892,1596)],31,color,AMBER,True)
        self.limb(c,[(892,1596),(921,1603)],24,color,AMBER,True)
        self.limb(c,[(802,1393),(746,1492),(760,1613)],32,color,AMBER)
        self.limb(c,[(760,1613),(726,1616)],25,color,AMBER)
        self.limb(c,[(819,1220),(810,1387)],51,color,AMBER)
        self.limb(c,[(824,1182),(818,1225)],28,color,AMBER)
        self.head(c,(829,1135),44,color,AMBER,look=(-.75,-.2),angle=-10)
        # Open supporting hand, never posed as a competitor.
        a=(790,1230);b=(619,1180);e=ik(a,b,120,135,-1)
        self.limb(c,[a,e,b],27,color,AMBER)
        self.wrist(c,e,b,AMBER);self.hand(c,b,-65,color,AMBER,True)
        a=(842,1233);b=(887,1465);e=ik(a,b,120,135,-1)
        self.limb(c,[a,e,b],27,color,AMBER,True)
        self.wrist(c,e,b,AMBER);self.hand(c,b,167,color,AMBER)

    def rescue_environment(self,c):
        self.atmosphere(c,True);self.distant_canal(c,True)
        self.lamp(c,68,575,565)
        self.asset(c,'fence',(-250,863,529,1009),tint=(80,109,121),alpha=.3)
        self.asset(c,'bar',(-180,655,268,1025),tint=(81,119,135),alpha=.34)
        self.asset(c,'shrub',(-70,968,180,1020),tint=(28,57,67))
        wall=[(-100,1240),(650,1120),(663,1182),(622,1245),(615,1760),(-100,1960)]
        poly(c,wall,(27,48,61));self.stone_texture(c,wall,density=1800)
        c.save();c.clipPath(line_path(wall,True))
        for k in range(7):
            yy=1320+k*91
            path(c,[(-100,yy+55),(650,yy-170)],(8,28,42),5,.75)
            for xx in range(-60+(k%2)*80,650,164):
                path(c,[(xx,yy-xx*.3),(xx,yy+80-xx*.3)],(9,29,43),4,.65)
        c.restore()
        slab=[(-100,1100),(478,981),(650,1117),(621,1145),(663,1160),(630,1197),(605,1205),(-100,1400)]
        poly(c,slab,(63,90,104));self.stone_texture(c,slab,(128,158,166),33,1450)
        path(c,[(-100,1400),(605,1205),(630,1197),(663,1160),(621,1145),(650,1117)],(145,173,176),5,.75)
        path(c,[(-60,1159),(481,1021),(597,1117)],(100,133,145),2,.6)
        # A foreshadowed architectural fracture, not a new prop.
        path(c,[(485,1149),(537,1115),(552,1130),(586,1114),(626,1149)],(14,34,48),4,.8)
        path(c,[(538,1115),(524,1083)],(14,34,48),2,.7)
        # Fixed curb. Blue's rear foot presses its right face at x178.
        poly(c,[(90,1177),(142,1155),(178,1178),(124,1202)],(106,129,139))
        poly(c,[(124,1202),(178,1178),(178,1260),(124,1281)],(51,76,91))
        poly(c,[(90,1177),(124,1202),(124,1281),(90,1257)],(34,55,71))
        path(c,[(142,1155),(178,1178),(178,1260)],(152,174,178),3,.8)
        # Existing lower stair ledge for Amber's planted foot; still architecture.
        ledge=[(571,1666),(686,1632),(749,1663),(631,1705)]
        poly(c,[(631,1705),(749,1663),(749,1710),(631,1750)],(20,42,56))
        poly(c,ledge,(73,103,113))
        path(c,[(631,1705),(749,1663)],(159,183,183),4,.7)
        poly(c,[(571,1666),(631,1705),(631,1750),(571,1707)],(37,63,76))
        for x,y,rx in [(396,1130,78),(231,1280,91)]:
            ellipse(c,x,y,rx,9,(140,182,193),.12)
        self.radial(c,653,1100,180,AMBER,.06)

    def amber_rescue(self,c):
        color=GOLD_BODY
        # Far leg searches; near leg is already supported on the lower step.
        self.limb(c,[(819,1456),(886,1546),(919,1669)],31,color,AMBER,True)
        self.limb(c,[(919,1669),(947,1680)],25,color,AMBER,True)
        self.limb(c,[(791,1450),(706,1550),(682,1650)],32,color,AMBER)
        self.limb(c,[(682,1650),(716,1657)],27,color,AMBER)
        ellipse(c,704,1662,38,6,INK,.67,3)
        a=(818,1301);b=(685,1174);e=ik(a,b,125,140,1)
        self.limb(c,[a,e,b],28,color,AMBER,True)
        self.wrist(c,e,b,AMBER);self.hand(c,b,-20,color,AMBER)
        self.limb(c,[(793,1309),(806,1448)],52,color,AMBER)
        self.limb(c,[(804,1262),(792,1310)],28,color,AMBER)
        self.head(c,(823,1211),44,color,AMBER,look=(-.75,-.5),angle=-17)
        # This arm carries the wrist grip; the same coordinates power the hook.
        a=(769,1300);b=(641,1090);e=ik(a,b,125,140,-1)
        self.limb(c,[a,e,b],29,color,AMBER)
        self.wrist(c,e,b,AMBER)
        self.hand(c,b,-28,color,AMBER)

    def blue_rescue(self,c):
        # Braced rear leg and planted knee. Body remains behind the edge.
        self.limb(c,[(283,1077),(218,1137),(183,1224)],31,back=True)
        self.limb(c,[(183,1224),(179,1192)],27,back=True)
        self.limb(c,[(306,1086),(364,1180),(276,1270)],33)
        self.limb(c,[(276,1270),(240,1279)],26)
        ellipse(c,355,1192,31,9,INK,.52,3)
        self.limb(c,[(429,970),(301,1077)],54)
        self.limb(c,[(429,927),(430,977)],29)
        self.head(c,(454,876),46,IVORY,BLUE,look=(.72,.3),angle=24)
        # Both arms have fixed 125/140 pixel bone lengths.
        for a,b,bend,back in [((413,965),(627,1071),-1,True),((451,994),(666,1114),1,False)]:
            e=ik(a,b,125,140,bend)
            self.limb(c,[a,e,b],28,back=back)
            self.wrist(c,e,b,BLUE)
        self.grip(c)

    def grip(self,c):
        """Two blue hands wrap Amber's forearm; no merged-fist shortcut."""
        for x,y,mirror in [(641,1086,1),(646,1116,-1)]:
            c.save();c.translate(x,y);c.rotate(-11);c.scale(mirror,1)
            # The palm meets its blue wrist. Four closed fingers cross the
            # actual amber forearm rather than forming a hole around empty air.
            c.drawRoundRect(skia.Rect.MakeLTRB(-25,-16,1,17),8,8,
                            paint(mix(IVORY,INK,.45)))
            c.drawRoundRect(skia.Rect.MakeLTRB(-24,-17,0,15),8,8,paint(IVORY))
            for j in range(4):
                yy=-13+j*7
                p2=skia.Path();p2.moveTo(-12,yy);p2.lineTo(12,yy)
                p2.quadTo(20,yy+1,17,yy+6)
                c.drawPath(p2,paint(mix(IVORY,BLUE,.08),1,6))
                path(c,[(-11,yy-1),(10,yy-1)],(244,252,250),1.2,.65)
            path(c,[(-18,14),(-6,4),(5,7)],IVORY,8)
            c.restore()
        # Small highlights at the contact, without a comic impact burst.
        path(c,[(644,1083),(651,1092)],(255,240,202),2,.9)

    def rain(self,c,seed=99,strength=1,close=False):
        rng=random.Random(seed)
        for i in range(round(185*strength)):
            x=rng.uniform(-50,1150);y=rng.uniform(400,1920)
            if not close and 590<x<720 and 1030<y<1160:
                continue
            if close and 360<x<720 and 840<y<1260:
                continue
            length=rng.uniform(15,42);front=i%7==0
            path(c,[(x,y),(x-7,y+length)],(165,204,218),1.7 if front else .8,
                 .23 if front else .10,1 if front else 0)
        for x,y in [(583,1209),(632,1200),(742,1690),(922,1757),(108,1408)]:
            path(c,[(x-4,y-3),(x,y-7),(x+5,y-3)],(174,210,220),1.2,.38)

    def typography(self,c,shot):
        # These are candidate film captions, not renderer status labels.
        scrim=skia.Paint(AntiAlias=True)
        scrim.setShader(skia.GradientShader.MakeLinear([(0,0),(0,720)],
            [rgba((4,12,21),.36),rgba((4,12,21),0)]))
        c.drawRect(skia.Rect.MakeLTRB(0,0,W,720),scrim)
        if shot=='hook':
            self.text(c,"DON'T LET",540,190,106,tracking=1.5,color=IVORY,max_width=874,glow=0)
            self.text(c,'GO.',540,330,154,tracking=1,color=AMBER,max_width=580,glow=0)
        elif shot=='training':
            self.text(c,'STILL',540,215,92,tracking=5,color=IVORY,max_width=800,glow=0)
            self.text(c,'ZERO.',540,344,131,tracking=2,color=BLUE,max_width=810,glow=0)
        else:
            self.text(c,'HOLD ON.',540,235,112,tracking=2,color=IVORY,max_width=850,glow=0)

    def finish(self,c,shot):
        # Gentle vignette preserves detail in the important corners.
        p=skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((540,1120),1370,
            [rgba(INK,0),rgba(INK,0),rgba((1,7,13),.6)],[0,.54,1]))
        c.drawRect(skia.Rect.MakeWH(W,H),p)
        self.typography(c,shot)

    def draw(self,shot):
        surface=skia.Surface(W*2,H*2);c=surface.getCanvas();c.scale(2,2)
        if shot=='training':
            self.training_environment(c);self.trainee(c);self.coach(c)
        else:
            if shot=='hook':
                # A second camera on the exact same rescue pose, not a new hand model.
                c.save();c.translate(540,1060);c.scale(2.45,2.45);c.translate(-650,-1093)
            self.rescue_environment(c);self.amber_rescue(c);self.blue_rescue(c)
            if shot=='hook':c.restore()
            self.rain(c,close=shot=='hook',strength=.82 if shot=='hook' else 1)
        self.finish(c,shot)
        return surface.makeImageSnapshot()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--shot',required=True,choices=['hook','training','rescue'])
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    renderer=Original();im=renderer.draw(args.shot)
    raw=im.encodeToData(skia.kPNG,100)
    import io
    final=Image.open(io.BytesIO(bytes(raw))).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
    final.save(args.output,optimize=True)
    print(json.dumps({'shot':args.shot,'width':W,'height':H,
        'file':str(args.output),'sha256':hashlib.sha256(args.output.read_bytes()).hexdigest(),
        'commit':os.environ.get('GITHUB_SHA'),'kind':'original-story-preview-still',
        'full_video_rendered':False},indent=2))


if __name__=='__main__':main()
