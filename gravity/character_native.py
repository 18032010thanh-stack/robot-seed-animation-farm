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
        if warp_group=='seat':
            return x,y+min(0,hipdy)*early_weight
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
        if warp_group=='seat':return x,y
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
    def pose_color(late,early):
        if early_weight<=0:return late
        return ''.join(f'{round(int(late[i:i+2],16)*(1-early_weight)+int(early[i:i+2],16)*early_weight):02x}'
                       for i in (0,2,4))

    # Feet are partly embedded in the depressed floor in this exact source
    # shot. Only the exposed heel/ankle contours are visible.
    path([493,329,(487,334,482,339,480,341),(475,342,474,346,472,350),
          (484,351,492,351,496,347),(503,340,507,336,506,332),'Z'],
         p.grad((480,332,499,351),['b9a798','8e8192','565166']),INK,2.3)
    line([493,331,(485,338,477,340,476,347)],'dbbd91',2.6)
    path([418,337,(416,344,418,347,419,350),(423,351,427,351,428,349),
          (424,347,423,342,423,338),'Z'],'9b9298',INK,2.1)
    line([419,338,(419,345,422,349,426,349)],'d7bd92',2)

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

    # Bent pelvis/seat bridges the two separately authored legs.
    # Only this covered cloth mass follows the measured early hip lift. Feet
    # and both lower-leg contours above remain exactly as in the R03 baseline.
    warp_group='seat'
    path([401,285,(413,284,425,293,438,301),(458,302,479,296,500,291),
          (517,285,528,284,535,289),(533,299,525,305,510,310),
          (491,314,475,320,460,325),(448,329,437,330,425,324),
          (413,319,409,311,405,300),(403,294,400,290,401,285),'Z'],
         grad((435,290,466,325),['444251','383746','272938']),INK,2.5,True)
    path([410,302,(425,320,439,323,453,322),(470,318,497,308,516,305),
          (501,314,475,323,460,327),(441,333,423,326,417,317)],'222332',None,warp=True)
    line([413,301,(417,312,421,314,426,316)],'191b2a',1.5,True)

    # Torso and near collar are tilted into the crouch. Fold contours end
    # within the garment rather than continuing across occluded limbs.
    warp_group='torso'
    path([480,258,(490,261,503,266,513,268),(526,269,535,273,544,278),
          (547,284,543,290,535,295),(523,303,504,312,486,315),
          (473,318,461,317,450,311),(454,304,463,296,470,284),
          (474,274,476,263,480,258),'Z'],
         grad((488,263,483,311),['646173','42465e','2d3446'],early=(469,242,454,321)),INK,2.5,True,
         early=[475,238,(478,254,486,274,505,276),(517,275,529,269,537,268),
          (543,272,541,278,532,284),(508,294,484,305,464,315),
          (456,321,449,323,441,321),(428,319,419,313,416,305),
          (408,291,432,267,475,238),'Z'])
    path([482,266,(480,277,477,287,469,295),(466,302,458,309,455,311),
          (468,310,478,300,485,287),(489,277,490,270,482,266)],'292d43',None,warp=True,
         early=[430,268,(421,275,416,289,418,301),(421,311,435,316,446,319),
          (430,315,426,309,425,299),(422,288,426,276,430,268)])
    line([476,261,(482,265),(477,279),(471,289)],'151526',2.3,True,
         early=[471,240,(477,244),(473,253),(471,262)])
    line([483,304,(491,307,504,302,513,299)],pose_color('8b8290','3d4051'),1.6,True,
         early=[477,284,(483,286,486,283,491,282)])

    # Neck and collar opening: most of the right part is hidden by the head.
    path([497,252,(493,262,489,269,485,279),(489,289,503,296,518,289),
          (526,285,532,280,533,274),(518,270,512,261,510,251),'Z'],
         grad((504,257,508,290),['7c7b8b','40425b','363952']),INK,2.1,True)
    path([495,267,(493,276,496,282,506,285),(514,286,520,282,524,280),
          (519,290,501,296,489,284)],'3d435b',None,warp=True)

    # Far arm is folded back toward the chest. It is one clean silhouette
    # with anatomical elbow and forearm shadow. The source has an exposed
    # organic shoulder/forearm fold here, not a rectangular sleeve panel.
    warp_group='right'
    path([531,276,(540,273,550,276,559,282),(568,288,576,294,582,299),
          (589,306,590,311,584,314),(580,317,571,314,564,312),
          (551,308,538,302,526,296),(521,293,523,284,531,276),'Z'],
         grad((553,279,563,311),['c4b2aa','9c8e99','6e657b']),INK,2.4,True)
    path([533,285,(543,293,555,301,570,305),(576,307,581,308,585,308),
          (585,314,578,314,570,311),(551,306,540,301,529,295)],'7c7083',None,warp=True)
    line([539,280,(550,278,560,285,567,289),(579,300)],'f0d0a0',2.6,True)
    line([548,291,(555,298,564,301,568,302)],'746f83',1.4,True)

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
