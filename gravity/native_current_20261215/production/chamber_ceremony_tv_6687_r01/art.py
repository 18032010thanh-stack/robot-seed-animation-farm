"""Authored native ceremony broadcast and chamber-to-TV approach F6687..6740."""
import importlib.util,math,random
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
R=module('ceremony_frozen_rest',ROOT/'chamber_rest_4711_r01/art.py')
V=module('ceremony_frozen_tv_art',ROOT/'chamber_tv_4886_r01/art.py')
P=module('ceremony_native_projection',Path(__file__).with_name('projection.py'))
A=R.A;D=R.D;C=R.C;H=R.H
shape=A.shape;line=A.line;ellipse=A.ellipse;ring=A.ring;pose=A.pose;visible=A.visible
INK='#353443'

def group(name,obs,pivot=(480,270)):
    root=A.group(name,obs,pivot);root.location=D.xyz((2*pivot[0],2*pivot[1]),0);return root

def mesh_polys(name,polys,color,z,alpha=1):
    vs=[];faces=[]
    for q in polys:
        k=len(vs);vs.extend(D.xyz((2*x,2*y),z) for x,y in q)
        faces.extend((k,k+i,k+i+1) for i in range(1,len(q)-1))
    me=bpy.data.meshes.new(name+'_mesh');me.from_pydata(vs,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(D.mat(color,alpha));return ob

def stroke_polys(segments,width):
    result=[]
    for (x,y),(xx,yy) in segments:
        d=max(1e-5,math.hypot(xx-x,yy-y));nx=(yy-y)/d*width/2;ny=-(xx-x)/d*width/2
        result.append([(x+nx,y+ny),(xx+nx,yy+ny),(xx-nx,yy-ny),(x-nx,y-ny)])
    return result

def paint(name,q,color,z,seed,n=250):
    ob=shape(name,q,color,None,z=z);R.pigment(ob,color,.14,(.014,.048,.03));rng=random.Random(seed);bins=[[],[],[]]
    # The near lower wall has five authored corners. Its native procedural
    # pigment already covers that face; four-corner patch mapping does not.
    if len(q)!=4:return ob
    for i in range(n):
        u=rng.random();v=rng.random();du=rng.uniform(.002,.025);dv=rng.uniform(.002,.012);pts=[]
        for j in range(6):
            t=j*math.tau/6;r=rng.uniform(.5,1);pts.append(D.qlerp(q,max(0,min(1,u+du*r*math.cos(t))),max(0,min(1,v+dv*r*math.sin(t)))))
        bins[i%3].append(pts)
    rgb=[int(color.lstrip('#')[i:i+2],16) for i in [0,2,4]]
    for i,polys in enumerate(bins):
        fac=[.62,.85,1.28][i];c='#'+''.join('%02x'%max(0,min(255,round(v*fac))) for v in rgb);mesh_polys(name+'_native_pigment_'+str(i),polys,c,z+.02+i*.004,.35)
    return ob

def buildings():
    shape('ceremony_sky',[(-40,-40),(1000,-40),(1000,550),(-40,550)],'#83c9f2',None,z=-45)
    for x,y,w in [(407,72,104),(777,47,116)]:shape('ceremony_small_white_cloud',[(x,y),(x+w*.22,y-17),(x+w*.55,y-24),(x+w*.84,y-19),(x+w,y-12),(x+w*.72,y-3)],'#f3faf7',None,z=-44)
    # Distinct front and rear facades retain their own roof height and windows.
    facades=[(-40,190,160,245,'#abc2da'),(88,164,197,260,'#bad0df'),(283,146,132,260,'#b0bfd5'),(490,123,188,280,'#9fb9d1'),(665,139,185,280,'#a3c4d7'),(810,103,194,300,'#b0c6db'),(-40,253,130,233,'#e7bb91'),(80,230,148,235,'#cedfe3'),(218,215,130,230,'#e9d27a'),(350,211,135,231,'#b7d3df'),(525,205,143,235,'#efd96c'),(657,185,154,251,'#e5ba8c'),(805,160,183,274,'#c5dfeb')]
    for i,(x,y,w,h,col) in enumerate(facades):
        z=-40+i*.5;shape('ceremony_building_'+str(i),[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],col,'#78879c',.75,z=z)
        shape('ceremony_roof_lip_'+str(i),[(x-4,y-4),(x+w+3,y-4),(x+w+3,y+5),(x-4,y+5)],col,'#78879c',.65,z=z+.03)
        cols=4 if w>150 else 3;rows=6 if i<6 else 4
        for r in range(rows):
            for c in range(cols):
                ww=w/(cols+1)*.51;hh=(h-12)/(rows+1)*.62;xx=x+w/(cols+1)*(c+1)-ww/2;yy=y+13+(h-21)/(rows+1)*r
                shape('ceremony_facade_window',[(xx,yy),(xx+ww,yy),(xx+ww,yy+hh),(xx,yy+hh)],'#a7bac4' if i<6 else col,'#78869a',.7,z=z+.08)
        line('ceremony_building_side',[(x+w-5,y+7),(x+w-5,y+h)],'#88949a',.7,z=z+.1)
    # Two drooping strings are populated with separate colored triangular flags.
    palette=['#eccd42','#83bb5c','#bc98dc','#8cc8e4','#eee9db']
    for row,(yy,depth) in enumerate([(137,30),(205,17)]):
        pts=[(i*32,yy+depth*math.sin(math.pi*i/30)) for i in range(31)];line('ceremony_bunting_cord',pts,'#5b687d',1.1,z=-20+row)
        for i in range(30):
            a=pts[i];b=pts[i+1];shape('ceremony_bunting_flag',[(a[0]+2,a[1]+1),(b[0]-3,b[1]+1),((a[0]+b[0])/2,(a[1]+b[1])/2+19)],palette[(i+row)%len(palette)],'#69798e',.65,z=-19.8+row)
    # Large solid sun backdrop and individual radial triangles.
    for i in range(19):
        t=i*math.tau/19;q=[]
        for a,rx,ry in [(t-.052,121,136),(t,160,176),(t+.052,121,136)]:q.append((430+math.cos(a)*rx,267+math.sin(a)*ry))
        shape('ceremony_sun_ray',q,'#f3df84','#77796a',.9,z=-16)
    ellipse('ceremony_large_sun',430,267,122,136,'#f5df75','#797966',1.5,z=-15)
    shape('ceremony_street_ground',[(-20,414),(980,414),(980,600),(-20,600)],'#b9b7ae',None,z=-12)
    shape('ceremony_platform_front',[(12,422),(953,450),(960,527),(12,495)],'#f2efdf','#8b94a0',1,z=15)
    shape('ceremony_platform_top',[(12,412),(953,441),(953,450),(12,422)],'#e9cc59','#8f8f7d',1,z=15.2)
    for i in range(24):
        x=27+i*39;yy=433+(x-12)*28/941;ellipse('ceremony_stage_round_decoration',x,yy,10.2,12.4,['#c4a7dc','#d4c461','#a4cddd'][i%3],'#8a8e9b',.9,z=15.4)

def ceremony_hero():
    root,obs=C.hero(6687,6740,False)
    remove=('native_golden_halo','broadcast_cape','broadcast_left_sleeve','broadcast_left_shadow','broadcast_sleeve_gold','broadcast_left_cuff','broadcast_left_hand','broadcast_right_sleeve','broadcast_right_shadow','broadcast_right_cuff','broadcast_right_hand')
    for ob in list(obs):
        if ob.name.startswith(remove):bpy.data.objects.remove(ob,do_unlink=True)
    C.pose(root,[(6687,854,370,.57,0),(6740,854,370,.57,0)])
    shape('ceremony_short_gold_cape','M445 214 Q459 214 464 236 L470 279 Q466 291 452 289 L445 252 Z','#c79a35',INK,1.1,z=1.8)
    line('ceremony_cape_fold','M455 230 L459 268 L467 283','#88672d',1,z=1.9)
    # Left hand rests on the hip; screen-right arm rises above the head.
    shape('ceremony_left_hip_sleeve','M404 213 Q396 213 391 229 L380 256 Q377 264 384 271 L405 286 L414 275 L393 257 L412 229 Z','#f0eee4',INK,1.3,z=25)
    shape('ceremony_left_sleeve_shade','M395 220 L388 244 L384 260 L405 279 L410 275 L392 258 L405 230 Z','#b6b2c4',None,z=25.1)
    line('ceremony_left_sleeve_gold','M400 218 L386 256 L408 280','#b99b46',1.2,z=25.2)
    shape('ceremony_left_hip_hand','M407 274 L415 274 L419 278 L418 285 L412 290 L407 285 L402 283 Z','#d3b387',INK,.85,z=26)
    line('ceremony_hip_knuckles','M408 279 L413 280 M410 284 L414 283','#8f765f',.55,z=26.1)
    shape('ceremony_raised_sleeve','M448 213 Q454 210 462 214 L481 202 L500 158 L512 164 L495 215 Q492 223 481 227 L456 234 L445 226 Z','#f5f0e2',INK,1.3,z=25)
    shape('ceremony_raised_sleeve_shade','M455 223 L482 216 L504 162 L511 165 L495 214 L484 225 L456 232 Z','#b2afc0',None,z=25.1)
    line('ceremony_raised_sleeve_gold','M450 215 L482 206 L503 159','#c4a04a',1.3,z=25.2)
    shape('ceremony_raised_gold_cuff',[(498,157),(511,162),(514,153),(501,149)],'#d4b059',INK,.85,z=25.3)
    shape('ceremony_raised_open_hand','M502 149 L504 138 L507 132 L511 118 Q513 114 514 118 L512 134 L516 128 L522 113 Q525 111 525 115 L519 133 L523 128 L529 116 Q532 114 531 118 L525 136 L532 127 Q535 126 534 129 L529 142 L522 151 L513 155 Z','#d4b28a',INK,.8,z=26)
    line('ceremony_raised_finger_folds','M510 137 L514 141 M517 139 L519 146 M514 149 L520 148','#93715c',.55,z=26.2)

def crowd_person(name,x,y,s,color,skin,hair,style):
    start=set(bpy.data.objects);z=49
    shape(name+'_trousers','M-22 92 L22 92 L25 140 L19 218 L4 218 L0 151 L-4 217 L-20 217 L-25 143 Z','#4b5257',INK,1.3,z=z)
    shape(name+'_trouser_shade','M4 110 L17 111 L18 218 L6 218 L0 150 Z','#343c49',None,z=z+.1)
    shape(name+'_shirt','M-13 17 L13 17 Q21 21 27 31 L29 63 L23 105 Q0 112 -25 104 L-30 65 L-29 32 Z',color,INK,1.3,z=z+1)
    shape(name+'_shirt_side','M16 24 L26 31 L29 63 L23 105 L12 107 L14 66 Z','#64705e' if color=='#5f8969' else '#8c8370',None,z=z+1.1,alpha=.5)
    shape(name+'_neck','M-8 8 L9 8 L9 24 Q0 27 -9 23 Z',skin,INK,.9,z=z+1.3)
    ellipse(name+'_back_head',0,-3,12,18,skin,INK,1.15,z=z+1.5)
    shape(name+'_hair','M-12 3 L-14 -5 Q-14 -21 -1 -22 Q13 -22 14 -8 L12 6 L8 4 L8 -1 L-9 -1 L-10 5 Z',hair,INK,.9,z=z+1.7)
    if style==5:
        shape(name+'_high_hair_tuft','M-7 -20 L-5 -30 L0 -28 L2 -35 L5 -29 L8 -28 L9 -19 Z',hair,INK,.8,z=z+1.8)
    variants={0:[(-1,(-43,-32)),(1,(30,-65))],1:[(-1,(-44,-41)),(1,(42,-52))],2:[(-1,(-40,73)),(1,(38,-74))],3:[(-1,(-31,91)),(1,(44,-33))],4:[(-1,(-65,-62)),(1,(64,-68))],5:[(-1,(-42,-42)),(1,(67,-68))]}
    for side,(wx,wy) in variants[style]:
        sx=side*24;sy=33;ex=(wx+sx)*.5;ey=(wy+sy)*.5+11;col=skin
        shape(name+'_raised_sleeve',[(sx-side*4,25),(sx+side*9,30),(ex+side*6,ey-2),(ex-side*4,ey+6)],color,INK,1,z=z+2)
        shape(name+'_forearm',[(ex-side*4,ey+5),(ex+side*6,ey-1),(wx+4,wy+4),(wx-4,wy+5)],col,INK,.9,z=z+2.1)
        if wy<0:
            shape(name+'_raised_hand',[(wx-4,wy+6),(wx-5,wy-2),(wx-3,wy-9),(wx-2,wy-20),(wx,wy-23),(wx+2,wy-20),(wx+1,wy-8),(wx+4,wy-14),(wx+6,wy-13),(wx+5,wy-5),(wx+7,wy-8),(wx+9,wy-5),(wx+7,wy+3),(wx+3,wy+8)],col,INK,.75,z=z+2.2)
            line(name+'_finger_fold',[(wx,wy-2),(wx+4,wy+1)],'#8b705e',.65,z=z+2.3)
        else:ellipse(name+'_relaxed_hand',wx,wy+7,4.8,9,col,INK,.7,z=z+2.2)
    line(name+'_cloth_folds','M-13 38 L-16 64 L-12 85 M5 43 L8 67 M-16 101 Q0 107 17 100','#4a5755',.8,z=z+2.5)
    root=group(name+'_native_actor',set(bpy.data.objects)-start,(0,0));pose(root,[(6687,x,y,s,0),(6740,x,y,s,0)])

def plate():
    start=set(bpy.data.objects);buildings();ceremony_hero()
    for i,(x,y,s,col,skin,hair) in enumerate([(65,326,.92,'#9e7fa8','#ad896b','#493b2b'),(200,374,.83,'#e7ddba','#c79d76','#282928'),(348,345,1.08,'#5f8969','#ceb38c','#b2b3a4'),(633,348,1.09,'#d7ad43','#b28a65','#796044'),(770,351,1.13,'#e3d6b6','#bd956f','#252625'),(906,348,1.15,'#8e9da2','#bd9873','#795c37')]):crowd_person('ceremony_spectator_'+str(i),x,y,s,col,skin,hair,i)
    V.panora(20,18,.77,90)
    obs=set(bpy.data.objects)-start;P.batch_project(obs,'CEREMONY_NATIVE_PROGRAM',300,True)
    start=set(bpy.data.objects);rng=random.Random(6687);colors=['#f2d644','#f3f8ec','#86ba6b','#a487c7','#88c4dd'];bins=[[] for _ in colors]
    for i in range(40):
        x=rng.uniform(25,930);y=rng.uniform(14,475);w=rng.uniform(2,5);h=rng.uniform(3,8);bins[i%5].append([(x,y),(x+w,y-1),(x+w-1,y+h),(x-1,y+h-1)])
    for i,pts in enumerate(bins):mesh_polys('ceremony_confetti_'+str(i),pts,colors[i],97,.8)
    P.batch_project(set(bpy.data.objects)-start,'CEREMONY_NATIVE_CONFETTI',300,True,.17)

def corridor():
    # Native room objects are projected with the observed TV-plane path.
    shape('ceremony_far_background',[(-100,-100),(1060,-100),(1060,640),(-100,640)],'#2c2d41',None,z=-150)
    start=set(bpy.data.objects)
    paint('ceremony_corridor_wall',[(-2000,-1300),(2100,-1300),(2100,2200),(-2000,2200)],'#3d3b4b',-130,6690,450)
    paint('ceremony_corridor_ceiling',[(-2000,-1300),(2100,-1300),(2100,-300),(-2000,-300)],'#292a40',-128,6691,90)
    line('ceremony_ceiling_wall_join',[(-2000,-300),(2100,-300)],'#181b32',3,z=-127)
    for x in [-600,400,1400]:
        line('ceremony_corridor_vertical_join',[(x,-300),(x,2100)],'#242438',3,z=-126)
        for y in [-180,620,1170]:ellipse('ceremony_wall_small_mount',x,y,7,12,'#494151',None,z=-125)
    for i in range(3):line('ceremony_ceiling_cross',[(i*760-1100,-1300),(i*760-200,-300)],'#20223a',3,z=-125)
    # Far doorway remains low-left during the crossing and leaves the field.
    shape('ceremony_far_lower_door',[(-1420,1150),(-890,1150),(-890,2350),(-1420,2350)],'#10203a','#171d31',12,z=-120)
    line('ceremony_far_door_reflection',[(-1310,1230),(-1020,1760)],'#77849a',8,z=-119,alpha=.5)
    P.batch_project(set(bpy.data.objects)-start,'CEREMONY_NATIVE_CORRIDOR',0,False)
    glow=R.light_pool('ceremony_native_screen_pool',480,270,330,365,[(6687,.08),(6693,.18),(6699,.42),(6740,.48)],'#b1a18f',.55,z=-105)
    # Native mount, dark bezel front and a distinct visible right thickness.
    start=set(bpy.data.objects)
    shape('ceremony_tv_upper_mount',[(430,-170),(555,-170),(555,0),(430,0)],'#353044','#27253b',2,z=200)
    shape('ceremony_tv_bezel_face',[(-24,-27),(991,-27),(991,578),(-24,578)],'#302b3d','#302b3d',1,z=210)
    shape('ceremony_tv_right_depth',[(991,-27),(1053,-10),(1053,584),(991,578)],'#3a3046','#302b3d',1,z=211)
    P.batch_project(set(bpy.data.objects)-start,'CEREMONY_NATIVE_TV_CASE',0,False)

def near_window():
    start=set(bpy.data.objects);outer=[(221,132),(610,-90),(649,490),(212,459)];inner=[(269,155),(574,-5),(583,424),(255,424)]
    paint('ceremony_near_left_blue_wall',[(-600,-600),(221,-200),(212,900),(-600,900)],'#0f2347',900,6692,470)
    paint('ceremony_near_right_blue_wall',[(610,-600),(1400,-600),(1400,900),(649,490)],'#152c55',900,6693,530)
    paint('ceremony_near_lower_blue_wall',[(-600,459),(212,459),(649,490),(1400,900),(-600,900)],'#193254',900,6694,200)
    paint('ceremony_near_upper_blue_wall',[(-600,-600),(1400,-600),(610,-90),(221,132)],'#122544',900,6695,250)
    for p in [[(670,-600),(721,900)],[(-600,408),(212,315)],[(650,202),(1400,-10)]]:line('ceremony_blue_wall_seam',p,'#091a36',3,z=901)
    # Partly cropped vault at the far left is native concentric geometry.
    ellipse('ceremony_left_vault_edge',-34,339,136,236,'#132b4b','#0b1730',5,z=902,rot=-2)
    q=[]
    for i in range(19):
        a=(-80+i*9)*math.pi/180;da=.045;q.append([( -34+132*math.cos(a-da),339+233*math.sin(a-da)),(-34+145*math.cos(a-da),339+245*math.sin(a-da)),(-34+145*math.cos(a+da),339+245*math.sin(a+da)),(-34+132*math.cos(a+da),339+233*math.sin(a+da))])
    mesh_polys('ceremony_left_vault_warning',q,'#a58c2f',902.1,.82)
    rng=random.Random(6698);strokes=[]
    for row in range(20):
        for col in range(6):
            x=103+col*19;y=395+row*10-col*2
            for k in range(4):strokes.append(((x+k*3,y),(x+k*3-1,y+6+rng.uniform(-1,1))))
            strokes.append(((x-2,y+5),(x+12,y)))
    mesh_polys('ceremony_near_wall_tallies',stroke_polys(strokes,.75),'#6e8ca9',902.2,.6)
    # Four bevel faces surround an open aperture; no background image plane.
    for i,col in enumerate(['#354e6b','#42617b','#3b5876','#28455f']):shape('ceremony_window_bevel_'+str(i),[outer[i],outer[(i+1)%4],inner[(i+1)%4],inner[i]],col,'#132a48',1.4,z=910)
    shape('ceremony_window_lower_lip',[(207,456),(649,489),(649,511),(207,475)],'#3f5a77','#102643',1.8,z=911)
    shape('ceremony_window_right_edge',[(610,-90),(628,-81),(665,485),(649,490)],'#243d5f','#142945',1.5,z=911.1)
    for x,y,r in [(231,180,5),(224,391,5),(608,365,9),(590,10,7)]:ellipse('ceremony_window_bolt',x,y,r,r*1.13,'#1c2848','#11243f',1.2,z=912)
    glass=[]
    for q in [[(333,184),(344,207),(486,424),(470,424)],[(332,224),(351,252),(453,424),(417,424)]]:glass.append(shape('ceremony_native_glass_reflection',q,'#afc6db',None,z=916,alpha=.44))
    C.clip_materials(glass,A.p2(inner),'ceremony_window_glass_aperture')
    # A hand-authored sun doodle lies on the right wall, mostly cropped.
    ring('ceremony_right_wall_sun_doodle',944,391,66,66,'#a9972d',3,z=913,alpha=.75)
    for i in range(10):
        a=i*math.tau/10;line('ceremony_right_doodle_ray',[(944+82*math.cos(a),391+82*math.sin(a)),(944+107*math.cos(a),391+107*math.sin(a))],'#a9972d',4,z=913,alpha=.75)
    obs=set(bpy.data.objects)-start;root=group('ceremony_near_recess_camera',obs,(482,270));pose(root,[(6687,482,270,1,0),(6689,482,270,1.025,0),(6691,482,270,1.27,0),(6692,482,270,2.25,0),(6693,482,270,5.8,0),(6694,482,270,9,0),(6740,482,270,9,0)]);visible(obs,6687,6693)

def build():
    corridor();plate();near_window()
