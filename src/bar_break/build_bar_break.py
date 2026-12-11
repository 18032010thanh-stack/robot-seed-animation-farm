"""Camera-specific native cel artwork for source195–261 and262–282.
Source N is Blender N+1. No image/movie textures or source-pixel playback.
"""
import argparse,importlib.util,math,random,sys
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
art=module('bar_contours',ROOT/'lifter_closeup.py')
env=module('bar_materials',ROOT/'stadium'/'build_environment.py')
H=540;INK='#181627';RND=random.Random(195282);PARENT=None

def sampled(points,closed=True):
    out=[];n=len(points)
    for i in range(n if closed else n-1):
        a=points[(i-1)%n] if closed or i else points[0];b=points[i];c=points[(i+1)%n];d=points[(i+2)%n] if closed or i+2<n else points[-1]
        for k in range(6):
            t=k/6;out.append(tuple(.5*(2*b[j]+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t*t*t) for j in(0,1)))
    if not closed:out.append(points[-1])
    return out
def P(name,pts,c,z,stroke=INK,w=1,smooth=True,parent=None):
    if bpy.data.objects.get(name):name=name+'_'+str(len(bpy.data.objects))
    o=art.path(name,sampled(pts) if smooth else pts,z,c,stroke,w,False,parent=parent or PARENT)
    if stroke:bpy.data.objects[name+' ink'].scale.z=.001
    return o
def L(name,pts,c,z,w=1,smooth=True,parent=None,closed=False):
    o=art.line(name,sampled(pts,closed) if smooth else pts,z,c,w,False,parent=parent or PARENT);o.scale.z=.001;o.data.splines[0].use_cyclic_u=closed;return o
def E(name,x,y,rx,ry,c,z,stroke=None,w=1,parent=None):return P(name,[(x+rx*math.cos(i*math.tau/64),y+ry*math.sin(i*math.tau/64)) for i in range(64)],c,z,stroke,w,False,parent)
def R(name,x,y,w,h,c,z,stroke=None,sw=1,parent=None):return P(name,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,z,stroke,sw,False,parent)
def batch(name,faces,cols,z,parent=None):return env._batch(name,faces,cols,z,parent or PARENT)
def empty(name):return art.empty(name)
def transform(o,states):
    for f,x,y,sx,sy,a in states:
        o.location=(x,H-y,o.location.z);o.scale=(sx,sy,1);o.rotation_euler.z=-math.radians(a)
        for p in('location','scale','rotation_euler'):o.keyframe_insert(p,frame=f+1)
def opacity(o,states):
    m=o.data.materials[0].copy();o.data.materials[0]=m;n=m.node_tree.nodes;l=m.node_tree.links;em=next(x for x in n if x.type=='EMISSION');out=next(x for x in n if x.type=='OUTPUT_MATERIAL')
    tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(tr.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
    for f,a in states:mix.inputs[0].default_value=a;mix.inputs[0].keyframe_insert('default_value',frame=f+1)
def morph(name,frames,poses,c,z,stroke=INK,w=1,smooth=True,closed=True,parent=None):
    assert len(frames)==len(poses) and len(set(map(len,poses)))==1,name
    ps=[sampled(p,closed) if smooth else p for p in poses]
    o=P(name,ps[0],c,z,stroke,w,False,parent) if closed else L(name,ps[0],c,z,w,False,parent)
    targets=[o]+([bpy.data.objects[name+' ink']] if closed and stroke else [])
    for ob in targets:
        ob.shape_key_add(name='Basis')
        for i,(f,points) in enumerate(zip(frames,ps)):
            key=ob.shape_key_add(name='Authored source '+str(f))
            for p,(x,y) in zip(key.data,points):p.co=(x,H-y,0)
            if i:key.value=0;key.keyframe_insert('value',frame=frames[i-1]+1)
            key.value=1;key.keyframe_insert('value',frame=f+1)
            if i<len(frames)-1:key.value=0;key.keyframe_insert('value',frame=frames[i+1]+1)
    return o
def inside(x,y,poly):
    yes=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if(a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:yes=not yes
    return yes
def sky(close=False):
    o=R('Native blue sky',-500,-400,1900,1400,'#438fc8',-10);m=env._procedural_material('BarSky',['#3588c6','#75b0d9'],.004,3,(1,1,0));o.data.materials[0]=m
    if not close:
        n=m.node_tree.nodes;l=m.node_tree.links;em=next(x for x in n if x.type=='EMISSION');geo=next(x for x in n if x.type=='NEW_GEOMETRY');d=n.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.inputs[1].default_value=(520,545,-100);l.new(geo.outputs['Position'],d.inputs[0]);r=n.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=10;r.inputs['From Max'].default_value=560;r.inputs['To Min'].default_value=.94;r.inputs['To Max'].default_value=.08;l.new(d.outputs['Value'],r.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.inputs[2].default_value=art.rgba('#f5edcc');old=em.inputs[0].links[0].from_socket;l.new(old,mix.inputs[1]);l.new(r.outputs[0],mix.inputs[0]);l.new(mix.outputs[0],em.inputs[0])
def turf(horizon,interaction):
    o=R('Procedural pitch',-500,horizon,1900,1200,'#82a74a',-1);o.data.materials[0]=env._procedural_material('BarPitch',['#548432','#a0bd56'],.055,3,(.35,2.6,1))
    if interaction:
        m=o.data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links;em=next(x for x in n if x.type=='EMISSION');geo=next(x for x in n if x.type=='NEW_GEOMETRY');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.65;noise.inputs['Detail'].default_value=3;l.new(geo.outputs['Position'],noise.inputs[0]);ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=art.rgba('#66963b');ramp.color_ramp.elements[1].color=art.rgba('#b5cd6b');l.new(noise.outputs['Fac'],ramp.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.6;old=em.inputs[0].links[0].from_socket;l.new(old,mix.inputs[1]);l.new(ramp.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],em.inputs[0])
    for i in range(12):
        y=horizon+5+i*i*1.55;o=P('Mown band '+str(i),[(-100,y),(1060,y-2),(1060,y+4+i*.6),(-100,y+6+i*.6)],'#b3c570' if i%2 else '#6c973e',-.99,None,smooth=False);opacity(o,[(195 if interaction else 262,.23),(261 if interaction else 282,.23)])
    faces=[];cols=['#71a140','#89b34d','#a1c15a','#658e36','#b1c76a','#5b8737']
    for _ in range(10000):
        x=RND.uniform(-70,1030);y=RND.uniform(horizon+4,610);s=(y-horizon)/190;h=RND.uniform(.3,2.5)*s;w=RND.uniform(.1,.55)*s;faces.append(([(x-w,y),(x+w,y),(x+RND.uniform(-1,1)*s,y-h)],RND.randrange(6)))
    batch('Pitch grass blades',faces,cols,-.98)
    R('Track dark',-100,horizon-6,1200,5,'#4e4b52',-.95);R('Track red',-100,horizon-4,1200,2.5,'#a76146',-.94);R('Track edge',-100,horizon-1,1200,.8,'#e1d7bd',-.93)
    if interaction:L('Diagonal chalk line',[(706,516),(982,369)],'#eee9c8',-.9,2.3,False)
def crowd(poly,top,bottom,z):
    P('Grandstand concrete',poly,'#ada8aa',z,'#787b91',.7,False);faces=[];cols=['#e0dbbf','#b4c8d8','#526f99','#548e99','#a77577','#cd8a7c','#acaa63','#8faac0','#cfc2b9','#527b67','#ede6cb','#787793','#876c8c','#c4a17a']
    for row in range(100):
        y=90+row*2.6
        for col in range(355):
            x=-10+col*2.8+RND.uniform(-.8,.8);yy=y+RND.uniform(-.8,.8)
            if yy<top(x)+2 or yy>bottom-3 or not inside(x,yy,poly):continue
            w=RND.uniform(.4,1.3);h=RND.uniform(.6,1.7);faces.append(([(x-w,yy),(x+w,yy),(x+w*.65,yy-h),(x-w*.65,yy-h)],RND.randrange(len(cols))))
    batch('Crowd native colored cells',faces,cols,z+.1)
def train(x,y,w,h,z):
    for k in range(8):
        xx=x+k*w;R('Rail wagon',xx,y,w-2,h,'#303449',z,'#404254',.65)
        for j in range(5):R('Wagon rib',xx+4+j*(w-7)/5,y+2,1.4,h-4,'#4b4f69',z+.01)
        R('Wagon stripe',xx+8,y+10,w-21,6,'#39435a',z+.02)
        for wx in[xx+w*.25,xx+w*.74]:E('Train wheel',wx,y+h+1,3,3.3,'#252c3e',z+.03)
    L('Railway rails',[(x-10,y+h+4),(x+8*w,y+h+4)],'#b8bbb2',z+.05,1,False)
def trees(items,z):
    for x,y,rx,ry in items:
        L('Tree trunk',[(x,y+45),(x,y+10),(x-10,y-1)],'#647466',z,2);E('Tree foliage',x,y,rx,ry,'#779b5f',z+.1)
        for j in range(36):
            xx=x+RND.uniform(-rx*.8,rx*.8);yy=y+RND.uniform(-ry*.7,ry*.7);rr=RND.uniform(3,9);pts=[(xx+math.cos(k*math.tau/9)*rr*RND.uniform(.7,1.15),yy+math.sin(k*math.tau/9)*rr*.7*RND.uniform(.7,1.15)) for k in range(9)];P('Leaf cluster',pts,RND.choice(['#8eaa72','#a0b77c','#678b65','#acc47b']),z+.15+j*.001,None)
def background_A():
    sky();turf(333,True);poly=[(-20,112),(105,123),(285,146),(501,169),(728,191),(927,303),(978,321),(-20,321)];top=lambda x:112+x*.11 if x<728 else 192+(x-728)*.56;crowd(poly,top,321,-6)
    for i in range(11):
        x=-22+i*78;ty=top(x);P('Stand staircase',[(x,ty),(x+9,ty+1),(x+75,320),(x+64,320)],'#c0c0c3',-5.8,None,smooth=False);L('Stair edge',[(x+8,ty+2),(x+74,319)],'#828a9e',-5.7,.65,False)
    L('Stand top rim',[(-20,110),(728,190),(930,304)],'#d4d1c7',-5.7,1.2,False)
    for i in range(12):
        x=45+i*73;yy=top(x)-30;L('Banner mast',[(x,yy),(x,top(x)+3)],'#9ba0a7',-5.5,.55,False);R('Top flag',x-19,yy,19,7,['#718c6f','#b4a26b','#5c7da4'][i%3],-5.4)
    for i in range(15):
        x=20+i*60;y=188+i*6.8;R('Stand upright banner',x,y,10,320-y,['#d7d5c5','#296b54','#2f5796'][i%3],-5.3,'#858f9c',.6)
        for j in range(4):L('Banner insignia',[(x+2,y+8+j*12),(x+6,y+9+j*12),(x+4,y+14+j*12)],'#b9c3bc',-5.2,.7)
    train(-35,281,59,42,-5);trees([(833,274,28,16),(872,266,32,22),(919,266,39,26),(967,260,41,22)],-5.2)
def background_B():
    sky(True);turf(356,False);P('Campus hill',[(523,256),(674,186),(802,224),(835,294)],'#747f80',-7,None,smooth=False);R('Campus house',618,244,170,58,'#d9d4ba',-6);P('House roof',[(618,244),(654,222),(791,246)],'#696e78',-5.9,None,smooth=False)
    for x in range(628,780,19):R('House window',x,266,8,14,'#424e6a',-5.8)
    trees([(630,248,34,32),(670,243,38,31),(712,251,35,28),(755,250,31,24)],-5.7)
    crowd([(783,288),(959,112),(1030,100),(1030,345),(780,345)],lambda x:288-(x-783),346,-5.3)
    for x in range(798,1021,40):L('Right stand aisle',[(x,345),(x+37,288-(x+37-783))],'#c4bbaa',-5.1,3,False)
    for x,y in[(801,251),(845,208),(887,169),(930,126)]:R('Right stand pillar',x,y,8,345-y,'#344e71',-5,'#737a88',.5)
    train(620,293,48,43,-4.7);wall=P('Cream gym wall',[(-50,192),(604,220),(604,351),(-50,353)],'#ddd2b7',-4.5,'#7d7375',1,False);wall.data.materials[0]=env._procedural_material('ReactionWall',['#d8cbb3','#eee3c9'],.065,3)
    for row in range(6):
        for col in range(20):
            x=-25+col*32;y=198+row*27+x*.043
            if y<349:P('Gym stone',[(x,y),(x+31,y+1.4),(x+31,min(y+27,350)),(x,min(y+25.6,350))],RND.choice(['#e3d7c0','#ded0b6','#e9ddc5','#d8cbb4']),-4.4,None,smooth=False)
    L('Gym coping',[(-30,191),(604,218)],'#aaa49b',-4.3,1.1,False);P('Electronic board frame',[(-15,20),(126,39),(125,197),(-15,190)],'#263753',-4.1,'#aaa896',1.4,False);P('Board face',[(-10,30),(116,47),(115,188),(-10,183)],'#192e4b',-4,'#4e6382',1,False)
    faces=[]
    for row in range(29):
        for col in range(24):
            x=-9+col*5.1;y=36+row*5+x*.105;faces.append(([(x,y),(x+2,y+.2),(x+2,y+2.3),(x,y+2.1)],(row+col)%2))
    batch('Board LED grid',faces,['#29415e','#304966'],-3.9);R('Speaker support',132,96,22,91,'#424c63',-3.8,'#313b55',1)
    for y in range(101,183,21):R('Speaker panel',135,y,16,15,'#667180',-3.7,'#3b4760',.6)
    L('Blue flag mast',[(201,22),(202,201)],'#b0b1ae',-3.6,.9,False);R('High blue flag',141,25,59,33,'#265eaa',-3.5,'#54799d',.6)
    for x in[151,165,179,192]:L('Flag seam',[(x,27),(x,56)],'#254778',-3.4,.7,False)
    R('Weight tree post',792,370,15,163,'#384357',1.2);P('Weight tree foot',[(764,526),(842,525),(865,539),(756,542)],'#37404f',1.3,INK,.6,False)
    for x,y,s in[(795,423,1),(796,490,1.2)]:
        for j in range(4):E('Stored plate',x+j*8,y,19*s,24*s,['#44475d','#54536a'][j%2],1.4+j*.03,INK,.7)
        E('Stored plate ring',x,y,13*s,17*s,'#737084',1.7,'#2c354b',1);E('Stored plate hole',x,y,5*s,7*s,'#3c415a',1.8)
    R('Bench top',849,393,140,5,'#6c4f51',1.2,INK,.5)
    for x in[865,965]:R('Bench leg',x,398,8,36,'#34527a',1.3)
    R('Bench blue bin',886,407,30,20,'#2c61a1',1.4)
    for x in[878,930]:R('Bench bottle',x,381,4,12,'#b1b9b0',1.4,'#3b4f6c',.45)
    P('Blue rack tripod',[(605,405),(612,404),(622,531),(650,542),(646,546),(608,534),(598,539),(596,533)],'#1e4e8f',1.4,INK,.7,False);L('Rack edge',[(609,419),(614,526)],'#6f91a2',1.5,.8,False);P('Discarded belt',[(136,492),(155,486),(186,488),(210,483),(198,496),(170,503),(145,502)],'#4c3b48',1.2,'#68505a',.6,False)

def hero_A():
    global PARENT
    root=empty('Interaction hero stance');PARENT=root
    P('Hero shorts',[(627,487),(700,487),(707,580),(622,580)],'#26334f',4,INK,1.4)
    P('Hero neck chest',[(648,304),(690,305),(691,321),(710,341),(692,364),(642,367),(623,352),(632,331),(645,318)],'#e1dced',5,INK,2)
    P('Hero neck cool shade',[(650,306),(689,307),(685,321),(669,337),(652,343),(648,338),(656,324)],'#aca5c5',5.1,None)
    L('Hero neck tendon',[(654,312),(655,329),(648,340)],'#9b92b3',5.2,1);L('Hero collarbone',[(633,344),(644,343),(652,346)],'#a49cb8',5.2,1)
    P('Hero far arm',[(622,346),(617,362),(617,392),(614,435),(611,471),(612,489),(628,490),(630,463),(632,420),(634,376)],'#ddd7eb',5.5,INK,1.8);L('Hero far arm crease',[(623,365),(626,397),(622,434),(620,469)],'#a69cbf',5.6,1)
    P('Hero near arm',[(702,344),(721,357),(728,381),(725,410),(727,448),(729,482),(719,492),(704,487),(703,458),(700,427),(694,397),(695,368)],'#e5deed',5.5,INK,2)
    P('Hero arm lavender edge',[(716,365),(723,383),(721,406),(722,444),(725,477),(720,487),(713,482),(714,447),(708,417),(711,392)],'#b1a7c8',5.6,None)
    L('Hero biceps line',[(704,368),(709,384),(714,392)],'#968aac',5.7,1);L('Hero elbow line',[(710,399),(708,414),(713,425)],'#968aac',5.7,1)
    P('Hero golden tank',[(624,349),(632,357),(652,363),(675,363),(694,355),(700,344),(700,362),(693,385),(699,427),(701,487),(676,496),(628,493),(628,450),(626,411),(619,372)],'#cea14b',6,INK,1.6)
    P('Hero tank sun',[(632,370),(649,373),(683,365),(678,385),(660,394),(641,389)],'#d7b260',6.1,None);P('Hero tank side',[(693,370),(690,392),(697,429),(697,483),(686,489),(686,450),(689,408),(681,393)],'#b58b3f',6.1,None);L('Hero tank neckline',[(628,355),(650,366),(676,366),(694,357)],'#80613b',6.2,.7)
    R('Hero stitched chest patch',644,425,25,31,'#d7b672',6.3)
    for x in[645,651,657,663]:L('Patch stitch',[(x,425),(x+3,425)],'#8e7449',6.4,.5,False)
    for y in[429,435,441,447,453]:L('Patch side stitch',[(644,y),(644,y+3)],'#8e7449',6.4,.5,False)
    P('Hero sash wrap',[(627,452),(651,457),(680,454),(702,451),(702,465),(675,471),(649,471),(627,465)],'#975c73',6.6,INK,1);L('Sash ridges',[(630,459),(653,464),(680,461)],'#bc8192',6.7,.7)
    P('Hero long sash tail',[(672,461),(686,461),(699,580),(672,580)],'#8d536e',6.8,INK,1);P('Hero second sash tail',[(673,461),(681,467),(674,580),(653,580)],'#ad7388',6.9,INK,1);E('Hero knot',679,461,10,9,'#a16880',7,INK,1);L('Sash knot crease',[(672,456),(678,466),(684,456)],'#67435b',7.1,.7)
    for x in[600,699]:
        P('Hero wrist cuff',[(x,474),(x+29,475),(x+32,480),(x+31,502),(x+1,502),(x-2,496)],'#3c3a4e',7.2,INK,1.5,False);R('Wrist clasp',x+7,483,9,12,'#83828c',7.3,'#282d43',.7);R('Wrist inset',x+9,486,5,7,'#46475e',7.4)
        for j in range(4):R('Cuff lettering',x+19+j*2.2,484,1.1,8,'#9695a0',7.4)
    P('Hero near fingers',[(706,502),(726,502),(727,523),(722,540),(714,546),(706,537)],'#e0daeb',7.5,INK,1.3)
    for x in[711,715,719]:L('Hero finger seam',[(x,516),(x+1,535)],'#9d94b5',7.6,.55)
    P('Hero far fingers',[(611,503),(628,503),(625,528),(617,540),(610,528)],'#d7d0e7',7.5,INK,1.2)
    head=[(668,161),(697,166),(722,182),(739,207),(746,234),(742,261),(727,286),(705,304),(678,313),(651,310),(626,298),(607,279),(596,255),(594,230),(600,204),(617,181),(643,166)]
    P('Hero round head',head,'#e0dced',9,INK,2.3);P('Hero head crescent',[(744,233),(740,260),(727,286),(705,304),(678,313),(650,310),(625,297),(608,280),(621,289),(648,294),(674,296),(700,288),(724,271),(736,251)],'#bbb2d0',9.1,None)
    P('Hero head sun rim',[(669,163),(697,168),(722,185),(736,208),(742,231),(740,239),(733,215),(717,191),(694,176),(666,170),(640,173),(618,186),(604,206),(600,215),(601,203),(619,179),(644,166)],'#fff0c0',9.2,None);L('Hero final head ink',head,INK,9.3,2.2,closed=True)
    L('Hero curl',[(662,162),(659,147),(650,136),(640,138),(637,146),(642,153),(650,151),(651,146)],INK,9.4,3);L('Hero near brow',[(630,220),(659,205)],INK,9.5,1.9,False);L('Hero far brow',[(600,212),(610,221)],INK,9.5,1.8,False)
    P('Hero near eye',[(636,226),(652,222),(652,234),(646,241),(639,237)],INK,9.6,None);P('Hero far eye',[(601,224),(608,227),(606,240),(602,236)],INK,9.6,None);E('Hero eye glint',644,227,2,1,'#ece8f1',9.7);L('Hero flat mouth',[(620,261),(634,261)],INK,9.7,1.6,False)
    PARENT=None
    for f,dx,dy in[(195,0,0),(220,-1,-1),(240,-3,-2),(261,-3,-2)]:root.location=(dx,-dy,0);root.keyframe_insert('location',frame=f+1)

def profile_head():
    P('Profile face',[(293,66),(342,66),(366,80),(371,101),(380,125),(386,136),(379,143),(374,140),(374,161),(365,175),(342,179),(318,169),(300,149),(287,122)],'#c68c72',5.2,INK,1.1)
    P('Profile cheek light',[(330,93),(349,83),(365,91),(371,110),(376,129),(369,143),(356,146),(342,137),(333,121)],'#d6a085',5.25,None)
    hair=[(284,131),(279,112),(279,80),(284,56),(291,59),(297,56),(303,59),(308,57),(314,60),(322,58),(330,61),(337,60),(345,62),(353,60),(361,63),(369,62),(376,65),(376,89),(370,102),(365,92),(356,96),(345,102),(335,102),(326,111),(318,121),(307,128),(296,136)]
    P('Profile auburn hair',hair,'#793124',5.3,INK,1.2,False);P('Profile hair sun rim',hair[3:17]+[(373,70),(360,68),(343,67),(325,65),(308,63),(292,62),(284,62)],'#f5d7a1',5.35,None,smooth=False)
    P('Profile hair plane',[(310,122),(328,106),(341,102),(353,93),(369,91),(365,104),(354,108),(344,116),(331,118),(323,132)],'#92533d',5.36,None)
    P('Profile beard',[(301,128),(312,129),(322,141),(335,150),(347,155),(362,153),(372,145),(376,142),(376,162),(369,176),(350,182),(330,177),(315,166),(304,149)],'#713029',5.4,INK,.85);P('Profile beard light',[(363,152),(372,146),(374,161),(368,174),(358,178),(361,168)],'#99533b',5.43,None)
    P('Profile ear',[(305,113),(309,109),(317,113),(320,122),(317,132),(311,137),(305,133),(302,124)],'#d39f7d',5.5,'#845444',.65);L('Profile ear helix',[(307,117),(312,115),(316,122),(313,129),(309,125),(310,120)],'#8f5d4d',5.53,.55);L('Profile neck',[(304,132),(306,150),(319,175),(313,192)],'#714d45',5.54,.8)
    L('Profile forehead crease',[(350,89),(357,91),(363,96)],'#98644d',5.55,.45);P('Profile eyebrow',[(349,104),(358,101),(365,106),(365,109),(358,107),(350,109)],'#613227',5.6,None)
    eye=P('Profile eye white',[(349,112),(356,108),(364,111),(362,116),(356,117)],'#e5dcca',5.7,'#5e403c',.4);iris=E('Profile iris',359,113,2,2.5,'#45565c',5.72,'#252c31',.4);spark=E('Profile eye spark',359.3,112.2,.6,.6,'#f3ead3',5.74);upper=L('Profile upper lid',[(349,112),(356,108),(364,111)],'#3d2929',5.76,.5);lid=L('Profile closed eye',[(350,113),(356,114),(364,112)],'#543931',5.78,.7)
    for ob in[eye,bpy.data.objects['Profile eye white ink'],iris,bpy.data.objects['Profile iris ink'],spark,upper]:
        for sp in ob.data.splines:
            for pt in sp.points:pt.co.x=357+(pt.co.x-357)*.85;pt.co.y=(H-112)+(pt.co.y-(H-112))*.6
    for j in range(3):L('Profile strain wrinkle '+str(j),[(348-j*3,103+j*3),(352-j*2,101+j*3)],'#95604b',5.79,.4,False)
    for o in[eye,bpy.data.objects['Profile eye white ink'],iris,bpy.data.objects['Profile iris ink'],spark,upper]:
        for f,v in[(195,False),(226,False),(227,True),(229,True),(230,False),(239,False),(240,True),(261,True)]:o.hide_render=v;o.keyframe_insert('hide_render',frame=f+1)
    for f,v in[(195,True),(226,True),(227,False),(229,False),(230,True),(239,True),(240,False),(261,False)]:lid.hide_render=v;lid.keyframe_insert('hide_render',frame=f+1)
    L('Profile lower eye wrinkle',[(350,121),(357,123),(363,121)],'#99634f',5.78,.45);L('Profile nose bridge',[(367,110),(370,123),(374,133),(382,135)],'#895644',5.8,.65);L('Profile nostril',[(371,137),(375,136),(378,139)],'#5e3d32',5.8,.55);P('Profile teeth',[(371,151),(375,150),(375,163),(372,165)],'#e4d5b7',5.9,'#351e25',.5,False)
    for y in[155,159,163]:L('Profile tooth seam',[(372,y),(375,y)],'#977a66',5.95,.3,False)

def lifter_A():
    global PARENT
    root=empty('Lifter shifting torso');PARENT=root
    P('Lifter near leg',[(180,471),(261,467),(328,562),(258,601),(188,530)],'#ae796b',3,INK,1.5);P('Lifter far leg',[(281,463),(331,455),(381,532),(364,592),(314,553)],'#c38d76',3.1,INK,1.4)
    P('Lifter singlet',[(222,171),(247,164),(281,181),(303,193),(345,212),(362,278),(358,344),(337,397),(264,420),(177,403),(165,341),(171,266),(192,210)],'#1e3e82',4,INK,1.8);P('Lifter singlet side',[(274,349),(334,337),(346,355),(333,391),(277,409),(227,400)],'#284f9a',4.1,None);P('Lifter pale stripe',[(175,323),(188,326),(192,380),(185,400),(173,394)],'#d1cdb6',4.1,None,smooth=False)
    P('Lifter shorts',[(172,392),(257,400),(328,384),(345,439),(365,477),(331,500),(271,529),(207,568),(172,516),(158,468)],'#19387f',4.2,INK,1.8);P('Shorts blue plane',[(172,402),(217,414),(253,449),(298,484),(265,528),(205,564),(176,520),(160,466)],'#12316f',4.25,None);L('Shorts cream piping',[(207,562),(266,521),(330,491),(362,472)],'#e1d4b8',4.3,2.2,False);L('Short seam',[(257,418),(285,453),(319,481)],'#132b60',4.31,.9)
    P('Lifter leather belt',[(175,376),(211,388),(267,395),(323,386),(340,377),(340,398),(326,414),(271,424),(211,414),(171,399)],'#4c2e30',4.5,INK,1.2);L('Belt stitch',[(177,379),(222,391),(273,398),(330,387)],'#8b6555',4.6,.7);L('Belt silver buckle',[(310,398),(317,395),(324,396),(322,401),(312,404),(306,402),(318,398)],'#b9bec2',4.7,.9)
    P('Lifter neck chest',[(275,123),(334,130),(337,178),(357,207),(365,244),(348,275),(320,289),(296,282),(280,247),(263,208),(234,190)],'#b87f6d',4.6,INK,1.2);P('Chest sun',[(327,160),(337,182),(351,208),(362,245),(345,269),(327,274),(316,231),(311,194)],'#d4a184',4.7,None);P('Collar sun rim',[(275,124),(279,133),(265,162),(240,184),(226,187),(242,173),(263,150)],'#f1cc96',4.75,None);L('Lifter collarbone',[(298,224),(312,228),(330,225)],'#795344',4.8,.65);L('Lifter chest crease',[(316,245),(324,272)],'#825745',4.8,.65)
    P('Left singlet strap',[(229,176),(246,168),(263,172),(270,187),(277,225),(288,258),(300,279),(286,278),(270,246),(257,211),(252,189)],'#23478b',4.9,None);P('Right singlet strap',[(334,184),(345,197),(352,222),(356,248),(344,270),(334,276),(341,251),(340,222)],'#1d3e81',4.9,None);profile_head();PARENT=None
    for f,dx,dy in[(195,-79,-17),(200,-54,-19),(210,-12,-11),(220,-3,-4),(225,0,0),(235,-4,1),(240,-12,-5),(261,-15,-6)]:root.location=(dx,-dy,0);root.keyframe_insert('location',frame=f+1)
    fs=[195,210,225,240,261]
    near=[[(104,206),(129,190),(164,197),(209,218),(257,244),(297,259),(339,287),(352,310),(341,337),(306,341),(266,324),(219,310),(174,296),(132,278),(108,252)],[(144,197),(174,181),(205,189),(230,220),(247,259),(273,294),(312,309),(349,289),(372,294),(372,320),(343,343),(306,362),(272,351),(236,330),(211,300)],[(166,196),(194,181),(224,193),(240,222),(250,264),(275,294),(315,300),(354,276),(377,277),(384,304),(353,329),(314,350),(274,359),(241,342),(214,311)],[(172,188),(198,175),(226,188),(244,222),(254,268),(267,296),(310,299),(350,274),(375,274),(383,303),(347,329),(304,348),(263,355),(235,342),(215,310)],[(169,187),(197,174),(225,188),(243,222),(252,267),(266,294),(309,296),(348,273),(372,274),(380,302),(346,327),(303,346),(261,353),(233,340),(212,307)]]
    morph('Near shoulder folded arm',fs,near,'#ba8779',6.1,w=1.6);morph('Shoulder sun rim',fs,[[p[0],p[1],p[2],(p[2][0]+2,p[2][1]+3),(p[1][0],p[1][1]+3),(p[0][0]+3,p[0][1]+5)] for p in near],'#f5d5a0',6.2,None)
    morph('Near arm lower shade',fs,[[p[0],(p[0][0]+14,p[0][1]+47),p[-2],p[-3],p[-4],(p[-4][0]-7,p[-4][1]-15),(p[-3][0]+3,p[-3][1]-19),(p[-2][0]+7,p[-2][1]-19)] for p in near],'#a87168',6.25,None);morph('Biceps contour',fs,[[p[0],(p[0][0]+28,p[0][1]+77),(p[-2][0]+8,p[-2][1]-5)] for p in near],'#764f48',6.3,None,.7,True,False)
    far=[[(280,215),(317,237),(351,257),(395,264),(435,289),(452,300),(445,320),(418,319),(384,306),(341,297),(308,278)],[(356,211),(372,244),(393,272),(422,283),(452,279),(468,293),(459,314),(436,319),(404,306),(379,290),(364,265)],[(359,213),(378,247),(393,274),(422,289),(457,280),(478,294),(470,316),(441,325),(408,313),(382,294),(365,269)],[(350,207),(369,243),(390,276),(419,290),(454,281),(476,296),(468,317),(440,327),(407,315),(381,295),(363,269)],[(347,206),(366,242),(388,275),(417,289),(452,279),(474,294),(466,315),(438,325),(405,313),(379,293),(360,266)]]
    morph('Far folded arm',fs,far,'#cfaa90',5.9,w=1.1);morph('Far forearm chalk shade',fs,[[p[3],p[4],p[5],p[6],p[7],p[8],(p[8][0]+3,p[8][1]-9)] for p in far],'#b6a0ae',6,None)
    grips=[[(355,315),(449,313)],[(371,292),(467,302)],[(383,270),(479,298)],[(372,272),(468,298)],[(369,271),(465,296)]]
    for side in range(2):
        centers=[g[side] for g in grips]
        def rel(pts):return [[(x+px,y+py) for px,py in pts] for x,y in centers]
        morph('Gold cuff '+str(side),fs,rel([(-29,-5),(-20,-11),(-12,3),(-15,17),(-24,20),(-31,9)]),'#b59035',7,w=.65);morph('Gold cuff edge '+str(side),fs,rel([(-28,-5),(-24,-7),(-20,7),(-21,16),(-25,17),(-29,5)]),'#ecd891',7.05,None);morph('Chalk palm '+str(side),fs,rel([(-18,-7),(-9,-16),(5,-16),(17,-4),(17,12),(7,20),(-9,18),(-18,8)]),'#c7bdc1',7.2,w=.85)
        for j in range(4):
            morph('Grip finger %d %d'%(side,j),fs,rel([(-17+j*7,-15),(-9+j*7,-17),(-3+j*7,-10),(-6+j*7,2),(-11+j*7,9),(-16+j*7,6),(-15+j*7,-3)]),'#dfd8c9',7.3+j*.01,None)
            morph('Grip finger fold %d %d'%(side,j),fs,rel([(-10+j*7,-14),(-4+j*7,-10),(-4+j*7,0),(-9+j*7,9)]),'#655e6a',7.34+j*.01,None,.55,True,False)
        morph('Thumb '+str(side),fs,rel([(-18,-3),(-16,-12),(-8,-11),(-4,-4),(-8,6),(-15,7)]),'#eee4cf',7.4,w=.6)
    for j,base in enumerate([[(273,311),(287,311),(299,321),(308,324),(302,335),(285,339),(276,330)],[(318,308),(331,304),(340,312),(333,321),(323,325),(326,316)],[(287,339),(301,341),(314,338),(320,341),(306,346),(293,346)]]):morph('Forearm chalk '+str(j),fs,[[(x+[-20,-4,0,-4,-7][i],y+[-17,13,0,-2,-4][i]) for x,y in base] for i in range(5)],'#d5c6ca',6.4,None)

def plate(name,states,z,phase=0):
    root=empty(name+' native projection');root.location.z=z*10
    def pts(r):return [(r*math.cos(i*math.tau/96),H-r*math.sin(i*math.tau/96)) for i in range(96)]
    o=P(name+' steel',pts(1),'#565971',0,INK,.012,False,root);o.data.materials[0]=env._procedural_material(name+' metal',['#454b69','#808094'],.047,4)
    for i,r in enumerate([.97,.92,.83,.77,.35,.23,.14]):L(name+' ring '+str(i),pts(r),'#a5a3ab' if i in[0,2] else '#303851',.02+i*.01,.006 if i<4 else .009,False,root,True)
    E(name+' hub',0,H,.23,.23,'#7d7b90',.12,'#333d5a',.006,root);E(name+' hole',0,H,.115,.115,'#323a56',.14,'#8e8d9a',.007,root)
    for i in range(42):
        a=phase+RND.random()*math.tau;r=RND.uniform(.4,.91);ln=RND.uniform(.015,.09);L(name+' scratch '+str(i),[(r*math.cos(a),H-r*math.sin(a)),((r+ln)*math.cos(a+.025),H-(r+ln)*math.sin(a+.025))],RND.choice(['#96949f','#414a68','#b0a9ac']),.16,.003,False,root)
    for i in range(46):
        a=RND.uniform(1.72,2.37);r=RND.uniform(.54,.71);x=r*math.cos(a);y=H-r*math.sin(a)
        L(name+' worn stamped marking '+str(i),[(x,y),(x+RND.uniform(.012,.026),y+RND.uniform(-.01,.012))],RND.choice(['#a1a0aa','#aaa7ad','#8f92a3']),.17,.004,False,root)
    for i in range(12):
        a=i*math.tau/12;L(name+' rim joint '+str(i),[(.92*math.cos(a),H-.92*math.sin(a)),(math.cos(a),H-math.sin(a))],'#2e3a55',.15,.004,False,root)
    transform(root,states);return root
def bar_A():
    fs=[195,200,210,220,230,240,261]
    poses=[[(249,312),(646,314),(647,329),(247,328)],[(246,294),(647,313),(647,329),(244,309)],[(254,270),(646,314),(646,328),(252,286)],[(246,238),(644,315),(643,330),(244,255)],[(253,239),(643,316),(643,330),(251,255)],[(258,247),(641,315),(641,330),(256,262)],[(258,247),(640,315),(640,330),(257,262)]]
    morph('Bending left steel',fs,poses,'#9c9eae',6.8,w=1.1,smooth=False);morph('Left shaft warm edge',fs,[[p[0],p[1],(p[1][0],p[1][1]+3),(p[0][0],p[0][1]+3)] for p in poses],'#f2e7c6',6.9,None,smooth=False)
    right=[[(694,313),(839,315),(840,328),(693,327)],[(695,313),(820,354),(815,364),(694,327)],[(695,314),(763,351),(757,362),(694,328)],[(699,315),(716,323),(656,428),(642,432)],[(699,315),(715,323),(656,428),(642,432)],[(698,315),(714,323),(655,429),(641,433)],[(698,315),(714,323),(654,429),(640,433)]]
    morph('Right broken shaft',fs,right,'#6f7697',10.2,w=1.25,smooth=False);morph('Right shaft light edge',fs,[[p[0],p[1],(p[1][0]-2,p[1][1]+3),(p[0][0]-2,p[0][1]+3)] for p in right],'#d6d5d9',10.3,None,smooth=False)
    for j in range(4):
        states=[(195,814+j*7,324,39,62,0),(200,816+j*8,385,25,67,27),(210,743+j*17,383+j*10,82,45,15),(218,710+j*39,383+j*8,84+j*8,54+j*3,22),(225,613+j*163,411+j*36,104+j*17,65+j*12,25),(230,296+j*440,361+j*72,227+j*20,208+j*15,22),(234,-150+j*620,330+j*130,320,300,0),(240,-900+j*1200,420,400,360,0),(261,-1600+j*1500,1200,500,500,0)]
        authored={1:{218:(819,407,113,70,20),225:(1100,297,245,205,25),230:(1450,230,310,240,10),234:(1800,210,400,320,0),240:(2300,200,450,350,0),261:(4000,400,500,500,0)},2:{218:(720,441,102,57,17),225:(905,614,200,120,10),230:(1100,1000,290,180,10),234:(1300,1400,330,230,0),240:(1700,1900,400,300,0),261:(3000,3000,500,500,0)},3:{218:(960,365,150,110,20),225:(1400,380,230,190,25),230:(1800,420,300,270,20),234:(2200,500,400,330,0),240:(2700,700,450,400,0),261:(4000,2000,500,500,0)}}
        if j in authored:states=[(f,*authored[j][f]) if f in authored[j] else(f,x,y,rx,ry,a) for f,x,y,rx,ry,a in states]
        plate('Right released plate '+str(j),states,11+j*.3,j)
    for j in range(4):
        states=[(195,225+j*8,303,8,44,3),(200,216+j*17,295,10,60,0),(210,202+j*23,257,12,88,5),(218,95+j*55,241,13+j*4,91,-15),(225,-30+j*82,204,18+j*4,98,21),(230,-240+j*150,130,25+j*7,105,15),(235,-600+j*280,70,40,80,-10),(240,-900+j*385,40,42,55,-25),(250,-1400+j*450,150,42,45,55),(261,-1800+j*600,373,24,33,0)]
        states[0]=(195,225+j*8,303,.05,44,3)
        if j<3:
            for k,row in enumerate(states):
                f,x,y,rx,ry,a=row
                if f==225:states[k]=(f,[-80,-24,107][j],204,[20,27,18][j],98,21)
                if f>=230 and j<2:states[k]=(f,x-220,y,rx,ry,a)
        if j==3:states[-2]=(250,315,200,42,45,55);states[-1]=(261,333,373,24,33,0)
        root=plate('Left released plate '+str(j),states,11.8+j*.15,j+1)
        if j==3:
            for f,z in[(230,12.25),(235,3.0),(240,3.0),(250,3.0),(261,3.0)]:root.location.z=z*10;root.keyframe_insert('location',index=2,frame=f+1)
def debris(shot,start,end):
    for i in range(55 if shot=='A' else 18):
        root=empty('Debris %s %02d'%(shot,i));s=RND.uniform(1.2,5) if shot=='A' else RND.uniform(4,12)
        pts=[(-s,H-s*.7),(s*.5,H-s),(s,H+s*.2),(0,H+s*.8),(-s*.8,H+s*.4)] if shot=='A' else[(-s,H-s*.7),(s,H-s),(s,H+s*.7),(-s,H+s)]
        P('Chip %s %02d'%(shot,i),pts,'#555b74' if shot=='A' else '#d9d5de',13 if shot=='A' else 3,None if shot=='A' else '#8a8398',.4,False,root)
        if shot=='B':
            P('Paper pale fold '+str(i),[(0,H-s*.85),(s,H-s),(s,H+s*.7),(0,H+s*.85)],'#efe9da',3.05,None,.4,False,root);L('Paper crease '+str(i),[(0,H-s*.85),(0,H+s*.85)],'#9794a4',3.1,.4,False,root);x=RND.uniform(-50,1050);y=RND.uniform(0,520);transform(root,[(start,x,y,1,1,RND.uniform(-30,30)),(end,x-180,y-90,1.3,.8,RND.uniform(70,160))])
        else:
            x=RND.uniform(100,950);y=RND.uniform(140,490);transform(root,[(start,699,318,0,0,0),(211,699,318,0,0,0),(230,x,y,1,1,RND.uniform(-90,90)),(261,480+(x-480)*1.7,310+(y-310)*1.7,1.8,1.8,RND.uniform(160,350))])
    if shot=='A':
        fs=[195,239,245,251,256,261];centers=[(-200,300),(-200,300),(150,287),(390,292),(468,356),(590,458)];scales=[.01,.01,.75,.8,1.3,2.1]
        for j in range(2):
            poses=[];base=[(-12,-28),(-6,-34),(-4,-26),(0,-33),(3,-26),(8,-33),(12,-29),(9,-12),(2,3),(-1,21),(-8,37),(-26,28),(-18,10),(-16,-8)]
            for k,((x,y),s) in enumerate(zip(centers,scales)):
                if j==0:x-=330;y-=30;s*=.8
                poses.append([(x+(px+math.sin(k+q*.4)*3)*s,y+py*s) for q,(px,py) in enumerate(base)])
            morph('Torn pennant '+str(j),fs,poses,'#2b69b4' if j==0 else '#eab449',14,INK,.8);morph('Pennant stripe '+str(j),fs,[[p[8],p[9],p[10],p[11]] for p in poses],'#d7e3df' if j==0 else '#f4d28a',14.1,None)
    else:
        fs=[262,269,276,282]
        for j,(col,xx,yy) in enumerate([('#2b66af',810,48),('#e8ba50',29,110)]):
            base=[(-23,-32),(-2,-28),(9,-12),(15,7),(30,19),(27,28),(18,25),(18,36),(10,32),(6,39),(-2,24),(-12,10),(-17,-9)];poses=[]
            for k,f in enumerate(fs):poses.append([(xx+(px+math.sin(q*.6+k)*4)*(1-k*.12)+k*30,yy+py*(1+k*.06)+k*19) for q,(px,py) in enumerate(base)])
            morph('Reaction torn flag '+str(j),fs,poses,col,14,INK,.75);morph('Reaction flag stripe '+str(j),fs,[[p[0],p[1],(p[1][0]+4,p[1][1]+7),(p[0][0]+4,p[0][1]+7)] for p in poses],'#e6e7cf',14.1,None,smooth=False)
def effects_A():
    for i in range(44):
        x=RND.uniform(250,480);y=RND.uniform(280,355);o=E('Chalk dot '+str(i),0,H,1,1,'#fff7e1',12);transform(o,[(195,x,y,1,1,0),(215,x+RND.uniform(-40,40),y+RND.uniform(-30,30),1.3,1.3,0),(240,x+RND.uniform(-90,90),y+RND.uniform(20,60),1,1,0),(261,x+RND.uniform(-100,150),y+RND.uniform(60,150),.7,.7,0)])
    for i in range(18):
        a=RND.uniform(0,math.tau);dx=math.cos(a);dy=math.sin(a);o=P('Impact ray '+str(i),[(699+dx*15,318+dy*15),(699+dx*110+dy*2,318+dy*110-dx*2),(699+dx*200,318+dy*200),(699+dx*110-dy*2,318+dy*110+dx*2)],'#fff9d6',12,None,smooth=False);opacity(o,[(195,.8),(202,.8),(212,0),(261,0)])
    for i in range(36):
        a=RND.uniform(0,math.tau);ln=RND.uniform(180,500);o=P('Field shock ray '+str(i),[(465+math.cos(a)*25,310+math.sin(a)*25),(465+math.cos(a)*ln+2,310+math.sin(a)*ln),(465+math.cos(a)*ln-2,310+math.sin(a)*ln+2)],'#eef2c3' if i%3 else '#365f37',1.8,None,smooth=False);opacity(o,[(195,0),(230,0),(238,.4),(245,.45),(261,.25)])
    for i in range(42):
        o=E('Distant dust cloud '+str(i),i*25-30,315+RND.uniform(-10,7),RND.uniform(9,24),RND.uniform(3,9),'#efe3ca',2.2);opacity(o,[(195,0),(224,0),(232,.8),(261,.7)])
    debris('A',195,261);o=R('Fading impact wash',-20,-20,1000,580,'#fff2cd',22);opacity(o,[(195,.48),(196,.25),(198,0),(261,0)])

def lifter_B():
    fs=[262,269,270,276,277,282]
    P('Reaction blue torso',[(372,258),(412,230),(532,224),(571,267),(620,379),(602,564),(350,565),(337,397)],'#1c3c80',4,INK,1.8);P('Torso blue shadow',[(353,374),(400,403),(434,462),(483,487),(501,559),(349,565)],'#17316e',4.1,None);P('Torso cobalt plane',[(561,332),(592,361),(604,409),(585,461),(565,473),(580,524),(594,564),(520,565),(512,523),(538,480),(548,425)],'#28559a',4.1,None)
    L('Singlet lower crease',[(362,452),(403,456),(435,450)],'#162e63',4.2,.6);L('Singlet right crease',[(516,454),(542,457),(561,444)],'#173267',4.2,.6)
    ch0=[(407,213),(530,212),(545,249),(572,270),(558,315),(541,363),(519,390),(484,405),(451,395),(432,365),(418,326),(405,281),(391,258)];ch1=[(407,205),(531,204),(544,246),(571,268),(557,312),(539,360),(518,389),(483,405),(449,394),(429,363),(415,322),(403,276),(389,254)]
    morph('Reaction chest',fs,[ch0,ch0,ch1,ch1,ch0,ch0],'#e0ab84',4.4,w=1.3);P('Neck left shade',[(408,223),(437,249),(466,266),(481,287),(455,316),(464,348),(511,384),(482,405),(453,395),(429,361),(417,324),(406,279)],'#a57565',4.5,None);L('Left collarbone',[(410,292),(440,300),(454,301)],'#765342',4.6,.7);L('Right collarbone',[(493,299),(525,291),(544,289)],'#785542',4.6,.7);L('Sternum',[(476,324),(477,369)],'#875c47',4.6,.7)
    for side in[0,1]:
        arm=([(366,266),(338,264),(314,277),(293,302),(277,336),(247,379),(217,421),(208,450),(214,475),(236,494),(263,499),(292,489),(320,466),(344,443),(351,415),(335,400),(317,400),(340,370),(361,344),(376,311)] if side==0 else [(575,266),(601,266),(626,279),(647,304),(667,337),(695,377),(727,415),(744,441),(741,464),(723,480),(697,486),(671,479),(645,458),(620,440),(610,411),(626,391),(644,391),(619,364),(592,341),(568,308)])
        poses=[[(x+([0,0,-2,-2,-5,-5][k] if side==0 else[0,0,2,2,5,5][k])*max(0,y-350)/150,y+[0,1,17,17,6,6][k]*max(0,y-340)/160) for x,y in arm] for k in range(6)];morph('Reaction arm '+str(side),fs,poses,'#e2ad83',5.2,w=1.7)
        patch=[(230,419),(249,407),(268,412),(274,431),(281,442),(272,449),(248,440),(237,432)] if side==0 else[(686,400),(710,410),(726,430),(726,449),(712,458),(692,450),(683,434),(674,420)];morph('Arm chalk white '+str(side),fs,[[(x,y+[0,1,15,15,5,5][k]) for x,y in patch] for k in range(6)],'#f2d6b3',5.3,None)
        sh=[(216,439),(232,427),(241,441),(262,454),(286,461),(309,454),(292,482),(269,494),(245,493),(225,481)] if side==0 else[(647,435),(669,448),(694,457),(719,449),(735,437),(736,460),(718,476),(696,480),(672,470),(655,456)];morph('Forearm lavender shadow '+str(side),fs,[[(x,y+[0,1,13,13,5,5][k]) for x,y in sh] for k in range(6)],'#b19caf',5.35,None)
    L('Deltoid sweep',[(296,299),(305,331),(334,342)],'#8e6049',5.4,.85);L('Upper arm crease',[(326,365),(307,397)],'#8e6049',5.4,.65);L('Right deltoid sweep',[(639,298),(630,324),(611,335)],'#8e6049',5.4,.85)
    left=[[(365,146),(391,142),(424,365),(433,551),(406,557),(389,363)],[(337,151),(361,144),(420,376),(440,552),(413,559),(392,380)],[(326,171),(351,166),(415,419),(436,570),(410,574),(389,425)],[(326,171),(351,166),(415,419),(436,570),(410,574),(389,425)],[(350,151),(374,148),(407,409),(414,570),(389,570),(383,414)],[(350,151),(374,148),(407,409),(414,570),(389,570),(383,414)]]
    right=[[(612,89),(637,92),(603,300),(583,554),(554,552),(578,295)],[(588,67),(613,70),(591,300),(576,555),(547,552),(566,295)],[(594,82),(620,84),(600,326),(590,570),(561,571),(576,322)],[(594,82),(620,84),(600,326),(590,570),(561,571),(576,322)],[(633,101),(659,106),(613,339),(579,570),(550,568),(586,334)],[(633,101),(659,106),(613,339),(579,570),(550,568),(586,334)]]
    for side,poses in enumerate([left,right]):
        roundposes=[]
        for q in poses:
            cx=(q[0][0]+q[1][0])/2;cy=(q[0][1]+q[1][1])/2;dx=(q[1][0]-q[0][0])/2;dy=(q[1][1]-q[0][1])/2;length=math.hypot(dx,dy)
            roundposes.append([(cx+dx*math.cos(a)+dy/length*3*math.sin(a),cy+dy*math.cos(a)-dx/length*3*math.sin(a)) for a in[math.pi-i*math.pi/8 for i in range(9)]]+q[2:])
        morph('Reaction steel half '+str(side),fs,roundposes,'#a5a9b7',6.1,w=1.8,smooth=False);morph('Steel cool edge '+str(side),fs,[[p[0],(p[0][0]+8,p[0][1]),(p[5][0]+9,p[5][1]),(p[4][0]+9,p[4][1]),p[4],p[5]] for p in poses],'#525b7f',6.2,None,smooth=False);morph('Steel sunlight '+str(side),fs,[[(p[1][0]-7,p[1][1]+1),(p[1][0]-3,p[1][1]+2),(p[2][0]-4,p[2][1]-5),(p[2][0]-9,p[2][1]-4)] for p in poses],'#eeeccf',6.25,None,smooth=False)
        glints=[]
        for p in poses:
            x,y=p[5];glints.append([(x+3,y-25),(x+5,y-9),(x+12,y+9),(x+8,y+24),(x+16,y+40),(x+15,y+16),(x+21,y-10),(x+14,y+4)])
        morph('Steel diagonal glint '+str(side),fs,glints,'#ececda',6.3,None,smooth=False)
        centers=[(419,529),(430,550),(430,610),(430,610),(403,610),(403,610)] if side==0 else[(548,534),(549,557),(575,615),(575,615),(563,615),(563,615)]
        morph('Broken metal peeled end '+str(side),fs,[[(x-12,y-15),(x-3,y-18),(x+8,y-13),(x+16,y+14),(x+4,y+10),(x-5,y+16)] for x,y in centers],'#c9ced3',6.35,INK,1,smooth=False)
        morph('Broken metal end bright facet '+str(side),fs,[[(x-3,y-17),(x+6,y-13),(x+13,y+11),(x+4,y+8)] for x,y in centers],'#f0edda',6.4,None,smooth=False)
    hands=[[(397,413),(396,421),(395,466),(395,466),(381,449),(381,449)],[(578,395),(576,390),(584,433),(584,433),(587,441),(587,441)]]
    for side,centers in enumerate(hands):
        sign=-1 if side==0 else 1
        def rel(pts):return [[(x+sign*px,y+py) for px,py in pts] for x,y in centers]
        morph('Reaction cuff '+str(side),fs,rel([(56,-19),(78,-17),(89,-6),(88,21),(75,33),(53,26),(47,8)]),'#c59b32',7,w=.8);morph('Cuff gleam '+str(side),fs,rel([(76,-16),(82,-12),(83,8),(78,24),(72,29),(68,24),(74,9)]),'#efcd61',7.05,None)
        for j in range(3):morph('Cuff groove %d %d'%(side,j),fs,rel([(57+j*5,-18),(61+j*5,-2),(60+j*5,14),(56+j*5,26)]),'#9b7625',7.06,None,.5,True,False)
        morph('Reaction palm '+str(side),fs,rel([(-12,-29),(12,-35),(34,-29),(58,-18),(68,-4),(65,22),(47,33),(17,31),(-6,22)]),'#d8cfcc',7.2,w=1);morph('Palm lavender '+str(side),fs,rel([(14,-28),(36,-24),(54,-17),(62,-1),(58,20),(44,28),(16,27),(6,15)]),'#a99aae',7.25,None)
        for j in range(4):
            yy=-27+j*19;morph('Curled finger %d %d'%(side,j),fs,rel([(-18,yy-7),(-7,yy-13),(13,yy-11),(20,yy-4),(18,yy+7),(4,yy+9),(-13,yy+6)]),'#ecd8b9',7.4+j*.01,w=.75)
            morph('Curled finger shade %d %d'%(side,j),fs,rel([(-16,yy+1),(-7,yy+2),(12,yy+2),(18,yy+7),(4,yy+9),(-13,yy+6)]),'#b5a0ad',7.405+j*.01,None)
        morph('Reaction thumb '+str(side),fs,rel([(-8,-29),(9,-38),(26,-34),(39,-24),(30,-13),(17,-17),(1,-15)]),'#e8d8bf',7.35,w=.8)
        for i in range(15):
            dx=RND.uniform(45,80)*sign;dy=RND.uniform(18,40);r=RND.uniform(1,2.8);poses=[[(x+dx+r*math.cos(t*math.tau/12),y+dy+r*math.sin(t*math.tau/12)+k*1.5) for t in range(12)] for k,(x,y) in enumerate(centers)];morph('Chalk granule %d %d'%(side,i),fs,poses,'#f8f0dd',8,None,smooth=False)
    head_B()

def head_B():
    fs=[262,269,270,276,277,282]
    def six(a,b,c=None):return[a,a,b,b,c or a,c or a]
    face0=[(411,154),(421,139),(514,138),(532,155),(532,195),(527,229),(516,251),(495,270),(469,276),(444,266),(423,246),(413,214)];face1=[(408,125),(422,102),(516,103),(534,125),(533,183),(527,215),(515,239),(493,251),(467,253),(442,243),(423,225),(412,191)]
    morph('Reaction face jaw',fs,six(face0,face1),'#dca781',8.2,w=1.2)
    sh0=[(417,166),(439,179),(466,180),(468,210),(461,228),(439,237),(425,228),(417,210)];sh1=[(416,148),(440,155),(468,153),(467,188),(461,211),(439,220),(424,211),(416,187)];morph('Face left shadow',fs,six(sh0,sh1),'#aa7a68',8.25,None)
    h0=[(410,157),(409,112),(414,78),(420,73),(423,77),(428,71),(433,75),(439,71),(445,75),(450,72),(457,75),(463,71),(470,75),(477,72),(484,76),(490,73),(496,77),(503,74),(509,78),(518,80),(528,87),(532,111),(533,152),(528,178),(515,171),(500,177),(474,179),(447,176),(425,166),(416,177)]
    h1=[(410,142),(409,104),(413,71),(420,67),(424,70),(430,65),(436,69),(443,66),(449,69),(455,66),(461,70),(468,66),(475,70),(482,67),(489,70),(496,67),(503,71),(510,69),(518,73),(527,75),(531,82),(533,104),(532,139),(527,157),(516,143),(500,146),(474,146),(446,143),(425,140),(416,156)]
    h1=[(x,y-25 if i==0 or i>=22 else y) for i,(x,y) in enumerate(h1)]
    hair=six(h0,h1);morph('Auburn flattop',fs,hair,'#6f2d25',8.3,w=1.3,smooth=False)
    hp0=h0[:22]+[(530,143),(515,145),(480,144),(449,141),(429,134),(420,119)];hp1=h1[2:21]+[(528,86),(505,90),(480,88),(450,86),(429,82),(417,74)]
    # Resample these two independently authored contours to an equal vertex count.
    def resample_poly(points,count=120):
        p=sampled(points);lengths=[0]
        for a,b in zip(p,p[1:]+p[:1]):lengths.append(lengths[-1]+math.dist(a,b))
        out=[];j=0
        for i in range(count):
            t=lengths[-1]*i/count
            while lengths[j+1]<t:j+=1
            v=(t-lengths[j])/(lengths[j+1]-lengths[j]);a=p[j];b=p[(j+1)%len(p)];out.append((a[0]*(1-v)+b[0]*v,a[1]*(1-v)+b[1]*v))
        return out
    morph('Hair rust top plane',fs,six(resample_poly(hp0),resample_poly(hp1)),'#9e4029',8.35,None,smooth=False)
    morph('Hair cream rim',fs,[[*p[2:22],(p[21][0]-2,p[21][1]+4),*[(x,y+3) for x,y in reversed(p[2:21])]] for p in hair],'#e6b07b',8.4,None,smooth=False)
    e0=[(410,155),(420,159),(423,172),(418,184),(411,183),(405,175),(405,162)];e1=[(409,139),(419,143),(422,157),(417,168),(410,168),(404,158),(404,145)];ears=six(e0,e1);morph('Reaction ear',fs,ears,'#be876b',8.5,w=.7);morph('Ear inner fold',fs,[[(x+3,y+3) for x,y in p[:4]] for p in ears],'#8f6055',8.55,None,.5,True,False)
    b0=[(416,216),(425,234),(438,241),(451,233),(465,227),(480,236),(495,230),(509,233),(525,241),(531,217),(530,243),(520,261),(501,272),(477,278),(453,273),(433,261),(422,243)];b1=[(416,200),(427,215),(439,219),(452,210),(465,204),(480,210),(495,206),(509,208),(525,219),(531,197),(530,224),(520,242),(501,252),(478,255),(453,251),(434,238),(422,220)];morph('Full auburn beard',fs,six(b0,b1),'#6e2d28',8.6,'#432429',.8)
    for side in range(2):
        x=450 if side==0 else 505;br0=([(x-16,192),(x-4,193),(x+11,199),(x+14,202),(x+1,199),(x-12,196)] if side==0 else[(x-16,200),(x-6,194),(x+10,192),(x+13,196),(x+1,197),(x-12,203)]);br1=[(x-16,149),(x-5,143),(x+7,144),(x+14,149),(x+11,153),(x-2,149)];morph('Expressive brow '+str(side),fs,six(br0,br1),'#813a2c',8.7,None)
        e0=[(x-13,201),(x-5,200),(x+8,204),(x+13,206),(x+4,210),(x-5,207)];e1=[(x-14,157),(x-6,151),(x+7,151),(x+14,157),(x+5,163),(x-6,162)];e2=[(x-13,203),(x-5,201),(x+8,203),(x+13,205),(x+4,211),(x-5,209)];eyes=six(e0,e1,e2);morph('Reaction eye white '+str(side),fs,eyes,'#eee8d7',8.8,'#4e3937',.5)
        for j,(r,col) in enumerate([(4.4,'#61797d'),(2.2,'#1e2d35'),(.8,'#f4efdc')]):
            centers=[(x+1,205),(x+1,205),(x,157),(x,157),(x+2,207),(x+2,207)];poses=[[(xx+r*math.cos(t*math.tau/32),yy+r*.92*math.sin(t*math.tau/32)) for t in range(32)] for xx,yy in centers];morph('Iris %d %d'%(side,j),fs,poses,col,8.82+j*.01,None,smooth=False)
        morph('Upper eyelid '+str(side),fs,[p[:4] for p in eyes],'#4b302e',8.87,None,.5,True,False);c0=[(x-10,219),(x,221),(x+9,218)];c1=[(a,b-34) for a,b in c0];morph('Lower eyelid '+str(side),fs,six(c0,c1),'#a06e55',8.88,None,.45,True,False)
    n0=[(475,184),(484,186),(487,205),(486,222),(491,233),(486,239),(478,239),(470,235),(475,222)];n1=[(475,144),(484,146),(487,170),(486,188),(491,200),(486,206),(478,207),(470,203),(475,188)];morph('Long nose light',fs,six(n0,n1),'#efc18e',8.9,None)
    no0=[(466,231),(472,235),(480,237),(490,234),(496,230)];morph('Nose folds',fs,six(no0,[(x,y-33) for x,y in no0]),'#855644',8.95,None,.6,True,False)
    m0=[(440,248),(456,250),(477,251),(501,248),(513,244),(507,258),(487,267),(465,266),(449,258)];m1=[(442,229),(459,226),(478,227),(499,225),(511,224),(507,238),(488,245),(465,243),(449,239)];m2=[(443,253),(460,253),(478,254),(498,252),(509,251),(503,257),(486,260),(466,260),(451,257)];morph('Changing mouth',fs,six(m0,m1,m2),'#251e27',9,INK,.6)
    t0=[(444,250),(460,253),(480,254),(499,251),(510,247),(505,254),(486,260),(466,259),(451,255)];t1=[(446,231),(460,229),(478,230),(497,228),(507,227),(503,234),(486,239),(467,237),(452,235)];t2=[(447,254),(461,255),(478,256),(497,254),(505,253),(500,255),(485,258),(466,257),(452,255)];morph('Visible teeth',fs,six(t0,t1,t2),'#eee3c9',9.05,None)
    for i,x in enumerate(range(452,507,6)):morph('Tooth divider '+str(i),fs,six([(x,252),(x,258)],[(x,229),(x,236)],[(x,254),(x,257)]),'#a49783',9.1,None,.3,False,False)
    c0=[(450,185),(464,187),(479,187),(500,184)];c1=[(449,135),(465,134),(482,135),(502,133)];morph('Forehead strain',fs,six(c0,c1),'#b48267',9.2,None,.45,True,False)

def configure(a,start,end):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=a.samples;sc.cycles.seed=195282;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.cycles.transparent_max_bounces=32;sc.render.threads_mode='FIXED';sc.render.threads=4;sc.render.resolution_x,sc.render.resolution_y=map(int,a.resolution.lower().split('x'));sc.render.resolution_percentage=100;sc.render.fps=30;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.world.color=(0,0,0)
    cam=bpy.data.objects.new('Native source camera',bpy.data.cameras.new('Native source camera'));bpy.context.collection.objects.link(cam);cam.location=(480,270,1500);cam.data.type='ORTHO';cam.data.ortho_scale=960;cam.data.clip_end=2400;sc.camera=cam;sc.frame_start=start+1;sc.frame_end=end+1;sc['source_frame_offset']=1;sc['supported_source_range']=[start,end];sc['representation']='camera-specific native2.5D contour artwork';sc['reference_pixels_loaded']=False;return sc
def main():
    p=argparse.ArgumentParser();p.add_argument('--frame',type=int,default=225);p.add_argument('--output',default='bar_break.png');p.add_argument('--blend',default='');p.add_argument('--resolution',default='1920x1080');p.add_argument('--samples',type=int,default=24);a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not 195<=a.frame<=282:p.error('Supported source ranges195–261 and262–282 only.')
    shot='A' if a.frame<262 else 'B';start,end=(195,261) if shot=='A' else(262,282);sc=configure(a,start,end)
    if shot=='A':background_A();hero_A();lifter_A();bar_A();effects_A()
    else:
        background_B();lifter_B();debris('B',262,282)
        for f,zoom,cy in[(262,1,270),(269,1.025,267),(270,1.04,268),(276,1.065,267),(277,1.16,272),(282,1.18,271)]:sc.camera.data.ortho_scale=960/zoom;sc.camera.location=(480,cy,1500);sc.camera.data.keyframe_insert('ortho_scale',frame=f+1);sc.camera.keyframe_insert('location',frame=f+1)
    art.linear_actions()
    for action in bpy.data.actions:
        curves=list(action.fcurves) if hasattr(action,'fcurves') else[f for la in action.layers for st in la.strips for bag in st.channelbags for f in bag.fcurves]
        for fc in curves:
            if 'hide_render' in fc.data_path:
                for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
    sc.frame_set(a.frame+1);sc.render.filepath=str(Path(a.output).resolve())
    if a.blend:bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.blend).resolve()))
    bpy.ops.render.render(write_still=True);print('BAR_BREAK_RENDER',shot,a.frame,'objects',len(sc.objects),'external_images',len([i for i in bpy.data.images if i.source in{'FILE','MOVIE'}]))
if __name__=='__main__':main()
