"""Observed gravity chamber at source 269.933 s, authored native contours.

Coordinates are the reference's 960 x 540 display space. This draws only the
room; character, chalk skeleton, x50 label and arrows belong to the actor/FX.
Every primitive is emitted as Blender geometry by native_canvas.Canvas.
No image, source frame, Cairo surface or custom render engine is used.
"""
from math import sin, cos, pi, atan2
import random


REFERENCE_ROOM = {
    'source_seconds': 269.933,
    'reference_size': [960, 540],
    'wall_corner': [536, 293],
    'vault_center_radii': [-19, 140, 250, 188],
    'window_quad': [[348, 113], [450, 132], [450, 218], [347, 205]],
    'tally_bounds': [240, 174, 104, 111],
    'vent_quad': [[379, 48], [426, 60], [425, 94], [379, 82]],
    'right_hanging_slats_bounds': [733, 191, 57, 65],
    'floor_contact': [453, 350],
    'floor_outer_ring': [636, 365, 286, 37],
    'status': 'authored from observed image; native render comparison still required',
}


def _poly(p, pts, color, outline=None, width=1):
    p.path([*pts[0], *pts[1:], 'Z'], color, outline, width)


def _batch_lines(p, paths, color, width):
    c = p.c
    c.new_path()
    for pts in paths:
        if len(pts) < 2:
            continue
        c.move_to(*pts[0])
        for v in pts[1:]:
            c.line_to(*v)
    c.set_source(color)
    c.set_line_width(width)
    c.stroke()


def _elliptic_band(p, cx, cy, rx, ry, irx, iry, a, b, color):
    n = max(3, int(abs(b - a) * 16))
    outer = [(cx + rx*cos(a+(b-a)*j/n), cy + ry*sin(a+(b-a)*j/n)) for j in range(n+1)]
    inner = [(cx + irx*cos(a+(b-a)*j/n), cy + iry*sin(a+(b-a)*j/n)) for j in range(n, -1, -1)]
    _poly(p, outer+inner, color)


def draw_room(p):
    """Emit the chamber at the original camera layout; caller owns finalize()."""
    r = random.Random(269933)
    # Continuous overscan allows the real shot's modest rise without blank edges.
    p.box(-400, -400, 1760, 1300, '10152d')
    _poly(p, [(-400,-400),(536,-400),(536,301),(-400,336)],
          p.grad((90,-80,540,330), ['171a35','302c45','2b3454']))
    _poly(p, [(536,-400),(1360,-400),(1360,329),(536,301)],
          p.grad((535,30,1010,280), ['302b43','202039','0d1128']))
    p.glow(327,230,205,131,'345cbe75')

    # Main metal plate seams: left wall recedes toward the right-hand corner.
    left_vertical = [(-70,-400,-48,330),(92,-400,105,323),
                     (226,-400,236,316),(349,-400,356,308),
                     (454,-400,460,302),(509,-400,514,299)]
    for x0,y0,x1,y1 in left_vertical:
        p.line([x0,y0,(x1,y1)], '151b2d', 2.1)
        p.line([x0+2,y0,(x1+2,y1)], '77717b24', .8)
    for pts in [((-400,-268),(536,94)),((-400,37),(536,195)),
                ((-400,303),(536,291))]:
        _batch_lines(p,[pts],'151b2d',2)
        _batch_lines(p,[[(x,y+1.6) for x,y in pts]],'aaa2a323',.75)
    for x in [594,613,715,865,1037,1223]:
        ybase = 301+(x-536)*.021
        p.line([x,-400,(x,ybase)], '141a2a', 2.4)
        p.line([x+2,-400,(x+2,ybase)], '7b738329', .8)
    for pts in [((536,88),(1360,-172)),((536,183),(1360,65)),
                ((536,291),(1360,313))]:
        _batch_lines(p,[pts],'151b2d',2)
        _batch_lines(p,[[(x,y+1.5) for x,y in pts]],'aaa2a323',.75)

    # Slightly inset structural corner; paired highlights are part of its depth.
    _poly(p, [(518,-400),(535,-400),(535,301),(518,299)], '252a3a')
    p.line([522,-400,(522,297)], '746e7828', 1.3)
    p.line([535,-400,(535,301)], '111b2d', 2.5)
    p.line([542,-400,(542,301)], '6e657826', 1)

    # Surface wear: large peeled islands and rusty trails define the original
    # wall. Sparse fine scratches support them, not a uniform confetti pattern.
    for color, count, width in [('9995ad15',85,.6),('c1a69c13',65,.75),
                                ('12162c36',90,.75),('627c9e22',75,.6)]:
        paths=[]
        for _ in range(count):
            x=r.uniform(-120,1100);y=r.uniform(-120,297)
            length=r.uniform(2,8);dy=r.uniform(-2,3)
            paths.append([(x,y),(x+length*.4,y+dy*.8),
                          (x+length,y+dy),(x+length*.74,y+dy+2)])
        _batch_lines(p,paths,color,width)
    for _ in range(155):
        x=r.uniform(235,955);y=r.uniform(-55,290)
        if 344<x<455 and 106<y<221:
            continue
        rx=r.uniform(2.5,10);ry=r.uniform(4,19)
        shape=[]
        for j in range(14):
            a=2*pi*j/14
            rad=r.uniform(.38,1)
            shape.append((x+rx*cos(a)*rad,y+ry*sin(a)*rad))
        _poly(p,shape,r.choice(['8e7e972b','79758f30','6d687f38',
                               'b09a9e20','8e687e22','14172c36']))
    rust=[]
    for _ in range(86):
        x=r.uniform(231,1000);y=r.uniform(-70,246)
        if 345<x<455 and 90<y<220:
            continue
        length=r.uniform(12,74)
        rust.append([(x,y),(x+r.uniform(-1,1),y+length*.45),
                     (x+r.uniform(-1.5,1.5),min(290,y+length))])
    _batch_lines(p,rust,'78434d29',1.6)
    seam_chips=[]
    for xbase in [230,354,458,511,595,713,866]:
        for _ in range(31):
            y=r.uniform(-40,290);x=xbase+r.uniform(-1.8,1.8)
            seam_chips.append([(x,y),(x+r.uniform(-1.3,1.3),y+r.uniform(.6,3.1))])
    _batch_lines(p,seam_chips,'c1bec94d',.8)

    # Rivet heads catch small highlights along metal joints.
    rivets=[]
    for x in [235,355,460,514,594,614,715,865]:
        for y in [8,69,145,210,284]:
            rivets.append((x+r.uniform(-1,1),y+r.uniform(-4,4)))
    for x,y in rivets:
        p.el(x,y,1.75,1.4,'171e30',None)
        p.line([x-.75,y-.6,(x+.5,y-.5)],'b0a6b34e',.7)

    # Large circular vault: clipped naturally by the camera on the left.
    p.el(-19,140,253,190,'101a2f', '0b1328', 3)
    p.el(-19,140,250,188,p.grad((-70,5,220,244),['11162f','20253f','10203f']),None)
    for j in range(15):
        a=-1.5+j*.19
        _elliptic_band(p,-19,140,250,188,236,178,a,a+.135,
                       '97712d' if j%2==0 else '0d142b')
    p.el(-19,140,236,178,'242843','0c142e',2.1)
    p.el(-19,140,225,170,None,'5360803b',1.1)
    p.el(-19,140,216,163,None,'111b30',2.4)
    p.el(-19,140,198,150,p.grad((-100,19,194,284),['10162e','162347','203562']), '0c142c',2.2)
    p.el(-19,140,190,144,None,'5a658b29',.8)
    for j in range(24):
        a=-pi+2*pi*j/24
        x=-19+226*cos(a);y=140+169*sin(a)
        p.el(x,y,3.4,3,'171c38','0d142e',1)
        p.el(x-.7,y-.8,1.1,.85,'52608133',None)
    for a in [-1.16,-.73,-.26,.24,.68,1.09]:
        x=-19+214*cos(a);y=140+161*sin(a)
        tang=atan2(161*cos(a),-214*sin(a))
        p.c.save();p.c.translate(x,y);p.c.rotate(tang)
        p.box(-11,-6,22,12,'222841','10162e',1.3)
        p.el(-5,0,2,2,'152139',None);p.el(5,0,2,2,'152139',None)
        p.c.restore()
    # Door's raised beams and inset utility plate.
    _poly(p,[(-270,58),(166,99),(173,117),(-270,79)],'17243e','101a2e',1.8)
    p.line([-270,62,(163,103)],'77809a26',1.1)
    _poly(p,[(-250,276),(144,260),(131,275),(-250,291)],'17243e','101a2e',1.8)
    _poly(p,[(-46,145),(43,151),(43,198),(-47,192)],'111d32','0e1529',2.2)
    _poly(p,[(-37,155),(33,160),(33,187),(-37,182)],'17223b','303b55',1.1)
    p.line([-24,169,(18,172)],'091426',4)
    vaultscratches=[]
    for _ in range(45):
        x=r.uniform(-80,203);y=r.uniform(8,303)
        if ((x+19)/203)**2+((y-140)/154)**2<1:
            vaultscratches.append([(x,y),(x+r.uniform(3,13),y+r.uniform(-2,3))])
    _batch_lines(p,vaultscratches,'8898bd20',.7)
    for _ in range(65):
        x=r.uniform(-80,214);y=r.uniform(2,311)
        if ((x+19)/229)**2+((y-140)/171)**2>=1:
            continue
        rx=r.uniform(2,9);ry=r.uniform(1,4.5)
        pts=[]
        for j in range(10):
            a=2*pi*j/10;d=r.uniform(.35,1)
            pts.append((x+rx*cos(a)*d,y+ry*sin(a)*d))
        _poly(p,pts,r.choice(['92a1be25','667ca735','101a3b48']))

    # Wall vent above the observation window.
    _poly(p,[(379,48),(426,60),(425,94),(379,82)],'29243f','1b1d36',2)
    _poly(p,[(384,55),(422,64),(421,86),(384,77)],'252440',None)
    slats=[[(385,57+3.2*j),(421,66+3.2*j)] for j in range(7)]
    _batch_lines(p,slats,'111d34',1.2)

    # Observation window: metal bevel and taupe glass with diagonal reflection.
    _poly(p,[(348,113),(450,132),(450,218),(347,205)],'17223b','0c162a',2.4)
    _poly(p,[(352,118),(447,136),(447,212),(352,201)],'66677d','373d56',1)
    _poly(p,[(357,124),(443,140),(443,206),(357,195)],'242440','181a32',1.4)
    _poly(p,[(359,137),(414,148),(414,202),(358,193)],
          p.grad((358,133,414,202),['514958','665a62','665d66']),None)
    _poly(p,[(357,124),(443,140),(414,148),(359,137)],'2a2747',None)
    _poly(p,[(414,148),(443,140),(443,206),(414,202)],'2b2a49',None)
    _poly(p,[(359,148),(359,155),(390,199),(397,200)],'b6afb0ad',None)
    _poly(p,[(359,160),(359,164),(383,197),(388,198)],'c4bec282',None)
    p.line([353,120,(446,137)],'94919f46',.8)
    p.line([348,113,(348,205),(450,218)],'7183a344',1)
    for x,y in [(353,129),(353,186),(447,149)]:
        p.el(x,y,2,2.2,'222641',None)

    # Dense chalk tally clusters; all strokes remain native geometry.
    tally_paths=[[],[],[]]
    for row in range(14):
        for col in range(9):
            x=242+col*10.6+r.uniform(-1.1,1.1)
            y=176+row*7.4+col*.35+r.uniform(-.8,.8)
            for tick in range(4):
                xx=x+tick*1.45
                tally_paths[(row+col)%3].append([(xx,y),(xx-.35,y+4.6)])
            tally_paths[(row+col)%3].append([(x-.7,y+3.7),(x+5.8,y+.7)])
    for paths,color in zip(tally_paths,['b8cbeb60','ced2df54','a8bfd96c']):
        _batch_lines(p,paths,color,.72)
    # A few looser tallies at window-right, partly hidden by actor.
    ticks=[]
    for row in range(5):
        for col in range(6):
            x=455+col*6.8;y=230+row*6.5
            ticks.extend([[(x,y),(x-.2,y+3.8)],[(x+2,y),(x+1.9,y+3.6)]])
    _batch_lines(p,ticks,'aebfcb35',.65)

    # Upper-right framed picture, only its lower left portion lies in the crop.
    _poly(p,[(711,-120),(1160,-196),(1160,30),(711,101)],'0d1427','0b1428',3)
    _poly(p,[(724,-108),(1147,-181),(1147,18),(724,79)],'152d43',None)
    _poly(p,[(724,0),(1147,-65),(1147,18),(724,79)],'173b38',None)
    _poly(p,[(724,41),(811,7),(893,-8),(959,8),(1147,-24),(1147,18),(724,79)],'174035',None)
    _poly(p,[(724,0),(750,0),(839,56),(811,60)],'47626837',None)
    p.line([712,100,(1160,29)],'31314a',2)

    # Pipes, wall fittings and the hanging mustard-colored slatted object.
    p.line([568,215,(723,202),(1000,177)],'101b30',11)
    p.line([568,212,(723,199),(1000,174)],'212b49',2.4)
    p.line([568,217,(723,204),(1000,179)],'37456348',.8)
    p.line([600,212,(600,264),(720,265),(720,207)],'151c2d',6)
    p.line([603,214,(603,261),(717,262),(717,208)],'55556b48',1.5)
    p.line([565,268,(722,269),(722,293)],'121c2d',4)
    p.box(663,250,14,11,'142541','132135',1)
    p.box(666,252,6,7,'21405c',None)
    p.path([733,194,(784,189),(789,238),(784,241),(783,248),
            (772,255,765,258,756,254),(746,250,741,249,734,253),'Z'],
           p.grad((733,192,785,255),['5d4726','654b2b','4b3927']), '151627',1.3)
    for j in range(9):
        x=737+j*5.6
        y=194-j*.5
        p.line([x,y,(x+.3,249+r.uniform(-2,2))], '2f2927',.85)
        p.line([x+1.4,y,(x+1.4,246)],'a27c3820',.6)

    # Skirting starts below the tallies, higher than the ground plane.
    _poly(p,[(-400,324),(536,306),(1360,319),(1360,329),(-400,337)],'10162a',None)
    _poly(p,[(218,288),(536,285),(536,310),(218,313)],'252840','12182d',1.7)
    _poly(p,[(536,287),(1360,305),(1360,324),(536,310)],'15172d',None)
    p.line([220,289,(535,286)],'64637d35',.7)
    _poly(p,[(358,295),(416,295),(416,302),(357,302)],'9a7140','242538',1.5)
    _poly(p,[(354,303),(416,302),(416,310),(354,310)],'735137','242538',1.5)
    p.line([358,295,(416,295)],'b091636e',1.1)
    floor_poly=[(-400,330),(536,306),(1360,319),(1360,900),(-400,900)]
    _poly(p,floor_poly,p.grad((0,310,0,670),['3b4260','2b3558','1a2545','111b34']),None)
    p.glow(466,340,325,63,'c4c1d460')
    p.glow(363,324,271,33,'bac5dd1c')

    # Authored source floor divisions. Most apparent curves are broad, faint
    # perspective circles; a bright fan of radial grid lines is absent.
    floorlines=[ [(-250,348),(311,324),(744,334),(1240,351)],
                 [(-250,380),(300,338),(711,348),(1240,363)],
                 [(-250,454),(233,390),(576,344),(812,322)],
                 [(299,323),(87,353),(-180,396)],
                 [(761,322),(893,349),(1093,394)] ]
    _batch_lines(p,floorlines,'a6b1cb12',.8)
    p.line([637,334,(616,361),(594,401),(565,456),(523,540)],'aebdda24',2.4)
    p.path([188,394,(384,451,753,480,1070,471)],None,'bbc7dd25',2.6)
    p.path([-120,443,(148,419,376,381,574,344)],None,'a3b2ce15',1.1)
    # One tilted wide ellipse and one restrained inner pressure mark.
    p.el(638,363,286,37,None,'b5c1dc1a',1.6,ang=.05)
    p.el(642,354,107,17,None,'b7b0c51c',.75,ang=.045)

    # The feet sit in a real irregular, shallow depression. A filled basin and
    # chipped lip reproduce occlusion without concentric wire contours.
    p.path([360,350,(367,341,408,338,451,339),
            (496,339,528,343,535,350),(537,357,492,365,446,362),
            (406,363,369,359,360,350),'Z'],
           p.grad((450,337,450,366),['a99fa34a','77718081','423e5955']),None,0)
    p.path([365,350,(373,344,391,342,405,342)],None,'d4c3c356',1.15)
    p.path([367,352,(384,359,416,360,443,359),
            (480,361,515,358,531,353)],None,'3f3c518c',1.1)
    p.path([482,341,(505,341,525,346,531,349)],None,'c7b8bf43',.85)
    # Small basin irregularities; the front lip partly hides the loaded feet.
    p.el(413,351,14,2.2,'13162967',None)
    p.el(490,351,17,2.2,'14182b67',None)
    rimchips=[]
    for _ in range(42):
        a=r.random()*2*pi
        x=449+88*cos(a);y=350+11*sin(a)
        rimchips.append([(x,y),(x+r.uniform(-3,3),y+r.uniform(-2,2)),
                         (x+r.uniform(1,5),y+r.uniform(-1.5,1.5))])
    _batch_lines(p,rimchips,'c3afb253',.7)
    # Observed cracks branch asymmetrically out of the contact patch.
    _batch_lines(p,[[(443,355),(437,360),(444,364),(433,371),(427,380),(425,385)],
                    [(438,356),(406,359),(381,366),(339,377),(292,388),
                     (228,398),(196,414),(113,435)],
                    [(497,354),(526,360),(550,369),(588,375),(659,383)],
                    [(406,350),(389,349),(373,353),(358,353)],
                    [(425,349),(422,345),(411,342)],
                    [(485,347),(496,344),(512,346)]], '101c35bf',1.15)
    p.line([443,355,(437,360),(444,364),(433,371),(427,380),(425,385)],'111b31b8',1.65)
    scuffs=[]
    for _ in range(96):
        a=r.random()*2*pi;u=r.random()**.5
        x=450+94*cos(a)*u;y=351+15*sin(a)*u
        scuffs.append([(x,y),(x+r.uniform(2,9),y+r.uniform(-1,1))])
    _batch_lines(p,scuffs,'2a2b3d35',.6)
    # Dark scraped/granular patch to the right of the basin is visibly distinct.
    for _ in range(66):
        a=r.random()*2*pi;u=r.random()**.5
        x=610+69*cos(a)*u;y=352+12*sin(a)*u
        w=r.uniform(1.5,8);h=r.uniform(.5,2.2)
        _poly(p,[(x-w,y),(x-w*.4,y-h),(x+w*.35,y-h*.7),
                 (x+w,y),(x+w*.6,y+h),(x-w*.6,y+h*.4)],
              r.choice(['2530445a','242b414d','34344948','1d2c435a']))
    # Light scratches on the wider floor; retain the dark foreground falloff.
    floorwear=[]
    for _ in range(42):
        x=r.uniform(50,930);y=r.uniform(319,430)
        floorwear.append([(x,y),(x+r.uniform(3,17),y+r.uniform(-.8,.8))])
    _batch_lines(p,floorwear,'b4bad00c',.6)
    # Separate elliptical floor falloff keeps the lit basin while suppressing
    # the source's dark blue foreground and side edges.
    p.c.save();p.c.new_path();p.c.move_to(*floor_poly[0])
    for pt in floor_poly[1:]:p.c.line_to(*pt)
    p.c.close_path();p.c.clip()
    p.c.translate(466,343);p.c.scale(620,292)
    p.box(-3,-4,6,8,p.grad((0,0,1),[(0,'0b0d2600'),(.23,'0b0d2600'),
              (.49,'0b102a43'),(.72,'080e27a0'),(1,'060b24db')]))
    p.c.restore()
    p.box(-400,-400,1760,1300,p.grad((486,269,657),
          [(0,'07091d00'),(.42,'07091d00'),(.73,'070b232c'),(1,'0409208c')]))

