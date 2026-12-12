"""Authored reference-specific crouch contours, evaluated as native meshes.

The first shot is source frames 8058–8117. Coordinates are observed in the
960-wide reference view. Closed silhouettes are authored per visible limb;
there is no generic tube around a sharply bent skeleton and no image input.
"""
from math import sin, cos, pi
from tools2 import tx, ease, at
from head_native import draw_head

INK='090817'


def wide_camera(frame):
    # Window/panel landmarks show a small downward drift and final push-in.
    # Separating this from anatomical movement keeps the feet planted.
    cx,cy,width=at(frame,(8058,480,273,960),(8074,480,272,960),
        (8087,480,271.5,960),(8098,480,270,960),(8117,476.5,265,941))
    return cx,cy,width,0,0


def _world(frame,x,y):
    cx,cy,width,*_=wide_camera(frame);scale=960/width
    return cx+(x-480)/scale,cy+(y-270)/scale


def wide_layout(frame):
    """Measured screen landmarks converted to the shared chamber camera."""
    h=at(frame,(8058,526.5,181.5,57),(8074,534.75,198,56.88),(8087,537.5,211.25,56.88),
         (8098,539.5,217.5,57.5),(8117,543.5,221.75,58.12))
    camera=wide_camera(frame)
    h=(*_world(frame,*h[:2]),h[2]*camera[2]/960)
    return camera,{'Skull':h,'Hip':(449,313,1),
        'KneeL':(399,288,1),'KneeR':(531,294,1),
        'FootL':(409,349,1),'FootR':(482,349,1)}


def _deform(q, fn):
    result=list(fn(q[0],q[1]))
    for part in q[2:]:
        if isinstance(part,str):result.append(part)
        else:
            values=[]
            for i in range(0,len(part),2):values.extend(fn(part[i],part[i+1]))
            result.append(tuple(values))
    return result


def _keyshape_delta(current, initial, target, weight):
    """Add an authored first-pose contour correction, without moving anchors.

    Each cubic keeps its own control points. The correction becomes exactly
    zero at the established 8098 pose; it is not a straight limb/skeleton warp.
    """
    if not (len(current)==len(initial)==len(target)):
        raise ValueError('Body key contours must have the same cubic topology')
    result=[]
    for now,before,want in zip(current,initial,target):
        if isinstance(now,str):
            if now!=before or now!=want:raise ValueError('Body key contour command mismatch')
            result.append(now)
        elif isinstance(now,(tuple,list)):
            if not (len(now)==len(before)==len(want)):
                raise ValueError('Body key contour control point mismatch')
            result.append(tuple(n+weight*(b-a) for n,a,b in zip(now,before,want)))
        else:result.append(now+weight*(want-before))
    return result


def draw_character(p,frame,controls):
    if not 8058<=frame<=8117:
        raise ValueError('This repaired crouch drawing is scoped to source 8058–8117')
    hx,hy,r=controls['Skull'];dx=hx-539.5;dy=hy-217.5
    # Observed silhouette anchors: the loaded fist moves differently from the
    # descending shoulder. Hidden anatomical joint positions are not assumed.
    left=at(frame,(8058,459,228),(8074,459,238.5),(8087,461,250),
            (8098,463,255.5),(8117,465,260.5))
    hand=at(frame,(8058,396.25,278.75),(8074,396,273.25),(8087,396.75,272.25),
            (8098,398,271),(8117,397,276.5))
    right=at(frame,(8058,531,245,596,291),(8074,533,255,594,302),
             (8087,535,267,592,308.5),(8098,538,273,590,313),(8117,541,279,595,319))
    left=_world(frame,*left);hand=_world(frame,*hand)
    right=(*_world(frame,*right[:2]),*_world(frame,*right[2:]))
    hip_screen=at(frame,(8058,449,321),(8074,450,328.5),(8087,450,330.5),
                  (8098,450,332),(8117,451,337.5))
    hipdy=_world(frame,*hip_screen)[1]-332
    # The first frame has a visibly bent elbow and a broad loose shirt front.
    # Keep the already established late pose instead of straightening the
    # early arm by interpolating only hand and shoulder translations.
    early_weight=at(frame,(8058,1),(8074,.6),(8087,.18),(8098,0),(8117,0))[0]
    warp_group='torso'
    def upper(x,y):
        if warp_group=='left':
            t=max(0,min(1,(x-406)/55))
            return (x+(hand[0]-398)*(1-t)+(left[0]-463)*t,
                    y+(hand[1]-271)*(1-t)+(left[1]-255.5)*t)
        if warp_group=='right':
            return (right[0]+(x-538)*(right[2]-right[0])/52,
                    right[1]+(y-273)*(right[3]-right[1])/40)
        t=max(0,min(1,(329-y)/71));mix=max(0,min(1,(x-475)/55))
        sx=(left[0]-463)*(1-mix)+dx*.75*mix
        sy=(left[1]-255.5)*(1-mix)+dy*.75*mix
        return x+sx*t,y+sy*t+hipdy*(1-t)
    def initial_upper(x,y):
        # R03's exact 8058 mapping, including camera offset, is the reference
        # for the correction. Targets below are observed SCREEN coordinates.
        if warp_group=='left':
            t=max(0,min(1,(x-406)/55))
            return x-1.75*(1-t)-4*t,y+10.75*(1-t)-24.5*t
        if warp_group=='right':
            return 531+(x-538)*65/52,248+(y-273)*46/40
        t=max(0,min(1,(329-y)/71));mix=max(0,min(1,(x-475)/55))
        return x+(-4*(1-mix)-9.75*mix)*t,y+(-24.5*(1-mix)-24.75*mix)*t-8*(1-t)
    def grad(xy,cols,early=None):
        a=(*upper(*xy[:2]),*upper(*xy[2:]))
        if early is not None and early_weight>0:
            b=(*initial_upper(*xy[:2]),*initial_upper(*xy[2:]))
            target=(*_world(8058,*early[:2]),*_world(8058,*early[2:]))
            a=_keyshape_delta(a,b,target,early_weight)
        return p.grad(a,cols)
    def path(q,fill=None,stroke=INK,width=2.2,warp=False,early=None):
        current=_deform(q,upper) if warp else q
        if early is not None and early_weight>0:
            before=_deform(q,initial_upper) if warp else q
            target=_deform(early,lambda x,y:_world(8058,x,y))
            current=_keyshape_delta(current,before,target,early_weight)
        p.path(current,fill,stroke,width)
    def line(q,col,w=1.2,warp=False,early=None):
        path(q,None,col,w,warp,early)

    # Feet are partly embedded in the depressed floor in this exact source
    # shot. The visible ankle is concave below the cuff, not a straight pale
    # triangular shoe. Preserve the same floor endpoints; narrow the neck of
    # the contour and put the source's warm light only on its inner edge.
    path([493,329,(488,329,485,332,486,335),(486,338,480,340,477,342),
          (474,344,473,347,472,350),(480,350,489,350,496,347),
          (498,344,499,340,501,337),(498,333,496,330,493,329),'Z'],
         p.grad((486,335,491,349),['8a8292','5d5b6f','48475e']),INK,2.3)
    line([486,334,(487,338,480,340,477,342),(475,344,474,346,474,348)],'d5bd91',2.1)
    path([420,338,(418.5,342,418.5,347,419,350),(423,351,427,351,428,349),
          (424,347,423,343,423,338),'Z'],'676274',INK,1.9)
    line([420,339,(420,344,422,347,425,349)],'cbb38e',1.5)

    # Rear/right trouser leg. The inner knee is an occluded boundary, not an
    # outlined self-crossing tube. This fixes the R01 black triangular spur.
    path([488,305,(504,296,522,289,539,291),(544,293,544,297,540,304),
          (531,320,522,335,512,345),(509,347,506,345,503,343),
          (494,336,490,332,486,329),(489,318,492,313,488,305),'Z'],
         p.grad((517,294,505,345),['3d3b4b','34323f','23232f']),INK,2.5)
    path([529,302,(521,318,513,329,503,339),(510,346),(519,335,532,314,539,299)],
         '474451',None)
    line([508,341,(515,333)],'171822',1.2)

    # Near/left trouser leg with cloth taper, cuff stitching and the very thin
    # gold light on its inner contact edge.
    path([389,275,(386,279,388,299,390,312),(391,328,393,341,396,346),
          (400,349,410,351,416,347),(420,344,421,335,420,326),
          (418,309,417,297,413,283),(406,276,396,273,389,275),'Z'],
         p.grad((389,285,418,326),['4a4857','393743','2c2c39']),INK,2.8)
    path([390,287,(390,309,394,337,398,343),(401,346,409,347,414,344),
          (409,345,402,339,401,328),(398,311,399,299,401,291)],'292a38',None)
    line([418,315,(420,333,420,341,416,346)],'e4c298',2)
    line([399,342,(405,344),(412,343)],'171822',1.05)

    # One broad folded shirt front bridges the visible legs. A separately
    # outlined pelvis band is not present in the source; it created the R04
    # bag-like seam. Keep both trouser contours/contact positions above intact.
    warp_group='torso'
    path([477,264,(484,270,494,286,510,294),(523,295,536,290,542,289),
          (542,296,536,301,527,305),(505,313,482,321,462,329),
          (450,334,439,334,428,326),(419,319,414,310,412,299),
          (417,281,450,270,477,264),'Z'],
         grad((468,272,457,330),['646173','42465e','2d3446'],early=(469,242,454,321)),INK,2.5,True,
         early=[475,238,(478,254,486,274,505,276),(517,275,529,269,537,268),
          (543,272,541,278,532,284),(508,294,484,305,464,315),
          (456,321,449,323,441,321),(428,319,419,313,416,305),
          (408,291,432,267,475,238),'Z'])
    path([425,286,(418,294,418,310,425,321),(432,327,440,330,449,329),
          (434,326,429,317,429,306),(424,298,422,291,425,286)],'292d43',None,warp=True,
         early=[430,268,(421,275,416,289,418,301),(421,311,435,316,446,319),
          (430,315,426,309,425,299),(422,288,426,276,430,268)])
    line([474,308,(481,308,490,304,497,301)],'313548',1.2,True,
         early=[474,287,(480,285,484,284,488,283)])

    # Neck and collar opening: most of the right part is hidden by the head.
    path([497,252,(493,262,489,269,485,279),(489,289,503,296,518,289),
          (526,285,532,280,533,274),(518,270,512,261,510,251),'Z'],
         grad((504,257,508,290),['7c7b8b','40425b','363952']),INK,2.1,True)
    path([495,267,(493,276,496,282,506,285),(514,286,520,282,524,280),
          (519,290,501,296,489,284)],'3d435b',None,warp=True)

    # Loose U-shaped cloth below the loaded sleeve, observed in both exact
    # source poses. Draw before the arm/cuff so its upper part is occluded.
    warp_group='left'
    path([471,264,(478,268,480,271,478,277),(476,286,473,291,466,292),
          (459,293,453,287,454,282),(459,279,462,272,464,266),
          (467,266,469,265,471,264),'Z'],
         grad((465,266,465,292),['86818c','777584','686c80'],early=(467,240,464,265)),INK,2.0,True,
         early=[468,239,(474,240,477,243,474,250),(472,261,470,265,464,265),
          (458,266,454,263,454,257),(458,254,461,246,462,240),
          (465,241,466,240,468,239),'Z'])

    # Far arm is folded back toward the chest. It is one clean silhouette
    # with anatomical elbow and forearm shadow. The source has an exposed
    # organic shoulder/forearm fold here, not a rectangular sleeve panel.
    # Its early shoulder bulge and rounded elbow are authored together with
    # the seam: a bbox-only warp put that source seam outside the R05 skin.
    warp_group='right'
    path([541,276,(545,271,551,275,557,278),(565,283,575,293,584,300),
          (590,305,591,311,585,313),(578,316,564,311,555,307),
          (547,304,542,300,540,295),(536,289,538,281,541,276),'Z'],
         grad((552,279,562,311),['c4b2aa','9c8e99','6e657b'],early=(549,248,564,289)),INK,2.4,True,
         early=[535,250,(539,245,547,243,556,247),(567,252,580,262,590,269),
          (597,275,599,283,592,287),(583,291,568,289,558,286),
          (546,283,536,277,533,269),(530,261,532,253,535,250),'Z'])
    path([541,288,(550,296,564,304,577,307),(582,309,586,309,588,307),
          (588,313,580,314,572,311),(558,308,548,302,541,297)],'7c7083',None,warp=True,
         early=[537,267,(548,274,561,279,579,281),(586,282,592,281,595,279),
          (596,287,584,289,573,287),(557,285,543,279,536,272)])
    line([544,275,(550,273,559,280,565,285),(581,299)],'f0d0a0',2.6,True,
         early=[538,248,(546,244,556,247,563,252),(584,268)])
    line([541,285,(550,283,559,285,567,289)],'302b3d',1.7,True,
         early=[539,266,(552,264,566,263,576,265)])
    line([551,291,(557,297,568,302,580,303)],'746f83',1.4,True,
         early=[553,278,(561,282,575,282,582,278)])

    # Loaded near hand / forearm, with explicit knuckle and finger lines.
    warp_group='left'
    path([388,262,(391,258,393,257,396,258),(400,258,401,263,404,267),
          (412,270,425,262,436,259),(441,257,446,257,449,260),
          (454,266,454,274,450,278),(439,282,425,286,411,288),
          (404,290,400,286,399,283),(393,283,389,278,387,272),
          (386,268,386,265,388,262),'Z'],
         grad((412,260,423,288),['d5c2ae','b9acaf','958d9f'],early=(423,242,413,276)),INK,2.3,True,
         early=[386.25,269.75,(389.25,265.75,391.25,264.75,394.25,265.75),
          (398.25,265.75,399.25,270.75,402.25,274.75),
          (399,268,399.5,252,407,247),(418,242,432,236,443,234.5),
          (448,238,451,248,447,254),(437,256,427,257,420,260),
          (416,268,408,286,397.25,290.75),
          (391.25,290.75,387.25,285.75,385.25,279.75),
          (384.25,275.75,384.25,272.75,386.25,269.75),'Z'])
    path([399,276,(411,282,427,276,445,273),(449,271,452,270,452,270),
          (452,279,429,284,411,288),(404,289,401,284,399,281)],'9d94a6',None,warp=True,
         early=[397.25,283.75,(410,276,410,264,421,260),(433,255,445,253,447,253),
          (445,257,425,260,418,270),(410,282,403,287,397.25,288.75)])
    line([388,262,(393,257,396,258,400,263),(405,268,411,268,418,266),
          (437,259),(444,259)],'edd0a0',2.6,True,
         early=[386.25,269.75,(391.25,264.75,394.25,265.75,398.25,270.75),
          (401,271,397.5,257,406,247),(438,235.5),(443,234.5)])
    line([392,262,(395,264,396,269,399,272),(397,276),(393,272),(390,266)],'3e374a',1.2,True)
    line([397,261,(400,263,402,268,403,271),(400,273)],'3e374a',1.1,True)
    line([387,266,(390,271,391,277,395,279),(398,277)],'3e374a',1.15,True)
    line([400,273,(403,272,407,273,407,276),(403,280)],'51485c',1.1,True)

    # Near short sleeve, deliberately layered over the arm at its correct seam.
    path([440,257,(448,258,450,254,457,255),(463,256,469,255,475,261),
          (474,268,473,275,467,279),(459,281,450,283,444,282),
          (446,276,445,264,440,257),'Z'],
         grad((448,256,467,279),['8a8388','706d78','565a6e'],early=(447,231,462,254)),INK,2.2,True,
         early=[439,232,(448,231,451,230,458,228),(464,228,467,234,471,233),
          (471,238,472,245,465,249),(459,252,452,254,448,254),
          (450,246,447,237,439,232),'Z'])
    line([443,257,(449,258,452,254,457,255),(469,257)],'f2d3a1',2.5,True,
         early=[442,232.5,(448,231.5,452,229,458,228.5),(469,233)])
    line([442,259,(447,266,447,277,445,280)],'3f3a4d',1.5,True,
         early=[441,234,(448,238,450,248,447,253)])

    draw_head(p,hx,hy,r,source_frame=frame)
