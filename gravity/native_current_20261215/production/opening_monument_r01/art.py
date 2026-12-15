"""Authored editable native drawings for source F699..853, in 1280x720 design space.

These are semantic curves/meshes and procedural materials. No reference pixels
or image texture nodes are used. Source observation remains private.
"""
import importlib.util, math, random
from pathlib import Path
import bpy
from mathutils import Vector

SP=importlib.util.spec_from_file_location('frozen_native_plaza',Path(__file__).resolve().parents[1]/'opening_plaza_r01'/'entry.py')
PL=importlib.util.module_from_spec(SP);SP.loader.exec_module(PL)
lib=PL.lib;INK='#262233';BRONZE='#bd883d';BRONZE_DARK='#684221';BRONZE_LIGHT='#dfb55b'


class Art(PL.P):
    def poly(self,pts,color,z=0,alpha=1,boost=1):
        if isinstance(pts,str):pts=lib.path(pts)
        super().poly([(x*1.5,y*1.5) for x,y in pts],color,z,alpha,boost)


def group(name,objects,pivot=(640,360),layer=0):
    root=lib.empty(name);root.location=(pivot[0]*1.5,(720-pivot[1])*1.5,layer)
    for ob in objects:
        ob.parent=root
        for v in ob.data.vertices:v.co.x-=pivot[0]*1.5;v.co.y-=(720-pivot[1])*1.5
    return root


def pose(root,keys):
    for frame,x,y,scale,deg in keys:
        root.location.x=x*1.5;root.location.y=(720-y)*1.5;root.scale=(scale,scale,1);root.rotation_euler.z=-math.radians(deg)
        for prop in ('location','scale','rotation_euler'):root.keyframe_insert(prop,frame=frame)
    PL.linear_keys(root);return root


def gradient(mat,low,high,noise=.03):
    nt=mat.node_tree;nt.nodes.clear();tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=lib.rgba(low);mix.inputs[2].default_value=lib.rgba(high);nt.links.new(sep.outputs['Y'],mix.inputs[0]);em=nt.nodes.new('ShaderNodeEmission');nt.links.new(mix.outputs[0],em.inputs[0]);out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs[0])


def quad(p,q,cols,rows,seed,z=-80,palette=None):
    rng=random.Random(seed);palette=palette or ['#2a2d40','#383a48','#54504f','#d6bd88','#b6a47f']
    p.poly(q,'#4c4953',z)
    def xy(u,v):
        return ((1-v)*((1-u)*q[0][0]+u*q[1][0])+v*((1-u)*q[3][0]+u*q[2][0]),(1-v)*((1-u)*q[0][1]+u*q[1][1])+v*((1-u)*q[3][1]+u*q[2][1]))
    for r in range(rows):
        for c in range(cols):
            u=(c+.14)/cols;v=(r+.11)/rows;uu=(c+.86)/cols;vv=(r+.87)/rows;col=rng.choices(palette,[35,24,19,9,13])[0]
            p.poly([xy(u,v),xy(uu,v),xy(uu,vv),xy(u,vv)],col,z+.05)
            if (r+c)%7==0:p.stroke([xy(u,vv),xy(uu,vv)],'#73646b',.9,z+.1)
    p.stroke(q,'#777078',2.0,z+.2,closed=True)
    for c in range(0,cols+1,5):p.stroke([xy(c/cols,0),xy(c/cols,1)],'#7b7378',2.1,z+.3)


def foliage(p,x,y,r,seed,z=-30):
    rng=random.Random(seed);p.shape([(x-r*.1,y+r*.9),(x+r*.08,y+r*.9),(x+r*.07,y),(x-r*.09,y)],'#42454d',z,INK,1)
    for j in range(34):
        a=rng.uniform(0,math.tau);d=rng.random()**.5*r;cx=x+math.cos(a)*d;cy=y+math.sin(a)*d*.5
        rr=rng.uniform(.16,.32)*r;pts=[]
        for k in range(9):
            aa=k*math.tau/9;ss=rng.uniform(.8,1.2);pts.append((cx+math.cos(aa)*rr*ss,cy+math.sin(aa)*rr*.85*ss))
        p.shape(pts,rng.choice(['#25454c','#30565b','#3f6366','#4a6b67','#596d64']),z+.5+j*.004,'#263e48',.65)
        if j%3==0:p.stroke(pts[1:4],'#829286',.6,z+.8+j*.004)


def fountain(p,x,y,r,z=-27):
    p.ellipse(x,y,r,r*.17,'#afa39c',z);p.ellipse(x,y-2,r*.93,r*.14,'#5da9b2',z+.2)
    p.ellipse(x,y-6,r*.25,r*.08,'#c6e9df',z+.4)
    for i in range(21):
        t=(i-10)/10;p.stroke([(x,y-7),(x+t*r*.24,y-r*.65),(x+t*r*.75,y-4)],'#b7e6e1',.85,z+.7,alpha=.85)
    p.stroke([(x-2,y-7),(x-2,y-r*.55)],'#defff0',3,z+1)


def city(mode='ground'):
    p=Art('MONUMENT_CITY_NATIVE');p.poly([(-100,-100),(1380,-100),(1380,820),(-100,820)],'#223748',-100)
    if mode=='lift':
        quad(p,[(-160,-180),(310,-100),(240,550),(-130,650)],31,40,713,-90)
        quad(p,[(310,-100),(576,-180),(530,560),(239,550)],27,47,714,-89,['#777681','#b9b59e','#d6c6a0','#f8e4b4','#918a7c'])
        quad(p,[(530,220),(645,380),(645,580),(530,560)],16,23,715,-87)
        for j in range(8):p.poly([(500+j*120,100+j*15),(920+j*80,70+j*20),(1300,104+j*18),(760+j*60,140+j*11)],'#283d4c',-95+j*.01,alpha=.4)
    else:
        quad(p,[(-30,-100),(220,-80),(260,345),(-30,380)],24,34,701,-90)
        quad(p,[(220,-80),(420,-45),(428,310),(260,345)],21,35,702,-89,['#5c5966','#817a7d','#aaa18c','#d9cda2','#b5a88c'])
        quad(p,[(420,-50),(952,-50),(935,290),(428,310)],37,27,703,-88,['#5b5a58','#72716a','#7b7972','#d7c69b','#a6a18a'])
        quad(p,[(952,-50),(1300,-150),(1300,355),(935,290)],31,32,704,-87)
        p.poly([(-100,320),(1380,290),(1380,820),(-100,820)],'#5f626d',-70)
        for y in [328,345,365,394,433,484,552,645,778]:p.stroke([(-50,y),(1330,y-20)],'#343746',2,-69)
        for x in range(-900,2300,150):p.stroke([(640+(x-640)*.12,300),(x,790)],'#3d4150',2,-69)
        for j in range(15):foliage(p,420+j*55,226-20*math.sin(j*.25),26+(j%3)*4,900+j,-60+j*.005)
        foliage(p,879,190,50,922,-58);fountain(p,704,274,65,-57)
        for j in range(74):
            x=35+j*17+(j%4)*5;y=315+(j%7)*5;s=3+(j%4)*.65;p.ellipse(x,y-s*4,s*.6,s*.65,'#a8a6aa',-54,n=10);p.stroke([(x,y-s*3.2),(x,y)],['#b3bcc0','#747e87','#e0cab1','#9aaa8f'][j%4],s,-54);p.stroke([(x,y),(x-s*.5,y+s*2)],'#b7b8c1',.7,-53.8);p.stroke([(x,y),(x+s*.6,y+s*2)],'#b7b8c1',.7,-53.8)
        for x in [99,271,635,1023,1160]:
            p.stroke([(x,312),(x,260)],'#4c4b52',1.4,-53);p.shape([(x-3,258),(x+4,258),(x+3,266),(x-2,266)],'#efe4c6',-52,None,0)
    p.flush();return p


def bronze_statue(name='BRONZE_THREE_FIGURE',z=0):
    p=Art(name)
    # Three distinct carved bodies. Limbs are continuous silhouettes with muscle
    # and angular light planes, not disconnected cylinders.
    for k,(dx,dy,sc) in enumerate([(-51,13,.86),(66,5,.83),(0,0,1)]):
        body='M -30 -47 Q -49 -41 -47 -11 L -54 33 Q -53 57 -35 69 L -38 119 L -43 192 Q -43 205 -25 208 L -12 204 L -4 127 L 3 93 L 13 95 L 19 153 L 19 204 Q 31 215 48 204 L 48 119 L 38 68 Q 57 51 52 28 L 46 -3 Q 48 -39 28 -46 L 18 -60 L 17 -95 Q 19 -118 1 -122 Q -19 -121 -17 -98 L -17 -64 Z'
        pts=[((x*sc)+640+dx,(y*sc)+355+dy) for x,y in lib.path(body)];p.shape(pts,BRONZE,z+k,BRONZE_DARK,2.1)
        p.poly([(640+dx-28*sc,355+dy-33*sc),(640+dx+18*sc,355+dy-39*sc),(640+dx+31*sc,355+dy+11*sc),(640+dx+12*sc,355+dy+44*sc),(640+dx-22*sc,355+dy+32*sc)],BRONZE_LIGHT,z+k+.15)
        for path in ['M -35 -26 Q -11 -12 -2 7 Q -12 28 -36 23','M 36 -20 Q 16 -9 7 10 Q 18 28 39 19','M -24 54 Q -9 64 -2 60 L 6 37 L 17 56 L 32 53','M -12 88 L -19 121 L -21 192','M 21 89 Q 29 130 29 197','M -8 -99 L -2 -107 L 5 -102']:
            p.stroke([((x*sc)+640+dx,(y*sc)+355+dy) for x,y in lib.path(path)],'#8a5929',1.7,z+k+.3)
    p.shape('M584 328 Q566 319 561 297 L557 226 L555 179 Q555 166 564 162 Q574 161 577 175 L579 231 L584 277 L601 301 L617 322 Z',BRONZE,z+4,BRONZE_DARK,2)
    p.poly('M558 178 L566 172 L570 231 L575 283 L597 310 L588 316 L565 289 Z','#cc9b4a',z+4.1)
    p.shape('M581 315 Q565 305 550 309 L490 310 L441 311 Q428 307 427 317 Q426 328 440 330 L500 331 L560 330 L583 341 Z',BRONZE,z+5,BRONZE_DARK,2)
    p.poly('M437 315 L498 314 L549 313 L565 316 L560 322 L497 322 L438 324 Z',BRONZE_LIGHT,z+5.1)
    p.shape('M688 322 Q699 306 707 309 L715 329 L709 372 L701 403 L693 421 L686 418 L686 385 L691 351 Z',BRONZE,z+5,BRONZE_DARK,2)
    p.shape('M680 301 Q688 278 697 273 Q712 272 712 286 L705 316 L699 336 Z','#bf8840',z+5,BRONZE_DARK,1.8)
    p.flush();return p


def protagonist(name='FRONTAL_PROTAGONIST',blink=(838,842)):
    p=Art(name)
    p.shape('M550 672 L701 671 L714 770 L544 770 Z','#77767f',1,INK,3)
    p.shape('M540 660 Q623 669 709 657 L706 687 L543 687 Z','#63616c',2,INK,2)
    p.ellipse(578,679,17,12,'#8c8890',3);p.ellipse(679,694,15,13,'#8c8890',3)
    p.stroke('M564 682 L553 709 M688 703 L701 717 M636 692 L635 749','#514e5b',2.6,4)
    p.shape('M595 411 Q604 439 585 450 L530 461 Q507 463 494 487 L463 581 Q455 596 470 615 L500 648 L548 685 L570 659 L532 622 L506 590 L525 530 L542 500 L554 589 L548 660 Q625 675 705 661 L708 592 L723 536 L744 583 L733 616 L708 651 L723 684 L769 641 Q793 610 787 584 L781 535 L778 502 Q772 476 749 468 L694 453 Q675 450 682 413 Z','#e4dfeb',5,INK,4.2)
    p.poly('M600 414 Q602 446 584 451 L533 463 L527 489 L509 529 L488 581 Q481 594 492 613 L528 650 L554 671 L548 683 L501 648 L470 614 Q454 596 463 581 L494 486 Q506 463 532 462 L585 449 Z','#aaa4be',5.2)
    p.poly('M684 418 Q674 444 695 452 L748 468 Q770 477 778 502 L783 541 L765 538 L754 503 L739 488 L707 480 L687 472 L677 448 Z','#b7aec6',5.3)
    p.poly('M748 587 L764 566 L785 580 Q797 607 770 642 L723 684 L711 662 L734 635 L751 607 Z','#b3a9c3',5.4)
    p.stroke('M595 470 Q620 470 638 480 M661 478 Q684 471 703 473 M575 530 Q598 553 639 546 M659 546 Q695 552 716 531 M650 513 L648 555 M579 577 L595 571 M578 587 L595 581 M690 576 L705 584 M590 647 L599 612 M634 635 L641 641 L644 634 M494 586 L505 590 M490 604 Q513 635 537 648 M758 547 L764 583','#9690a8',2.1,6)
    p.stroke('M462 595 Q480 632 548 678 M725 682 Q776 637 785 601','#ffd293',1.7,6.5)
    p.shape('M732 530 Q757 540 788 529 L792 550 Q758 565 736 552 Z','#a49b99',7,INK,3)
    for j in range(5):p.stroke([(741+j*8,538),(743+j*8,550),(746+j*8,550)],'#6b636d',2.3,8)
    p.shape('M786 535 L794 534 L824 555 L821 563 L810 559 L794 545 L790 553 L782 551 Z',INK,8,INK,1)
    p.ellipse(790,539,4.2,3.1,'#b7a282',9)
    p.ellipse(644,313,119,118,'#ded8e5',10,n=120)
    p.poly('M529 314 Q523 244 583 211 Q643 179 701 212 Q758 241 760 307 Q740 245 685 232 Q611 211 564 269 Q538 300 529 332 Z','#aaa2c1',10.2)
    p.ring(644,313,119,118,INK,4.4,11,n=150)
    p.stroke('M532 347 Q555 407 615 425 Q694 445 743 375','#ffd292',1.7,11.2)
    p.stroke('M647 199 Q643 157 667 154 Q688 154 688 170 Q687 183 674 183 Q658 181 662 171 Q667 165 675 170',INK,7.1,12)
    p.stroke('M606 275 Q624 272 645 274 M685 277 L719 284 M644 356 L669 358',INK,4.4,13)
    p.flush()
    eyes=Art(name+'_OPEN_EYES');eyes.stroke('M608 302 L638 304 M688 307 L714 312',INK,4.4,14);eyes.shape('M612 304 Q611 323 622 323 Q635 322 635 305 Z',INK,14,None,0);eyes.shape('M691 311 Q689 329 701 329 Q712 328 710 313 Z',INK,14,None,0);eyes.flush()
    closed=Art(name+'_BLINK');closed.stroke('M607 307 Q620 315 639 308 M688 313 Q701 321 715 316',INK,4.4,14);closed.flush()
    if blink:
        for ob in eyes.objects:
            for f,b in [(820,False),(blink[0]-1,False),(blink[0],True),(blink[1]-1,True),(blink[1],False),(853,False)]:ob.hide_render=b;ob.keyframe_insert('hide_render',frame=f)
        for ob in closed.objects:PL.visible_between(ob,blink[0],blink[1]-1)
    else:
        for ob in closed.objects:ob.hide_render=True
    return group(name+'_POSE',p.objects+eyes.objects+closed.objects,(644,313))


def smoke(name,x,y,r,seed,layer=50):
    rng=random.Random(seed);p=Art(name);p.ellipse(640,360,r,r*.76,'#b39085',0,n=72);p.flush()
    for mat in p.materials.values():
        nt=mat.node_tree;nt.nodes.clear();tc=nt.nodes.new('ShaderNodeTexCoord');sub=nt.nodes.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=(.5,.5,.5);nt.links.new(tc.outputs['Generated'],sub.inputs[0]);flat=nt.nodes.new('ShaderNodeVectorMath');flat.operation='MULTIPLY';flat.inputs[1].default_value=(1,1,0);nt.links.new(sub.outputs[0],flat.inputs[0]);dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='LENGTH';nt.links.new(flat.outputs[0],dist.inputs[0]);a=nt.nodes.new('ShaderNodeMapRange');a.interpolation_type='SMOOTHERSTEP';a.inputs['From Min'].default_value=.32;a.inputs['From Max'].default_value=.51;a.inputs['To Min'].default_value=.90;a.inputs['To Max'].default_value=0;nt.links.new(dist.outputs['Value'],a.inputs[0]);noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5.5;noise.inputs['Detail'].default_value=2.2;nt.links.new(tc.outputs['Generated'],noise.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=lib.rgba('#79718f');mix.inputs[2].default_value=lib.rgba('#d1a16f');nt.links.new(noise.outputs['Fac'],mix.inputs[0]);em=nt.nodes.new('ShaderNodeEmission');nt.links.new(mix.outputs[0],em.inputs[0]);tr=nt.nodes.new('ShaderNodeBsdfTransparent');bl=nt.nodes.new('ShaderNodeMixShader');nt.links.new(a.outputs[0],bl.inputs[0]);nt.links.new(tr.outputs[0],bl.inputs[1]);nt.links.new(em.outputs[0],bl.inputs[2]);out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(bl.outputs[0],out.inputs[0])
    root=group(name+'_DRIFT',p.objects,(640,360),layer);root.location.x=x*1.5;root.location.y=(720-y)*1.5;return root


def flying_debris(first,last,seed,count=18,large=False):
    rng=random.Random(seed)
    for j in range(count):
        p=Art('MONUMENT_AIR_SHARD_'+str(j));sz=rng.uniform(3,11)*(2 if large else 1);x=rng.uniform(30,1250);y=rng.uniform(140,680)
        p.shape([(640-sz,360-sz*.5),(640+sz*.4,360-sz),(640+sz,360+sz*.4),(640-sz*.4,360+sz)],rng.choice(['#bcaa91','#827d85','#d0b282']),0,INK,.8);p.flush();root=group('SHARD_NATIVE_ANIMATION_'+str(j),p.objects,(640,360),60)
        pose(root,[(first,x,y,.8,0),(last,x+rng.uniform(-150,150),y+rng.uniform(-180,150),1.2,rng.uniform(-90,90))])
