"""One seated orange-peeling rig with linked arm, hand and prop controls."""
import math
import bpy
from common import E,P,V,INK,FIRST,LAST,group,pose,show,smooth,strip,centered_to_scene

VISIBLE=[(9009,9264),(9303,9387)]
# One wrist schedule drives sleeve, glove, orange and peel attachment.
LEFT=[(9009,608,347),(9080,608,347),(9081,608,347),(9134,610,345),
      (9145,608,344),(9155,591,229),(9160,591,229),(9166,594,260),(9188,594,270),
      (9189,610,347),(9227,610,347),(9228,610,347),(9264,610,347),
      (9303,610,347),(9361,610,347),(9372,591,231),(9376,591,229),(9387,591,229)]
RIGHT=[(f,619+(x-608)*.10,362+(y-347)*.04) for f,x,y in LEFT]

def grasp(name,keys,left):
    before=set(bpy.data.objects);d=E.Draw(name)
    # One closed palm/finger mass. Four curved creases describe flexion within
    # the silhouette rather than four separated hook-shaped fingers.
    d.shape('M-14 -8 L-2 -12 Q12 -15 19 -7 Q24 -2 21 6 L15 16 Q11 21 5 18 L-3 19 Q-13 18 -17 10 L-19 0 Z',
            '#694484',63,INK,1.2)
    d.poly('M-15 -3 Q-10 5 -2 7 L8 4 L17 1 L14 13 L6 17 L-4 16 L-12 11 Z','#482b62',63.1)
    for x in [-6,1,8,14]:d.stroke(f'M{x-4} -8 Q{x+4} -3 {x+2} 5 Q{x+3} 13 {x-2} 15','#30213f',1,63.3)
    d.stroke('M-14 -7 Q-3 -13 9 -10','#ab7fc7',1.1,63.4)
    d.flush();objects=set(bpy.data.objects)-before
    root=group(name+'_WRIST_CONTROL',objects,(0,0))
    pose(root,[(f,x,y,.78,-7 if left else 170) for f,x,y in keys])
    return root,objects

def arms():
    before=set(bpy.data.objects)
    for left,keys,shoulder in [(True,LEFT,(558,275)),(False,RIGHT,(642,274))]:
        controls=[];gloves=[]
        for frame,x,y in keys:
            raised=max(0,min(1,(347-y)/135))
            elbow=(532+raised*14,326-raised*39) if left else (666,345)
            controls.append((frame,[shoulder,elbow,(x,y)]))
            join=(shoulder[0]*.30+elbow[0]*.70,shoulder[1]*.30+elbow[1]*.70)
            gloves.append((frame,[join,elbow,(x,y)]))
        name='EXAM_WOMAN_LEFT' if left else 'EXAM_WOMAN_RIGHT'
        strip(name+'_CONTINUOUS_ARM',controls,[12,10,7],'#e4bca2',55,'#b98e8a')
        strip(name+'_CONTINUOUS_GLOVE',gloves,[10,10,7],'#623c81',58,'#3e285b')
        grasp(name+'_CLOSED_CONTACT_HAND',keys,left)
    return set(bpy.data.objects)-before

def peel():
    """One continuous spiral ribbon mesh, deformed only by sparse length keys."""
    n=96
    def vertices(length):
        result=[]
        for i in range(n+1):
            t=i/n;a=t*math.pi*5.5
            x=9*math.sin(a);y=length*t
            dx=9*math.pi*5.5*math.cos(a);dy=length
            mag=max(1,math.hypot(dx,dy))
            for side in [-1,1]:
                result.append((2*(x-side*dy/mag*3.6),1080-2*(y+side*dx/mag*3.6),66))
        return result
    data=bpy.data.meshes.new('EXAM_CONTINUOUS_SPIRAL_PEEL_MESH')
    data.from_pydata(vertices(76),[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]);data.update()
    ob=bpy.data.objects.new('EXAM_CONTINUOUS_ORANGE_PEEL',data);bpy.context.collection.objects.link(ob)
    palette=E.Draw('EXAM_ORANGE_PEEL_PALETTE')
    for color in ['#f79429','#ca691f','#ffd28a']:
        data.materials.append(palette.materials[palette.mat(color)])
    for i,p in enumerate(data.polygons):p.material_index=0 if math.cos(i/n*math.pi*5.5)>-.2 else 1
    ob.shape_key_add(name='Basis')
    key=ob.shape_key_add(name='GravityLength')
    for vertex,co in zip(key.data,vertices(166)):vertex.co=co
    for f,v in [(FIRST,0),(9134,0),(9145,0),(9166,1),(9188,1),(9228,.08),(LAST,.08)]:
        key.value=v;key.keyframe_insert('value',frame=f)
    smooth(data.shape_keys)
    root=group('EXAM_SPIRAL_PEEL_GRAVITY_ATTACHMENT',{ob},(0,0))
    pose(root,[(f,x+13,y+4,1) for f,x,y in LEFT])
    V.opacity([ob],[(FIRST,1),(9188,1),(9228,0),(LAST,0)],'exam_peel_reveal')
    return root,{ob}

def fruit():
    before=set(bpy.data.objects);d=E.Draw('EXAM_ORANGE_HELD_FRUIT')
    d.ellipse(0,-5,14,17,'#f08b23',61,n=80)
    d.ring(0,-5,14,17,INK,1.1,61.1,n=80)
    d.ellipse(1,-13,12,7,'#e4bd82',61.2,n=64)
    d.poly('M-13 -7 Q-7 -15 -3 -13 L5 5 L9 9 L2 12 L-5 9 Z','#f8a941',61.3)
    d.stroke('M-9 -13 Q-2 -19 7 -16','#fce1b2',1.1,61.4);d.flush()
    whole=set(bpy.data.objects)-before;root=group('EXAM_ORANGE_WHOLE_CONTACT',whole,(0,0))
    pose(root,[(f,x+11,y-5,1) for f,x,y in LEFT])
    V.opacity(whole,[(FIRST,1),(9145,1),(9157,0),(LAST,0)],'exam_whole_orange')
    before_piece=set(bpy.data.objects);s=E.Draw('EXAM_ORANGE_EATING_PIECE')
    s.ellipse(0,-8,6.3,9,'#f59930',64,n=60)
    s.ring(0,-8,6.3,9,INK,1,64.1,n=60)
    s.stroke('M-3 -14 Q1 -17 3 -10','#ffd892',1,64.2);s.flush()
    piece=set(bpy.data.objects)-before_piece;p=group('EXAM_ORANGE_PIECE_CONTACT',piece,(0,0))
    pose(p,[(f,x+5,y-7,1) for f,x,y in LEFT])
    V.opacity(piece,[(FIRST,0),(9145,0),(9157,1),(9188,1),(9228,.7),(9264,.7),
                     (9303,0),(9361,0),(9373,1),(LAST,1)],'exam_orange_piece')
    return whole|piece

def portrait():
    before=set(bpy.data.objects);old=V.bob_portrait()
    if old.animation_data:old.animation_data_clear()
    for ob in list(set(bpy.data.objects)-before):
        if ob.name.startswith(('bob_left_shoulder','bob_right_shoulder','bob_high_dark_bodice',
                               'bob_smile_lip','bob_lip_edge')):
            bpy.data.objects.remove(ob,do_unlink=True)
    imported=set(bpy.data.objects)-before;centered_to_scene(imported)
    head={ob for ob in imported if ob.type in {'MESH','CURVE'} and not ob.name.startswith(('bob_neck','bob_collar','bob_purple_collar'))}
    q=E.Draw('EXAM_WOMAN_MOUTH_SMILE')
    q.stroke('M589 211 Q595 216 601 211','#68424f',1.1,28.6);q.flush()
    mouth=E.Draw('EXAM_WOMAN_OPEN_MOUTH')
    mouth.ellipse(596,213,4.2,3.8,'#462839',28.7,n=56)
    mouth.ellipse(596,215,2.5,1,'#b97782',28.8,n=40);mouth.flush()
    V.opacity(q.objects,[(FIRST,1),(9228,.2),(9241,1),(9303,.2),(9319,.2),(9346,1),(9361,.2),(9371,1),(LAST,1)],'exam_smile')
    V.opacity(mouth.objects,[(FIRST,0),(9228,1),(9241,0),(9303,1),(9319,1),(9346,0),(9361,1),(9371,0),(LAST,0)],'exam_open_mouth')
    head.update(q.objects+mouth.objects)
    drop=E.Draw('EXAM_WOMAN_STYLIZED_EYE_DROP')
    drop.shape('M589 191 Q583 199 586 205 Q591 210 594 204 Q596 199 589 191 Z','#c5dcec',29,INK,.75);drop.flush()
    V.opacity(drop.objects,[(FIRST,0),(9356,0),(9360,1),(9366,1),(9371,0),(LAST,0)],'exam_woman_drop')
    head.update(drop.objects)
    puff=E.Draw('EXAM_WOMAN_MOUTH_PUFF')
    for x,y,rx,ry in [(617,223,4,3),(623,222,5,4),(628,224,4,3),(621,227,4,3)]:
        puff.ellipse(x,y,rx,ry,'#aebfc5',29.1,n=48)
    puff.flush();V.opacity(puff.objects,[(FIRST,0),(9310,0),(9314,.75),(9318,.7),(9326,0),(LAST,0)],'exam_mouth_puff')
    head.update(puff.objects)
    joint=group('EXAM_WOMAN_HEAD_AND_EXPRESSION_CONTROL',head,(599,223))
    pose(joint,[(FIRST,599,223,1,0),(9188,599,223,1,0),
                (9228,599,223,1,10),(9241,599,223,1,13),(9256,599,225,1,-5),(9264,599,225,1,-5),
                (9303,599,223,1,3),(9316,599,224,1,8),(9346,599,222,1,-3),
                (9361,599,225,1,11),(9376,599,221,1,-5),(LAST,599,221,1,-5)],cut_after=[9188,9264])
    return joint,set(bpy.data.objects)-before

def build():
    before=set(bpy.data.objects);portrait()
    d=E.Draw('EXAM_WOMAN_CONNECTED_SEATED_BODY')
    d.shape('M584 244 L612 241 Q620 255 635 265 L642 283 L630 314 L639 344 L632 365 L578 368 L563 344 L570 311 L558 282 L565 264 Z','#251f30',22,INK,1.7)
    d.poly('M565 274 L576 283 L582 310 L574 337 L581 358 L575 362 L565 343 L574 310 Z','#5b3480',22.1)
    d.poly('M630 273 L635 283 L623 314 L631 341 L625 359 L616 348 L621 319 L615 294 Z','#43285d',22.2)
    d.stroke('M565 277 L574 307 L568 340 L578 361 M637 282 L627 314 L635 340','#9f71ce',1.6,22.3)
    # One crossed thigh and two booted lower legs, with a connected hip mass.
    d.shape('M581 354 Q554 349 547 369 Q541 389 567 406 L613 403 L644 383 Q643 362 626 357 Z','#211b2c',30,INK,1.7)
    d.poly('M549 374 Q558 363 578 364 L620 371 L576 399 L563 399 Q551 392 549 374 Z','#472877',30.1)
    d.stroke('M552 372 Q547 389 565 402 M579 365 L622 372','#ad7fe3',1.7,30.2)
    d.shape('M618 381 L639 380 Q659 419 664 449 L660 497 L646 511 L633 504 L641 482 L640 447 L627 417 Z','#1c1929',31,INK,1.7)
    d.poly('M634 386 L640 390 L656 438 L656 486 L649 497 L646 476 L647 446 Z','#66448d',31.1)
    d.shape('M576 403 L601 401 L612 439 L606 482 L592 500 L577 498 L581 487 L592 473 L593 444 Z','#231b32',29,INK,1.7)
    d.poly('M583 406 L590 406 L603 439 L596 478 L588 485 L592 444 Z','#53347b',29.1)
    d.shape('M642 497 L657 497 L664 514 Q654 528 636 527 L630 519 Z','#1d1929',32,INK,1.5)
    d.shape('M580 488 L595 493 L597 504 Q583 516 567 508 L566 501 Z','#211b2c',30,INK,1.5)
    d.flush();arms();fruit();peel()
    glints=E.Draw('EXAM_NATIVE_COSTUME_GLINTS')
    for x,y,size in [(608,317,3.8),(580,379,3),(641,440,2.7)]:
        glints.poly([(x-size,y),(x-1,y-1),(x,y-size),(x+1,y-1),(x+size,y),(x+1,y+1),(x,y+size),(x-1,y+1)],'#e8d2fc',70,boost=1.5)
    glints.flush();V.opacity(glints.objects,[(FIRST,.25),(9091,1),(9121,.65),(9166,1),(9228,.3),(9241,.75),(9316,.8),(9361,.5),(LAST,1)],'exam_clothing_glints')
    objects=set(bpy.data.objects)-before
    root=group('EXAM_SHARED_SEATED_WOMAN_AND_ORANGE',objects,(603,300))
    pose(root,[(9009,430,245,.45),(9080,390,235,.52),
               (9081,498,300,1.65),(9108,497,299,1.69),
               (9109,510,85,4.70),(9134,505,80,4.85),
               (9135,495,302,1.70),(9188,493,300,1.76),
               (9189,110,156,.55),(9227,110,154,.57),
               (9228,495,450,2.20),(9264,493,445,2.30),
               (9303,500,548,3.0),(9387,498,550,3.12)],
         cut_after=[9080,9108,9134,9188,9227,9264])
    show(objects,VISIBLE)
    return root,objects
