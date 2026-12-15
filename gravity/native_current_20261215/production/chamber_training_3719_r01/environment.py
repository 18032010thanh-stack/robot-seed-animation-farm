"""Native painted chamber, window, toy, gauge and camera-plane perspective.

No images or reference pixels are used. Pigment, wear and pools of illumination
are shader math attached to native geometry; fixtures and seams are geometry.
"""
import math,random
import bpy
H=None

def attach(art):
    global H,A,D,C
    H=art;A=H.A;D=H.D;C=H.C

def pigment(ob,lighting_keys,floor=False,left=False):
    ma=ob.data.materials[0].copy();ob.data.materials[0]=ma;ma.name='native_floor_pigment' if floor else 'native_blue_steel_pigment'
    nt=ma.node_tree;n=nt.nodes;l=nt.links;em=next(x for x in n if x.type=='EMISSION');tc=n.new('ShaderNodeTexCoord')
    vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(.012,.022,.04) if not floor else (.006,.014,.04);l.new(tc.outputs['Object'],vec.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2.4;noise.inputs['Roughness'].default_value=.62;l.new(vec.outputs[0],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    # A monotonic quantized pigment field creates paint islands. The earlier
    # alternating light/dark ramp formed conspicuous marble-like contour bands.
    colors=[(.20,'#272e48'),(.40,'#32384f'),(.49,'#414258'),(.55,'#515263'),(.62,'#676371'),(.74,'#7a6e78')]
    if left:colors=[(.20,'#222940'),(.40,'#2f334b'),(.49,'#3b3d52'),(.55,'#4c4b60'),(.62,'#605d6d'),(.74,'#756b78')]
    if floor:colors=[(.18,'#29354b'),(.38,'#3b465b'),(.52,'#4b5365'),(.66,'#596273'),(.82,'#687284')]
    for i,(pos,col) in enumerate(colors):
        e=ramp.color_ramp.elements[0] if i==0 else ramp.color_ramp.elements.new(pos);e.position=pos;e.color=(*D.rgb(col),1)
    ramp.color_ramp.interpolation='EASE' if floor else 'CONSTANT';l.new(noise.outputs['Fac'],ramp.inputs[0])
    # An anisotropic native pool warms the right wall and ground independently.
    sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=(-80,-420,0) if floor else (470,-170,0);l.new(tc.outputs['Object'],sub.inputs[0])
    sc=n.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(1/1200,1/400,0) if floor else (1/720,1/210,0);l.new(sub.outputs[0],sc.inputs[0])
    length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(sc.outputs[0],length.inputs[0])
    fall=n.new('ShaderNodeMath');fall.operation='SUBTRACT';fall.inputs[0].default_value=1.18;l.new(length.outputs['Value'],fall.inputs[1]);fall.use_clamp=True
    value=n.new('ShaderNodeValue');value.name='source_warm_pool_strength'
    for f,k in lighting_keys:value.outputs[0].default_value=k;value.outputs[0].keyframe_insert('default_value',frame=f)
    mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(fall.outputs[0],mul.inputs[0]);l.new(value.outputs[0],mul.inputs[1])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(mul.outputs[0],mix.inputs[0]);l.new(ramp.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(*D.rgb('#b09a8b' if floor else '#b49763'),1)
    l.new(mix.outputs[0],em.inputs['Color']);return ma

def hazard(q,name='hazard'):
    A.shape(name+'_back',q,'#171d35','#252039',.8,z=-41)
    for j in range(12):
        u0=j/12;u1=(j+.52)/12
        p=[D.qlerp(q,u0,1),D.qlerp(q,u1,1),D.qlerp(q,min(1,u1+.14),0),D.qlerp(q,min(1,u0+.14),0)]
        A.shape(name+'_stripe',p,'#b88923',None,z=-40.9)

def gauge(first,last,cx=525,cy=184,r=40,angle=-139,close=False):
    start=set(bpy.data.objects);s=r/40
    for rr,col in [(43,'#25263d'),(41,'#855516'),(39,'#ad7b22'),(36.5,'#b69241'),(34.5,'#51433a'),(33,'#c4af73')]:
        ob=A.ellipse('chamber_gauge_rim',cx,cy,rr*s,rr*s,col,'#58422c' if rr>33 else None,.45*s,z=-32+(43-rr)*.05)
        if rr==33:H.disk_material(ob,[(0,'#f0dfa0'),(.30,'#d9c17e'),(.67,'#c3a760'),(1.0,'#887340')])
    A.ring('gauge_inner_ring',cx,cy,31*s,31*s,'#71603e',.35*s,z=-29)
    for j in range(36):
        t=math.radians(-222+j*8.1);rr=28.8 if j%5==0 else 29.7
        A.line('gauge_tick',[(cx+31*s*math.cos(t),cy+31*s*math.sin(t)),(cx+rr*s*math.cos(t),cy+rr*s*math.sin(t))],'#5d4b2d',(.50 if j%5==0 else .25)*s,z=-28)
    labelscale=s*.86 if close else s
    for st,x,y,height in [('1',-17,17,6.0),('5',-17,-21,5.8),('9',-4,-25,5.8),('46',18,-3,6),('100',12,18,6)]:
        H.stencil('gauge_stencil_number',st,cx+x*labelscale,cy+y*labelscale,height*labelscale,'#55421e',-27,'#c3ac6a')
    ang=math.radians(angle);dx=math.cos(ang);dy=math.sin(ang);px=-dy;py=dx
    p=[(cx+dx*32*s,cy+dy*32*s),(cx+px*1.5*s,cy+py*1.5*s),(cx-dx*7*s-px*.8*s,cy-dy*7*s-py*.8*s),(cx-dx*7*s+px*.8*s,cy-dy*7*s+py*.8*s),(cx-px*1.5*s,cy-py*1.5*s)]
    A.shape('gauge_needle_at_5',p,'#192637','#151c2b',.12*s,z=-25)
    A.ellipse('gauge_counterweight',cx-dx*8*s,cy-dy*8*s,2.2*s,2.2*s,'#102839','#101728',.18*s,z=-24)
    ob=A.ellipse('gauge_round_gold_hub',cx,cy,4.4*s,4.4*s,'#a56a0c','#594322',.3*s,z=-23)
    H.disk_material(ob,[(0,'#c4972e'),(.4,'#b07a18'),(.8,'#8a5309'),(1.2,'#68451a')])
    A.ellipse('gauge_hub_glint',cx-.6*s,cy-.6*s,3.6*s,3.6*s,'#b17b16',None,z=-22.8)
    pts=[(cx+2.8*s*math.cos(math.radians(30+j*60)),cy+2.8*s*math.sin(math.radians(30+j*60))) for j in range(6)]
    A.line('gauge_hexagonal_monogram',pts+[pts[0]],'#49380c',.24*s,z=-22)
    for p in [[(-1.7,-.7),(-1.7,-1.9),(0,-.5),(1.5,-1.9),(1.5,-.7)],[(-1.7,.2),(1.7,.2)],[(-.8,-.2),(-.8,1.2)],[(.8,-.2),(.8,1.2)]]:
        A.line('gauge_emblem_stroke',[(cx+x*s,cy+y*s) for x,y in p],'#49380c',.25*s,z=-21.9)
    A.ring('gauge_emblem_lower_ring',cx,cy+1.6*s,.8*s,.5*s,'#49380c',.2*s,z=-21.9)
    root=H.group('native_gauge',set(bpy.data.objects)-start,(cx,cy));H.pose(root,[(first,cx,cy,1,0),(last,cx,cy,1,0)]);return root

def observation_window(first,last):
    start=set(bpy.data.objects)
    outer=[(410,34),(640,-6),(653,134),(405,157)];q=[(423,43),(629,10),(641,117),(418,141)]
    A.shape('observation_cast_shadow',[(x+8,y+10) for x,y in outer],'#1e2138',None,z=-50)
    A.gradient('blue_control_room',q,['#263d55','#5b819c'],-48)
    A.shape('control_recess_left',[q[0],(447,68),(447,136),q[3]],'#385571',None,z=-47)
    A.line('control_recess_seams',[(447,136),(447,68),(631,43)],'#2d4862',.9,z=-46)
    actor=set(bpy.data.objects)
    A.shape('unidentified_operator_torso','M563 69 Q574 54 594 57 L612 69 Q621 83 624 115 L560 128 L555 92 Z','#294357',None,z=-45)
    A.shape('unidentified_operator_head','M574 18 Q586 9 597 17 L602 29 L599 45 L593 58 L576 57 L568 47 L568 28 Z','#2f495b',None,z=-44.8)
    A.shape('unidentified_operator_arm','M568 66 L551 68 L534 56 L523 54 L522 62 L536 80 L559 88 L579 78 Z','#35556c',None,z=-44.7)
    A.shape('control_operator_visible_hand','M522 54 L513 50 L505 52 L510 57 L503 56 L503 60 L520 65 L532 62 Z','#b1aaa4','#51687c',.4,z=-44.6)
    A.shape('control_unidentified_white_rectangle',[(527,54),(542,52),(551,77),(533,80)],'#d9dfe1','#7d98aa',.9,z=-44.4)
    C.clip_materials(set(bpy.data.objects)-actor,A.p2(q),'operator_window_native_aperture')
    A.shape('glass_long_reflection',[(423,57),(424,72),(491,118),(505,116)],'#d4e7ed',None,z=-43,alpha=.64)
    A.shape('glass_thin_reflection',[(426,49),(427,53),(522,115),(530,114)],'#cadfe9',None,z=-42.8,alpha=.67)
    for i in range(4):
        j=(i+1)%4;A.shape('observation_frame_bevel',[outer[i],outer[j],q[j],q[i]],['#45455e','#3c415c','#4e4d63','#4a4962'][i],'#1f2238',1.2,z=-42)
    A.line('observation_frame_inner_glint',q+[q[0]],'#71859b',.8,z=-41.8)
    A.shape('task_lamp_mount',[(499,121),(533,115),(543,134),(506,141)],'#171f38','#252238',1,z=-39)
    A.shape('task_lamp_glowing_face',[(507,125),(531,121),(535,131),(510,135)],'#eff1eb',None,z=-38.9)
    hazard([(410,157),(478,146),(478,163),(409,175)],'left_warning')
    hazard([(573,136),(651,123),(652,142),(573,154)],'right_warning')
    return set(bpy.data.objects)-start

def wall_monitor(first,last):
    outer=[(-105,-57),(135,19),(90,199),(-135,129)];q=[(-92,-42),(120,28),(79,181),(-121,119)]
    A.shape('left_monitor_heavy_bezel',outer,'#15172e','#10152b',3,z=-45)
    start=set(bpy.data.objects);A.gradient('monitor_sky',q,['#7ac6eb','#3a96c3'],-44)
    A.shape('monitor_green_land',[(-141,95),(93,163),(78,182),(-140,139)],'#1bb238',None,z=-43.8)
    A.shape('monitor_cloud','M17 27 Q18 13 30 18 Q39 9 49 22 Q65 22 71 37 Q78 44 68 46 Q42 43 20 35 Z','#e8eeee',None,z=-43.7)
    smile=set(bpy.data.objects)
    A.ellipse('monitor_floating_yellow_face',55,104,12,14,'#d7a63b','#5c5435',.8,z=-43.6,rot=16)
    for xx in [51,59]:A.ellipse('monitor_face_eye',xx,101,2.6,3.5,'#f2eee2','#705f3d',.4,z=-43.5,rot=10);A.ellipse('monitor_face_pupil',xx+.5,100.5,1,1.6,'#2e3b47',None,z=-43.4)
    A.line('monitor_face_smile','M49 108 Q56 116 64 107','#6b5230',1,z=-43.3)
    face=H.group('monitor_face_bounce',set(bpy.data.objects)-smile,(55,104))
    keys=[(first,55,104,1,0),(first+15,43,91,1,-4),(first+30,63,120,1,3),(first+45,50,94,1,0),(last,58,112,1,2)];H.pose(face,keys)
    C.clip_materials(set(bpy.data.objects)-start,A.p2(q),'native_monitor_aperture')

def room(first,last,lighting_keys=None,toy=True):
    lighting_keys=lighting_keys or [(first,.65),(last,.65)];start=set(bpy.data.objects)
    A.shape('chamber_void',[(-1000,-1000),(2000,-1000),(2000,1200),(-1000,1200)],'#191d34',None,z=-120)
    walls=[([(-400,-400),(249,-180),(248,430),(-400,500)],True),([(249,-180),(921,-210),(960,433),(248,430)],False),([(921,-210),(1300,-380),(1300,500),(960,433)],True)]
    for q,left in walls:
        ob=A.shape('painted_chamber_wall',q,'#353a54',None,z=-110);pigment(ob,lighting_keys,False,left)
    front=walls[1][0]
    seams=[]
    for u in [0,.12,.25,.41,.58,.78,1]:seams.append([D.qlerp(front,u,0),D.qlerp(front,u,1)])
    for v in [.17,.37,.58,.79,1]:seams.append([D.qlerp(front,0,v),D.qlerp(front,1,v)])
    leftq=walls[0][0]
    for u in [.2,.45,.7,.88,1]:seams.append([D.qlerp(leftq,u,0),D.qlerp(leftq,u,1)])
    for v in [.19,.4,.61,.82,1]:seams.append([D.qlerp(leftq,0,v),D.qlerp(leftq,1,v)])
    rng=random.Random(371938)
    for p in seams:
        A.line('steel_weld_dark',p,'#1d263f',1.2,z=-107);A.line('steel_weld_glint',[(x+1.2,y+1.1) for x,y in p],'#86808a',.45,z=-106,alpha=.6)
        a,b=p;length=math.hypot(b[0]-a[0],b[1]-a[1]);steps=max(1,int(length/22))
        for j in range(steps+1):
            t=j/steps;x=a[0]*(1-t)+b[0]*t;y=a[1]*(1-t)+b[1]*t
            if not -100<x<1080 or not -100<y<540:continue
            nx=(b[1]-a[1])/max(length,1);ny=-(b[0]-a[0])/max(length,1)
            for side in [-1,1]:
                xx=x+side*3.2*nx;yy=y+side*3.2*ny
                D.batch_poly(A.p2(D.ellipse(xx+.5,yy+.7,1.5,1.4,0,12)),'#24243c',-105)
                D.batch_poly(A.p2(D.ellipse(xx,yy,1.0,1.0,0,10)),'#a99a91',-104,.65)
    D.flush_batches()
    for i in range(210):
        x=rng.uniform(-70,1010);y=rng.uniform(-100,426);w=rng.uniform(1,5);h=rng.uniform(.7,3)
        p=[(x,y),(x+w*.7,y-h*.3),(x+w,y+h*.5),(x+w*.2,y+h),(x-w*.3,y+h*.4)]
        D.batch_poly(A.p2(p),rng.choice(['#76717c','#8a7f84','#a08e89','#55586b']),-103,alpha=.38)
    D.flush_batches()
    for x in [318,327,336]:
        A.line('wall_rust_drip',[(x,-80),(x+4,120),(x+2,260)],'#75606b',1.5,z=-102,alpha=.22)
    # Tall blue beam, low plinth and industrial routed pipes.
    for x,w in [(244,14),(325,7),(706,9),(915,9)]:
        A.shape('steel_vertical_structural_beam',[(x,-500),(x+w,-500),(x+w+6,429),(x+1,429)],'#2a2d47','#191f37',1,z=-95)
        A.line('structural_beam_edge',[(x+w-1,-400),(x+w+4,423)],'#56546b',.8,z=-94)
    A.shape('back_wall_base_plinth',[(248,411),(960,412),(962,438),(247,434)],'#302e45','#201e37',1,z=-93)
    A.line('plinth_top_lip',[(248,415),(960,416)],'#756478',1,z=-92)
    A.shape('left_base_plinth',[(-300,449),(248,411),(247,434),(-300,476)],'#272b43','#181d35',1,z=-93)
    for j in range(4):A.line('vertical_dark_pipe_bundle',[(656+j*8,-300),(674+j*8,408)],'#222139',4.2,z=-88)
    for j in [0,2]:A.line('pipe_bundle_edge_glint',[(657+j*8,-300),(675+j*8,407)],'#55516b',.7,z=-87)
    A.line('main_low_black_conduit','M253 379 L768 379 Q786 379 788 366','#20203b',4,z=-86)
    A.line('left_horizontal_pipes','M-100 294 L245 331 M-100 301 L244 337','#23364b',3,z=-86)
    A.line('left_thin_green_tube','M-100 300 L244 336','#3d5b59',1,z=-85)
    for x,col in [(789,'#80694b'),(804,'#857447'),(823,'#54705b')]:
        A.line('right_utility_pipe',[(x-20,-300),(x+13,429)],col,4.8,z=-84)
        A.line('utility_pipe_highlight',[(x-19,-300),(x+14,427)],'#8f886f',.7,z=-83)
    for x,y in [(789,96),(800,242),(807,338),(819,403)]:A.shape('pipe_metal_clamp',[(x-6,y),(x+18,y-1),(x+18,y+5),(x-6,y+6)],'#353147','#171d32',.5,z=-81)
    for x,y,r in [(177,322,11),(836,327,12)]:
        A.ring('utility_valve_wheel',x,y,r,r*.95,'#373043',2,z=-80)
        A.ring('valve_inner_ring',x,y,r-3,r-3,'#72656d',1,z=-79)
        A.line('valve_cross_spokes',[(x-r+2,y),(x+r-2,y)],'#4f4c60',1.5,z=-78)
        A.line('valve_cross_spokes',[(x,y-r+2),(x,y+r-2)],'#4f4c60',1.5,z=-78)
    for x,y in [(216,275),(768,278)]:
        A.ellipse('pipe_pressure_cap',x,y,8,8,'#988276','#25253e',1.6,z=-77)
        A.line('pressure_cap_slot',[(x-3,y-3),(x+3,y+3)],'#4e4661',2,z=-76)
    A.line('hanging_left_power_cable','M-190 -210 Q40 -30 139 30 Q228 124 281 97 Q352 88 397 51','#1d1e37',4,z=-75)
    A.line('hanging_upper_right_cable','M642 32 Q708 68 792 30 Q857 17 880 -89','#181c35',4,z=-75)
    for x,y,w,h in [(180,359,25,36),(367,275,43,49)]:
        A.shape('wall_dark_service_monitor',[(x,y),(x+w,y-2),(x+w,y+h),(x,y+h+1)],'#25263e','#555369',1.4,z=-73)
        A.shape('service_monitor_inset',[(x+4,y+4),(x+w-4,y+3),(x+w-4,y+h-4),(x+4,y+h-3)],'#242941',None,z=-72)
    wall_monitor(first,last)
    word=C.text('wall_manufacturer_word','Mikoff',100*2,218*2,21*2,'#726c81',z=-70,bold=True);word.rotation_euler.z=math.radians(-13)
    hazard([(88,240),(169,258),(168,267),(85,249)],'left_brand_warning')
    H.stencil('painted_wall_gravity_mark','G',453,329,28,'#9e7c14',-68,'#3e4660')
    A.shape('painted_wall_down_arrow',[(489,318),(502,318),(501,338),(508,338),(495,351),(484,338),(489,338)],'#ae8617',None,z=-67)
    A.shape('gauge_square_wall_mount',[(477,146),(565,135),(572,229),(479,235)],'#242a49','#1e243f',1.2,z=-52)
    observation_window(first,last);g=gauge(first,last)
    floor=A.shape('chamber_floor',[(-1000,510),(247,430),(959,437),(2000,550),(2000,1600),(-1000,1600)],'#4c5364',None,z=-20);pigment(floor,lighting_keys,True)
    for r in [60,115,187,283,370]:
        q=[]
        for j in range(110):
            t=math.tau*j/110;q.append((445+r*math.cos(t),471+r*.19*math.sin(t)))
        A.line('floor_concentric_mark',q+[q[0]],'#9f9ba6',1.2 if r<200 else .9,z=-18,alpha=.20)
    A.ellipse('floor_faded_inner_circle',445,468,86,17,'#aca083',None,z=-17,alpha=.18)
    rng=random.Random(5026)
    for j in range(12):
        x=rng.uniform(-100,1100);y=rng.uniform(445,720);A.line('floor_plate_joint',[(x,y),(x+rng.uniform(40,250),y+rng.uniform(-15,30))],'#92909b',.8,z=-16,alpha=.22)
    A.line('floor_principal_radial_line',[(445,471),(120,740)],'#a6a0a1',2,z=-15,alpha=.24)
    A.line('floor_principal_radial_line',[(445,471),(940,650)],'#a6a0a1',1.4,z=-15,alpha=.24)
    for j in range(34):
        x=445+rng.uniform(-34,34);y=468+rng.uniform(-9,9)
        A.line('floor_impact_scratch',[(x,y),(x+rng.uniform(-10,10),y+rng.uniform(-4,4))],'#2e2d44',.8,z=-14,alpha=.6)
    toyroot=None
    if toy:toyroot,_=H.sun_toy(first,last)
    root=H.group('native_training_room',set(bpy.data.objects)-start,(480,270))
    return {'root':root,'gauge':g,'floor':floor,'toy':toyroot,'landmarks':{'window_center':(530,75),'gauge_center':(525,184),'floor_rings_center':(445,471),'toy_center':(527,463)}}

def blue_background(first,last):
    A.gradient('blue_guard_panel_background',[(-300,-300),(1300,-300),(1300,1000),(-300,1000)],['#172b45','#496b81','#617785'],-110)
    for q in [[(-100,465),(464,-30)],[(-50,373),(650,575)],[(310,750),(1100,369)],[(-150,159),(102,-68)]]:
        A.line('guard_background_panel_join',q,'#29334b',1.4,z=-105)
    rng=random.Random(3811)
    for i in range(85):
        x=rng.uniform(-100,1100);y=rng.uniform(-50,620);A.ellipse('panel_faint_dust_speck',x,y,rng.uniform(.3,1.3),rng.uniform(.3,1.3),'#a4b0bf',None,z=-104,alpha=.14)
