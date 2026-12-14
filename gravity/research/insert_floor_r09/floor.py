"""One floor chart for the insert's pressure bank, wear and transient rings.

The inherited body, hands, feet, glyph/chalk drawings and camera are untouched.
These are manually authored native paths, never source raster contours.
"""
from math import pi

REAR_ARC = [443,399,(434,389,450,383,471,389),(490,391,499,401,504,411)]
FRONT_ARC = [353,472,(373,481,397,477,416,470),(423,468,429,463,436,462)]
REAR_IMPRESSION = [443,399,(434,389,450,383,471,389),
                   (490,391,499,401,504,411),
                   (489,414,471,408,460,405),(449,403,443,402,443,399)]
FRONT_IMPRESSION = [354,470,(356,455,364,447,377,445),
                    (394,443,411,450,420,459),
                    (417,470,397,478,378,477),(364,476,357,474,354,470)]
FRONT_PIGMENT = [353,472,(363,472,372,475,383,474),
                 (399,475,419,470,436,462),
                 (430,468,424,471,419,473),
                 (404,479,386,482,369,480),
                 (359,479,353,477,353,472),'Z']

# Exact original8118--8143 was inspected as26 pictures. Both faint contact
# ellipses become visible around8126, expand through the loaded stance and
# disappear by8141. This sparse authored track is not a recovered simulation.
PRESSURE_KEYS = ((8118,1.0,0.),(8125,1.0,0.),(8126,1.0,.18),
                 (8128,1.10,.30),(8130,1.20,.35),(8134,1.27,.30),
                 (8137,1.33,.22),(8140,1.36,.04),(8141,1.36,0.),
                 (8143,1.36,0.))


def pressure_state(frame):
    for a,b in zip(PRESSURE_KEYS,PRESSURE_KEYS[1:]):
        if frame<=b[0]:
            t=max(0.,min(1.,(frame-a[0])/(b[0]-a[0])))
            return tuple(a[k]+(b[k]-a[k])*t for k in (1,2))
    return PRESSURE_KEYS[-1][1:]


def bank_to_floor_chart():
    """Re-express the existing8130 bank in the canonical floor coordinates.

    F8130's geometry is preserved exactly. At other times the bank now moves
    with the floor instead of independently following the right foot.
    """
    floor_s=1.042
    floor_tx=447+1.5-447*floor_s
    floor_ty=400+6.-400*floor_s
    foot_sx=(706-537)/(700-535)
    foot_sy=(454-362)/(446-355)
    foot_tx=537-535*foot_sx
    foot_ty=362-355*foot_sy
    return (foot_sx/floor_s,foot_sy/floor_s,
            (foot_tx-floor_tx)/floor_s,(foot_ty-floor_ty)/floor_s)


def install(base):
    old_fill=base._feathered_fill
    def feathered_fill(p,q,fill,feather=3.,name='insert_feathered_surface'):
        result=old_fill(p,q,fill,.85 if name=='insert_slab_gap' else feather,name)
        if result and name=='insert_slab_gap':
            result['gravity_component']='insert_floor_gap_core'
        if result and name=='insert_pressure_bank':
            result['gravity_component']='insert_floor_owned_pressure_bank'
        return result
    base._feathered_fill=feathered_fill

    def mark_new(p,before,component):
        for o in p.collection.all_objects:
            if o.get('canvas_order',-1)>before:
                o['gravity_component']=component
                o['gravity_space_owner']='canonical_insert_floor'

    old_background=base._background
    def background(p,frame):
        old_line=p.line
        changed=[0,0]
        def line(q,*args,**kwargs):
            if q==REAR_ARC:
                changed[0]+=1;before=p._draw_count
                base._soft_ribbon(p,REAR_IMPRESSION,10.5,'6f6c79',.45,False)
                mark_new(p,before,'insert_rear_soft_impression')
                return
            if q==FRONT_ARC:
                changed[1]+=1;before=p._draw_count
                base._soft_ribbon(p,FRONT_IMPRESSION,8.5,'62616e',.29,False)
                base._feathered_fill(p,FRONT_PIGMENT,'474457b4',1.2,
                                    'insert_near_worn_pigment')
                mark_new(p,before,'insert_front_irregular_impression')
                return
            return old_line(q,*args,**kwargs)
        p.line=line
        try:old_background(p,frame)
        finally:p.line=old_line
        if changed!=[1,1]:raise RuntimeError('Retained floor arc producers changed')
        scale,opacity=pressure_state(frame)
        if opacity<=0:return
        p.c.save();base._floor_transform(p,frame)
        before=p._draw_count
        color='3d3c50'+f'{round(opacity*255):02x}'
        for cx,cy,rx,ry,angle in ((279,435,100,20,.018),(596,430,110,22,-.035)):
            p.el(cx,cy,rx*scale,ry*scale,None,color,.55,ang=angle)
        mark_new(p,before,'insert_transient_foot_pressure_ellipse')
        p.c.restore()
    base._background=background

    old_foreground=base._foreground_contact
    def foreground(p,frame):
        old_transform=base._foot_transform
        calls=[]
        def floor_owned_transform(canvas,source_frame,left):
            if left:raise RuntimeError('Expected only the retained right bank')
            calls.append(source_frame)
            base._floor_transform(canvas,source_frame)
            sx,sy,tx,ty=bank_to_floor_chart()
            canvas.c.translate(tx,ty);canvas.c.scale(sx,sy)
        base._foot_transform=floor_owned_transform
        try:old_foreground(p,frame)
        finally:base._foot_transform=old_transform
        if calls!=[frame]:raise RuntimeError('Pressure-bank transform owner changed')
    base._foreground_contact=foreground
