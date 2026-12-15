"""Native opening 511..599. Original pixels are never a render input."""
import argparse,hashlib,importlib.util,json,math,os,random,re,sys,time
from pathlib import Path
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import geometry as geo
lib=geo.lib;INK='#292738'


class P(lib.Painter):
    def stroke(self,pts,*args,**kwargs):
        if isinstance(pts,str) and len(re.findall('[Mm]',pts))>1:
            for part in re.findall('[Mm][^Mm]*',pts):super().stroke(part,*args,**kwargs)
        else:super().stroke(pts,*args,**kwargs)


def linear_keys(owner):
    if owner.animation_data and owner.animation_data.action:
        for fc in owner.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'


def visible_between(ob,start,end):
    for f,v in [(start-1,True),(start,False),(end,False),(end+1,True)]:
        ob.hide_render=v;ob.keyframe_insert('hide_render',frame=f)


def overlay_parent(name,camera,objects,distance=1):
    root=lib.empty(name);root.parent=camera;root.location=(0,0,-distance)
    scale=camera.data.ortho_scale/1920
    for ob in objects:
        ob.parent=root
        for v in ob.data.vertices:v.co=((v.co.x-960)*scale,(v.co.y-540)*scale,v.co.z*.003)
    return root


def broadcast_overlay(camera,first,last):
    p=P('BROADCAST_NATIVE_DRAWING')
    for pts in [[(70,134),(70,64),(140,64)],[(1780,64),(1850,64),(1850,134)],[(70,946),(70,1016),(140,1016)],[(1780,1016),(1850,1016),(1850,946)]]:p.stroke(pts,'#cfceda',4,1)
    p.ellipse(142,124,13,13,'#ef3a36',2);p.ring(142,124,13,13,'#521d2c',2,2.1);p.ellipse(138,119,4,5,'#ffb0a4',3)
    p.ellipse(1590,125,29,29,'#253548',2);p.poly([(1562,126),(1618,126),(1614,144),(1590,154),(1567,141)],'#5db4b5',3);p.ring(1590,125,30,30,'#e2e7ee',3,4);p.ellipse(1599,114,5,5,'#dae3e9',5)
    p.flush();root=overlay_parent('BROADCAST_FRAME_NATIVE',camera,p.objects,.9)
    scale=camera.data.ortho_scale/1920
    for text,x,y,size,color in [('LIVE',167,138,50,'#f83b33'),('PANORA',1635,137,43,'#e3e4e9')]:
        d=bpy.data.curves.new('NATIVE_'+text,'FONT');d.body=text;d.size=size*scale;d.extrude=0;ob=bpy.data.objects.new('NATIVE_'+text,d);bpy.context.scene.collection.objects.link(ob);ob.parent=root;ob.location=((x-960)*scale,(540-y)*scale,.003)
        key=p.mat(color);d.materials.append(p.materials[key])
    initial=camera.data.ortho_scale
    for f in range(first,last+1):
        bpy.context.scene.frame_set(f);s=camera.data.ortho_scale/initial;root.scale=(s,s,s);root.keyframe_insert('scale',frame=f)
    linear_keys(root);return root


def fall_character(camera):
    p=P('FALLING_PROTAGONIST_BODY')
    # Feet, trousers, pocketed arms and chest are independently editable faces.
    p.shape('M1111 683 L1124 695 Q1140 692 1148 704 L1140 726 L1127 746 Q1118 748 1119 735 L1123 720 L1105 704 Z','#e4e3ee',5,INK,4)
    p.shape('M1171 624 L1186 634 Q1196 631 1205 643 L1198 658 L1180 671 L1170 664 L1168 649 L1158 640 Z','#e6e4ee',5,INK,4)
    p.shape('M949 545 L1019 499 L1082 552 L1177 625 Q1180 634 1174 643 L1158 653 L1056 579 L1128 682 Q1131 691 1122 698 L1108 705 Q1103 708 1097 698 L1015 612 L976 578 Z','#9394a6',6,INK,4.5)
    p.poly('M1018 546 L1045 573 L1111 688 L1104 696 L1020 612 L976 579 L963 560 Z','#6f7086',6.2)
    p.poly('M1014 522 L1051 544 L1171 632 L1172 641 L1158 645 L1062 573 L1009 541 Z','#b3b3c1',6.3)
    p.stroke('M990 536 L1002 554 L1016 560 M1014 524 L1024 539 M986 565 Q1002 567 1006 580 M1080 614 L1092 612 L1086 627 M1114 587 L1114 599 L1126 591','#66697e',1.7,7)
    p.shape('M934 376 Q958 375 981 401 L1009 420 L1026 451 L1029 496 L1014 502 L1000 487 L1000 457 L983 440 L958 430 L944 402 Z','#e8e7ef',8,INK,4)
    p.poly('M981 411 L997 430 L1013 452 L1015 489 L1025 495 L1011 498 L1000 484 L1000 454 L977 438 Z','#b6b4c8',8.2)
    p.shape('M830 456 Q814 467 813 485 Q813 512 841 545 L860 569 Q876 583 897 584 L938 584 L944 569 L925 555 L897 557 L872 538 L860 506 L852 478 Z','#e8e7ef',9,INK,4)
    p.poly('M820 487 L836 505 L856 545 L877 568 L915 574 L936 569 L938 582 L897 582 L876 575 L844 547 L820 509 Z','#b5b3c8',9.2)
    p.stroke('M831 496 L843 520 L851 533 M868 549 Q888 565 900 564 M1014 441 Q1019 465 1017 478','#8e8d9f',1.8,10)
    p.shape('M844 428 L866 426 Q874 408 889 395 L920 374 Q934 365 948 372 L971 387 L956 420 L987 452 L1007 496 L948 561 L927 559 L893 523 L866 506 L845 484 L835 455 Z','#e9e7ef',11,INK,4.5)
    p.poly('M847 463 Q865 489 885 496 L912 522 L948 548 L939 559 L925 554 L891 522 L863 505 L843 482 Z','#b4b2c9',11.2)
    p.poly('M949 378 L971 389 L960 409 L944 400 Z','#bab7c9',11.3)
    p.stroke('M858 455 Q874 430 893 430 M865 474 Q883 494 902 482 M914 429 Q929 416 934 402 M938 451 Q931 472 908 474 M939 481 L951 477 M944 491 L956 487 M955 524 L960 527 L961 521','#a2a0b0',1.5,12)
    # Banded upper-arm detail follows the perspective of the shoulder.
    p.shape('M960 391 L975 401 L968 418 L951 408 Z','#b7b7c5',13,'#626174',1.5)
    for k in range(5):p.stroke([(955+k*3,404+k*1.7),(962+k*3,393+k*1.7)],'#7f7e90',1,13.3)
    p.ellipse(789,362,84,83,'#e9e7ef',15,n=96);p.poly('M707 344 Q706 409 753 432 Q811 458 854 409 Q821 431 785 425 Q729 414 707 344 Z','#b1aec5',15.1)
    p.ring(789,362,84,83,INK,4.7,16,n=120)
    p.stroke('M722 300 Q690 287 699 276 Q709 266 716 278 Q721 288 711 289',INK,6,17)
    p.stroke('M739 378 L755 360 M770 341 L791 324 M795 400 L808 387',INK,3.5,18)
    for j in range(4):p.stroke([(1182+j*3,650-j),(1180+j*3,656-j)],'#858293',1,18)
    p.flush();root=overlay_parent('FALL_PROTAGONIST_TRANSFORM',camera,p.objects,1.5)
    eyes=P('FALL_EYES_LAZY');eyes.shape('M747 385 L763 375 Q773 390 759 396 Z',INK,20,None,0);eyes.shape('M787 348 L801 338 Q811 352 796 358 Z',INK,20,None,0);eyes.flush()
    closed=P('FALL_EYES_CLOSED');closed.stroke('M746 384 Q757 394 771 379 M788 348 Q801 357 813 341',INK,3.7,20);closed.flush()
    scale=camera.data.ortho_scale/1920
    for ob in eyes.objects+closed.objects:
        ob.parent=root
        for v in ob.data.vertices:v.co=((v.co.x-960)*scale,(v.co.y-540)*scale,v.co.z*.003)
        visible_between(ob,511,516) if ob in eyes.objects else visible_between(ob,517,525)
    for f,z,rot,dx,dy in [(511,1,0,0,0),(517,1.21,-.035,-.08,-.60),(525,1.485,-.12,-.23,-1.53)]:
        root.scale=(z,z,z);root.rotation_euler.z=rot;root.location.x=dx;root.location.y=dy;root.keyframe_insert('scale',frame=f);root.keyframe_insert('rotation_euler',frame=f);root.keyframe_insert('location',frame=f)
    linear_keys(root);return root,p.objects+eyes.objects+closed.objects


def background_blur(scene,foreground):
    fg=bpy.data.collections.new('FOREGROUND_CHARACTER');scene.collection.children.link(fg)
    for ob in foreground:
        for c in list(ob.users_collection):c.objects.unlink(ob)
        fg.objects.link(ob)
    bg=bpy.data.collections.new('NATIVE_CITY_BACKGROUND');scene.collection.children.link(bg)
    for ob in list(scene.collection.objects):
        if ob.type=='MESH' and ob not in foreground:scene.collection.objects.unlink(ob);bg.objects.link(ob)
    base=scene.view_layers[0];base.name='Native_background';base.layer_collection.children[fg.name].exclude=True
    front=scene.view_layers.new('Native_character');front.layer_collection.children[bg.name].exclude=True
    scene.render.film_transparent=True;nt=scene.node_tree;nt.nodes.clear();a=nt.nodes.new('CompositorNodeRLayers');a.layer=base.name;b=nt.nodes.new('CompositorNodeRLayers');b.layer=front.name
    blur=nt.nodes.new('CompositorNodeBlur');blur.filter_type='GAUSS';blur.size_x=4;blur.size_y=12;nt.links.new(a.outputs['Image'],blur.inputs['Image']);over=nt.nodes.new('CompositorNodeAlphaOver');nt.links.new(blur.outputs[0],over.inputs[1]);nt.links.new(b.outputs['Image'],over.inputs[2]);out=nt.nodes.new('CompositorNodeComposite');nt.links.new(over.outputs[0],out.inputs[0])


def falling(args):
    s=lib.init_scene('OPEN_024_NATIVE_FALL',args,511,525);env=geo.build_environment(s.camera,False);cr=env['crater_center']
    fountain=geo.ground_at(s.camera,603,912);eye=Vector((14,-25,18))
    for f,scale,landmark in [(511,36,(690,750)),(525,27,(120,400))]:
        s.camera.data.ortho_scale=scale;s.camera.location=eye;s.camera.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler();offset=geo.ground_at(s.camera,*landmark);target=fountain-offset;s.camera.location=target+eye
        s.camera.keyframe_insert('location',frame=f);s.camera.keyframe_insert('rotation_euler',frame=f);s.camera.data.keyframe_insert('ortho_scale',frame=f)
    linear_keys(s.camera);linear_keys(s.camera.data)
    s.frame_set(511);hero,obs=fall_character(s.camera);background_blur(s,obs);return s


def dust_and_debris(scene,center):
    rng=random.Random(5481);g=geo.Geometry('NATIVE_PRESSURE_RING');cx,cy=center.x,center.y
    # A white ground ellipse is a circular native ring seen through the camera.
    g.disk((0,0,.25),5.25,'#dce7dc',inner=5.14);ring=g.flush(0);ring.location=(cx,cy,0)
    for f,scale in [(548,1),(553,1.26),(560,1.65),(580,2.10)]:ring.scale=(scale,scale,1);ring.keyframe_insert('scale',frame=f)
    visible_between(ring,548,562);linear_keys(ring)
    for j in range(32):
        a=rng.uniform(0,math.tau);r=rng.uniform(1,4.8);g=geo.Geometry('NATIVE_DEBRIS_'+str(j));sz=rng.uniform(.08,.30);g.box((0,0,0),(sz,sz*.7,sz*.8),rng.choice(['#aaa48e','#c5b69d','#72778c']),.004);ob=g.flush(.18)
        for f,t in [(548,0),(556,.3),(570,.7),(580,1)]:
            rr=r+5*t;ob.location=(cx+math.cos(a)*rr,cy+math.sin(a)*rr,1.3+4.5*t-4.8*t*t);ob.rotation_euler=(t*3+j,t*4+j,t*2);ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_euler',frame=f)
        visible_between(ob,548,580);linear_keys(ob)
    for j in range(12):
        p=P('NATIVE_DUST_CLOUD_'+str(j));rad=rng.uniform(90,170);color=rng.choice(['#8e8799','#8e7d89','#a0888b','#bc9c8a'])
        p.ellipse(960,540,rad*1.35,rad,color,0,n=60);p.flush()
        for mat in p.materials.values():
            nt=mat.node_tree;nt.nodes.clear();tc=nt.nodes.new('ShaderNodeTexCoord');sub=nt.nodes.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=(.5,.5,.5);nt.links.new(tc.outputs['Generated'],sub.inputs[0]);flat=nt.nodes.new('ShaderNodeVectorMath');flat.operation='MULTIPLY';flat.inputs[1].default_value=(1,1,0);nt.links.new(sub.outputs[0],flat.inputs[0]);length=nt.nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';nt.links.new(flat.outputs[0],length.inputs[0]);ramp=nt.nodes.new('ShaderNodeMapRange');ramp.interpolation_type='SMOOTHERSTEP';ramp.inputs['From Min'].default_value=.14;ramp.inputs['From Max'].default_value=.53;ramp.inputs['To Min'].default_value=.94;ramp.inputs['To Max'].default_value=0;nt.links.new(length.outputs['Value'],ramp.inputs[0]);noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7;noise.inputs['Detail'].default_value=3;nt.links.new(tc.outputs['Generated'],noise.inputs[0]);mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';nt.links.new(ramp.outputs[0],mult.inputs[0]);nt.links.new(noise.outputs['Fac'],mult.inputs[1]);em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=lib.rgba(color);tr=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(mult.outputs[0],mix.inputs[0]);nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(mix.outputs[0],out.inputs[0])
        root=lib.empty('DUST_NATIVE_TRANSFORM_'+str(j));root.rotation_euler=scene.camera.rotation_euler
        for ob in p.objects:
            ob.parent=root
            for v in ob.data.vertices:v.co=((v.co.x-960)*.008,(v.co.y-540)*.008,v.co.z*.002)
        a=j*2.399;r=rng.uniform(.3,2.7)
        for f,t in [(548,0),(551,.08),(563,.75),(580,1)]:
            root.location=(cx+math.cos(a)*(r+t*1.8),cy+math.sin(a)*(r+t*1.8),.35+t*(1.1+(j%3)*.25));sc=t*(1.0+j*.035);root.scale=(sc,sc,sc);root.keyframe_insert('location',frame=f);root.keyframe_insert('scale',frame=f)
        linear_keys(root)


def descending_trail(scene):
    """Editable beam and tiny actor follow the observed diagonal flight landmarks."""
    cam=scene.camera;scene.frame_set(526);initial_scale=cam.data.ortho_scale
    g=geo.Geometry('FALLING_NATIVE_TRAIL');g.beam((0,0,0),(0,0,1),.031,'#f1eddb',8);trail=g.flush(0);trail.rotation_mode='QUATERNION'
    p=P('DISTANT_FALLING_PROTAGONIST')
    p.shape('M957 546 L965 545 L968 558 L974 569 L969 572 L960 560 L958 571 L953 570 L953 559 Z','#777b8c',4,INK,1.5)
    p.shape('M954 541 Q960 537 965 541 L968 552 L961 555 L955 551 Z','#dfdde8',5,INK,1.4)
    p.stroke('M954 544 L952 551 L956 555 M965 543 L970 550 L968 554',INK,2.2,6)
    p.ellipse(960,538,4.8,5,'#e4e2eb',7,n=24);p.ring(960,538,4.8,5,INK,1.4,8,n=24);p.stroke('M958 533 L958 531 L960 531',INK,.8,9);p.flush()
    hero=overlay_parent('DISTANT_FALLING_PROTAGONIST_TRANSFORM',cam,p.objects,1.3)
    for f in range(526,545):
        t=(f-526)/18;scene.frame_set(f)
        hx=896+55*t;hy=402+114*t;tx=785;ty=145-65*t
        a=geo.ground_at(cam,hx,hy,7*(1-t)+.28);b=geo.ground_at(cam,tx,ty,13*(1-t)+5.4);direction=b-a
        trail.location=a;trail.rotation_quaternion=direction.to_track_quat('Z','Y');trail.scale=(1,1,direction.length)
        for prop in ('location','rotation_quaternion','scale'):trail.keyframe_insert(prop,frame=f)
        unit=cam.data.ortho_scale/1920;hero.location.x=(hx-960)*unit;hero.location.y=(540-hy)*unit
        size=(.67+.33*t)*cam.data.ortho_scale/initial_scale;hero.scale=(size,size,size)
        hero.keyframe_insert('location',frame=f);hero.keyframe_insert('scale',frame=f)
    for ob in [trail]+p.objects:visible_between(ob,526,544)
    linear_keys(trail);linear_keys(hero)


def overhead(args):
    s=lib.init_scene('OPEN_025_027_NATIVE_PLAZA',args,526,580);env=geo.build_environment(s.camera,True);cr=env['crater_center'];cam=s.camera
    visible_between(env['before'],526,547);visible_between(env['after'],548,580)
    for f,scale,target in [(526,42,Vector((0,0,0))),(544,36,cr+Vector((-.6,1.5,0))),(548,34,cr+Vector((0,.6,0))),(580,40.5,cr+Vector((-.4,1,0)))]:
        geo.camera_pose(cam,scale,target);cam.keyframe_insert('location',frame=f);cam.data.keyframe_insert('ortho_scale',frame=f)
    linear_keys(cam);linear_keys(cam.data)
    descending_trail(s)
    dust_and_debris(s,cr);broadcast_overlay(cam,526,580);return s


def impact(args):
    s=lib.init_scene('OPEN_026_NATIVE_PLAZA_IMPACT',args,545,547);p=P('PLAZA_RADIAL_NATIVE');bg='#1d2030';cream='#efe5c9';dark='#0e1420';cx,cy=960,552
    p.poly([(-20,-20),(1940,-20),(1940,1100),(-20,1100)],bg,-100);rng=random.Random(545)
    for j in range(150):
        a=rng.uniform(0,math.tau);r=rng.uniform(20,110);length=rng.uniform(250,1700);w=rng.uniform(1,33);dx=math.cos(a);dy=math.sin(a)*.37
        p.poly([(cx+dx*r-dy*w,cy+dy*r+dx*w),(cx+dx*length,cy+dy*length),(cx+dx*r+dy*w,cy+dy*r-dx*w)],cream,-20+j*.01)
    for j in range(28):
        x=rng.uniform(360,1550);y=rng.uniform(0,500);w=rng.uniform(2,15);p.poly([(x-w,520),(x,y),(x+w,520)],cream,-5)
        if j%2==0:
            p.poly([(x-10,y-15),(x+10,y-20),(x+20,y),(x+4,y+17),(x-17,y+9)],cream,0)
    for j in range(12):
        a=j*math.tau/12;pts=[(cx+math.cos(a)*120,cy+math.sin(a)*60)]
        for k in range(1,7):pts.append((cx+math.cos(a)*(120+k*80)+rng.uniform(-30,30),cy+math.sin(a)*(60+k*40)+rng.uniform(-25,25)))
        p.stroke(pts,cream,2.3,1)
    pts=[]
    for j in range(26):
        a=j*math.tau/26;r=85 if j%2==0 else 21;pts.append((cx+math.cos(a)*r,cy+math.sin(a)*r*.65))
    p.shape(pts,dark,4,None,0);p.ellipse(cx,cy,13,13,cream,5)
    p.flush()
    for key,m in p.materials.items():
        if key[0]==bg:lib.animate_material(m,bg,'#e6dcc3',546,547)
        elif key[0]==cream:lib.animate_material(m,cream,'#34384f',546,547)
        elif key[0]==dark:lib.animate_material(m,dark,'#b9ac91',546,547)
    broadcast_overlay(s.camera,545,547);return s


def close_rubble(camera):
    """Camera-specific native slabs preserve the observed large fracture scale."""
    g=geo.Geometry('PRONE_SUPPORT_SLAB_NATIVE')
    slabs=[
        ([(1110,80),(1330,40),(1460,120),(1500,410),(1430,480),(1150,500),(1080,390)],.05,.40,'#525b70'),
        ([(640,357),(931,302),(1064,328),(1081,424),(670,510),(624,440)],-.13,.38,'#586074'),
        ([(500,565),(733,494),(973,585),(1380,602),(1412,846),(1040,841),(769,732),(620,692)],-.30,.34,'#62697c'),
        ([(285,831),(704,764),(1213,840),(1209,914),(623,946),(278,904)],-.08,.45,'#555f75'),
        ([(1490,322),(1850,232),(1940,512),(1860,808),(1605,742),(1448,466)],.16,.48,'#535f77'),
        ([(4,747),(130,684),(263,810),(220,1025),(-20,976)],-.24,.35,'#505d76'),
        ([(14,994),(310,916),(574,1088),(-30,1130)],.04,.42,'#515b70'),
        ([(1230,925),(1450,868),(1650,1070),(1220,1120)],-.04,.46,'#515b71'),
        ([(1660,900),(1925,745),(2010,1075),(1760,1130)],.02,.39,'#536079'),
        ([(849,-25),(1110,-25),(1140,92),(1080,306),(836,273)],-.06,.37,'#51596b'),
    ]
    for pts,z,depth,col in slabs:
        top=[geo.ground_at(camera,x,y,z+(j%3-.5)*.045) for j,(x,y) in enumerate(pts)];g.face(top,col)
        for a,b in zip(top,top[1:]+top[:1]):g.face([a,b,(b.x,b.y,b.z-depth),(a.x,a.y,a.z-depth)],'#978c78');g.beam(a,b,.004,'#434759',4)
        center=sum(top,Vector())/len(top)
        for k in range(1,len(top)-2,3):
            a=top[k]*.75+center*.25;b=top[(k+2)%len(top)]*.35+center*.65;g.beam(a+Vector((0,0,.001)),b+Vector((0,0,.001)),.0018,'#464e61',4)
    ob=g.flush(.11)
    for item in ob.data.color_attributes['Native_face_color'].data:item.color=tuple(v*.73 for v in item.color[:3])+(1,)
    for node in ob.data.materials[0].node_tree.nodes:
        if node.type=='VALTORGB':
            for element in node.color_ramp.elements:element.color=tuple(v*.52 for v in element.color[:3])+(1,)
    floor=geo.Geometry('PRONE_ROUGH_BASIN');rng=random.Random(581)
    floor.box((0,0,-1.25),(25,25,.25),'#30273e')
    for x in range(-30,30):
        for y in range(-30,30):
            xx=x*.3;yy=y*.3
            def z(px,py):return -.95+.045*math.sin(px*1.9)+.03*math.cos(py*.9)
            floor.face([(xx,yy,z(xx,yy)),(xx+.3,yy,z(xx+.3,yy)),(xx+.3,yy+.3,z(xx+.3,yy+.3)),(xx,yy+.3,z(xx,yy+.3))],'#30273e')
    floor.flush(.45)


def prone(args):
    s=lib.init_scene('OPEN_028_NATIVE_PRONE',args,581,599);cam=s.camera
    # Low native fractured slabs occupy the view; no background plate is used.
    geo.camera_pose(cam,5.4,(0,0,0))
    cam.location=Vector((5,-8,10));cam.rotation_euler=(Vector((0,0,-.35))-cam.location).to_track_quat('-Z','Y').to_euler()
    close_rubble(cam)
    p=P('NATIVE_PRONE_PROTAGONIST')
    p.shape('M686 618 L724 622 L735 644 L727 660 L708 661 L684 643 Z','#e2d9c7',4,INK,3.5)
    p.shape('M682 664 L729 651 L741 667 L736 681 L713 692 L687 688 L675 678 Z','#e6dcca',4,INK,3.5)
    p.shape('M716 619 L837 600 L893 624 L887 654 L799 665 L728 659 L716 648 Z','#79798b',5,INK,4)
    p.shape('M728 660 L823 634 L887 640 L890 670 L812 683 L737 681 Z','#8d8998',6,INK,4)
    p.poly('M735 671 L815 659 L882 650 L887 670 L813 681 L739 680 Z','#5c5b74',6.2)
    p.stroke('M774 625 L784 638 M795 675 L801 662 M726 666 L738 676 M858 643 L867 662','#535166',1.6,7)
    p.shape('M837 601 Q884 573 932 582 L990 611 L1009 644 L977 669 L927 675 L876 661 L858 644 Z','#ece1cb',8,INK,4)
    p.poly('M850 621 L883 633 L928 653 L972 654 L989 639 L999 647 L977 667 L924 673 L882 659 Z','#b5aabd',8.2)
    p.shape('M959 622 Q1000 635 1034 640 L1100 640 Q1121 642 1134 654 L1127 667 L1110 673 L1061 664 L1001 672 L962 657 Z','#e9dec9',9,INK,3.5)
    p.stroke('M1071 652 L1107 655 M1117 657 L1125 662 M1112 663 L1119 668','#a497a5',1.4,10)
    p.ellipse(987,608,73,71,'#f0e5cd',11,n=96);p.poly('M916 596 Q922 544 970 538 Q1022 527 1048 573 Q1023 546 982 551 Q940 553 916 596 Z','#b9b0c9',11.2);p.ring(987,608,73,71,INK,4.2,11.5)
    p.stroke('M1046 564 Q1065 548 1074 562 Q1080 575 1068 580 Q1058 583 1057 572 Q1056 565 1063 565',INK,5,12)
    p.stroke('M998 573 L1001 599 M980 583 Q980 596 991 601 M1018 624 L1031 637 M1004 632 Q1008 643 1018 645 M967 623 L973 635',INK,3.3,13)
    p.shape('M850 638 Q864 627 873 641 L871 657 L900 666 L935 657 L956 642 Q962 638 966 643 L953 656 L962 651 L972 641 Q977 641 977 647 Q970 662 953 670 L928 679 L878 687 L851 681 Q832 675 837 657 Z','#eee2cc',14,INK,3.3)
    p.stroke('M848 677 Q887 687 926 675 L951 666 M1060 662 L1108 667','#ffbd78',2.4,15)
    p.flush();root=overlay_parent('PRONE_NATIVE_CAMERA_PLANE',cam,p.objects,1.2)
    anchor=geo.ground_at(cam,987,608,-.30);cam.keyframe_insert('location',frame=581);cam.data.keyframe_insert('ortho_scale',frame=581)
    cam.data.ortho_scale=3.6;delta=anchor-geo.ground_at(cam,972,609,-.30);cam.location+=delta;cam.keyframe_insert('location',frame=599);cam.data.keyframe_insert('ortho_scale',frame=599)
    for f,dx,dy in [(581,0,0),(599,-.0534,.0619)]:root.location.x=dx;root.location.y=dy;root.keyframe_insert('location',frame=f)
    linear_keys(root);linear_keys(cam);linear_keys(cam.data);s['prone_camera_match_status']='CANDIDATE_REQUIRES_VIEW';return s


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=3);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,args.frames.split(','))));out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    if any(f<511 or f>599 for f in frames):raise ValueError('Only source511..599')
    receipt={'schema':'gravity-native-plaza/1','source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'geometry_sha256':hashlib.sha256((HERE/'geometry.py').read_bytes()).hexdigest(),'backend':'github' if os.environ.get('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    jobs=[('FALL',511,525,falling),('OVERHEAD',526,544,overhead),('IMPACT',545,547,impact),('BLAST',548,580,overhead),('PRONE',581,599,prone)]
    for name,start,end,build in jobs:
        selected=[f for f in frames if start<=f<=end]
        if not selected:continue
        t=time.perf_counter();s=build(args);s.frame_set(selected[0]);s['reference_video_pixels_loaded']=False;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL'
        if args.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/(name+'_ANIMATED_NATIVE.blend')),check_existing=False)
        for f in selected:
            s.frame_set(f);p=out/f'F{f:06d}.png';s.render.filepath=str(p);rt=time.perf_counter();bpy.ops.render.render(write_still=True)
            receipt['frames'].append({'frame':f,'path':p.name,'render_wall_seconds':time.perf_counter()-rt,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[args.width,args.height],'samples':args.samples,'visual_final':False})
        receipt.setdefault('scene_build_and_render_seconds',{})[name]=time.perf_counter()-t
        (ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'output':str(out),'frames':[r['frame'] for r in receipt['frames']],'visual_final':False}))


if __name__=='__main__':main()
