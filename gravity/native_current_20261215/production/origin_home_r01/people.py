"""Native semantic people, hands, child and sun toy for the home sequence."""
import math,random
import environment as E

D=E.Draw;INK=E.INK;lib=E.lib


def mix(a,b,t):return a+(b-a)*t


def motion(frame,keys,smooth=False):
    if frame<=keys[0][0]:return keys[0][1]
    if frame>=keys[-1][0]:return keys[-1][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if a<=frame<=b:
            t=(frame-a)/(b-a)
            if smooth:t=t*t*(3-2*t)
            return mix(x,y,t)


def limb(p,points,widths,color,z=2,ink=INK,width=1.1):
    """Tapered native silhouette through authored shoulder/elbow/wrist landmarks."""
    normals=[]
    for i,q in enumerate(points):
        a=points[max(0,i-1)];b=points[min(len(points)-1,i+1)];dx=b[0]-a[0];dy=b[1]-a[1];r=math.hypot(dx,dy) or 1;normals.append((-dy/r,dx/r))
    left=[(q[0]+n[0]*w*.5,q[1]+n[1]*w*.5) for q,n,w in zip(points,normals,widths)]
    right=[(q[0]-n[0]*w*.5,q[1]-n[1]*w*.5) for q,n,w in zip(points,normals,widths)]
    p.shape(left+right[::-1],color,z,ink,width)


def hand(p,x,y,s=1,angle=0,color='#edbd8e',z=6,grip=False):
    ca,sa=math.cos(angle),math.sin(angle)
    def tr(points):return [(x+s*(a*ca-b*sa),y+s*(a*sa+b*ca)) for a,b in points]
    if grip:
        p.shape(tr([(-3,0),(3,0),(5,3),(4,9),(1,11),(-4,9),(-5,5)]),color,z,INK,.75*s)
        for xx in [-2,0,2]:p.stroke(tr([(xx,3),(xx+.7,7)]),'#84614f',.5*s,z+.1)
        p.stroke(tr([(-4,5),(-1,7),(2,6)]),'#84614f',.6*s,z+.2)
    else:
        pts=[(-3,0),(3,0),(4,4),(5,8),(5,12),(3.7,12.8),(2.8,7),(2.8,15),(1.5,15.5),(.5,7),(.3,16),(-1.1,16),(-1.7,7),(-2.3,14),(-3.7,14),(-4,6),(-6.5,5),(-8,1),(-6.8,.2),(-4.6,3),(-3,4)]
        p.shape(tr(pts),color,z,INK,.65*s);p.stroke(tr([(-2,4),(1,6),(2,4)]),'#b98768',.45*s,z+.1)


def small_man_head(p,x,y,scale=1,back=False,z=7):
    def pt(a,b):return (x+a*scale,y+b*scale)
    if back:
        p.shape([pt(-7,-12),pt(5,-13),pt(10,-6),pt(8,7),pt(2,13),pt(-5,10),pt(-9,0)],'#d9ad85',z,INK,scale)
        p.shape([pt(-8,-10),pt(0,-15),pt(8,-12),pt(10,-6),pt(4,-3),pt(-2,1),pt(-4,7),pt(-8,2),pt(-10,-3)],'#352b29',z+.2,INK,.8*scale)
        p.stroke([pt(-7,-8),pt(3,-12),pt(8,-7)],'#655142',.8*scale,z+.3)
    else:
        p.shape([pt(-8,-10),pt(1,-13),pt(7,-7),pt(8,0),pt(12,3),pt(8,5),pt(7,12),pt(1,15),pt(-7,10),pt(-10,2)],'#ebbd8e',z,INK,.9*scale)
        p.poly([pt(-8,-8),pt(-3,-3),pt(-2,8),pt(4,13),pt(-1,15),pt(-7,10),pt(-10,1)],'#b98768',z+.1)
        p.shape([pt(-10,-1),pt(-13,-7),pt(-7,-15),pt(2,-17),pt(8,-12),pt(8,-6),pt(1,-8),pt(-4,-4),pt(-5,3)],'#493729',z+.3,INK,.9*scale)
        p.stroke([pt(-7,-10),pt(1,-14),pt(6,-10)],'#89704b',.9*scale,z+.4)
        p.stroke([pt(3,-2),pt(7,-1)],'#574239',.65*scale,z+.4);p.ellipse(*pt(6,1),.6*scale,.9*scale,'#302e39',z+.5,n=14)
        p.stroke([pt(7,9),pt(4,9)],'#9f6c53',.65*scale,z+.5)


def citizen(frame,name='KITE_FLYER'):
    p=D(name);p.shape('M-8 -61 L7 -61 L10 -44 L9 -4 L1 -4 L-1 -38 L-4 -6 L-13 -6 L-14 -40 Z','#485365',1,INK,1)
    p.poly('M-8 -58 L-4 -55 L-5 -34 L-9 -7 L-13 -7 L-13 -40 Z','#6b7480',1.2)
    p.shape('M-14 -8 L-5 -8 L-4 -2 L1 0 L0 3 L-15 3 Z','#3d332e',2,INK,.9);p.shape('M2 -7 L9 -7 L10 -2 L18 1 L17 4 L2 3 Z','#3d332e',2,INK,.9)
    p.shape('M-12 -100 L6 -101 L14 -84 L10 -61 Q-2 -55 -14 -62 L-17 -84 Z','#9f8591',3,INK,1)
    p.poly('M-12 -99 L-6 -96 L-7 -67 L-1 -59 L-14 -62 L-17 -84 Z','#78697c',3.2)
    limb(p,[(-13,-98),(-17,-80),(-10,-68)],[8,7,5],'#a98f99',3.5)
    angle=motion(frame,[(2282,-.06),(2293,.03),(2306,-.02),(2318,.07)])
    elbow=(20+angle*20,-111);wrist=(29+angle*30,-132)
    limb(p,[(7,-99),elbow,wrist],[8,7,4.5],'#bc9377',4)
    hand(p,*wrist,.43,math.pi+.15,'#edbd8e',6,True)
    p.shape('M-4 -110 L3 -110 L5 -99 L-4 -97 Z','#d9aa82',5,INK,.7)
    small_man_head(p,-1,-118,.77,True,7);p.flush();return E.group(name+'_ROOT',p.objects,(0,0),28)


def porch_man(frame):
    p=D('PORCH_WAVING_MAN');t=motion(frame,[(2319,0),(2326,.2),(2340,1),(2358,1)],True)
    limb(p,[(-5,-33),(-7,-16),(-8,-2)],[9,7,5],'#665b57',1);limb(p,[(4,-33),(6,-15),(6,-2)],[9,7,5],'#88735e',1.2)
    p.shape('M-11 -4 L-5 -4 L-3 -1 L3 1 L2 3 L-12 2 Z','#514536',2,INK,.8);p.shape('M3 -3 L9 -3 L12 1 L16 2 L15 4 L3 3 Z','#514536',2,INK,.8)
    p.shape('M-11 -66 Q-5 -69 4 -66 L11 -61 L10 -35 Q0 -30 -10 -35 L-12 -51 Z','#c3a151',2,INK,.9)
    p.poly('M-10 -63 L-6 -61 L-4 -37 L2 -34 L-10 -35 Z','#a38246',2.2)
    limb(p,[(-9,-63),(-13,-48),(-9,-37)],[7,6,4],'#c3a151',3);hand(p,-9,-37,.30,0,'#e6b88b',4)
    elbow=(mix(11,15,t),mix(-48,-58,t));wrist=(mix(15,23,t),mix(-41,-71,t))
    limb(p,[(8,-63),elbow,wrist],[7,6,3.8],'#d5b265',3.1);hand(p,*wrist,.30,math.pi-.2,'#e8bb8d',6)
    p.shape('M-3 -75 L3 -76 L5 -66 L-5 -65 Z','#dbaa7e',4,INK,.7);small_man_head(p,0,-83,.70,False,5)
    p.flush();return E.group('PORCH_WAVING_MAN_ROOT',p.objects,(0,0),2)


def sun_toy(name='CHILD_SUN_TOY'):
    p=D(name);pts=[]
    for j in range(24):
        a=-math.pi/2+j*math.tau/24;r=28 if j%2==0 else 17;pts.append((math.cos(a)*r,math.sin(a)*r))
    p.shape(pts,'#e5b23f',0,INK,1.5);p.ellipse(0,0,15,15,'#e3c986',1,n=60);p.ring(0,0,15,15,'#805e35',.7,1.1,n=60)
    p.shape('M-10 -7 Q-8 -15 0 -13 Q10 -13 12 -5 L8 -7 L5 -5 L2 -8 L-1 -6 L-4 -9 L-7 -5 Z','#9b9286',2,INK,.8)
    p.stroke('M-8 -3 Q-5 -6 -2 -3 M3 -3 Q7 -6 10 -3',INK,.8,3)
    p.shape('M-9 3 Q0 7 10 2 Q7 13 0 12 Q-8 11 -9 3 Z','#704c39',3,INK,.7);p.shape('M-7 4 Q0 8 8 4 L7 7 Q0 10 -5 7 Z','#f5e9cb',3.1,None,0);p.stroke('M0 -1 L-1 3 L2 3','#9a7850',.7,3.2)
    for j in range(32):
        a=j*math.tau/32;p.stroke([(math.cos(a)*16,math.sin(a)*16),(math.cos(a)*17.3,math.sin(a)*17.3)],'#f6db76',.5,4)
    p.flush();return E.group(name+'_ROOT',p.objects,(0,0),16)


def child(frame,name='HOME_CHILD',orientation='back',toy=False,shoulder=False):
    p=D(name);skin='#dfdce7';shirt='#a6a4ac'
    if shoulder:
        limb(p,[(-12,74),(-25,92),(-17,112)],[15,13,10],'#777b91',1);limb(p,[(13,75),(31,92),(29,120)],[15,13,10],'#777b91',1.2)
        p.shape('M-23 107 L-11 107 L-7 114 L-8 118 L-23 116 Z','#b7b4c4',2,INK,1.4);p.shape('M24 115 L34 116 L39 123 L35 127 L23 124 Z','#b7b4c4',2,INK,1.4)
    else:
        p.shape('M-21 97 L22 97 L25 131 L5 134 L0 118 L-4 134 L-25 130 Z','#868a9b',1,INK,1.6)
        limb(p,[(-13,132),(-14,146),(-14,160)],[12,10,9],skin,1.2,width=1.6);limb(p,[(14,132),(13,145),(15,160)],[12,10,9],skin,1.2,width=1.6)
        p.shape('M-20 155 L-9 155 L-5 164 L-5 169 L-23 169 L-24 164 Z','#d4d0df',2,INK,1.5);p.shape('M10 156 L20 155 L25 164 L25 168 L8 169 Z','#d4d0df',2,INK,1.5)
    p.shape('M-12 38 L12 38 L14 49 L25 53 L27 104 L-26 107 L-25 55 L-14 50 Z',shirt,3,INK,1.7)
    p.poly('M-24 58 L-14 53 L-9 98 L10 104 L-26 107 Z','#90909f',3.2);p.stroke('M-13 49 Q0 59 14 49 M-20 91 Q0 97 21 92','#767682',1.2,3.3)
    p.shape('M-24 54 L-34 61 L-29 84 L-15 78 L-13 55 Z','#aaa8b1',4,INK,1.7)
    limb(p,[(-26,80),(-26,96),(-22,108)],[10,9,7],skin,4.1,width=1.5);hand(p,-22,108,.54,0,skin,6)
    if shoulder:
        reach=motion(frame,[(2423,0),(2433,0),(2450,1),(2480,1)],True);elbow=(mix(32,43,reach),mix(75,57,reach));wrist=(mix(38,62,reach),mix(91,48,reach))
    elif toy:
        up=motion(frame,[(2481,0),(2506,0),(2520,.3),(2545,1)],True);elbow=(33,mix(77,62,up));wrist=(mix(30,49,up),mix(106,32,up))
    else:elbow=(29,85);wrist=(26,110)
    p.shape('M15 54 L28 56 L34 75 L18 81 L12 62 Z','#aaa8b1',4.2,INK,1.7);limb(p,[(27,76),elbow,wrist],[10,9,7],skin,4.3,width=1.5);hand(p,*wrist,.54,math.pi/2 if toy else -.7,skin,6,grip=toy)
    p.ellipse(0,0,37,39,skin,9,n=100);p.ring(0,0,37,39,INK,2.1,10,n=100);p.poly('M-12 -37 Q-38 -24 -35 10 Q-29 35 -8 38 Q8 31 14 10 Q20 -11 10 -36 Z','#d7d4e3',9.1)
    # Right-side head shadow uses a distinct authored contour, not a source texture.
    p.poly('M10 -37 Q36 -28 37 -3 Q39 25 14 37 L-2 39 Q23 26 24 1 Q25 -24 10 -37 Z','#aaa7c7',9.2)
    p.stroke('M8 -39 Q8 -55 17 -53 Q24 -51 20 -46 Q14 -43 12 -49',INK,2.4,11)
    if orientation=='front':
        p.ellipse(-12,3,2.7,4.5,INK,11,n=20);p.ellipse(13,5,2.7,4.5,INK,11,n=20);p.stroke([(-4,17),(4,18)],INK,1.7,11)
    p.flush();root=E.group(name+'_ROOT',p.objects,(0,0),25)
    if toy:
        prop=sun_toy(name+'_SUN');prop.parent=root;prop.location=(wrist[0]*2+20,(0-wrist[1])*2,16);prop.scale=(.86,.86,1)
    return root


def mother_green(frame):
    p=D('GARDEN_MOTHER');p.shape('M-13 -56 L-3 -55 L-6 -6 L-12 -2 L-17 -6 Z','#edbd8b',0,INK,1.1);p.shape('M6 -54 L17 -54 L15 -8 L9 -3 L4 -7 Z','#d3a278',0,INK,1.1)
    p.shape('M-18 -7 L-7 -7 L0 -1 L0 3 L-21 3 Z','#8e663b',1,INK,1);p.shape('M6 -8 L17 -7 L24 -1 L23 3 L5 2 Z','#8e663b',1,INK,1)
    p.shape('M-14 -188 Q-3 -193 12 -186 L22 -174 L17 -140 L13 -119 L20 -88 L24 -49 Q0 -44 -26 -49 L-22 -97 L-18 -124 L-23 -166 Z','#75a052',2,INK,1.3)
    p.poly('M7 -188 L19 -177 L16 -143 L7 -127 L14 -113 L18 -92 L21 -51 L7 -48 L2 -102 L-3 -117 L3 -146 Z','#416d3e',2.2)
    p.poly('M-14 -188 L-4 -181 L-1 -163 L-8 -148 L-19 -148 L-22 -167 Z','#9cbb68',2.2)
    p.stroke('M-18 -124 Q-1 -115 14 -120 M-22 -96 L-12 -87','#507e42',1.1,2.3)
    armshift=motion(frame,[(2481,0),(2502,2),(2520,1),(2545,0)],True)
    limb(p,[(-20,-170),(-22,-132),(-20+armshift,-97)],[11,9,6],'#edbd8b',3);hand(p,-20+armshift,-97,.43,0,'#edbd8b',4)
    limb(p,[(18,-171),(25,-135),(31,-104)],[10,8,6],'#edbd8b',3.1);hand(p,31,-104,.43,-.2,'#edbd8b',4)
    p.shape('M-5 -208 L6 -207 L11 -186 L2 -173 L-9 -187 Z','#ecc395',4,INK,1)
    # Profile face with the gaze directed into the yard, soft jaw and separate ear.
    p.shape('M-13 -231 Q-4 -242 7 -235 L12 -222 L14 -215 L18 -211 L13 -208 L12 -198 L6 -191 L-7 -197 L-15 -209 Z','#edc598',5,INK,1.1)
    p.poly('M-12 -230 L-6 -222 L-6 -205 L4 -194 L-7 -197 L-15 -209 Z','#c99872',5.2)
    p.shape('M-15 -208 Q-25 -223 -18 -237 Q-4 -250 10 -240 Q17 -236 13 -228 L8 -225 L8 -233 Q-1 -224 -11 -219 L-9 -206 L-14 -199 Q-10 -187 -20 -172 L-25 -139 L-31 -137 L-29 -169 L-27 -189 Z','#403425',6,INK,1.1)
    p.stroke('M-17 -234 Q-4 -244 9 -237 M-17 -199 Q-10 -187 -23 -174 L-25 -143','#8f7043',1,6.2)
    p.ellipse(-7,-211,2.8,4.2,'#e7b88b',6.4,n=24);p.stroke('M3 -219 L9 -217',INK,1,6.5);p.stroke('M5 -215 L10 -214',INK,.75,6.5);p.ellipse(8,-214,1,1.2,INK,6.6,n=12)
    p.stroke('M12 -204 L8 -203','#996347',.75,6.6)
    p.flush();return E.group('GARDEN_MOTHER_ROOT',p.objects,(0,0),24)


def kitchen_woman(frame):
    p=D('KITCHEN_WOMAN');skin='#e6ba93'
    # Three-quarter torso, tilted head and separate working hands match the
    # actual close camera, rather than stretching the small window silhouette.
    p.shape('M-44 73 Q-30 62 -14 55 L24 20 L45 23 L77 49 Q98 57 101 80 L91 148 Q94 209 116 265 L-8 282 L-17 205 L-37 166 L-53 119 Z','#bd8c3e',0,INK,1.8)
    p.poly('M-43 74 L-28 69 L-22 96 L-19 140 L-2 174 L4 273 L-8 282 L-17 205 L-37 166 L-53 119 Z','#9a6c2c',.2)
    p.poly('M46 28 L71 49 L77 89 L63 139 L75 192 L103 263 L69 271 L50 209 L43 155 L48 112 Z','#c99b4c',.2)
    p.stroke('M5 48 Q-5 85 -9 112 Q-17 138 2 158 L14 200 L23 271','#79592d',1.7,.4)
    p.stroke('M30 24 L44 46 L37 60 M-15 58 L-10 75 L0 56 M83 177 Q84 214 96 242','#79592d',1.3,.4)
    t=motion(frame,[(2398,0),(2407,.4),(2415,1),(2422,.8)],True)
    p.shape('M-43 75 Q-59 76 -61 102 L-76 158 L-92 178 Q-109 174 -113 190 Q-104 218 -85 222 Q-66 225 -58 211 L-31 168 L-25 117 Z','#c29448',1.2,INK,1.8)
    p.poly('M-58 97 L-66 152 L-78 181 L-93 183 Q-102 187 -96 201 Q-86 217 -75 213 L-58 186 L-42 163 Z','#a97831',1.3)
    p.shape('M77 49 Q104 44 108 75 L103 148 Q102 170 84 180 L-10 201 L-25 174 L58 148 L64 89 Q61 65 77 49 Z','#c99a4c',2,INK,1.8)
    p.poly('M76 160 L99 148 Q100 168 83 177 L-9 199 L-20 180 L-11 185 Z','#b98839',2.1)
    p.stroke('M-25 174 L-10 201 M-111 190 Q-104 181 -93 184','#76552f',1.8,2.2)
    hand(p,-95,188,1.9,.45,skin,4);hand(p,-23,mix(190,186,t),2.6,math.pi/2+.08,skin,5)
    p.shape('M-7 16 L16 13 L33 32 L12 53 L-12 48 Z',skin,3,INK,1.4);p.poly('M-7 16 L3 24 L20 35 L12 48 L-10 43 Z','#be8b69',3.2)
    p.flush();body=p.objects[:]
    class TiltHead(D):
        def poly(self,pts,color,z=0,alpha=1,boost=1):
            if isinstance(pts,str):pts=lib.path(pts)
            angle=math.radians(-13);ca,sa=math.cos(angle),math.sin(angle)
            pts=[(x*ca-(y+20)*sa,x*sa+(y+20)*ca-20) for x,y in pts]
            super().poly(pts,color,z,alpha,boost)
    p=TiltHead('KITCHEN_WOMAN_TILTED_HEAD')
    # Fitted purple scarf and restrained human face; separate lids, irises,
    # nose plane, lips and cheek creases avoid a generic icon face.
    p.shape('M-37 -68 Q-13 -93 14 -79 Q38 -69 39 -38 L33 9 L16 35 L-12 35 L-32 13 L-42 -23 Q-47 -49 -37 -68 Z','#713d66',4,INK,2)
    p.poly('M-37 -65 Q-25 -80 -8 -81 Q-24 -65 -30 -37 L-25 3 L-10 28 L-17 31 L-34 13 L-43 -23 Q-47 -48 -37 -65 Z','#4d2c50',4.2)
    p.shape('M-25 -45 Q-12 -67 9 -61 Q29 -57 29 -32 L24 -2 Q14 22 -3 25 Q-24 16 -30 -10 Z',skin,5,INK,1.1)
    p.poly('M11 -59 Q29 -53 29 -30 L24 -2 Q16 19 0 24 L-8 20 L4 8 L11 -13 Z','#cca185',5.2)
    p.shape('M-28 -36 Q-24 -63 -7 -66 Q11 -69 24 -52 L13 -54 Q-1 -60 -15 -47 Z','#8c817e',5.4,INK,.8)
    p.stroke('M-22 -29 Q-13 -36 -4 -29 M6 -32 Q14 -37 21 -31','#644739',1.4,6)
    p.shape('M-22 -23 Q-12 -32 -4 -25 Q-13 -15 -22 -23 Z','#e9dbca',6,INK,.8);p.shape('M6 -26 Q14 -34 21 -28 Q15 -19 6 -26 Z','#e7d7c8',6,INK,.8)
    p.ellipse(-12,-25,2.9,4,'#4c3834',6.2,n=24);p.ellipse(14,-28,2.7,3.8,'#4c3834',6.2,n=24);p.ellipse(-13,-26,.7,.8,'#ecdcc5',6.3,n=12);p.ellipse(13,-29,.6,.8,'#ecdcc5',6.3,n=12)
    p.stroke('M-1 -24 L-4 -8 L0 -4 L6 -7','#93664f',1,6.4);p.stroke('M-12 8 Q-4 11 5 5 M-10 12 Q-3 16 3 11','#8a584a',1.1,6.4)
    p.stroke('M-25 -13 Q-23 1 -17 6 M15 -13 Q19 -3 14 7 M-19 -18 Q-12 -13 -6 -17 M7 -18 L19 -21','#b07e66',.7,6.4)
    for x,y in [(-29,-61),(-12,-78),(15,-74),(31,-56),(34,-25)]:p.ellipse(x,y,1.7,2,'#c7a9ab',6.5,n=14)
    p.flush();return E.group('KITCHEN_WOMAN_ROOT',body+p.objects,(0,0),20)


def kitchen_profile(frame):
    p=D('KITCHEN_WOMAN_PROFILE');skin='#dfb38d'
    p.shape('M-16 24 L1 19 L17 28 L26 63 L29 106 L-22 111 L-30 70 L-28 40 Z','#bd8c3e',1,INK,1.2)
    p.poly('M14 28 L22 39 L23 82 L28 104 L9 108 L5 67 Z','#d2a24e',1.1)
    p.shape('M-21 109 Q6 102 28 107 L35 181 L-28 181 Z','#494153',1.2,INK,1.1)
    p.poly('M-21 113 L-13 112 L-17 181 L-28 181 Z','#7b6f85',1.3)
    p.shape('M12 39 Q28 36 24 57 L14 91 L-47 107 L-53 96 L-1 80 L3 53 Z','#c79947',3,INK,1.1)
    p.shape('M-22 43 L-30 72 L-43 87 L-65 96 L-68 90 L-48 78 L-42 42 Z','#af7b34',2,INK,1.1)
    p.shape('M-47 98 L-57 98 L-65 102 L-67 105 L-61 106 L-52 103 L-47 104 Z',skin,4,INK,.7)
    p.shape('M-23 -31 Q-5 -47 11 -31 Q19 -19 16 -3 L8 18 L-7 26 L-22 9 L-26 -13 Z','#744067',5,INK,1.1)
    p.poly('M-21 -29 L-24 -10 L-17 11 L-4 23 L-10 26 L-24 10 L-28 -9 Z','#512e52',5.1)
    p.shape('M-22 -16 L-11 -22 L-1 -15 L2 -5 L-3 5 L-7 18 L-13 19 L-19 12 L-24 3 L-29 -1 L-25 -5 Z',skin,6,INK,.8)
    p.shape('M-23 -17 L-19 -24 L-9 -26 L-2 -19 L-12 -21 Z','#978879',6.1,INK,.6)
    p.stroke('M-23 -10 L-16 -8 M-21 -5 L-15 -3 M-24 2 L-20 4 M-16 11 L-11 10',INK,.6,6.3)
    p.ellipse(-19,-5,.8,1,INK,6.4,n=12)
    for x,y in [(-21,-28),(-4,-36),(12,-25),(15,-10)]:p.ellipse(x,y,.8,1,'#c8a9b2',7,n=10)
    p.flush();return E.group('KITCHEN_WOMAN_PROFILE_ROOT',p.objects,(0,0),20)


def father_carry(frame):
    p=D('RAIN_FATHER');phase=(frame-2423)*math.tau/40;bob=math.cos(phase*2)*2
    # Foot trajectories have a planted half-cycle and a lifted swing. Knees
    # solve the two segment chain; the hip is never stretched with the foot.
    hips=[(400,347+bob),(420,348+bob)]
    for side in [0,1]:
        ph=(phase+side*math.pi)%math.tau;u=ph/math.tau
        if u<.5:fx=450-u*150;fy=472
        else:fx=375+(u-.5)*150;fy=472-math.sin((u-.5)*math.tau)*17
        if side==0:fx-=8
        hip=hips[side];dx=fx-hip[0];dy=fy-hip[1];dist=math.hypot(dx,dy);L1=68;L2=64
        along=(L1*L1-L2*L2+dist*dist)/(2*max(dist,.1));h=math.sqrt(max(0,L1*L1-along*along));nx=-dy/max(dist,.1);ny=dx/max(dist,.1)
        knee=(hip[0]+dx/dist*along+nx*h*.65,hip[1]+dy/dist*along+ny*h*.65)
        limb(p,[hip,knee,(fx,fy-7)],[30,23,15],'#567485' if side==0 else '#708e98',2+side*.2,width=1.7)
        p.shape([(fx-9,fy-18),(fx+8,fy-17),(fx+10,fy-3),(fx+27,fy+1),(fx+26,fy+8),(fx-10,fy+8)],'#81572f',3+side*.2,INK,1.5)
        p.stroke([(fx-7,fy-13),(fx-7,fy+3),(fx+22,fy+4)],'#a27b43',1,3.2+side*.2)
    p.shape(f'M385 {248+bob} Q413 {235+bob} 437 {250+bob} L445 {288+bob} L436 {347+bob} Q410 {362+bob} 382 {347+bob} L375 {290+bob} Z','#bf8846',5,INK,1.8)
    p.poly([(387,252+bob),(400,251+bob),(406,281+bob),(399,316+bob),(413,351+bob),(382,347+bob),(375,290+bob)],'#d2a260',5.1)
    p.poly([(431,252+bob),(438,257+bob),(443,290+bob),(436,347+bob),(425,351+bob),(424,313+bob)],'#986c39',5.1)
    p.stroke([(389,250+bob),(403,261+bob),(419,259+bob),(430,251+bob)],'#715235',1.4,5.3)
    limb(p,[(384,259+bob),(368,271+bob),(377,246+bob)],[22,20,12],'#c89953',6,width=1.8)
    limb(p,[(438,266+bob),(459,299+bob),(447,275+bob)],[23,20,13],'#c59651',7,width=1.8)
    hand(p,377,246+bob,.7,math.pi,'#e2ae7e',8,True);hand(p,447,274+bob,.72,math.pi,'#e2ae7e',9,True)
    small_man_head(p,404,218+bob,1.35,True,15);p.flush();return E.group('RAIN_FATHER_ROOT',p.objects,layer=18)


def seated_child(frame):
    p=D('RAIN_SEATED_CHILD');skin='#dfdce7'
    # The torso leans to the father's left; his head remains visible between
    # the child's knees. This is a seated drawing, not a compressed standing rig.
    limb(p,[(-29,72),(-38,93),(-24,107)],[15,13,9],'#777b91',1,width=1.5)
    p.shape('M-31 103 L-20 104 L-13 111 L-16 116 L-33 113 Z','#b9b5c7',2,INK,1.4)
    p.shape('M-15 65 L19 63 L35 76 L40 103 L28 110 L17 89 L3 87 L-12 83 Z','#777b91',3,INK,1.6)
    p.poly('M18 66 L28 75 L30 100 L36 108 L28 110 L17 89 L3 87 Z','#5d647a',3.2)
    p.shape('M27 105 L40 103 L47 112 L45 118 L28 117 Z','#c4bfd0',4,INK,1.5)
    p.shape('M-11 36 L11 37 L6 48 L-4 51 L-8 65 L-14 84 L-38 82 L-44 74 L-35 53 L-19 47 Z','#a6a4ac',4.1,INK,1.7)
    p.poly('M-35 54 L-28 52 L-34 73 L-26 81 L-38 82 L-44 74 Z','#858a9b',4.2)
    p.stroke('M-19 47 Q-9 57 6 48 M-34 75 L-17 79','#6f7387',1.2,4.3)
    limb(p,[(-33,56),(-43,72),(-40,82)],[11,9,7],skin,5,width=1.5);hand(p,-40,82,.53,-.2,skin,6)
    reach=motion(frame,[(2423,0),(2433,0),(2450,1),(2480,1)],True)
    wrist=(mix(30,63,reach),mix(55,22,reach));elbow=(mix(20,41,reach),mix(53,32,reach))
    p.shape('M3 44 L18 40 L24 55 L9 60 Z','#a6a4ac',5,INK,1.5);limb(p,[(19,51),elbow,wrist],[10,8,6],skin,5.1,width=1.4);hand(p,*wrist,.52,math.pi/2,skin,6)
    p.ellipse(0,0,37,39,skin,9,n=100);p.poly('M10 -37 Q36 -28 37 -3 Q39 25 14 37 L-2 39 Q23 26 24 1 Q25 -24 10 -37 Z','#aaa7c7',9.2);p.ring(0,0,37,39,INK,2.1,10,n=100);p.stroke('M8 -39 Q8 -55 17 -53 Q24 -51 20 -46 Q14 -43 12 -49',INK,2.4,11)
    p.flush();return E.group('RAIN_SEATED_CHILD_ROOT',p.objects,(0,0),25)


def mother_walking(frame):
    p=D('GARDEN_MOTHER_WALK');t=(frame-2546)/39;phase=t*math.pi*2
    for j in [0,1]:
        dx=math.sin(phase+j*math.pi)*18;foot=(9+dx if j else -9+dx,0)
        limb(p,[(-7 if j==0 else 8,-56),(foot[0]*.6,-28),foot],[9,8,7],'#e5bd8b',1+j*.1,width=1.2)
        p.shape([(foot[0]-6,-5),(foot[0]+6,-5),(foot[0]+13,1),(foot[0]+12,5),(foot[0]-8,5)],'#a2763b',2+j*.1,INK,1)
    p.shape('M-13 -188 L6 -191 L23 -178 L19 -131 L24 -119 L20 -53 L-23 -54 L-24 -116 L-17 -135 L-22 -168 Z','#7aa556',3,INK,1.3)
    p.poly('M4 -190 L15 -184 L15 -138 L9 -117 L15 -54 L-1 -54 L-8 -121 L-4 -146 Z','#507a42',3.1)
    limb(p,[(-17,-172),(-23,-142),(-15,-136)],[10,8,6],'#e7be8c',4,width=1.2);hand(p,-15,-136,.42,-1.3,'#e7be8c',5)
    limb(p,[(20,-173),(23,-144),(31,-132)],[10,8,6],'#e7be8c',4.1,width=1.2);hand(p,31,-132,.42,1,'#e7be8c',5.1)
    p.shape('M-8 -215 L7 -218 L11 -188 L2 -178 L-12 -192 Z','#dfb58a',5,INK,1)
    p.shape('M-14 -239 Q1 -249 13 -236 L15 -218 L11 -207 L2 -203 L-10 -210 L-17 -222 Z','#e3ba8d',6,INK,1)
    p.shape('M-17 -222 Q-23 -241 -8 -248 Q7 -251 17 -241 L19 -232 L12 -226 L3 -227 L-3 -216 L-13 -214 Z','#413426',7,INK,1.2)
    p.shape('M1 -213 Q20 -212 19 -190 L28 -166 L30 -151 L24 -148 L20 -166 L7 -181 L3 -201 Z','#3d3227',7.1,INK,1.1);p.stroke('M-13 -242 Q2 -249 13 -239 M9 -209 Q15 -198 13 -188 L25 -165','#8d7146',1,7.2)
    p.flush();return E.group('GARDEN_MOTHER_WALK_ROOT',p.objects,(0,0),25)


def side_child():
    p=D('GRASS_SIDE_CHILD');skin='#dfdae5'
    p.shape('M-10 35 L11 35 L16 49 L23 53 L28 98 L-25 99 L-24 53 L-14 48 Z','#a7a1ad',2,INK,1.8)
    p.ellipse(0,0,37,39,skin,8,n=100)
    p.poly('M18 -34 Q40 -23 37 2 Q35 29 14 37 Q28 15 25 -4 Q26 -25 18 -34 Z','#aea6c0',8.2)
    p.ring(0,0,37,39,INK,2.2,9,n=100)
    p.stroke('M24 -16 L34 -12',INK,2,10);p.stroke('M26 -7 L34 -5',INK,2,10);p.shape('M27 -5 L34 -4 Q33 6 29 6 Q26 4 27 -5 Z',INK,10,None,0);p.stroke('M31 15 L35 16',INK,1.5,10)
    p.stroke('M10 -38 Q10 -55 22 -52 Q30 -47 23 -43 Q15 -41 17 -47',INK,2.6,11)
    p.stroke('M-31 -18 Q-41 3 -26 28','#f0ce93',1.2,10)
    p.flush();return E.group('GRASS_SIDE_CHILD_ROOT',p.objects,(0,0),25)


def kite(p,frame,anchor):
    cx=motion(frame,[(2282,711),(2318,646)],True);cy=motion(frame,[(2282,140),(2318,72)],True);a=math.sin(frame*.10)*.07;ca,sa=math.cos(a),math.sin(a)
    def q(x,y):return (cx+x*ca-y*sa,cy+x*sa+y*ca)
    p.stroke([anchor,(cx,cy)],'#e3d7bf',.65,32)
    top=q(0,-37);left=q(-23,-13);right=q(23,-13);bottom=q(4,32);mid=q(1,-13)
    p.shape([top,left,bottom,right],'#e9c653',33,INK,1.3);p.poly([mid,right,bottom],'#39878b',33.1);p.poly([mid,top,right],'#e5d5a1',33.1);p.stroke([top,mid,bottom],'#f0dfba',.8,33.3);p.stroke([left,mid,right],'#f0dfba',.8,33.3)
    tail=[bottom]+[(cx+7+math.sin(frame*.08+j*.8)*4,cy+43+j*36) for j in range(5)];p.stroke(tail,INK,.7,33)
    for j,xy in enumerate(tail[2:]):
        x,y=xy;p.shape([(x-5,y-3),(x+5,y+3),(x+5,y-3),(x-5,y+3)],'#b6a3b8',33.2,INK,.7)
