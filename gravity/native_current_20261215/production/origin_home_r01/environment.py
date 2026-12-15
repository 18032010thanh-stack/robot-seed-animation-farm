"""Authored native house/garden geometry in 960x540 design coordinates.

No image textures, video planes, tracing raster or generated images are loaded.
Street, porch and garden views share architectural details and prop functions.
"""
import importlib.util,math,random
from pathlib import Path
import bpy

sp=importlib.util.spec_from_file_location('home_frozen_art',Path(__file__).resolve().parents[1]/'opening_monument_r01'/'art.py')
A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
PL=A.PL;lib=A.lib;INK='#383044'


class Draw(PL.P):
    def poly(self,pts,color,z=0,alpha=1,boost=1):
        if isinstance(pts,str):pts=lib.path(pts)
        super().poly([(x*2,y*2) for x,y in pts],color,z,alpha,boost)


def group(name,objects,pivot=(480,270),layer=0):
    root=lib.empty(name);root.location=(pivot[0]*2,(540-pivot[1])*2,layer)
    for ob in objects:
        ob.parent=root
        for v in ob.data.vertices:v.co.x-=pivot[0]*2;v.co.y-=(540-pivot[1])*2
    return root


def pose(root,keys):
    for f,x,y,scale,deg in keys:
        root.location.x=x*2;root.location.y=(540-y)*2;root.scale=(scale,scale,1);root.rotation_euler.z=-math.radians(deg)
        for prop in ('location','scale','rotation_euler'):root.keyframe_insert(prop,frame=f)
    PL.linear_keys(root);return root


def material_grain(p,colors,scale=95,strength=.055):
    for key,mat in p.materials.items():
        if key[0] not in colors:continue
        nt=mat.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION');tc=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=2;nt.links.new(tc.outputs['Generated'],no.inputs[0]);r=nt.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=1-strength;r.inputs['To Max'].default_value=1+strength;nt.links.new(no.outputs['Fac'],r.inputs[0]);m=nt.nodes.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value=1;m.inputs[1].default_value=em.inputs[0].default_value;nt.links.new(r.outputs[0],m.inputs[2]);nt.links.new(m.outputs[0],em.inputs[0])


def quad_map(q,u,v):
    return ((1-v)*((1-u)*q[0][0]+u*q[1][0])+v*((1-u)*q[3][0]+u*q[2][0]),(1-v)*((1-u)*q[0][1]+u*q[1][1])+v*((1-u)*q[3][1]+u*q[2][1]))


def boards(p,q,n=22,z=0,palette=None):
    palette=palette or ['#b9a7b2','#b7a5ad','#c4b1b4','#bca7b1'];rng=random.Random(2282+n)
    p.shape(q,palette[0],z,INK,1.1)
    for i in range(n):
        v=i/n;vv=(i+1)/n;pts=[quad_map(q,0,v),quad_map(q,1,v),quad_map(q,1,vv),quad_map(q,0,vv)]
        p.poly(pts,rng.choice(palette),z+.1);p.stroke([pts[3],pts[2]],'#8c7d93',.65,z+.2)
        if i%3==0:
            x=rng.uniform(.12,.87);p.stroke([quad_map(q,x,v+.05/n),quad_map(q,x,vv-.08/n)],'#9a8795',.55,z+.22)


def gable_boards(p,triangle,step=6,z=1):
    low=min(y for x,y in triangle);high=max(y for x,y in triangle);rng=random.Random(17)
    for y in range(int(low),int(high)+1,step):
        cell=PL.geo.clip_half(triangle,0,-1,-y);cell=PL.geo.clip_half(cell,0,1,y+step)
        if len(cell)<3:continue
        p.poly(cell,rng.choice(['#93839b','#9f8fa5','#9a89a0','#a291a5']),z)
        edge=sorted((x,yy) for x,yy in cell if abs(yy-(y+step))<.01)
        if len(edge)>1:p.stroke([edge[0],edge[-1]],'#7c718a',.65,z+.1)


def shingles(p,q,cols=26,rows=14,z=1):
    rng=random.Random(82);p.shape(q,'#626078',z,INK,1.6)
    colors=['#69677d','#777187','#797187','#69647d','#817b8e','#625f79']
    for row in range(rows):
        for col in range(cols+1):
            u=max(0,(col-(row%2)*.5)/cols);uu=min(1,(col+1-(row%2)*.5)/cols)
            if uu<=u:continue
            v=row/rows;vv=(row+1)/rows;q1=[quad_map(q,u,v),quad_map(q,uu,v),quad_map(q,uu,vv),quad_map(q,u,vv)]
            p.poly(q1,rng.choice(colors),z+.1);p.stroke([q1[3],q1[2]],'#56536b',.55,z+.2)
            if rng.random()<.10:p.stroke([quad_map(q,u+.005,v+.02),quad_map(q,uu-.008,v+.02)],'#a299a0',.55,z+.25)


def window(p,x,y,w,h,z=4,warm=True,curtains=True):
    p.shape([(x-3,y-3),(x+w+3,y-3),(x+w+3,y+h+3),(x-3,y+h+3)],'#d9c4bf',z,INK,1.1)
    p.shape([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'#ffd293' if warm else '#69788d',z+.15,INK,.7)
    if curtains:
        p.poly([(x,y),(x+w*.18,y),(x+w*.14,y+h),(x,y+h)],'#d89978',z+.2);p.poly([(x+w*.84,y),(x+w,y),(x+w,y+h),(x+w*.87,y+h)],'#e7aa82',z+.2)
    p.stroke([(x+w*.50,y),(x+w*.50,y+h)],'#817188',1.5,z+.3);p.stroke([(x,y+h*.53),(x+w,y+h*.53)],'#817188',1.6,z+.3)
    p.stroke([(x-4,y+h+3),(x+w+4,y+h+3)],'#f3d4b9',1.4,z+.4)


def tree(name,x=185,y=310,r=86,pink=False,seed=1,layer=-20):
    p=Draw(name);rng=random.Random(seed);trunk='#493f58';shadow='#59445a'
    p.shape([(x-10,y+10),(x+9,y+10),(x+5,y-r*.65),(x+r*.37,y-r*1.24),(x+6,y-r*.84),(x+1,y-r*1.60),(x-5,y-r*.91),(x-r*.50,y-r*1.44),(x-9,y-r*.65)],trunk,0,INK,1.6)
    p.poly([(x-6,y),(x-3,y-r*.85),(x-r*.37,y-r*1.28),(x-8,y-r*.65)],'#6e5264',.2)
    palette=['#b47394','#c4819b','#986184','#d294a4','#a86b91'] if pink else ['#829347','#9aa24e','#697d43','#b0ae56','#64764b']
    # A central crown closes the ring of peripheral foliage clusters.
    crown=[]
    for j in range(31):
        a=j*math.tau/31;rr=r*rng.uniform(.62,.80);crown.append((x+math.cos(a)*rr,y-r*2.10+math.sin(a)*rr*.75))
    p.shape(crown,palette[2],.7,INK,.8)
    for cluster in range(10):
        a=cluster*math.tau/10;xx=x+math.cos(a)*r*.59;yy=y-r*2.10+math.sin(a)*r*.48;rr=r*rng.uniform(.35,.49)
        pts=[]
        for j in range(19):
            aa=j*math.tau/19;sz=rng.uniform(.83,1.13);pts.append((xx+math.cos(aa)*rr*sz,yy+math.sin(aa)*rr*.76*sz))
        p.shape(pts,rng.choice(palette),1+cluster*.01,INK,.9)
        for j in range(18):
            aa=rng.uniform(0,math.tau);dd=rng.random()**.5*rr*.82;cx=xx+math.cos(aa)*dd;cy=yy+math.sin(aa)*dd*.7;ss=rng.uniform(3,11)
            p.poly([(cx-ss,cy),(cx+ss*.2,cy-ss*.45),(cx+ss,cy+ss*.3),(cx,cy+ss*.65)],rng.choice(palette),1.2+cluster*.01)
        p.stroke([pts[4],(xx+rr*.1,yy+rr*.24),pts[8]],shadow if pink else '#50634a',.8,1.4+cluster*.01)
    p.flush();return group(name+'_ROOT',p.objects,(x,y),layer)


def sky(name='HOME_SUNSET_SKY'):
    p=Draw(name);p.poly([(-250,-150),(1210,-150),(1210,640),(-250,640)],'#e9a4ab',-100)
    for key,shape,col in [
        (1,'M-80 12 L138 -20 L281 1 L350 40 L542 30 L612 15 L728 40 L880 2 L1110 10 L1110 75 L835 64 L714 91 L557 64 L444 90 L315 74 L215 37 L91 48 Z','#a77998'),
        (2,'M-80 141 L90 116 L184 143 L323 112 L494 130 L606 109 L756 134 L951 97 L1080 112 L1056 149 L821 158 L734 146 L511 169 L344 143 L184 176 L58 157 Z','#b7809a'),
        (3,'M-40 210 L122 189 L274 201 L429 184 L588 204 L753 176 L1000 183 L1100 218 L931 210 L713 233 L506 220 L306 233 L165 219 L-10 237 Z','#d491a6'),
        (4,'M-80 64 L110 72 L238 59 L364 91 L535 83 L643 102 L808 70 L1040 74 L1060 94 L849 96 L665 121 L477 112 L309 127 L203 97 L-80 106 Z','#f4c298')]:
        pts=lib.path(shape)
        for repeat in range(3):
            pts=[q for i in range(len(pts)) for q in ((pts[i][0]*.75+pts[(i+1)%len(pts)][0]*.25,pts[i][1]*.75+pts[(i+1)%len(pts)][1]*.25),(pts[i][0]*.25+pts[(i+1)%len(pts)][0]*.75,pts[i][1]*.25+pts[(i+1)%len(pts)][1]*.75))]
        p.poly(pts,col,-99+key*.1)
    p.poly([(-80,286),(1040,286),(1040,430),(-80,430)],'#ebbb91',-98)
    for x,y,w,h in [(0,246,75,66),(88,238,61,72),(153,267,82,65),(661,256,94,61),(720,232,68,92),(856,245,82,88)]:p.poly([(x,y+h),(x,y),(x+w*.48,y-28),(x+w,y),(x+w,y+h)],'#c9b48f',-97)
    p.flush();return group(name+'_ROOT',p.objects)


def fence(name='HOME_PICKET_FENCE',x1=-90,x2=1060,y1=350,y2=326,height=52,layer=12,gaps=((627,682),)):
    p=Draw(name)
    def yy(x):return y1+(x-x1)/(x2-x1)*(y2-y1)
    spans=[];edge=x1
    for a,b in sorted(gaps):
        if a>edge:spans.append((edge,min(a,x2)))
        edge=max(edge,b)
    if edge<x2:spans.append((edge,x2))
    for off in [-13,-42]:
        for a,b in spans:p.stroke([(a,yy(a)+off),(b,yy(b)+off)],'#d6c3bc',4,0);p.stroke([(a,yy(a)+off+2),(b,yy(b)+off+2)],INK,.9,.1)
    for x in range(int(x1),int(x2),13):
        if any(a<x<b for a,b in gaps):continue
        y=yy(x);h=height*(1-.2*(x-x1)/(x2-x1));w=6.5
        p.shape([(x-w*.5,y),(x-w*.5,y-h+7),(x,y-h),(x+w*.5,y-h+7),(x+w*.5,y)],'#eed6bd',.3,INK,.8);p.poly([(x+1,y-h+8),(x+w*.5,y-h+7),(x+w*.5,y),(x+1,y)],'#a995b1',.35)
    for x in [295,630,682]:
        y=yy(x);p.shape([(x-5,y),(x-5,y-height-6),(x,y-height-12),(x+6,y-height-6),(x+6,y)],'#e6caba',.6,INK,1)
    p.flush();return group(name+'_ROOT',p.objects,layer=layer)


def bicycle(name='HOME_BICYCLE',x=522,y=343,size=1,layer=14):
    p=Draw(name);p.ring(0,0,22,22,'#37344a',3,0,n=70);p.ring(62,0,22,22,'#37344a',3,0,n=70)
    for cx in [0,62]:
        p.ring(cx,0,19,19,'#929091',.7,.2,n=60)
        for j in range(9):
            a=j*math.tau/9;p.stroke([(cx,0),(cx+math.cos(a)*18,math.sin(a)*18)],'#777486',.55,.3)
    p.stroke('M0 0 L19 -31 L36 0 L0 0 M19 -31 L53 -29 L36 0 M62 0 L51 -38 L58 -42 M36 0 L39 5 L47 5 M19 -31 L17 -39',INK,2.7,1)
    p.stroke([(11,-40),(23,-40)],INK,3.1,1.2);p.stroke([(53,-29),(62,0)],'#777581',1.1,1.3)
    p.flush();root=group(name+'_ROOT',p.objects,(0,0),layer);root.location.x=x*2;root.location.y=(540-y)*2;root.scale=(size,size,1);return root


def front_house(name='CANONICAL_HOME_FRONT'):
    p=Draw(name)
    boards(p,[(310,237),(441,237),(441,322),(310,323)],14,-1)
    boards(p,[(301,242),(310,237),(310,323),(301,325)],14,-.8,palette=['#9e8d9f','#a392a2','#a998a7','#978b9f'])
    boards(p,[(420,224),(613,225),(613,325),(420,325)],17,0)
    p.shape([(292,244),(398,130),(450,215),(441,229),(398,147),(304,253)],'#eed0b6',2,INK,1.4)
    gable_boards(p,[(312,237),(398,147),(441,237)],6,1)
    shingles(p,[(398,130),(593,161),(621,227),(445,225)],31,13,2.5)
    p.stroke('M398 131 L593 160 L622 228 L445 227',INK,2,3)
    p.stroke('M398 138 L449 226 L622 229','#f5dabf',4,3.2)
    p.shape([(491,155),(491,138),(510,138),(510,158)],'#b87c64',3.4,INK,1);p.shape([(488,138),(510,134),(515,137),(493,141)],'#d7a08c',3.6,INK,.8)
    for y in range(141,158,4):p.stroke([(492,y),(509,y)],'#805864',.5,3.7)
    window(p,383,175,24,26,4);window(p,338,247,62,54,4)
    p.poly([(306,319),(616,319),(616,337),(305,336)],'#9f91a0',4)
    p.stroke('M301 322 L620 322 M300 338 L620 337',INK,1.4,4.2)
    # Porch roof, front corner posts, panelled door and matching window.
    p.shape([(426,231),(608,231),(624,238),(422,240)],'#ead6c2',5,INK,1.3)
    p.shape([(431,242),(474,242),(474,322),(431,322)],'#414454',5.2,INK,1.3)
    p.shape([(435,249),(470,249),(470,318),(435,318)],'#535659',5.4,INK,.8)
    for x,y,w,h in [(438,253,12,29),(454,253,12,29),(438,288,12,24),(454,288,12,24)]:p.shape([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'#585c60',5.6,INK,.6)
    p.ellipse(466,287,1.2,2,'#c99b61',5.8,n=14)
    window(p,493,251,57,48,5.5)
    p.shape([(478,253),(486,253),(486,265),(478,265)],'#f8d796',5.8,INK,.8);p.poly([(477,252),(482,247),(487,252)],'#75646b',5.9)
    for x in [424,483,584]:
        p.shape([(x-3,239),(x+3,239),(x+3,327),(x-3,327)],'#e9cdbb',7,INK,.9);p.stroke([(x+1,242),(x+1,325)],'#aa92a6',1,7.1)
        p.shape([(x-5,235),(x+5,235),(x+5,241),(x-5,241)],'#ead2b8',7.3,INK,.8)
    p.stroke('M425 244 Q470 259 514 249 Q555 260 582 245',INK,1.1,8)
    for x,y in [(435,248),(449,252),(463,254),(477,253),(492,251),(509,250),(523,254),(540,257),(557,254),(573,249)]:p.ellipse(x,y+3,1.7,2.5,'#ffe4a3',8.2,n=18,boost=1.12)
    # Cat has pointed ears, haunches and a curled tail, never a generic disk.
    p.shape('M517 296 Q510 293 514 283 L516 279 L515 272 L520 277 L523 276 L526 272 L526 282 Q532 290 526 296 Z','#80626d',6,INK,.7);p.ellipse(521,281,3.9,3.2,'#b88254',6.2,n=22);p.stroke('M528 296 Q536 297 533 291',INK,2,6.3)
    # The railing remains in front of the body, floor and lower door.
    for x in list(range(426,484,7))+list(range(532,585,7)):
        p.shape([(x,294),(x+2,294),(x+2,325),(x,325)],'#e9cdbb',9,INK,.55)
    p.stroke('M420 293 L489 293 M530 293 L589 293','#e9cdbb',4,9.3);p.stroke('M420 291 L489 291 M530 291 L589 291',INK,.8,9.4)
    p.shape([(488,327),(532,327),(538,332),(485,332)],'#a391a0',9,INK,.7);p.shape([(485,332),(538,332),(544,338),(480,338)],'#a996a2',9.1,INK,.7)
    # Flower box and planted border.
    p.shape([(335,302),(402,302),(400,310),(338,310)],'#a87855',8,INK,.8)
    rng=random.Random(40)
    for i in range(24):
        x=337+i*2.6;y=300+rng.uniform(-1,2);p.ellipse(x,y,2.3,2.8,rng.choice(['#6d8d58','#7b9c60','#b988a1','#d3b0ad']),8.3,n=9)
    p.flush();material_grain(p,['#b9a7b2','#b7a5ad','#c4b1b4','#bca7b1','#69677d','#777187','#797187'],125,.045)
    return group(name+'_ROOT',p.objects,(480,270))


def grass(name='HOME_GRASS',region=(0,330,960,545),seed=2,count=600,foreground=False,layer=6):
    p=Draw(name);rng=random.Random(seed);x0,y0,x1,y1=region
    for i in range(count):
        x=rng.uniform(x0,x1);y=rng.uniform(y0,y1);near=(y-y0)/max(1,y1-y0);h=rng.uniform(7,20)*(1+near*(4 if foreground else .8));w=rng.uniform(1,4)*(1+near);lean=rng.uniform(-.5,.5)*h
        p.poly([(x-w,y),(x+lean,y-h),(x+w,y-2),(x+w*.4,y+3)],rng.choice(['#92983b','#aeb144','#bec05c','#788a3c','#c2bd60','#718347']),i*.0001)
    p.flush();return group(name+'_ROOT',p.objects,layer=layer)


def street(name='HOME_STREET'):
    # Extend the native ground beyond the rain-shot camera pan. The original
    # 1080-design-unit edge became visible after the 1.45x affine projection.
    p=Draw(name);p.poly([(-100,333),(1500,323.51),(1500,640),(-100,640)],'#716174',-10)
    p.shape([(-100,354),(1500,332.31),(1500,347.75),(-100,383)],'#b5a094',-9,INK,1.1)
    p.poly([(-100,377),(1500,343.10),(1500,350.39),(-100,387)],'#8b8d61',-8)
    for j in range(16):
        x=-90+j*90;p.stroke([(x,358),(x-120,380)],'#8c7e81',.7,-7)
    p.poly([(490,357),(535,357),(1000,633),(886,633)],'#4c405e',-6)
    p.poly([(704,351),(733,350),(309,560),(218,560)],'#4e425f',-6)
    p.poly([(184,357),(194,357),(576,608),(517,612)],'#504461',-6)
    rng=random.Random(2290)
    for i in range(72):
        x=rng.uniform(-40,1020);y=rng.uniform(389,600);w=rng.uniform(7,70);p.stroke([(x,y),(x+w*.46,y+rng.uniform(-4,4)),(x+w,y-rng.uniform(1,7))],rng.choice(['#887382','#5e526b','#9d838e']),.5,-5)
    p.stroke('M-80 427 L1020 383 M-80 436 L1030 390 M-40 521 L1030 463','#aa8f94',1.2,-4)
    p.flush();material_grain(p,['#716174'],145,.07);return group(name+'_ROOT',p.objects)


def front_environment():
    roots={'sky':sky()}
    back=Draw('HOME_DISTANT_NEIGHBOR');boards(back,[(747,241),(851,243),(851,315),(747,316)],16,-38,palette=['#d1c4ba','#c7bcb5','#d7c8ba','#c6b8b2']);boards(back,[(851,243),(951,254),(951,315),(851,315)],16,-37.8);gable_boards(back,[(747,241),(804,199),(851,243)],5,-37.5);back.shape([(804,199),(932,203),(951,254),(851,243)],'#b47d69',-36,INK,1.1);back.stroke([(744,242),(804,197),(854,244)],'#e4c8ac',3,-35.8);window(back,852,277,14,30,-35);back.flush();roots['neighbor']=group('HOME_NEIGHBOR_ROOT',back.objects)
    roots['rear_tree0']=tree('HOME_REAR_TREE0',340,281,70,False,13,-30)
    roots['rear_tree1']=tree('HOME_REAR_TREE1',633,309,78,False,17,-25)
    roots['rear_tree2']=tree('HOME_REAR_TREE2',934,318,80,False,21,-24)
    roots['house']=front_house();roots['grass']=grass(region=(-50,320,1020,352),count=800,layer=1)
    roots['street']=street();roots['fence']=fence();roots['bike']=bicycle()
    roots['front_tree']=tree('HOME_PINK_FOREGROUND_TREE',184,353,113,True,16,16)
    p=Draw('HOME_LAMPPOST');p.stroke([(205,-30),(205,359)],'#292d44',9,0);p.shape([(197,349),(213,349),(216,360),(194,360)],'#33334a',.2,INK,1);p.flush();roots['post']=group('HOME_LAMPPOST_ROOT',p.objects,layer=20)
    return roots
