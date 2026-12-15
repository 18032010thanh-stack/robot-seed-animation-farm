"""Native monument sequence F699..853. Candidate, never automatically final."""
import argparse,hashlib,importlib.util,json,math,os,random,sys,time
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('monument_native_art',HERE/'art.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
P=A.Art;lib=A.lib;PL=A.PL;INK=A.INK


def portrait(args):
    s=lib.init_scene('OPEN_040_NATIVE_BRONZE_PORTRAIT',args,820,853)
    p=P('PORTRAIT_QUIET_BACKGROUND');p.poly([(-50,-50),(1330,-50),(1330,770),(-50,770)],'#514b47',-60);p.flush()
    for mat in p.materials.values():A.gradient(mat,'#4c4541','#514d48')
    q=P('BROKEN_BRONZE_FRAME')
    q.shape('M-60 45 L136 101 L198 196 L239 359 L358 466 L550 736 L-60 770 Z','#9b612d',30,'#282328',2)
    q.shape('M1233 87 L1150 195 L1109 353 L960 477 L737 761 L1330 770 L1330 43 Z','#96612f',30,'#282328',2)
    q.poly('M-60 -50 L1330 -50 L1330 85 L1105 99 L975 78 L853 106 L747 84 L627 114 L523 87 L401 109 L280 82 L163 101 L-60 71 Z','#6d3e23',31)
    q.stroke('M-30 76 L163 101 L280 82 L401 109 L523 87 L627 114 L747 84 L853 106 L975 78 L1105 99 L1300 83','#c69359',2.0,32)
    q.stroke('M136 101 L198 196 L239 359 L358 466 L550 736 M1233 87 L1150 195 L1109 353 L960 477 L737 761','#ddac6a',1.7,32)
    for x,y,ang in [(200,343,-.9),(312,507,-.8),(1040,369,.8),(952,548,.8)]:q.ellipse(x,y,19,40,'#543422',32,rotation=ang);q.stroke([(x-13,y+28),(x+14,y-26)],'#c2965e',1.1,32.2)
    q.flush()
    for mat in q.materials.values():
        em=next((n for n in mat.node_tree.nodes if n.type=='EMISSION'),None)
        if em and tuple(em.inputs[0].default_value[:3])==tuple(lib.rgba('#9b612d')[:3]):A.gradient(mat,'#b07b44','#5f3c28')
        if em and tuple(em.inputs[0].default_value[:3])==tuple(lib.rgba('#96612f')[:3]):A.gradient(mat,'#bd8b50','#553b2a')
    # Exact private source crops show closing834..835, fully closed836..842,
    # reopening843..845, and open again846. Override only this shot; the
    # shared art helper remains frozen for other production units.
    hero=A.protagonist(blink=(836,843));A.pose(hero,[(820,644,313,1,0),(853,644,313,1,0)])
    for ob in hero.children:
        if '_OPEN_EYES' not in ob.name or ob.type!='MESH':continue
        ob.shape_key_add(name='Basis');key=ob.shape_key_add(name='SOURCE_BLINK_APERTURE')
        for v in key.data:
            axis=(313-(303 if v.co.x<0 else 310))*1.5
            if v.co.y<axis:v.co.y=axis+(v.co.y-axis)*.10
        for f,aperture in [(820,1),(833,1),(834,.80),(835,.38),(836,.10),(842,.10),(843,.10),(844,.30),(845,.73),(846,1),(853,1)]:
            key.value=(1-aperture)/.90;key.keyframe_insert('value',frame=f)
        for fc in ob.data.shape_keys.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    rng=random.Random(820)
    for j in range(25):
        p=P('PORTRAIT_DUST_MOTE_'+str(j));p.ellipse(640,360,rng.uniform(.5,1.8),rng.uniform(.5,1.8),'#d9c7a3',0,alpha=rng.uniform(.1,.4),n=12);p.flush();root=A.group('PORTRAIT_MOTE_DRIFT_'+str(j),p.objects,(640,360),40)
        x,y=rng.uniform(180,1110),rng.uniform(140,690);A.pose(root,[(820,x,y,1,0),(853,x+rng.uniform(-15,15),y-rng.uniform(6,25),1,0)])
    return s


def crater(name='GLOWING_MONUMENT_CRATER',glow=True):
    p=P(name);rng=random.Random(699)
    p.shape('M270 379 L378 323 L581 298 L755 284 L1014 297 L1173 304 L1330 378 L1360 760 L205 770 Z','#b7772c' if glow else '#6b5b55',-35,INK,3)
    if glow:p.poly('M286 392 L406 340 L661 319 L914 316 L1117 331 L1320 404 L1330 760 L237 758 Z','#fff3af',-34,boost=1.45)
    boundary=[(270,379),(378,323),(581,298),(755,284),(1014,297),(1173,304),(1330,378),(1360,790),(205,790)]
    sites=[]
    for row in range(10):
        yy=289+(row/9)**1.48*540;n=23-row
        for col in range(n):sites.append((220+(col+.5)*1160/n+rng.uniform(-.32,.32)*1160/n,yy+rng.uniform(-13,13)))
    rocks=[]
    for i,(x,y) in enumerate(sites):
        cell=boundary[:]
        for j,(qx,qy) in enumerate(sites):
            if i==j:continue
            cell=PL.geo.clip_half(cell,qx-x,qy-y,(qx*qx+qy*qy-x*x-y*y)/2)
            if not cell:break
        if len(cell)<3:continue
        cx=sum(a for a,b in cell)/len(cell);cy=sum(b for a,b in cell)/len(cell);shrink=rng.uniform(.87,.93)
        substrate=[(cx+(a-cx)*.955,cy+(b-cy)*.955) for a,b in cell]
        p.poly(substrate,'#9c6e3d',-33.7)
        # Each native slab has a separately tilted top and a projected broken
        # side. The depression and raised rim remove the flat mosaic failure.
        angle=rng.uniform(-.16,.16);ca,sa=math.cos(angle),math.sin(angle);sx=rng.uniform(-.52,.52);sy=rng.uniform(-.48,.48)
        r=min(1,math.hypot((cx-790)/580,(cy-510)/300));height=25*r-38*(1-r)**1.8+rng.uniform(-15,15)
        pts=[]
        for a,b in cell:
            dx=(a-cx)*shrink;dy=(b-cy)*shrink
            pts.append((cx+dx*ca-dy*sa,cy+dx*sa+dy*ca-height-sx*dx-sy*dy))
        size=max(math.dist((cx,cy),q) for q in pts);rocks.append((cy-height,cx,size,pts))
    for j,(y,x,size,pts) in enumerate(sorted(rocks)):
        dz=-33+j*.045;depth=9+max(0,y-320)*.032
        p.shape([(xx,yy+depth) for xx,yy in pts],rng.choice(['#ac8b5c','#bda783','#94836c']),dz,INK,1.2)
        p.shape(pts,rng.choice(['#70636a','#7a6a67','#a38972','#c3a486','#59515c']),dz+.02,INK,1.6)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if a[1]+b[1]>y*2:p.stroke([a,(a[0],a[1]+depth)],'#66545e',1.0,dz+.04)
        if j%4==0:
            a=pts[0];b=pts[len(pts)//2];p.stroke([a,((x+a[0])*.5,y),(x+size*.15,y+size*.08),b],'#3f3b49',1,dz+.05)
    for j in range(24):
        x=rng.uniform(320,1270);y=rng.uniform(360,740);r=rng.uniform(12,30)*(1+(y-350)/800);h=rng.uniform(10,24)
        pts=[(x-r,y),(x-r*.2,y-r*.9),(x+r*.7,y-r*.4),(x+r,y+r*.7),(x-r*.3,y+r)]
        p.shape([(a,b+h) for a,b in pts],'#987d5c',-15+j*.01,INK,1.2);p.shape(pts,rng.choice(['#6b6069','#a18a76','#c1a389']),-14.9+j*.01,INK,1.7)
    p.flush()
    for key,mat in p.materials.items():
        if key[0] in ('#70636a','#7a6a67','#a38972','#c3a486','#59515c','#6b6069','#a18a76','#c1a389'):
            nt=mat.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION');tc=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=140;noise.inputs['Detail'].default_value=2;nt.links.new(tc.outputs['Generated'],noise.inputs[0]);rr=nt.nodes.new('ShaderNodeMapRange');rr.inputs['To Min'].default_value=.87;rr.inputs['To Max'].default_value=1.1;nt.links.new(noise.outputs['Fac'],rr.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[1].default_value=em.inputs[0].default_value;nt.links.new(rr.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],em.inputs[0])
    return p


def pedestal(z=-40):
    p=P('MONUMENT_NATIVE_PEDESTAL')
    for y,w,h,col in [(309,270,12,'#474651'),(301,253,10,'#91888b'),(291,235,12,'#524f59')]:
        p.shape([(475-w*.5,y),(475+w*.5,y-11),(475+w*.5,y+h),(475-w*.5,y+12+h)],col,z,INK,1.5);z+=.2
    p.shape([(357,253),(592,242),(592,295),(357,306)],'#b1a18b',z+.2,INK,2)
    p.shape([(352,245),(596,233),(600,245),(350,258)],'#c0b5a6',z+.4,INK,2)
    p.poly([(359,258),(394,256),(372,287),(359,286)],'#dfc99d',z+.5)
    p.shape([(565,263),(584,258),(584,283),(565,286)],'#7e8b85',z+.6,INK,1.2);p.flush();return p


def tiny_receiver(x,y,scale=1,layer=20):
    p=P('TINY_CRATER_PROTAGONIST');p.shape('M636 366 L644 366 L646 389 L642 389 L640 376 L638 389 L634 389 Z','#777987',0,INK,.7);p.shape('M635 358 L644 358 L645 369 L634 369 Z','#e6e0e7',1,INK,.7);p.stroke('M635 360 L632 367 L635 371 M644 360 L647 367 L643 371',INK,1,2);p.ellipse(640,352,6,6,'#e2dce7',3,n=32);p.ring(640,352,6,6,INK,.9,4,n=32);p.flush();root=A.group('TINY_RECEIVER_POSITION',p.objects,(640,352),layer);root.location.x=x*1.5;root.location.y=(720-y)*1.5;root.scale=(scale,scale,1);return root


def raised_hero():
    p=P('RAISED_ARMS_HERO_NATIVE')
    p.shape('M696 397 Q748 393 765 470 L771 624 L705 688 L684 568 Z','#bf8d31',14,INK,2)
    p.shape('M594 575 Q647 560 710 577 L741 620 L784 758 L710 765 L671 647 L663 772 L584 772 L583 640 Z','#e0dde7',20,INK,2.4)
    p.poly('M594 595 Q640 607 670 589 L673 644 L657 772 L586 772 L585 642 Z','#aaa5bc',20.2)
    p.shape('M572 406 Q616 395 656 399 L697 412 Q724 420 725 448 L713 514 L707 570 L602 581 L592 539 L567 489 Q540 437 552 419 Z','#b9b6cb',21,INK,2.8)
    p.poly('M575 410 L589 408 L605 443 L608 524 L622 572 L601 579 L591 537 L567 490 Q542 438 553 420 Z','#8c89a3',21.2)
    p.stroke('M597 405 Q623 421 624 446 L629 553 M679 411 L675 443 L683 553','#8d6c25',3.2,22)
    p.stroke('M613 536 Q629 540 642 533 M665 530 Q682 537 699 529','#78758e',1.6,22)
    p.shape('M554 417 Q536 407 524 379 L509 332 L491 281 L491 262 L524 256 L537 310 L552 349 L579 391 L589 414 Z','#eeebf0',23,INK,2.6)
    p.poly('M495 281 L512 322 L524 363 L539 394 L558 411 L554 418 Q536 409 524 379 L508 332 Z','#aaa6be',23.2)
    p.stroke('M514 303 Q518 329 527 341 M535 355 Q543 378 553 384','#9994ac',1.3,24)
    p.shape('M697 410 L718 365 L728 320 L731 267 L758 268 L756 322 L751 363 L739 399 Q730 425 716 436 Z','#eeecf1',23,INK,2.6)
    p.poly('M735 273 L744 272 L744 321 L736 364 L724 403 L716 425 L704 425 L718 365 L727 321 Z','#a7a3bc',23.2)
    p.shape('M489 261 L523 254 L527 269 L493 277 Z','#d4a644',25,INK,1.8)
    p.shape('M731 255 L758 258 L759 273 L728 270 Z','#d6a746',25,INK,1.8)
    p.shape('M494 261 L492 231 L487 212 L488 198 Q491 191 497 194 L500 191 L505 194 Q510 191 512 197 L515 195 L519 201 L515 222 L516 242 L522 255 Z','#efc39d',26,INK,1.9)
    p.shape('M733 256 L731 237 L733 220 L730 202 Q729 196 734 193 L739 195 Q743 190 748 194 Q752 190 755 196 L755 216 L753 232 L756 257 Z','#efc39d',26,INK,1.9)
    for x,y in [(492,198),(499,196),(506,198),(736,198),(743,197),(750,198)]:p.stroke([(x,y),(x+1,y+12),(x-1,y+15)],'#705744',1.1,27)
    p.stroke('M491 223 L501 229 L506 219 M733 225 L743 230 L749 221','#b88468',1.2,27)
    # Halo and authored frontal human face share the raised-arm pose.
    p.ring(621,344,30,46,'#f2d986',2.6,26,n=90,boost=1.3)
    p.shape('M603 314 Q620 302 640 315 L650 340 L646 368 Q637 388 618 386 L601 375 L596 347 Z','#caa98b',27,INK,2)
    p.poly('M635 315 L645 323 L650 341 L645 370 L634 383 L622 381 L630 362 L629 339 Z','#8c6b58',27.2)
    p.shape('M597 345 Q587 322 601 307 Q622 290 640 310 Q650 323 647 342 L639 329 L634 336 L629 322 L622 334 L619 320 L608 334 L606 324 Z','#7c7c82',28,INK,1.8)
    p.stroke('M601 319 Q610 309 616 308 M615 317 L621 305 M627 318 L631 306 M638 322 L639 314','#d0b9a0',1.3,29)
    p.stroke('M602 343 Q609 337 617 341 M626 340 Q635 336 641 342','#5d473e',2,30)
    p.shape('M601 347 Q610 342 618 347 Q608 353 601 347 Z','#d8c2a7',30,INK,.9);p.shape('M627 347 Q636 341 642 347 Q635 353 627 347 Z','#d8c2a7',30,INK,.9)
    p.ellipse(611,348,1.8,2,'#362c34',31,n=16);p.ellipse(635,347,1.8,2,'#362c34',31,n=16)
    p.stroke('M621 344 L618 356 L625 358','#765341',1,31)
    p.shape('M605 361 Q625 367 642 359 L639 370 Q621 378 608 369 Z','#4f332e',31,INK,1);p.shape('M607 362 Q625 369 640 362 L636 367 L612 367 Z','#eee1c3',32,None,0)
    p.shape('M602 388 L642 386 L653 400 L620 405 L591 401 Z','#e5e2eb',29,INK,1.8)
    p.stroke('M623 388 L625 401','#777282',1.4,30)
    # Sun badge and segmented belt remain attached to torso.
    p.ellipse(649,441,8,8,'#96782c',30,n=24)
    for j in range(8):
        a=j*math.tau/8;p.stroke([(649+math.cos(a)*9,441+math.sin(a)*9),(649+math.cos(a)*19,441+math.sin(a)*19)],'#96782c',2.4,30)
    p.shape('M600 554 Q647 541 713 551 L714 577 Q655 566 602 587 Z','#5d4923',31,INK,2)
    p.stroke('M601 581 Q650 566 713 575','#f0c75b',3,32);p.ellipse(664,562,8,8,'#8b6b24',32,n=24)
    p.flush();return A.group('RAISED_HERO_POSE',p.objects,(621,344),20)


def flying_hero(name='DISTANT_HERO',posture='up'):
    """Complete small airborne figure; no cropped medium-shot legs are reused."""
    p=P(name)
    p.shape('M638 342 Q623 349 618 377 L627 386 L639 374 L646 351 Z','#c29535',0,INK,1)
    hips=[(635,369),(646,369)];legs=[[(635,369),(627,381),(641,394),(649,396)],[(646,369),(658,379),(650,391),(657,394)]]
    for j,pts in enumerate(legs):
        p.stroke(pts,INK,8,1+j*.1);p.stroke(pts,'#dbd8e5',6,1.05+j*.1)
        p.stroke([pts[-2],pts[-1]],'#f0edf1',7,1.2+j*.1);p.stroke([(pts[-2][0]-2,pts[-2][1]-2),(pts[-2][0]+2,pts[-2][1]+2)],'#bb8e2a',2,1.3+j*.1)
    p.shape('M631 340 Q640 337 650 341 L652 357 L647 372 L634 372 L629 355 Z','#d8d6e2',3,INK,1)
    p.poly('M630 344 L637 344 L638 368 L634 371 L629 354 Z','#a5a2ba',3.2)
    p.stroke([(634,367),(648,367)],'#b48b2c',3,4)
    arms={'up':([(631,344),(624,328),(621,311)],[(649,344),(658,328),(661,312)]),'gather':([(631,344),(619,337),(626,325)],[(649,344),(663,337),(669,326)]),'throw':([(631,344),(625,355),(641,359)],[(649,344),(663,351),(675,344)])}
    for pts in arms[posture]:
        p.stroke(pts,INK,7,5);p.stroke(pts,'#ece8ee',5,5.1);p.ellipse(*pts[-1],3.1,4.4,'#d8b28d',6,n=16);p.ring(*pts[-1],3.1,4.4,INK,.7,6.1,n=20)
    p.ring(640,327,9,12,'#f6d77e',1.3,7,n=36,boost=1.25);p.ellipse(640,328,7,9,'#c6a182',8,n=30);p.poly('M633 329 L632 325 Q635 315 643 318 L648 323 L647 328 L644 323 L641 326 L639 323 L635 328 Z','#858183',8.2);p.stroke([(636,331),(638,331)],'#4e3f39',.7,9);p.stroke([(642,331),(645,331)],'#4e3f39',.7,9);p.stroke([(638,335),(643,335)],'#705144',.6,9)
    p.flush();return A.group(name+'_POSE',p.objects,(640,340),25)


def giant_bronze_bust():
    p=P('GIANT_BRONZE_BUST')
    p.shape('M518 341 L595 329 L697 346 L790 386 L945 531 L911 662 L781 673 L691 560 L602 609 L457 571 L274 467 L204 407 L399 364 L455 380 Z','#a87831',0,'#3a2923',4)
    p.poly('M206 407 L404 376 L513 425 L471 519 L337 467 Z','#ddaa55',.2);p.stroke('M204 407 L401 365 L503 409 L468 520 L348 470','#30241e',4.4,.5)
    p.shape('M512 420 Q434 450 385 499 L246 452 L184 411 L125 449 L88 486 Q115 566 197 588 L332 647 L437 650 L522 570 Z','#a77331',1,'#443023',3)
    p.poly('M105 482 L155 463 L229 503 L334 540 L403 518 L428 540 L348 585 L244 569 L168 532 Z','#c79343',1.2)
    p.shape('M744 380 Q774 353 812 363 L885 398 Q923 420 921 458 L868 505 L810 497 L749 454 Z','#b78036',2,'#50351e',3)
    p.shape('M837 414 L851 381 Q857 344 884 335 Q913 327 928 357 Q935 386 911 406 L893 432 L881 452 Z','#b78237',3,'#51361e',3)
    p.poly('M845 392 L862 359 L888 344 L907 350 L912 367 L892 399 L877 422 Z','#c79245',3.2)
    p.shape('M586 344 L603 302 L691 314 L716 379 L684 424 L615 399 Z','#d4a045',4,'#4b3220',3)
    p.shape('M540 194 Q547 137 603 116 Q664 91 710 128 Q752 160 745 225 L734 282 Q720 331 680 359 Q635 386 590 353 Q544 319 535 261 Z','#d1a151',5,'#38261f',4)
    p.poly('M541 211 L580 182 L603 213 L590 244 L612 266 L593 296 L629 333 L671 353 Q626 385 591 351 Q544 319 535 262 Z','#725028',5.2)
    p.poly('M685 139 L716 154 L735 189 L740 223 L724 272 L705 302 L685 307 L688 265 L676 226 Z','#b47d34',5.3)
    p.shape('M536 222 Q515 181 546 140 Q586 84 645 93 Q716 91 741 147 Q751 169 744 195 L728 177 L710 183 L711 161 L693 175 L686 150 L670 167 L667 143 L648 159 L641 137 L620 161 L611 146 L592 169 L583 159 L565 193 L554 185 L548 222 Z','#493224',6,'#33251f',3)
    for a,b,c in [((550,175),(571,140),(588,129)),((582,159),(600,126),(619,111)),((614,149),(638,116),(656,109)),((650,145),(675,123),(682,119)),((683,153),(703,138),(710,135)),((719,171),(730,151),(731,145))]:p.stroke([a,b,c],'#896033',2.3,7)
    p.shape('M566 213 Q587 198 614 215 L611 224 Q587 212 570 224 Z','#805729',7,None,0);p.shape('M661 212 Q685 196 709 219 L708 229 Q684 211 664 226 Z','#795027',7,None,0)
    p.shape('M570 231 Q591 223 611 234 Q588 247 570 231 Z','#ac7b36',8,'#563a21',2.2);p.shape('M663 234 Q685 221 705 239 Q684 248 663 234 Z','#b78236',8,'#563a21',2.2)
    p.stroke('M572 240 Q587 251 605 243 M665 245 Q686 256 701 249','#6e4923',2.2,8.5)
    p.shape('M630 217 Q645 203 652 220 L652 255 L664 281 Q651 297 629 286 L616 280 L628 260 Z','#805524',9,None,0)
    p.stroke('M624 281 Q642 293 659 282','#54391e',2.4,10)
    p.shape('M588 293 Q643 325 703 296 Q696 334 650 343 Q606 340 588 312 Z','#4b3120',10,'#51351f',2.5)
    p.shape('M592 297 Q644 327 699 300 L691 313 Q643 333 600 310 Z','#f1c067',11,None,0)
    for x in range(605,690,12):p.stroke([(x,310+(x-646)*.04),(x,319+(x-646)*.03)],'#785226',1.2,12)
    p.stroke('M595 278 Q584 287 585 303 M699 277 Q713 288 711 308 M614 350 Q650 365 677 346','#865b2a',2,12)
    p.flush();return A.group('GIANT_BRONZE_BUST_TUMBLE',p.objects,(640,250),-5)


def ground(args,land=False):
    first,last=(762,762) if land else (699,710);s=lib.init_scene('OPEN_038_NATIVE_LAND' if land else 'OPEN_033_NATIVE_GROUND',args,first,last)
    A.city();pedestal();crater();statue=A.bronze_statue();root=A.group('DISTANT_MONUMENT_POSE',statue.objects,(640,355),10 if land else -41)
    if land:A.pose(root,[(762,824,352,1,-32)])
    else:A.pose(root,[(699,477,161,.37,0),(710,477,161,.37,0)])
    tiny_receiver(787,502,.75,20)
    p=P('SMALL_CRATER_BEAM');p.stroke([(783,478),(832,550)],'#fffae0',2.7,23,boost=1.8);p.flush()
    if land:
        root=flying_hero(posture='throw');A.pose(root,[(762,488,160,.9,-17)])
    for j in range(7 if land else 6):
        root=A.smoke('GROUND_NATIVE_SMOKE_'+str(j),780+(j-3)*36,560+(j%2)*27,120+(j%3)*24,j,50+j*.1)
        if land:A.pose(root,[(762,770+(j-3)*30,538+(j%2)*18,.9,0)])
        else:A.pose(root,[(699,780+(j-3)*32,560,.02,0),(710,780+(j-3)*56,523+(j%2)*28,1.2,0)])
    A.flying_debris(first,last,first,12);return s


def lift(args):
    s=lib.init_scene('OPEN_034_NATIVE_MONUMENT_LIFT',args,711,728);A.city('lift')
    p=P('LOW_ANGLE_MONUMENT_BASE');p.shape([(-80,535),(1360,355),(1360,760),(-80,760)],'#7a737a',-35,INK,2);p.poly([(-80,551),(1360,382),(1360,408),(-80,584)],'#b3a28c',-34);p.stroke([(-80,585),(1360,409)],'#383540',3,-33);p.flush()
    statue=A.bronze_statue();root=A.group('LIFTING_WHOLE_MONUMENT',statue.objects,(640,355),1);A.pose(root,[(711,675,270,.82,0),(718,675,246,.90,-3),(728,655,241,.91,17)])
    hero=flying_hero('LIFT_HERO_UP','up');A.pose(hero,[(711,650,144,.85,-6),(728,712,157,.85,10)])
    for ob in hero.children:PL.visible_between(ob,717,728)
    hero=flying_hero('LIFT_HERO_GATHER','gather');A.pose(hero,[(711,650,144,.85,-6),(716,672,148,.85,0)])
    for ob in hero.children:PL.visible_between(ob,711,716)
    A.flying_debris(711,728,711,14);return s


def close(args):
    s=lib.init_scene('OPEN_035_NATIVE_ROTATING_BRONZE_FACE',args,729,744);city=A.city('lift');cityroot=A.group('BLURRED_CITY_VERTICAL_TRAVEL',city.objects,(640,360),0);A.pose(cityroot,[(729,640,360,1.3,0),(744,640,120,1.3,0)])
    before=set(bpy.data.objects);giant=giant_bronze_bust();A.pose(giant,[(729,623,247,1,21),(735,642,237,1.03,100),(739,652,223,1.04,167),(744,660,213,1.05,185)])
    hero=raised_hero();A.pose(hero,[(729,621,344,1,0),(744,630,352,1.02,1)])
    fg=[ob for ob in set(bpy.data.objects)-before if ob.type=='MESH'];PL.background_blur(s,fg)
    for n in s.node_tree.nodes:
        if n.type=='BLUR':n.size_x=4;n.size_y=28
    return s


def arc(args):
    s=lib.init_scene('OPEN_036_NATIVE_MONUMENT_ARC',args,745,758)
    p=P('ARC_PERSISTENT_SKY');p.poly([(-100,-100),(1380,-100),(1380,820),(-100,820)],'#213647',-200);p.flush()
    city=A.city('lift');root=A.group('ARC_TOWER_CAMERA_FOLLOW',city.objects,(640,360),0);A.pose(root,[(745,640,360,1,0),(750,640,-30,1,0),(758,640,-760,1,0)])
    before=set(bpy.data.objects);A.city();crater();groundobs=[ob for ob in set(bpy.data.objects)-before if ob.type=='MESH'];root=A.group('ARC_GROUND_CAMERA_FOLLOW',groundobs,(640,360),0);A.pose(root,[(745,640,1300,1,0),(749,640,1010,1,0),(754,640,510,1,0),(758,640,260,1.18,0)])
    statue=A.bronze_statue();root=A.group('AIRBORNE_MONUMENT_TURN',statue.objects,(640,355),30);A.pose(root,[(745,630,355,.90,180),(749,710,310,.95,230),(754,765,348,1.00,284),(758,696,340,1.07,326)])
    hero=flying_hero('ARC_HERO_RELEASE','up');A.pose(hero,[(745,643,515,.92,8),(750,570,315,.90,-15)])
    for ob in hero.children:PL.visible_between(ob,745,750)
    hero=flying_hero('ARC_HERO_FOLLOW_THROUGH','throw');A.pose(hero,[(751,555,282,.9,-15),(758,474,125,.85,-10)])
    for ob in hero.children:PL.visible_between(ob,751,758)
    for j in range(6):
        root=A.smoke('ARC_NATIVE_SMOKE_'+str(j),700+(j-3)*110,590,80+(j%3)*16,j,45+j*.1);A.pose(root,[(745,650,900,0,0),(753,650+(j-3)*100,700,.3,0),(758,650+(j-3)*110,410+(j%3)*70,.75,0)])
    A.flying_debris(745,758,745,18);return s


def impact(args):
    s=lib.init_scene('OPEN_037_NATIVE_STATUE_IMPACT',args,759,761);p=P('MONUMENT_IMPACT_NATIVE_RADIAL');dark='#18202d';cream='#f2e6c5';p.poly([(-40,-40),(1320,-40),(1320,760),(-40,760)],dark,-100)
    rng=random.Random(759);cx,cy=676,560
    for j in range(133):
        a=rng.uniform(0,math.tau);r=rng.uniform(15,55);le=rng.uniform(180,1150);w=rng.uniform(1,17);dx=math.cos(a);dy=math.sin(a)*.20;p.poly([(cx+dx*r-dy*w,cy+dy*r+dx*w),(cx+dx*le,cy+dy*le),(cx+dx*r+dy*w,cy+dy*r-dx*w)],cream,-40+j*.006)
    p.ring(cx,cy,430,73,cream,2.1,-30,n=140)
    for j in range(27):
        x=rng.uniform(400,855);y=rng.uniform(235,490);w=rng.uniform(1,8);p.poly([(x-w,560),(x,y),(x+w,560)],cream,-29+j*.01)
        if j%3==0:p.shape([(x-7,y-20),(x+6,y-27),(x+12,y-13),(x-5,y-10)],cream,-28,None,0)
    p.flush();statue=A.bronze_statue('IMPACT_MONUMENT_SILHOUETTE');root=A.group('IMPACT_NATIVE_STATUE',statue.objects,(640,355),3);A.pose(root,[(759,612,362,.96,342),(761,612,369,1.00,342)])
    for key,mat in statue.materials.items():
        col=cream if key[0]==A.BRONZE_DARK else dark;em=next(n for n in mat.node_tree.nodes if n.type=='EMISSION');em.inputs[0].default_value=lib.rgba(col);lib.animate_material(mat,col,dark if col==cream else cream,760,761)
    hero=flying_hero('IMPACT_DISTANT_HERO','throw');A.pose(hero,[(759,497,184,1,-20),(761,498,182,1,-20)])
    seen_materials=set()
    for ob in hero.children:
        for mat in ob.data.materials:
            if mat.name in seen_materials:continue
            seen_materials.add(mat.name)
            em=next(n for n in mat.node_tree.nodes if n.type=='EMISSION');rgb=tuple(em.inputs[0].default_value)[:3];outline=any(math.dist(rgb,lib.rgba(c)[:3])<1e-5 for c in (INK,'#f6d77e'));col=cream if outline else dark;em.inputs[0].default_value=lib.rgba(col);lib.animate_material(mat,col,dark if col==cream else cream,760,761)
    for key,mat in p.materials.items():lib.animate_material(mat,key[0],cream if key[0]==dark else dark,760,761)
    return s


def street_dust(args):
    s=lib.init_scene('OPEN_039_NATIVE_STREET_DUST',args,763,819);A.city();pedestal();p=P('AFTERMATH_BROKEN_STREET')
    p.shape('M-30 492 L94 450 L189 405 L287 390 L391 359 L466 381 L570 361 L660 400 L765 381 L846 350 L958 368 L1026 403 L1155 420 L1310 489 L1310 572 L-30 572 Z','#796c6d',-30,INK,3)
    rng=random.Random(763)
    for j in range(37):
        x=rng.uniform(80,1190);y=rng.uniform(390,505);p.stroke([(x-35,y+38),(x,y-20),(x+25,y-4),(x+43,y+18)],'#44404d',1.8,-29)
    p.poly([(-50,595),(1360,548),(1360,770),(-50,770)],'#b59b86',-25);p.stroke([(-50,625),(1360,580)],'#403e4b',2,-24);p.flush()
    hero=flying_hero('DUST_DISTANT_HERO','throw');A.pose(hero,[(763,740,250,.46,0),(789,740,235,.46,0),(819,740,230,.46,0)])
    for j in range(10):
        p=P('NATIVE_RISING_CURL_'+str(j));p.shape('M628 405 Q604 373 623 354 Q661 337 642 317 Q610 295 634 281 Q661 275 673 294 Q684 321 660 341 Q647 357 666 369 L652 382 Q641 369 641 354 Q626 370 642 393 Z','#b9b6cd',0,None,0);p.poly('M633 284 Q620 304 645 317 Q664 336 638 348 Q624 359 631 375 L638 391 L627 379 Q612 363 628 346 Q653 332 636 318 Q616 306 625 293 Z','#858095',.2);p.flush();root=A.group('CURL_NATIVE_DRIFT_'+str(j),p.objects,(640,360),18+j*.1)
        x=110+j*116;y=390+(j%3)*18;A.pose(root,[(763,x,y,.55+(j%3)*.20,(-1)**j*20),(789,x+(-1)**j*30,y-155,.8+(j%3)*.3,(-1)**j*50),(819,x+(-1)**j*50,y-320,1.3,(-1)**j*80)])
    for j in range(13):
        x=684+(j-6)*26;y=530+(j%3)*12;root=A.smoke('STREET_ORANGE_PURPLE_BILLOW_'+str(j),x,y,115+(j%4)*19,j,40+j*.1)
        A.pose(root,[(763,x,y,.72,0),(780,670+(j-6)*72,430+(j%3)*27,1.30,0),(800,660+(j-6)*116,400+(j%3)*65,1.80,0),(819,650+(j-6)*145,370+(j%3)*50,2.05,0)])
    for j in range(6):
        root=A.smoke('PASSING_FOREGROUND_DUST_'+str(j),j*260,780,230,800+j,80+j*.1)
        A.pose(root,[(763,j*260,940,.01,0),(778,j*260,790,1,0),(793,j*260,520,1.35,0),(819,j*260,85,1.6,0)])
    A.flying_debris(763,819,763,25,large=True);return s


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=3);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,args.frames.split(','))));out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    if any(f<699 or f>853 for f in frames):raise ValueError('Only source699..853')
    receipt={'schema':'gravity-native-monument/1','source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'art_sha256':hashlib.sha256((HERE/'art.py').read_bytes()).hexdigest(),'backend':'github' if os.environ.get('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    jobs=[('GROUND',699,710,ground),('LIFT',711,728,lift),('CLOSE',729,744,close),('ARC',745,758,arc),('IMPACT',759,761,impact),('LAND',762,762,lambda a:ground(a,True)),('STREET_DUST',763,819,street_dust),('PORTRAIT',820,853,portrait)]
    for name,start,end,build in jobs:
        selected=[f for f in frames if start<=f<=end]
        if not selected:continue
        t=time.perf_counter();s=build(args);s.frame_set(selected[0]);s['reference_video_pixels_loaded']=False;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL'
        if args.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/(name+'_ANIMATED_NATIVE.blend')),check_existing=False)
        for f in selected:
            s.frame_set(f);p=out/f'F{f:06d}.png';s.render.filepath=str(p);rt=time.perf_counter();bpy.ops.render.render(write_still=True)
            receipt['frames'].append({'frame':f,'path':p.name,'render_wall_seconds':time.perf_counter()-rt,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[args.width,args.height],'samples':args.samples,'visual_final':False})
        receipt.setdefault('scene_build_and_render_seconds',{})[name]=time.perf_counter()-t;(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    if len(receipt['frames'])!=len(frames):raise RuntimeError('Requested source frames not yet implemented')
    print(json.dumps({'output':str(out),'frames':[r['frame'] for r in receipt['frames']],'visual_final':False}))


if __name__=='__main__':main()
