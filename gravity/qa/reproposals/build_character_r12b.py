"""Near-knee/center-cloth ownership repair from exact frozen R12a.

Source-only proposal. No source pixels, image assets, active edits or render.
"""
from pathlib import Path
import hashlib,ast

H=Path(__file__).resolve().parent
p=H/'character_r12a.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='0c13cabe19022101ba32b6d986ca4792081036391e3092f159dc6916cf521f13'
s=p.read_text()
old='''    # I2 uses the measured filled crease contours instead of a subpixel
    # scalar-field peak. I's long line was 1..2px too high and too weak.
    # The source tip at (414,292) is covered by the current front outline;
    # that separate front-contour dependency is not hidden by overpainting.
    near_clip(near_surface)
    crease_shapes=['''
new='''    # The observed V lies on continuous near-knee/center cloth. There is
    # no source ink seam rising between these two native paint receivers.
    # Keep one shared crease geometry/material; the opaque center fill later
    # replaces its covered portion, which is then painted on that receiver.
    # This is surface ownership, not an extended line through an occluder.
    crease_shapes=['''
assert s.count(old)==1;s=s.replace(old,new)
start=s.index('    for q,ax,ay,slope,bx in crease_shapes:')
end=s.index('    cuff_edge=',start)
oldloop=s[start:end]
assert oldloop.endswith('    p.c.restore()\n')
newloop='    def paint_knee_crease(receiver):\n        near_clip(receiver)\n'+''.join('    '+line if line.strip() else line for line in oldloop.splitlines(keepends=True))+'    paint_knee_crease(near_surface)\n'
s=s[:start]+newloop+s[end:]
old="""    p.path(front_current,
         grad((468,272,457,330),['535464','35394c','2b3043'],early=(469,242,454,321)),INK,2.5)
"""
new="""    p.path(front_current,
         grad((468,272,457,330),['535464','35394c','2b3043'],early=(469,242,454,321)),None,0)
    # R12b: retain the established outer/right/lower contour through the
    # common lower anchor. The final rising closure is only a paint boundary,
    # not a visible source seam. Its observed low fold is drawn below.
    line(front_current[:7],INK,2.5)
    # Keep the real upper return/arm-opening boundary. Only the first low
    # rising piece is unobserved. Early source already has three cubics;
    # split the late cubic at the identical1/3 parameter, without fitting it.
    if len(front_current)>10:
        upper_border=[*front_current[8][-2:],*front_current[9:-1]]
    else:
        q=front_current[8]
        a=front_current[7][-2:];b=q[:2];c=q[2:4];d=q[4:]
        def ink_lerp(u,v):return (u[0]+(v[0]-u[0])/3,u[1]+(v[1]-u[1])/3)
        ab,bc,cd=ink_lerp(a,b),ink_lerp(b,c),ink_lerp(c,d)
        abc,bcd=ink_lerp(ab,bc),ink_lerp(bc,cd)
        middle=ink_lerp(abc,bcd)
        upper_border=[*middle,(*bcd,*cd,*d)]
    line(upper_border,INK,2.5)
"""
assert s.count(old)==1;s=s.replace(old,new)
marker='''    # Observed U-shaped front below the head. Its exact anatomical label is
'''
addition='''    # R12b: reproduce the visible low fold, rather than tracing the closed
    # center-cloth receiver all the way upward through the V crease. Keys
    # below are observed world-space offsets from the existing lower anchor.
    # Their attachment inherits the same load/settle; no body timing changes.
    # Columns: left notch, upper tip, tapered inner return, stem C1/C2.
    fold_offsets=at(frame,
        (8058,-24.2,-13.7,-22.2,-16.8,-18.0,-8.6,-10.0,-2.0,-18.5,-8.8),
        (8070,-23.955457746479,-15.231029929577,
              -20.955457746479,-18.831029929577,
              -15.855457746479,-8.131029929577,
              -9.555457746479,-3.331029929577,
              -19.055457746479,-11.531029929577),
        (8098,-15.0,-13.4,-13.1,-15.3,-9.1,-7.0,-6.0,-3.5,-11.3,-10.0),
        (8117,-17.149163732394,-12.807328345070,
              -14.049163732394,-15.507328345070,
              -10.149163732394,-6.407328345070,
              -7.249163732394,-3.407328345070,
              -13.249163732394,-10.207328345070))
    anchor=front_current[6][-2:]
    fold_points=[(anchor[0]+x,anchor[1]+y) for x,y in zip(fold_offsets[::2],fold_offsets[1::2])]
    left_tip,upper_tip,inner_return,stem_c1,stem_c2=fold_points
    line([*anchor,(*stem_c1,*stem_c2,*left_tip)],INK,2.5)
    def fold_mix(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    # One opaque tapered cloth-fold shape. Controls remain inside the
    # observed tip/return triangle, avoiding alpha-stroke joins and loops.
    notch=[*upper_tip,
        (*fold_mix(upper_tip,left_tip,.32),*fold_mix(upper_tip,left_tip,.72),*left_tip),
        (*fold_mix(left_tip,inner_return,.28),*fold_mix(left_tip,inner_return,.76),*inner_return),
        (*fold_mix(inner_return,upper_tip,.28),*fold_mix(inner_return,upper_tip,.75),*upper_tip),'Z']
    path(notch,INK,None,0)
    # The original near-side paint is hidden by an opaque center fill in
    # their overlap. This second receiver therefore exposes exactly one
    # shared crease contribution per visible pixel, with no geometric patch.
    paint_knee_crease(front_current)

'''
assert s.count(marker)==1;s=s.replace(marker,addition+marker)
ast.parse(s);compile(s,'character_r12b.py','exec')
out=H/'character_r12b.py'
if out.exists():assert out.read_text()==s,'Frozen R12b differs.'
else:out.write_text(s)
print(hashlib.sha256(out.read_bytes()).hexdigest())
