"""Native corridor wall, bench, window and loose coins; no raster assets."""
import math,random
from native import mix
from support import Draw,gradient,keyed
from art import G

def draw(d,f,shot):
    wide=shot=='GUARD_WIDE';close=shot=='GUARD_REACTION'
    trim=193 if wide else 345 if close else 425
    gradient(d,'6E6E86','5C5A72',(-400,-350,1400,trim+4),35)
    # Broad authored wall stains and subtle procedural pigment provide the worn
    # corridor finish without importing a source texture.
    for path,col in [
      ('M -70 80 Q 120 30 205 73 Q 368 29 470 121 Q 670 131 775 90 Q 904 97 1030 114 L 1050 207 Q 840 219 759 182 Q 564 192 465 165 Q 265 207 125 188 L -80 240 Z','6D6C83'),
      ('M -110 302 Q 104 221 269 277 Q 434 261 508 289 Q 674 262 818 302 L 1070 253 L 1060 455 L -90 469 Z','67647B'),
      ('M 370 -130 L 525 -90 Q 552 45 474 90 Q 372 81 320 -34 Z','6C6B82')]:d.path(path,col,None)
    seam=250 if wide else 264 if close else 285
    tilt=0 if wide or close else -.21
    for x in [seam,seam+500]:
        xt=x+tilt*trim
        d.line([(x,-180),(xt,trim+2)],'41485F',2)
        d.line([(x+6,-180),(xt+6,trim)],'766875',1.2)
        for yy in [81,207,338,473]:
            xx=x+tilt*yy
            d.path([(xx-4,yy-5),(xx+6,yy-4),(xx+7,yy+3),(xx-3,yy+4)],'5F5C73',None)
        for yy in [81,276]:
            xx=x+tilt*yy
            for dx in [-11,10]:
                for rr in [7,5,3]:d.ellipse(xx+dx,yy,rr,rr*1.13,mix('75616C','3F4960',1-rr/9),None,n=24)
    rng=random.Random(7692)
    for i in range(20):
        x=rng.uniform(-30,990);y=rng.uniform(-30,trim-10);r=rng.uniform(1,7)
        pts=[(x+math.cos(k*math.tau/7)*r*rng.uniform(.6,1.2),y+math.sin(k*math.tau/7)*r*.7*rng.uniform(.6,1.2)) for k in range(7)]
        d.path(pts,'5D5B73',None)
    d.line('M 82 50 Q 95 83 88 120 L 84 143 Q 86 162 105 160 L 118 140 L 114 109 Q 100 81 104 46','67657B',.7)
    d.line('M 637 -60 L 653 18 Q 657 31 677 32 L 693 56 L 701 102 Q 695 109 671 106 L 657 82 L 653 43','68677D',.7)
    d.path([(-400,trim),(1400,trim-10),(1400,trim+30),(-400,trim+23)],'1A2235','282841',1)
    gradient(d,'34434F','263340',(-400,trim+23,1400,850),28)
    for i in range(23):
        x=rng.uniform(-100,1040);y=rng.uniform(trim+30,650);length=rng.uniform(14,120)
        d.line([(x,y),(x+length*.3,y+2),(x+length*.6,y-1),(x+length,y-2)],'24313D',rng.uniform(.8,2.4))
    for x in [seam,seam+500]:
        d.line([(x,trim+23),(x,800)],'192A38',1.9)
        for yy in [trim+85,trim+178,trim+281]:
            d.path([(x-3,yy),(x+6,yy+2),(x+6,yy+7),(x-3,yy+7)],'222D39',None)
    if not close and not wide:
        d.path('M 195 115 L 207 130 L 480 101 L 477 -85 L 231 -105 Z','515976','424664',1.5)
        d.path('M 206 102 L 463 74 L 463 -72 L 243 -88 Z','9FBEE9','657A9B',1)
        for rr in range(43,16,-1):d.ellipse(349,42,rr,rr*.78,mix('9FBEE9','BCD6F1',1-(rr-17)/26),None,n=48)
        d.line('M 197 115 L 474 88 M 475 91 L 477 101','4C536E',1)
        d.path([(-200,514),(1150,491),(1200,545),(-200,565)],'403046','252338',1)
    elif wide:
        d.path([(-130,387),(1400,460),(1400,545),(-130,468)],'443149','252339',1.6)
        d.line([(-120,434),(1350,510)],'282A3B',1.3)
        d.path([(45,261),(970,275),(970,299),(45,289)],'453147','27253B',1.3)
        d.path([(21,462),(43,465),(45,660),(21,660)],'202C39',None)
        for i,(x,y) in enumerate([(24,424),(47,428),(65,432),(71,421),(92,430),(116,432),(126,427),(139,437),(168,443)]):
            for h in range(3 if i%3==0 else 1):G.coin(d,x,y-h,8,2.2,-.1,.0)
            if i in [1,5,8]:
                d.line([(x-16,y+8),(x+15,y-5)],'C6C6C0',.45)
                d.line([(x-1,y-10),(x+1,y+10)],'E5DDCA',.45)
    else:
        d.path([(-100,458),(1100,512),(1100,558),(-100,507)],'3F3047','252338',1.2)

