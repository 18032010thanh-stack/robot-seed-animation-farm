"""Source-8058–8117 head states and native chalk geometry.

Landmarks/colors were observed in the private exact reference frame. No image,
font, pixel buffer, external artwork or custom renderer is read by this module.
The canonical head is centred at (539, 217), radius 56.5 design units; callers
may translate/scale it while retaining these source-specific proportions.
"""
import math
import random
from contextlib import contextmanager

INK='0a0616'
# Radius56.5 includes the1.75-unit outline. Four long arcs keep the observed
# almost circular cranium; the earlier short lower arc made a pointed chin.
_HEAD=[0,-54.75,(-28.2,-55.2,-53.8,-32.3,-54.75,-2),
       (-55.7,28.0,-31.8,54.75,-1.4,54.75),
       (29.9,54.75,54.9,30.3,54.75,.2),
       (54.75,-29.7,29.1,-54.4,0,-54.75),'Z']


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


def _anger_mark(p,small=False):
    # Four-lobed red vein at source x507–516.5, y178.5–188; no black ring.
    if small:
        # First two grit frames have a compact red spot, before its lobes open.
        p.el(-26.9,-33.6,2.7,2.8,'b34454',None)
        return
    with _tx(p,-26.9,-33.6):
        p.path([-1.9,-4.7,(1.6,-4.8),(2.2,-2.8),(4.3,-2.0),
                (4.5,1.0),(2.3,1.8),(1.6,4.2),(-1.6,4.3),
                (-2.3,2.1),(-4.6,1.5),(-4.7,-1.6),(-2.5,-2.3),'Z'],
               'a33247',None)
        p.path([-.4,-1.5,(1.3,-.2),(.1,1.4),(-1.5,.1),'Z'],'c48388',None)
        p.line([-1.8,-4.0,(1.2,-4.1)],'b54458',.45)


def _grit_eyes(p,draw_brows=True):
    # Both pupils are displaced to screen-right; this is a turned face, not a
    # symmetric emoji. The two eyes have different widths and lid slopes.
    p.path([1.0,-9.0,(12.0,-5.7),(12.0,.5,10.1,4.2,6.3,4.4),
            (2.1,4.6,.2,.9,1.0,-9.0),'Z'],INK,None)
    p.line([-1.4,-10.3,(3.0,-9.4,9.9,-7.4,14.0,-5.9)],INK,2.6)
    p.path([35.2,-6.1,(43.7,-9.7),(44.1,-1.0,42.9,4.1,40.0,4.3),
            (37.1,4.4,35.7,.5,35.2,-6.1),'Z'],INK,None)
    p.path([39.0,-6.1,(41.8,-7.1),(40.6,-4.7),(39.1,-4.8),'Z'],'a69dab',None)
    p.line([34.0,-6.1,(37.1,-7.2,41.5,-9.1,44.2,-10.4)],INK,2.2)
    if draw_brows:_grit_brows(p)


def _right_brow_ink(p,relax=0.):
    # The source's rim-facing brow is a dark warm gray, not solid black.
    # Carry that native gradient with its existing relaxation controls.
    a=max(0.,min(1.,relax));ink=tuple(bytes.fromhex(INK))
    colors=[tuple((v*(1-a)+w*a)/255 for v,w in zip(bytes.fromhex(c),ink))
            for c in ('190f1e','201323','32242c')]
    q=(32.4+(31.6-32.4)*a,-10.7+(-18.7+10.7)*a,
       43.8+(47.2-43.8)*a,-22.4+(-18.2+22.4)*a)
    return p.grad(q,colors)


def _grit_brows(p):
    # Thick rounded angry brows; the right one rises steeply towards the rim.
    p.line([-3.8,-22.7,(2.2,-19.5,9.8,-14.8,14.5,-10.3)],INK,3.4)
    p.line([32.4,-10.7,(35.7,-15.0,40.2,-19.5,43.8,-22.4)],_right_brow_ink(p),3.15)


def _grit_mouth(p):
    # Source mouth is higher, slightly narrower, with darker teeth and stronger separators.
    with _tx(p,-.35,-1.6,.985,1.05):
        # Source bounding box about 550–572.5 by 230–239.5. Teeth are cool muted
        # gray, divided into three columns/two rows; bright white teeth are wrong.
        p.path([14.4,13.2,(29.9,13.1),(33.4,13.0,34.2,15.1,34.2,18.0),
                (34.2,21.8,32.7,23.0,29.9,23.0),(14.6,23.0),
                (11.4,23.0,10.6,21.3,10.7,18.0),(10.7,14.7,12.1,13.2,14.4,13.2),'Z'],INK,None)
        p.path([14.8,15.1,(29.7,15.0),(31.5,15.0,32.0,16.0,32.0,18.1),
                (32.0,20.4,31.3,21.0,29.6,21.0),(14.9,21.0),
                (13.0,21.0,12.8,20.0,12.8,18.0),(12.8,15.9,13.1,15.1,14.8,15.1),'Z'],
               p.grad((12.5,17,32,17),['43475b','585c6e','7a7483']),None)
        p.line([12.3,18.1,(32.7,17.8)],INK,1.55)
        p.line([18.3,14.7,(18.6,21.5)],INK,1.4)
        p.line([25.2,14.7,(25.2,21.5)],INK,1.4)


def _pant_eyes(p,weary,draw_brows=True):
    # Both source states have heavy upper lids and visible dark pupils. Early
    # brows lift at their inner ends; late brows are almost level, not angry.
    shift=-1.4 if weary else 0
    with _tx(p,shift,0):
        p.path([1.0,-3.0,(11.8,-5.0),(11.4,.9,8.4,5.1,5.2,4.9),
                (2.7,4.5,.9,.8,1.0,-3.0),'Z'],INK,None)
        p.line([-.2,-2.5,(3.9,-3.5,9.4,-4.4,13.0,-5.0)],INK,2.7)
        p.path([35.3,-4.4,(44.5,-1.8),(43.5,3.3,41.5,5.3,39.1,4.2),
                (36.7,3.0,35.4,-.2,35.3,-4.4),'Z'],INK,None)
        p.line([33.1,-5.1,(37.3,-3.7,41.5,-2.1,45.8,-1.2)],INK,2.5)
    if draw_brows:_pant_brows(p,weary)


def _pant_brows(p,weary):
    if weary:
        p.line([-5.8,-18.2,(.5,-19.1,8.8,-18.8,14.6,-17.7)],INK,3.0)
        p.line([31.6,-18.7,(36.5,-19.8,42.5,-19.8,47.2,-18.2)],INK,2.9)
    else:
        p.line([-4.0,-15.9,(2.2,-19.5,9.0,-22.4,14.9,-24.3)],INK,3.0)
        p.line([32.2,-24.3,(37.9,-22.3,42.1,-18.9,46.6,-15.9)],INK,3.0)


def _pant_mouth(p,weary):
    # Measured source boxes:8058 [542.5,191.5,556.5,208.5];8117
    # [557.5,234.5,574,249.5]. A dark cavity and small lower tongue are visible.
    if weary:
        p.path([21.5,12.4,(26.5,12.2,30.0,15.4,30.0,19.8),
                (30.0,24.3,26.8,27.0,21.6,27.0),
                (16.8,27.0,13.6,24.0,13.6,19.7),
                (13.6,15.5,16.8,12.4,21.5,12.4),'Z'],'120816',None)
        p.path([16.2,23.8,(18.7,20.5,24.9,20.6,27.3,23.5),
                (26.1,25.4,24.3,26.0,21.7,26.0),
                (19.2,26.0,17.4,25.4,16.2,23.8),'Z'],'472d40',None)
    else:
        p.path([22.8,9.9,(26.8,9.9,29.8,13.4,29.8,18.4),
                (29.8,23.8,27.0,26.8,22.8,26.8),
                (18.5,26.8,15.9,23.6,15.9,18.4),
                (15.9,13.4,18.6,9.9,22.8,9.9),'Z'],'120816',None)
        p.path([18.7,23.1,(19.3,20.6,25.7,20.1,27.0,22.8),
                (26.2,25.0,24.7,25.5,22.8,25.5),
                (20.7,25.5,19.3,24.8,18.7,23.1),'Z'],'54293f',None)


def _pant_cheeks(p,opacity=1):
    # Unequal color/size is intentional: the right cheek sits in the light.
    # A short alpha edge softens the marks without any image or raster mask.
    for x,y,rx,ry,color in [(-7.5,13,10,4.5,'44344d'),
                           (46,12.1,6,5.5,'ac7d8b')]:
        with _tx(p,x,y,rx,ry):
            p.el(0,0,1,1,p.grad((0,0,1),[
                (stop,color+f'{round(alpha*opacity):02x}')
                for stop,alpha in ((0,255),(.72,240),(.94,128),(1,0))]),None)


def _sweat_marks(p,early,large_scale=1,small_drop=True):
    if early:
        # Two observed drops at8058. The small drop overlaps the silhouette.
        with _tx(p,-42.1,-27.0,large_scale):
            p.path([-.8,-7.2,(-3.0,-3.9,-4.8,.1,-4.6,3.1),
                    (-4.4,8.2,4.5,8.0,4.5,2.4),
                    (4.4,-1.4,1.8,-5.2,-.8,-7.2),'Z'],
                   p.grad((0,-5,0,6),['91a9bb','6d91a7','4d6b82']),INK,.9)
        if small_drop:
            with _tx(p,-54,-8.9):
                p.path([0,-4.0,(-1.5,-1.7,-2.4,1.0,-1.8,2.8),
                        (-.9,4.9,2.4,3.5,2.3,1.0),
                        (2.0,-.6,.9,-2.7,0,-4.0),'Z'],'4a5974',INK,.7)
    else:
        # Exact native8117 crop shows this tiny residual mark at(498,194).
        # It was missed by the initial keypose table, which listed no sweat.
        with _tx(p,-44.4,-26.9):
            p.path([0,-2.0,(-.8,-.9,-1.2,.7,-.9,1.5),
                    (-.4,2.7,1.3,2.2,1.1,.7),
                    (.8,-.4,.3,-1.5,0,-2.0),'Z'],'756d7c',INK,.35)


def _mixed_path(a,b,t,shift_x=0):
    """Interpolate corresponding authored contours, not rendered images."""
    if len(a)!=len(b):raise ValueError('Face transition paths must correspond')
    result=[a[0]+t*(b[0]+shift_x-a[0]),a[1]+t*(b[1]-a[1])]
    for pa,pb in zip(a[2:],b[2:]):
        if isinstance(pa,str):
            if pa!=pb:raise ValueError('Face transition commands must correspond')
            result.append(pa)
        else:
            if len(pa)!=len(pb):raise ValueError('Face transition controls must correspond')
            result.append(tuple(va+t*(vb+(shift_x if i%2==0 else 0)-va)
                                for i,(va,vb) in enumerate(zip(pa,pb))))
    return result


def _relaxing_eyes(p,eye_amount,brow_amount):
    # The last four teeth frames relax the lids before the open-mouth state.
    # End contours are the exact existing R03 grit and weary-pant geometry.
    p.path(_mixed_path(
        [1,-9,(12,-5.7),(12,.5,10.1,4.2,6.3,4.4),(2.1,4.6,.2,.9,1,-9),'Z'],
        [1,-3,(11.8,-5),(11.4,.9,8.4,5.1,5.2,4.9),(2.7,4.5,.9,.8,1,-3),'Z'],
        eye_amount,-1.4),INK,None)
    p.line(_mixed_path(
        [-1.4,-10.3,(3,-9.4,9.9,-7.4,14,-5.9)],
        [-.2,-2.5,(3.9,-3.5,9.4,-4.4,13,-5)],eye_amount,-1.4),INK,2.6+.1*eye_amount)
    p.path(_mixed_path(
        [35.2,-6.1,(43.7,-9.7),(44.1,-1,42.9,4.1,40,4.3),
         (37.1,4.4,35.7,.5,35.2,-6.1),'Z'],
        [35.3,-4.4,(44.5,-1.8),(43.5,3.3,41.5,5.3,39.1,4.2),
         (36.7,3,35.4,-.2,35.3,-4.4),'Z'],eye_amount,-1.4),INK,None)
    p.line(_mixed_path(
        [34.0,-6.1,(37.1,-7.2,41.5,-9.1,44.2,-10.4)],
        [33.1,-5.1,(37.3,-3.7,41.5,-2.1,45.8,-1.2)],eye_amount,-1.4),INK,2.2+.3*eye_amount)
    p.line(_mixed_path(
        [-3.8,-22.7,(2.2,-19.5,9.8,-14.8,14.5,-10.3)],
        [-5.8,-18.2,(.5,-19.1,8.8,-18.8,14.6,-17.7)],brow_amount),INK,3.4-.4*brow_amount)
    p.line(_mixed_path(
        [32.4,-10.7,(35.7,-15.0,40.2,-19.5,43.8,-22.4)],
        [31.6,-18.7,(36.5,-19.8,42.5,-19.8,47.2,-18.2)],brow_amount),_right_brow_ink(p,brow_amount),3.15-.25*brow_amount)


def source_face_state(source_frame):
    """Independent feature timing observed in qa/rise_timing.md.

    Only the source interval actually inspected is supported. Transition
    amounts are authored interpolation controls, not measured optical flow.
    """
    f=int(source_frame)
    if f!=source_frame or not 8058<=f<=8117:
        raise ValueError('Source face timing is authored only for integer frames8058–8117')
    return {
        'mouth':'pant' if f<=8069 or f>=8116 else 'grit',
        'eyes':'early' if f<=8067 else 'grit' if f<=8111 else 'relax' if f<=8115 else 'weary',
        'brows':'early' if f<=8069 else 'grit' if f<=8115 else 'weary',
        'cheeks':1.0 if f<=8069 else .5 if f<=8071 else 0.0,
        'sweat':'pair' if f<=8069 else 'reduced' if f<=8071 else 'tiny' if f>=8116 else 'none',
        'vein':'none' if f<=8069 else 'small' if f<=8071 else 'full',
        'eye_relax':{8112:.65,8113:.85,8114:1.0,8115:1.0}.get(f,0),
        'brow_relax':{8112:0,8113:0,8114:.22,8115:.22}.get(f,0),
        'weary':f>=8116,
    }


def _timed_face(p,state):
    if state['cheeks']:_pant_cheeks(p,state['cheeks'])
    if state['eyes']=='early':_pant_eyes(p,False)
    elif state['eyes']=='weary':_pant_eyes(p,True)
    elif state['eyes']=='relax':_relaxing_eyes(p,state['eye_relax'],state['brow_relax'])
    else:
        _grit_eyes(p,draw_brows=state['brows']=='grit')
        if state['brows']=='early':_pant_brows(p,False)
    if state['mouth']=='pant':_pant_mouth(p,state['weary'])
    else:_grit_mouth(p)
    if state['vein']!='none':_anger_mark(p,small=state['vein']=='small')
    if state['sweat']=='pair':_sweat_marks(p,True)
    elif state['sweat']=='reduced':_sweat_marks(p,True,large_scale=.55,small_drop=False)
    elif state['sweat']=='tiny':_sweat_marks(p,False)


def draw_head(p,cx,cy,r,expression='grit',sweat=False,effort=False,source_frame=None):
    """Draw the observed crouch head states with the caller's pose transform.

    f8098 uses grit, no sweat. Pant/effort=False is the pained8058 face;
    pant/effort=True is the weary8117 face with the persistent red vein.
    Radius is the intended outer radius, including the thick outline.
    source_frame overrides the manual expression/sweat/effort switches with
    independently timed observed features; it preserves the R03 key poses.
    """
    state=source_face_state(source_frame) if source_frame is not None else None
    if state is None and expression not in ('grit','angry','stern','pant'):
        raise NotImplementedError('Head state must be authored against its source pose: '+str(expression))
    if r<=0:raise ValueError('Head radius must be positive')
    with _tx(p,cx,cy,r/56.5):
        # Solid, thick clockwise curl. Its outer top is near source y138;
        # draw behind the head so the stem joins the silhouette naturally.
        # Source8058/8098/8117 shows a narrower, lower hook. The
        # former curl reaches too far right and too high in all three poses.
        # This authored local transform preserves its head attachment and
        # existing timing; no source raster or new animation key is used.
        with _tx(p,0.,1.6,.87,1.):
            p.line([.4,-55.7,(-1.5,-65.5,2.5,-74.6,10.1,-75.0),
                    (17.4,-78.1,23.7,-72.5,22.5,-67.4),
                    (21.1,-62.8,14.5,-62.1,11.3,-65.1)],INK,6.5)
        p.path(_HEAD,'41455e',None)
        p.c.save();_trace(p.c,_HEAD);p.c.clip()
        # Broad top light plus soft side light reproduce the observed crescent
        # shading. R02's single narrow ellipse created a false vertical dark
        # boundary at x521,y185 and overlit x562,y213. These are procedural
        # color fields from measured colors, not a reference image texture.
        p.box(-75,-75,150,150,p.grad((18,-60,-16,53),[
            (0,'d3c4b4'),(.10,'c8b5b0'),(.20,'d0c3bf'),
            (.24,'b8adb4'),(.29,'a49da7'),(.34,'8c8796'),
            (.37,'787583'),(.44,'575d73'),(.56,'4a4e67'),
            (.72,'41455e'),(1,'41455e')]))
        # The source lower cool surface is darker and starts higher on the
        # left. The right illumination continues over it: painting this band
        # after the side field incorrectly erased that reflected light.
        p.path([-58,3,(-49,20,-28,35.5,-1.5,43.5),
                (25,46.4,46,29,58,8),(65,65),(-65,65),'Z'],
               p.grad((-35,40,25,50),['353752','373954','373954']),None)
        # One oriented analytical side light, fitted to sparse samples in
        # three existing source poses. No raster is a material input.
        side_stops=[]
        for t,code in [(0,'c9bbc4c0'),(.25,'d0c3bfcd'),(.40,'c0b3b5c4'),
                       (.55,'b9acb29a'),(.70,'b9acb24a'),(.85,'b7aab224'),
                       (.95,'b7aab20d'),(1,'b7aab200')]:
            rgba=tuple(v/255 for v in bytes.fromhex(code))
            side_stops.append((t,(*rgba[:3],rgba[3]*0.650669805)))
        with _tx(p,63.837890369,4.157997682):
            p.c.rotate(math.radians(19.657633819));p.c.scale(44.756514455,83.754153198)
            p.box(-4,-3,8,6,p.grad((0,0,1),side_stops))
        # Narrow warm edge, concentrated on the upper and right-facing arc.
        p.line([-42.3,-32.4,(-31.8,-46.2,-15,-51.7,0,-52.1),
                (23,-51.0,41.7,-33,49.5,-13.0),
                (54.4,.4,52.9,14.5,47.2,27.3)],'dec59e',2.1)
        p.line([-30,-44.4,(-18,-50.5,-6,-51.5,0,-51.5),
                (20,-50.3,38,-35.8,46.2,-20.4)],'f1dcb5',.9)
        p.c.restore()
        p.path(_HEAD,None,INK,3.5)
        if state is not None:
            _timed_face(p,state)
        elif expression=='pant':
            if not effort:_pant_cheeks(p)
            _pant_eyes(p,effort);_pant_mouth(p,effort)
        else:
            _grit_eyes(p);_grit_mouth(p)
        if state is None:
            if expression in ('grit','angry') or effort:_anger_mark(p)
            if sweat:_sweat_marks(p,expression=='pant' and not effort)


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


def draw_chalk_path(p,q,width=1.4,seed=8098,progress=1,reveal_windows=None,tones=None):
    """Rough, hollow-capable chalk strokes made of native triangle ribbons.

    Every pore is omitted geometry, not a dark overlay or image texture, so
    skin/background remain visible through it. Three tone batches and a dust
    batch keep the object count small. The caller's current clipping applies.
    progress reveals an arc-length prefix of the unchanged full stroke. Its
    normals, jitter and pore samples are seeded from the entire original path,
    so already exposed chalk does not resample or flicker as the prefix grows.
    Optional normalized reveal_windows expose several intervals of that same
    full stroke. They are used for the observed dust-to-bone assembly, not for
    a different final shape. Default calls retain the previous geometry.
    """
    if not math.isfinite(progress) or not 0<=progress<=1:
        raise ValueError('Chalk progress must be between0 and1')
    if width<=0 or progress==0:return
    points,closed=_flatten(q)
    if len(points)<2:return
    lengths=[math.dist(a,b) for a,b in zip(points,points[1:])]
    total=sum(lengths);limit=total*progress;travelled=0.0;segment_fraction=1.0
    windows=None
    if reveal_windows is not None:
        windows=[]
        for lo,hi in sorted(reveal_windows):
            if not 0<=lo<=hi<=1:raise ValueError('Invalid chalk reveal interval')
            if hi==lo:continue
            lo*=total;hi*=total
            if windows and lo<=windows[-1][1]:windows[-1]=(windows[-1][0],max(hi,windows[-1][1]))
            else:windows.append((lo,hi))
    fractions=[(0,1)]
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
        if windows is not None:
            for begin,end in fractions:
                aa=tuple(v+begin*(w-v) for v,w in zip(a,d));bb=tuple(v+begin*(w-v) for v,w in zip(b,c))
                cc=tuple(v+end*(w-v) for v,w in zip(b,c));dd=tuple(v+end*(w-v) for v,w in zip(a,d))
                batches[batch].extend([(aa,bb,cc),(aa,cc,dd)])
            return
        if segment_fraction<1:
            c=tuple(v+segment_fraction*(w-v) for v,w in zip(b,c))
            d=tuple(v+segment_fraction*(w-v) for v,w in zip(a,d))
        batches[batch].extend([(a,b,c),(a,c,d)])
    for i in range(len(points)-1):
        if progress<1:
            remaining=limit-travelled
            if remaining<=0:break
            segment_fraction=min(1,remaining/lengths[i]) if lengths[i]>0 else 1
        if windows is not None:
            length=max(.00001,lengths[i]);end=min(travelled+length,limit)
            fractions=[((max(lo,travelled)-travelled)/length,(min(hi,end)-travelled)/length)
                       for lo,hi in windows if min(hi,end)>max(lo,travelled)]
        roll=rng.random();batch=0 if roll<.53 else 1 if roll<.94 else 2
        if rng.random()<.23:
            hole=rng.uniform(-.50,.50);half=rng.uniform(.12,.30)
            strip(i,-1,hole-half,batch);strip(i,hole+half,1,batch)
        elif rng.random()>.012:
            strip(i,-1,1,batch)
        # Small chalk fragments beside the contour are native triangles.
        if i%3==0 and rng.random()<.55:
            x,y=pt(i,rng.choice((-1,1))*rng.uniform(1.0,1.40));r=rng.uniform(.10,.24)
            if windows is None or any(lo<=0<=hi for lo,hi in fractions):
                batches[3].append(((x-r,y-r*.5),(x+r*.8,y-r),(x+r*.4,y+r)))
        travelled+=lengths[i]
    colors=tones or ('d0d5e9','edf0f5','aab4ce','cad2e5')
    if len(colors)!=4:raise ValueError('Chalk needs four tone batches')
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


def _path_length(q):
    points,_=_flatten(q)
    return sum(math.dist(a,b) for a,b in zip(points,points[1:]))


def _label_progress(char,source_frame):
    if source_frame is None:return 1.0
    f=int(source_frame)
    if f!=source_frame:raise ValueError('Label source_frame must be an integer')
    if char=='x':return 0 if f<8090 else .25 if f==8090 else .55 if f==8091 else 1
    if char=='5':return 0 if f<8093 else .18 if f==8093 else .68 if f==8094 else 1
    if char=='0':return 0 if f<8095 else .28 if f==8095 else .62 if f==8096 else .96 if f==8097 else 1
    raise ValueError('Only the observed x50 label has source-frame timing')


def _label_reveal_windows(char,source_frame):
    # Observed top cap and scattered zero perimeter at8095, then connected
    # left side at8096 and near-closed8097. Cumulative union prevents N's
    # unsupported disappearance of already exposed chalk fragments.
    if char!='0' or source_frame is None:return None
    f=int(source_frame)
    if f not in (8095,8096,8097):return None
    steps={
        8095:((0.,.075),(.205,.230),(.450,.462),(.507,.557),
              (.596,.626),(.662,.696),(.726,.752),(.803,.823),
              (.858,.897),(.974,1.)),
        8096:((0.,.415),(.430,.445),(.490,.505),(.550,.581),
              (.612,.673),(.701,.734),(.773,.820),(.864,.893),(.978,1.)),
        8097:((0.,.895),(.972,1.)),
    }
    result=[]
    for lo,hi in sorted(v for k,values in steps.items() if k<=f for v in values):
        if result and lo<=result[-1][1]:result[-1]=(result[-1][0],max(hi,result[-1][1]))
        else:result.append((lo,hi))
    return tuple(result)


def _label_profile(char,source_frame):
    # Four geometric scalars and one native stroke width per glyph. Source
    # x50 is more compact and has heavier chalk than the previous contours.
    if source_frame is None:return (0.,0.,1.,1.,3. if char=='x' else 2.9)
    return {'x':(.50,-2.60,.760,.840,4.0),
            '5':(2.52,-2.80,.803,.837,4.1),
            '0':(2.60,-2.72,.754,.839,4.1)}[char]


def _label_source_anchor(p,x,y,source_frame):
    # Five mature source poses constrain the small label drift. Position is
    # authored in screen design units, then inverted through the current
    # canvas transform. This does not copy or override the room camera.
    if source_frame is None or not 8098<=source_frame<=8117:return x,y
    keys=((8098,432.,202.),(8103,432.15,202.65),(8108,432.25,204.10),
          (8112,432.55,205.50),(8117,432.85,207.70))
    tx,ty=keys[-1][1:]
    for left,right in zip(keys,keys[1:]):
        if left[0]<=source_frame<=right[0]:
            t=(source_frame-left[0])/(right[0]-left[0])
            tx=left[1]+t*(right[1]-left[1]);ty=left[2]+t*(right[2]-left[2]);break
    a,b,c,d,e,f=p.c.matrix;det=a*d-b*c
    if abs(det)<1e-12:raise ValueError('Label needs an invertible canvas transform')
    return ((d*(tx-e)-c*(ty-f))/det,(-b*(tx-e)+a*(ty-f))/det)


def _label_canvas_scale(p,source_frame):
    # Source glyph spacing/height stay approximately constant while the room
    # camera pushes in. Position was already screen-authored in N2; cancel
    # only the inherited uniform room scale so label spacing does not expand.
    if source_frame is None:return 1.
    scale=math.hypot(p.c.matrix[0],p.c.matrix[1])
    if scale<1e-12:raise ValueError('Label needs a nonzero canvas scale')
    return scale


def _label_source_paths(char,source_frame):
    paths=_GLYPHS[char][1]
    if char!='5' or source_frame is None:return paths
    # The source middle bar extends farther before the rounded lower return.
    q=list(paths[0]);q[4]=(10.8,-14.0)
    q[5]=(16.3,-13.3,17.6,-8.0,15.7,-3.7)
    return [q]


def _label_source_tones(source_frame):
    # Source chalk-core quantiles are brighter than N2. Narrow the segment
    # contrast while retaining the same actual pore geometry and stable RNG.
    return None if source_frame is None else ('dfe3f5','f7faff','c1cbe1','d4ddeb')


def draw_force_label(p,x,y,text,size=34,seed=8050,source_frame=None):
    """Draw x50/×50 or x30/×30. (x,y) is left edge and baseline.

    Source-f8098 placement: approximately x=431, baseline y=201, size=34.
    Width is about60 design units and digit cap height about26 design units.
    Optional source_frame draws x during8090–8092,5 during8093–8095 and0
    during8095–8098. Fractions interpolate the existing authored glyph paths;
    individual dust particles are the character overlay's responsibility.
    """
    if source_frame is not None and str(text).replace('×','x').replace(' ','')!='x50':
        raise ValueError('Source-frame label timing is authored only for x50')
    x,y=_label_source_anchor(p,x,y,source_frame)
    with _tx(p,x,y,size/34/_label_canvas_scale(p,source_frame)):
        cursor=0
        for i,char in enumerate(str(text)):
            if char=='×':char='x'
            if char==' ':cursor+=8;continue
            if char not in _GLYPHS:raise NotImplementedError('Author the actual source chalk glyph: '+char)
            advance,_=_GLYPHS[char]
            paths=_label_source_paths(char,source_frame)
            progress=_label_progress(char,source_frame)
            reveal_windows=_label_reveal_windows(char,source_frame)
            if reveal_windows is not None:progress=1.0
            lengths=[_path_length(q) for q in paths] if progress<1 else None
            available=sum(lengths)*progress if lengths is not None else None
            dx,dy,sx,sy,width=_label_profile(char,source_frame)
            with _tx(p,cursor+dx,dy,sx,sy):
                for j,q in enumerate(paths):
                    amount=1 if lengths is None else max(0,min(1,available/max(.00001,lengths[j])))
                    draw_chalk_path(p,q,width,seed+i*103+j*19,
                                    progress=amount,reveal_windows=reveal_windows,tones=_label_source_tones(source_frame))
                    if lengths is not None:available-=lengths[j]
            cursor+=advance

