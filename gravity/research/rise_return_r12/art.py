"""Native return-shot illustration, authored on semantic 3D rig surfaces.

All figures, text, chalk and tears below are editable Blender geometry.
There are no image-backed inputs and no first-shot frame substitutions.
"""
import math
import random
import head_native as head
import native_canvas
from character_native import _surface_reflection
from controls import pose, expression, event_state, unproject_screen, inverse_screen_matrix, camera_state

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


def _ribbon(a,b,c,widths):
    """A closed bent cloth/skin outline with its own elbow/knee corners."""
    n0=_normal(a,b);n1=_normal(b,c);mid=_unit(_add(n0,n1))
    bend=max(.72,abs(mid[0]*n0[0]+mid[1]*n0[1]))
    w0,w1,w2=widths
    outer=(_add(a,_mul(n0,w0)),_add(b,_mul(mid,w1/bend)),_add(c,_mul(n1,w2)))
    inner=(_sub(a,_mul(n0,w0)),_sub(b,_mul(mid,w1*.84/bend)),_sub(c,_mul(n1,w2)))
    o0,o1,o2=outer;i0,i1,i2=inner
    return [*o0,(*_mix(o0,o1,.56),*_mix(o0,o1,.88),*o1),
            (*_mix(o1,o2,.18),*_mix(o1,o2,.78),*o2),i2,
            (*_mix(i2,i1,.52),*_mix(i2,i1,.88),*i1),
            (*_mix(i1,i0,.18),*_mix(i1,i0,.80),*i0),'Z'],outer,inner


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


def _foot(p,a,side,collapsed):
    x,y=a
    if side=='l' and collapsed>.75:
        shape=[x+5,y-5,(x-8,y-7,x-20,y-2,x-26,y+5),
               (x-22,y+8,x-18,y+8,x-13,y+5),(x+6,y+5),'Z']
        p.path(shape,p.grad((x-20,y,x+5,y+7),['84747a','565268','292a3d']),INK,2.1)
        p.line([x-22,y+3,(x-13,y-2,x-3,y-4,x+3,y-3)],'cebb9c',1.3)
        return
    direction=1 if side=='l' else -1
    shape=[x-7,y-7,(x+5,y-7),(x+3,y+1,x+8*direction,y+6,x+16*direction,y+9),
           (x+6*direction,y+11,x-5,y+10,x-9,y+8),(x-7,y-7),'Z']
    p.path(shape,p.grad((x-7,y-5,x+9,y+9),['252333','a49a99','383749']),INK,2.)
    p.line([x-3,y-4,(x-4,y+3,x+2*direction,y+7,x+10*direction,y+8)],'d0bfa9',1.3)


def _leg(p,frame,c,side):
    p.domain='leg_'+side;a=c['hip_'+side];b=c['knee_'+side];z=c['ankle_'+side]
    _foot(p,z,side,c['collapse'])
    boundary,outer,inner=_ribbon(a,b,z,(19.,18.,15.7))
    p.path(boundary,p.grad((*_sub(a,(12,0)),*_add(z,(18,0))),[
        (0,'302e40'),(.38,'43404e'),(.64,'48434e'),(1,'302d3c')]),INK,2.6)
    lit=outer if side=='l' else inner
    ridge=[*lit[0],(*_mix(lit[0],lit[1],.5),*_mix(lit[0],lit[1],.92),*lit[1]),
           (*_mix(lit[1],lit[2],.2),*_mix(lit[1],lit[2],.78),*lit[2])]
    _field(p,frame,boundary,ridge,2.9,'d6bea2',.72)
    # Two short angular cloth creases belong to the knee, never the bone FX.
    d=_unit(_sub(z,b));n=(-d[1],d[0])
    p.line([*_add(b,_mul(n,-9)),_add(b,_mul(d,4)),_add(b,_mul(n,8))], '262333',1.5)
    cuff_a=_add(z,_mul(n,13));cuff_b=_sub(z,_mul(n,13))
    p.line([*cuff_a,(*_mix(cuff_a,cuff_b,.4),*_mix(cuff_a,cuff_b,.75),*cuff_b)],'171421',1.7)


def _hand(p,wrist,elbow,curl):
    dx,dy=_unit(_sub(wrist,elbow));angle=math.atan2(dy,dx)-math.pi/2
    p.c.save();p.c.translate(*wrist);p.c.rotate(angle)
    if curl>.6:
        q=[-8,-1,(-13,3,-12,10,-8,13),(-5,16,0,17,3,14),
           (8,17,12,12,10,8),(14,4,11,-3,7,-4),(-2,-6,-7,-4,-8,-1),'Z']
        p.path(q,p.grad((-12,5,11,8),['4c4a5b','817b87','c1b8b6']),INK,2.)
        for x,y in ((-6,5),(-1,6),(4,6)):
            p.line([x,y,(x+1,y+5,x+3,y+6,x+4,y+3)],'383244',1.1)
        p.path([7,0,(0,0,-2,5,1,7),(4,9,9,6,10,3)],'8d8590',INK,1.2)
    else:
        # One continuous palm/finger envelope, with four interior folds and
        # a short opposed thumb. It is not a five-tube comb silhouette.
        q=[-7,-3,(-9,5,-9,10,-7,15),(-7,21,-3,24,0,22),
           (3,26,6,24,7,21),(10,24,13,20,11,16),
           (14,18,17,14,13,9),(12,4,10,0,7,-4),'Z']
        p.path(q,p.grad((-9,9,14,10),['4d4b5f','8c8792','bfb8b6']),INK,2.)
        for x,y in ((-4,10),(0,11),(4,11)):
            p.line([x,y,(x+1,y+5,x+3,y+10,x+5,y+10)],'393345',1.0)
        p.line([-6,3,(-2,7,2,9,5,7)],'514859',1.)
    p.c.restore()


def _arm(p,frame,c,side):
    p.domain='arm_'+side;a=c['shoulder_'+side];b=c['elbow_'+side];w=c['wrist_'+side]
    boundary,outer,inner=_ribbon(a,b,w,(12.4,10.2,6.5))
    p.path(boundary,p.grad((*_sub(a,(12,4)),*_add(w,(16,0))),[
        (0,'5b596b'),(.45,'827d89'),(.72,'a9a1a7'),(1,'c7bdb5')]),INK,2.5)
    _field(p,frame,boundary,[*inner[0],(*_mix(inner[0],inner[1],.55),
            *_mix(inner[0],inner[1],.95),*inner[1]),
            (*_mix(inner[1],inner[2],.3),*_mix(inner[1],inner[2],.75),*inner[2])],
           2.4,'e3c8a1',.75)
    n=_normal(a,b);d=_unit(_sub(b,a))
    p.line([*_add(b,_mul(n,-5)),_add(b,_mul(d,5)),_add(b,_mul(n,5))], '4b4055',1.35)
    _hand(p,w,b,c['curl'])


def _sleeve(p,frame,c,side):
    p.domain='arm_'+side;s=c['shoulder_'+side];e=c['elbow_'+side]
    d=_unit(_sub(e,s));n=(-d[1],d[0]);a=_add(s,_mul(d,-10));b=_add(s,_mul(d,18))
    q=[*_add(a,_mul(n,14)),(*_add(a,_mul(n,18)),*_add(b,_mul(n,17)),*_add(b,_mul(n,14))),
       _sub(b,_mul(n,14)),(*_sub(b,_mul(n,15)),*_sub(a,_mul(n,16)),*_sub(a,_mul(n,12))),'Z']
    p.path(q,p.grad((*_sub(a,(0,8)),*_add(b,(8,5))),['c7bcb0','77717f','545264']),INK,2.2)
    ridge=[*_add(a,_mul(n,11)),(*_add(a,_mul(n,15)),*_add(b,_mul(n,15)),*_add(b,_mul(n,12)))]
    _field(p,frame,q,ridge,2.1,'eed5aa',.88)
    p.line([*_sub(b,_mul(n,13)),_add(b,_mul(n,13))],INK,2.)


def _logo(p,c):
    l=c['hem_l'];r=c['hem_r'];s=_mix(c['shoulder_l'],c['shoulder_r'],.5)
    middle=_mix(s,_mix(l,r,.5),.53)
    p.c.save();p.c.translate(middle[0]-12,middle[1]);p.c.rotate(.045)
    # Reuse the retained source100G stencil's broken-bar proportions.
    p.c.scale(7.8,-11.0)
    def box(x,y,w,h):
        slant=.17
        q=[x-w+slant*(y-h),y-h,(x+w+slant*(y-h),y-h),
           (x+w+slant*(y+h),y+h),(x-w+slant*(y+h),y+h),'Z']
        p.path(q,'22233680',None)
    box(.30,.49,.065,.49);box(.20,.88,.13,.065);box(.30,.045,.19,.045)
    for base in (.70,1.64):
        box(base+.07,.50,.07,.39);box(base+.65,.50,.07,.39)
        for x in (base+.21,base+.51):box(x,.955,.11,.045);box(x,.045,.11,.045)
    base=2.58
    box(base+.07,.50,.07,.39);box(base+.35,.955,.25,.045);box(base+.35,.045,.25,.045)
    box(base+.65,.27,.07,.23);box(base+.51,.49,.21,.055)
    p.c.restore()


def _torso(p,frame,c):
    p.domain='body';hx,hy,r=c['head'];sl=c['shoulder_l'];sr=c['shoulder_r'];hl=c['hem_l'];hr=c['hem_r']
    nl=(hx-r*.33,hy+r*.82);nr=(hx+r*.29,hy+r*.80)
    chest=((sl[0]+sr[0])*.5,(sl[1]+sr[1])*.5+14)
    neck=[*nl,(nl[0]+1,nl[1]+20,sl[0]+16,sl[1]-9,sl[0]+8,sl[1]-3),
          (sl[0]+15,sl[1]+20,chest[0]-12,chest[1]+17,chest[0]+3,chest[1]+11),
          (chest[0]+23,chest[1]+9,sr[0]-1,sr[1]+2,sr[0]-4,sr[1]-6),
          (nr[0]+3,nr[1]+12,nr[0]-2,nr[1]+8,*nr),'Z']
    p.path(neck,p.grad((hx-40,hy+r,hx+25,chest[1]+20),['656173','a099a3','bdb4b5','757183']),INK,2.4)
    _field(p,frame,neck,[*nl,(nl[0],nl[1]+19,sl[0]+23,sl[1]-10,sl[0]+11,sl[1]-5)],2.7,'eed7ac',.83)
    collar_l=(sl[0]+23,sl[1]-5);collar_r=(sr[0]-13,sr[1]-7)
    body=[sl[0]+3,sl[1]-7,(collar_l[0]-6,collar_l[1]-3,*collar_l,*collar_l),
          (collar_l[0]+2,collar_l[1]+20,chest[0]-8,chest[1]+20,chest[0]+4,chest[1]+16),
          (chest[0]+19,chest[1]+12,collar_r[0]-2,collar_r[1]+5,*collar_r),
          (sr[0]+8,sr[1]-2),(sr[0]+4,sr[1]+29,hr[0]-5,hr[1]-22,*hr),
          (hr[0]-14,hr[1]+6,hl[0]+16,hl[1]+5,*hl),
          (hl[0]+6,hl[1]-25,sl[0]-9,sl[1]+31,sl[0]+3,sl[1]-7),'Z']
    p.path(body,p.grad((*_sub(sl,(10,10)),*_add(hr,(0,8))),[
        (0,'767080'),(.27,'535263'),(.62,'454355'),(1,'333143')]),INK,2.4)
    # The lower return is one body-owned surface; no disconnected gold U.
    _field(p,frame,body,[sr[0]+4,sr[1]+7,(sr[0]+2,sr[1]+30,hr[0]-6,hr[1]-24,*hr),
                        (hr[0]-12,hr[1]+3,hr[0]-21,hr[1]+3,hr[0]-29,hr[1]+1)],
           3.0,'d4bba1',.65)
    p.line([hl[0]+9,hl[1]-11,(hl[0]+17,hl[1]-5,hl[0]+20,hl[1]-2,hl[0]+28,hl[1]-2)],'2b283c',1.4)
    p.line([sl[0]+10,sl[1]+22,(sl[0]+13,sl[1]+35,hl[0]+15,hl[1]-23,hl[0]+12,hl[1]-17)],'292639',1.35)
    if frame>=8185:_logo(p,c)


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
    _leg(p,frame,c,'r');_leg(p,frame,c,'l')
    _arm(p,frame,c,'r');_torso(p,frame,c);_sleeve(p,frame,c,'r')
    _arm(p,frame,c,'l');_sleeve(p,frame,c,'l')
    p.domain='head';old_state=head.source_face_state;old_draw=head._timed_face
    try:
        head.source_face_state=lambda _:expression(frame)
        head._timed_face=_face
        head.draw_head(p,*c['head'],source_frame=frame)
    finally:head.source_face_state=old_state;head._timed_face=old_draw
    p.c.matrix=(1,0,0,1,0,0)


def _bone_path(a,b,width=5.):
    d=_unit(_sub(b,a));n=(-d[1],d[0]);length=math.hypot(*_sub(b,a))
    def q(x,y):return _add(a,_add(_mul(d,x),_mul(n,y)))
    return [*q(0,-width),(*q(-width,-width*1.7),*q(-width*1.6,-width*.3),*q(-width*.4,0)),
            (*q(-width*1.5,width*.4),*q(-width,width*1.6),*q(1,width)),
            (*q(length*.35,width*.5),*q(length*.7,width*.5),*q(length-1,width)),
            (*q(length+width,width*1.6),*q(length+width*1.5,width*.3),*q(length+width*.3,0)),
            (*q(length+width*1.5,-width*.5),*q(length+width,-width*1.6),*q(length-1,-width)),
            (*q(length*.65,-width*.5),*q(length*.3,-width*.5),*q(0,-width)),'Z']


def draw_fx(p,frame):
    c=pose(frame);e=event_state(frame);p.c.matrix=inverse_screen_matrix(frame)
    if e['x50']:
        x,y=c['shoulder_l'];head.draw_force_label(p,x-12,y-38,'x50',31,8160)
    if e['down_arrows']:
        for x,y in (c['shoulder_l'],c['shoulder_r']):
            a=(x-13,y+1);b=(x-13,y+57)
            head.draw_chalk_path(p,[*a,b,(b[0]-6,b[1]-10),b,(b[0]+5,b[1]-9)],1.35,8161+int(x))
    for i,side in enumerate(('l','r')):
        a=c['hip_'+side];b=c['knee_'+side]
        head.draw_chalk_path(p,_bone_path(a,b,5.),1.6,901+17*i)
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
