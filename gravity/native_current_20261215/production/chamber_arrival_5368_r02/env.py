"""Native authored facility views for the purple-woman arrival.

Perspective surfaces, paint islands, lettering, rails and props are geometry.
No photographed/reference/image material is used. These scoped camera views
do not claim a universal reverse-angle corridor model.
"""
import math,random
import bpy
from native import path_points,rgba,mix
from support import Draw,keyed,clamp,gradient
import common as C

INK='292D4C';BLUE='293C66'

def qp(q,u,v):
    return ((1-v)*((1-u)*q[0][0]+u*q[1][0])+v*((1-u)*q[3][0]+u*q[2][0]),(1-v)*((1-u)*q[0][1]+u*q[1][1])+v*((1-u)*q[3][1]+u*q[2][1]))

def wall(d,q,seed=1,lower=False):
    rng=random.Random(seed)
    top,bottom=('6D9297','74999A') if lower else ('555F87','8E8EA8')
    for j in range(28):
        a=j/28;b=(j+1)/28;d.path([qp(q,0,a),qp(q,1,a),qp(q,1,b),qp(q,0,b)],mix(top,bottom,a),None)
    palette=['63878D','5B7B84','86A3A2','52717D'] if lower else ['646D91','727998','7B809B','5E678B','8A8DA6']
    for i in range(38 if lower else 27):
        u=rng.uniform(.03,.97);v=rng.uniform(.03,.97);rx=rng.uniform(.014,.10);ry=rng.uniform(.02,.12);ps=[]
        for j in range(12):
            a=j*math.tau/12;r=rng.uniform(.74,1.1);ps.append(qp(q,clamp(u+math.cos(a)*rx*r),clamp(v+math.sin(a)*ry*r)))
        d.path(ps,rng.choice(palette),None)
    if lower:
        for i in range(160):
            u=rng.uniform(.01,.96);v=rng.uniform(.02,.98);du=rng.uniform(.008,.08);dv=rng.uniform(-.028,.028)
            d.line([qp(q,u,v),qp(q,clamp(u+du*.45),clamp(v+dv)),qp(q,clamp(u+du),clamp(v+dv*.4))],rng.choice(['4D717B','92ABAA','607C86']),rng.uniform(.25,.7))
    # Panel seams and the small fastener pairs are projected with the surface.
    for u in [.22,.50,.78]:
        d.line([qp(q,u,0),qp(q,u,1)],'565A77' if not lower else '54707A',.75)
        for v in [.24,.60,.93]:
            for du in [-.004,.004]:
                x,y=qp(q,u+du,v);d.ellipse(x,y,.8,1.3,'4D526D',None,n=14)

def rail(d,q):
    d.path(q,'7F8AA2',INK,1)
    d.line([qp(q,0,.30),qp(q,1,.30)],'B9BDCB',.9)
    d.line([qp(q,0,.82),qp(q,1,.82)],'444A6B',1.0)

def text_quad(collection,txt,quad,color='252A42',name='ARRIVAL_NATIVE_SIGN'):
    # Convert a Blender built-in font into real geometry and project into quad.
    cv=bpy.data.curves.new(name,'FONT');cv.body=txt;cv.size=1;cv.resolution_u=5
    ob=bpy.data.objects.new(name,cv);collection.objects.link(ob)
    ma=bpy.data.materials.new(name+'_INK');ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=rgba(color);out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs[0]);cv.materials.append(ma)
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
    xs=[v.co.x for v in ob.data.vertices];ys=[v.co.y for v in ob.data.vertices]
    if not xs:return ob
    xmin,xmax=min(xs),max(xs);ymin,ymax=min(ys),max(ys)
    for v in ob.data.vertices:
        x,y=qp(quad,(v.co.x-xmin)/max(1e-6,xmax-xmin),1-(v.co.y-ymin)/max(1e-6,ymax-ymin));v.co=(x,-y,75)
    ob['font_provenance']='Blender built-in Bfont projected into authored native sign';return ob

def text(d,collection,txt,quad,color='252A42',name='ARRIVAL_NATIVE_SIGN'):
    return text_quad(collection,txt,d.points(quad),color,name)

def soft_ellipse(collection,x,y,rx,ry,color='D3D6C3',alpha=.5,z=4):
    mesh=bpy.data.meshes.new('ARRIVAL_ANALYTIC_LIGHT');mesh.from_pydata([(x-rx,-y-ry,z),(x+rx,-y-ry,z),(x+rx,-y+ry,z),(x-rx,-y+ry,z)],[],[(0,1,2,3)])
    ob=bpy.data.objects.new('ARRIVAL_ANALYTIC_LIGHT',mesh);collection.objects.link(ob);ma=bpy.data.materials.new('ARRIVAL_SOFT_NATIVE_FIELD');ma.use_nodes=True;n=ma.node_tree.nodes;l=ma.node_tree.links;n.clear();co=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(co.outputs['Generated'],sep.inputs[0])
    def m(op,a,b=None):
        v=n.new('ShaderNodeMath');v.operation=op
        if isinstance(a,(int,float)):v.inputs[0].default_value=a
        else:l.new(a,v.inputs[0])
        if b is not None:
            if isinstance(b,(int,float)):v.inputs[1].default_value=b
            else:l.new(b,v.inputs[1])
        return v.outputs[0]
    dx=m('MULTIPLY',m('SUBTRACT',sep.outputs['X'],.5),2);dy=m('MULTIPLY',m('SUBTRACT',sep.outputs['Y'],.5),2);rad=m('ADD',m('MULTIPLY',dx,dx),m('MULTIPLY',dy,dy));fall=m('MAXIMUM',0,m('SUBTRACT',1,rad));fac=m('MULTIPLY',alpha,m('POWER',fall,2.5))
    tr=n.new('ShaderNodeBsdfTransparent');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=rgba(color);mx=n.new('ShaderNodeMixShader');l.new(fac,mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);o=n.new('ShaderNodeOutputMaterial');l.new(mx.outputs[0],o.inputs[0]);mesh.materials.append(ma);return ob

def floor(d,q,seed=1):
    rng=random.Random(seed);d.path(q,'9EA6AC',INK,.7)
    for v in [.12,.25,.43,.66,.93]:d.line([qp(q,0,v),qp(q,1,v)],'717B8B',.6)
    for u in [.15,.45,.75]:d.line([qp(q,u,0),qp(q,u,1)],'7C8593',.55)
    for i in range(100):
        u=rng.uniform(.03,.97);v=rng.uniform(.05,.98);du=rng.uniform(.002,.014);dv=rng.uniform(.004,.02)
        ps=[qp(q,u,v),qp(q,u+du,v-dv),qp(q,u-du*.6,v-dv*2.3),qp(q,u+du*.2,v-dv*3)]
        d.line(ps,rng.choice(['88959D','ADB2B3','7C8C95']),.28)

def hazard_sign(d,collection,x,y,w,h,label='KEEP CLEAR'):
    d.path([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'C7B538',INK,1.4)
    for xx in range(int(x)-7,int(x+w),11):
        for yy in [y+1,y+h-9]:
            left=max(x+1,xx);right=min(x+w-1,xx+6)
            if right>left:d.path([(left,yy+8),(right,yy+8),(min(x+w-1,right+8),yy),(min(x+w-1,left+8),yy)],'30354E',None)
    text(d,collection,label,[(x+3,y+h*.37),(x+w-3,y+h*.37),(x+w-3,y+h*.63),(x+3,y+h*.63)],name='NATIVE_'+label.replace(' ','_'))

def cylinder_window(d):
    d.path('M-15 -70 L135 29 L151 42 L151 405 L-20 467 Z','A4B6B3',INK,2.3)
    wall(d,[(-15,-50),(123,40),(123,387),(-15,434)],734,True)
    for y in [58,133,207,282,357]:d.line([(-20,y),(123,y)],'5B777B',1.3)
    for x in [2,45,87]:d.line([(x,-20),(x,409)],'5B777B',1.1)
    d.path('M14 411 L14 301 L27 280 L35 274 L38 251 L53 252 L54 275 L66 287 L76 302 L76 402 Z','746880',INK,1.6)
    d.path('M15 326 L76 328 L76 402 L14 411 Z','33324C',INK,1)
    for x in [22,33,45,58,69]:d.line([(x,303),(x,402)],'262E48',1.5)
    for x in [19,29,41,54,65]:d.line([(45,276),(x,301),(x,326)],'35344F',.8)
    d.line('M42 254 L42 274 M48 254 L48 275','3A314D',1.1)
    rail(d,[(-15,401),(102,373),(103,382),(-15,413)])
    d.path('M-5 -42 L142 35 L154 43 L154 404 L-10 456 L-10 439 L140 391 L140 49 L-5 -26 Z','C0C6CC',INK,1.3)
    d.path('M-10 439 L140 391 L154 404 L-10 456 Z','CFCED0',INK,1.4)

def elevator_interior(d,x0,y0,x1,y1):
    d.path([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],'9B91B6',INK,1.0)
    w=x1-x0;h=y1-y0
    d.path([(x0,y0),(x0+w*.14,y0+h*.05),(x0+w*.14,y1-h*.12),(x0,y1)],'827B9C',INK,.6)
    d.path([(x1,y0),(x1-w*.14,y0+h*.05),(x1-w*.14,y1-h*.12),(x1,y1)],'B2A7C8',INK,.6)
    d.path([(x0,y1),(x0+w*.14,y1-h*.12),(x1-w*.14,y1-h*.12),(x1,y1)],'786F94',INK,.6)
    d.line([(x0+w*.14,y0+h*.05),(x1-w*.14,y0+h*.05)],'665F83',.6)
    for q in [[(x0,y1-h*.19),(x0+w*.14,y1-h*.27),(x0+w*.14,y1-h*.24),(x0,y1-h*.16)],[(x0+w*.17,y1-h*.27),(x1-w*.17,y1-h*.27),(x1-w*.17,y1-h*.245),(x0+w*.17,y1-h*.245)],[(x1-w*.14,y1-h*.27),(x1,y1-h*.19),(x1,y1-h*.16),(x1-w*.14,y1-h*.24)]]:rail(d,q)

def elevator_front(d,collection,f,medium=False):
    if medium:
        wall(d,[(-600,-200),(1400,-200),(1400,470),(-600,470)],5371)
        wall(d,[(-600,470),(1400,470),(1400,850),(-600,850)],5371,True)
        d.line([(-600,471),(1400,471)],INK,6)
        elevator_interior(d,177,-80,819,620)
        hazard_sign(d,collection,-153,278,231,136)
        d.path('M948 385 L996 385 L996 503 L948 503 Z','8093AE',INK,2)
        d.path('M970 418 L981 450 L958 450 Z','DAC546',INK,1.8)
        return
    floor(d,[(326,437),(633,437),(1050,700),(-95,700)],5368)
    wall(d,[(0,-40),(326,134),(326,331),(0,366)],531)
    wall(d,[(0,366),(326,331),(326,437),(0,691)],532,True)
    wall(d,[(633,134),(1040,-40),(1040,367),(633,331)],533)
    wall(d,[(633,331),(1040,367),(1040,690),(633,437)],534,True)
    wall(d,[(326,134),(633,134),(633,331),(326,331)],535)
    wall(d,[(326,331),(633,331),(633,437),(326,437)],536,True)
    d.path('M-110 -60 L1080 -60 L633 134 L326 134 Z','636B8E',INK,1.3)
    d.line('M0 366 L326 331 L633 331 L1020 367',INK,6)
    for yy in [1,63,104]:d.line([qp([(-110,-60),(1080,-60),(633,134),(326,134)],0,(yy+60)/194),qp([(-110,-60),(1080,-60),(633,134),(326,134)],1,(yy+60)/194)],'414A70',1)
    for i in range(4):
        d.line([(223+i*6,-25),(344+i*4,151)],'293655',4)
        d.line([(691+i*7,-20),(552+i*4,150)],'283752',4)
    for q in [[(443,-20),(541,-20),(525,69),(449,68)],[(449,91),(519,91),(508,135),(451,135)]]:
        d.path(q,'34374F',INK,2);d.path([qp(q,.09,.06),qp(q,.91,.06),qp(q,.89,.89),qp(q,.10,.89)],'FFFDED',None)
    for y in [10,52,88]:d.line([(700-y*.5,y),(648-y*.37,y+40),(599-y*.18,y+38)],INK,2)
    cylinder_window(d)
    # Right blue service door, window and handrail retain the observed plane.
    door=[(681,211),(740,177),(746,516),(680,477)]
    d.path(door,'293B6A',INK,2);d.path([qp(door,.09,.08),qp(door,.88,.08),qp(door,.88,.97),qp(door,.09,.97)],'354A72',INK,1.5)
    d.path([qp(door,.60,.19),qp(door,.86,.19),qp(door,.86,.38),qp(door,.60,.38)],'A9B677',INK,1)
    d.path([qp(door,.68,.21),qp(door,.78,.21),qp(door,.78,.37),qp(door,.68,.37)],'566D5D',None)
    rail(d,[(655,354),(845,396),(845,404),(655,362)])
    d.line([(695,368),(727,370)],'161F3E',5)
    d.path('M863 404 L1010 446 L1010 463 L864 422 Z','8F8DA4',INK,1.6)
    d.path('M780 505 L944 535 L966 557 L789 526 Z','8B91A4',INK,1.5)
    elevator_interior(d,406,220,556,433)
    d.path('M405 190 L555 190 L555 204 L405 204 Z','252C48',INK,.9)
    d.path('M476 199 L480 194 L484 199 Z','DABD45',None)
    hazard_sign(d,collection,334,288,58,29)
    d.path('M576 312 L590 312 L590 340 L576 340 Z','8A99AE',INK,1)
    d.path('M580 331 L584 322 L588 331 Z','D9BC45',INK,.6)
    # The native yellow bin and small pedal occupy the corner by the elevator.
    d.path('M590 407 L629 405 L629 446 Q609 452 591 445 Z','F1C32C',INK,1.2)
    for x in range(596,628,7):d.line([(x,409),(x,445)],'9F7930',1)
    d.path('M589 406 L629 404 L626 398 L596 399 Z','3C4D6A',INK,1.2)
    d.path('M597 397 L597 389 L625 389 L625 398 Z','4E5A72',INK,1.0)
    d.path('M608 450 L644 450 L654 459 L620 459 Z','D9DADE',INK,1.1)
    d.path('M451 496 L525 495 L535 517 L449 519 Z','303D5D',INK,1)
    for i in range(7):d.line([(455+i*9,498),(455+i*9,515)],'566075',.7)
    # Hanging GAS plate is actual native lettering, not a bitmap decal.
    d.line('M610 119 L711 119 M623 119 L623 128 M702 119 L702 128',INK,4)
    d.path('M622 127 L704 127 L704 160 L622 160 Z','B9BFD1',INK,2)
    d.path('M625 129 L637 129 L637 158 L625 158 Z','B2B93A',None)
    text(d,collection,'GAS',[(652,135),(688,135),(688,150),(652,150)],name='NATIVE_GAS_SIGN')

def elevator_doors(d,f,medium=False):
    if medium:
        x0,y0,x1,y1=177,-80,819,620
        opening=keyed(f,[(5395,1),(5412,1),(5415,.7),(5418,.35),(5422,0),(5424,0)])
    else:
        x0,y0,x1,y1=406,220,556,433
        opening=keyed(f,[(5368,0),(5374,0),(5375,.08),(5377,.45),(5380,1),(5394,1)])
    w=x1-x0;center=(x0+x1)*.5;left=center-w*opening*.5;right=center+w*opening*.5
    for q in [[(x0,y0),(left,y0),(left,y1),(x0,y1)],[(right,y0),(x1,y0),(x1,y1),(right,y1)]]:
        if abs(q[1][0]-q[0][0])<.05:continue
        d.path(q,'616A8F',INK,1.1)
        # Native vertical metal shading remains tied to each moving panel.
        for i in range(18):
            a=i/18;b=(i+1)/18;d.path([qp(q,a,0),qp(q,b,0),qp(q,b,1),qp(q,a,1)],mix('5C6285','747B98',math.sin((a+.08)*math.pi)*.40),None)
        d.line([q[1],q[2]],'A0A6BC',.9);d.line([q[0],q[3]],'373E62',1.2)
    x0-=13;x1+=13
    d.path([(x0,y0-13),(x1,y0-13),(x1,y1+2),(x1-11,y1+2),(x1-11,y0-2),(x0+11,y0-2),(x0+11,y1+2),(x0,y1+2)],'66749B',INK,1.6)
    d.line([(x0+3,y1+2),(x0+3,y0-10),(x1-3,y0-10)],'9299B0',1.2)

def side_wall(d,collection,f):
    wall(d,[(-900,-50),(1700,-50),(1700,342),(-900,342)],5430)
    wall(d,[(-900,352),(1700,352),(1700,800),(-900,800)],5431,True)
    d.line([(-900,344),(1700,344)],INK,8)
    for x in [-490,210,910,1610]:
        d.path([(x,62),(x+335,62),(x+335,700),(x,700)],'3C4977',INK,2)
        d.path([(x+21,85),(x+313,85),(x+313,692),(x+21,692)],'69658F',INK,1.6)
        d.path([(x+47,458),(x+288,458),(x+288,692),(x+47,692)],'72748F',INK,1.4)
        rail(d,[(x+21,336),(x+313,336),(x+313,352),(x+21,352)])
        d.path([(x+55,333),(x+68,333),(x+68,388),(x+55,388)],'525775',INK,1.4)
        d.line([(x+62,337),(x+62,383)],'9294A8',1.2)
        rail(d,[(x-345,395),(x-10,395),(x-10,406),(x-345,406)])
        d.path([(x-235,343),(x-210,343),(x-210,489),(x-235,489)],'D29732',INK,1.2)
        for xx in [x-231,x-224,x-217]:d.line([(xx,345),(xx,487)],'E8BD45',2)

def projected_door(d,q,porthole=0,window=False):
    d.path(q,'334370',INK,1.8)
    inside=[qp(q,.065,.035),qp(q,.94,.035),qp(q,.94,.99),qp(q,.065,.99)]
    d.path(inside,'66658D',INK,1)
    low=[qp(q,.14,.64),qp(q,.86,.64),qp(q,.86,.97),qp(q,.14,.97)]
    d.path(low,'777C99',INK,1)
    rail(d,[qp(q,.06,.52),qp(q,.94,.52),qp(q,.94,.55),qp(q,.06,.55)])
    d.path([qp(q,.13,.49),qp(q,.21,.49),qp(q,.21,.62),qp(q,.13,.62)],'333E61',INK,1)
    if porthole>.01:
        cx,cy=qp(q,.5,.29);rx=abs(q[1][0]-q[0][0])*.20*porthole;ry=abs(q[3][1]-q[0][1])*.125*porthole
        d.ellipse(cx,cy,rx+3,ry+3,'BDC6CC',INK,1.0,n=72)
        d.ellipse(cx,cy,rx,ry,'6CBDDC','467A9F',1.0,n=72)
        for j in range(34):
            a=math.tau*j/34;d.line([(cx+(rx+1)*math.cos(a),cy+(ry+1)*math.sin(a)),(cx+(rx+2.6)*math.cos(a),cy+(ry+2.6)*math.sin(a))],'E0E1DC',.6)

def sign(d,collection,label,q,color):
    d.path(q,'A2A8C2',INK,1.5);d.path([qp(q,.025,.04),qp(q,.16,.04),qp(q,.16,.95),qp(q,.025,.95)],color,None)
    text(d,collection,label,[qp(q,.24,.27),qp(q,.91,.27),qp(q,.91,.72),qp(q,.24,.72)],name='NATIVE_'+label)

def rear_hall(d,collection,f):
    floor(d,[(806,285),(960,287),(1200,680),(80,680)],5459)
    wall(d,[(-40,-60),(805,177),(806,255),(-40,375)],556)
    wall(d,[(-40,375),(806,255),(806,285),(-40,670)],557,True)
    wall(d,[(806,177),(960,177),(960,255),(806,255)],558)
    wall(d,[(806,255),(960,255),(960,287),(806,285)],559,True)
    wall(d,[(960,177),(1100,-70),(1100,660),(960,287)],560)
    d.path('M-130 -80 L1150 -80 L960 177 L805 177 Z','525D82',INK,1.2)
    d.line([(-20,374),(806,255),(960,255)],INK,7)
    for i in range(4):d.line([(225+i*11,-30),(797+i*4,184)],'26334E',3.2)
    for x in [340,455,550,627,690,742]:
        yy=(x-225)*.37-30;d.line([(x,yy-10),(x,yy+18),(x+45,yy+31),(x+50,yy+14)],INK,1.5)
    # Eight ceiling lights narrow toward the far wall.
    for a,w,h in [(0,105,67),(.23,80,48),(.42,59,37),(.58,44,28),(.71,33,21),(.81,25,16),(.89,19,12),(.95,14,8)]:
        x=774+90*a;y=-5+180*a;d.path([(x-w*.5,y-h*.5),(x+w*.5,y-h*.5+8*(1-a)),(x+w*.36,y+h*.5),(x-w*.48,y+h*.5-5*(1-a))],'30364E',INK,1.2)
        d.path([(x-w*.40,y-h*.37),(x+w*.40,y-h*.37+7*(1-a)),(x+w*.29,y+h*.36),(x-w*.38,y+h*.36-4*(1-a))],'FFFDED',None)
    d.path('M-17 11 L248 72 L257 598 L-22 631 Z','263967',INK,2.2)
    d.path('M-7 48 L227 91 L234 588 L-12 615 Z','3B5079',INK,1.5)
    d.path('M-15 358 L232 315 L236 592 L-10 622 Z','78889E',INK,1.5)
    rail(d,[(-10,326),(230,290),(231,313),(-10,353)])
    d.path('M41 160 L146 170 L148 286 L40 295 Z','24345B',INK,1.3)
    d.path('M51 174 L134 181 L136 276 L51 283 Z','92A55C',None)
    projected_door(d,[(455,137),(554,163),(557,431),(456,464)],porthole=keyed(f,[(5459,0),(5462,0),(5465,.23),(5475,.70),(5483,1),(5513,1)]))
    projected_door(d,[(622,184),(661,194),(663,375),(621,392)])
    d.path('M630 217 L642 220 L642 247 L630 246 Z','9F7548',INK,.7)
    for x in [702,743,774]:
        y=211+(x-702)*.15;s=1-(x-702)/160
        d.path([(x,y),(x+12*s,y+2*s),(x+12*s,y+25*s),(x,y+23*s)],'8393AC',INK,.7)
    rail(d,[(277,360),(453,337),(453,345),(277,368)])
    rail(d,[(557,320),(620,310),(620,316),(557,328)])
    rail(d,[(665,302),(805,276),(805,280),(665,307)])
    d.path('M378 304 L403 303 L404 393 L378 395 Z','D48C2D',INK,1.3)
    for x in [383,389,396]:d.line([(x,306),(x,391)],'F5BB36',2.3)
    d.path('M489 84 L513 83 L513 107 L489 102 Z','7D819C',INK,1.2)
    sign(d,collection,'COLD',[(512,74),(588,63),(588,106),(512,116)],'1591BB')
    d.line('M510 72 L610 60',INK,4)
    sign(d,collection,'HEAT',[(647,133),(702,124),(702,154),(647,161)],'B4874C')
    d.line('M645 130 L715 121',INK,3)
    # Folding caution board, floor grate and visible cleaning hose.
    d.path('M843 308 L871 308 L875 352 L839 352 Z','F2CE33',INK,1.2)
    d.path('M844 310 L869 310 L871 350 L842 350 Z','DDBF31',INK,.8)
    d.path('M848 323 L855 313 L863 323 Z','343A4A',None)
    text(d,collection,'CAUTION',[(845,326),(868,326),(868,330),(845,330)],name='NATIVE_CAUTION')
    text(d,collection,'WET',[(849,333),(866,333),(866,339),(849,339)],name='NATIVE_WET')
    text(d,collection,'FLOOR',[(844,341),(870,341),(870,347),(844,347)],name='NATIVE_FLOOR')
    d.path('M798 349 L836 352 L830 360 L791 357 Z','3A465D',INK,.7)
    for j in range(9):d.line([(797+j*4,351),(793+j*4,356)],'8B93A0',.5)
    d.line('M681 290 Q698 327 743 334 L797 352','4C535F',4)
    d.line('M681 290 Q698 327 743 334 L797 352','A3A1A7',1.2)

def portrait_window(d,f):
    # The window framing advances slightly while the woman steps back inside.
    t=clamp((f-5514)/36);x0=319-36*t;x1=648+16*t;y0=28-23*t;y1=468+45*t
    gradient(d,'45467C','4E4C85',(-100,-100,1060,640),steps=40)
    d.path([(x0-47,y0-55),(x1+47,y0-55),(x1+47,y1+48),(x0-47,y1+48)],'4E4B81',INK,1.7)
    d.path([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],'9C889B',INK,2.4)
    d.path([(x0,y0),(x0+38,y0),(x0+42,y1),(x0,y1)],'876D5D',None)
    d.path([(x1-72,y0),(x1,y0),(x1,y1),(x1-68,y1)],'877365',None)
    d.path([(x0,y0+31),(x0+8,y0+47),(x0+180,y1),(x0+143,y1)],'C4BDC7',None)
    d.path([(x0,y0+12),(x0+5,y0+14),(x0+207,y1),(x0+199,y1)],'DBD5DD',None)
    return [(x0+1,y0+1),(x1-1,y0+1),(x1-1,y1-1),(x0+1,y1-1)]

def clip_objects(objects,quad):
    """Native world-coordinate half-plane aperture; preserves vertex paint."""
    cache={}
    for ob in objects:
        if ob.type not in ('MESH','CURVE','FONT'):continue
        for slot in ob.material_slots:
            old=slot.material
            if not old or not old.use_nodes:continue
            if old.name in cache:slot.material=cache[old.name];continue
            ma=old.copy();ma.name=old.name+'_native_convex_window';n=ma.node_tree.nodes;l=ma.node_tree.links
            out=next(q for q in n if q.type=='OUTPUT_MATERIAL');original=out.inputs['Surface'].links[0].from_socket
            co=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(co.outputs['Position'],sep.inputs[0])
            def m(op,a,b=None):
                q=n.new('ShaderNodeMath');q.operation=op
                if isinstance(a,(int,float)):q.inputs[0].default_value=a
                else:l.new(a,q.inputs[0])
                if b is not None:
                    if isinstance(b,(int,float)):q.inputs[1].default_value=b
                    else:l.new(b,q.inputs[1])
                return q.outputs[0]
            x=sep.outputs['X'];y=m('MULTIPLY',sep.outputs['Y'],-1);inside=1
            for a,b in zip(quad,quad[1:]+quad[:1]):
                cross=m('SUBTRACT',m('MULTIPLY',m('SUBTRACT',y,a[1]),b[0]-a[0]),m('MULTIPLY',m('SUBTRACT',x,a[0]),b[1]-a[1]))
                inside=m('MULTIPLY',inside,m('GREATER_THAN',cross,-.0001))
            tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');l.new(inside,mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(original,mx.inputs[2]);l.new(mx.outputs[0],out.inputs['Surface']);slot.material=ma;cache[old.name]=ma
