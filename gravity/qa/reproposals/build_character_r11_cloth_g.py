"""Reproduce isolated front-garment G from frozen R11 character F."""
from pathlib import Path
import ast
import hashlib

HERE=Path(__file__).resolve().parent
src=HERE/'character_r10_ankle_f.py'
dst=HERE/'character_r11_cloth_g.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='d17d05d56ac4cefbc05608d8d220c8f45e9f854dc42cd26109e3c058dc8d58cf'
s=src.read_text()
old="""         grad((468,272,457,330),['646173','42465e','2d3446'],early=(469,242,454,321)),INK,2.5)
    path([425,286,(418,294,418,310,425,321),(432,327,440,330,449,329),
          (434,326,429,317,429,306),(424,298,422,291,425,286)],'292d43',None,warp=True,
         early=[430,268,(421,275,416,289,418,301),(421,311,435,316,446,319),
          (430,315,426,309,425,299),(422,288,426,276,430,268)])
"""
new="""         grad((468,272,457,330),['535464','35394c','2b3043'],early=(469,242,454,321)),INK,2.5)
    # G: observed front cloth is darker and its broad shaded plane gathers
    # near the compressed lower fold.  The old tall, uniform side stripe
    # does not occur in the clear8058 source.  Keep the existing silhouette;
    # all new pigment is native geometry clipped to front_current.
    near_clip(front_current)
    path([417,305,(423,319,436,325,451,327),(463,328,473,321,481,315),
          (482,327,456,338,437,335),(420,331,409,316,417,305),'Z'],
         grad((437,307,445,333),[(0,'141a2b00'),(.30,'151a2b32'),
              (.65,'151b2baa'),(1,'131728dd')],early=(438,294,445,321)),
         None,0,warp=True,
         early=[420,294,(425,307,438,312,450,314),(460,315,468,309,474,303),
          (477,315,451,326,435,322),(420,317,413,303,420,294),'Z'])
    # One soft, bent crease is visible below the near sleeve before chalk:
    #8058 roughly(456,267)..(466,288);8070/8077 show the same feature moving
    # with the garment.  Later covered portions are an attached continuation,
    # not an asserted observation through the overlay.
    front_crease=[457.3,289.0,(457.6,296.1,458.8,302.2,465.5,309.6)]
    crease_early=[456.1,267.4,(456.5,274.3,457.8,280.5,465.5,287.8)]
    for width,gain in ((4.5,.10),(2.6,.18),(1.15,.55)):
        line(front_crease,grad((457.3,289,465.5,309.6),
             [(t,(20/255,25/255,41/255,a*gain))
              for t,a in ((0,0),(.15,.65),(.45,1),(.83,.50),(1,0))],
             early=(456.1,267.4,465.5,287.8)),width,True,early=crease_early)
    p.c.restore()
"""
assert s.count(old)==1; s=s.replace(old,new)
old="""    line([474,308,(481,308,490,304,497,301)],'313548',1.2,True,
         early=[474,287,(480,285,484,284,488,283)])
"""
new="""    # The source has three short directional creases here, not the old
    # single long line.  Reuse the torso deformation and the same closed
    # surface clip; no new body, hand, camera or load timing is introduced.
    near_clip(front_current)
    front_hatches=[
        ([480.0,305.0,(477.4,305.7,475.6,307.6,473.5,309.1)],
         [480.0,283.7,(477.4,284.4,475.6,286.3,473.5,287.8)]),
        ([484.2,306.1,(481.9,307.3,479.7,308.8,477.7,310.3)],
         [484.2,284.8,(481.9,286.0,479.7,287.5,477.7,289.0)]),
        ([488.2,307.2,(485.6,308.3,483.6,310.4,481.5,311.6)],
         [488.2,285.9,(485.6,287.0,483.6,289.1,481.5,290.3)])]
    for current,early in front_hatches:
        span=(*current[:2],*current[-1][-2:])
        initial_span=(*early[:2],*early[-1][-2:])
        line(current,grad(span,[(0,'151b2b00'),(.23,'151b2b25'),
             (.72,'151b2b20'),(1,'151b2b00')],early=initial_span),
             2.35,True,early=early)
        line(current,grad(span,[(0,'151b2b80'),(.23,'151b2bdd'),
             (.72,'151b2bd0'),(1,'151b2b50')],early=initial_span),
             1.15,True,early=early)
    p.c.restore()
"""
assert s.count(old)==1; s=s.replace(old,new)
ast.parse(s)
if dst.exists():assert dst.read_text()==s,'Frozen G differs; use a new revision.'
else:dst.write_text(s)
print(hashlib.sha256(dst.read_bytes()).hexdigest())
