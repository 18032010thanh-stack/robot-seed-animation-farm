"""Source-f8098 head and native chalk geometry.

Landmarks/colors were observed in the private exact reference frame. No image,
font, pixel buffer, external artwork or custom renderer is read by this module.
The canonical head is centred at (539, 217), radius 56.5 design units; callers
may translate/scale it while retaining these source-specific proportions.
"""
import math
import random
from contextlib import contextmanager

INK='0a0616'
_HEAD=[0,-56.0,(-25,-56.8,-48,-39,-54,-15),
       (-61,10,-49,37,-25,51),(-7,62,20,56,39,39),
       (56,23,61,3,54,-18),(47,-39,24,-55,0,-56.0),'Z']


@contextmanager
def _tx(p,x=0,y=0,sx=1,sy=None):
    p.c.save();p.c.translate(x,y);p.c.scale(sx,sx if sy is None else sy)
    try:yield
    finally:p.c.restore()


def _trace(c,q):
    c.new_path();c.move_to(*q[:2])
    for part in q[2:]:
        if part=='Z':c.close_path()
        elif len(part)==6:c.curve_to(*part)
        else:c.line_to(*part)


def _anger_mark(p):
    # Four-lobed red vein at source x507–516.5, y178.5–188; no black ring.
    with _tx(p,-26.9,-33.6):
        p.path([-1.9,-4.7,(1.6,-4.8),(2.2,-2.8),(4.3,-2.0),
                (4.5,1.0),(2.3,1.8),(1.6,4.2),(-1.6,4.3),
                (-2.3,2.1),(-4.6,1.5),(-4.7,-1.6),(-2.5,-2.3),'Z'],
               'a33247',None)
        p.path([-.4,-1.5,(1.3,-.2),(.1,1.4),(-1.5,.1),'Z'],'c48388',None)
        p.line([-1.8,-4.0,(1.2,-4.1)],'b54458',.45)


def _grit_eyes(p):
    # Both pupils are displaced to screen-right; this is a turned face, not a
    # symmetric emoji. The two eyes have different widths and lid slopes.
    p.path([1.0,-9.0,(12.0,-5.7),(12.0,.5,10.1,4.2,6.3,4.4),
            (2.1,4.6,.2,.9,1.0,-9.0),'Z'],INK,None)
    p.line([-1.4,-10.3,(3.0,-9.4,9.9,-7.4,14.0,-5.9)],INK,2.6)
    p.path([35.2,-6.1,(43.7,-9.7),(44.1,-1.0,42.9,4.1,40.0,4.3),
            (37.1,4.4,35.7,.5,35.2,-6.1),'Z'],INK,None)
    p.path([39.0,-6.1,(41.8,-7.1),(40.6,-4.7),(39.1,-4.8),'Z'],'a69dab',None)
    p.line([32.6,-6.1,(36.3,-7.2,41.0,-9.6,44.6,-11.1)],INK,2.6)
    # Thick rounded angry brows; the right one rises steeply towards the rim.
    p.line([-1.7,-22.5,(3.9,-19.1,10.7,-14.5,15.0,-10.8)],INK,3.7)
    p.line([32.8,-11.0,(36.9,-16.2,41.7,-20.4,45.1,-23.3)],INK,3.5)


def _grit_mouth(p):
    # Source bounding box about 550–572.5 by 230–239.5. Teeth are cool muted
    # gray, divided into three columns/two rows; bright white teeth are wrong.
    p.path([14.4,13.2,(29.9,13.1),(33.4,13.0,34.2,15.1,34.2,18.0),
            (34.2,21.8,32.7,23.0,29.9,23.0),(14.6,23.0),
            (11.4,23.0,10.6,21.3,10.7,18.0),(10.7,14.7,12.1,13.2,14.4,13.2),'Z'],INK,None)
    p.path([14.8,15.1,(29.7,15.0),(31.5,15.0,32.0,16.0,32.0,18.1),
            (32.0,20.4,31.3,21.0,29.6,21.0),(14.9,21.0),
            (13.0,21.0,12.8,20.0,12.8,18.0),(12.8,15.9,13.1,15.1,14.8,15.1),'Z'],
           p.grad((12.5,17,32,17),['4e5267','6a6d80','8b8492']),None)
    p.line([12.3,18.1,(32.7,17.8)],INK,1.1)
    p.line([18.3,14.7,(18.6,21.5)],INK,1.0)
    p.line([25.2,14.7,(25.2,21.5)],INK,1.0)


def draw_head(p,cx,cy,r,expression='grit',sweat=False,effort=False):
    """Draw the source-specific angry/open-eyed head, with caller transform.

    f8098: draw_head(p, 539, 217, 56.5). Optional sweat is a separate mark;
    f8098 uses sweat=False. Other mouth/eye states require their actual source
    pose and are intentionally not silently replaced with this expression.
    """
    if expression not in ('grit','angry','stern'):
        raise NotImplementedError('Head state must be authored against its source pose: '+str(expression))
    if r<=0:raise ValueError('Head radius must be positive')
    with _tx(p,cx,cy,r/56.5):
        # Solid, thick clockwise curl. Its outer top is near source y138;
        # draw behind the head so the stem joins the silhouette naturally.
        p.line([.4,-55.7,(-1.5,-65.5,2.5,-74.6,10.1,-75.0),
                (17.4,-78.1,23.7,-72.5,22.5,-67.4),
                (21.1,-62.8,14.5,-62.1,11.3,-65.1)],INK,6.5)
        p.path(_HEAD,'41455e',None)
        p.c.save();_trace(p.c,_HEAD);p.c.clip()
        # Anisotropic source shading: brightest region is above/right of the
        # face, while the left and lower face stay cool navy/lavender. Stops
        # follow measured source colors instead of a generic sphere shader.
        with _tx(p,36,-42,48,80):
            p.box(-3,-3,6,6,p.grad((0,0,1),[
                (0,'d1c4bf'),(.36,'c0b9ba'),(.48,'bcb4bd'),
                (.64,'aea3a9'),(.70,'a49ea6'),(.82,'6a6b80'),
                (.94,'4a4c63'),(1,'41455e')]))
        p.box(-75,-70,150,50,p.grad((0,-59,0,-29),[
            (0,'eed9bbff'),(.25,'dcc4b699'),(.65,'d6c2b73b'),(1,'c7b4b400')]))
        # Narrow warm edge, concentrated on the upper and right-facing arc.
        p.line([-44,-34,(-33,-48,-15,-53.3,0,-53.7),
                (23,-52.6,43,-34,50.9,-13.8),
                (56.1,.4,54.6,15.0,48.5,28.2)],'dec59e',2.1)
        p.line([-31,-46,(-18,-52.1,-6,-53.1,0,-53.1),
                (20,-51.9,39,-37.3,47.6,-21.2)],'f1dcb5',.9)
        p.c.restore()
        p.path(_HEAD,None,INK,3.5)
        _grit_eyes(p);_grit_mouth(p)
        if expression in ('grit','angry') or effort:_anger_mark(p)
        if sweat:
            with _tx(p,-44,-29):
                p.path([0,-6,(-4.8,.9,-4.0,5.8,.1,6.0),
                        (4.3,5.8,4.4,1.2,0,-6),'Z'],'a9bad8',INK,.7)
                p.line([-.7,-1.9,(-2.0,1.0,-2.0,2.0,-1.6,2.7)],'e1e5ee',.65)


def _flatten(q,tolerance=.10):
    points=[(float(q[0]),float(q[1]))];closed=False
    def cubic(a,b,c,d,depth=0):
        chord=math.dist(a,d)
        excess=math.dist(a,b)+math.dist(b,c)+math.dist(c,d)-chord
        if excess<tolerance or depth>=12:
            points.append(d);return
        ab=tuple((x+y)/2 for x,y in zip(a,b));bc=tuple((x+y)/2 for x,y in zip(b,c));cd=tuple((x+y)/2 for x,y in zip(c,d))
        abc=tuple((x+y)/2 for x,y in zip(ab,bc));bcd=tuple((x+y)/2 for x,y in zip(bc,cd));mid=tuple((x+y)/2 for x,y in zip(abc,bcd))
        cubic(a,ab,abc,mid,depth+1);cubic(mid,bcd,cd,d,depth+1)
    for part in q[2:]:
        if part=='Z':closed=True
        elif len(part)==6:cubic(points[-1],tuple(part[:2]),tuple(part[2:4]),tuple(part[4:]))
        else:points.append(tuple(part))
    if closed and math.dist(points[-1],points[0])>.0001:points.append(points[0])
    samples=[points[0]]
    for a,b in zip(points,points[1:]):
        n=max(1,math.ceil(math.dist(a,b)/.55))
        for i in range(1,n+1):
            t=i/n;samples.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    return samples,closed


def draw_chalk_path(p,q,width=1.4,seed=8098):
    """Rough, hollow-capable chalk strokes made of native triangle ribbons.

    Every pore is omitted geometry, not a dark overlay or image texture, so
    skin/background remain visible through it. Three tone batches and a dust
    batch keep the object count small. The caller's current clipping applies.
    """
    if width<=0:return
    points,closed=_flatten(q)
    if len(points)<2:return
    rng=random.Random(seed);batches=[[],[],[],[]]
    # A normal for every sample makes adjoining ribbons continuous; lateral
    # jitter and variable width create the irregular source chalk edges.
    normals=[];centres=[];radii=[]
    for i,pt in enumerate(points):
        prev=points[max(0,i-1)];nxt=points[min(len(points)-1,i+1)]
        if closed and i in (0,len(points)-1):prev=points[-2];nxt=points[1]
        dx,dy=nxt[0]-prev[0],nxt[1]-prev[1];length=max(.00001,math.hypot(dx,dy));nx,ny=-dy/length,dx/length
        jitter=rng.uniform(-.10,.10)*width
        normals.append((nx,ny));centres.append((pt[0]+nx*jitter,pt[1]+ny*jitter));radii.append(width*.5*rng.uniform(.80,1.17))
    def pt(i,t):
        return centres[i][0]+normals[i][0]*radii[i]*t,centres[i][1]+normals[i][1]*radii[i]*t
    def strip(i,lo,hi,batch):
        a,b,c,d=pt(i,lo),pt(i,hi),pt(i+1,hi),pt(i+1,lo)
        batches[batch].extend([(a,b,c),(a,c,d)])
    for i in range(len(points)-1):
        roll=rng.random();batch=0 if roll<.53 else 1 if roll<.94 else 2
        if rng.random()<.23:
            hole=rng.uniform(-.50,.50);half=rng.uniform(.12,.30)
            strip(i,-1,hole-half,batch);strip(i,hole+half,1,batch)
        elif rng.random()>.012:
            strip(i,-1,1,batch)
        # Small chalk fragments beside the contour are native triangles.
        if i%3==0 and rng.random()<.55:
            x,y=pt(i,rng.choice((-1,1))*rng.uniform(1.0,1.40));r=rng.uniform(.10,.24)
            batches[3].append(((x-r,y-r*.5),(x+r*.8,y-r),(x+r*.4,y+r)))
    colors=('d0d5e9','edf0f5','aab4ce','cad2e5')
    a,b,c,d,e,f=p.c.matrix
    def transform(v):return a*v[0]+c*v[1]+e,b*v[0]+d*v[1]+f
    for triangles,color in zip(batches,colors):
        if triangles:
            p._emit([tuple(transform(v) for v in tri) for tri in triangles],color,p.c.matrix,p.c.clips,'chalk')


# Canonical design-unit glyphs at size34. Their uneven outlines were authored
# for the observed label. No native FONT or external font file is used.
_GLYPHS={
    'x':(16,[[2,-17,(8,-10),(12.6,-3)], [12.4,-17,(7.0,-9.6),(2,-3)]]),
    '5':(22,[[16,-24.5,(3.0,-25.4),(1.5,-14.2),(9,-14.0),
              (16,-13.3,17.6,-8.0,15.7,-3.7),(13.6,1.0,5.1,1.0,1.3,.2)]]),
    '0':(22,[[8.3,-25.1,(-.8,-25.6,-.3,-14.2,.0,-9.6),
              (.3,-1.9,2.8,1.4,8.1,1.2),(15.4,1.2,17.2,-3.4,17.2,-12.5),
              (17.4,-20.4,15.6,-26.3,8.3,-25.1),'Z']]),
    '3':(22,[[1.8,-23.7,(8.6,-27.2,17.0,-24.8,16.2,-18.3),
              (16.0,-14.5,12.1,-12.3,7.0,-12.0),
              (15.2,-13.7,19.0,-7.6,15.3,-2.7),(12.2,1.7,5.3,1.7,1.4,-.3)]])
}


def draw_force_label(p,x,y,text,size=34,seed=8050):
    """Draw x50/×50 or x30/×30. (x,y) is left edge and baseline.

    Source-f8098 placement: approximately x=431, baseline y=201, size=34.
    Width is about60 design units and digit cap height about26 design units.
    """
    with _tx(p,x,y,size/34):
        cursor=0
        for i,char in enumerate(str(text)):
            if char=='×':char='x'
            if char==' ':cursor+=8;continue
            if char not in _GLYPHS:raise NotImplementedError('Author the actual source chalk glyph: '+char)
            advance,paths=_GLYPHS[char]
            with _tx(p,cursor,0):
                for j,q in enumerate(paths):draw_chalk_path(p,q,2.9 if char!='x' else 3.0,seed+i*103+j*19)
            cursor+=advance
