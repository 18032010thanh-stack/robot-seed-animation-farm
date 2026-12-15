"""Native bench, coins, measuring flashes and a sleeve/hand placement gesture.

The complete original 42-frame shot was inspected. Paths and numeric timing are
reconstruction data; no source pixels enter Blender. This remains a candidate.
"""
import importlib.util,math,random
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('coins_native_painter',ROOT/'origin_home_r01/environment.py')
E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
INK='#211d2b'
BEAM=[.003,.975,.978,.035,.003,.956,.818,.035,.035,.969,.009,.009,1,1,.019,.019,1,.984,1,.066,.038,.984,.959,.987,.031,.060,.296,.947,.028,.028,.025,.783,.780,.792,.013,.280,.764,.789,.016,.019,.774,.764]

def camera(frame,x,y):
    t=(frame-7744)/41;s=1+.09*t
    return 400+(x-400)*s,180+(y-180)*s

class Painter:
    def __init__(self,p,frame,project=True):self.p=p;self.frame=frame;self.project=project
    def points(self,path):
        a=E.lib.path(path) if isinstance(path,str) else path
        return [camera(self.frame,x,y) for x,y in a] if self.project else a
    def shape(self,path,fill,z,stroke=INK,width=1.2,alpha=1):
        q=self.points(path)
        if fill:self.p.poly(q,fill,z,alpha=alpha)
        if stroke:self.p.stroke(q,stroke,width,z+.015,closed=True,alpha=alpha)
    def line(self,path,col,width,z,alpha=1):
        if isinstance(path,str) and path.count('M')>1:
            for s in path.split('M'):
                if s.strip():self.line('M'+s,col,width,z,alpha)
            return
        self.p.stroke(self.points(path),col,width,z,alpha=alpha)
    def ellipse(self,x,y,rx,ry,color,z,stroke=None,width=1,alpha=1,n=64):
        self.shape([(x+rx*math.cos(i*math.tau/n),y+ry*math.sin(i*math.tau/n)) for i in range(n)],color,z,stroke,width,alpha)

def gradient(p,col,stops,grain=.025):
    for key,m in p.materials.items():
        if key[0]!=col:continue
        n=m.node_tree.nodes;l=m.node_tree.links;em=next(v for v in n if v.type=='EMISSION')
        tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['Generated'],sep.inputs[0])
        ramp=n.new('ShaderNodeValToRGB')
        for i,(pos,color) in enumerate(stops):
            el=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(pos);el.position=pos;el.color=E.lib.rgba(color)
        l.new(sep.outputs['Y'],ramp.inputs[0]);l.new(ramp.outputs[0],em.inputs[0])
        if grain:
            noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=150;noise.inputs['Detail'].default_value=2;l.new(tex.outputs['Generated'],noise.inputs[0])
            mp=n.new('ShaderNodeMapRange');mp.inputs['To Min'].default_value=1-grain;mp.inputs['To Max'].default_value=1+grain;l.new(noise.outputs['Fac'],mp.inputs[0])
            mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;l.new(ramp.outputs[0],mul.inputs[1]);l.new(mp.outputs[0],mul.inputs[2]);l.new(mul.outputs[0],em.inputs[0])

def background(frame):
    p=E.Draw('COINS_BENCH_NATIVE');d=Painter(p,frame)
    d.shape([(-200,-100),(1200,-100),(1200,620),(-200,620)],'#615b66',-100,None)
    d.line([(393,-90),(393,151)],'#322f48',5,-99.5)
    d.line([(-150,151),(1200,151)],'#3d3046',3,-99.4)
    d.shape([(-150,153),(1200,153),(1200,650),(-150,650)],'#735044',-98,None)
    # The cropped dark uniform is part of the observed foreground composition.
    d.shape('M-90 -70 L84 -70 L80 133 C76 275 65 433 40 493 L14 540 L-90 570 Z','#2b2c4a',-50,None)
    d.shape('M61 -50 L96 -50 L96 84 L88 250 L65 438 L45 485 L28 478 L56 310 Z','#181925',-49.8,INK,2)
    d.shape('M91 49 L101 48 L95 230 L80 373 L63 450 L54 448 L75 282 Z','#e4c78d',-49.6,None)
    d.shape('M-70 19 L-5 17 L56 34 L56 48 L14 50 L-30 46 Z','#96958a',-49.5,None)
    d.shape('M-40 49 L24 49 L57 55 L48 79 L7 84 L-33 69 Z','#292b46',-49.4,None)
    d.shape('M103 -62 L257 -54 L248 11 L219 94 Q213 120 184 122 L139 109 L117 94 L99 42 Z','#171722',-49.3,INK,3)
    d.shape('M93 -48 L219 -31 L210 8 L185 63 L146 82 Q117 87 95 56 Q68 24 74 2 Z','#292a2c',-49.1,INK,1.7)
    d.line('M129 93 Q164 85 187 112 L204 105 L223 45','#050710',6,-48.9)
    d.line('M155 9 Q172 -3 187 12','#070910',2.4,-48.8)
    d.line('M212 62 L209 74','#b2a37f',1,-48.7)
    d.shape('M-30 357 Q2 359 20 391 Q44 434 27 504 L8 539 L-33 555 Z','#d1bb83',-48.5,None)
    d.shape('M-31 390 Q6 385 17 433 L12 510 L-18 548 Z','#171a33',-48.4,None)
    # Ticks are fixed geometry; the wider light band follows the observed cadence.
    wide=BEAM[frame-7744]
    if wide>.28:
        d.shape([(108,278),(902,277),(902,288),(108,289)],'#bda8c1',-40,'#473747',.9,alpha=min(1,.74+.26*wide))
        d.line([(110,281),(900,281)],'#d9d0d0',1.1,-39.8,alpha=.52)
    d.line([(110,283),(785,279)],'#e0d4b5',1.6,-39.6,alpha=.86)
    for x in [185,294,401,506,615,724]:
        d.line([(x,232),(x-14,332)],'#e5d5b6',2,-39.4,alpha=.88)
    rng=random.Random(7744)
    for i in range(48):
        x=rng.uniform(100,955);y=rng.uniform(-20,520);d.ellipse(x,y,.5+(i%4)*.2,.5,'#c9c0b3',-38.9,alpha=.09+.05*(i%4),n=8)
    p.flush();gradient(p,'#735044',[(0,'#4f373b'),(.45,'#765147'),(1,'#7b5748')],.035);gradient(p,'#615b66',[(0,'#6e626d'),(1,'#383a41')],.04)
    return p.objects

COINS=[(140,277,21),(218,265,21),(414,281,21),(489,269,21),(525,350,20),(572,280,21),(611,216,21),(662,266,21),(714,339,20),(743,287,21),(827,272,22)]

def coin(d,x,y,r,z,placed=False,tail=False):
    d.ellipse(x-3,y+3,r+5,r+2,'#211c30',z)
    if tail:d.shape([(x+r-4,y-7),(x+r+13,y-7),(x+r+17,y+1),(x+r+11,y+12),(x+r+9,y+23),(x+r-2,y+25),(x+r-13,y+17)],'#777142',z+.1,'#55443d',1.5)
    if x<500:d.ellipse(x-12,y+10,r*.98,r*.61,'#827944',z+.11,alpha=.75)
    d.ellipse(x,y,r,r,'#c5953d' if placed else '#f2dd8a',z+.2,'#2a2531',1.1)
    d.ellipse(x+.9,y+.5,r-5,r-5,'#edc45b' if placed else '#f3de8f',z+.3,'#9e854d',1.4)
    if not placed:d.line([(x-r+5,y+7),(x-r+4,y-2),(x-r+8,y-11),(x-4,y-r+4)],'#fff0bb',1.3,z+.5,alpha=.9)

def glint(d,x,y,scale,z,alpha=1):
    q=[(x,y-20*scale),(x+2.1*scale,y-3*scale),(x+18*scale,y),(x+2*scale,y+2*scale),(x,y+20*scale),(x-2*scale,y+2*scale),(x-18*scale,y),(x-2*scale,y-3*scale)]
    d.shape(q,'#fffdea',z,None,alpha=alpha)

def coins(frame):
    p=E.Draw('COINS_NATIVE_CIRCLES');d=Painter(p,frame)
    for i,(x,y,r) in enumerate(COINS):coin(d,x,y,r,-20+i*.04,tail=i in [0,3,10])
    if frame>=7753:coin(d,282,264,21,-17,placed=True)
    # Small four-point reflections are individual native polygons.
    for x,y,start,stop in [(605,224,7744,7748),(745,296,7751,7754),(523,360,7755,7772),(494,277,7758,7769),(662,276,7774,7785),(418,292,7775,7782),(742,293,7783,7785)]:
        if start<=frame<=stop:glint(d,x,y,.55+.25*math.sin((frame-start+1)*.8),-14,.6+.35*math.sin((frame-start+1)*.7)**2)
    p.flush();return p.objects

def interp(frame,keys):
    if frame<=keys[0][0]:return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if frame<=b[0]:
            t=(frame-a[0])/(b[0]-a[0]);return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return keys[-1][1:]

def resample(path,count=120):
    q=E.lib.path(path);q=q+[q[0]];lengths=[0]
    for a,b in zip(q,q[1:]):lengths.append(lengths[-1]+math.dist(a,b))
    out=[];j=0
    for i in range(count):
        d=i*lengths[-1]/count
        while j+1<len(lengths)-1 and lengths[j+1]<d:j+=1
        u=(d-lengths[j])/max(1e-9,lengths[j+1]-lengths[j]);out.append((q[j][0]*(1-u)+q[j+1][0]*u,q[j][1]*(1-u)+q[j+1][1]*u))
    return out

def arm(frame):
    if frame<7749:return []
    p=E.Draw('COINS_PLACEMENT_HAND');d=Painter(p,frame)
    x,y,angle=interp(frame,[(7749,-64,273,-44),(7750,65,257,-42),(7751,242,309,-16),(7752,314,327,-7),(7753,315,323,-7),(7754,315,319,-7),(7757,310,315,-7),(7758,263,285,-9),(7759,213,254,-18),(7760,177,245,-33),(7761,107,201,-43),(7762,37,168,-50),(7763,-74,126,-51),(7765,-154,130,-51),(7785,-154,130,-51)])
    # Local fingertips lie above the wrist; four distinct pads and thumb persist
    # throughout release. No fingers disappear at a pose-table boundary.
    def local(path):
        q=[(u*.92,v*.73) for u,v in E.lib.path(path)];a=math.radians(angle);return [(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in q]
    if frame<=7762:
        d.shape(local('M-34 8 L-42 -18 L-51 -30 Q-60 -32 -59 -41 Q-59 -51 -45 -49 L-50 -55 Q-63 -55 -61 -65 Q-60 -75 -48 -72 L-42 -70 Q-49 -80 -40 -85 Q-29 -91 -21 -83 L-8 -80 Q-2 -87 7 -79 L22 -72 Q39 -71 44 -51 L47 -30 L38 8 Z'),'#e4b28c',12,INK,2.2)
        d.shape(local('M-48 -49 Q-24 -43 -12 -44 L-5 -50 L24 -42 L36 -20 L31 10 L-26 6 L-39 -14 L-47 -29 L-26 -26 L-22 -34 L-45 -36 Z'),'#c48871',12.1,None)
        d.shape(local('M-27 -30 Q-37 -43 -25 -48 Q-13 -50 -2 -40 L18 -29 Q29 -17 22 -3 L9 9 L-12 8 Z'),'#f2be94',12.2,INK,1.6)
        d.line(local('M-47 -70 L-26 -64 L-7 -62 M-48 -51 L-29 -48 M-48 -35 L-30 -29 M-18 -73 Q-8 -68 -6 -58 M5 -73 Q15 -64 17 -58'),'#704e47',1.5,12.4)
    # Sweeping sleeve surface, plus the observed folded elbow at the left edge.
    top_l=local('M-42 4')[0];top_r=local('M45 4')[0]
    endx=interp(frame,[(7749,240),(7750,287),(7751,300),(7752,325),(7757,325),(7758,300),(7759,255),(7760,220),(7761,230),(7762,180),(7765,50),(7785,50)])[0]
    moving=f'M{top_l[0]} {top_l[1]} Q{x-51} {y+32} {x-45} {y+88} L{endx-87} 620 L{endx+112} 620 Q{x+103} {y+124} {top_r[0]} {top_r[1]} Q{x+3} {y-10} {top_l[0]} {top_l[1]} Z'
    folded='M-120 48 Q-10 104 52 148 Q125 194 171 254 Q204 298 186 329 Q163 364 106 378 Q52 395 -14 360 L-135 290 Z'
    a=resample(moving);b=resample(folded);mix=max(0,min(1,(frame-7762)/3));q=[(u*(1-mix)+v*mix,w*(1-mix)+z*mix) for (u,w),(v,z) in zip(a,b)]
    d.shape(q,'#94948a',15,INK,3.4)
    if frame<7763:
        d.shape([(top_r[0]-6,top_r[1]+6),(x+52,y+66),(x+79,y+162),(endx+107,619),(endx+72,619),(x+49,y+148),(x+26,y+64)],'#c9b797',15.1,None)
        d.shape([(x-43,y+108),(x-9,y+127),(x+21,y+104),(x+54,y+137),(endx+83,579),(endx-80,579)],'#77776e',15.2,None)
        d.line(f'M{x-37} {y+118} Q{x-30} {y+81} {x+6} {y+61}','#42443e',1.2,15.3)
    else:
        d.shape('M-111 75 Q-7 111 59 159 L100 196 L51 185 L-4 202 L-115 181 Z','#a3a295',15.2,None)
        d.shape('M-111 322 Q-18 371 57 387 L105 378 L39 418 L-77 507 L-124 458 Z','#252741',14.7,INK,2.1)
    if 7755<=frame<=7758:glint(d,x-10,y-61,1.0 if frame<7758 else .65,17)
    p.flush();return p.objects

def build(frame):
    background(frame);coins(frame);arm(frame)
