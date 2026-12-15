"""Scoped R03 guard body and continuous-sleeve correction.

Authored native guard views for F7692..7743, F7786..7824.

The face views and body poses are independent semantic geometry, authored after
direct source review. The frozen guard module supplies only its curve morph and
coin primitive. No image, source raster, vector trace, or external asset is read.
"""
import importlib.util
import math
from pathlib import Path
from native import mix
from support import Draw,keyed,ease,clamp

ROOT=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('guard_pair_frozen_semantics',ROOT.parent/'guard_window_4307_r01/art.py')
G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)

INK='242537';FINE='53566B';SUIT='7C89A5';SUIT_LIT='8392AF';SUIT_MID='697793'
SUIT_DARK='525F78';SIDE='171B30';RIM='A6B9FF';SKIN='BBA79E';SKIN_SH='927C77'

def sub(d,x,y,s=1,sy=None,angle=0):
    xx,yy=d.points([(x,y)])[0]
    return Draw(d.c,xx,yy,d.sx*s,d.sy*(s if sy is None else sy),d.angle+angle)

def morph(d,a,b,t,fill,stroke=INK,width=1):
    d.path(G.blend(a,b,clamp(t),90),fill,stroke,width)

def eye(d,x,y,w,h,openness=1,pupil=0):
    o=clamp(openness)
    d.path([(x-w-2,y-h-3),(x-1,y-h-7),(x+w+3,y-h-1),(x+w+2,y+1),(x-w-1,y+1)],'9E9698',None)
    if o<.12:
        d.line([(x-w,y),(x,y+1),(x+w,y-1)],INK,1.25)
        return
    hh=h*o
    d.path([(x-w,y),(x-w*.4,y-hh),(x+w*.3,y-hh*1.05),(x+w,y),(x+w*.3,y+hh*.72),(x-w*.4,y+hh*.65)],'D7DADC',INK,.75)
    d.ellipse(x+pupil,y-.6,hh*.63,hh*.91,'657D95','37485D',.65,n=28)
    d.ellipse(x+pupil,y-.5,hh*.32,hh*.57,'172234',None,n=22)
    d.ellipse(x+pupil-hh*.19,y-hh*.4,hh*.18,hh*.21,'E6E9EB',None,n=20)
    d.line([(x-w,y-1),(x-w*.2,y-hh-1),(x+w*.55,y-hh*.7),(x+w,y)],INK,.8)

def buzz_head(d,mouth=0,up=0):
    # Compact low-angle three-quarter face; jaw and cheek are independent fills.
    d.path('M -42 38 Q -46 15 -29 5 Q -5 -11 22 0 Q 45 8 46 32 L 46 73 Q 45 100 25 105 Q 3 111 -20 91 Q -40 78 -44 58 Z',SKIN,INK,1.35)
    d.path('M -40 40 L -17 40 L 10 69 L 24 83 L 39 75 L 44 49 L 47 74 Q 44 101 25 106 Q 1 111 -20 91 Q -39 77 -42 60 Z',SKIN_SH,None)
    d.path('M -42 41 Q -49 13 -26 3 Q -6 -10 22 0 Q 40 7 44 24 L 29 16 L 9 17 L -12 22 L -30 35 Z','695E60',INK,.9)
    d.line('M -27 2 Q -4 -9 20 0 Q 34 5 39 14','A5B6E9',.9)
    d.path('M -41 42 Q -49 38 -47 49 L -44 62 Q -41 69 -37 62 L -37 48 Z','B8A095','665B5C',.65)
    d.line('M -44 45 Q -39 43 -40 49 L -42 54 L -40 59','806E69',.65)
    d.path('M -4 30 Q 5 24 16 31 L 15 36 L 4 34 Z','42393A',None)
    d.path('M 29 29 Q 37 24 43 30 L 43 35 L 29 35 Z','42393A',None)
    # Intentionally sleepy lids throughout this reaction; no invented blink.
    d.path('M -5 42 Q 4 39 16 43 Q 9 48 0 46 Z','BFC0BF',None)
    d.ellipse(8,43.5,3.3,1.9,'4B4848',None,n=24)
    d.line('M -5 42 Q 5 41 16 43',INK,1.25)
    d.path('M 29 42 Q 35 39 43 41 Q 39 46 31 45 Z','BFC0BF',None)
    d.ellipse(37,42.4,2.3,1.7,'4B4848',None,n=22)
    d.line('M 29 42 Q 36 40 43 41',INK,1.15)
    d.line('M 24 49 L 26 55 M 29 58 Q 35 63 32 66','655755',.8)
    d.path('M 15 68 Q 23 64 31 64 L 33 61 L 34 67 Q 27 71 15 70 Z','302634',None)
    d.line('M 19 72 Q 26 75 30 72','A99488',1)
    d.path('M 15 75 L 31 75 L 35 82 L 30 88 L 20 88 L 14 82 Z','AA9385',None)
    if mouth>.1:
        d.path([(16,81),(24,82-mouth*2),(31,80),(29,84+mouth*5),(23,86+mouth*4),(17,84)],'594447',None)
        d.line([(18,83+mouth*4),(24,85+mouth*4),(30,83+mouth*3)],'C0A698',.9)
    else:d.line('M 18 83 Q 26 78 32 82','64524C',1)
    d.line('M -14 58 Q -10 86 14 98 M -9 51 L -14 55 M 22 92 L 24 95 M 27 92 L 28 96','87716A',.42)
    d.line([(31,83),(53,87-up*3)],'C6B79F',.7)

def tall_head(d,turn=0,openness=1,left=False,mouth=0):
    # A right-three-quarter view turns into a separately authored frontal view.
    a='M -42 58 Q -48 37 -27 26 Q 3 15 25 28 Q 44 37 45 67 L 48 112 Q 49 151 29 157 Q 13 162 -6 145 L -31 126 L -45 101 Z'
    b='M -45 57 Q -47 31 -25 23 Q 3 13 28 27 Q 47 39 45 67 L 44 109 Q 37 142 13 158 Q -7 164 -27 139 L -42 112 Z'
    morph(d,a,b,turn,'C1B2AC',INK,1.6)
    a='M 39 66 L 45 70 L 49 112 Q 50 153 29 158 Q 15 163 -8 145 L -34 123 L -43 107 L -30 118 L -3 137 L 20 151 L 34 150 L 43 130 Z'
    b='M 37 51 L 46 66 L 44 109 Q 37 142 13 158 Q -7 164 -27 139 L -38 122 L -23 132 L -4 150 L 9 154 L 26 140 L 36 118 Z'
    morph(d,a,b,turn,'26283B',None,0)
    if left:
        d.path('M 29 49 L 44 58 L 44 108 Q 35 142 12 158 L -6 152 L 5 138 L 17 127 L 24 102 Z','292B40',None)
    # Swept short hair and three separate crown tufts are semantic geometry.
    a='M -45 91 Q -53 55 -30 39 L -8 28 L -5 5 L 5 0 L 1 27 L 7 27 L 16 1 L 28 -4 L 17 29 L 25 30 L 34 7 L 42 5 L 31 35 Q 46 40 49 48 L 15 47 L -10 52 L -31 67 Z'
    b='M -48 64 Q -47 35 -26 27 L -35 7 L -31 1 L -22 5 L -17 24 L -9 24 L -16 3 L -8 -5 L 1 3 L 4 23 L 12 24 L 13 2 L 22 -2 L 26 8 L 21 26 Q 44 34 48 62 L 33 54 L 12 49 L -12 53 Z'
    morph(d,a,b,turn,'705B43',INK,1.3)
    a='M -40 55 Q -13 35 15 35 Q 34 36 44 44 L 11 43 L -10 48 L -35 62 Z'
    b='M -44 44 Q -15 27 12 33 L 38 42 L 41 48 L 12 44 L -13 47 L -47 56 Z'
    morph(d,a,b,turn,'A39488',None,0)
    if turn>.5:
        d.path('M -31 2 L -22 7 L -18 23 L -23 22 L -31 11 Z','252737',None)
        d.path('M -9 -3 L 0 4 L 3 22 L -4 21 L -12 5 Z','252737',None)
        d.path('M 22 1 L 26 8 L 21 26 L 18 22 L 17 9 Z','252737',None)
    ex1=9*(1-turn)-25*turn;ex2=40*(1-turn)+21*turn
    if left:ex1=-35;ex2=-2
    ey=86;open_now=openness*(.72 if left else 1)
    for ex,w in [(ex1,10),(ex2,8.3)]:
        d.path([(ex-w,ey-15),(ex-3,ey-19),(ex+5,ey-18),(ex+w,ey-14),(ex+w,ey-12),(ex-w,ey-12)],'64574E',None)
        eye(d,ex,ey,w,7.0,open_now,(-1.4 if left else 1.8))
    nx=39*(1-turn)+2*turn
    if left:nx=-18
    d.path([(nx-9,ey+2),(nx-12,118),(nx-7,121),(nx+9,118),(nx+7,114)],'9B8D8B',None)
    d.line([(nx+2,ey+2),(nx+7,111),(nx+12,116),(nx+7,119)],'595054',.9)
    d.path([(nx-9,118),(nx+11,116),(nx+7,121),(nx-3,122)],'292332',None)
    mx=nx-4
    d.line([(mx-13,133),(mx-6,136),(mx+1,136),(mx+8,133)],'5D4D50',1)
    if mouth>.1:
        d.path([(mx-13,132),(mx-6,135),(mx+3,135),(mx+9,131),(mx+3,139+mouth*7),(mx-4,141+mouth*6),(mx-11,137)],'51424A',None)
    d.line([(mx-8,143+mouth*5),(mx-1,145+mouth*5),(mx+5,143+mouth*4)],'A19391',1.2)
    d.line([(nx-12,124),(nx-15,136)],'8C7E80',.5)
    d.line([(ex1-11,101),(ex1-14,105)],'A18E8C',.5)
    # Visible ear changes side with the authored view rather than affine face reuse.
    if turn<.6:
        d.path('M -42 94 Q -51 88 -48 103 L -44 116 Q -38 122 -36 113 L -36 101 Z','BFAEA7','635559',.7)
        d.line('M -45 98 Q -39 95 -39 103 L -41 106 L -39 112','8C7B78',.6)
    else:
        d.path('M 45 91 Q 53 84 53 100 L 52 112 Q 47 121 44 112 Z','BCA69B','5E5457',.8)
        d.line('M 49 94 L 50 104 L 47 109','897774',.7)

def palm(d,x,y,s=1,angle=0,kind='down'):
    p=sub(d,x,y,s,angle=angle)
    # Local hand shapes adapt the frozen guard's semantic finger construction,
    # with separate palms and cool light matching this later corridor.
    if kind=='up':
        p.path('M -12 -5 L 6 -8 L 13 -2 Q 24 4 21 10 L 14 12 L 5 9 Q -6 16 -16 9 L -28 -1 Q -33 -7 -27 -10 Q -23 -9 -20 -3 L -23 -12 Q -23 -18 -18 -13 L -11 -4 Z',SKIN,INK,1)
        p.line('M -19 -4 Q -14 7 -8 8 M -13 -3 Q -8 6 -2 7 M -5 -3 Q 2 4 7 5 M 3 -7 Q 11 -5 10 0','79665F',.7)
        p.path('M 9 -7 L 16 -3 L 13 1 L 6 -3 Z',RIM,None)
    elif kind=='fist':
        p.path('M -11 -5 L 9 -5 L 14 5 L 10 13 L 4 13 L 1 16 L -5 15 L -9 17 L -14 14 L -17 15 Q -21 11 -18 6 Z',SKIN,INK,1)
        p.line('M -12 5 Q -4 2 -6 13 M -5 3 Q 2 0 2 12 M 2 2 Q 9 0 9 11','79665F',.75)
        p.line('M -10 -3 L 9 -1',RIM,1.3)
    else:
        p.path('M -10 -8 L 8 -7 L 10 5 L 15 17 L 14 28 Q 10 33 8 25 L 7 19 L 8 39 Q 5 43 2 40 L 1 22 L 2 44 Q -2 48 -5 43 L -6 23 L -6 39 Q -10 42 -12 37 L -13 20 Q -17 24 -18 20 L -15 7 Z',SKIN,INK,1)
        p.line('M -10 13 L -7 17 M -6 21 L -5 30 M 1 21 L 2 31 M 7 18 L 8 25 M -11 32 L -7 32 M -4 37 L 1 37 M 3 34 L 7 34','7F6B64',.6)

def arm(d,shoulder,elbow,wrist,w1=28,w2=20,hand='down',handscale=1):
    # One continuous native sleeve contour. The R02 separate shoulder ellipse
    # is replaced by a curved cap joined to the sleeve, retaining its pose.
    sx,sy=shoulder;ex,ey=elbow;wx,wy=wrist
    def normal(a,b,w):
        vx,vy=b[0]-a[0],b[1]-a[1];length=math.hypot(vx,vy) or 1
        return(-vy/length*w,vx/length*w)
    n1=normal(shoulder,elbow,w1);n2=normal(elbow,wrist,w2)
    length=math.hypot(ex-sx,ey-sy) or 1;ux=(ex-sx)/length;uy=(ey-sy)/length
    cx=sx-ux*w1*.62;cy=sy-uy*w1*.62
    def point(x,y):return f'{x:.5f} {y:.5f}'
    def contour(scale=1):
        a=(sx+n1[0]*scale,sy+n1[1]*scale);z=(sx-n1[0]*scale,sy-n1[1]*scale)
        return ('M '+point(*a)+' Q '+point(cx+n1[0]*scale,cy+n1[1]*scale)+' '+point(cx,cy)
                +' Q '+point(cx-n1[0]*scale,cy-n1[1]*scale)+' '+point(*z)
                +' L '+point(ex-n1[0]*scale,ey-n1[1]*scale)
                +' Q '+point(ex-n2[0]*scale,ey-n2[1]*scale)+' '+point(ex-n2[0]*scale*.88,ey-n2[1]*scale*.88)
                +' L '+point(wx-n2[0]*scale,wy-n2[1]*scale)
                +' L '+point(wx+n2[0]*scale,wy+n2[1]*scale)
                +' L '+point(ex+n2[0]*scale,ey+n2[1]*scale)
                +' Q '+point(ex+n1[0]*scale,ey+n1[1]*scale)+' '+point(ex+n1[0]*scale*.97,ey+n1[1]*scale*.97)+' Z')
    d.path(contour(),SIDE,INK,1.15)
    d.path(contour(.91),SUIT,None)
    # Rounded shoulder cloth highlights stay inside the continuous silhouette.
    a=(sx+n1[0]*.88,sy+n1[1]*.88);z=(sx-n1[0]*.70,sy-n1[1]*.70)
    d.path('M '+point(*a)+' Q '+point(cx+n1[0]*.8,cy+n1[1]*.8)+' '+point(cx+ux*2,cy+uy*2)
           +' Q '+point(cx-n1[0]*.70,cy-n1[1]*.70)+' '+point(*z)
           +' L '+point(sx+ux*w1*1.3-n1[0]*.35,sy+uy*w1*1.3-n1[1]*.35)
           +' Q '+point(sx+ux*w1*1.5,sy+uy*w1*1.5)+' '+point(sx+ux*w1*.8+n1[0]*.6,sy+uy*w1*.8+n1[1]*.6)+' Z',SUIT_LIT,None)
    d.line('M '+point(*a)+' Q '+point(cx+n1[0]*.65,cy+n1[1]*.65)+' '+point(cx+ux*1.5,cy+uy*1.5),RIM,1.35)
    d.line([(sx*.55+ex*.45,sy*.55+ey*.45),(sx*.25+ex*.75,sy*.25+ey*.75)],FINE,.75)
    d.line([(ex+n2[0]*.72,ey+n2[1]*.72),(ex,ey+4),(ex-n2[0]*.58,ey-n2[1]*.58)],SUIT_DARK,1.65)
    angle=math.atan2(wy-ey,wx-ex)-math.pi/2
    d.ellipse(wx,wy,w2,w2*.32,SUIT_MID,FINE,.7,angle=angle,n=40)
    palm(d,wx,wy+7,handscale,0 if hand=='up' else angle,hand)

def torso(d,tall=False):
    y=220 if tall else 145
    # Broader chest and curved waist; faces, camera and timing remain R02.
    d.path(f'M -82 {y+15} Q -94 {y-4} -73 {y-11} L -45 {y-31} L -31 {y-48} L 27 {y-45} Q 49 {y-28} 76 {y-13} Q 98 {y+1} 97 {y+28} L 83 {y+79} Q 68 {y+130} 70 {y+164} Q 75 {y+197} 78 {y+224} Q 14 {y+239} -70 {y+227} Q -67 {y+181} -74 {y+144} Q -88 {y+94} -88 {y+60} Z',SUIT,INK,1.3)
    d.path(f'M 80 {y+6} Q 103 {y+6} 97 {y+34} L 83 {y+79} Q 68 {y+130} 70 {y+164} L 78 {y+224} L 65 {y+227} Q 53 {y+174} 60 {y+129} Q 72 {y+77} 80 {y+6} Z',SIDE,None)
    d.path(f'M -72 {y+35} Q -43 {y+74} 0 {y+80} Q 40 {y+77} 83 {y+44} L 77 {y+96} Q 49 {y+106} 38 {y+130} Q 21 {y+156} 45 {y+197} L 58 {y+228} L 7 {y+232} L 2 {y+163} Q -37 {y+167} -62 {y+127} Q -75 {y+92} -72 {y+35} Z',SUIT_MID,None)
    neck_top=y-(80 if tall else 56)
    d.path([(-30,neck_top),(24,neck_top+3),(26,y-29),(15,y+3),(-10,y+7),(-29,y-11)],SKIN,INK,.9)
    d.path([(-30,neck_top),(24,neck_top+4),(19,y-26),(-5,y-24),(-23,y-37)],'917C79',None)
    d.path(f'M -31 {y-43} L -11 {y+1} L 4 {y+1} L 26 {y-44} L 45 {y+9} Q 0 {y+14} -50 {y+12} Z',SUIT_MID,INK,1)
    d.path(f'M -49 {y+12} Q 0 {y+16} 45 {y+10} L 47 {y+16} Q 0 {y+26} -48 {y+19} Z',SUIT_DARK,None)
    d.line([(-2,y+22),(0,y+69),(2,y+125),(4,y+211)],'3E475E',.85)
    for xx,yy in [(-2,y+26),(0,y+73),(2,y+125),(4,y+181)]:d.ellipse(xx,yy,2.6,1.2,'364157',None,n=22)
    d.line(f'M -62 {y+110} Q -34 {y+108} -15 {y+118}',FINE,.65)
    d.line(f'M 17 {y+119} Q 38 {y+110} 59 {y+111}',FINE,.65)
    d.path(f'M -69 {y+211} Q 0 {y+229} 75 {y+211} L 79 {y+226} Q 0 {y+246} -70 {y+227} Z',SIDE,INK,.8)
    d.path(f'M -70 {y+227} Q 0 {y+246} 79 {y+226} L 80 {y+236} Q 0 {y+253} -70 {y+238} Z',SUIT_MID,FINE,.65)

def legs(d,tall=False):
    y=428 if tall else 353
    if not tall:
        # Seated thighs travel forward from the hip, with foreshortened raised
        # knees. The hands land on these surfaces, rather than between legs.
        d.path(f'M 29 {y+8} Q -3 {y-22} -39 {y-18} Q -66 {y-12} -92 {y+13} L -223 {y+131} Q -245 {y+151} -244 {y+185} L -253 {y+277} L -178 {y+278} L -160 {y+194} Q -155 {y+174} -137 {y+158} L -1 {y+62} Z',SUIT,INK,1.4)
        d.path(f'M 18 {y+17} L -1 {y+62} L -137 {y+158} Q -155 {y+174} -160 {y+194} L -178 {y+278} L -209 {y+278} L -199 {y+181} L -176 {y+145} L -62 {y+53} Z',SIDE,None)
        d.path(f'M 63 {y+4} Q 81 {y-7} 90 {y+12} Q 97 {y+39} 83 {y+59} L -35 {y+193} L -60 {y+286} L -123 {y+282} L -116 {y+184} L -38 {y+76} Q -1 {y+18} 25 {y+4} Z',SUIT_MID,INK,1.3)
        d.path(f'M 83 {y+18} Q 92 {y+39} 78 {y+59} L -42 {y+193} L -60 {y+286} L -87 {y+285} L -75 {y+190} L 18 {y+78} Z',SIDE,None)
        d.path([(-90,y+10),(-57,y-14),(-39,y-19),(-14,y-11),(-51,y-5)],RIM,None)
        d.path([(18,y+10),(42,y-2),(63,y-2),(77,y+6),(57,y+12),(29,y+19)],RIM,None)
        d.line([(-237,y+151),(-218,y+166),(-198,y+160),(-182,y+141)],FINE,.85)
        d.line([(-111,y+184),(-95,y+199),(-70,y+195)],FINE,.8)
    else:
        d.path(f'M -53 {y+1} L 8 {y+25} L -28 {y+90} L -79 {y+176} L -86 {y+265} L -145 {y+267} L -139 {y+164} L -95 {y+85} Z',SUIT,INK,1.3)
        d.path(f'M -2 {y+23} L 8 {y+25} L -28 {y+90} L -79 {y+176} L -86 {y+265} L -112 {y+267} L -109 {y+164} L -64 {y+87} Z',SIDE,None)
        d.path(f'M -2 {y+35} Q 0 {y-4} 35 {y-13} Q 77 {y-24} 96 {y+17} L 119 {y+100} L 144 {y+254} L 76 {y+265} L 34 {y+129} Q 14 {y+79} -2 {y+35} Z',SUIT_MID,INK,1.4)
        d.path(f'M 68 {y-13} Q 89 {y-5} 96 {y+17} L 119 {y+100} L 144 {y+254} L 127 {y+257} L 100 {y+105} L 77 {y+29} Z',SUIT_DARK,None)
        d.path([(15,y-6),(35,y-14),(61,y-13),(80,y-2),(78,y+5),(57,y+10),(26,y+4)],RIM,None)
        d.line([(39,y+14),(51,y+70),(68,y+144)],FINE,.75)

def buzz_actor(d,f,wide=False):
    if wide:legs(d,False)
    torso(d,False)
    if wide:
        arm(d,(-73,156),(-147,280),(-132,380),25,21,'down',.95)
        arm(d,(72,154),(110,276),(14,385),28,20,'up',1.22)
    else:
        arm(d,(-76,156),(-171,282),(-197,378),27,23,'down',1)
        arm(d,(76,155),(111,265),(126,366),31,23,'down',1)
    mouth=keyed(f,[(7692,0),(7716,0),(7719,.4),(7726,.25),(7733,.15),(7737,.12),(7743,.7)]) if f<7786 else keyed(f,[(7786,0),(7791,0),(7794,.25),(7797,.05),(7798,.15),(7824,.15)])
    buzz_head(d,mouth)

def tall_actor(d,f,wide=False):
    if wide:legs(d,True)
    torso(d,True)
    if wide:
        arm(d,(-78,230),(-144,357),(-128,514),29,24,'down',1.08)
        drop=ease(keyed(f,[(7798,0),(7800,0),(7803,1),(7824,1)]))
        ex=230*(1-drop)+164*drop;ey=321*(1-drop)+384*drop
        wx=127*(1-drop)+122*drop;wy=438*(1-drop)+521*drop
        arm(d,(85,229),(ex,ey),(wx,wy),31,24,'fist' if f<7805 else 'down',1.04)
        if 7801<=f<=7804:
            t=1-abs(f-7802.0)/3
            for a,b in [((-32,9),(-18,17)),((-19,-20),(-5,-2)),((25,-21),(11,1)),((45,2),(22,12))]:
                d.line([(wx+a[0],wy+20+a[1]),(wx+b[0],wy+20+b[1])],mix('BFC7D3','F4F0D9',t),2.2)
    else:
        arm(d,(-78,231),(-145,389),(-165,513),30,25,'down',1.1)
        arm(d,(85,231),(202,367),(268,466),32,26,'down',1.1)
    turn=keyed(f,[(7692,0),(7730,0),(7731,.08),(7732,.48),(7733,1),(7743,1)]) if not wide else keyed(f,[(7798,0),(7804,0),(7805,.65),(7806,1),(7824,1)])
    blink=keyed(f,[(7692,1),(7707,1),(7708,.45),(7709,.05),(7711,.05),(7712,.28),(7713,.7),(7714,1),(7743,1)]) if not wide else 1
    tall_head(d,turn,blink,left=wide and f>=7806,mouth=.55 if wide and f>=7806 else 0)

def medium(d,f):
    lean=ease(keyed(f,[(7692,0),(7738,0),(7743,1)]))
    buzz_actor(sub(d,385-79*lean,245-20*lean,angle=-.18*lean),f)
    tall_actor(sub(d,645,154),f)

def reaction(d,f):
    buzz_actor(sub(d,511,91,2.05,2.22),f)
    # A fragment of the other guard's shoulder remains at the lower right edge.
    d.path('M 804 560 Q 815 469 849 463 L 890 458 L 915 443 L 962 427 L 980 560 Z',SUIT,INK,1.8)
    d.path('M 844 466 L 875 459 L 883 466 L 857 472 Z',RIM,None)

def wide_pair(d,f):
    buzz_actor(sub(d,349,51,.94),f,True)
    tall_actor(sub(d,574,-10,.91),f,True)

