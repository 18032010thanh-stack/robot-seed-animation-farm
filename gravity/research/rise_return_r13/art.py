"""Native return-shot illustration, authored on semantic 3D rig surfaces.

All figures, text, chalk and tears below are editable Blender geometry.
There are no image-backed inputs and no first-shot frame substitutions.
"""
import math
import random
import head_native as head
import native_canvas
from character_native import _surface_reflection
from controls import pose, expression, event_state, unproject_screen, inverse_screen_matrix, camera_state, _pchip
from profiles import profile, segment, contour_receipt, _pose_warp, _map, curve

INK='090817'


class SemanticCanvas(native_canvas.Canvas):
    domain='body'
    def _emit(self,triangles,color,matrix,clips,name):
        obj=super()._emit(triangles,color,matrix,clips,name)
        if obj is not None:
            obj['gravity_art_anatomical_domain']=self.domain
            obj['gravity_art_component']='rise_return_'+self.domain
        return obj


def _add(a,b):return (a[0]+b[0],a[1]+b[1])
def _sub(a,b):return (a[0]-b[0],a[1]-b[1])
def _mul(a,k):return (a[0]*k,a[1]*k)
def _mix(a,b,t):return _add(_mul(a,1-t),_mul(b,t))
def _unit(a):
    d=max(1.e-8,math.hypot(*a));return (a[0]/d,a[1]/d)
def _normal(a,b):
    d=_unit(_sub(b,a));return (-d[1],d[0])
def _path(points):return [*points[0],*points[1:],'Z']


def _world_path(frame,q):
    result=[*unproject_screen(frame,q[:2])]
    for item in q[2:]:
        if item=='Z':result.append(item)
        else:
            points=[unproject_screen(frame,item[i:i+2]) for i in range(0,len(item),2)]
            result.append(tuple(v for point in points for v in point))
    return result


def _field(p,frame,boundary,ridge,width,color='dfc89f',strength=.70):
    # Reuse the bounded scalar field already verified on V1 cloth, while
    # converting only authored coordinates through this shot's own camera.
    previous=p.c.matrix;p.c.matrix=(1,0,0,1,0,0)
    try:
        _surface_reflection(p,_world_path(frame,boundary),_world_path(frame,ridge),
                            width/camera_state(frame)['scale'],color,strength)
    finally:p.c.matrix=previous


def _subpath(q,first,last):
    return [*segment(q,first)[:2],*q[2+first:3+last]]


def _clip(p,q):
    p.c.new_path();p.c.move_to(*q[:2])
    for s in q[2:]:
        if s=='Z':p.c.close_path()
        elif len(s)==6:p.c.curve_to(*s)
        else:p.c.line_to(*s)
    p.c.clip()


def _soft_line(p,q,color,width=1.2):
    # Retained R10E interior-line treatment: broad low-opacity pigment,
    # with one narrow core. This is not a second silhouette contour.
    p.line(q,color+'22',width*2.4)
    p.line(q,color+'66',width*1.45)
    p.line(q,color+'bb',width)


def _foot(p,frame,c,side):
    a=c['ankle_'+side];x,y=a
    if side=='l':
        normal=curve((-8,-10),(-10,-5,-9,0,-7,4),(-7,8,1,10,8,10),
            (12,11,17,10,19,9),(13,6,8,3,5,-1),(3,-5,4,-8,4,-10),
            (0,-11,-4,-11,-8,-10))
        flat=curve((-1,-19),(-11,-20,-20,-16,-29,-12),(-36,-9,-42,-6,-43,-3),
            (-39,1,-32,2,-25,1),(-17,-2,-8,0,-1,-2),(3,-6,4,-13,2,-16),
            (1,-17,0,-18,-1,-19))
        planted=curve((-9,-21),(-15,-20,-17,-13,-16,-3),(-16,9,-15,22,-14,30),
            (-11,33,-2,34,6,32),(9,29,7,21,7,10),(7,-2,4,-11,2,-18),
            (-1,-22,-6,-23,-9,-21))
        collapse=c['collapse'];plant=c['toe_plant']
        def blend(q1,q2,t):
            out=[q1[0]*(1-t)+q2[0]*t,q1[1]*(1-t)+q2[1]*t]
            out += [tuple(a*(1-t)+b*t for a,b in zip(s1,s2)) for s1,s2 in zip(q1[2:-1],q2[2:-1])]
            return out+['Z']
        q=blend(blend(normal,flat,collapse),planted,plant)
    else:
        q=curve((-7,-11),(-10,-5,-13,0,-17,4),(-19,7,-22,10,-20,11),
           (-15,10,-9,8,-6,7),(-1,10,6,12,10,9),(6,6,2,3,3,-2),
           (4,-8,2,-11,-7,-11))
    q=_map(q,lambda q:(q[0]+x,q[1]+y))
    p.path(q,p.grad((x-13,y-9,x+8,y+10),['353346','817c8b','b8aea7']),INK,2.)
    _field(p,frame,q,_subpath(q,3,4),1.6,'ddc9a6',.67)


def _leg(p,frame,c,side):
    p.domain='leg_'+side
    _foot(p,frame,c,side)
    q=profile(frame,'leg_'+side);a=c['hip_'+side];k=c['knee_'+side];z=c['ankle_'+side]
    p.path(q,p.grad((a[0]-27,a[1],z[0]+25,z[1]),
        [(0,'302e40'),(.32,'43414f'),(.67,'494650'),(1,'302f3e')]),INK,2.45)
    edge=_subpath(q,5,7) if side=='l' else _subpath(q,2,3)
    _field(p,frame,q,edge,2.6,'d5bea0',.71)
    p.c.save();_clip(p,q)
    # Cloth folds turn around a curved knee. A fold does not replace the
    # limb silhouette, nor does its ink continue across the chalk bones.
    d=_unit(_sub(z,k));n=(-d[1],d[0])
    def at(t,w):return _add(k,_add(_mul(d,t),_mul(n,w)))
    _soft_line(p,[*at(-8,-8),(*at(-3,-3),*at(2,-2),*at(5,4))],'272438',1.1)
    _soft_line(p,[*at(8,-10),(*at(12,-4),*at(15,0),*at(14,4))],'2f2c3e',.9)
    p.c.restore()
    # Shared cuff curve, neutral inner fold and short broken seam. Its warm
    # field is clipped above the hem, avoiding the former long gold strip.
    cuff=segment(q,4)
    p.line(cuff,'55505e',2.1)
    p.line(cuff,'11101e',1.5)
    start=cuff[:2];end=cuff[2][-2:]
    for t0,t1 in ((.16,.28),(.46,.58),(.76,.86)):
        aa=_mix(start,end,t0);bb=_mix(start,end,t1)
        _soft_line(p,[aa[0],aa[1]-3,(aa[0]+1,aa[1]-2,bb[0]-1,bb[1]-2,bb[0],bb[1]-3)],'252233',.7)


def _arm(p,frame,c,side):
    p.domain='arm_'+side;q=profile(frame,'arm_'+side)
    a=c['shoulder_'+side];e=c['elbow_'+side];w=c['wrist_'+side]
    p.path(q,p.grad((a[0]-18,a[1],w[0]+19,w[1]),
        [(0,'55556a'),(.37,'777584'),(.75,'a29ba4'),(1,'bdb3ad')]),INK,2.25)
    ridge=_subpath(q,8,11) if side=='l' else _subpath(q,10,11)
    _field(p,frame,q,ridge,2.0,'e0c8a3',.68)
    p.c.save();_clip(p,q)
    d0=_unit(_sub(e,a));n0=(-d0[1],d0[0]);d1=_unit(_sub(w,e));n1=(-d1[1],d1[0])
    # Deltoid/biceps and brachioradialis curves follow separate segments;
    # the elbow is a soft crease, not a hard square break in the silhouette.
    a0=_add(_mix(a,e,.34),_mul(n0,2));a1=_add(_mix(a,e,.83),_mul(n0,1))
    _soft_line(p,[*a0,(*_add(_mix(a0,a1,.33),_mul(n0,1.7)),
                *_sub(_mix(a0,a1,.72),_mul(n0,1.4)),*a1)],'4c455b',1.1)
    b0=_add(_mix(e,w,.12),_mul(n1,-3));b1=_add(_mix(e,w,.71),_mul(n1,-2))
    _soft_line(p,[*b0,(*_add(_mix(b0,b1,.25),_mul(n1,2.4)),
                *_add(_mix(b0,b1,.7),_mul(n1,2.2)),*b1)],'51495f',1.05)
    # Four distinct palm/finger interior folds use the same authored envelope
    # endpoints as the hand, so a generic mitten is not appended at the wrist.
    for i in (4,5,6):
        edge=segment(q,i);aa=edge[:2];bb=edge[2][-2:]
        midpoint=_mix(aa,bb,.5);inward=_mul(_normal(aa,bb),-2.2)
        _soft_line(p,[*aa,(*_add(midpoint,inward),*_add(bb,inward),*bb)],'433a50',.9)
    p.c.restore()


def _sleeve(p,frame,c,side):
    p.domain='arm_'+side;q=profile(frame,'sleeve_'+side);s=c['shoulder_'+side]
    p.path(q,p.grad((s[0]-14,s[1]+9,s[0]+18,s[1]-12),
                    ['555464','817b87','b2a9a9']),None)
    # The seam and outer contour are owned once by the sleeve. Its shoulder
    # joins the torso underneath and its cuff bends over the arm surface.
    p.line(_subpath(q,1,4),INK,2.2)
    _field(p,frame,q,segment(q,0),2.05,'e6cda5',.79)
    p.line(segment(q,2),INK,2.1)
    a=segment(q,1)[:2];b=segment(q,1)[2][-2:]
    _soft_line(p,[a[0]-2,a[1]+3,(a[0]+1,a[1]+8,b[0]+2,b[1]-8,b[0]+1,b[1]-2)],'3c364b',1.05)


_DETAILS={
 'clavicle_l':[(8144,487,266,495,267,501,270,504,273),
               (8220,468,150,478,151,483,154,487,158),
               (8240,470,234,480,235,485,238,490,241),
               (8265,484,227,491,228,496,231,500,234)],
 'clavicle_r':[(8144,514,274,519,270,524,268,530,268),
               (8220,495,157,498,152,504,150,509,149),
               (8240,500,242,503,237,508,235,514,234),
               (8265,508,233,512,229,517,226,523,225)],
 'sternum':[(8144,488,244,488,259,493,268,499,270),
             (8220,480,129,481,143,482,150,487,155),
             (8240,484,210,483,225,486,235,490,239),
             (8265,495,196,494,215,496,225,500,231)],
}


def _detail(frame,name):
    rows=_DETAILS[name]
    # Retain finer 8158/8197/8235 source pose timing for these interior marks.
    extra=[]
    for f in (8158,8197,8235):
        q=next(r[1:] for r in rows if r[0]==8220)
        q=_map([*q[:2],tuple(q[2:])],lambda pt:_pose_warp(pt,'neck',pose(8220),pose(f)))
        extra.append((f,*q[:2],*q[2]))
    values=_pchip(frame,rows+extra)
    return [*values[:2],tuple(values[2:])]


def _logo(p,frame,c):
    left,right=c['hem_l'],c['hem_r'];s=_mix(c['shoulder_l'],c['shoulder_r'],.5)
    center=_mix(s,_mix(left,right,.5),.48)
    # Source100G retains its heavy diagonal stencil strokes. No tiny low-alpha
    # replacement font. Native bars remain editable and clipped to shirt.
    p.c.save();_clip(p,profile(frame,'shirt'))
    p.c.translate(center[0]-20,center[1]-2);p.c.rotate(.035);p.c.scale(10.,-13.)
    def box(x,y,w,h):
        slant=.27
        p.path([x-w+slant*(y-h),y-h,(x+w+slant*(y-h),y-h),
                (x+w+slant*(y+h),y+h),(x-w+slant*(y+h),y+h),'Z'],'232439c8',None)
    box(.3,.49,.085,.49);box(.2,.88,.13,.075);box(.3,.045,.19,.045)
    for base in (.70,1.64):
        box(base+.07,.5,.085,.39);box(base+.65,.5,.085,.39)
        for x in (base+.21,base+.51):box(x,.955,.11,.045);box(x,.045,.11,.045)
    base=2.58
    box(base+.07,.5,.085,.39);box(base+.35,.955,.25,.045);box(base+.35,.045,.25,.045)
    box(base+.65,.27,.085,.23);box(base+.51,.49,.21,.065)
    p.c.restore()


def _torso(p,frame,c):
    p.domain='body';neck=profile(frame,'neck');body=profile(frame,'shirt')
    sl,sr=c['shoulder_l'],c['shoulder_r'];hl,hr=c['hem_l'],c['hem_r']
    p.path(neck,p.grad((sl[0],sl[1],sr[0],sr[1]+25),
        [(0,'68677c'),(.36,'93909d'),(.72,'b2aab2'),(1,'d1c4b6')]),None)
    # Only the source-visible lateral neck return owns ink and warm rim.
    # The upper closure stays inside the opaque native head, never gold-U.
    p.line(segment(neck,0),INK,2.25)
    p.line(_subpath(neck,4,5),INK,2.25)
    _field(p,frame,neck,segment(neck,0),2.35,'ead2aa',.80)
    _field(p,frame,neck,_subpath(neck,4,5),2.2,'ebd1a4',.81)
    p.c.save();_clip(p,neck)
    for name in ('sternum','clavicle_l','clavicle_r'):
        _soft_line(p,_detail(frame,name),'484254',1.15 if name=='sternum' else 1.0)
    p.c.restore()
    p.path(body,p.grad((sl[0]-12,sl[1],hr[0]+10,hr[1]+5),
        [(0,'676676'),(.28,'53576b'),(.60,'44475d'),(1,'303447')]),INK,2.25)
    _field(p,frame,body,_subpath(body,5,7),2.7,'d5bea1',.66)
    p.c.save();_clip(p,body)
    # Diagonal force/cloth plane is a continuous translucent surface whose
    # boundary curves toward the hem. Two short folds finish the lower return.
    p.path([sl[0]+17,sl[1]+15,
        (sl[0]+21,sl[1]+37,hl[0]+17,hl[1]-20,hl[0]+7,hl[1]-2),
        (hl[0]+19,hl[1]+5,hr[0]-13,hr[1]+1,hr[0]-4,hr[1]-7),
        (hr[0]-22,hr[1]-13,sr[0]-20,sr[1]+20,sl[0]+17,sl[1]+15),'Z'],
        p.grad((hl[0],hl[1],sr[0],sr[1]),['171c3049','21263a00']),None)
    _soft_line(p,[hl[0]+8,hl[1]-19,(hl[0]+12,hl[1]-7,hl[0]+19,hl[1]-4,hl[0]+27,hl[1]-3)],'272a42',1.0)
    _soft_line(p,[hl[0]+15,hl[1]-10,(hl[0]+22,hl[1]-6,hl[0]+28,hl[1]-5,hl[0]+35,hl[1]-6)],'292b43',.8)
    p.c.restore()
    if frame>=8152:_logo(p,frame,c)




def _face(p,state):
    eye=state['eyes']
    if eye=='grit':head._grit_eyes(p)
    elif eye=='tired':
        head._pant_eyes(p,True,False);head._pant_brows(p,False)
    elif eye=='wide':
        head._pant_brows(p,False)
        for x,y in ((5,-1),(39,-1)):
            p.el(x,y,5.0,7.2,INK,None);p.el(x+1.2,y-2.3,1.25,1.65,'aaa6b7',None)
    else:
        head._grit_brows(p)
        p.line([0,-5,(11,0),(1,5)],INK,2.5)
        p.line([43,-5,(35,0),(43,5)],INK,2.5)
    if state['tears']>0:
        a=state['tears']
        for x in (3.5,40.5):
            p.path([x-2,6,(x-2,14,x-3,23,x-1,27),(x+2,29,x+4,26,x+3,22),
                    (x+2,16,x+3,10,x+2,6),'Z'], '537d9d'+f'{round(150*a):02x}',None)
    if state['mouth']=='grit':head._grit_mouth(p)
    elif state['mouth']=='cry':
        p.path([10,22,(14,15,26,13,31,19),(36,23,30,28,24,29),
                (17,31,11,27,10,22),'Z'],'160a1c',None)
        p.path([15,27,(19,24,25,24,29,27),(25,30,20,30,15,27),'Z'],'4e293d',None)
    else:p.line([17,19,(27,19)],INK,2.4)
    if state['vein']>.02:
        p.c.save();p.c.translate(-22,-36);p.c.scale(state['vein']**.35,state['vein']**.35);p.c.translate(22,36)
        head._anger_mark(p,small=state['vein']<.65);p.c.restore()
    if state['sweat']:head._sweat_marks(p,False)


def draw_actor(p,frame):
    c=pose(frame);p.c.matrix=inverse_screen_matrix(frame)
    # The far hand passes behind the thigh. This semantic ownership is
    # continuous through the crouch, upright strain and kneeling return.
    _arm(p,frame,c,'r');_leg(p,frame,c,'r');_leg(p,frame,c,'l')
    _torso(p,frame,c);_sleeve(p,frame,c,'r')
    _arm(p,frame,c,'l');_sleeve(p,frame,c,'l')
    p.domain='head';old_state=head.source_face_state;old_draw=head._timed_face
    try:
        head.source_face_state=lambda _:expression(frame)
        head._timed_face=_face
        head.draw_head(p,*c['head'],source_frame=frame)
    finally:head.source_face_state=old_state;head._timed_face=old_draw
    p.c.matrix=(1,0,0,1,0,0)


_BONE_KEYS={
 # Head ball, neck/trochanter, distal femur. The patella/tibia chain is
 # retained explicitly even where the source does not expose its outline.
 8144: ((444,318),(451,300),(392,302),(466,292),(466,302),(540,305)),
 8158: ((443,294),(451,282),(395,313),(462,277),(471,287),(539,311)),
 8197: ((442,274),(452,260),(394,313),(466,256),(473,269),(537,313)),
 8220: ((446,253),(454,239),(402,310),(466,237),(475,250),(535,313)),
 8235: ((451,287),(461,274),(410,344),(471,272),(480,286),(544,347)),
 8240: ((454,330),(439,337),(426,430),(460,355),(474,343),(540,346)),
 8265: ((458,306),(441,318),(457,405),(462,331),(477,324),(549,362)),
}


def bone_chain(frame,side):
    i=0 if side=='l' else 3
    points=[_pchip(frame,[(f,*row[j]) for f,row in _BONE_KEYS.items()]) for j in range(i,i+3)]
    c=pose(frame)
    # Correct the sparse graphic track by the same fine pose deltas as art.
    deltas=[]
    for name in ('hip_'+side,'knee_'+side):
        coarse=_pchip(frame,[(f,*pose(f)[name]) for f in _BONE_KEYS])
        deltas.append(_sub(c[name],coarse))
    points[0]=_add(points[0],deltas[0]);points[1]=_add(points[1],deltas[0]);points[2]=_add(points[2],deltas[1])
    return {'head':points[0],'neck':points[1],'distal_femur':points[2],
            'patella':points[2],'tibia_end':c['ankle_'+side],
            'tibia_outline_visible':False,'source_exposes':'femoral_head_neck_shaft_condyles'}


def _femur(p,chain,seed):
    ball=chain['head'];a=chain['neck'];b=chain['distal_femur']
    d=_unit(_sub(b,a));n=(-d[1],d[0]);length=math.hypot(*_sub(b,a))
    def pt(x,y):return _add(a,_add(_mul(d,x),_mul(n,y)))
    # Rounded greater trochanter, bowed cortical shaft, paired distal
    # condyles. No right-angle polyline is used as a substitute bone.
    shape=[*pt(-5,-4),(*pt(-13,-6),*pt(-14,2),*pt(-8,7)),
        (*pt(length*.22,4.5),*pt(length*.65,3.4),*pt(length-7,5)),
        (*pt(length-2,10),*pt(length+6,10),*pt(length+5,3)),
        (*pt(length+10,2),*pt(length+8,-6),*pt(length+2,-7)),
        (*pt(length-3,-8),*pt(length-4,-4),*pt(length-8,-4)),
        (*pt(length*.64,-2.5),*pt(length*.22,-3.1),*pt(-5,-4)),'Z']
    head.draw_chalk_path(p,shape,1.45,seed)
    radius=7.25;circle=[ball[0]+radius,ball[1],
       (ball[0]+radius,ball[1]+radius*.56,ball[0]+radius*.56,ball[1]+radius,ball[0],ball[1]+radius),
       (ball[0]-radius*.56,ball[1]+radius,ball[0]-radius,ball[1]+radius*.56,ball[0]-radius,ball[1]),
       (ball[0]-radius,ball[1]-radius*.56,ball[0]-radius*.56,ball[1]-radius,ball[0],ball[1]-radius),
       (ball[0]+radius*.56,ball[1]-radius,ball[0]+radius,ball[1]-radius*.56,ball[0]+radius,ball[1]),'Z']
    head.draw_chalk_path(p,circle,1.5,seed+1)
    direction=_unit(_sub(a,ball));bn=(-direction[1],direction[0])
    for side in (-1,1):
        start=_add(ball,_add(_mul(direction,5.8),_mul(bn,side*4.2)))
        end=_add(a,_mul(n,side*3.7))
        head.draw_chalk_path(p,[*start,(*_mix(start,end,.32),*_mix(start,end,.74),*end)],1.25,seed+2+side)


def _draw_leg_diagram(p,frame,c):
    for i,side in enumerate(('l','r')):_femur(p,bone_chain(frame,side),901+17*i)
    if 8238<=frame<=8252:
        strength=1. if frame<=8243 else max(0.,(8253-frame)/10.)
        # The small break belongs to the strained femoral shaft. Source
        # changes it to a compact star, not an unrelated elbow-shaped wire.
        a=bone_chain(frame,'r')['neck'];b=bone_chain(frame,'r')['distal_femur']
        center=_mix(a,b,.34)
        for angle in (0.,1.1,2.15):
            d=(math.cos(angle),math.sin(angle));r=4.5*strength
            p.line([*_sub(center,_mul(d,r)),center,_add(center,_mul(d,r))],'f1f1f0dd',1.9)
        a=bone_chain(frame,'l')['neck'];b=bone_chain(frame,'l')['distal_femur'];center=_mix(a,b,.55)
        head.draw_chalk_path(p,[center[0]-5,center[1]-4,(center[0]-1,center[1]+3),
            (center[0]+3,center[1]-3),(center[0]+6,center[1]+3)],1.25,8241)


def draw_fx(p,frame):
    c=pose(frame);e=event_state(frame);p.c.matrix=inverse_screen_matrix(frame)
    if e['x50']:
        x,y=c['shoulder_l'];head.draw_force_label(p,x-12,y-38,'x50',31,8160)
    if e['down_arrows']:
        for x,y in (c['shoulder_l'],c['shoulder_r']):
            a=(x-13,y+1);b=(x-13,y+57)
            head.draw_chalk_path(p,[*a,b,(b[0]-6,b[1]-10),b,(b[0]+5,b[1]-9)],1.35,8161+int(x))
    _draw_leg_diagram(p,frame,c)
    if e['long_bone_visible']:
        bend=e['long_bone_bend']
        circle=[684,180,(684,187,679,193,672,193),(664,193,658,188,658,180),
                (658,172,664,167,672,167),(679,167,684,172,684,180),'Z']
        q=[681,188,(691,196,696,202,697,214),
           (697+11*bend,250,700+10*bend,307,693,335),
           (681,336,677,341,682,348),(686,353,696,350,701,348),
           (707,354,719,352,726,347),(733,338,722,334,715,335),
           (714+11*bend,305,712+12*bend,248,712,216),
           (714,204,720,198,724,191),(726,183,718,181,712,183),
           (699,185,693,192,681,188),'Z']
        progress=e['long_bone_progress']
        if progress<1:
            windows=[(i/9.,min(1.,i/9.+progress/9.)) for i in range(9)]
            head.draw_chalk_path(p,q,1.5,8169,reveal_windows=windows)
            head.draw_chalk_path(p,circle,1.5,8170,progress=progress)
            rng=random.Random(8169)
            for i in range(70):
                t=rng.random();x=702+rng.uniform(-27,27)*(1-progress);y=182+165*t
                x+=12*math.sin(i*2.4+frame*.055)*(1-progress)
                if rng.random()>progress:p.el(x,y,.3,.3,'dce3edaa',None)
        elif frame<8208:
            head.draw_chalk_path(p,q,1.5,8169);head.draw_chalk_path(p,circle,1.5,8170)
        else:
            age=e['long_bone_break']
            for upper in (True,False):
                p.c.save();p.c.translate(age*1.7,age*age*(2.5 if upper else 1.65))
                p.c.new_path();p.c.move_to(620,130 if upper else 278)
                p.c.line_to(800,130 if upper else 278);p.c.line_to(800,270 if upper else 390)
                p.c.line_to(620,270 if upper else 390);p.c.close_path();p.c.clip()
                head.draw_chalk_path(p,q,1.5,8169)
                if upper:head.draw_chalk_path(p,circle,1.5,8170)
                p.c.restore()
            head.draw_chalk_path(p,[697+age*1.7,264+age*age*2.5,
                    (702+age*1.7,270+age*age*2.5),(708+age*1.7,265+age*age*2.5),
                    (713+age*1.7,270+age*age*2.5)],1.4,8210)
        if 8195<=frame<=8207:
            head.draw_chalk_path(p,[706,134,(706,194),(700,184),(706,194),(712,184)],1.3,8197)
        if e['x30_visible']:
            cursor=729.
            for i,char in enumerate('x30'):
                width,paths=head._GLYPHS[char]
                reveal=max(0.,min(1.,e['x30_progress']*3-i))
                with head._tx(p,cursor,184,31/34):
                    for j,path in enumerate(paths):head.draw_chalk_path(p,path,1.6,8201+i*17+j,progress=reveal)
                cursor+=width*31/34
    if e['leg_flash']>.01:
        # Native transparent emission fields at the strained femur heads;
        # all glow is geometry/material, not a copied raster bloom.
        for point in (c['hip_l'],c['hip_r']):
            p.el(*point,42,47,p.grad((*point,47),[(0,'eff5ff'+f'{round(100*e["leg_flash"]):02x}'),
                       (.22,'dcecff'+f'{round(65*e["leg_flash"]):02x}'),(1,'dcecff00')]),None)
    p.c.matrix=(1,0,0,1,0,0)
