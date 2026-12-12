"""Reproduce bounded trouser I from frozen active R11 (ankle F/hand F).

Only authored trouser surfaces change. No source-image inputs, new pose keys,
shared Canvas changes, camera, hand, head, ankle or contact source changes.
"""
from pathlib import Path
import ast
import hashlib

HERE=Path(__file__).resolve().parent
src=HERE/'character_r10_ankle_f.py'
dst=HERE/'character_r11_trouser_i.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='d17d05d56ac4cefbc05608d8d220c8f45e9f854dc42cd26109e3c058dc8d58cf'
s=src.read_text()
a=s.index('    # Source-visible far trouser cuff:')
b=s.index('    # The source cuff\'s right shaded boundary',a)
s=s[:a]+'''    # Trouser I: source 8058/8098 has a more diagonal inner cloth edge,
    # not the old vertical inset.  At 8117 the visible cloth is about 1.5px
    # left relative to the existing camera; reuse cuff_dx, never move the
    # planted foot or introduce new body/pose keys.
    far_cloth_dx=.70*cuff_dx
    def far_cloth(q):
        return _deform(q,lambda x,y:(x+far_cloth_dx,y))
    far_leg=far_cloth([498,304,(510,297,526,289,539,291),
        (541,292,541,294,538,298),(528,314,515,333,506,344),
        (503,347,500,348,498,345),(491,339,485,334,481,330),
        (484.5,323,491.3,313.1,498,304),'Z'])
    path(far_leg,p.grad((515+far_cloth_dx,300,504+far_cloth_dx,345),
         ['343443','333441','393947']),INK,3.5)
    # Replace the hard triangular slab with a bounded soft native field
    # along the observed inner side of the right ink.  This is the frozen
    # unsigned-distance helper, not a texture or a new shader system.
    _surface_reflection(p,far_leg,far_cloth([535.7,297.5,
        (528.0,309.5,515.9,329,504.4,341.1)]),3.3,'bcad9a',
        strength=.12,surface_profile=False,start_gain=True)
    _surface_reflection(p,far_leg,far_cloth([491.1,315.0,
        (489.7,319.1,486.3,324.0,483.6,327.9)]),1.9,'c6b9a2',
        strength=.15,surface_profile=False,start_gain=True)
    # Short, irregular filled creases follow the diagonal fabric hem;
    # none is a transparent stroked join/cap or a continuous zigzag.
    near_clip(far_leg)
    far_marks=[
        [486.6,330.4,(488.0,330.6,489.3,332.1,490.0,333.0),
         (489.0,333.0,487.3,331.9,486.6,330.4),'Z'],
        [491.0,333.3,(492.6,333.7,494.2,335.0,494.6,336.0),
         (493.4,335.8,491.8,334.8,491.0,333.3),'Z'],
        [496.0,336.4,(497.3,336.7,499.0,338.1,499.5,339.0),
         (498.3,338.8,496.8,337.8,496.0,336.4),'Z']]
    for q in far_marks:
        path(far_cloth(q),'202330b8',None,0)
    # The small upper V crease is directly visible in 8058; the existing
    # shirt/arm naturally hide it later. Covered continuation is not claimed
    # as observed anatomy, and it receives no artificial visibility key.
    path(far_cloth([527.3,296.1,(529.3,296.3,531.2,297.0,533.5,298.1),
        (532.0,297.8,528.7,297.0,527.3,296.1),'Z']),'1d2030c0',None,0)
    path(far_cloth([531.3,297.0,(533.4,295.6,536.0,294.5,537.8,294.1),
        (536.2,295.6,533.5,297.2,532.3,297.8),'Z']),'1d2030d8',None,0)
    p.c.restore()

''' + s[b:]
old='''    near_leg=[389,275,(386,279,388,299,390,312),(391,328,393,341,396,346),
        (400,349,410,351,416,347),'''
new='''    # Only the left cloth shaft/hem is reauthored. Source dark-core rows
    # 300..346 require a narrower left side; painting over the old outline
    # would leave the actual silhouette wrong. Right cuff/ankle supports below
    # and the final (416,347) attachment stay fixed. cuff_dx already carries
    # the observed late cloth narrowing and adds no new motion channel.
    near_leg=[389,275,(388.6+cuff_dx,279,391.0+cuff_dx,299,392.8+cuff_dx,312),
        (394.4+cuff_dx,328,395.3+cuff_dx,341,400.3+cuff_dx,346),
        (403.5+cuff_dx*.75,349,411.0+cuff_dx*.15,351,416,347),'''
assert s.count(old)==1;s=s.replace(old,new)
old='''    near_surface[3]=(391,328,393,340.5,396,344.6)
    near_surface[4]=(400,346.6,410,347.4,416,344.6)'''
new='''    near_surface[3]=(394.4+cuff_dx,328,395.3+cuff_dx,340.5,400.3+cuff_dx,344.6)
    near_surface[4]=(403.5+cuff_dx*.75,346.6,411.0+cuff_dx*.15,347.4,416,344.6)'''
assert s.count(old)==1;s=s.replace(old,new)
old='''    path(near_surface,p.grad((389,285,418,326),['4a4857','393743','2c2c39']),None,0)
    near_clip(near_surface)
    path([390,287,(390,309,394,337,398,343),(401,346,409,347,414,344),
          (409,345,402,339,401,328),(398,311,399,299,401,291)],'292a38',None)
    p.c.restore()'''
new='''    path(near_surface,p.grad((402,285,409,344),
        [(0,'464452'),(.45,'333442'),(.78,'2a2d3b'),(1,'353542')]),None,0)
    near_clip(near_surface)
    # The source left plane darkens softly near the ink rather than forming
    # a broad, hard-edged vertical strip. It remains inside the real surface.
    path([391.3+cuff_dx,291,(391.8+cuff_dx,309,394.9+cuff_dx,334,400.7+cuff_dx,342.4),
          (404.1+cuff_dx*.75,345.7,410.3,346.1,414.2,343.8),
          (409.8,344.8,405.3+cuff_dx*.5,339.2,403.4+cuff_dx*.5,330),
          (399.7+cuff_dx,312,397.9+cuff_dx,297.9,397.2+cuff_dx,291),'Z'],
         p.grad((395.5+cuff_dx,315,404.8+cuff_dx,315),
          [(0,'121525c0'),(.30,'14182780'),(1,'1a1d2b00')]),None,0)
    p.c.restore()
    # Two short converging folds are visible under the hand in clear8058.
    # They belong to the cloth and are simply occluded by the existing arm
    # and chalk later; hidden lower-band anatomy is not invented.
    _surface_reflection(p,near_surface,_deform([398.9,295.1,
        (403.2,293.6,409.3,291.9,415.0,291.2)],lambda x,y:(x+cuff_dx,y)),
        1.8,'141927',strength=.70,surface_profile=False,start_gain=True)
    _surface_reflection(p,near_surface,_deform([401.1,295.3,
        (402.7,296.1,404.9,297.3,407.3,298.2)],lambda x,y:(x+cuff_dx,y)),
        1.35,'141927',strength=.67,surface_profile=False,start_gain=True)'''
assert s.count(old)==1;s=s.replace(old,new)
old="    _surface_reflection(p,near_surface,[396,344.6,near_surface[4]],1.6,'151321',"
new="    _surface_reflection(p,near_surface,[*near_surface[3][-2:],near_surface[4]],1.6,'151321',"
assert s.count(old)==1;s=s.replace(old,new)
old="    line([*near_leg[:2],near_leg[2],near_leg[3],near_leg[4]],INK,2.8)"
new="    line([*near_leg[:2],near_leg[2],near_leg[3],near_leg[4]],INK,4.0)"
assert s.count(old)==1;s=s.replace(old,new)
old="    line([399,342,(405,344),(412,343)],'171822',1.05)"
new='''    # Replace the old continuous low smile line with the observed separate
    # small fabric marks. Closed, tapered shapes avoid join-overlap alpha.
    near_clip(near_surface)
    near_marks=[
        [402.1,341.0,(403.3,340.7,404.9,340.8,405.8,341.0),
         (404.9,341.8,403.0,341.8,402.1,341.0),'Z'],
        [408.0,340.7,(409.0,340.3,410.2,340.2,411.0,340.0),
         (410.5,341.1,408.9,341.4,408.0,340.7),'Z'],
        [413.1,339.4,(414.1,339.0,415.1,338.5,415.8,338.3),
         (415.5,339.6,414.0,340.3,413.1,339.4),'Z']]
    for q in near_marks:
        path(_deform(q,lambda x,y:(x+cuff_dx*.35,y)),'1b1e2bb8',None,0)
    p.c.restore()'''
assert s.count(old)==1;s=s.replace(old,new)
ast.parse(s)
if dst.exists():assert dst.read_text()==s,'Frozen I differs; use a new revision.'
else:dst.write_text(s)
print(hashlib.sha256(dst.read_bytes()).hexdigest())
