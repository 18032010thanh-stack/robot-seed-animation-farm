"""Reproduce ridge-only F from frozen E; no active source mutation."""
from pathlib import Path
import ast
import hashlib

root=Path(__file__).resolve().parent
src=root/'character_r10_ankle_e.py'; dst=root/'character_r10_ankle_f.py'
assert hashlib.sha256(src.read_bytes()).hexdigest() == '8f4509dcff0735aa1f93434e7ddef2da0e0afd39602c469e80ae6f86ae3ab3d2'
s=src.read_text()
old="""    cuff_ridge=[421.6+cuff_dx,324.8+hipdy,
        (422.5+cuff_dx,328.8+.75*hipdy,
         422.7+cuff_dx,334.1+.18*hipdy,422.4+cuff_dx,337.2),
        (422.1+cuff_dx,339.5,421.3+cuff_dx,341.4,419.7+cuff_dx,343.1)]
"""
new="""    # F fits the visible ridge distribution to the measured source
    # profiles.  Continuous load controls shift its upper peak right under
    # compression and slightly left while extended.  Filled contours,
    # the lower ankle/sole and the existing load/pose controls are unchanged.
    ridge_extend=min(0.,hipdy)
    ridge_compress=max(0.,hipdy)
    cuff_ridge=[423.0+cuff_dx+.15*ridge_extend+.20*ridge_compress,324.8+hipdy,
        (423.1+cuff_dx+.15*ridge_extend+.15*ridge_compress,328.8+.75*hipdy,
         423.1+cuff_dx+.05*ridge_extend+.10*ridge_compress,334.1+.18*hipdy,
         422.8+cuff_dx+.025*ridge_extend,337.2),
        (423.0+cuff_dx,339.5,422.3+cuff_dx,341.4,421.0+cuff_dx,343.1)]
"""
assert s.count(old)==1; s=s.replace(old,new)
old="""    cuff_top=325+hipdy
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
new="""    # Source onset is less saturated than its middle; its compressed
    # field is narrower and ends sooner.  These are material coordinates,
    # not per-frame visibility keys or changes to the supporting surface.
    ridge_delay=.15+.10*ridge_compress+.01875*ridge_extend
    ridge_tail=.60+.10*ridge_compress
    ridge_width=.75-.01*hipdy
    cuff_top=325+hipdy+ridge_delay
    cuff_bottom=343-ridge_tail
    cuff_peak=max(333.64,cuff_top+4.93)
    cuff_stops_world=[(cuff_top,0),(cuff_top+2.16,.38),
        (cuff_top+4.68,.87),(cuff_peak,.98),(336.88-ridge_tail,.85),
        (339.58-ridge_tail,.52),(341.56-ridge_tail,.15),(cuff_bottom,0)]
    for width,gain in ((4.6,.18),(2.7,.35),(1.65,.98)):
        stops=[]
        for y,a in cuff_stops_world:
            cool=max(0.,1.-(y-cuff_top)/4.8)**3
            stops.append(((y-cuff_top)/(cuff_bottom-cuff_top),
                (cr,cg+(cr*.94-cg)*cool,cb+(cr*.98-cb)*cool,a*gain)))
        line(cuff_ridge,p.grad((422,cuff_top,422,cuff_bottom),stops),width*ridge_width)
"""
assert s.count(old)==1; s=s.replace(old,new)
old_comment='    # Keep the existing physical top taper length and the lower fade\n    # positions.  Extra early surface creates a longer lit middle instead\n    # of stretching the top fade into the missing bright portion.\n'
new_comment='    # Retain the source-coupled light length, then refine its onset and\n    # shorter lower taper using the measured E/source profile differences.\n'
assert s.count(old_comment)==1; s=s.replace(old_comment,new_comment)
ast.parse(s)
if dst.exists(): assert dst.read_text()==s, 'Frozen F differs; create a new revision.'
else: dst.write_text(s)
print(hashlib.sha256(dst.read_bytes()).hexdigest())
