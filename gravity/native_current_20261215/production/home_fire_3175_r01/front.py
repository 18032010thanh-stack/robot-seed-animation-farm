"""Native front views and authored fire/smoke animation, no image inputs."""
import math,random
import bpy
import environment as E
from world3d import material
INK='#383044'

def group(p,name,layer=0):p.flush();return E.group(name,p.objects,(480,270),layer)

def sky(frame,night=False,portrait=False):
    p=E.Draw('HOUSE_FIRE_SKY')
    top=(29,43,103) if night else ((180,132,151) if portrait else (154,136,160))
    bottom=(77,106,160) if night else ((226,174,159) if portrait else (249,232,188))
    if 3369<=frame<=3443:top=(97,91,117);bottom=(237,151,77)
    for i in range(65):
        t=i/64;col='#'+''.join(f'{round(a*(1-t)+b*t):02x}' for a,b in zip(top,bottom));y=-100+i*12
        p.poly([(-120,y),(1100,y),(1100,y+12.1),(-120,y+12.1)],col,-80)
    # Native procedural cloud pigment, with no loaded or baked image texture.
    p.poly([(-120,-100),(1100,-100),(1100,650),(-120,650)],'#777788',-79)
    mat=p.materials[p.mat('#777788')]
    nt=mat.node_tree;nt.nodes.clear();tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0])
    bg=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(sep.outputs['Y'],bg.inputs[0]);bg.inputs[1].default_value=E.lib.rgba('#'+''.join(f'{v:02x}' for v in bottom));bg.inputs[2].default_value=E.lib.rgba('#'+''.join(f'{v:02x}' for v in top))
    stretch=nt.nodes.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.6,2.8,1);nt.links.new(tc.outputs['Generated'],stretch.inputs[0])
    no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.8;no.inputs['Detail'].default_value=2.5;no.inputs['Roughness'].default_value=.50;no.inputs['Distortion'].default_value=.5;nt.links.new(stretch.outputs[0],no.inputs[0])
    mask=nt.nodes.new('ShaderNodeMapRange');mask.interpolation_type='SMOOTHERSTEP';mask.inputs['From Min'].default_value=.46;mask.inputs['From Max'].default_value=.66;nt.links.new(no.outputs['Fac'],mask.inputs[0])
    cloud=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(mask.outputs[0],cloud.inputs[0]);nt.links.new(bg.outputs[0],cloud.inputs[1]);cloud.inputs[2].default_value=E.lib.rgba('#354C86' if night else ('#9D7C96' if portrait else '#9A8DAB'))
    em=nt.nodes.new('ShaderNodeEmission');nt.links.new(cloud.outputs[0],em.inputs[0]);output=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],output.inputs[0])
    if night:
        rng=random.Random(3305)
        for i in range(160):p.ellipse(rng.uniform(0,960),rng.uniform(0,320),rng.uniform(.3,.8),rng.uniform(.3,.8),'#CAD7EF',-77,n=8)
    return group(p,'FIRE_SKY_ROOT')

def tint(root,factors):
    """Scoped light adaptation; do not mutate shared frozen helper materials."""
    cache={}
    for ob in root.children_recursive:
        if ob.type!='MESH':continue
        for slot in ob.material_slots:
            old=slot.material
            if not old or not old.use_nodes:continue
            if old.name not in cache:
                mat=old.copy();nt=mat.node_tree
                for em in [n for n in nt.nodes if n.type=='EMISSION']:
                    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*factors,1)
                    if em.inputs[0].is_linked:nt.links.new(em.inputs[0].links[0].from_socket,mix.inputs[1])
                    else:mix.inputs[1].default_value=em.inputs[0].default_value
                    nt.links.new(mix.outputs[0],em.inputs[0])
                cache[old.name]=mat
            slot.material=cache[old.name]
    return root

def front_architecture(night=False):
    p=E.Draw('FIRE_HOME_FRONT');wall='#777386' if night else '#B9A0A2';side='#625C74' if night else '#967C91';trim='#9992A8' if night else '#DDC0AC'
    E.boards(p,[(238,285),(421,285),(421,442),(238,442)],24,0,palette=[wall,side,wall,wall])
    E.boards(p,[(421,284),(704,284),(704,443),(421,443)],25,1,palette=[wall,wall,side,wall])
    E.gable_boards(p,[(237,285),(330,164),(421,285)],11,2)
    E.shingles(p,[(330,164),(688,180),(728,286),(421,286)],43,15,3)
    p.shape([(218,286),(330,153),(429,278),(421,293),(330,169),(231,297)],trim,4,INK,2)
    p.stroke('M423 286 L729 287',trim,7,4.3);p.stroke('M423 281 L727 282',INK,1.5,4.4)
    p.shape([(564,177),(564,149),(592,149),(592,180)],'#8B6262' if night else '#B0785B',4.5,INK,1.1)
    p.shape([(561,149),(593,147),(598,150),(565,153)],trim,4.6,INK,.8)
    for y in range(154,179,5):p.stroke([(566,y),(591,y)],'#6C4A54',.7,4.7)
    E.window(p,313,205,43,45,5);E.window(p,266,312,117,97,5);E.window(p,572,312,83,86,5)
    p.shape([(457,311),(507,311),(507,424),(457,424)],'#4B494D' if night else '#746052',5.3,INK,1.3)
    for x,y,w,h in [(462,318,18,42),(485,318,17,42),(462,367,18,48),(485,367,17,48)]:p.shape([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'#6C6261',5.5,INK,.8)
    p.ellipse(501,371,2,3,'#C8A063',5.6,n=18)
    for x in [426,555,695]:
        p.shape([(x-4,288),(x+4,288),(x+4,439),(x-4,439)],trim,7,INK,1)
        p.shape([(x-6,286),(x+6,286),(x+6,297),(x-6,297)],trim,7.1,INK,.8)
    p.stroke('M429 300 Q486 320 552 304 Q609 322 691 301',INK,1.5,8)
    for x,y in [(438,306),(458,312),(480,316),(504,315),(528,311),(577,313),(602,317),(626,315),(652,310),(678,305)]:p.ellipse(x,y,2.2,3.2,'#FFE1A1',8.1,n=18,boost=1.2)
    p.shape([(425,430),(705,430),(705,451),(425,451)],side,8,INK,1.2)
    for x in range(564,694,11):p.shape([(x,386),(x+3,386),(x+3,434),(x,434)],trim,9,INK,.6)
    p.stroke('M559 385 L701 385',trim,5,9.3);p.stroke('M559 382 L700 382',INK,1,9.4)
    for j in range(3):p.shape([(462-j*5,448+j*8),(519+j*5,448+j*8),(523+j*5,456+j*8),(458-j*5,456+j*8)],side,9.5+j*.1,INK,.8)
    p.shape('M610 393 Q604 386 607 378 L607 370 L613 375 L618 369 L620 380 Q628 388 621 394 Z','#493C4C',8.5,INK,.7)
    p.shape([(264,406),(384,406),(380,419),(267,419)],'#67533D',8,INK,1)
    rng=random.Random(3381)
    for i in range(42):p.ellipse(269+i*2.6,405-rng.uniform(0,5),3.2,2.5,rng.choice(['#788A56','#9D7C92','#D7A6AC']),8.2,n=12)
    for i in range(12):p.ellipse(249+i*15,434,10,7,rng.choice(['#726A8F','#827094','#6C607D']),10,n=17)
    return group(p,'FIRE_HOME_ARCHITECTURE_ROOT')

def yard(night=False):
    p=E.Draw('FIRE_HOME_YARD');p.poly([(-100,400),(1060,400),(1060,640),(-100,640)],'#53634F' if night else '#818C51',-20)
    for j in range(9):
        y=469+j*8;w=15+j*4;p.shape([(489-w,y),(491+w,y+2),(494+w,y+8),(487-w,y+7)],'#8C8993' if night else '#A7A294',-18+j*.01,INK,.4)
    rng=random.Random(3306)
    for i in range(900):
        x=rng.uniform(-30,990);y=rng.uniform(418,560)
        if abs(x-490)<18+(y-470)*.4:continue
        p.poly([(x-1,y),(x+rng.uniform(-3,3),y-rng.uniform(4,14)),(x+1,y)],rng.choice(['#6C784A','#A0A75E','#7B8A47'] if not night else ['#405747','#556849','#697454']),-15+i*.00001)
    return group(p,'FIRE_YARD_ROOT')

def fence():
    p=E.Draw('FIRE_FRONT_FENCE');col='#A6A8B4'
    for x in list(range(-10,448,22))+list(range(544,1000,22)):
        y=469+math.sin(x*.004)*5;p.shape([(x-5,y+4),(x,y-9),(x+5,y+4),(x+5,580),(x-5,580)],col,35,INK,1)
    for a,b in [(-30,449),(544,1010)]:
        p.shape([(a,495),(b,495),(b,507),(a,507)],'#9298A7',36,INK,1)
    for x in [145,444,543,902]:p.shape([(x-6,446),(x+7,446),(x+7,560),(x-6,560)],col,37,INK,1.2);p.shape([(x-9,444),(x+10,444),(x+10,451),(x-9,451)],'#BDC0CD',37.1,INK,.8)
    # Front bicycle in this camera: two wheels, frame, fork, crank and basket.
    p.ring(82,538,42,42,'#33364C',4,38,n=90);p.ring(219,536,43,43,'#33364C',4,38,n=90)
    for cx in (82,219):
        for a in range(0,360,20):p.stroke([(cx,537),(cx+math.cos(math.radians(a))*40,537+math.sin(math.radians(a))*40)],'#7B8091',.5,38)
    p.stroke('M82 538 L126 475 L163 536 L82 538 M126 475 L200 473 L163 536 M200 473 L219 536 M201 472 L196 451 L219 449 M127 473 L125 458 M111 458 L139 458','#303B4B',4,39)
    p.ring(163,536,9,9,'#D1C7B6',2,39,n=32);p.shape([(61,478),(109,478),(104,505),(65,505)],'#88735A',40,INK,1)
    return group(p,'FIRE_FENCE_BIKE_ROOT')

def mailbox():
    p=E.Draw('HOME_VARGA_MAILBOX');p.shape('M625 377 L625 330 Q625 300 653 301 Q681 303 683 331 L683 377 Z','#986A32',34,INK,1.6)
    p.shape([(625,332),(683,332),(683,348),(625,348)],'#A7A1AA',35,INK,.8);p.poly([(642,365),(660,365),(660,371),(642,371)],'#3F3847',35.1)
    p.shape([(650,378),(660,378),(660,506),(650,506)],'#7D6D73',33,INK,1.2)
    p.flush();root=E.group('VARGA_MAILBOX_ROOT',p.objects,(480,270),0)
    # Native font object; actual source spelling preserved for this visible prop.
    curve=bpy.data.curves.new('VARGA_NATIVE_LABEL','FONT');curve.body='L. AND T. VARGA';curve.size=5.0;curve.align_x='CENTER';curve.extrude=0
    ob=bpy.data.objects.new('VARGA_NATIVE_LABEL',curve);bpy.context.scene.collection.objects.link(ob);ob.parent=root;ob.location=((654-480)*2,(270-339)*2,36);ob.scale=(2,2,1);ob.data.materials.append(material('F1E3D9'))
    return root

def flame(p,x,y,w,h,frame,seed,z=45):
    phase=(frame+seed*7)*.25;lean=math.sin(phase)*.32;hh=h*(.91+.08*math.sin(phase*.7))
    # Cubic tongues remain curved between all phases; no polygon spear tips.
    path=f'M -.38 0 C -.88 -.08 -.62 -.36 -.55 -.48 C -.47 -.32 -.28 -.28 -.31 -.42 C -.49 -.72 {lean-.05} -.80 {lean-.24} -1 C {lean+.29} -.81 .05 -.63 .20 -.49 C .31 -.37 .46 -.47 .39 -.67 C .80 -.36 .71 -.14 .38 -.03 Q .02 .08 -.38 0 Z'
    pts=E.lib.path(path)
    for sx,sy,col,dz in [(1,1,'#ED711F',0),(.77,.89,'#FFB842',.01),(.45,.69,'#FFF3A6',.02)]:
        p.poly([(x+xx*w*sx,y+yy*hh*sy) for xx,yy in pts],col,z+dz)
    p.ellipse(x-w*.20,y-hh*.18,w*.12,hh*.09,'#FFF4B0',z+.03,n=28)

def smoke(p,x,y,r,frame,seed,z=44,alpha=1):
    dx=math.sin(frame*.07+seed)*r*.21;dy=math.cos(frame*.05+seed)*r*.08
    # Each puff has an opaque irregular silhouette and a partial lower rim.
    # The plume clears by displacement, avoiding hollow rings over the actor.
    for j,(ox,oy,rr) in enumerate([(-.35,-.1,.70),(.31,.04,.67),(0,-.28,.71),(0,.22,.72)]):
        cx=x+dx+ox*r;cy=y+dy+oy*r;rx=r*rr;ry=rx*.80
        p.ellipse(cx,cy,rx,ry,'#674A61',z+j*.003,alpha=alpha,n=56)
    cx=x+dx;cy=y+dy+r*.22;rx=r*.72;ry=rx*.8
    arc=[(cx+math.cos(a)*rx,cy+math.sin(a)*ry) for a in [(.08+i/40*.80)*math.pi for i in range(41)]]
    p.stroke(arc,'#C7825E',r*.043,z+.016,alpha=alpha)
    p.ellipse(x-r*.17+dx,y-r*.18+dy,r*.61,r*.39,'#514055',z+.02,alpha=alpha*.65,n=56)

def fire_effects(frame,close=False):
    p=E.Draw('ROOF_FIRE_SMOKE_EMBERS');rng=random.Random(3382)
    for i,(x,y,w,h) in enumerate([(330,245,100,210),(315,355,100,130),(515,380,120,225),(522,279,105,160),(650,253,135,215),(587,277,120,135),(704,281,75,125),(469,249,70,140)]):flame(p,x,y,w,h,frame,i,42+i*.03)
    for i in range(8):smoke(p,531+math.sin(i*.92)*59,337-i*58,41+i*10,frame,i,45+i*.04)
    for i in range(85):
        phase=(frame*1.8+i*37)%560;x=rng.uniform(190,800)+math.sin((frame+i)*.12)*7;y=550-phase;p.ellipse(x,y,rng.uniform(.5,1.5),rng.uniform(1,3),'#F8C15B',50+i*.001,n=8)
    return group(p,'ROOF_FIRE_EFFECTS_ROOT')

def build_front(frame,night=False,burning=False):
    roots=[sky(frame,night),yard(night),front_architecture(night)]
    trees=[E.tree('FIRE_TREE_PINK',49,374,154,True,16,15),E.tree('FIRE_TREE_RIGHT',827,423,136,False,21,15),E.tree('FIRE_TREE_REAR',403,282,83,False,17,-25)]
    for tree in trees:tint(tree,(.25,.31,.46) if night else (.56,.58,.62))
    roots+=trees
    roots.append(fence())
    if night:tint(roots[2],(.68,.70,.91));tint(roots[-1],(.55,.65,.95))
    if burning:
        tint(roots[2],(.72,.65,.80))
        p=E.Draw('CHARRED_ROOF_NATIVE');p.shape('M407 224 L461 199 L501 206 L517 194 L551 205 L589 191 L647 213 L697 205 L727 285 L420 286 Z','#352C3A',12,INK,1.5);p.shape('M298 192 L329 166 L354 201 L354 219 L304 220 Z','#453143',12,INK,1)
        roots.extend([group(p,'CHARRED_ROOF_ROOT'),mailbox(),fire_effects(frame)])
    return roots

def porch_close(frame):
    p=E.Draw('BURNING_PORCH_CLOSE');p.poly([(-100,-100),(1100,-100),(1100,650),(-100,650)],'#312333',-60)
    E.boards(p,[(-40,10),(835,-35),(916,520),(-10,554)],30,-10,palette=['#6B4A49','#77534C','#684644','#80594F'])
    p.shape([(354,166),(548,147),(582,520),(363,532)],'#AA723C',-1,INK,3)
    for x,y,w,h in [(380,188,60,120),(458,181,59,119),(389,329,60,153),(465,319,63,155)]:p.shape([(x,y),(x+w,y-5),(x+w+7,y+h),(x+7,y+h+5)],'#9E6A37',0,INK,2)
    p.ellipse(535,335,6,7,'#F1BC5C',1,n=24)
    for x0,y0,x1,y1 in [(55,-60,12,552),(770,-50,813,555)]:p.shape([(x0-20,y0),(x0+20,y0),(x1+23,y1),(x1-23,y1)],'#8D6D69',20,INK,3)
    p.shape([(-30,525),(1020,514),(1020,620),(-30,620)],'#7F5F55',23,INK,2)
    for j in range(5):p.stroke([(-40,535+j*15),(1010,523+j*17)],'#543F46',1,23.1)
    for x in range(584,978,56):p.shape([(x,194),(x+18,193),(x+47,510),(x+28,512)],'#79585A',27,INK,2)
    p.shape([(539,188),(1001,174),(1004,203),(542,216)],'#A27A70',28,INK,3)
    p.shape([(553,470),(1010,468),(1011,510),(559,517)],'#8E6763',28,INK,3)
    p.shape([(-30,179),(141,193),(143,218),(-31,208)],'#A27A70',28,INK,3)
    p.shape([(103,-10),(852,-35),(861,18),(137,59)],'#3D2D39',30,INK,4)
    p.flush();root=E.group('BURNING_PORCH_CLOSE_ROOT',p.objects,(480,270),0)
    fx=E.Draw('RESCUE_FIRE_BEHIND_ACTORS')
    for i,(x,y,w,h) in enumerate([(412,507,115,195),(522,487,125,255),(469,218,170,275),(592,226,130,180)]):flame(fx,x,y,w,h,frame,i,5+i*.01)
    fx.flush();return [root,E.group('RESCUE_REAR_FIRE_ROOT',fx.objects,(480,270),0)]
