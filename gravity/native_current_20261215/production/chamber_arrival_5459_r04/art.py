"""Source-scoped native figures for the elevator/corridor arrival, F5368..5550.

Front, side and rear silhouettes are separate manually authored views. The
new worried woman is a different person; no unrelated portrait is substituted.
R02 uses shared rounded joints, fixed collar attachments and analytical gait.
"""
import math
from native import mix,path_points
from support import Draw,keyed,clamp
from common import subdraw,star
import controls as R

INK='171322';PURPLE='7546B9';SKIN='E4D0D5'

def line(d,path,color=INK,w=1):
    d.line(path,color,w)

def head_and_neck(d,view):
    drop,offset,sx,sy=R.neck_affine(view)
    head=subdraw(d,0,drop)
    neck=subdraw(head,0,offset);neck.sx*=sx;neck.sy*=sy
    return head,neck


def walking_legs(d,f,view):
    if view == 'rear':
        return rear_walking_legs(d,f)
    # One continuous thigh/knee/calf contour per leg, drawn behind the bodice.
    poses=[R.leg_pose(view,f,side) for side in [-1,1]]
    for pose in sorted(poses,key=lambda q:q['foot'][1]):
        hx,hy=pose['hip'];kx,ky=pose['knee'];ax,ay=pose['ankle'];fx,fy=pose['foot']
        cx,cy=(kx+ax)/2,(ky+ay)/2
        shape=(f'M{hx-20} {hy} Q{hx-24} 366 {kx-14} {ky} '
               f'Q{kx-14} {ky+38} {cx-12} {cy} L{ax-9} {ay} '
               f'L{ax+9} {ay} Q{cx+13} {cy} {kx+14} {ky} '
               f'Q{hx+24} 366 {hx+20} {hy} Z')
        d.path(shape,'20172E',INK,1.8)
        line(d,[(hx+11,342),(kx+8,ky),(cx+6,cy),(ax+4,ay)],'604083',3.8)
        toe=23 if view=='profile' else 15
        boot=(f'M{ax-10} {ay-3} L{ax+9} {ay-3} '
              f'Q{ax+10} {fy-13} {ax+toe} {fy-6} '
              f'Q{ax+toe+1} {fy-1} {ax+toe-5} {fy} '
              f'L{ax-10} {fy} Q{ax-14} {fy-4} {ax-10} {ay-3} Z')
        d.path(boot,'1B1628',INK,1.3)
        line(d,[(ax-5,fy-6),(ax+min(toe-4,12),fy-5)],'66527A',1.0)


def rear_walking_legs(d,f):
    """R04 rear legs use the same garment widths and fixed-length joints.

    Foreground order follows the ground contact depth, so a narrow passing
    step may cross in projection without turning into intersecting rods.
    """
    poses=[R.leg_pose('rear',f,side) for side in [-1,1]]
    for pose in sorted(poses,key=lambda q:q['depth_order']):
        hx,hy=pose['hip'];kx,ky=pose['knee'];ax,ay=pose['ankle']
        cx,cy=(kx+ax)/2,(ky+ay)/2
        shape=(f'M{hx-20} {hy} Q{hx-24} {hy+56} {kx-14} {ky} '
               f'Q{kx-14} {ky+38} {cx-12} {cy} L{ax-9} {ay} '
               f'L{ax+9} {ay} Q{cx+13} {cy} {kx+14} {ky} '
               f'Q{hx+24} {hy+56} {hx+20} {hy} Z')
        d.path(shape,'20172E',INK,1.8)
        line(d,[(hx+11,hy+32),(kx+8,ky),(cx+6,cy),(ax+4,ay)],'604083',3.8)
        def p(x,y):
            xx,yy=R.rear_boot_point(pose,(x,y))
            return f'{xx} {yy}'
        boot=(f'M{p(-10,-21)} L{p(9,-21)} '
              f'Q{p(10,-13)} {p(15,-6)} '
              f'Q{p(16,-1)} {p(15,0)} '
              f'L{p(-10,0)} Q{p(-14,-4)} {p(-10,-21)} Z')
        d.path(boot,'1B1628',INK,1.3)
        line(d,[R.rear_boot_point(pose,(-5,-6)),R.rear_boot_point(pose,(11,-5))],'66527A',1.0)


def front_head(d,f):
    d,n=head_and_neck(d,'front')
    # Full, squared bob silhouette with individual front fringe lobes.
    d.path('M-43 29 Q-55 20 -54 -3 Q-53 -34 -36 -45 Q-30 -58 -19 -54 Q-10 -59 -3 -52 Q8 -58 20 -51 Q32 -55 43 -40 Q54 -28 53 -4 L49 22 Q45 48 35 45 L24 37 L-32 35 Z','100F1B',INK,2.1)
    n.path('M-22 30 L19 31 L19 78 L-20 81 L-26 58 Z','59425F',INK,1.5)
    n.path('M-18 39 L-14 64 L-5 76 L13 76 L15 49 Q2 54 -18 39 Z','2B2038',None)
    line(n,'M-13 59 L-10 76 M13 57 L11 76','8C718F',1.1)
    d.path('M-31 -21 Q-9 -34 17 -24 L31 -15 L27 20 Q22 40 5 47 L-6 46 Q-24 38 -29 23 Z',SKIN,INK,1.6)
    shade=clamp((f-5399)/8) if f>=5395 else .3
    d.path([(-31,-21),(-15,-23),(-3,-12),(-9,-4),(-3,4),(-13,10),(-12,27),(-3,34),(7,42),(6,45),(-6,46),(-25,35),(-29,23)],mix('B99FB6','6B526E',shade),None)
    d.path('M-25 -18 Q-6 -21 19 -16 L25 -13 L21 -9 Q8 -13 -3 -9 L-15 -13 Z','C0ACBF',None)
    # Eyelids, small irises and lashes retain the narrow downward gaze.
    blink=keyed(f,[(5368,1),(5395,1),(5403,1),(5405,.25),(5407,.35),(5410,.85),(5415,1),(5424,.7),(5550,.7)])
    for x,y,ang in [(-14,6,.17),(13,8,-.10)]:
        e=subdraw(d,x,y,1,ang)
        e.path([(-10,-3),(-4,-1),(4,0),(10,-2),(6,2.2*blink),(0,3.5*blink),(-7,1.5*blink)],'221C2E',None)
        if blink>.3:
            e.path([(-6,0),(0,1),(5,.4),(2,2.2*blink),(-1,2.4*blink)],'D9C8CF',None)
            e.ellipse(0,1.4,1.5,max(.6,blink*1.2),'231E2B',None,n=18)
        line(e,'M-10 -3 L-12 -5 M10 -2 L12 -4','17131F',.8)
    line(d,'M-23 -4 Q-15 -8 -5 -3 M6 -3 Q15 -6 23 -2','3D2A40',1.8)
    d.path('M-2 1 L-6 22 L0 26 L5 23 L0 22 L2 5 Z','9C7F97',None)
    line(d,'M-6 22 L-1 25 L4 23','49344D',1.0)
    d.path('M-7 33 Q0 30 8 33 Q2 38 -5 35 Z','9F718C',None)
    line(d,'M-7 33 Q0 35 8 33','473047',.8)
    line(d,'M-4 38 Q0 40 4 38','C3A7B9',.9)
    # Sculpted dark fringe and separate side planes sit in front of the face.
    d.path('M-40 -24 Q-31 -46 -14 -47 Q7 -51 27 -39 Q41 -29 42 -11 L33 -11 L28 -13 Q16 -10 9 -13 Q0 -10 -9 -14 Q-18 -11 -27 -17 L-35 -13 L-37 18 L-33 34 Q-42 43 -47 31 L-48 8 Z','171321',INK,1.4)
    d.path('M-37 -27 Q-40 -10 -41 7 L-38 29 L-42 34 L-47 20 L-47 2 Q-45 -22 -37 -27 Z','2A2039',None)
    for x,yy in [(-27,-17),(-18,-15),(-9,-14),(0,-13),(9,-13),(18,-13),(27,-14)]:
        d.path([(x-4,yy-5),(x+4,yy-5),(x+5,yy),(x,yy+2),(x-5,yy)],'504077',None)
        line(d,[(x-2,-40),(x+1,yy-5)],'0D0D18',.8)
    d.path('M31 -30 L41 -20 L44 -2 L42 25 L36 36 L31 33 L35 5 Z','292039',None)
    line(d,'M-42 -16 Q-47 6 -42 24 M39 -22 Q47 2 39 25','3B2C4F',1.0)

def bent_arm(d,shoulder,elbow,wrist,raised=False,front=True):
    # Skin upper arm joins a long tapered purple glove at the elbow.
    sx,sy=shoulder;ex,ey=elbow;wx,wy=wrist
    dx,dy=ex-sx,ey-sy;le=math.hypot(dx,dy);nx,ny=-dy/le,dx/le
    d.path(R.rounded_limb(shoulder,elbow,13.0,9.4),SKIN,INK,1.6)
    d.path([(sx-nx*8,sy-ny*8),(ex-nx*7,ey-ny*7),(ex-nx*3,ey-ny*3),(sx-nx*3,sy-ny*3)],'BCA5BD',None)
    dx,dy=wx-ex,wy-ey;le=math.hypot(dx,dy);ax,ay=-dy/le,dx/le
    d.path(R.rounded_limb(elbow,wrist,9.7,10.0),PURPLE,INK,1.7)
    d.path([(ex-ax*9,ey-ay*9),(wx-ax*10,wy-ay*10),(wx-ax*3,wy-ay*3),(ex-ax*3,ey-ay*3)],'271A45',None)
    line(d,[(ex+ax*7,ey+ay*7),(wx+ax*8,wy+ay*8)],'B48BDD',1.0)
    h=subdraw(d,wx,wy,1,math.atan2(dy,dx)-math.pi/2)
    if raised:
        h.path('M-10 0 L-12 13 L-10 21 Q-6 25 -3 21 Q0 27 4 23 Q9 26 12 21 L13 7 L10 -3 Z','9A78C8',INK,1.2)
        line(h,'M-7 8 L-7 18 M-1 6 L-1 21 M5 5 L5 21 M10 7 L10 18','594175',.9)
    else:
        h.path('M-9 -2 L-11 9 L-8 20 L-4 21 L-3 17 L0 23 L4 22 L5 17 L9 18 L12 13 L9 -2 Z','815AB5',INK,1.1)
        line(h,'M-5 8 L-4 17 M1 8 L2 17 M7 7 L7 14','3E2B5C',.8)

def front_body(d,f,wide=False):
    phase=(f-5375)*.21;stride=math.sin(phase)*11 if wide else 0
    # Rear leg and slim dark boots remain anatomically continuous with the hips.
    for side in [-1,1]:
        p=subdraw(d,side*12,0,1)
        bend=stride*side;knee=(side*14+bend,478);ankle=(side*8-bend*.5,618)
        p.path([(-24+side*15,307),(23+side*14,310),(28+side*14,353),(knee[0]+14,knee[1]),(ankle[0]+9,ankle[1]),(ankle[0]-10,ankle[1]+4),(knee[0]-12,knee[1]),(-25+side*14,365)],'20172E',INK,2)
        p.path([(side*15+5,333),(side*15+16,353),(knee[0]+9,knee[1]),(ankle[0]+6,ankle[1]-6),(ankle[0]+2,ankle[1]-5),(knee[0]+3,knee[1]),(side*15-1,357)],'513479',None)
        p.path([(ankle[0]-10,608),(ankle[0]+9,609),(ankle[0]+11,621),(ankle[0]+20,632),(ankle[0]+16,639),(ankle[0]-9,638),(ankle[0]-14,631)],'1C1728',INK,1.5)
        line(p,[(ankle[0]-4,631),(ankle[0]+10,632)],'66527A',1.0)
    # Narrow-waisted, paneled bodice; the cape-like high collar is a garment.
    d.path('M-27 74 L21 74 L36 110 L53 127 Q77 170 58 211 Q43 236 40 265 L58 302 Q71 337 47 361 Q25 378 3 364 L-25 368 Q-61 352 -58 321 L-40 278 Q-34 250 -45 222 Q-67 174 -54 134 L-37 111 Z','292238',INK,2.1)
    d.path('M-51 158 Q-33 196 -26 228 L-16 271 L-24 295 Q-39 315 -36 342 L-24 364 Q-58 355 -58 330 L-42 282 L-38 254 L-48 217 Z','181324',None)
    d.path('M48 151 Q63 185 50 217 L40 257 L45 283 L57 310 L55 335 L40 348 L20 351 L33 323 L34 299 L26 273 L31 236 Z','6A3FA6',None)
    d.path('M-35 276 L-23 302 L-36 337 L-35 350 L-17 363 L-30 365 Q-58 354 -56 332 Z','754BB6',None)
    d.path('M-43 207 Q5 222 50 209 L37 245 L28 269 L-14 271 L-28 244 Z','100E1C',None)
    line(d,'M-22 240 L-10 270 L-8 316 M24 245 L19 271 L22 308','4B365F',.9)
    d.path('M-24 73 Q-2 68 21 73 L29 123 Q5 135 -20 125 Z','7748B9',INK,1.3)
    d.path('M-24 73 L-18 75 L-21 116 L-16 125 L-24 123 L-30 110 Z','20182F',None)
    line(d,'M-21 75 Q-4 77 18 73','B38AD8',1)
    d.ellipse(7,101,4.8,4.3,'E1DBE8',None,n=30);line(d,'M3 101 L10 102','9C8BB5',.7)
    # Shoulder skin is uncovered. The left glove follows observed rise and fall.
    if wide:wrist=(-62+math.sin(phase)*12,333);elbow=(-79,226);raised=False
    else:
        amount=keyed(f,[(5395,0),(5398,.1),(5402,1),(5420,1),(5422,.75),(5424,.10)])
        wrist=(-79+23*amount,345-263*amount);elbow=(-83-14*amount,226);raised=amount>.7
    bent_arm(d,(-57,129),elbow,wrist,raised)
    bent_arm(d,(59,132),(76,226),(91-math.sin(phase)*6,348),False)
    return wrist

def orbs(d,f,wrist,scale=1):
    phase=(f-5370)*.11
    for i,(dx,dy,rad) in enumerate([(-22,18,7.1),(1,27,6.1),(31,42,7.5)]):
        x=wrist[0]+dx+5*math.sin(phase+i*2);y=wrist[1]+dy+4*math.cos(phase+i*2)
        d.ellipse(x,y,rad,rad,'F7F7FA','CDC6E8',.9,n=40);star(d,x,y,rad*.7,4,(3.0,2.6,4.8,1),.2)
    star(d,wrist[0]-8,wrist[1]-22,4,4,(3.0,2.6,4.8,1),.1)

def front(d,f,wide=False):
    wrist=front_body(d,f,wide);front_head(d,f);orbs(d,f,wrist)

def profile_head(d,f):
    d,n=head_and_neck(d,'profile')
    # The nose, mouth and far eye are seen at the right edge of the bob.
    n.path('M-10 25 L20 22 L14 77 L-16 80 L-15 47 Z','69506D',INK,1.5)
    n.path('M4 27 L19 24 L14 76 L4 77 Z','3C2B4E',None)
    d.path('M5 -25 Q35 -16 40 -2 L39 9 L47 18 L41 22 L39 30 L29 39 L4 37 L-7 20 Z','D6C0D0',INK,1.7)
    d.path('M13 19 L39 20 L39 29 L29 36 L6 35 Z','8F718E',None)
    line(d,'M34 7 L40 10 M39 25 L43 25','35263E',1.1)
    d.path('M-51 22 Q-60 -6 -45 -34 Q-29 -52 -2 -48 Q22 -50 31 -39 Q39 -30 36 -15 L29 5 L23 28 L5 32 L-16 32 L-31 37 Q-49 37 -51 22 Z','0D0D17',INK,2)
    d.path('M-43 -27 Q-39 -40 -18 -46 L-28 -24 L-40 -8 L-40 14 L-32 28 L-39 33 L-49 22 L-54 2 Z','2E223D',None)
    d.path('M-10 -45 Q7 -48 24 -39 L25 -28 L15 -12 L4 -2 L8 -26 L-10 -10 L-21 5 L-21 -13 Z','292039',None)
    d.path('M28 -17 L31 -8 L23 13 L16 28 L6 30 L7 9 Z','1E172E',None)
    line(d,'M-48 1 L-42 25 M-43 2 L-37 26 M-38 1 L-32 26','675287',1.1)
    for x,y in [(-11,-34),(12,-35),(-36,-20)]:d.path([(x,y),(x+3,y-1),(x+4,y+4),(x+2,y+3)],'4C3574',None)

def profile(d,f,rear=False):
    stride=math.sin((f-5425)*.24);turn=clamp((f-5439)/8)
    walking_legs(d,f,'profile')
    d.path('M-16 71 L14 72 L29 104 Q60 130 55 168 Q47 196 35 213 Q27 236 32 258 Q63 291 48 324 Q31 344 -3 334 L-31 324 Q-43 308 -36 285 L-30 248 L-34 213 L-33 176 Q-46 133 -25 103 Z','241A35',INK,2)
    d.path('M-29 213 L6 214 L9 245 L29 264 L39 284 L25 310 L-23 317 L-32 307 L-23 283 L-20 254 Z','7444B6',None)
    d.path('M7 262 L29 269 L40 286 L26 307 L8 316 L-24 320 L-31 311 Z','8853CA',None)
    d.path('M-30 122 L-15 144 L-10 180 L-10 213 L-30 213 L-34 184 Z','110F20',None)
    d.path('M8 72 L14 73 L23 107 L4 120 L-27 111 L-15 75 Z','7C4CBD',INK,1.2)
    d.path('M9 75 L17 92 L21 108 L8 117 L2 110 Z','21162E',None)
    d.ellipse(14,94,4.5,3,'E4DBEB',None,n=24)
    # Bare upper arm sweeps toward a long purple glove and five-fingered hand.
    shoulder=(18+10*turn,131);elbow=(30+4*stride-112*turn,218-32*turn);wrist=(68-118*turn+12*stride,342-57*turn)
    bent_arm(d,shoulder,elbow,wrist,False)
    # Far glove appears behind the waist rather than crossing the torso.
    line(d,'M-28 150 Q-48 225 -45 294','322047',12)
    line(d,'M-29 153 Q-42 226 -39 291','7C4EAF',6)
    tilt=keyed(f,[(5425,0),(5452,0),(5458,-.16)])
    ph=subdraw(subdraw(d,0,50,1,tilt),0,-50);ph.sx*=1.20;profile_head(ph,f);orbs(d,f,wrist)

def rear(d,f):
    stride=R.rear_arm_swing(f)
    walking_legs(d,f,'rear')
    d.path('M-22 72 L18 72 L36 120 L53 138 L43 205 L32 255 Q61 298 43 331 Q23 351 0 343 Q-27 354 -47 333 Q-61 310 -35 260 L-39 211 L-53 142 L-35 120 Z','4F2D75',INK,2)
    d.path('M-16 113 L10 113 L13 179 L6 230 L14 273 L25 309 L12 341 L-4 345 L-20 323 L-10 286 L-14 246 L-24 197 Z','231A35',None)
    d.path('M-40 267 Q-25 275 -15 304 L-23 331 L-31 340 L-46 331 Q-57 310 -40 267 Z','8252B8',None)
    d.path('M30 267 Q48 281 49 309 L40 330 L23 344 L16 331 L29 303 L24 279 Z','9160C9',None)
    d.path('M-22 73 L18 74 L25 111 L-25 111 Z','7548AE',INK,1.3)
    for side in [-1,1]:bent_arm(d,(side*47,136),(side*64,223),(side*(71+10*stride),340),False)
    body=d;d,n=head_and_neck(d,'rear')
    n.path('M-19 23 L19 23 L17 73 L-18 74 Z','705875',INK,1.4)
    d.path('M-45 21 Q-53 -9 -41 -35 Q-28 -51 -3 -49 Q27 -53 42 -34 Q55 -7 43 24 L23 38 L-24 36 Z','14101E',INK,2)
    d.path('M-39 -24 Q-31 -44 -6 -45 L-22 -22 L-28 10 L-20 30 L-31 33 L-43 18 Z','2C1E3B',None)
    d.path('M8 -45 Q30 -45 40 -26 L36 0 L26 29 L9 33 L17 5 L25 -18 Z','292039',None)
    for side in [-1,1]:orbs(body,f,(side*(71+10*stride),340))

def worried_woman(d,f):
    # The warm-window woman has a broad human nose, high bun and purple shirt.
    whole=d;d=subdraw(d,0,20);d.sx*=1.30
    d.path('M-155 210 L-116 164 L-76 135 L-56 109 L61 109 L76 147 L123 176 L167 185 L174 470 L-166 470 Z','8C729E','3F2B43',2.6)
    d.path('M-146 208 L-117 191 L-117 236 L-135 260 L-143 470 L-167 470 Z','654F78',None)
    d.path('M103 176 L122 176 L145 187 L154 232 L164 470 L142 470 L130 242 L106 220 Z','A489AD',None)
    line(d,'M-110 243 L-115 446 M112 242 L127 440 M-3 267 L-1 454','5B4668',1.5)
    d=subdraw(whole,0,20)
    d.path('M-55 104 L52 105 L51 151 L76 211 Q18 234 -70 217 L-53 163 Z','C39480','493237',2.1)
    d.path('M36 115 L51 106 L50 156 L72 212 L52 218 L30 187 L20 132 Z','88604E',None)
    d.path('M-53 130 L-47 177 L-24 211 L-48 178 L-61 145 Z','9F735D',None)
    line(d,'M-43 159 L-22 210 M32 156 L10 210','926450',1.4)
    d.path('M-73 212 Q5 231 77 211 L80 219 Q6 242 -74 222 Z','594368',None)
    d=whole
    d.path('M-86 -33 Q-72 -77 -29 -87 Q21 -96 67 -64 L86 -22 L79 57 Q65 114 17 128 Q-24 134 -58 109 Q-82 84 -87 42 Z','CEA08B','3F2D2B',3)
    d.path('M49 -64 L72 -48 L85 -15 L79 57 Q65 112 17 128 L-4 127 Q34 115 50 83 L59 48 L60 -3 Z','AD7C66',None)
    d.path('M-86 1 Q-102 -4 -98 26 Q-97 49 -84 49 L-80 33 Z','C29078','4E352E',1.6)
    d.path('M81 2 Q94 -7 93 22 Q92 47 80 49 L77 30 Z','BD8A72','51352C',1.6)
    # Hair: wrapped knot and asymmetrical flat planes rather than a generic sphere.
    d.path('M-84 -29 Q-96 -65 -75 -91 L-50 -108 Q-58 -129 -43 -126 Q-29 -132 -25 -111 Q-25 -132 -9 -130 Q7 -133 9 -111 Q11 -133 28 -127 Q44 -129 41 -111 L65 -98 Q92 -72 86 -31 L78 -8 L68 -17 L60 -49 Q10 -70 -43 -50 L-68 -29 L-75 3 L-85 -4 Z','3E302C','241D20',2.6)
    d.path('M-76 -80 Q-63 -99 -43 -103 L-16 -122 L8 -116 L-12 -92 L-46 -75 L-68 -65 Z','6A554A',None)
    d.path('M-30 -81 L-7 -101 L21 -102 L53 -88 L66 -68 L64 -54 L34 -67 L7 -73 Z','7D6A5D',None)
    d.path('M-68 -56 L-48 -73 L-17 -83 L-8 -77 L-33 -59 L-60 -46 L-73 -16 Z','695447',None)
    d.path('M53 -84 L73 -69 L81 -49 L78 -15 L70 -19 L63 -55 Z','5A483E',None)
    for p in ['M-43 -121 L-39 -109','M-9 -124 L-10 -112','M26 -121 L22 -109','M-65 -78 L-57 -88','M42 -94 L53 -83']:line(d,p,'8A7460',2)
    # Source eye opening and later blink are independent of the lowering palm.
    op=keyed(f,[(5459,.7),(5514,.15),(5517,.85),(5520,1),(5544,1),(5546,0),(5548,0),(5550,.45)])
    eye=R.worried_eye(op);up=eye['upper'];low=eye['lower']
    for x in [-39,36]:
        e=subdraw(d,x,17,1)
        e.path(f'M-23 -4 Q-14 {-up-9} 4 {-up-8} Q17 {-up-5} 21 -2 Q17 {low+8} 2 {low+10} Q-17 {low+8} -23 -4 Z','B28470',None)
        if op>.015:
            e.path(f'M-19 0 C-12 {-up*4/3} 12 {-up*4/3} 19 0 Q13 {low*1.45} 0 {low} Q-13 {low*1.25} -19 0 Z','E9D5C5',None)
            e.ellipse(0,eye['iris_y'],eye['iris_rx'],eye['iris_ry'],'57443B',None,n=40)
            e.ellipse(0,eye['iris_y'],eye['pupil_rx'],eye['pupil_ry'],'24242B',None,n=32)
            if op>.4:e.ellipse(-2,-1.8*op,2.1,2.1*op,'F0E6D6',None,n=20)
        line(e,f'M-21 0 C-14 {-up*4/3} 14 {-up*4/3} 21 0','3A2B28',2.5)
        line(e,f'M-18 2 Q0 {low*1.65+1} 18 2','785044',1.0)
    # Lifted inner brow ends carry concern; the main woman's gaze is untouched.
    line(d,'M-62 -17 Q-47 -28 -27 -29 M23 -29 Q43 -28 59 -17','44312A',5)
    d.path('M-8 8 L-20 62 L-13 72 L7 76 L23 64 L12 13 L8 36 L14 62 L-9 62 Z','A1745E',None)
    d.path('M-17 62 L12 64 L21 60 L18 72 L5 78 L-7 73 Z','805540',None)
    line(d,'M-20 61 L-16 67 M21 61 L20 68','714D40',1.4)
    d.path('M-14 94 Q-2 83 12 92 L16 98 Q3 105 -10 102 Z','6C453E',None)
    line(d,'M-12 109 Q0 114 13 108','A27460',1.3)
    line(d,'M-29 79 Q-35 87 -34 98 M31 78 Q36 86 36 98','A47661',1.4)
    line(d,'M-69 54 L-60 47 M-58 58 L-51 51','AE7D65',1.1)
    # Palm against the glass, five separate fingers, slowly lowering out of view.
    amount=keyed(f,[(5459,0),(5514,0),(5522,0),(5523,20),(5524,64),(5525,220),(5550,310)])
    p=subdraw(d,-90,226+amount,1)
    p.path('M-18 92 L-18 42 L-25 22 L-25 8 Q-25 2 -20 2 Q-15 2 -14 8 L-11 32 L-12 -7 Q-12 -17 -6 -17 Q1 -17 1 -7 L3 28 L3 -15 Q3 -23 10 -21 Q15 -20 15 -11 L17 28 L19 -3 Q20 -13 26 -10 Q32 -7 30 2 L29 37 L35 26 Q41 19 46 25 L45 38 L38 61 L35 89 Z','D4AC8D','4C352D',2)
    line(p,'M-10 40 Q2 34 15 40 M-9 59 Q6 54 20 58 M21 49 L17 65 M-18 70 L30 68','AA7D63',1.2)
