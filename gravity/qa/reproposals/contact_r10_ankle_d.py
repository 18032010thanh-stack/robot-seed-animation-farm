"""Native foreground contact for real source frames8058--8117.

The continuous basin field shares its material construction with the native
background. Existing near/far-foot occlusion patches remain unchanged.
"""
from room_native import _basin_rim, _bank_point, _bank_crest_point, _BANK_INNER
from types import FunctionType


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


def draw_contact_foreground(p):
    """Loaded-foot earth lip in fixed world/design coordinates.

    The far foot's descending toe edge at x~472 remains exposed.  A local,
    softly graded bank breaks its horizontal sole across x~475--495.  The
    upper ankle is intentionally not masked: its contour/rim discrepancy
    requires a separate geometric/material review, not a larger cover.
    """
    _draw_bank_with_near_ankle_opening(p)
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
