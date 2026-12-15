"""Native authored rest, window, flashlight and room views F4711..4885.

All paths are semantic hand-authored geometry. No source image/video, texture,
trace, external font, or reference file is loaded by the renderer.
"""
import importlib.util,math,random
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
H=module('rest_frozen_training_art',ROOT/'chamber_training_3719_r01/art.py')
A=H.A;D=A.D;C=A.C;B=A.B;N=A.N
shape=A.shape;line=A.line;ellipse=A.ellipse;ring=A.ring;morph=A.morph;group=A.group;pose=A.pose;visible=A.visible
INK='#19182b';SKIN='#dedee8';SHADE='#a9a4bc';CLOTH='#9094a1'

def text(name,body,x,y,height,col,z=20,bold=False):
    before=set(bpy.data.objects);D.text_obj(name,body,x*2,y*2,height*2,col,z,bold)
    return next(iter(set(bpy.data.objects)-before))

def opacity(obs,keys,name='rest_opacity'):return H.opacity(obs,keys,name)

def pigment(ob,base,amount=.11,scale=(.018,.075,.02)):
    """Native low-contrast irregular pigment, without repeating image inputs."""
    ma=ob.data.materials[0].copy();ob.data.materials[0]=ma;n=ma.node_tree.nodes;l=ma.node_tree.links
    em=next(q for q in n if q.type=='EMISSION');tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=scale;l.new(tc.outputs['Object'],v.inputs[0])
    no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=3;no.inputs['Roughness'].default_value=.65;l.new(v.outputs[0],no.inputs[0])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(1-amount,1-amount,1-amount,1);ramp.color_ramp.elements[1].color=(1+amount,1+amount,1+amount,1);l.new(no.outputs['Fac'],ramp.inputs[0])
    mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[1].default_value=(*D.rgb(base),1);l.new(ramp.outputs[0],mul.inputs[2]);l.new(mul.outputs[0],em.inputs['Color']);return ma

def light_pool(name,x,y,rx,ry,keys,col='#ffe8a5',alpha=.65,z=5):
    ob=A.glow(name,x,y,rx,col,alpha,1,z)
    cx,cy=D.xyz((x*2,y*2),0)[:2]
    for v in ob.data.vertices:v.co.x-=cx;v.co.y-=cy
    ob.location.x=cx;ob.location.y=cy;ob.scale.y=ry/rx
    opacity([ob],keys,name+'_intensity');return ob

def round_head(first,last,eye_keys=None,name='rest_child_head',warm=False):
    """Reusable 100-radius face with a separate curl, eyelids and curved smile."""
    start=set(bpy.data.objects);D.Z=30
    head=ellipse(name+'_disc',0,0,100,100,SKIN,INK,3.3,z=30)
    H.disk_material(head,[(0,'#f2f4f7'),(.44,'#e4e5ee'),(.74,'#d4d2e2'),(1.10,'#a39bb9')])
    shade=shape(name+'_lower_crescent','M-96 -20 Q-94 45 -39 72 Q32 105 80 49 Q96 24 98 -7 Q103 61 51 87 Q-9 120 -67 73 Q-98 46 -96 -20 Z','#aaa4bf',None,z=30.1)
    C.clip_materials([shade],A.p2(D.ellipse(0,0,98.5,98.5,0,100)),name+'_shade_aperture')
    line(name+'_cool_upper_rim','M-96 -17 Q-90 -77 -30 -96','#ddf7fc',1.5,z=30.2,alpha=.65)
    curlstart=set(bpy.data.objects)
    line(name+'_curl','M-4 -99 Q-16 -119 2 -129 Q21 -138 27 -120 Q29 -106 16 -107 Q7 -108 11 -118',INK,4.5,z=31)
    curl=group(name+'_curl_orientation',set(bpy.data.objects)-curlstart,(0,0));pose(curl,[(first,0,0,1,0),(last,0,0,1,0)])
    featurestart=set(bpy.data.objects)
    eye_keys=eye_keys or {first:1,last:1}
    for side,x in [('left',-34),('right',34)]:
        line(name+'_'+side+'_brow',[(x-14,-37),(x-4,-39),(x+8,-39),(x+15,-38)],INK,4.0,z=32)
        poses={}
        for f,v in eye_keys.items():
            q=[]
            for i in range(80):
                t=math.tau*i/80;xx=9.5*math.cos(t);yy=-11+2.0*(1-(xx/9.5)**2)+(12.3*v+1.15)*math.sin(t);q.append((x+xx,yy))
            poses[f]=q
        old=D.Z;D.Z=32.1;morph(name+'_'+side+'_eye',poses,INK,None,0,80);D.Z=old
        gl=ellipse(name+'_'+side+'_eye_glint',x+2.8,-15.5,3.1,3.1,'#f8f8fa',None,z=32.3)
        opacity([gl],[(f,max(0,min(1,(v-.3)/.5))) for f,v in eye_keys.items()],name+'_glint')
    line(name+'_smile','M-19 31 Q-1 49 20 29',INK,3.5,z=32.4)
    features=group(name+'_facial_features',set(bpy.data.objects)-featurestart,(0,0));pose(features,[(first,0,0,1,0),(last,0,0,1,0)])
    root=group(name,set(bpy.data.objects)-start,(0,0));pose(root,[(first,0,0,1,0),(last,0,0,1,0)])
    return {'root':root,'features':features,'curl':curl,'objects':set(bpy.data.objects)-start,'disc':head}

def pose_head(head,keys,feature_offset=(0,0),feature_scale=1):
    """Head lighting stays in camera space while facial/curl orientation changes."""
    pose(head['root'],[(f,x,y,s,0) for f,x,y,s,a in keys])
    for f,x,y,s,a in keys:
        for label in ['features','curl']:
            ob=head[label];ob.rotation_euler.z=math.radians(a);ob.keyframe_insert('rotation_euler',frame=f)
            dx,dy=feature_offset if label=='features' else (0,0);ob.location.x=dx*2;ob.location.y=-dy*2;ob.keyframe_insert('location',frame=f)
            if label=='features':ob.scale=(feature_scale,feature_scale,1);ob.keyframe_insert('scale',frame=f)

def close_floor(first,last,warm=False):
    """Observed top-down pad and floor, authored for face inserts only."""
    start=set(bpy.data.objects)
    ob=shape('face_floor_base',[(-400,-300),(1400,-300),(1400,1000),(-400,1000)],'#393b59',None,z=-30);pigment(ob,'#393b59',.12,(.006,.012,.03))
    # Mat diagonal and separate padded orange ends, with cloth/cushion seams.
    mat=[(199,73),(508,-166),(1083,210),(658,545)]
    shape('pad_under_rim',[(x-12,y+22) for x,y in mat],'#a2743c','#242238',2,z=-24)
    shape('pad_steel_edge',mat,'#5c626f','#22273a',1.8,z=-23)
    inset=[(218,91),(509,-138),(1055,212),(652,518)];ob=shape('pad_canvas',inset,'#384955','#273447',1.5,z=-22);pigment(ob,'#384955',.17,(.008,.06,.03))
    for t in [.19,.38,.58,.78]:
        p0=D.qlerp(inset,0,t);p1=D.qlerp(inset,1,t);line('pad_stitch_section',[p0,p1],'#2b3948',1,z=-21.5)
    for p in ['M278 127 L514 -58','M408 238 L715 2','M538 349 L890 79','M680 390 L964 175']:
        line('pad_soft_fold',p,'#82939a',12,z=-21,alpha=.14)
    shape('orange_padded_end',[(201,73),(431,-103),(524,-39),(323,155)],'#97652d','#292337',1.4,z=-19)
    shape('orange_pad_side',[(201,73),(323,155),(324,175),(209,96)],'#a37642','#332438',1,z=-18.8)
    for x,y in [(70,110),(780,370),(879,260),(680,479)]:line('floor_scuff',[(x-10,y),(x+24,y-10)],'#76849a',.8,z=-17,alpha=.4)
    if warm:
        glow=light_pool('face_floor_warm_pool',380,240,780,570,[(first,1),(last,1)],'#fff2bb',.84,z=-15)
    return group('face_floor_native',set(bpy.data.objects)-start,(480,270))

def sound_person(first,last,gesture=True,name='sound_person'):
    """New young human face; finger-to-lip gesture is a separately keyed limb."""
    start=set(bpy.data.objects);D.Z=30
    # Torso, collar, shoulders and separate hanging right sleeve.
    shape(name+'_shirt','M409 373 L435 363 L477 363 L502 376 Q529 372 544 391 L553 474 L370 474 L376 398 Q383 378 409 373 Z','#97988f',INK,1.8,z=30)
    shape(name+'_shirt_right_shadow','M507 377 Q532 379 543 394 L553 474 L527 474 L518 408 Z','#696d74',None,z=30.1)
    shape(name+'_neck','M438 322 L475 322 L483 373 Q458 386 430 372 Z','#baa58c',INK,1.3,z=31)
    shape(name+'_neck_shade','M466 325 L475 325 L483 373 L466 378 L460 355 Z','#887f72',None,z=31.1)
    line(name+'_neck_tendons','M439 328 L444 369 M471 332 L469 373','#685d55',1.0,z=31.2)
    shape(name+'_collar','M427 358 L438 349 L437 372 Q457 379 481 369 L478 352 L488 364 L500 393 L483 382 Q455 391 426 381 L411 391 Z','#aca68f','#6d685e',.9,z=31.4)
    shape(name+'_face','M414 259 Q410 225 435 215 Q473 199 494 231 L499 266 L493 303 Q487 323 466 338 Q456 343 445 335 Q424 318 419 299 Z','#c8b69a',INK,1.7,z=33)
    shape(name+'_face_shade','M477 228 Q492 240 496 265 L493 302 Q485 323 466 338 L458 338 Q482 306 480 278 Z','#ac9e8b',None,z=33.1)
    for side,p in [('left','M416 274 Q406 266 410 285 Q411 298 420 300 Z'),('right','M494 270 Q504 265 500 287 Q499 299 491 300 Z')]:shape(name+'_'+side+'_ear',p,'#baab95','#504a47',.9,z=33.2)
    shape(name+'_hair_mass','M415 273 L412 245 Q409 220 430 213 L450 207 L476 211 Q500 219 501 244 L497 274 L490 283 L487 256 L477 246 L468 251 L458 243 L447 250 L437 245 L426 257 L419 283 Z','#35312c',INK,1.4,z=34)
    for j in range(16):
        x=418+j*4.8;top=213+abs(x-454)*.12
        line(name+'_short_hair_strand',[(x,top),(x-4,230),(x-2,246)],['#786d55','#655d4e','#9a886a'][j%3],.72,z=34.1,alpha=.75)
    line(name+'_left_brow','M425 261 Q439 251 449 261','#373329',2.6,z=35)
    line(name+'_right_brow','M469 260 Q482 253 490 264','#373329',2.6,z=35)
    for nm,cx,cy,w in [('left',438,274,12),('right',480,273,11)]:
        p=f'M{cx-w} {cy} Q{cx-3} {cy-11} {cx+w} {cy-2} Q{cx+9} {cy+8} {cx-w} {cy} Z';shape(name+'_'+nm+'_white',p,'#e3d9be',None,z=35.2)
        ir=ellipse(name+'_'+nm+'_iris',cx,cy-1,6.7,8,'#5e5947',None,z=35.3)
        pu=ellipse(name+'_'+nm+'_pupil',cx+.7,cy-.6,3.9,5.6,'#26262a',None,z=35.4)
        gl=ellipse(name+'_'+nm+'_glint',cx-1.8,cy-4,1.6,1.8,'#f6ebd1',None,z=35.5)
        C.clip_materials([ir,pu,gl],A.p2(A.points(p)),name+'_'+nm+'_eye_clip')
        line(name+'_'+nm+'_upper_lid',f'M{cx-w} {cy} Q{cx-3} {cy-11} {cx+w} {cy-2}',INK,1.5,z=35.7)
        line(name+'_'+nm+'_lower_lid',f'M{cx-w+3} {cy+3} Q{cx+3} {cy+7} {cx+w-1} {cy+1}','#776b5a',.7,z=35.7)
    line(name+'_nose','M457 281 L455 293 L459 297 M465 295 L467 292','#716453',.8,z=36)
    line(name+'_small_lips','M454 313 Q459 316 465 313','#78685b',.8,z=36)
    line(name+'_chin_light','M452 326 Q459 330 467 326','#e0cbb0',.7,z=36)
    stamp=text(name+'_SOUND','SOUND',416,431,24,'#48483f',31.8,True);stamp.scale.x=.76
    for xx in [426,445,467,485]:shape(name+'_stencil_bridge',[(xx,410),(xx+1.2,410),(xx+1.2,433),(xx,433)],'#96978d',None,z=32)
    line(name+'_shirt_seams','M413 390 L408 470 M508 391 L514 470 M454 385 L456 470','#64676b',.8,z=32.2)
    if gesture:
        poses={first:'M378 398 Q380 383 395 384 L408 393 L413 429 L414 475 L391 476 L384 438 Z',first+5:'M377 399 Q379 382 395 383 L408 397 L405 426 L432 365 L445 373 L419 448 Q410 464 398 457 L386 440 Z',first+9:'M376 398 Q378 381 394 382 L407 397 L402 428 L449 355 L465 365 L422 440 Q406 465 392 455 L382 437 Z',last:'M376 398 Q378 381 394 382 L407 397 L402 428 L449 355 L465 365 L422 440 Q406 465 392 455 L382 437 Z'}
        D.Z=38;morph(name+'_raised_forearm',poses,'#c5b397',INK,1.35,130)
        hand='M445 362 L452 342 L457 323 L457 312 Q457 304 461 304 Q466 305 464 315 L463 333 L468 324 Q472 322 474 327 L474 337 L478 330 Q482 329 484 334 L483 344 L488 340 Q493 341 491 349 L484 369 L468 376 L456 370 Z'
        before=set(bpy.data.objects);shape(name+'_shushing_hand',hand,'#c9b79b',INK,1.1,z=39)
        line(name+'_finger_joints','M462 333 L461 344 M474 337 L470 350 M483 344 L478 354 M457 359 L463 350','#786b58',.7,z=39.1)
        handroot=group(name+'_hand_rig',set(bpy.data.objects)-before,(466,347));pose(handroot,[(first,404,479,.9,-18),(first+5,438,373,.95,-7),(first+9,466,347,1,0),(last,466,347,1,0)])
    else:
        shape(name+'_hanging_arm','M377 398 L403 397 L411 475 L385 475 Z','#a5a493',INK,1,z=32)
    root=group(name,set(bpy.data.objects)-start,(460,340));pose(root,[(first,460,340,1,0),(last,460,340,1,0)])
    return {'root':root,'objects':set(bpy.data.objects)-start}

def sound_window(first,last,gesture=True):
    start=set(bpy.data.objects)
    shape('sound_view_background',[(-300,-200),(1300,-200),(1300,800),(-300,800)],'#393447',None,z=-40)
    outer=[(28,-14),(893,-14),(893,540),(28,540)];q=[(77,16),(841,16),(841,491),(77,491)];inside=[(130,17),(801,18),(801,466),(130,466)]
    shape('sound_wall_warm',q,'#8a6d48',None,z=-34)
    ob=shape('sound_room_wall',inside,'#8d704e',None,z=-33);pigment(ob,'#8d704e',.08,(.004,.01,.02))
    shape('sound_room_recess_left',[q[0],inside[0],inside[3],q[3]],'#62564d','#343344',1,z=-32)
    for i,(x,y,w,h,a) in enumerate([(335,126,68,90,4),(468,209,68,89,3),(594,197,66,89,-1),(696,175,66,90,0)]):
        ob=shape('sound_blank_wall_frame_'+str(i),[(x,y),(x+w,y+3),(x+w-4,y+h),(x-5,y+h-2)],'#927951','#3d3641',1.3,z=-31)
    sound=sound_person(first,last,gesture)
    C.clip_materials(sound['objects'],A.p2(inside),'sound_person_window_aperture')
    for p,alpha in [([(106,39),(108,87),(452,467),(488,467)],.36),([(108,96),(107,206),(357,467),(426,467)],.29),([(479,18),(538,18),(300,466),(203,466)],.08)]:shape('sound_glass_reflection',p,'#d7d8d5',None,z=46,alpha=alpha)
    for i in range(4):shape('sound_window_thick_frame',[outer[i],outer[(i+1)%4],q[(i+1)%4],q[i]],['#1d233b','#20243d','#292b43','#252940'][i],'#22233b',1.4,z=48)
    line('sound_inner_frame',q+[q[0]],'#24263e',1.3,z=49)
    root=group('sound_complete_window',set(bpy.data.objects)-start,(480,270));return {'root':root,'objects':set(bpy.data.objects)-start,'person':sound}

def glass_flare(first,last,keys,center=(286,284),z=130):
    start=set(bpy.data.objects);x,y=center
    for i,(r,al) in enumerate([(330,.13),(180,.18),(85,.27),(32,.7)]):A.glow('flashlight_radial_bloom',x,y,r,'#f8f9f0',al,2,z+i*.1)
    for i,(ang,w,a) in enumerate([(1.2,2.8,.55),(5.5,1.3,.34),(-10,1.5,.18)]):
        ob=light_pool('flashlight_soft_lens_streak',x,y,1200,w,[(first,1),(last,1)],'#fffef3',a,z+1+i*.1);ob.rotation_euler.z=math.radians(ang)
    # Broad veil is keyed with the visible lens burst, not a source image overlay.
    shape('native_lens_bloom_veil',[(-300,-300),(1300,-300),(1300,900),(-300,900)],'#f6f7f3',None,z=z+3,alpha=.58)
    obs=set(bpy.data.objects)-start;opacity(obs,keys,'keyed_native_lens_flare');return obs

