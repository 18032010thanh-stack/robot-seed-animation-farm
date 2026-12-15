"""Native wall, window, controls, rear child and back of fabric sun toy.
The child silhouette is adapted for the observed chamber clothing/raised arm.
Head/curl family follows the frozen Gravity home child semantic design; its
back-facing toy is newly authored because the source shows the unprinted side.
"""
import math,random
import bpy
A=None

def attach(core):
    global A,D,C,N
    A=core;D=A.D;C=A.C;N=A.N

def tint(ob,keys):return A.material_color_key(ob,keys)

def native_wall(first,last,cool=False,wide=False):
    start=set(bpy.data.objects)
    A.gradient('chamber_painted_steel',[(-600,-700),(1600,-700),(1600,1200),(-600,1200)],['#202843','#30344f','#1d2640'] if cool else ['#544d67','#716676','#5d586d'],-120)
    # Procedural, world-anchored pigment gives the painted steel a continuous
    # mottled surface; it does not sample any image or extracted source contour.
    wall=next(o for o in bpy.data.objects if o.name.startswith('chamber_painted_steel'))
    nt=wall.data.materials[0].node_tree;n=nt.nodes;l=nt.links;em=next(x for x in n if x.type=='EMISSION');base=em.inputs['Color'].links[0].from_socket
    geo=n.new('ShaderNodeNewGeometry');vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(.014,.016,.014);l.new(geo.outputs['Position'],vec.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.72;l.new(vec.outputs[0],noise.inputs[0])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.67,.67,.67,1);ramp.color_ramp.elements[1].color=(1.14,1.14,1.14,1);l.new(noise.outputs['Fac'],ramp.inputs[0])
    mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;l.new(base,mul.inputs[1]);l.new(ramp.outputs[0],mul.inputs[2]);l.new(mul.outputs[0],em.inputs['Color'])
    rng=random.Random(2834 if not wide else 3120)
    for i in range(55):
        x=rng.uniform(-400,1400);y=rng.uniform(-400,1000);r=rng.uniform(8,48);sx=rng.uniform(.5,1.7)
        p=[]
        for j in range(24):
            ang=math.tau*j/24;rr=r*rng.uniform(.84,1.05);p.append(((x+math.cos(ang)*rr*sx)*2,(y+math.sin(ang)*rr)*2))
        D.batch_poly(p,rng.choice(['#30334d','#33344e','#2c3048','#35354e']) if cool else rng.choice(['#666070','#716776','#6c6272','#625c6d']),-119+i*.0001,alpha=.42)
    D.flush_batches()
    if wide:
        seams=[[(202,-300),(95,800)],[(320,-300),(360,800)],[(643,-300),(737,800)],[(952,-300),(1100,800)]]
        horizontals=[[(-400,290),(1500,-120)],[(-400,710),(1500,375)]]
    else:
        seams=[[(260,-400),(150,850)],[(626,-400),(796,850)],[(836,-400),(1128,850)]]
        horizontals=[[(-400,99),(1500,265)],[(-400,600),(1500,677)]]
    for q in seams+horizontals:
        A.line('steel_panel_dark_seam',q,'#343349' if cool else '#494151',1.6,z=-114)
        A.line('steel_panel_seam_glint',[(x+2,y+2) for x,y in q],'#707084' if cool else '#a4939b',.6,z=-113)
        a,b=q;length=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(2,int(length/39))
        for j in range(n+1):
            t=j/n;x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
            for side in [-1,1]:
                xx=x+side*7 if q in seams else x;yy=y if q in seams else y+side*6
                A.ellipse('steel_rivet_shadow',xx+.7,yy+1.1,2.8,2.7,'#4a4154',None,z=-112)
                A.ellipse('steel_rivet_cap',xx,yy,2.2,2.2,'#746a7b' if cool else '#9d8a93',None,z=-111)
                A.line('rivet_crescent',[(xx-1.5,yy-1),(xx+.8,yy-1.5)],'#aaa0ad',.5,z=-110)
    for i in range(85):
        x=rng.uniform(-100,1100);y=rng.uniform(-100,700)
        A.line('steel_fine_scratch',[(x,y),(x+rng.uniform(7,50),y+rng.uniform(-4,6))],'#777287' if cool else '#c0abb2',rng.uniform(.25,.7),z=-109,alpha=.55)
    for i in range(38):
        x=rng.uniform(-50,1050);y=rng.uniform(-20,650);r=rng.uniform(1,5)
        q=[(x+math.cos(math.tau*j/7)*r*rng.uniform(.6,1.3),y+math.sin(math.tau*j/7)*r*rng.uniform(.6,1.3)) for j in range(7)]
        A.shape('metal_chipped_paint',q,'#bd927d' if i%4 else '#e5b18a',None,z=-108)
    if not cool:A.glow('room_warm_bounce_on_steel',650,170,650,'#f2bc84',.16,1,-106)
    return set(bpy.data.objects)-start

def window(q,outer,first,last,warm_keys=None,blue=False):
    start=set(bpy.data.objects)
    A.shape('window_frame_cast_shadow',[(x+8,y+17) for x,y in outer],'#343854',None,z=-104,alpha=.75)
    colors=['#495f77','#3f5d74'] if blue else ['#343646','#635d5d']
    back=A.gradient('window_inner_room',q,colors,-55)
    tl,tr,br,bl=q
    # The recess is source-specific perspective geometry, with its own back corners.
    backtl=D.qlerp(q,.10,.36);backtr=D.qlerp(q,.87,.36);backbr=D.qlerp(q,.88,1);backbl=D.qlerp(q,.1,1)
    ceiling=A.shape('window_recess_ceiling',[tl,tr,backtr,backtl],'#374155' if blue else '#3c3b4d',None,z=-53)
    left=A.shape('window_recess_left',[tl,backtl,backbl,bl],'#36556c' if blue else '#4a4551',None,z=-52)
    right=A.shape('window_recess_right',[tr,br,backbr,backtr],'#3b5269' if blue else '#5a5158',None,z=-52)
    A.line('window_recess_corner_seams',[bl,backbl,backtl,backtr,backbr,br],'#303141',1,z=-51)
    A.line('window_back_wall_join',[D.qlerp(q,.10,.62),D.qlerp(q,.88,.65)],'#343444',1,z=-50)
    if warm_keys:
        tint(ceiling,[(f,'#3c3b4d' if v==0 else '#7c756a') for f,v in warm_keys])
        tint(left,[(f,'#4a4551' if v==0 else '#8b795b') for f,v in warm_keys])
        tint(right,[(f,'#5a5158' if v==0 else '#a8966d') for f,v in warm_keys])
        # A new emission-color ramp provides smooth warm-up without a media input.
        ma=back.data.materials[0];nt=ma.node_tree
        ramp=next(n for n in nt.nodes if n.type=='VALTORGB')
        for j,e in enumerate(ramp.color_ramp.elements):
            for f,v in warm_keys:e.color=(*D.rgb(('#343646' if j==0 else '#494654') if v==0 else ('#766d5b' if j==0 else '#9c8a63')),1);e.keyframe_insert('color',frame=f)
    # Structural ring remains in front of the native actor, not painted onto it.
    for i in range(4):
        j=(i+1)%4;A.shape('window_frame_bevel',[outer[i],outer[j],q[j],q[i]],['#a4979c','#9b8d92','#aa9698','#aa9b9f'][i] if not blue else ['#5f5e75','#56576e','#53576f','#646078'][i],'#494657',1,z=205+i*.01)
        A.line('window_frame_outer_seam',[outer[i],outer[j]],'#424154',1.7,z=206)
        A.line('window_inner_edge_glint',[q[i],q[j]],'#b2a49e' if not blue else '#7e879b',1,z=207)
    for side in [0,1]:
        aa,bb=(outer[0],outer[3]) if side==0 else (outer[1],outer[2]);ii,jj=(q[0],q[3]) if side==0 else (q[1],q[2])
        for v in [.15,.78]:
            x=(aa[0]*(1-v)+bb[0]*v+ii[0]*(1-v)+jj[0]*v)/2;y=(aa[1]*(1-v)+bb[1]*v+ii[1]*(1-v)+jj[1]*v)/2
            A.ellipse('frame_native_bolt',x,y,4.6,5,'#58546b','#3e3b50',.7,z=208)
            A.line('bolt_slot',[(x,y-3),(x,y+2.5)],'#8e8292',.8,z=209)
    # Reflected ceiling strips are clipped as geometry to the glass polygon.
    before=set(bpy.data.objects)
    a=D.qlerp(q,.025,.38);b=D.qlerp(q,.03,.48);c=D.qlerp(q,.53,1);d=D.qlerp(q,.42,1)
    A.shape('glass_wide_diagonal_reflection',[a,b,c,d],'#d1e0e2' if blue else '#e6e3d1',None,z=194,alpha=.35 if blue else .18)
    a=D.qlerp(q,.05,.30);b=D.qlerp(q,.06,.34);c=D.qlerp(q,.61,1);d=D.qlerp(q,.58,1)
    A.shape('glass_thin_diagonal_reflection',[a,b,c,d],'#d7e8ef' if blue else '#e8e8db',None,z=195,alpha=.42 if blue else .14)
    C.clip_materials(set(bpy.data.objects)-before,A.p2(q),'native_glass_border')
    return set(bpy.data.objects)-start

def back_toy(first,last,keys):
    start=set(bpy.data.objects);D.Z=225
    p='M0 -54 Q8 -56 9 -43 L10 -31 L27 -40 Q37 -47 39 -40 Q42 -35 34 -26 L25 -14 L44 -14 Q58 -15 57 -5 Q57 1 47 4 L31 9 L45 27 Q49 35 42 40 Q36 43 30 37 L17 25 L12 43 Q9 59 1 57 Q-6 58 -8 44 L-11 28 L-28 42 Q-38 50 -43 42 Q-46 34 -35 26 L-26 14 L-45 10 Q-60 6 -57 -2 Q-56 -10 -43 -9 L-28 -10 L-41 -27 Q-50 -36 -42 -42 Q-35 -46 -28 -37 L-12 -26 L-9 -43 Q-7 -55 0 -54 Z'
    A.shape('fabric_sun_back_silhouette',p,'#d6ad38','#262639',3.3)
    A.shape('fabric_sun_back_shade','M7 -28 Q33 -15 29 11 Q24 34 -7 31 L-14 45 L-7 30 Q-26 18 -28 4 Q-9 22 10 11 Q20 0 7 -28 Z','#ba8e27',None)
    for j in range(28):
        a=math.tau*j/28;b=a+.13
        A.line('toy_back_sewn_stitch',[(29*math.cos(a),29*math.sin(a)),(29*math.cos(b),29*math.sin(b))],'#8f7329',1.1)
    for p in ['M-16 -24 L-20 -33','M9 -28 L11 -40','M27 -6 L41 -8','M15 25 L22 34','M-9 29 L-10 41','M-26 10 L-40 12']:
        A.line('toy_fabric_ray_fold',p,'#b18a2d',.8)
    g=A.group('native_child_toy_pose',set(bpy.data.objects)-start,(0,0));A.pose(g,keys);return g,set(bpy.data.objects)-start

def rear_child(first,last,mode='shoulder',toy_keys=None):
    start=set(bpy.data.objects);D.Z=230
    # Full chamber rear view has a longer tunic and trouser hems than the home view.
    A.shape('child_long_trousers','M438 453 L526 453 L531 515 L490 519 L484 466 L479 519 L438 515 Z','#90909b','#292a40',2)
    A.shape('child_trouser_shadow','M439 457 L451 460 L454 515 L438 515 Z','#747785',None)
    A.line('child_trouser_seams','M486 466 L490 518 M443 508 L478 511 M496 510 L526 507','#676978',1.2)
    for x in list(range(445,479,6))+list(range(495,527,6)):A.line('trouser_hem_stitch',[(x,507),(x+3,507)],'#494b5f',.8)
    A.shape('child_left_bare_foot','M447 514 L475 516 L473 526 Q468 530 453 531 L448 528 L442 529 L441 524 Z','#d8d4dc','#292a40',2)
    A.shape('child_right_bare_foot','M498 517 L524 515 L535 524 L536 529 L501 531 L495 528 Z','#d8d4dc','#292a40',2)
    A.line('child_toe_folds','M446 523 L448 527 M452 521 L453 526 M530 525 L529 528 M525 523 L523 528','#7a7488',.7)
    A.shape('child_tunic','M445 303 L466 296 L499 298 L519 306 L536 328 L528 377 L531 462 Q492 473 418 463 L420 376 L409 336 Z','#9b9ba8','#292a40',2.5)
    A.shape('tunic_left_fold_shadow','M439 316 L430 367 L434 443 Q474 457 518 450 L531 462 Q490 472 418 463 L420 375 L409 336 Z','#7d8191',None)
    A.line('tunic_collar_seam','M449 306 Q473 326 502 306','#626675',2)
    A.line('tunic_long_folds','M455 321 Q442 328 447 338 M499 324 L495 341 M431 396 Q462 410 491 399','#717686',2)
    A.shape('child_right_sleeve','M502 308 L524 311 L546 345 L526 354 L510 364 L499 328 Z','#a2a0a9','#292a40',2.2)
    A.shape('child_right_forearm','M527 350 L538 347 Q545 369 544 387 L548 421 L539 429 L531 420 L530 390 L524 370 Z','#d2cfda','#292a40',2.2)
    A.shape('child_right_fingers','M539 420 L547 419 L548 443 L545 450 L543 445 L541 449 L537 445 L535 427 Z','#d4d0dc','#292a40',1.4)
    A.line('child_right_arm_shade','M536 358 Q539 377 537 392 L541 416','#9b96a8',2)
    up='M431 315 L411 300 L391 275 Q387 267 394 260 L409 260 L428 278 L448 296 Z'
    down='M431 315 L416 335 L407 364 L406 407 L418 413 L425 399 L426 370 L449 335 Z'
    armkeys={first:up,last:up} if mode=='up' else {first:down,last:down}
    if mode=='lower':armkeys={first:up,3096:up,3104:down,last:down}
    A.morph('child_left_sleeve_and_arm',armkeys,'#a4a2ac','#292a40',2.4,100)
    if mode=='lower':
        A.morph('child_left_cuff_line',{first:[(394,279),(414,263)],3096:[(394,279),(414,263)],3104:[(408,368),(426,371)],last:[(408,368),(426,371)]},None,'#686c7e',2,30,False)
    else:A.line('child_left_cuff_line',[(408,368),(426,371)] if mode!='up' else [(394,279),(414,263)],'#686c7e',2)
    A.shape('child_neck','M462 290 L497 289 L500 309 Q481 318 459 308 Z','#d0ccd7','#292a40',1.8,z=236)
    A.line('child_neck_vertical','M483 295 L484 308','#8a839b',1.2,z=237)
    # Sphere-like color planes are native materials/curves, matching the round head family.
    hd=A.ellipse('child_rear_round_head',480,220,80,80,'#d2ced7','#242337',3.4,z=242)
    ma=hd.data.materials[0].copy();hd.data.materials[0]=ma;nt=ma.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION');co=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*D.rgb('#a7a5b9'),1);r.color_ramp.elements[1].color=(*D.rgb('#e4ddcc'),1);nt.links.new(co.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['Y'],r.inputs[0]);nt.links.new(r.outputs[0],em.inputs[0])
    A.shape('child_head_cool_lower_plane','M402 205 Q405 254 436 277 Q488 305 531 274 Q549 255 556 232 Q552 279 516 294 Q468 311 431 282 Q404 262 402 229 Z','#aaa7bf',None,z=243)
    A.line('child_head_warm_rim','M406 206 Q414 160 452 145 Q481 136 506 145','#ead49e',1.5,z=244)
    A.line('child_single_curl',('M459 141 Q460 114 446 109 Q428 108 428 121 Q430 134 443 130 Q453 127 445 121' if first<3000 else 'M501 141 Q500 114 514 109 Q532 108 532 121 Q530 134 517 130 Q507 127 515 121'),'#25233a',6.5,z=245)
    if toy_keys is None:
        xy=(423,170) if mode in ('up','lower') else (448,300)
        toy_keys=[(first,*xy,.65 if mode=='shoulder' else 1,0),(last,*xy,.65 if mode=='shoulder' else 1,0)]
        if mode=='lower':toy_keys=[(first,423,170,1,0),(3096,423,170,1,0),(3104,391,443,.88,-8),(last,391,443,.88,-8)]
    # Toy lies behind the head, with the seam and stuffing visible from the rear.
    back_toy(first,last,toy_keys)
    obs=set(bpy.data.objects)-start;g=A.group('chamber_child_rear_pose',obs,(480,220));return g,obs

def vault():
    # Annular native steel geometry with clipped glazing behind it.
    x,y,rx,ry=-44,261,210,276
    A.ellipse('vault_outer_shadow',x,y,rx+14,ry+12,'#242b46',None,z=-80,rot=13)
    A.ellipse('vault_outer_ring',x,y,rx,ry,'#414a68','#262a44',2,z=-79,rot=13)
    def ep(a,rxx,ryy):
        xx=rxx*math.cos(a);yy=ryy*math.sin(a);c=math.cos(math.radians(13));s=math.sin(math.radians(13));return(x+xx*c-yy*s,y+xx*s+yy*c)
    for i in range(32):
        a=math.tau*i/32;b=math.tau*(i+.7)/32
        if i%2==0:A.shape('vault_hazard_stripe',[ep(a,rx,ry),ep(b,rx,ry),ep(b,rx-12,ry-12),ep(a,rx-12,ry-12)],'#d09c29',None,z=-78)
    A.ellipse('vault_inner_steel',x,y,rx-15,ry-18,'#525a78','#242a44',1.5,z=-77,rot=13)
    A.ellipse('vault_inner_opening',x,y,rx-80,ry-65,'#74929d','#30354b',2,z=-76,rot=13)
    inner=D.ellipse(x,y,rx-80,ry-65,13)
    start=set(bpy.data.objects)
    A.shape('vault_window_upper_light',[(-220,-100),(170,-100),(170,170),(-220,380)],'#b7c0c6',None,z=-75)
    A.line('vault_glass_crossbar',[(-260,340),(180,245)],'#2b3047',6,z=-74)
    A.line('vault_glass_vertical',[(-10,-100),(30,600)],'#34384e',3,z=-74)
    A.line('vault_back_room_edges',[(-170,165),(11,249),(149,210)],'#697b8e',1.3,z=-74)
    C.clip_materials(set(bpy.data.objects)-start,A.p2(inner),'vault_native_inner_clip')
    for j in range(27):
        a=math.tau*j/27;xx,yy=ep(a,rx-30,ry-30);A.ellipse('vault_ring_bolt',xx,yy,4.2,4.8,'#3e425d','#30324d',.7,z=-72)
    for ang in [0.1,.7,1.4,2.1,3.0,3.8,4.7,5.5]:
        A.line('vault_segment_join',[ep(ang,rx-47,ry-47),ep(ang,rx-15,ry-18)],'#30354f',1,z=-71)


def control_window(first,last):
    start=set(bpy.data.objects);native_wall(first,last,True)
    q=[(292,130),(680,69),(699,267),(283,306)];outer=[(275,100),(697,46),(718,294),(265,333)]
    window(q,outer,first,last,None,True)
    actor=set(bpy.data.objects);D.Z=20
    A.shape('control_operator_torso','M574 147 Q592 131 621 143 L649 160 Q662 181 663 211 L674 274 L552 288 L554 213 L536 182 Z','#354d60',None,alpha=.72)
    A.shape('control_operator_head','M580 89 Q586 74 607 76 Q629 79 635 99 L632 126 L624 141 L593 144 L581 131 L577 110 Z','#3c5263',None,alpha=.76)
    A.shape('control_operator_arm','M577 153 L557 160 L528 150 L507 126 L493 131 L505 161 L530 184 L557 191 L587 177 Z','#4b6072',None,alpha=.8)
    A.shape('control_small_white_rectangle',[(516,151),(538,148),(549,196),(523,201)],'#d9e0e3','#8393a4',2,z=25,alpha=.8)
    A.shape('control_operator_hand','M493 131 L483 128 L474 132 L481 139 L496 143 L508 136 L507 126 Z','#928c88','#687081',.7,z=27)
    A.line('operator_jacket_fold','M602 161 L599 260 M553 196 L621 191','#65788a',.6,z=28,alpha=.45)
    C.clip_materials(set(bpy.data.objects)-actor,A.p2(q),'control_operator_glass_aperture')
    # Surface-mounted work light and hazard strips below the glass.
    A.shape('control_task_light_mount',[(430,269),(495,259),(512,299),(445,309)],'#3b3b51','#4e5063',2,z=211)
    A.shape('control_task_lamp',[(444,281),(492,274),(501,292),(450,299)],'#f5f1df',None,z=212)
    for x,y,w in [(269,333,126),(569,302,148)]:
        A.shape('control_hazard_backing',[(x,y),(x+w,y-17),(x+w,y+20),(x,y+37)],'#313249',None,z=214)
        for j in range(8):
            xx=x+j*w/8;A.shape('control_hazard_yellow',[(xx,y+24-j*2),(xx+12,y+22-j*2),(xx+39,y-11-j*2),(xx+27,y-9-j*2)],'#c89b26',None,z=215)
    # Gauge face and calibrated labels are independent native text/geometry.
    A.shape('gauge_wall_bracket',[(395,346),(566,322),(578,474),(395,487)],'#30334e','#242940',2,z=216)
    for r,col in [(77,'#946321'),(71,'#b18b39'),(65,'#5a4b44'),(61,'#bba369'),(57,'#d1be82')]:A.ellipse('native_gauge_concentric',480,390,r,r*.97,col,'#584e46',.7,z=218+(77-r)*.02)
    A.ring('gauge_inner_fine_circle',480,390,51,50,'#6b6048',.6,z=220)
    for j in range(42):
        ang=math.radians(-218+j*6.9);r=50;rr=44 if j%5==0 else 47
        A.line('gauge_calibration_tick',[(480+r*math.cos(ang),390+r*.97*math.sin(ang)),(480+rr*math.cos(ang),390+rr*.97*math.sin(ang))],'#60563f',.6 if j%5 else .9,z=221)
    for s,x,y in [('1',447,354),('5',461,350),('9',476,346),('46',513,389),('100',504,411)]:C.text('gauge_readable_mark',s,x*2,y*2,20 if len(s)==1 else 18,'#5b523a',z=222)
    needle=set(bpy.data.objects)
    A.shape('gauge_needle',[(477,393),(448,423),(455,414),(484,385)],'#2e3440',None,z=224)
    A.line('gauge_counterweight',[(480,390),(489,380)],'#494a43',1.6,z=224)
    gg=A.group('gauge_pointer_motion',set(bpy.data.objects)-needle,(480,390));A.pose(gg,[(first,480,390,1,0),(last,480,390,1,-44)])
    A.ellipse('gauge_hub',480,390,4.5,4.5,'#82764d','#4c4f43',.6,z=225)
    # Exterior pipes and slack cables anchor the control station to the chamber.
    for x in [733,746,758,770]:A.line('control_vertical_pipe',[(x,-100),(x+14,700)],'#282e49',5,z=218)
    A.line('control_bundle_specular',[(738,-100),(750,700)],'#65637a',1,z=219)
    A.line('left_wall_conduit','M59 -50 L50 345 Q50 394 65 402','#252a45',6,z=217)
    A.line('left_loose_cable','M-50 206 Q61 317 239 192','#27283f',7,z=219)
    A.line('right_loose_cable','M714 119 Q820 196 1020 64','#27283f',7,z=219)
    for x,y in [(745,295),(754,522)]:A.shape('pipe_bundle_clamp',[(x-20,y),(x+38,y-3),(x+38,y+8),(x-20,y+11)],'#35364e','#23283d',1,z=220)
    world=A.group('control_camera_roll_push',set(bpy.data.objects)-start,(480,270));A.pose(world,[(first,480,270,1,0),(3075,474,275,1.01,1),(last,470,298,1.22,2.3)])
    return world
