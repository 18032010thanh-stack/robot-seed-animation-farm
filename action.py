"""Shot list, character animation, overscan moves and editorial transitions."""
from edit import *
from PIL import ImageEnhance, ImageChops
import json,random,sys
import ink
from pathlib import Path
title="GUY'S DREAM GARAGE:"
markers=[('Two',0),('No',17),('Three',43),('No again',65),('One',90),('Yes',121),('Boxes',149),('Clear',181),('Ratchet',205),('Lift',234),('Question',261),('Yeah',317),('Button',348),('Per floor',374),('B1',397),('Front axle',445),('B2',471),('B3',499),('Mine',525),('Toss',554),('Catch',581),('No way',623)]
@functools.lru_cache(9)
def plate(key,blur=0):
    im=Image.open('plates/'+key+'.png').convert('RGB')
    if blur:im=im.filter(ImageFilter.GaussianBlur(blur))
    return im
def sub(f):
    for a,b,s in [(18,26,'Nah'),(26,42,'too small'),(66,89,'still too small'),(124,148,'Perfect!'),(262,272,'Bro'),(272,287,'you can only fit'),(287,303,'ONE car'),(303,317,'in there!'),(323,346,'Yeah'),(375,397,'Per floor.'),(525,553,"Which one's mine?"),(589,622,'The whole floor.'),(626,648,'NO WAY!')]:
        if a<=f<b:return s
def blink(f,*values):
    return max([sat(1-abs(f-v)*.65) for v in values] or [0])
def jaw(f):
    x=phon.get(str(f),0)
    return min(.89,.81*x+.12*phon.get(str(f-1),0)+.11*phon.get(str(f+1),0))
def shadow(x,y,s):
    for i in range(10):
        el(x-35*s,y-5*s,(195-i*11)*s,(31-1.65*i)*s,'170f180b')
    for side in [-1,1]:el(x+90*s*side,y-3*s,69*s,14*s,'190e1766')
def speed(f,amp=1):
    r=random.Random(f//2)
    for j in range(27):
        ang=r.uniform(0,tau);scale=hypot(sin(ang)*435,cos(ang)*247)
        a=scale*r.uniform(.56,1.4);b=a+r.uniform(80,280)
        push(270,462,ang)
        p(f'M{a} 0 L{b} {r.uniform(1,6)*amp} {b} -1Z','fff8e090')
        pop()
def frame_wash(im,k,c=(255,243,217)):
    return Image.blend(im,Image.new('RGB',im.size,c),sat(k)) if k>0 else im
def sweep_cut(im,f):
    for k in (17,43,65,90,121,149,181,205,234,261,317,348,374,397,445,471,499,525,554,581,623):
        if f==k-1 or f==k:
            dx=-1 if k in [43,90,261,525] else 1
            a=im.copy()
            for i in range(1,5):
                a=Image.blend(a,ImageChops.offset(im,dx*i*(9 if f<k else 3),0),1/(1+i))
            return a
    return im
def walkaway(f):
    keyframe='double' if f<17 else 'triple' if f<65 else 'shed'
    u=(f if f<17 else f-43 if f<65 else f-90)
    z=1.025+.056*ease(u/18)
    img=pan(plate(keyframe),z,10*sin(u*.13),-8)
    begin()
    if f<90:
        s=.67 if f<17 else .503
        x=89 if f<17 else 413
        feet=523+sin(u*.21)*4+s*845
        shadow(x+sin(u*.124)*7,feet,s)
        actor(x+sin(u*.124)*7,feet-s*845,s,f,'back','back',lean=.042*sin(u*.19),tilt=.071*sin(u*.182))
    else:
        actor(91-.6*u,660+u*2,.448,f,'back','back',lean=.06,tilt=-.08+.12*ease(u/10))
        for x,y in [(144,377),(398,409),(305,289)]:
            a=.98*max(0,sin((u-6-x%5)*.178))
            if a:
                push(x,y,.056*u,a)
                p('M0 -26 L4 -4 19 0 4 4 0 26 -4 4 -19 0 -4 -4Z','fff5bd');pop()
    return comp(img)
def hero(f):
    bg=plate('lawn',14)
    begin()
    if f<43:
        t=f-17;h=key(t,(0,-14),(5,5),(11,-6),(16,9),(24,0))
        actor(301+4*sin(t*.201),443+h,1.123,f,'cross','doubt' if t<4 or t>=23 else 'shut',jaw(f),turn=-.34+.15*sin(t*.24),brow=4*sin(t*.288),tilt=.048+.105*sin(t*.214),lean=.03)
    elif f<90:
        t=f-65
        a=key(t,(0,-.72),(5,.48),(10,.27),(15,.61),(22,.15))
        actor(272+sin(t*.22)*4,441+sin(t*.36)*6,1.097,f,'offer','squint' if t<20 else 'doubt',jaw(f),turn=-.43+.19*sin(t*.34),tilt=.058+.063*sin(t*.33),gesture=a,brow=5*sin(t*.21),blink=blink(t,10))
    else:
        t=f-121;z=key(t,(0,.83),(5,1.056),(11,.979),(19,1.02),(24,1.09),(27,1.45))
        actor(269,426+sin(.43*t)*4,z,f,'idle','wow' if t<7 else 'beam',jaw(f),turn=-.12+ease(t/9)*.16,tilt=-.058*sin(t*.232),look=key(t,(0,-1),(4,-1),(8,1),(15,0)),brow=5,blink=blink(t,8,23))
        if t>23:speed(f)
    return comp(pan(bg,1.066+.034*sin(f*.13),sin(f*.12)*10,10))
def tool(f):
    t=f-205;z=1+.05*sin(.17*t)
    bg=pan(plate('work0',12),1.81,.5,-15)
    begin()
    # The wrench is bolted to a vertical steel lift post.
    p('M84 -30 L416 -30 404 984 87 984Z','424650',8)
    p('M109 -30 L133 -30 130 987 112 987Z','717580')
    p('M363 -30 L394 -30 386 987 363 987Z','222432')
    for i in range(11):
        y1=i*103+39
        for x1 in (154,338):el(x1,y1,9,9,'191a20',2,'5a5e69')
    p('M141 406 L349 406 349 716 141 716Z','777982',6)
    for j in (0,1):
        for x1 in (165,326):el(x1,439+249*j,9,9,'393a40',2)
    for j in range(5):
        push(161+j*37,325,-.44)
        p('M-17 -28 L5 -28 5 25 -17 25Z','efb332')
        pop()
    # steel drive and articulated grip
    push(245,568,0,z)
    el(-9,12,94,92,'07081465')
    el(0,0,89,89,'454451',7)
    el(0,0,77,77,'a3a2a5',5)
    for j in range(8):
        push(0,0,j*pi/4);el(0,-62,6,6,'343345',1);pop()
    p('M-33 -19 L0 -39 33 -19 33 19 0 39 -33 19Z','484959',5)
    a=-.96+.53*cos(t*pi/4)
    push(0,0,a)
    p('M-21 -26 L210 -20 211 19 -23 25Z','aaacb1',5)
    line((22,-14),(193,-11),6,'f4f0de')
    line((22,14),(193,12),4,'555563')
    el(0,0,38,38,'c7c8ce',5);el(0,0,21,21,'505260',3)
    p('M-6 -11 L12 0 -6 11Z','e6ae34')
    line((138,0),(266,0),52,K);line((138,0),(266,0),40,'303139')
    pop()
    hx=200*cos(a);hy=200*sin(a)
    arm((332,313),(271,125),(hx+16,hy+19),1,False,None,0)
    hand(hx+14,hy+33,-.32,'grip',1,False,1.39)
    if t%8 in [3,4]:
        for j in range(7):
            push(0,0,j*.53+t)
            line((92,0),(125+19*(j%3),0),3,'ffe2a1')
            pop()
    pop()
    return comp(bg)
def work(f):
    if 205<=f<234:return tool(f)
    k=2 if f<181 else 1 if f<205 else 0
    t=f-(149 if k==2 else 181 if k else 234)
    bg=pan(plate('work'+str(k)),1.022+.016*sin(t*.19),0,3)
    begin()
    if f<166:
        x=79+10*t;scale=.344-.0064*t;y=906-t*9.25
        shadow(x,y,scale)
        actor(x,y-scale*810,scale,t,'run','back',phase=t*.72,lean=.1)
    elif f<205:
        j=(f-166)/(15 if k==2 else 24);right=1 if k==2 else -1
        x=(244+355*j) if k==2 else 534-j*610
        s=.287+.034*j;feet=(759+49*j) if k==2 else (781-21*j)
        shadow(x,feet,s)
        y=feet-s*(806+18*abs(sin(t*.82)))
        actor(x,y,s,f,'run','effort',turn=right*.68,tilt=-right*.16,phase=t*.83,lean=right*.034,arms=[((-141,256),(-126,269),None,0),((141,256),(126,269),None,0)])
        push(x,y,0,s)
        p('M-140 100 L123 100 134 303 -136 315Z','b58351',7)
        p('M-25 101 L18 101 23 304 -21 307Z','d4a66f')
        p('M-102 243 L-86 219 -70 243 -82 243 -82 279 -90 279 -90 243Z','5d3b2a')
        for i in (-1,1):
            arm((98*i,151),(141*i,256),(118*i,276),i,False,'grip',-i*.78)
        pop()
    else:
        s=.211;x=417+ease(t/19)*34;feet=587+t*1.03
        shadow(x,feet,s)
        actor(x,feet-s*845,s,f,'present' if t>6 else 'idle','beam',turn=-.56,gesture=sin(t*.24))
        for side in [-1,1]:
            for j in range(3):
                push(270+side*(115+j*16),578+j*29,0,.72*abs(sin(t*.21-j)))
                p('M0 -21 Q2 0 14 0 Q1 1 0 21 Q-1 2 -14 0 Q0 -2 0 -21Z','fff9d9')
                pop()
    return frame_wash(comp(bg),.28*max(0,1-t/3))
def debate(f):
    t=f-261
    begin()
    actor(413+3*sin(t*.141),476+.9*sin(t*.08),.644,f,'lean','smug',turn=-.78,tilt=-.11+.04*sin(t*.21),blink=blink(t,16,48),lean=.033)
    z=key(t,(0,.05),(9,.49),(20,.68),(27,1),(43,.88),(54,.58))
    e=key(t,(0,0),(7,1),(23,.79),(31,1),(48,.66),(54,.43))
    x=125+9*z;y=465+5*sin(t*.31)
    a=[((-147,299),(-109+148*e,399-128*e),"palm",.11+e*.922),((116,267),(119+103*z,398-258*z),'palm' if t<24 or t>44 else 'point',.12+.52*z)]
    actor(x,y,.671,f,'ask','doubt' if t<11 else 'squint',jaw(f),turn=.92+.09*sin(t*.27),tilt=.16-.22*z,lean=.05,g=True,arms=a,brow=8*sin(.28*t),blink=blink(t,9,42))
    push(x,y,0,.671)
    arm((-96,155),(-147,299),(-109+148*e,399-128*e),-1,True,'palm',.11+e*.922)
    pop()
    bg=pan(plate('shutter',2),1.019+.039*ease(t/54),4,0).copy()
    fg=finish();shade=fg.getchannel('A').point(lambda a:int(a*.24)).filter(ImageFilter.GaussianBlur(15))
    bg.paste(Image.new('RGB',fg.size,(24,20,25)),(27,11),shade)
    bg.paste(fg,(0,0),fg);return bg
def reply(f):
    t=f-317
    begin()
    if f<348:
        actor(298+6*sin(t*.22),438+key(t,(0,2),(7,0),(11,20),(19,-6),(26,3)),1.103,f,'idle','smug' if t<6 or t>21 else 'shut',jaw(f),turn=-.6+.39*ease(t/24),tilt=-.073+.083*sin(t*.277),blink=blink(t,23))
    else:
        a=(f-374)/22
        actor(260,459+9*sin(a*7),1.352+.15*a,f,'idle','smug' if f<378 else 'smile',jaw(f),turn=-.3+.27*a,tilt=-.12+.173*a,look=-1+a,brow=5+4*cos(8*a),blink=blink(f,392))
    return comp(pan(plate('shutter',16),1.39,-66,0))
def button(f):
    t=f-348
    z=key(t,(0,0),(6,.644),(10,.923),(12,1),(15,1),(22,.4),(25,.15))
    im=plate('panel').copy()
    x,y=252,683
    if t>=12:
        begin();el(x,y,71,71,'ffac3c66')
        light=finish().filter(ImageFilter.GaussianBlur(24));im.paste(light,(0,0),light)
    begin()
    a=-.315
    u=x+64*(1-z)+48;v=y+270*(1-z)+100
    arm((538,1100),(427,949),(u,v),1,False,None,0)
    hand(u,v,a,'point',1,False,1.42)
    return comp(im)
def basement(f):
    i=1 if f<471 else 2 if f<499 else 3
    start=[0,397,471,499][i]
    t=f-start
    bg=plate('detail1' if 445<=f<=470 else 'floor'+str(i))
    if 445<=f<=470:
        im=pan(bg,1.12,round(51*cos((f-445)*.128)),0)
    else:
        q=ease(t/(46 if i==1 else 24))
        im=pan(bg,1.003+(.098 if i==1 else .08)*q,(1 if i==1 else -1)*q*21,-14*q)
    if t<7:
        q=ease((t+1)/7)
        prev=plate('work0' if i==1 else ('detail1' if i==2 else 'floor2'))
        dx=round(1970*q)
        temp=Image.new('RGB',im.size,'#18191c')
        temp.paste(prev,(0,-dx));temp.paste(im,(0,1970-dx))
        dd=ImageDraw.Draw(temp)
        for m,c in [(0,'#4d505c'),(5,'#82858c'),(42,'#090b13')]:
            dd.line((0,1920-dx+m,1080,1920-dx+m),c,width=6)
        im=temp
        if t in [1,2,3,4]:im=im.resize((1080,85),Image.Resampling.BILINEAR).resize((1080,1920),Image.Resampling.BILINEAR)
    if 404<=f<428:
        begin()
        for j,x in enumerate([75,466]):
            y=708+ease((f-404)/24)*306
            actor(x,y,.568,f,'back','back',g=(j==1),tilt=(-1)**j*.099)
        im=comp(im)
    if i==1 and t in (7,8):im=frame_wash(im,.2*(9-t))
    return im
def keythrow(f):
    t=f-554;q=t/26
    im=pan(plate('floor3',23),1.225,round(83-168*q),17)
    begin()
    x=441-328*q;y=664-229*4*q*(1-q)-9*q
    size=168+267*sin(pi*q)
    depart=ease(t/8);arrive=ease((t-18)/8)
    if t<10:
        u=476+93*depart;v=735+255*depart
        arm((562,974),(543,866),(u,v),1,False,'palm',-.81)
    if t>=17:
        u=-21+127*arrive;v=907-166*arrive
        arm((-90,842),(26,822),(u,v),-1,True,'palm',.27)
    im=comp(im)
    k=Image.open('plates/fob%02d.png'%t).convert('RGBA').resize((round(size),round(size)),Image.Resampling.LANCZOS)
    im.paste(k,(round(x*2-size/2),round(y*2-size/2)),k)
    return im
def gift(f):
    begin()
    if f<554:
        t=f-525
        a=key(t,(0,-.6),(5,.27),(14,.06),(26,.255))
        actor(264,447+7*sin(t*.35),1.014,f,'shrug','gasp' if t<6 else 'wow',jaw(f),turn=.71-.39*ease(t/11),tilt=-.068+.153*ease(t/18),look=.89,blink=blink(t,8),brow=5+6*sin(.133*t),g=True,gesture=a)
        return comp(pan(plate('floor3',17),1.28,22,0))
    t=f-581
    if f<623:
        a=ease(t/7)
        x=136+sin(t*.133)*4
        y=477+4*sin(t*.33)
        z=key(t,(0,1),(7,.63),(18,.62),(24,1),(41,1))
        actor(411,480+4*sin(t*.279),.683,f,'idle','smug' if t<6 or t>34 else 'smile',jaw(f),turn=-.786,tilt=-.06+.057*sin(t*.21),look=-.81,gesture=.18-.68*a,brow=3*sin(.351*t))
        b=(126+39*z,159+61*z)
        actor(x,y,.701,f,'idle','wow' if t<26 else 'gasp',.66*ease((t-24)/7),turn=.66-.42*z,tilt=.14-.15*z,look=.67,g=True,blink=blink(t,18),arms=[((-132,294),(-140,398),'hang',.11),((136,277),b,'grip',.25)])
        im=comp(pan(plate('floor3',4),1.029+.028*a,0,0))
        k=Image.open('plates/fob00.png').convert('RGBA').resize((135,135),Image.Resampling.LANCZOS)
        im.paste(k,(int(2*(x+b[0]*.701)-52),int(2*(y+b[1]*.701)-184)),k)
        return im
    t=f-623
    rise=sin(t*.27)*8-34*sin(pi*t/25)
    z=.971+.165*ease(t/8)
    actor(258,436+rise,z,f,'head','beam' if t<11 else 'shut',jaw(f),turn=.07+.113*sin(t*.28),tilt=.106*sin(t*.278),g=True,brow=6)
    if t<14:speed(f,.68)
    return comp(pan(plate('floor3',11),1.233,9,0))
def draw(f):
    if f<17 or 43<=f<65 or 90<=f<121:im=walkaway(f)
    elif f<149:im=hero(f)
    elif f<261:im=work(f)
    elif f<317:im=debate(f)
    elif f<348 or 374<=f<397:im=reply(f)
    elif f<374:im=button(f)
    elif f<525:im=basement(f)
    elif 554<=f<581:im=keythrow(f)
    else:im=gift(f)
    if f not in (316,317,525,553,554,580,581):im=sweep_cut(im,f)
    if f in [90,121,149,581,623]:im=frame_wash(im,.26)
    if f>643:im=frame_wash(im,.105*(f-643))
    return titlecard(im,title,sub(f))
samples=[7,29,54,76,109,134,154,172,191,210,221,243,267,279,295,330,350,360,382,408,431,454,486,512,539,557,567,579,591,605,638]
if __name__=='__main__':
    assert os.environ.get('GITHUB_ACTIONS')=='true'
    phon=json.load(open('export/jaw.json'))
    os.makedirs('proof',exist_ok=True)
    film=Film('export/picture.mp4',14)
    for f in range(648):
        im=draw(f)
        if f in samples:
            print('Check',f,flush=True)
            im.save('proof/f%03d.jpg'%f,quality=90)
        film.write(im)
    film.close()
