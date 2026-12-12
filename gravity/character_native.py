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


# Source8098–8117 screen-y residuals after removing the R07 smooth endpoint
# trend. Channels: head, near shoulder, near fist, far arm, garment hem.
# The fist responds separately; feet/legs must not receive a whole-body shake.
_LATE_LOAD_KEYS=(
    (8098,0,0,0,0,0),
    (8099,5.25,4.5,-1.5,4.5,5),
    (8100,5.5,5,-1,5,4.5),
    (8101,4.25,3.5,-1,3,2.5),
    (8102,3.25,2.5,-0.5,2.5,2.5),
    (8103,3.5,3,-1,2.5,3),
    (8104,4,3.5,-1.5,3,3),
    (8105,3.75,3.5,-1.5,3,2.5),
    (8106,1,1,-1,0.5,1),
    (8107,0.5,0,-1,-0.5,0.5),
    (8108,3.25,3,-2,2.5,2),
    (8109,3,2.5,-2,2,2),
    (8110,1.25,1,-1.5,0.5,1),
    (8111,1,0.5,-1.5,0.5,0.5),
    (8112,0.25,0.5,-1,0,0.5),
    (8113,0,0,-1.5,-0.5,0.5),
    (8114,-1,-1,-0.5,-1,-0.5),
    (8115,-1,-1,-0.5,-1.5,-1),
    (8116,-0.25,0,-1,-0.5,-0.5),
    (8117,0,0,0,0,0),
 )


def late_load_offsets(frame):
    """Observed load/settle beats, not a synthetic periodic shake.

    The table is source2D motion, not hidden anatomical joint measurements.
    Zero endpoints retain the reviewed R07 poses and source camera trajectory.
    """
    values=at(frame,*_LATE_LOAD_KEYS)
    return dict(zip(('head_y','near_shoulder_y','near_fist_y','far_arm_y','hem_y'),values))


def wide_layout(frame):
    """Measured screen landmarks converted to the shared chamber camera."""
    h=at(frame,(8058,526.5,181.5,57),(8074,534.75,198,56.88),(8087,537.5,211.25,56.88),
         (8098,539.5,217.5,57.5),(8117,543.5,221.75,58.12))
    load=late_load_offsets(frame)
    h=(h[0],h[1]+load['head_y'],h[2])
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
    load=late_load_offsets(frame)
    # Observed silhouette anchors: the loaded fist moves differently from the
    # descending shoulder. Hidden anatomical joint positions are not assumed.
    left=at(frame,(8058,459,228),(8074,459,238.5),(8087,461,250),
            (8098,463,255.5),(8117,465,260.5))
    hand=at(frame,(8058,396.25,278.75),(8074,396,273.25),(8087,396.75,272.25),
            (8098,398,271),(8117,397,276.5))
    right=at(frame,(8058,531,245,596,291),(8074,533,255,594,302),
             (8087,535,267,592,308.5),(8098,538,273,590,313),(8117,541,279,595,319))
    # Source load impacts couple the front/shoulders but change the near
    # elbow bend around a separately responding fist. Both far-arm endpoints
    # share their measured translation. Lower legs and feet below stay fixed.
    left=(left[0],left[1]+load['near_shoulder_y'])
    hand=(hand[0],hand[1]+load['near_fist_y'])
    right=(right[0],right[1]+load['far_arm_y'],right[2],right[3]+load['far_arm_y'])
    left=_world(frame,*left);hand=_world(frame,*hand)
    right=(*_world(frame,*right[:2]),*_world(frame,*right[2:]))
    hip_screen=at(frame,(8058,449,321),(8074,450,328.5),(8087,450,330.5),
                  (8098,450,332),(8117,451,337.5))
    hip_screen=(hip_screen[0],hip_screen[1]+load['hem_y'])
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
        body=(x+sx*t,y+sy*t+hipdy*(1-t))
        if warp_group=='junction':
            # The visible front surface and the far shoulder share a real
            # contour point. Couple their right edge to the same pose warp;
            # a height-damped torso warp separated them during the crouch.
            j=max(0,min(1,(x-510)/25))
            arm=(right[0]+(x-538)*(right[2]-right[0])/52,
                 right[1]+(y-273)*(right[3]-right[1])/40)
            return body[0]*(1-j)+arm[0]*j,body[1]*(1-j)+arm[1]*j
        return body
    def initial_upper(x,y):
        # R03's exact 8058 mapping, including camera offset, is the reference
        # for the correction. Targets below are observed SCREEN coordinates.
        if warp_group=='left':
            t=max(0,min(1,(x-406)/55))
            return x-1.75*(1-t)-4*t,y+10.75*(1-t)-24.5*t
        if warp_group=='right':
            return 531+(x-538)*65/52,248+(y-273)*46/40
        t=max(0,min(1,(329-y)/71));mix=max(0,min(1,(x-475)/55))
        body=(x+(-4*(1-mix)-9.75*mix)*t,
              y+(-24.5*(1-mix)-24.75*mix)*t-8*(1-t))
        if warp_group=='junction':
            j=max(0,min(1,(x-510)/25))
            arm=(531+(x-538)*65/52,248+(y-273)*46/40)
            return body[0]*(1-j)+arm[0]*j,body[1]*(1-j)+arm[1]*j
        return body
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

    # The far foot is observed between the trouser cuff and foreground bank.
    # Preserve its planted toe anchor (472,350); the wide dark left edge is
    # authored separately from the gray interior so the warm rim cannot
    # replace that silhouette. Hidden sole anatomy is not reconstructed.
    path([493,329,(488,329,484.5,331.5,484.0,334.7),
          (484.0,337.3,480.1,339.9,476.5,342.2),
          (474.2,344.2,472.9,347.0,472,350),
          (480,350,489,350,497.8,349.5),
          (497.8,347.0,497.1,344.4,501,337),
          (498,333,496,330,493,329),'Z'],INK,INK,2.3)
    # Source8098 dark-band inner edge: roughly x485 at y338, x481 at
    # y342, x477 at y345 and x475 at y348. The gray surface remains visibly
    # narrow beneath the cuff; the bank still performs the sole occlusion.
    path([486.3,335.6,(486.1,338.9,484.3,340.4,480.6,342.6),
          (478.2,343.8,476.0,346.2,474.9,349.1),
          (474.8,350.0),(481,350.2,490,350.1,497.0,349.6),
          (496.3,347.5,495.9,345.8,497.4,342.4),
          (493.9,339.5,490.4,336.7,486.3,335.6),'Z'],
         p.grad((486,336,489,349),['59566b','5a586e','656379']),None,0)
    # The pale interior highlight is confined to the descending middle
    # section, not a golden line running from the cuff to the floor.
    rim=[484.2,340.5,(484.0,341.8,481.7,343.5,480.0,344.2),
         (478.7,344.9,477.6,346.2,476.8,347.4)]
    line(rim,p.grad((484.2,340.5,476.8,347.4),
         [(0,'b9aaa500'),(.20,'b9aaa521'),(.52,'c5b6ab54'),
          (.78,'c6bcb45c'),(1,'bbb2b000')]),3.7)
    line(rim,p.grad((484.2,340.5,476.8,347.4),
         [(0,'bdb1ab00'),(.20,'bcb0ab55'),(.50,'c2b3a8d0'),
          (.78,'c5b9b0fa'),(1,'b9b0af00')]),1.85)
    # A separate short warm return is visible at the right arch beside the
    # dark cuff. It brightens downward and is partly buried by the bank.
    return_rim=[495.4,343.9,(494.9,345.5,495.0,347.0,496.2,348.6)]
    line(return_rim,p.grad((495.4,343.9,496.2,348.6),
         [(0,'b4a38a00'),(.42,'b9a88e3b'),(.78,'d1bfa965'),
          (1,'ddd0c75c')]),3.4)
    line(return_rim,p.grad((495.4,343.9,496.2,348.6),
         [(0,'baaa9200'),(.40,'b6a28b8c'),(.75,'d8c8b9eb'),
          (1,'e1d6cde6')]),1.9)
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

    # Observed U-shaped front below the head. Its exact anatomical label is
    # uncertain; the source outline, contact and occlusion are the evidence.
    # R06's small isolated neck oval ended too high. The source front reaches
    # y278 at 8058 and about y306 at 8098, then joins a shaded shoulder fold.
    warp_group='junction'
    path([478,261,(484,262,486,267,483,274),(480,281,481,291,486,298),
          (491,305,497,309,505,306),(519,304,532,296,538,287),
          (540,282,544,277,547,273),(543,277,538,278,535,276),
          (536,270,539,265,542,259),(523,257,500,251,488,251),
          (484,254,480,258,478,261),'Z'],
         grad((492,270,527,302),['44475e','55596f','777384'],early=(489,242,519,274)),None,warp=True,
         early=[475,233,(481,234,483,240,479,248),(477,255,478,265,484,272),
          (490,277,498,281,506,277),(514,275,522,272,526,267),
          (531,263,534,255,535,250),(532,253,524,253,521,251),
          (518,249,521,239,524,234),(511,235,491,227,484,224),
          (481,228,478,231,475,233),'Z'])
    # Only the visible U contour is inked. The upper-right surface reaches
    # the shared shoulder point without an invented closing capsule edge.
    # Start the visible ink below the sleeve; preserve the covering fill.
    line([480,266,(483,268,484,270,483,274),(480,281,481,291,486,298),
          (491,305,497,309,505,306),(519,304,532,296,538,287)],INK,2.1,True,
         early=[477,237,(480,239,481,242,479,248),(477,255,478,265,484,272),
          (490,277,498,281,506,277),(514,275,522,272,526,267)])
    # These are the two short source surface creases, not an invented muscle
    # test. The right crease passes under the descending head in the late pose.
    line([500,277,(500,281,500,285,501,287)],'3e4259',1.3,True,
         early=[491,258,(496,259,502,262,504,264)])
    line([520,270,(523,269,527,268,531,267)],'444458',1.2,True,
         early=[512,264,(517,261,521,258,525,257)])
    # The warm rim turns from below the head into the shoulder. Its source
    # path is an inward turn, not a straight segment closing a neck capsule.
    line([542,268,(540,272,540,275,544,275),(545,275,546,274,547,273)],
         'e5c895',2.1,True,
         early=[523,236,(520,241,518,247,520,250),(523,252,530,253,534,252)])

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

    # Source-visible far shoulder/arm overlap, authored as connected surfaces.
    # R06 left a narrow background gap and a fully closed oval outline.
    # The shared source surface and compact dark overlap repair that junction.
    # Preserve that observed dark overlap, without asserting a hidden joint.
    warp_group='right'
    path([543,270,(543,274,540,277,540,280),(540,284,542,287,546,288),
          (548,289,546,284,546,281),(545,277,547,274,548,272),
          (547,271,545,270,543,270),'Z'],'111020',None,warp=True,
         early=[535,254,(533,257,533,260,531,263),(529,266,530,268,536,269),
          (541,270,541,267,539,264),(537,261,536,257,535,254),
          (535,254,535,254,535,254),'Z'])
    path([541,277,(542,277,543,278,544,278),(542,278,542,280,542,281),
          (541,280,540,279,541,277),'Z'],'48465a',None,warp=True,
         early=[533,260,(534,260,535,261,536,263),(534,264,532,264,531,263),
          (531,262,532,261,533,260),'Z'])
    line([541,269,(543,269,546,269,548,269)],'d8bd94',2.0,True,
         early=[529,265,(528,269,533,270,538,269)])

    # The inner edge changes direction at the fold. Fill the native closed
    # mesh, but stroke only the source-visible outer/lower edge; a complete
    # capsule stroke invents a border through the neck/shoulder contact.
    far_outline=[547,273,(553,272,557,276,562,279),(571,285,580,294,586,301),
          (590,305,590,310,585,313),(576,314,563,308,554,303),
          (548,300,546,294,545,290)]
    far_early=[535,250,(539,245,547,243,556,247),(567,252,580,262,590,269),
          (597,275,599,283,592,287),(583,291,568,289,555,285),
          (547,283,541,279,540,273)]
    path(far_outline+[(548,290,547,285,546,281),(545,278,546,275,547,273),'Z'],
         grad((546,282,582,297),['817f91','b6acb6','c0b0b9'],early=(539,264,580,266)),None,warp=True,
         early=far_early+[(541,270,540,269,538,267),(540,262,536,256,535,250),'Z'])
    path([546,282,(553,282,565,286,577,293),(583,297,588,302,587,307),
          (588,312,579,311,569,307),(557,303,550,297,546,290)],
         grad((546,286,585,305),['817d90','9c93a4','b4a9b5'],early=(539,270,590,282)),None,warp=True,
         early=[539,267,(548,268,562,263,577,265),(586,271,593,277,592,281),
          (589,288,577,289,565,286),(551,284,544,280,541,274)])
    line(far_outline,INK,2.4,True,early=far_early)
    line([551,273,(556,274,562,279,568,284),(581,298)],'f0d0a0',2.6,True,
         early=[538,248,(546,244,556,247,563,252),(584,268)])
    line([547,278,(553,280,561,282,569,285)],'302b3d',1.7,True,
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
