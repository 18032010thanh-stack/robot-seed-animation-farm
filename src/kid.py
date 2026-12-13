"""Gravity 60 — hand-built character controls; 100 drawing units per head.
Public kid() coordinates are head-centred except pose='feet' (ankle detail).
Dusk, cool, warm and mono palettes correspond to distinct lighting cues.
This module only reads drawing parameters. It has no media sources.
"""
from math import sin,cos,pi,tau,radians,atan2,hypot
import cairocffi as cairo
from ink import lin,rad,line,poly,ell,rect,glow,color
def mix(a,b,q):
    return a+(b-a)*q
def tween(a,b,q):
    return [tuple(mix(x,y,q) for x,y in zip(l,r)) for l,r in zip(a,b)]
# ink, warm, diffuse, shadow, rim, detail, trouser, fold
swatches={
 'dusk':('151025','f4dfd1','c4c2d3','a19bb9','ffd08a','84789a','897e74','535061'),
 'night':('141021','ffdaac','9ba7b4','737489','ffc272','736e84','69625d','393944'),
 'cool':('15122a','fff9f7','dadcef','a6a3c7','ffedcc','8584a4','898b96','515364'),
 'warm':('161027','f5dfd4','c6c0d1','a19ab6','fdc287','8c809b','79716d','4f4856'),
 'mono':('353539','e7e6e5','cfcecb','a8a7a4','f5f2e8','94918e','696768','464447')
}
class Puppet:
    def __init__(s,c,h,pose,face,turn,t,kw):
        s.c=c;s.h=h;s.pose=pose;s.face=face;s.t=t;s.kw=kw
        s.u=max(-1,min(turn,1))
        s.b=kw.get('body',s.u);s.q=abs(s.b)
        s.l=kw.get('light','mono' if pose=='mug' else 'warm' if pose in ('prone','baby') else 'cool' if pose in ('back','top') else 'dusk')
        s.i,s.w,s.d,s.sh,s.r,s.f,s.p,s.v=swatches.get(s.l,swatches['dusk'])
        s.out=min(3.35,max(2.1,2.54+20/h))
        s.skin=lin(-55,67,47,111,s.w,s.d if s.l=='night' else 'ded6dc' if s.l=='dusk' else s.d,s.d)
        s.tr=lin(-31,0,32,0,s.p,s.p,s.v)
        s.phase=kw.get('step',t*1.6)
    def a(s,path,fill=None,width=0,stroke=None):
        poly(s.c,path,fill,stroke or s.i,width)
    def dline(s,path,w=1.2,col=None):
        line(s.c,path,col or s.f,w)
    def head(s):
        c=s.c;i=s.i;u=s.u;at=abs(u);l=s.l;face=s.face;pose=s.pose;k=s.kw;ol=s.out
        c.save()
        c.rotate(radians(k.get('tilt',0)))
        # tiny curl, outlined with a deep aubergine core
        c.save(); c.translate(5.2*u,-48.3)
        c.rotate(.018*sin(5*s.t)+.09*u)
        if k.get('curl',-1 if u<-.1 or pose in ('back','block') else 1)<0:c.scale(-1,1)
        curl=[(0,0),(-1,-16,10.5,-22,16,-14),(21.2,-6,12,-2,8,-8)]
        s.dline(curl,5.8,i);s.dline(curl,3.15,'241a31' if l!='mono' else '454546');c.restore()
        r=49.65
        if l=='night':
            base=rad(16,10,72,'8e9cab','95a2ae','a2abb6','e8c6a5','ffe7bb')
        elif l=='warm':
            base=lin(-42,-15,46,10,'eadce1','c9c3d3','c8c3d1','eedfe1')
        elif l=='cool':
            base=lin(-30,-24,23,23,'fcfaff','eeedf6','dcddef')
        elif l=='mono':
            base=lin(-30,-24,23,23,s.w,s.d)
        else:
            base=lin(-36,-27,15,22,'f7e3d2','e8d9d4','d5cfd6','c2c1d2')
        ell(c,0,0,r,r,s.sh)
        c.save();c.arc(0,0,r,0,tau);c.clip()
        if l=='warm':
            ell(c,0,13,50.6,49.5,base)
        elif l=='cool' and pose!='back':
            ell(c,-8,-11,52.5,51.8,base)
        else:
            ell(c,-10,-10,51.0,50.1,base)
        if l=='warm':
            for side in [-1,1]:
                c.save();c.scale(side,1)
                s.dline([(15,46.3),(28,42,39,33,45,19)],1.7,lin(16,37,45,22,s.r,s.r+'11'));c.restore()
        elif l not in ('cool','mono'):
            s.dline([(-46.5,12),(-55,-18,-29,-51,1.4,-47.6)],1.55,lin(-25,10,-26,-24,s.r+'25',s.r+'ee'))
            s.dline([(-46,12),(-55,-18,-29,-51,1.4,-47)],4,lin(-25,9,-26,-24,s.r+'00',s.r+'40'))
        c.restore()
        ell(c,0,0,r,r,None,i,ol+.18)
        if pose in ('back','top') or face=='back':
            c.restore();return
        # wrap expression around the head cylinder
        xo=u*38.7; eyeY=k.get('lookY',-2.35)
        eyeGap=16.6-5.45*at**2
        closed=face in ('closed','sleep','blink')
        blink=max(0,min(1,k.get('blink',1 if closed else 0)))
        joy=face in ('smile','happy','open','wide')
        cheek=face in ('smile','happy','smirk','grin','smug')
        sly=face in ('angry','smirk','smug','grin','determined')
        c.save();c.arc(0,0,48.35,0,tau);c.clip()
        for side in (-1,1):
            far=max(0,side*u)**2
            ex=xo+side*eyeGap;ey=eyeY
            ew=4.96*(1-.6*far)
            eh=7.48
            c.save();c.translate(ex,ey)
            # lifts one brow while the other accentuates the gesture
            bw=ew*1.48
            by=-14.5+(0 if joy else 1.0 if sly else -1.35)
            bd=(-2.35*side if face=='angry' else (.38*side if sly else 1.2*side if pose=='block' else .24*side))
            s.dline([(-bw,by-bd),(-bw*.32,by-1.05,bw*.2,by-.91,bw,by+bd)],2.92,i)
            if far>.87: c.restore();continue
            if blink>=.89:
                s.dline([(-ew*1.22,0),(-ew*.33,2.2,ew*.5,2.2,ew*1.24,-.1)],2.35,i)
            else:
                # clipped upper lid
                ylid=(-9.1 if joy else -5.6 if sly else -2.7)*(1-blink)+5.7*blink
                slope=-side*(1.6 if face=='angry' else 1.1 if sly else 0)
                c.save();c.move_to(-9,ylid-slope);c.line_to(9,ylid+slope);c.line_to(9,11);c.line_to(-9,11);c.close_path();c.clip()
                ell(c,0,0,ew,eh,i)
                if joy or sly or pose=='block':
                    ell(c,ew*.31,-2.48,1.55*ew/5,1.52,'fff7e6')
                c.restore()
                if not joy or blink>.01:
                    s.dline([(-ew*1.11,ylid-slope),(ew*1.13,ylid+slope)],2.23,i)
            c.restore()
        c.translate(xo,17)
        mw=(7.7-2.45*at**2) if cheek else 5.1
        amount=k.get('mouth',.72 if face in ('talk','talking','o') else 0)
        if amount>.08:
            a=amount
            s.a([(-6,-1),(-4,-3.2*a,2,-3.4*a,6,-1),(2,10*a,-2,10*a,-6,-1)],'33172a',1.92)
            ell(c,0,4.44*a,2.9,1.44*a,'b15b64')
        elif cheek:
            s.dline([(-mw,-.5),(-mw*.56,3.8,mw*.42,4.2,mw,-.5)],2.42,i)
        else:s.dline([(-4.35,0),(5.6,0)],2.32,i)
        c.restore()
        if l not in ('mono','cool','warm','night') and at>.7:
            glow(c,45*(1 if u>0 else -1),-6,10,s.r,.33)
        c.restore()
    def torso(s):
        c=s.c;k=s.kw;b=s.b;q=s.q;ol=s.out
        c.save()
        # three-quarter to side turn
        c.scale(1-.38*q**2,1)
        s.a([(-17,39),(-16,54,-15,54,-25,58),(-35,61,-46,61,-49,69),(-49,73,-44,80,-43,83),(-33,109,-29,121,-31,154),(31,155),(29,121,36,107,43,82),(49,76,48,66,43,64),(35,60,27,60,19,56),(15,54,16,47,16,39)],s.skin,ol)
        s.a([(-15.5,44),(-15,52),(15.4,55),(15,42)],s.sh+'bf')
        s.a([(12,46),(15,59),(26,62),(35,63,38,69,33,87),(29,103,23,123,24,152),(30,152),(29,116,39,92,43,79),(48,68),(25,60),(16,56,15,53,15,46)],s.sh+'b9')
        if s.l not in ('cool','mono','warm'):
            s.dline([(-14.9,48),(-14.4,55,-15,56,-21,58),(-35,62),(-40,63,-47,64,-46,70)],1.64,s.r+'cf')
            s.dline([(-41,82),(-34,102,-27,124,-29,148)],1.05,s.r+'ba')
        if s.l=='warm':
            s.a([(-45,69),(-39,60,-17,60,-15,52),(-10,55,14,55,16,54),(26,60,37,60,41,65),(15,61,-31,61,-45,69)],s.sh+'a0')
        c.save();c.translate(20*b,0);c.scale(1-.69*q*q,1)
        if s.pose=='back':
            s.dline([(1,54),(5,88,7,112,1,150)],.56,s.f+'ab')
            for d in [-1,1]:
                c.save();c.scale(d,1);s.dline([(27,72),(17,76,13,82,13,91)],.88,s.f);c.restore()
        else:
            for d in [-1,1]:
                c.save();c.scale(d,1)
                if b*d<.79:
                    s.dline([(5,70),(12,67,17,66,23,67)],1.31,s.f)
                    s.dline([(4,97),(17,102,23,101,31,93)],.96,s.f+'c0')
                    s.dline([(15,126),(22,141),(23,150)],.73,s.f+'82')
                    for j in [0,5]:s.dline([(19,107+j),(26,110+j)],.64,s.f+'a1')
                c.restore()
            s.dline([(0,85),(.7,93,0,96,0,103)],.7,s.f+'99')
            s.dline([(-1.8,136),(0,138),(1.8,136)],1.1,s.f)
        c.restore();c.restore()
    def foot(s,d,profile):
        c=s.c;ol=s.out
        c.save();c.scale(d,1)
        if profile>.42:
            c.scale(.7+.30*profile,1)
            s.a([(-6,-7),(6,-6),(6,3),(9,6,22,7,29,9),(32,10,32,15,29,16),(20,18,-2,17,-12,16),(-16,14,-12,5,-6,3)],s.skin,ol)
            s.a([(-10,6),(-9,15,-6,12,29,14),(30,15,-1,16,-11,15)],s.sh)
            s.a([(-5,0),(5,-2),(4,5,1,8,-6,8),(-3,5)],s.sh+'bb')
            s.dline([(-6,-2),(-6,4)],1.75,s.i)
            s.dline([(6,-2),(6,4)],1.75,s.i)
            if d<0:s.dline([(6.9,-3),(7.4,3),(10,6,23,8,29,10)],1.15,s.r)
            for j in range(3):s.dline([(17+j*3.8,15.3),(15+j*3.8,12.9)],1.2,s.f)
            s.dline([(17,8),(22,10)],1.24,s.f)
        else:
            s.a([(-6,-8),(6,-8),(7,5),(9,8,14,11,11,16),(8,18,-6,18,-8,16),(-10,14,-7,9,-6,5)],s.skin,ol)
            s.a([(-5,-3),(6,-3),(6,8),(-1,4),(-5,7)],s.sh)
            for j in range(4):s.dline([(10-2.8*j,16),(8.7-2.8*j,13)],.82,s.f)
        c.restore()
    def leg(s,d,profile=False,shift=0):
        c=s.c;ol=s.out
        c.save()
        # x offset, normalisation of screen-space projected stride
        x=d*(16-13*profile)
        c.translate(x,163)
        if s.pose in ('block','swing'):c.rotate(-d*.25)
        alt=s.kw.get('bend',0)
        if s.pose=='walk':
            a=sin(s.phase*tau)*d
            c.scale(1,1-.23*max(0,a))
        if s.pose=='reach' and not s.kw.get('fist',True):c.transform(cairo.Matrix(1,0,.1,1,0,0))
        if s.pose=='hang' and profile>.32:alt+=13*s.b
        c.translate(shift,0)
        c.save()
        c.translate(3*d,127)
        side=d if profile<.43 else (-1 if s.b<0 else 1)
        if s.pose=='hang':c.rotate(-.1*d)
        s.foot(side,profile)
        c.restore()
        # trousers, hem, knee seams and two-tone occlusion
        s.a([(-16,-6),(14,-6),(12+alt,58),(15,122),(15,131,6,131,0,131),(-10,131,-11,130,-12,126),(-13+alt,61)],lin(-14,0,10,0,s.p,s.p,s.p,s.v),ol)
        s.a([(9,-1),(12,-2),(11+alt,58),(14,122),(12,130,-5,131,-11,125),(8,125),(7+alt,62)],s.v+'cd')
        if s.l!='cool' and (d<0 or s.pose=='feet'):
            s.dline([(-14,0),(-11+alt,63),(-10,124)],1.07,s.r+'db')
        s.dline([(-11+alt,49),(1+alt,52)],1.45,s.v)
        s.dline([(-11+alt,57),(-5+alt,58),(4+alt,62)],1.33,s.v)
        s.dline([(-3+alt,58),(4+alt,55),(11+alt,54)],1.44,s.v)
        c.set_dash([3.5,2.5]);s.dline([(-10,123),(-4,126,6,126,12,122)],1.04,'383544ab');c.set_dash([])
        c.restore()
    def legs(s):
        c=s.c
        profile=s.q**2
        if s.pose=='reach' and not s.kw.get('fist',True):profile=.72
        s.leg(1,profile);s.leg(-1,profile)
        c.save();c.scale(1-.22*profile,1)
        s.a([(-29,150),(-7,153,12,153,30,150),(33,171),(-33,171)],s.tr,s.out)
        s.a([(-31,166),(23,166),(27,166,28,161,27,153),(30,152),(32,172),(-31,171)],s.v+'cb')
        s.dline([(-31,171),(-6,172,10,173,31,171)],1.3,s.v)
        s.dline([(-29,156),(-14,159,20,159,29,156)],1.35,s.v)
        c.save();c.translate(12*s.b,0)
        s.dline([(-4,152),(-4,159),(-2,165)],1.04,s.v)
        if s.pose!='back':
            for side in (-1,1):
                if side*s.b<.8:
                    s.dline([(16*side,152),(17*side,158),(26*side,168)],1.32,s.i)
                    c.save();c.translate(24*side,157);c.rotate(side*.54);ell(c,0,0,4.1,6.7,s.p,s.v,1.3);c.restore()
        c.restore();c.restore()
    def band(s,x,y,r=-.31):
        c=s.c;c.save();c.translate(x,y);c.rotate(r)
        s.a([(-12,-7),(-3,-4,4,-4,12,-7),(12,5),(6,9,-4,9,-12,5)],lin(-12,0,13,0,'b39d89','a19791','696572','3f3a4b'),1.94)
        for x in range(-9,11,4):
            s.dline([(x,-2),(x-1,0,x+2,2,x,4)],1.66,'484256d1')
        s.dline([(-11,-4),(-4,-3,5,-3,10,-5)],1.06,'c1b4acaa')
        c.rotate(.12*sin(9*s.t))
        s.a([(11,0),(14,-1),(24,13),(21,13),(21,15),(18,14)],'231e34',1.3)
        ell(c,12.5,0,3.2,2.38,'a0938d',s.i,1.31)
        ell(c,13,-.55,1.14,.72,'e4ccad')
        c.restore()
    def pocket(s,side):
        c=s.c;c.save();c.scale(side,1)
        profile=s.q*s.q
        if side*s.b>0:
            c.translate(-28*profile,0);c.scale(1-.24*profile,1)
        else:
            c.translate(-51*profile,0);c.scale(1-.2*profile,1)
        ol=s.out
        path=[(35,62),(49,63,52,68,56,75),(63,88,65,95,65,99),(68,106,70,115,69,121),(67,126,60,137,52,141),(42,154),(39,158),(29,151),(40,132,40,129,51,121),(47,103,40,99,40,84),(39,80,43,71,35,62)]
        shade=lin(44,87,65,101,s.w if side<0 else s.d,s.d)
        s.a(path,shade,ol)
        s.a([(55,76),(57,86,59,100,61,107),(63,116,62,120,57,127),(43,145),(33,152),(38,156),(58,135),(68,121),(64,98)],s.sh+'bb')
        s.dline([(52,120),(55,121),(57,121)],1.09,s.i)
        s.dline([(59,126),(57,132,54,133,49,137)],1.04)
        s.dline([(48,80),(51,85,54,87,60,90)],1.24)
        s.dline([(50,99),(51,108),(54,115)],1.16)
        if side<0 and s.l!='cool':s.dline([(36,63.8),(53,65,53,75,57,80),(63,95),(67,117)],1.49,s.r)
        if side>0:s.band(53,97)
        if side*s.b>-.57:
            # hide shoulder contour at joint
            s.a([(30,61.7),(37,63,43,66,43,73),(38,79),(30,76)],shade)
        c.restore()
    def finger(s,x,y,angle,openhand=False):
        c=s.c;c.save();c.translate(x,y);c.rotate(angle)
        s.a([(-7,-7),(2,-9),(6,-8),(9,-6),(7,9),(-3,9),(-8,6)],s.skin,1.83)
        for j in range(4):
            h=-7+j*4.25
            end=(12-abs(j-1)*1.8) if openhand else (5-abs(j-1)*1.15)
            path=[(-1,h-1.5),(end,h-2.1),(end+4,h-1.7,end+3,h+2.1,end,h+2.25),(1,h+2.5)]
            s.a(path,lin(0,h-1.7,0,h+2.5,s.w,s.d,s.sh),.92)
            s.dline([(end-1,h-.8),(end+1,h-.92)],.55,s.f)
        if not openhand:
            s.a([(-7,5),(-7,-3,-6,-8,-3,-10),(2,-10),(5,-7,1,-5,-1,-5),(0,1,-1,4,-7,5)],s.skin,1.19)
        c.restore()
    def arm(s,a,b,d,band=False,hand=0,openhand=False):
        c=s.c
        pts=[a,b,d]
        for col,n in [(s.i,2*s.out),(s.d,0)]:
            s.dline([a,b],20+n,col)
            s.dline([b,d],16+n,col)
            for p in (a,b):ell(c,*p,10+n*.5,10+n*.5,col)
        s.dline([tuple(x+z for x,z in zip(A,(4,4))) for A in pts],4.25,s.sh+'c1')
        if s.l!='cool':s.dline([(A[0]-4,A[1]-4) for A in pts],2.28,s.r+'ac')
        for k,z in ((a,b),(b,d)):
            seg=hypot(z[1]-k[1],z[0]-k[0])
            c.save();c.translate(*k);c.rotate(atan2(z[1]-k[1],z[0]-k[0]))
            s.dline([(.1*seg,-3),(.33*seg,1,.43*seg,1,.69*seg,0)],1.02,s.f)
            if k==a and band:s.band(.61*seg,0,-pi/2)
            c.restore()
        s.finger(*d,hand,openhand)
    def gesture(s):
        c=s.c;k=s.kw
        if s.pose=='brush':
            q=k.get('brush',0);z=min(1, max(0,q/.24));r=max(0,(q-.69)/.31)
            el=(mix(-11,-4,z)-56*r, mix(94,70,z)+41*r)
            hand=(mix(50,65,z)-101*r,mix(62,54,z)+96*r)
            s.arm((-44,71),el,hand,hand=mix(0,-.27,z)+1.16*r,openhand=True)
        elif s.pose=='reach':
            fist=k.get('fist',True);ext=k.get('extend',1)
            x,y=k.get('_target',(-101,104) if fist else (-100,62))
            el=(-71,91 if fist else 66)
            s.arm((-41,71),(mix(-65,el[0],ext),mix(121,el[1],ext)),(mix(-34,x,ext),mix(151,y,ext)),hand=-pi+.09 if not fist else -pi*.47,openhand=not fist)
        elif s.pose=='back':
            s.arm((-38,70),(-79,97),(-90,39),hand=-pi*.54)
            s.arm((38,70),(83,97),(94,39),hand=-pi*.44)
        elif s.pose=='swing':
            default=((-.66,.26),(.77,.36)) if s.face=='back' else ((.48,.19),(.88,.41)) if s.u>.85 else ((.38,.49),(1.1,.42))
            (x,y),(u,v)=k.get('wrists',default)
            s.arm((30,69),(57,68),(u*100,v*100),hand=-pi*.34)
            s.arm((-35,71),(-56 if x<0 else 3,80),(100*x,100*y),band=x<0,hand=-pi*.42)
    def grip(s):
        c=s.c;cool=s.l=='cool'
        s.a([(-16,30),(-20,120),(18,120),(17,34)],s.d if cool else 'f6dfb5',.99)
        s.a([(-17,45),(-18,99),(-2,80,11,90,17,78),(17,43)],'8683ab')
        ell(c,0,0,49.8,49.8,'8585ae',s.i,1.05)
        if not cool:
            s.a([(-46,-20),(-42,-46,30,-68,47,-16),(51,0,48,24,38,26),(11,31,-27,12,-46,-20)],'f8dfb2')
            s.a([(45,-9),(54,-6,55,4,48,3),(42,0,43,5,47,9)],'f8dfb2')
            s.dline([(47,-9),(54,-6,55,4,49,3)],1.1,s.i)
    def block(s):
        s.legs();s.torso();s.head()
        s.arm((-40,69),(-79,30),(-71,-58),True,-pi*.55)
        if s.face=='back':s.arm((42,67),(79,29),(53,-59),False,-pi*.69)
        else:s.arm((-23,69),(-48,34),(-51,-58),False,-pi*.57)
    def draw(s):
        c=s.c;k=s.kw;pose=s.pose
        if pose=='feet':
            c.translate(0,-299)
            s.leg(-1,1,-9);s.leg(1,1,10);return
        if pose=='grip':s.grip();return
        if pose in ('prone','baby') and hasattr(s,'prone'):s.prone();return
        if pose=='block' and hasattr(s,'block'):s.block();return
        c.save();c.scale(1,k.get('stretch',1))
        n=k.get('neck',0)*100
        if n:
            s.a([(-16,30),(-16,54+n),(16,54+n),(16,30)],s.skin,s.out);c.translate(0,n)
        s.legs()
        grazing=pose in ('brush','reach')
        posed=pose in ('swing','back')
        if s.b<-.4 and not grazing and not posed:s.pocket(-1)
        if s.b>.4 and not posed:s.pocket(1)
        s.torso()
        if s.b>=-.4 and not grazing and not posed:s.pocket(-1)
        if s.b<=.4 and not posed:s.pocket(1)
        if grazing or posed:s.gesture()
        c.restore();s.head()

def kid(c,x,y,h,pose='stand',face='flat',turn=0,angle=0,t=0,**kw):
    if h<=.1:return
    c.save();c.translate(x,y);c.rotate(radians(angle));c.scale(h/100,h/100)
    c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
    if 'target' in kw and kw['target'] is not None:
        a,b=kw['target'];a-=x;b-=y;r=radians(angle)
        kw['_target']=((a*cos(r)+b*sin(r))*100/h,(-a*sin(r)+b*cos(r))*100/h)
    Puppet(c,h,pose,face,turn,t,kw).draw()
    c.restore()
