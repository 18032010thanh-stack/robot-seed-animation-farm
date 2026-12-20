"""WILLFORGE 2.5D scene parts. Use one process per shot. Coordinates in 540x960 units."""
from contextlib import contextmanager
from math import sin,cos,pi,radians
from film import race as r
P=complex

def camera(x,y=480,lead=65,emphasis=0):
    """World centre and scale. Keep emphasis zero except a story beat."""
    return x+lead,y-480,1+.36*r.sat(emphasis)

def focus(t,start,peak,hold,end):
    if not start<peak<=hold<end: raise ValueError("focus timings")
    return r.sm(t,start,peak)*(1-r.sm(t,hold,end))

def lens(cam,style='side',width=9):
    """Blender camera data, no transforms. Perspective is a separate setup."""
    if style=='side':
        cam.type='ORTHO';cam.ortho_scale=width
    else:
        cam.type='PERSP';cam.lens={'wide':32,'normal':50,'portrait':75}[style]

@contextmanager
def shot(ctx,t,view,background=True,labels=True,energy=0):
    """Caller supplies a Cairo context. No encoding or episode timeline here."""
    if not hasattr(r,'atlas'):r.assets()
    r.c=ctx;r.T=t;r.stage=-1;r.shot_energy=r.sat(energy);r.labels=[]
    r.CX,r.CY,r.ZOOM=view
    if r.ZOOM<1:raise ValueError('Do not shrink the runner')
    ctx.save()
    try:
        ctx.set_line_cap(r.C.LINE_CAP_ROUND);ctx.set_line_join(r.C.LINE_JOIN_ROUND)
        if isinstance(background,str):setting(background)
        elif background:r.background()
        ctx.translate(270,480);ctx.scale(r.ZOOM,r.ZOOM);ctx.translate(-r.CX,-480-r.CY)
        yield r
    finally:ctx.restore()
    if labels:
        ctx.save()
        try:
            for name,x,y,a in r.labels:r.txt(name,x,y,a)
        finally:ctx.restore()

def walk(x,y,distance,bag=False):
    return r.walker(x,y,distance/36,bag)
def sprint(x,y,origin=0,stride=94):
    return r.gait(x,y,stride,origin=origin)
def leap(a,b,u,height=96):
    return r.launch(a,b,r.sat(u),height)
def slide(x,y):
    hip=P(x,y-16);sh=hip-34-14j
    return hip,sh,[hip+65+12j,hip+59+9j],[sh-38+26j,sh+48-6j],[0,.15]
def swing(pivot,length,theta):
    """Return grip and angle, in radians. Positive angle swings right."""
    return pivot+length*P(sin(theta),cos(theta)),theta
def hanging(grip,u):
    u=r.sm(u)
    sh=grip+r.down(-18+35*u,53);hip=sh+r.down(-19+33*u,37)
    return hip,sh,[hip+r.flex(35+31*u,-26+22*u),hip+r.flex(-16+43*u,-49+28*u)],[grip,sh+r.swing(-35+89*u,12+100*u)],[.42,.85]
def pose_recovery(x,y,u):
    """R06 hit to sprint in local space. Follow pos separately for recoil."""
    t=24+6.52*r.sat(u)
    h,s,ft,ha,sl=r.pose6(t)
    d=P(x-r.pos(t),y-r.Y)
    return h+d,s+d,[f+d for f in ft],[a+d for a in ha],sl

def seesaw(pivot,half,angle):
    d=half*r.vec(angle)
    a,b=pivot-d,pivot+d
    r.line(a,b,14,0x37445a);r.line(a-5j,b-5j,2,r.ice);r.hub(pivot,12)
    return a,b

def bridge(anchor,length,progress):
    end=anchor+length*r.vec(-pi*.5*(1-r.sm(progress)))
    r.line(anchor,end,15,0x343641);r.line(anchor-5j,end-5j,2,r.gold);r.hub(anchor,9)
    return end

def hammer(pivot,length,angle):
    q,_=swing(pivot,length,angle)
    r.wire(pivot,q,7);r.hub(pivot)
    r.c.save();r.c.translate(*r.xy(q));r.c.rotate(-angle)
    r.plate(-40,-27,80,54,0x394056)
    for side in (-1,1):r.beam(P(side*36,-21),P(side*36,21),r.red,3)
    r.hub(0j,12);r.c.restore()
    return q

def belt(left,right,y,distance):
    r.deck(left,right,y,True)
    for i in range(int((right-left)/39)+1):
        x=left+distance%39+39*i
        if x<=right:r.line(P(x-4,y+8),P(x,y+4),1.5,r.gold)
def trail(p,t,amount=5):
    for i in range(amount):
        u=(t*3.6+i*.23)%1
        a=p-33-117*u+1j*(i*15-16)
        r.line(a,a-26,1.2,r.ice,(1-u)*.67)

def seconds(raw_frame,fps=60,speed=1.5):
    return raw_frame/(fps*speed)

def setting(world):
    """Draw a parallax backdrop in logical screen space. Pass the world name to shot."""
    palettes={
      'cảng đêm':(0x081326,0x22445c,0xffac48,'dock'),
      'mỏ đá':(0x1a131d,0x483439,0xffbb5c,'rock'),
      'tháp kính':(0x060c20,0x1a3547,0x98dfff,'glass'),
      'ga tàu':(0x131421,0x2c3040,0xff7949,'station'),
      'xưởng đúc':(0x110d17,0x52261e,0xff782d,'foundry'),
      'đập tràn':(0x081625,0x193f4e,0x72edff,'water'),
      'nhà máy điện':(0x120f22,0x2c2843,0xb291ff,'power'),
      'cầu treo':(0x091525,0x32405a,0xffe599,'bridge'),
      'hầm hàng':(0x10101a,0x333037,0xebac69,'vault')}
    top,low,lamp,style=palettes[world]
    r.rect(0,0,540,960,r.grad(0,0,0,960,top,low))
    for j in range(-1,7):
        x=j*112-(r.CX*.12)%112
        r.rect(x,260+93*sin((j+int(r.CX*.12//112))*4),97,850,top,.64)
    for j in range(-1,5):
        x=j*212-(r.CX*.31)%212
        r.rect(x,0,14,960,top,.75)
        if style=='dock':
            r.line(P(x,165),P(x+199,118),10,top);r.line(P(x+131,132),P(x+131,412),2,top)
            r.rect(x+91,412,80,48,low,.52)
        elif style=='rock':
            r.poly([P(x,960),P(x+47,451),P(x+138,604),P(x+226,960)],top)
        elif style=='glass':
            for i in range(10):r.line(P(x,96*i),P(x+210,96*i),1,lamp,.11)
        elif style=='station':
            r.curve(P(x,412),P(x,73),P(x+212,73),P(x+212,412),15,top)
        elif style=='foundry':
            r.rect(x+30,410,126,550,top);r.glow(P(x+93,830),170,lamp,.43)
        elif style=='water':
            for i in range(14):
                y=(r.T*127+i*67)%980
                r.line(P(x+24+i*8,y),P(x+24+i*8,y+98),4,lamp,.08)
        elif style=='power':
            for i in range(4):r.line(P(x,240*i),P(x+212,240*i+240),5,top)
        elif style=='bridge':
            r.curve(P(x,72),P(x+43,341),P(x+170,341),P(x+212,72),6,top)
            for i in range(1,5):r.line(P(x+i*42,68+201*4*i*(5-i)/25),P(x+i*42,482),2,top)
        else:
            for i in range(4):r.plate(x+23,172*i+131,163,145,top,15)
        r.glow(P(x+7,145),29,lamp,.25);r.dot(P(x+7,145),2.2,lamp)
