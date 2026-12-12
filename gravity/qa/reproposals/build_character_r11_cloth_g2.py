"""Reproduce G2: only the actual G8058 shade-tip and crease-shape faults."""
from pathlib import Path
import ast
import hashlib

HERE = Path(__file__).resolve().parent
src = HERE / 'character_r11_cloth_g.py'
dst = HERE / 'character_r11_cloth_g2.py'
assert hashlib.sha256(src.read_bytes()).hexdigest() == 'e77d5a77c8753c114d9ba334a0b8c0f1e396581883ea26db23b6fbb3d82d9334'
s = src.read_text()
start = s.index('    path([417,305,(423,319,436,325,451,327)')
end = s.index('    p.c.restore()', start)
new = """    # G2: let the low shade continue below the diagonal cloth boundary.
    # The native surface clip ends it at the hem; an internal pointed
    # return at(474,303) created G8058's unsupported triangular paint tip.
    path([417,305,(423,319,436,325,451,327),(463,328,478,328,491,325),
          (492,341,453,343,432,335),(420,331,409,316,417,305),'Z'],
         grad((437,307,445,333),[(0,'141a2b00'),(.30,'151a2b32'),
              (.65,'151b2baa'),(1,'131728dd')],early=(438,294,445,321)),
         None,0,warp=True,
         early=[420,294,(425,307,438,312,450,314),(462,315,480,314,492,313),
          (491,332,448,335,428,325),(420,317,413,303,420,294),'Z'])
    # The source crease is a tapered tonal plane, wider in its upper/middle
    # part. G's constant-width curved stroke did not reproduce that shape.
    # Two nested native fills soften the edge without a separate ink line.
    # Only8058/8070/8077 expose this feature; its late covered continuation
    # follows the existing garment warp and is not an asserted observation.
    front_crease=[457.2,288.4,(458.8,291.8,460.2,301.3,467.1,310.2),
          (463.7,308.9,457.1,302.3,455.9,297.5),
          (455.2,293.9,456.2,290.9,457.2,288.4),'Z']
    crease_early=[456.0,266.8,(457.6,270.2,459.0,279.7,465.9,288.6),
          (462.5,287.3,455.9,280.7,454.7,275.9),
          (454.0,272.3,455.0,269.3,456.0,266.8),'Z']
    for shrink,gain in ((1.0,.17),(.72,.49)):
        q=_deform(front_crease,lambda x,y:(
            457.2+.42*(y-288.4)+(x-457.2-.42*(y-288.4))*shrink,y))
        e=_deform(crease_early,lambda x,y:(
            456.0+.42*(y-266.8)+(x-456.0-.42*(y-266.8))*shrink,y))
        path(q,grad((457.2,288.4,467.1,310.2),
             [(t,(20/255,25/255,41/255,a*gain))
              for t,a in ((0,0),(.16,.65),(.39,1),(.65,.65),(.86,.28),(1,0))],
             early=(456.0,266.8,465.9,288.6)),None,0,True,early=e)
"""
s = s[:start] + new + s[end:]
ast.parse(s)
if dst.exists():
    assert dst.read_text() == s, 'Frozen G2 differs; use a new revision.'
else:
    dst.write_text(s)
print(hashlib.sha256(dst.read_bytes()).hexdigest())
