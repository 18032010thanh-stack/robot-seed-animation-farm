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
    p.box(-400, -400, 1760, 1300, '11192e')
    _poly(p, [(-400,-400),(536,-400),(536,301),(-400,336)],
          p.grad((90,-80,540,330), ['141b30','343346','313647']))
    _poly(p, [(536,-400),(1360,-400),(1360,329),(536,301)],
          p.grad((535,30,1010,280), ['343143','25283b','111a2c']))

    # Main metal plate seams: left wall recedes toward the right-hand corner.
    left_vertical = [(-70,-400,-48,330),(92,-400,105,323),
                     (226,-400,236,316),(349,-400,356,308),
                     (454,-400,460,302),(509,-400,514,299)]
    for x0,y0,x1,y1 in left_vertical:
        p.line([x0,y0,(x1,y1)], '151b2d', 2.1)
        p.line([x0+2,y0,(x1+2,y1)], '77717b24', .8)
    for pts in [((-400,-97),(536,88)),((-400,20),(536,178)),
                ((-400,168),(536,256)),((-400,303),(536,291))]:
        _batch_lines(p,[pts],'151b2d',2)
        _batch_lines(p,[[(x,y+1.6) for x,y in pts]],'aaa2a323',.75)
    for x in [594,613,715,865,1037,1223]:
        ybase = 301+(x-536)*.021
        p.line([x,-400,(x,ybase)], '141a2a', 2.4)
        p.line([x+2,-400,(x+2,ybase)], '7b738329', .8)
    for pts in [((536,88),(1360,-172)),((536,178),(1360,65)),
                ((536,256),(1360,236)),((536,291),(1360,313))]:
        _batch_lines(p,[pts],'151b2d',2)
        _batch_lines(p,[[(x,y+1.5) for x,y in pts]],'aaa2a323',.75)

    # Slightly inset structural corner; paired highlights are part of its depth.
    _poly(p, [(518,-400),(535,-400),(535,301),(518,299)], '252a3a')
    p.line([522,-400,(522,297)], '746e7828', 1.3)
    p.line([535,-400,(535,301)], '111b2d', 2.5)
    p.line([542,-400,(542,301)], '6e657826', 1)

    # Surface wear is vector scratch geometry. Batch same-color marks into meshes.
    for color, count, width in [('a29caa20',270,.85),('d1b0a019',150,1.4),
                                ('151b2d57',170,1.15),('717e9b36',120,.75)]:
        paths=[]
        for _ in range(count):
            x=r.uniform(-120,1100);y=r.uniform(-120,297)
            length=r.uniform(2,11);dy=r.uniform(-4,5)
            paths.append([(x,y),(x+length*.4,y+dy*.8),
                          (x+length,y+dy),(x+length*.74,y+dy+2)])
        _batch_lines(p,paths,color,width)
    # Broad chipped paint flakes, mostly vertical and diagonal, not noise pixels.
    for _ in range(112):
        x=r.uniform(235,955);y=r.uniform(-40,290)
        if 344<x<455 and 106<y<221:
            continue
        w=r.uniform(2,6);h=r.uniform(3,12)
        _poly(p,[(x,y),(x+w*.6,y+h*.18),(x+w,y-h*.2),
                 (x+w*.8,y+h*.7),(x+w*.35,y+h),(x-w*.2,y+h*.47)],
              r.choice(['a2a0ac16','877c811c','b1978216','121c3026']))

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
    p.el(-19,140,250,188,p.grad((-70,5,220,244),['172039','28314a','12243f']),None)
    for j in range(15):
        a=-1.5+j*.19
        _elliptic_band(p,-19,140,250,188,236,178,a,a+.135,
                       'b28c3b' if j%2==0 else '111b31')
    p.el(-19,140,236,178,'28324b','0e182e',2.4)
    p.el(-19,140,225,170,None,'59647d56',1.3)
    p.el(-19,140,216,163,None,'111b30',2.4)
    p.el(-19,140,198,150,p.grad((-100,19,194,284),['16223b','1b2b49','223654']), '101a30',2.2)
    p.el(-19,140,190,144,None,'64708b35',1)
    for j in range(24):
        a=-pi+2*pi*j/24
        x=-19+226*cos(a);y=140+169*sin(a)
        p.el(x,y,3.4,3,'1a2540','0e1830',1)
        p.el(x-.7,y-.8,1.1,.85,'5c68806b',None)
    for a in [-1.16,-.73,-.26,.24,.68,1.09]:
        x=-19+214*cos(a);y=140+161*sin(a)
        tang=atan2(161*cos(a),-214*sin(a))
        p.c.save();p.c.translate(x,y);p.c.rotate(tang)
        p.box(-11,-6,22,12,'28324b','111b30',1.4)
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
    for _ in range(90):
        x=r.uniform(-80,203);y=r.uniform(8,303)
        if ((x+19)/203)**2+((y-140)/154)**2<1:
            vaultscratches.append([(x,y),(x+r.uniform(3,13),y+r.uniform(-2,3))])
    _batch_lines(p,vaultscratches,'a3afbe23',1)

    # Wall vent above the observation window.
    _poly(p,[(379,48),(426,60),(425,94),(379,82)],'29243f','1b1d36',2)
    _poly(p,[(384,55),(422,64),(421,86),(384,77)],'252440',None)
    slats=[[(385,57+3.2*j),(421,66+3.2*j)] for j in range(7)]
    _batch_lines(p,slats,'111d34',1.2)

    # Observation window: metal bevel and taupe glass with diagonal reflection.
    _poly(p,[(348,113),(450,132),(450,218),(347,205)],'17223b','0c162a',2.4)
    _poly(p,[(353,120),(446,137),(446,212),(352,201)],'6a6d7c','41495f',1)
    _poly(p,[(359,129),(439,143),(439,203),(358,193)],
          p.grad((358,133,440,202),['4e4859','6a5b5b','6e6266']), '24253d',2.2)
    _poly(p,[(359,129),(439,143),(439,150),(359,138)],'272740',None)
    _poly(p,[(432,143),(439,143),(439,203),(432,202)],'262a43',None)
    _poly(p,[(359,148),(359,155),(390,199),(397,200)],'b6afb0ad',None)
    _poly(p,[(359,160),(359,164),(383,197),(388,198)],'c4bec282',None)
    p.line([353,120,(446,137)],'99979d64',1.1)
    p.line([348,113,(348,205),(450,218)],'7183a36a',1.25)

    # Dense chalk tally clusters; all strokes remain native geometry.
    tally_paths=[[],[],[]]
    for row in range(14):
        for col in range(9):
            x=242+col*10.8+r.uniform(-.7,.7)
            y=176+row*7.55+col*.18+r.uniform(-.55,.55)
            for tick in range(4):
                xx=x+tick*1.45
                tally_paths[(row+col)%3].append([(xx,y),(xx-.35,y+4.6)])
            tally_paths[(row+col)%3].append([(x-.7,y+3.7),(x+5.8,y+.7)])
    for paths,color in zip(tally_paths,['c5d5e47a','e7e4dd67','b4cadf85']):
        _batch_lines(p,paths,color,.62)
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
    p.line([568,212,(723,199),(1000,174)],'2b3551',3.2)
    p.line([568,217,(723,204),(1000,179)],'37456371',1)
    p.line([600,212,(600,264),(720,265),(720,207)],'151c2d',6)
    p.line([603,214,(603,261),(717,262),(717,208)],'55556b48',1.5)
    p.line([565,268,(722,269),(722,293)],'121c2d',4)
    p.box(663,250,14,11,'142541','132135',1)
    p.box(666,252,6,7,'21405c',None)
    _poly(p,[(733,194),(784,189),(790,238),(784,241),(783,250),
             (773,254),(768,250),(759,255),(754,251),(742,255),(734,251)],
          p.grad((733,192,785,255),['6f552b','7a5b2d','594529']), '181c29',1.5)
    for j in range(9):
        x=737+j*5.6
        y=194-j*.5
        p.line([x,y,(x+.3,249+r.uniform(-2,2))], '352d25',1)
        p.line([x+1.4,y,(x+1.4,246)],'a27c383c',.7)

    # Skirting, raised tiny steps and the ground plane.
    _poly(p,[(-400,324),(536,292),(1360,312),(1360,333),(-400,344)],'171d2d',None)
    p.line([-400,324,(536,292),(1360,312)],'62637b4a',1.3)
    _poly(p,[(358,295),(416,295),(416,302),(357,302)],'9a7140','242538',1.5)
    _poly(p,[(354,303),(416,302),(416,310),(354,310)],'735137','242538',1.5)
    p.line([358,295,(416,295)],'b091636e',1.1)
    _poly(p,[(-400,340),(536,310),(1360,324),(1360,900),(-400,900)],
          p.grad((0,310,0,670),['3e485d','2b3857','172847','111d36']),None)
    p.glow(466,340,325,63,'bbafa65f')
    p.glow(363,324,271,33,'bac5dd24')

    # Perspective tile divisions. Lines soften toward the far wall.
    floorlines=[ [(-400,361),(278,327),(1360,355)],
                 [(-400,407),(315,348),(1360,399)],
                 [(-400,487),(317,383),(1360,459)],
                 [(-400,625),(324,441),(1360,552)],
                 [(-400,852),(332,536),(1360,700)] ]
    _batch_lines(p,floorlines,'c0c6d223',1.3)
    perspective=[]
    for bottomx,topx in [(-700,376),(-220,422),(70,463),(305,512),
                        (507,566),(839,631),(1235,701),(1700,781)]:
        perspective.append([(topx,312),(bottomx,660)])
    _batch_lines(p,perspective,'b2bfd427',1.8)
    # Broad floor circles are faint painted/pressure marks, not glowing rings.
    p.el(636,365,286,37,None,'bbc4d420',2.2)
    p.el(636,365,278,35,None,'a1b0c11b',1)
    p.el(642,354,107,17,None,'b7b0ad35',1.1)
    p.el(642,354,98,14,None,'1d29412c',1)
    p.el(452,350,92,17,None,'d5c5b85e',2.1)
    p.el(453,351,82,13,None,'a1a0a156',1)
    p.glow(453,348,115,22,'d3c5ac34')
    # Ground contact scuffs and source-visible radial cracks.
    _batch_lines(p,[[(441,354),(444,361),(435,368),(438,374),(428,381),(426,385)],
                    [(436,365),(422,362),(406,363),(391,357)],
                    [(470,352),(495,356),(517,353),(545,363),(564,363),(582,374)],
                    [(407,350),(390,351),(376,355),(358,354)],
                    [(425,351),(421,346),(412,343)],
                    [(484,349),(496,346),(512,347)]], '142137a8',1.7)
    scuffs=[]
    for _ in range(96):
        a=r.random()*2*pi;u=r.random()**.5
        x=450+94*cos(a)*u;y=351+15*sin(a)*u
        scuffs.append([(x,y),(x+r.uniform(2,9),y+r.uniform(-1,1))])
    _batch_lines(p,scuffs,'2a2b3d55',.8)
    # Light scratches on the wider floor; retain the dark foreground falloff.
    floorwear=[]
    for _ in range(90):
        x=r.uniform(50,930);y=r.uniform(319,430)
        floorwear.append([(x,y),(x+r.uniform(3,17),y+r.uniform(-.8,.8))])
    _batch_lines(p,floorwear,'c1c5cf12',.7)
    p.box(-400,-400,1760,1300,p.grad((486,269,755),
          [(0,'070b1b00'),(.46,'07102000'),(.76,'060c222f'),(1,'03091c9a')]))

