"""I2 corrects actual I8058 layer order and observed narrow cloth markings."""
from pathlib import Path
import ast,hashlib
HERE=Path(__file__).resolve().parent
src=HERE/'character_r11_trouser_i.py';dst=HERE/'character_r11_trouser_i2.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='e0c4aa09ffbbc3062dbb7efbd90a66503b194c7a118518a6474d433e63fb112b'
s=src.read_text()
s=s.replace("['343443','333441','393947']),INK,3.5)","['343443','333441','393947']),None,0)")
s=s.replace("3.3,'bcad9a',","3.3,'aaa9b4',")
s=s.replace("1.9,'c6b9a2',","1.9,'b8b6bf',")
s=s.replace("    for q in far_marks:\n        path(far_cloth(q),'202330b8',None,0)","""    for q in far_marks:
        # The source marks have a visible filled width, not hairline dashes.
        ax,ay=q[:2]
        wider=_deform(q,lambda x,y:(x,ay+.75*(x-ax)+.35+
            (y-ay-.75*(x-ax)-.35)*1.65))
        path(far_cloth(wider),'161b2bd8',None,0)""")
needle="    p.c.restore()\n\n    # The source cuff's right shaded boundary"
replacement="""    p.c.restore()
    # I8058 painted the inner half of the black outline with reflection.
    # Keep the same cloth contour, then place its ink above all cloth paint.
    # This is layer correction, not a dark overlay outside the real surface.
    path(far_leg,None,INK,3.5)

    # The source cuff's right shaded boundary"""
assert s.count(needle)==1;s=s.replace(needle,replacement)
a=s.index('    # Two short converging folds are visible under the hand')
b=s.index('    cuff_edge=',a)
s=s[:a]+'''    # I2 uses the measured filled crease contours instead of a subpixel
    # scalar-field peak. I's long line was 1..2px too high and too weak.
    # The source tip at (414,292) is covered by the current front outline;
    # that separate front-contour dependency is not hidden by overpainting.
    near_clip(near_surface)
    crease_shapes=[
        ([399.4,296.2,(403.3,294.7,409.3,292.9,415.2,291.8),
          (415.7,291.7,416.0,292.0,415.6,292.6),
          (409.7,293.6,403.6,296.4,399.6,297.0),'Z'],400.,296.5,-.27,416.),
        ([400.8,296.5,(402.7,296.8,405.5,297.9,407.3,298.7),
          (407.8,299.0,407.8,299.4,407.3,299.5),
          (405.1,299.2,402.8,298.0,400.7,297.1),'Z'],401.,296.8,.31,407.7)]
    for q,ax,ay,slope,bx in crease_shapes:
        for width_scale,gain in ((1.75,.24),(1.,.88)):
            paint=_deform(q,lambda x,y:(x+cuff_dx,
                ay+slope*(x-ax)+(y-ay-slope*(x-ax))*width_scale))
            path(paint,p.grad((ax+cuff_dx,ay,bx+cuff_dx,ay+slope*(bx-ax)),
                [(t,(21/255,27/255,43/255,a*gain))
                 for t,a in ((0,.45),(.17,1.),(.83,1.),(1,.42))]),None,0)
    p.c.restore()
''' + s[b:]
a=s.index('    near_marks=[')
b=s.index('    p.c.restore()',a)
s=s[:a]+'''    near_marks=[
        [401.9,340.5,(403.0,340.3,404.8,340.5,405.7,340.9),
         (405.6,341.7,403.6,342.1,402.5,341.5),
         (402.1,341.2,401.9,340.9,401.9,340.5),'Z'],
        [407.8,341.5,(408.7,341.2,410.4,341.1,411.2,341.0),
         (411.3,341.8,409.8,342.9,408.6,342.5),
         (408.2,342.3,407.9,341.8,407.8,341.5),'Z'],
        [412.7,340.9,(413.4,340.5,414.9,340.2,415.7,339.9),
         (415.8,340.9,414.8,342.0,413.6,342.0),
         (413.2,341.8,412.8,341.2,412.7,340.9),'Z']]
    for q in near_marks:
        path(_deform(q,lambda x,y:(x+cuff_dx*.35,y)),'151a28d8',None,0)
''' + s[b:]
ast.parse(s)
if dst.exists():assert dst.read_text()==s,'Frozen I2 differs; use a new revision.'
else:dst.write_text(s)
print(hashlib.sha256(dst.read_bytes()).hexdigest())
