"""Native projected chamber geometry for the observed fatigue camera move.

The two wall planes, vault, chalk and floor consist of authored mesh contours.
Camera-space landmark interpolation is an illustration reconstruction, not a
claim to have recovered the original physical camera. No file textures exist.
"""
import importlib.util, math, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('fatigue_native_draw',ROOT/'origin_home_r01/environment.py')
E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
INK='#252238'

FRONT={
4396:[(-750,-330),(537,-290),(541,315),(-750,292)],
4480:[(-810,-355),(547,-312),(551,315),(-810,292)],
4490:[(-610,-350),(620,-300),(628,314),(-610,291)],
4500:[(-330,-205),(780,-220),(790,310),(-330,290)],
4515:[(209,-116),(1150,-155),(1150,320),(211,280)],
4530:[(254,-120),(1330,-180),(1330,323),(274,294)],
4541:[(254,-120),(1330,-180),(1330,323),(274,294)]}

def lerp_keys(keys,frame):
    names=sorted(keys)
    if frame<=names[0]:return keys[names[0]]
    for a,b in zip(names,names[1:]):
        if frame<=b:
            t=(frame-a)/(b-a)
            def blend(x,y):
                if isinstance(x,(tuple,list)):return [blend(xx,yy) for xx,yy in zip(x,y)]
                return x*(1-t)+y*t
            return blend(keys[a],keys[b])
    return keys[names[-1]]

def mapq(q,u,v):
    return tuple(q[0][k]*(1-u)*(1-v)+q[1][k]*u*(1-v)+q[2][k]*u*v+q[3][k]*(1-u)*v for k in range(2))

def inverse(q,x,y):
    u=v=.5
    for _ in range(12):
        px,py=mapq(q,u,v);du=[(q[1][k]-q[0][k])*(1-v)+(q[2][k]-q[3][k])*v for k in range(2)];dv=[(q[3][k]-q[0][k])*(1-u)+(q[2][k]-q[1][k])*u for k in range(2)]
        det=du[0]*dv[1]-du[1]*dv[0]
        if abs(det)<1e-8:break
        dx=x-px;dy=y-py;u+=(dx*dv[1]-dy*dv[0])/det;v+=(du[0]*dy-du[1]*dx)/det
    return u,v

def blend_color(a,b,t):
    t=max(0,min(1,t));aa=tuple(int(a.lstrip('#')[j:j+2],16) for j in (0,2,4));bb=tuple(int(b.lstrip('#')[j:j+2],16) for j in (0,2,4))
    return '#'+''.join(f'{min(255,round((x*(1-t)+y*t)/8)*8):02x}' for x,y in zip(aa,bb))

class Projected:
    def __init__(self,p,q,z):self.p=p;self.q=q;self.z=z
    def poly(self,points,color,alpha=1):self.z+=.005;self.p.poly([mapq(self.q,*xy) for xy in points],color,self.z,alpha=alpha)
    def stroke(self,points,color,width=1,alpha=1,closed=False):self.z+=.005;self.p.stroke([mapq(self.q,*xy) for xy in points],color,width,self.z,alpha=alpha,closed=closed)
    def ring(self,u,v,rx,ry,color,width=1,alpha=1):self.stroke([(u+rx*math.cos(i*math.tau/100),v+ry*math.sin(i*math.tau/100)) for i in range(100)],color,width,alpha,True)

def wall(p,q,side,seed):
    rng=random.Random(seed);m=Projected(p,q,-86+side*.5)
    for col in range(16):
        for row in range(3):
            u0=col/16;v0=row/3;u1=(col+1)/16;v1=(row+1)/3
            warm=math.exp(-((row/3-.77)/.32)**2)*math.exp(-((col/16-.30)/.70)**2)
            if side==1:warm*=.20
            base=blend_color('#333247','#9b775a',warm*.83)
            m.poly([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],['#353448','#31314c','#34324b'][side])
            for i in range(26):
                u=rng.uniform(u0,u1);v=rng.uniform(v0,v1);ru=rng.uniform(.001,.009);rv=rng.uniform(.001,.012)
                pts=[(u+ru*math.cos(j*math.tau/7)*rng.uniform(.5,1),v+rv*math.sin(j*math.tau/7)*rng.uniform(.5,1)) for j in range(7)]
                m.poly(pts,blend_color(base,rng.choice(['#181e35','#70594e','#c59859','#4c4560']),rng.uniform(.13,.48)))
    for u in [j/16 for j in range(17)]:
        m.stroke([(u,0),(u,1)],'#252238',1.2)
        for j in range(23):
            v=rng.random();m.stroke([(u+.001,v),(u+.001,v+rng.uniform(.002,.012))],rng.choice(['#bb9161','#8d7c71']),.65,alpha=.65)
    for v in [j/3 for j in range(1,4)]:
        m.stroke([(0,v),(1,v)],'#252238',1.35)
        for j in range(40):
            u=rng.random();m.stroke([(u,v-.001),(u+rng.uniform(.002,.005),v-.001)],'#b49a76',.7,alpha=.8)
    m.poly([(0,.987),(1,.987),(1,1.025),(0,1.025)],'#62504b')
    m.stroke([(0,1.025),(1,1.025)],'#252238',3.0)
    m.stroke([(0,1.03),(1,1.03)],'#b09178',1.1)

def vault(p,q):
    m=Projected(p,q,-60);cx,cy=.30,.685
    for rx,ry,col in [(.29,.315,'#25283e'),(.278,.303,'#bb841d'),(.260,.287,'#3c3b53'),(.233,.263,'#50465d'),(.215,.243,'#2f324e'),(.202,.228,'#4c465c')]:
        m.poly([(cx+rx*math.cos(i*math.tau/140),cy+ry*math.sin(i*math.tau/140)) for i in range(140)],col)
        m.ring(cx,cy,rx,ry,'#252238',1.8)
    for i in range(30):
        if i%2==0:
            a=i*math.tau/30;aa=(i+1)*math.tau/30
            m.poly([(cx+rx*math.cos(t),cy+ry*math.sin(t)) for rx,ry,t in [(.278,.303,a),(.278,.303,aa),(.26,.287,aa-.05),(.26,.287,a-.05)]],'#24263d')
    for ru,rv,n in [(.246,.275,24),(.208,.235,22)]:
        for i in range(n):
            a=i*math.tau/n;u=cx+ru*math.cos(a);v=cy+rv*math.sin(a)
            m.poly([(u+.0035*math.cos(j*math.tau/12),v+.0045*math.sin(j*math.tau/12)) for j in range(12)],'#29283e')
    for v in [cy-.14,cy-.02,cy+.10]:
        ru=.202*math.sqrt(max(0,1-((v-cy)/.228)**2));m.stroke([(cx-ru,v),(cx+ru,v)],'#29293e',1.1)
    m.stroke([(cx,cy-.22),(cx,cy+.22)],'#35334b',1)
    for u,v,w,h in [(cx-.17,cy-.06,.34,.023),(cx-.12,cy+.04,.08,.073)]:
        m.poly([(u,v),(u+w,v),(u+w,v+h),(u,v+h)],'#2c2e49');m.stroke([(u,v),(u+w,v),(u+w,v+h),(u,v+h)],'#1e253c',1.4,closed=True)
    m.poly([(cx-.115,cy+.052),(cx-.047,cy+.052),(cx-.047,cy+.103),(cx-.115,cy+.103)],'#4d485b')
    m.poly([(cx-.105,cy+.064),(cx-.058,cy+.064),(cx-.058,cy+.087),(cx-.105,cy+.087)],'#292b46')
    rng=random.Random(4411)
    for i in range(125):
        a=rng.random()*math.tau;r=rng.random()**.5;u=cx+math.cos(a)*r*.195;v=cy+math.sin(a)*r*.22
        m.poly([(u,v),(u+.006,v-.002),(u+.004,v+.016),(u-.002,v+.02)],rng.choice(['#51485c','#413e55','#5d4b5c']),.65)

ASTRO=[
'M334 135 Q333 108 357 105 Q385 103 390 129 Q392 151 370 157 Q345 164 334 142 Z',
'M352 126 Q368 116 382 130 Q389 147 371 150 Q354 149 352 133 Z',
'M337 162 L334 190 Q334 219 352 230 L380 229 Q391 210 389 183 L385 164',
'M346 182 L369 183 L369 202 L347 200 Z',
'M332 161 L319 155 L307 184 L308 209 L333 212',
'M336 176 L307 158 L300 125',
'M388 175 L412 195 L425 226',
'M355 230 L340 257 L341 289 L331 306 L310 303 L310 292 L326 294 L324 265 L326 248 L346 229',
'M373 231 L383 259 L382 279 L373 314 L359 313 L356 325 L382 329 L386 317 L374 316 L386 282 L390 261 L382 231',
'M305 180 Q288 178 275 193 Q264 206 275 216 Q294 216 301 202 Q302 182 288 164 Q278 153 270 165 Q259 179 266 193',
'M304 199 Q279 245 240 231 Q198 218 159 197']

def chalk_and_pipes(p,front,left,frame):
    final=FRONT[4530];m=Projected(p,front,-48);scale=(front[2][0]-front[3][0])/(final[2][0]-final[3][0])
    ax,ay,ascale=lerp_keys({4396:(-650,80,1.85),4480:(-400,85,1.8),4490:(-80,95,1.8),4500:(100,100,1.65),4505:(220,150,1.4),4515:(310,197,1.15),4530:(360,230,1),4541:(360,230,1)},frame)
    def chalk_points(points):return [(ax+(x-360)*ascale,ay+(y-230)*ascale) for x,y in points]
    for path in ASTRO:
        p.stroke(chalk_points(E.lib.path(path)),'#d8dbbf',max(.55,1.05*ascale),-46,alpha=.88)
    for cx,cy,r in [(300,123,5),(425,227,6)]:
        pts=[(cx+r*math.cos(i*math.tau/40),cy+r*math.sin(i*math.tau/40)) for i in range(40)]
        p.stroke(chalk_points(pts),'#dfe1c7',max(.55,1.05*ascale),-45.9,alpha=.9,closed=True)
    if frame>=4518:
        t=max(0,min(1,(frame-4518)/10));dx=35*t
        for k in range(4):
            path=[(377+dx+k*.8,272),(381+dx+k*.5,275),(373+dx+k*.3,323),(367+dx+k*.2,325)]
            p.stroke(chalk_points(path),'#e0e5d0',.85*ascale,-45.8+k*.002,alpha=.7)
    rng=random.Random(4520)
    for row in range(16):
        y=165+row*4
        pts=[(404+j*3+rng.uniform(-1,1),y+rng.uniform(-.9,.9)) for j in range(12)]
        p.stroke(chalk_points(pts),'#c2a05e',.8*ascale,-45.7,alpha=.55)
    final_left=[(-500,-400),final[0],final[3],(-500,460)]
    ml=Projected(p,left,-45)
    for i,x in enumerate([126,133,140,147,196,207,217,235,244]):
        col='#22253f' if i<4 else '#9b854e' if i<7 else '#3c5d59';w=4 if i<4 else 2.6
        pts=[(x,-300),(x+26,281)]
        ml.stroke([inverse(final_left,*pt) for pt in pts],col,w)
    for pts in [[(-600,271),(120,249),(181,240),(175,214)],[(-500,317),(213,281),(211,242)],[(194,280),(190,300),(165,301)]]:
        ml.stroke([inverse(final_left,*pt) for pt in pts],'#2a2940',4)
    pts=[(218+7*math.cos(i*math.tau/50),150+9*math.sin(i*math.tau/50)) for i in range(50)]
    ml.poly([inverse(final_left,*pt) for pt in pts],'#b88d37');ml.stroke([inverse(final_left,*pt) for pt in pts],'#514052',1.4,closed=True)
    # Wall cable to the right of the source face, native and perspective-bound.
    cable=[inverse(final,590,-400),inverse(final,590,283),inverse(final,599,296)]
    m.stroke(cable,'#25233b',4.5)

def floor(p,frame,contact):
    p.poly([(-500,220),(1460,220),(1460,1000),(-500,1000)],'#967f84',-110)
    cx,cy=contact;progress=max(0,min(1,(frame-4485)/45));rx=350*(1-progress)+285*progress;ry=90*(1-progress)+103*progress
    for fac in [.48,.95,1.55,2.2]:p.ring(cx,cy+27,rx*fac,ry*fac,'#c4a28b',1.2,-108,n=180,alpha=.55)
    rng=random.Random(4396)
    cracks=['M458 421 L535 426 L539 455 L556 463 L556 493 L576 519 L580 560','M546 417 L594 431 L627 452 L649 459 L658 484 L688 501 L720 548',
    'M441 414 L408 432 L351 438 L322 450 L296 449 L264 464 L225 469 L193 484 L150 488 L128 505 L77 513 L-100 540',
    'M494 412 L531 408 L562 395 L607 398 L623 389 L670 389 L699 379 L734 381 L782 367 L840 370 L1000 345',
    'M398 416 L374 407 L333 405 L318 391 L280 388 L246 375 L201 376 L174 365 L125 363 L73 345 L-80 338',
    'M449 421 L435 438 L442 459 L431 480 L438 502 L424 529 L419 565',
    'M460 423 L478 440 L474 459 L491 472 L490 499 L513 530 L508 563',
    'M596 432 L628 430 L660 437 L685 433 L719 448 L753 448 L781 462 L822 459 L868 479 L960 489',
    'M278 388 L260 400 L229 402 L212 417 L176 420 L152 430 L121 432 L92 446 L41 451 L-90 471',
    'M537 408 L554 389 L574 383 L580 371 L613 368 L630 352 L650 351 L661 342',
    'M350 437 L337 454 L311 455 L304 471 L278 479 L261 502 L232 508 L220 540']
    for i,path in enumerate(cracks):
        pts=[(cx+(x-448)*(1-.25*progress),cy+(y-405)*(1+.07*progress)) for x,y in E.lib.path(path)]
        p.stroke(pts,'#3c2e3c',2.7 if i<2 else 1.35,-105+i*.02,alpha=.88);p.stroke([(x+2.0,y-1.4) for x,y in pts],'#d0b69c',1.2 if i<2 else .65,-104+i*.02,alpha=.78)
    for i in range(220):
        x=rng.gauss(cx-24,40*(1-.3*progress));y=rng.gauss(cy+48,13*(1-.2*progress));w=rng.uniform(1,4)*(1-.35*progress);h=rng.uniform(.8,2.5)
        p.poly([(x-w,y),(x-w*.4,y-h),(x+w,y-h*.4),(x+w*.8,y+h),(x-w*.7,y+h*.6)],rng.choice(['#66505a','#755b61','#3b303d']),-100+i*.0002,alpha=.75)
    # Soft contact and head shadows are native translucent ellipses.
    p.ellipse(cx+4,cy+5,100*(1-.4*progress),19,'#342d42',-97,n=90,alpha=.26)
    p.ellipse(cx-137*(1-.5*progress),cy-29,83*(1-.4*progress),16,'#3a3047',-96,n=90,alpha=.30)

def build(frame,contact):
    p=E.Draw('FATIGUE_PROJECTED_NATIVE_ROOM');front=lerp_keys(FRONT,frame)
    left=[(-1500,-400),front[0],front[3],(-1500,560)]
    right=[front[1],(front[1][0]+760,-530),(front[2][0]+760,385),front[2]]
    floor(p,frame,contact);wall(p,left,2,141);wall(p,front,0,142);wall(p,right,1,143);vault(p,right);chalk_and_pipes(p,front,left,frame);p.flush()
    E.material_grain(p,['#967f84'],scale=7,strength=.14)
    E.material_grain(p,['#3c3b53','#50465d','#4c465c'],scale=80,strength=.04)
    # Continuous native painted illumination removes per-panel block shading.
    for color in ['#353448','#31314c','#34324b']:
        key=next(k for k in p.materials if k[0]==color);nt=p.materials[key].node_tree;n=nt.nodes;l=nt.links;em=next(q for q in n if q.type=='EMISSION');tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0]);r=n.new('ShaderNodeValToRGB')
        stops=[(0,'#8d725b'),(.26,'#705849'),(.5,'#3d3a50'),(.8,'#2d2d43'),(1,'#2a2b41')] if color!='#31314c' else [(0,'#4a4257'),(.3,'#3c3b53'),(.6,'#31314b'),(1,'#292c44')]
        while len(r.color_ramp.elements)>2:r.color_ramp.elements.remove(r.color_ramp.elements[-1])
        for i,(pos,col) in enumerate(stops):
            element=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(pos);element.position=pos;element.color=E.lib.rgba(col)
        l.new(sep.outputs['Y'],r.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=11;noise.inputs['Detail'].default_value=3;l.new(tc.outputs['Generated'],noise.inputs['Vector']);r2=n.new('ShaderNodeMapRange');r2.inputs['To Min'].default_value=.72;r2.inputs['To Max'].default_value=1.17;l.new(noise.outputs['Fac'],r2.inputs['Value']);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;l.new(r.outputs[0],mix.inputs[1]);l.new(r2.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],em.inputs['Color'])
    return p.objects
