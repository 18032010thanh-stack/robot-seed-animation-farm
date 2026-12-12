"""Reproduce the bounded cuff-ridge E candidate from frozen character B.

Only source-authored native contours/materials are emitted.  This is not a
renderer, and does not modify active character_native.py or Contact D.
"""
from pathlib import Path
import ast
import hashlib

root = Path(__file__).resolve().parent
src = root / "character_r10_ankle_b.py"
dst = root / "character_r10_ankle_e.py"
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    "005e6087b1f32a46581ac901468178c300ecd46da925beee99ccebb9dfc7a809"
)
s = src.read_text()
old = """    # Left leg/hem and the upper-right curve above y320 remain exact F.
"""
new = """    # E retains the left leg/hem and planted lower return.  The observed
    # upper cuff edge/ridge length responds to the same hem load as the
    # overlying shirt; the B surface was too short/narrow in the early pose.
"""
assert s.count(old) == 1
s = s.replace(old, new)
old = """        (406,276,396,273,389,275),'Z']
    # B separates the common dark silhouette from the gray cuff opening.
"""
new = """        (406,276,396,273,389,275),'Z']
    # Move only the upper-right support (y300..336.8).  The lower cubic,
    # opening, ankle and ground anchors remain B.  No new pose/alpha keys.
    def cuff_support(q):
        result=[]
        for x,y in zip(q[::2],q[1::2]):
            weight=max(0,min((y-300)/20,(336.8-y)/16.8,1))
            result.extend((x,y+hipdy*weight))
        return tuple(result)
    near_leg[6]=cuff_support(near_leg[6])
    near_leg[7]=cuff_support(near_leg[7])
    # B separates the common dark silhouette from the gray cuff opening.
"""
assert s.count(old) == 1
s = s.replace(old, new)
old = """    cuff_ridge=[421.6+cuff_dx,324.8,
        (422.5+cuff_dx,328.8,422.7+cuff_dx,334.1,422.4+cuff_dx,337.2),
        (422.1+cuff_dx,339.5,421.3+cuff_dx,341.4,419.7+cuff_dx,343.1)]
"""
new = """    # The source top moves with the loaded shirt while the dark lower
    # interruption stays above the fixed ankle glint.  Length/placement
    # change on the same filled surface; the shirt still occludes it.
    cuff_ridge=[421.6+cuff_dx,324.8+hipdy,
        (422.5+cuff_dx,328.8+.75*hipdy,
         422.7+cuff_dx,334.1+.18*hipdy,422.4+cuff_dx,337.2),
        (422.1+cuff_dx,339.5,421.3+cuff_dx,341.4,419.7+cuff_dx,343.1)]
"""
assert s.count(old) == 1
s = s.replace(old, new)
old = """    cuff_stops=[(0,0),(.12,.38),(.26,.87),(.48,.98),
                (.66,.85),(.81,.52),(.92,.15),(1,0)]
    for width,gain in ((4.6,.18),(2.7,.35),(1.65,.98)):
        line(cuff_ridge,p.grad((422,325,422,343),
            [(t,(cr,cg,cb,a*gain)) for t,a in cuff_stops]),width)
"""
new = """    # Keep the existing physical top taper length and the lower fade
    # positions.  Extra early surface creates a longer lit middle instead
    # of stretching the top fade into the missing bright portion.
    cuff_top=325+hipdy
    cuff_peak=max(333.64,cuff_top+4.93)
    cuff_stops_world=[(cuff_top,0),(cuff_top+2.16,.38),
        (cuff_top+4.68,.87),(cuff_peak,.98),(336.88,.85),
        (339.58,.52),(341.56,.15),(343,0)]
    cuff_stops=[((y-cuff_top)/(343-cuff_top),a)
                for y,a in cuff_stops_world]
    for width,gain in ((4.6,.18),(2.7,.35),(1.65,.98)):
        line(cuff_ridge,p.grad((422,cuff_top,422,343),
            [(t,(cr,cg,cb,a*gain)) for t,a in cuff_stops]),width)
"""
assert s.count(old) == 1
s = s.replace(old, new)
ast.parse(s)
if dst.exists():
    assert dst.read_text() == s, "Frozen E differs; create a new revision."
else:
    dst.write_text(s)
print(hashlib.sha256(dst.read_bytes()).hexdigest())
