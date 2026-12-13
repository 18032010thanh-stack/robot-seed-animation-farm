"""Native foreground contact for real source frames8058--8117.

The continuous basin field shares its material construction with the native
background. Existing near/far-foot occlusion patches remain unchanged.
"""
from room_native import _basin_rim, _bank_point, _bank_crest_point, _BANK_INNER
from types import FunctionType
from tools2 import at


def _near_ankle_recession(x,y):
    """Source8058/8098/8117 supports a1.45unit local inner-edge recession.

    The source-visible low glint continues below M's old foreground cut.
    The compact x envelope has zero value/slope at both ends. The linear
    cross-section shift vanishes at the existing crest; outer bank stays exact.
    """
    if not 415.5<x<424.5:return 0.
    def ease(v):
        v=max(0.,min(1.,v));return v*v*(3-2*v)
    gain=ease((x-415.5)/2.)*ease((424.5-x)/3.)
    def boundary_y(fn):
        lo,hi=13.,14.2
        for _ in range(32):
            mid=(lo+hi)*.5
            if fn(mid)[0]>x:lo=mid
            else:hi=mid
        return fn((lo+hi)*.5)[1]
    inner=boundary_y(lambda u:_bank_point(_BANK_INNER,u))
    crest=boundary_y(_bank_crest_point)
    # Native mesh coordinates arefloat32. Keep crest/outer vertices exact
    # even when their stored value is microscopically below the analytic row.
    if y>=crest-1.e-4:return 0.
    vertical=max(0.,min(1.,(crest-y)/(crest-inner)))
    return 1.45*gain*vertical


def _draw_bank_with_near_ankle_opening(p):
    """Alter the inner boundary before the existing native triangulation.

    C's post-mesh displacement inverted a skinny face and was refused. D
    supplies the one local boundary mapping to the existing producer, so
    every related inner-face row and pigment follows the same control.
    The temporary function namespace is private to this invocation: the
    room module/global producer and its background cache are not mutated.
    Both this file and room_native.py are explicit source-id dependencies.
    """
    changed_points={}
    def inner_point(anchors,u):
        x,y=_bank_point(anchors,u)
        if anchors is _BANK_INNER and u>=9:
            dy=_near_ankle_recession(x,y)
            if dy>0:
                changed_points[round(u,8)]=(x,y,dy)
                return x,y+dy
        return x,y
    namespace=dict(_basin_rim.__globals__)
    namespace['_bank_point']=inner_point
    native_front=FunctionType(_basin_rim.__code__,namespace,
        _basin_rim.__name__,_basin_rim.__defaults__,_basin_rim.__closure__)
    native_front(p,foreground=True)
    print('NEAR_ANKLE_CONTACT_D',{'boundary_points':len(changed_points),
        'max_dy':max((v[2] for v in changed_points.values()),default=0.),
        'room_globals_unchanged':_basin_rim.__globals__['_bank_point'] is _bank_point,
        'method':'boundary_before_existing_native_triangulation'})


# Fissure E is a foreground-only native contour replacement. The W5 room
# producer and its verified cache stay byte-identical. Coordinates are sparse
# authored observations in the canonical8098 design space, not raster samples.
# Each row is(y,left boundary,right boundary); the unequal widths describe
# the narrow upper connection, asymmetric middle wedge and tapered lower tail.
_FISSURE_E_ROWS=(
    (352.8,442.0,442.5),(354.2,443.4,444.4),
    (355.5,445.0,446.3),(357.0,444.3,446.0),
    (358.7,440.6,443.6),(360.9,435.9,438.2),
    (362.1,437.2,439.1),(363.8,440.2,443.4),
    (365.1,441.9,445.4),(367.5,441.7,445.8),
    (369.2,440.6,445.0),(370.5,436.2,441.1),
    (372.0,429.8,433.8),(373.4,429.8,433.0),
    (376.0,429.2,432.0),(378.9,427.2,430.0),
    (381.1,425.5,428.1),(384.0,424.4,426.5),
    (386.0,424.5,425.2),
)
_LEGACY_FISSURE_M=[443.0,353.6,
    (444.4,354.0,446.7,355.2,446.0,356.3),
    (446.1,358.1,439.7,360.0,437.3,361.7),
    (438.2,363.1,443.7,363.7,444.3,365.2),
    (445.0,367.8,442.6,369.4,431.3,372.1),
    (431.4,376.7,427.8,380.8,425.2,384.8)]


def _fissure_e_contour(edge=0.):
    pts=[(left-edge,y) for y,left,right in _FISSURE_E_ROWS]
    pts += [(right+edge,y) for y,left,right in reversed(_FISSURE_E_ROWS)]
    return [*pts[0],*pts[1:],'Z']


def _fissure_frame_offset(frame):
    # Five source-only camera-inverted tracking samples show foreground
    # displacement that the room's single projection does not reproduce.
    # This is an authored foreground transform, not a claim about the
    # original production camera or a claim that the floor physically moves.
    if not 8058<=frame<=8117:raise ValueError('Fissure motion outside authored shot')
    return at(frame,(8058,0.,-.75),(8078,0.,-1.5),(8098,0.,0.),
              (8108,-1.25,-.25),(8117,-2.25,1.))


def _draw_fissure_e(p):
    dx,dy=_fissure_frame_offset(int(p.scene.frame_current))
    p.c.save();p.c.translate(dx,dy)
    try:
        # Two closed native meshes keep the old two-object draw-order budget.
        # The narrow softer outer contour follows the new nonuniform boundaries;
        # no constant-width tubular stroke or disconnected cover patch remains.
        p.path(_fissure_e_contour(.36),
            p.grad((0,352.8,0,386.0),[(0,'3c344800'),(.14,'29263c17'),
                (.40,'20253c32'),(.79,'14213d32'),(1,'1e2c5100')]),None,0)
        p.path(_fissure_e_contour(),
            p.grad((0,352.8,0,386.0),[(0,'3a334c00'),(.10,'302a3b88'),
                (.22,'2c293edc'),(.34,'1c1b2bef'),(.49,'171827f7'),
                (.64,'17203bfa'),(.82,'0f1936f8'),(.96,'121e3ef5'),
                (1,'1e2c5100')]),None,0)
    finally:p.c.restore()


class _FissureECanvas:
    """Narrow checked adapter for the frozen M producer's two final strokes.

    Every unrelated operation delegates unchanged. If M's crack contract
    changes, refuse the render rather than leave a second fissure or silently
    suppress an unknown path. No room globals/materials/cache are modified.
    """
    def __init__(self,canvas):
        self.canvas=canvas
        self.replaced=0

    def __getattr__(self,name):
        return getattr(self.canvas,name)

    def path(self,*args,**kwargs):
        q=args[0] if args else kwargs.get('q')
        if q!=_LEGACY_FISSURE_M:
            return self.canvas.path(*args,**kwargs)
        fill=args[1] if len(args)>1 else kwargs.get('f')
        width=args[3] if len(args)>3 else kwargs.get('w',2)
        expected=(4.8,2.7)
        if self.replaced>=2 or fill is not None or width!=expected[self.replaced]:
            raise RuntimeError('FissureE expected exactly the two frozen M strokes')
        self.replaced+=1
        if self.replaced==2:
            _draw_fissure_e(self.canvas)


def _draw_bank_with_fissure_e(p):
    adapter=_FissureECanvas(p)
    _draw_bank_with_near_ankle_opening(adapter)
    if adapter.replaced!=2:
        raise RuntimeError('FissureE did not replace both frozen M strokes')
    print('FISSURE_E',{'legacy_strokes_replaced':2,
        'closed_native_ribbons':2,'source_raster_inputs':0,
        'room_background_changed':False})


def draw_contact_foreground(p):
    """Loaded-foot earth lip in fixed world/design coordinates.

    The far foot's descending toe edge at x~472 remains exposed.  A local,
    softly graded bank breaks its horizontal sole across x~475--495.  The
    upper ankle is intentionally not masked: its contour/rim discrepancy
    requires a separate geometric/material review, not a larger cover.
    """
    _draw_bank_with_fissure_e(p)
    # Retain the established near-foot patch exactly.
    p.path([415,350.4,(420,348.8,425,349.1,429,351.8),
            (421,352.5),(415,351.8),'Z'],'5b4d59e8',None,0)

    # The bank crest undulates rather than following a straight mask edge.
    # Radial alpha falloffs produce native feathering in both directions;
    # the clip only bounds the observed earth, never the upper ankle/cuff.
    p.c.save()
    p.c.new_path()
    p.c.move_to(473.3,350.7)
    p.c.curve_to(475.3,350.2,475.7,348.5,478.6,348.0)
    p.c.curve_to(481.2,347.4,483.8,348.2,486.2,347.7)
    p.c.curve_to(489.1,347.2,492.9,347.2,494.5,348.4)
    p.c.curve_to(496.0,349.1,497.1,350.0,498.1,351.3)
    p.c.curve_to(495.5,353.8,490.5,354.7,483.4,354.7)
    p.c.curve_to(477.6,354.5,474.2,353.6,473.3,350.7)
    p.c.close_path()
    p.c.clip()

    def bank_lobe(x, y, rx, ry, stops):
        # CanvasUV retains this local coordinate system for the material.
        p.c.save()
        p.c.translate(x,y)
        p.c.scale(rx,ry)
        p.el(0,0,1,1,p.grad((0,0,1),stops),None,0)
        p.c.restore()

    bank_lobe(479.8,350.4,6.5,2.7,
        [(0,'635d73fa'),(.56,'645e75f7'),(.73,'5c566cce'),
         (.89,'544e6650'),(1,'514c6200')])
    bank_lobe(486.0,350.3,8.2,2.8,
        [(0,'736c82ff'),(.43,'716a80ff'),(.69,'676074df'),
         (.87,'5a536b62'),(1,'544e6500')])
    bank_lobe(492.0,350.1,5.6,2.5,
        [(0,'766f83f5'),(.40,'746d82f3'),(.70,'696175b8'),
         (.89,'60596b3b'),(1,'58516700')])
    # The lower scuffed face is darker than the lip, as in the reference.
    bank_lobe(484.6,352.4,11.0,1.8,
        [(0,'514c5fe6'),(.37,'514b5fe0'),(.72,'514a5b80'),
         (1,'4e465700')])
    p.c.restore()

    # Small broken scuffs restore the observed low-contrast grain, without
    # drawing a substitute black outline along the concealed sole.
    p.path([475.4,351.0,(478.1,350.8,481.2,351.6,483.2,351.3)],
           None,'b0a4b323',.42)
    p.path([485.6,352.1,(488.1,351.9,491.5,352.4,494.1,352.0)],
           None,'302a3b33',.42)
    p.path([373,352.2,(387,354.4,402,355.0,413,355.2)],None,'b3a1ad36',.55)
