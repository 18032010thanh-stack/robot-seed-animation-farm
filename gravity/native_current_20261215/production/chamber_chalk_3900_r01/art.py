"""Native floor-supported child and authored chalk diagrams, F3900–4199.

Only Blender geometry, shader math and native keyframes are used. Reference
frames are private review material and are never loaded by this module.
"""
import importlib.util,math,random,re
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('training_actor_helper',ROOT/'chamber_training_3719_r01/art.py');H=importlib.util.module_from_spec(sp);sp.loader.exec_module(H)
sp=importlib.util.spec_from_file_location('training_room_helper',ROOT/'chamber_training_3719_r01/environment.py');E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E);E.attach(H)
A=H.A;D=H.D;INK=H.INK

FLOOR={
 'plank':{
  'head':(250,372,1.23,35),
  'shirt':'M282 378 Q304 381 324 393 L350 412 L340 439 L307 421 L281 411 L272 394 Z',
  'shirt_shadow':'M281 397 L308 408 L342 433 L340 439 L307 421 L281 411 L272 394 Z',
  'pants':'M348 410 Q371 421 385 435 L428 453 L418 475 L377 454 L340 439 Z',
  'pants_shadow':'M351 427 L386 447 L422 466 L418 475 L377 454 L340 439 Z',
  'far_arm':'M331 425 L344 430 L336 456 L330 479 L321 488 L311 487 L316 478 L320 453 Z',
  'far_hand':'M319 479 L330 480 L329 489 L321 495 L311 492 L302 494 L298 491 L308 486 Z',
  'far_foot':'M428 450 L441 451 L446 457 L438 485 L430 492 L423 489 L426 472 L422 469 Z',
  'near_foot':'M414 447 L429 449 L425 466 L420 486 L414 490 L409 486 L410 468 Z',
  'near_sleeve':'M267 389 L280 386 L287 413 L272 417 Z',
  'near_arm':'M273 412 L286 411 L287 437 L286 459 L290 482 L280 489 L270 485 L275 474 L273 450 L270 433 Z',
  'near_hand':'M277 478 L290 482 L289 489 L278 494 L269 492 L264 494 L260 491 L264 487 L274 485 Z'
 },
 'prone':{
  'head':(239,463,1.25,34),
  'shirt':'M284 437 Q308 433 336 438 L353 442 L351 473 L321 479 L294 472 L278 453 Z',
  'shirt_shadow':'M288 454 Q315 466 350 464 L351 473 L321 479 L294 472 L278 453 Z',
  'pants':'M350 441 L384 443 L426 448 L424 475 L384 471 L351 473 Z',
  'pants_shadow':'M354 459 L388 463 L425 464 L424 475 L384 471 L351 473 Z',
  'far_arm':'M328 448 L337 443 L352 451 L375 471 L373 481 L352 488 L325 491 L315 485 L322 478 L349 475 L357 470 L336 461 Z',
  'far_hand':'M318 479 L328 482 L327 490 L315 497 L308 493 L301 496 L296 493 L304 487 Z',
  'far_foot':'M430 447 L443 450 L447 457 L438 485 L432 493 L423 491 L426 472 L425 464 Z',
  'near_foot':'M415 446 L431 450 L426 470 L421 490 L413 492 L409 486 L411 469 Z',
  'near_sleeve':'M266 449 Q273 443 279 451 L287 466 L277 475 L266 465 Z',
  'near_arm':'M277 465 L287 462 L291 473 L305 483 L301 491 L290 491 L283 480 L274 473 Z',
  'near_hand':'M291 483 L303 482 L308 488 L302 492 L288 495 L280 492 L278 489 L284 487 Z'
 },
 'all_fours':{
  'head':(230,330,1.26,34),
  'shirt':'M277 341 Q301 343 324 356 L349 374 L344 403 L313 394 L285 379 L271 361 Z',
  'shirt_shadow':'M277 359 L304 374 L345 395 L344 403 L313 394 L285 379 L271 361 Z',
  'pants':'M345 374 Q366 377 372 397 L369 428 L358 454 L354 477 L320 490 L291 492 L283 485 L291 460 L302 420 L313 392 Q327 378 345 374 Z',
  'pants_shadow':'M345 383 Q358 395 352 421 L339 452 L335 478 L300 487 L291 492 L283 485 L291 460 L302 420 L313 392 Q327 378 345 374 Z',
  'far_arm':'M298 378 L312 386 L305 415 L296 444 L291 479 L281 491 L272 490 L276 478 L278 443 L284 413 Z',
  'far_hand':'M279 478 L291 480 L291 490 L281 496 L269 493 L264 495 L259 491 L269 485 Z',
  'far_foot':'M355 452 L367 452 L387 458 L398 454 L409 460 L428 478 L425 485 L417 488 L402 478 L392 474 L370 475 L355 467 Z',
  'near_foot':'M329 469 L342 464 L348 468 L353 476 L370 482 L370 488 L360 493 L345 487 L332 486 L326 481 Z',
  'near_sleeve':'M223 354 Q231 348 243 354 L253 383 L232 389 Z',
  'near_arm':'M234 386 L251 382 L254 408 L261 438 L264 460 L272 480 L263 488 L250 486 L248 477 L247 456 L239 432 L236 410 Z',
  'near_hand':'M252 478 L267 480 L274 486 L270 492 L257 495 L246 493 L241 495 L238 491 L242 486 L251 484 Z'
 }
}


FLOOR['all_fours']['far_arm']='M269 372 L283 383 L278 415 L273 447 L282 480 L277 490 L265 490 L264 478 L258 443 L258 409 Z'
FLOOR['all_fours']['near_foot']='M329 469 Q336 463 341 465 Q347 468 349 476 L364 481 Q374 482 373 487 Q372 491 362 493 L345 487 Q333 488 328 483 Z'
FLOOR['all_fours']['far_foot']='M355 452 L367 452 Q376 454 385 460 L398 454 Q405 454 410 461 L424 475 Q431 481 426 485 Q423 490 417 486 L402 478 L392 474 L370 475 L355 467 Z'

# A later all-fours view lowers the head/shoulders while both hands and knees
# retain their floor contacts. It is not a rigid slide or a squat replacement.
FLOOR['all_fours_low']=dict(FLOOR['all_fours'])
FLOOR['all_fours_low']['head']=(230,349,1.26,34)
for key in ['shirt','shirt_shadow','near_sleeve','near_arm','far_arm']:
    pts=A.points(FLOOR['all_fours'][key]);q=[]
    for x,y in pts:
        t=max(0,min(1,(490-y)/145))
        q.append((x,y+19*t))
    FLOOR['all_fours_low'][key]=q

def floor_child(first,last,poses=None,placement=None,name='floor_child'):
    poses=poses or {first:'all_fours',last:'all_fours'};start=set(bpy.data.objects);D.Z=34
    A.ellipse(name+'_ground_contact_shadow',326,492,124,12,'#171b2e',None,z=33,alpha=.35)
    order=['far_foot','pants','pants_shadow','far_arm','far_hand','shirt','shirt_shadow','near_foot']
    for key in order:
        col='#84838e' if key=='pants' else '#676879' if key=='pants_shadow' else '#91939d' if key=='shirt' else '#747b8b' if key=='shirt_shadow' else '#d2d4df'
        A.morph(name+'_'+key,{f:FLOOR[p][key] for f,p in poses.items()},col,None if key.endswith('shadow') else INK,2.1,110)
    # The tiny shirt mark is partly occluded by the round head and sleeve.
    marker=set(bpy.data.objects);H.stencil(name+'_back_5G','5G',290,348,13,'#555c6b',D.Z+.2,'#91939d')
    mark=A.group(name+'_shirt_mark',set(bpy.data.objects)-marker,(303,354))
    pkeys=[]
    for f,p in poses.items():pkeys.append((f,305,397,.7,-24) if p=='plank' else (f,308,440,.75,-3) if p=='prone' else (f,303,370,.8,-22) if p=='all_fours_low' else (f,303,354,.8,-22))
    A.pose(mark,pkeys)
    head,obs=H.head(first,last,{first:'stand',last:'stand'},False)
    A.pose(head,[(f,*FLOOR[p]['head']) for f,p in poses.items()])
    D.Z=82
    for key in ['near_sleeve','near_arm','near_hand']:
        A.morph(name+'_'+key,{f:FLOOR[p][key] for f,p in poses.items()},'#8b91a0' if key=='near_sleeve' else '#d4d5df',INK,2.1,100)
    # Topological parts remain separate through push-up/prone motion. The two
    # palm contacts and feet have explicit geometry at the same ground height.
    crease={
      'plank':['M277 417 L280 443 L280 475','M324 455 L322 480','M350 419 L374 444 L407 459','M414 455 L426 458 M431 459 L440 460','M267 488 L281 489 M303 490 L320 490'],
      'prone':['M281 464 L288 479 L299 487','M331 452 L353 470 L328 483','M352 450 L381 454 L411 456','M416 454 L429 457 M432 458 L442 459','M283 490 L297 489 M306 491 L318 488'],
      'all_fours':['M242 393 L247 426 L256 478','M267 413 L272 478','M340 391 Q330 420 322 447 L314 475','M350 433 L343 451 M356 458 L366 463','M245 490 L260 489 M265 491 L280 489','M338 477 L351 483 M398 463 L415 478']
    }
    crease['all_fours_low']=crease['all_fours']
    for p in sorted(set(poses.values())):
        before=set(bpy.data.objects)
        for q in crease[p]:A.line(name+'_fold_or_contact',q,'#596477',1.1,z=84)
        for ob in set(bpy.data.objects)-before:
            for f,v in [(first-1,True)]+[(f,pp!=p) for f,pp in poses.items()]+[(last+1,True)]:ob.hide_render=v;ob.keyframe_insert('hide_render',frame=f)
    # Source warm edge light follows the actual contact limbs and shirt.
    warm_shirt={'plank':'M284 381 Q318 384 348 412','prone':'M292 439 Q319 435 350 442','all_fours':'M278 342 Q307 345 348 375','all_fours_low':'M278 361 Q307 361 348 389'}
    warm_arm={'plank':'M274 418 L278 449 L281 478','prone':'M279 467 L286 477 L299 485','all_fours':'M238 391 L244 430 L254 478','all_fours_low':'M238 404 L244 438 L254 479'}
    D.Z=45
    A.morph(name+'_shirt_warm_edge',{f:warm_shirt[p] for f,p in poses.items()},None,'#e6b86f',1.25,70,False)
    D.Z=85
    A.morph(name+'_forearm_warm_edge',{f:warm_arm[p] for f,p in poses.items()},None,'#e4ba7c',1.2,70,False)
    root=A.group(name+'_root',set(bpy.data.objects)-start,(300,490))
    A.pose(root,placement or [(first,300,490,1,0),(last,300,490,1,0)])
    return {'root':root,'objects':set(bpy.data.objects)-start,'head':head,'ground_contacts':{'near_hand':(250,490),'far_hand':(278,491),'knees':[(291,490),(329,486)]},'pivot':(300,490)}

def chalk_materials(objects,seed=1):
    cache={}
    for ob in objects:
        if ob.type not in ('MESH','CURVE'):continue
        for slot in ob.material_slots:
            old=slot.material
            if old is None:continue
            if old.name in cache:slot.material=cache[old.name];continue
            ma=old.copy();ma.name='native_chalk_grain_'+old.name;n=ma.node_tree.nodes;l=ma.node_tree.links
            out=next(x for x in n if x.type=='OUTPUT_MATERIAL');base=out.inputs['Surface'].links[0].from_socket
            tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(.8,.8,.8);l.new(tc.outputs['Object'],v.inputs[0])
            noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=1.7;noise.inputs['Roughness'].default_value=.72;l.new(v.outputs[0],noise.inputs[0])
            r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.27;r.color_ramp.elements[0].color=(.0,.0,.0,1);r.color_ramp.elements[1].position=.47;r.color_ramp.elements[1].color=(1,1,1,1);l.new(noise.outputs['Fac'],r.inputs[0])
            tr=n.new('ShaderNodeBsdfTransparent');m=n.new('ShaderNodeMixShader');l.new(r.outputs[0],m.inputs[0]);l.new(tr.outputs[0],m.inputs[1]);l.new(base,m.inputs[2]);l.new(m.outputs[0],out.inputs[0]);slot.material=ma;cache[old.name]=ma

def stroke(name,p,begin=None,end=None,width=1.15,z=18,seed=0,alpha=1):
    if isinstance(p,str) and len(re.findall('[Mm]',p))>1:return [stroke(name,q,begin,end,width,z,seed+i,alpha) for i,q in enumerate(re.findall('[Mm][^Mm]*',p))]
    closed=isinstance(p,str) and p.strip().upper().endswith('Z');p=A.points(p)
    if closed:p=p+[p[0]]
    length=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(p,p[1:]));q=D.resample(p,max(4,int(length/2)),False);rng=random.Random(seed)
    q=[(x+rng.uniform(-.24,.24),y+rng.uniform(-.24,.24)) for x,y in q]
    ob=A.line(name,q,'#e8e3ce',width,z=z,alpha=alpha)
    if begin is not None:
        for f,v in [(begin-1,0),(begin,0),(end or begin+5,1)]:ob.data.bevel_factor_end=v;ob.data.keyframe_insert('bevel_factor_end',frame=f)
    return ob

def particle_cloud(name,paths,first,settled,last,seed=1,count=620,spread=34,z=19):
    rng=random.Random(seed);allp=[]
    for p in paths:allp+=D.resample(A.points(p),max(8,int(len(A.points(p))*1.3)),False)
    vertices=[];targets=[];faces=[]
    for i in range(count):
        x,y=allp[rng.randrange(len(allp))];xx=x+rng.gauss(0,spread);yy=y+rng.gauss(0,spread*.7);rr=rng.uniform(.35,1.0);j=len(vertices)
        for dx,dy in [(-rr,-rr*.4),(rr,0),(-rr*.2,rr)]:
            vertices.append(D.xyz(((xx+dx)*2,(yy+dy)*2),z));targets.append(D.xyz(((x+dx+rng.uniform(-2.3,2.3))*2,(y+dy+rng.uniform(-2.3,2.3))*2),z))
        faces.append((j,j+1,j+2))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.materials.append(D.mat('#e7e2d2',.85))
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);ob.shape_key_add(name='scatter');target=ob.shape_key_add(name='gathered_to_strokes')
    for v,co in zip(target.data,targets):v.co=co
    for f,val in [(first,0),(settled,1),(last,1)]:target.value=val;target.keyframe_insert('value',frame=f)
    H.opacity([ob],[(first,0),(first+4,.75),(settled,.6),(last,0)],name+'_opacity')
    A.visible(ob,first,last);return ob

CHAIR={
 'chair_back':'M716 337 L737 166',
 'chair_seat':'M548 333 L718 343 L714 352 L550 344 Z',
 'front_leg':'M550 341 L536 463 M559 344 L561 465',
 'rear_leg':'M716 345 L720 473',
 'head':D.ellipse(706,200,32,33,0,84)+[(738,200)],
 'torso':'M704 234 Q690 269 689 295 L699 336',
 'seated_thigh':'M699 336 L558 333 L550 416',
 'bent_lower_leg':'M558 335 L559 458',
 'eye':'M687 201 Q681 200 681 207 Q682 214 687 212 Q694 208 687 201',
 'brow':'M685 188 Q696 182 706 187',
 'mouth':'M696 218 L703 217',
 'five':'M616 400 L598 400 L596 421 Q613 417 613 432 Q609 449 592 442',
 'g':'M670 405 Q648 392 643 417 Q638 441 658 443 Q673 442 674 427 L661 427'
}

def chair(first,last,reveal=True,fade_keys=None,arm_keys=None):
    start=set(bpy.data.objects)
    for i,(name,p) in enumerate(CHAIR.items()):
        begin=(3918+i//2) if name not in ['five','g'] else 3934+(name=='g')*3
        ob=stroke('chalk_chair_'+name,p,begin if reveal else None,begin+8,width=1.15,z=17,seed=401+i)
    D.Z=18
    arms=arm_keys or {first:'M703 239 L687 280 L657 329',3952:'M703 239 L687 280 L657 329',3962:'M703 239 L690 283 L665 270 L674 252',last:'M703 239 L690 283 L665 270 L674 252'}
    A.morph('chalk_seated_arm',arms,None,'#ebe6d5',1.15,100,False)
    # Morph defaults to a later layer; the entire diagram still remains behind
    # the child, with its own source-specific z interval.
    for ob in set(bpy.data.objects)-start:
        if ob.name.startswith('chalk_seated_arm'):ob.location.z=18
    chalk_materials(set(bpy.data.objects)-start,401)
    if fade_keys:H.opacity(set(bpy.data.objects)-start,fade_keys,'chair_dissolve')
    if reveal:particle_cloud('chair_gathering_chalk_particles',list(CHAIR.values())[:8],3911,3931,3943,91,720,35,18)
    root=A.group('chalk_chair_diagram',set(bpy.data.objects)-start,(480,270));A.pose(root,[(first,480,270,1,0),(last,480,270,1,0)])
    return {'root':root,'objects':set(bpy.data.objects)-start}

JET={
 'body':'M477 296 L652 279 Q669 235 702 227 Q733 222 766 253 L918 271 L756 309 L584 337 L475 347 Z',
 'tail':'M477 296 L464 243 L491 241 L515 285',
 'near_wing':'M658 303 L592 365 L567 366 L591 330',
 'far_wing':'M652 279 L597 238 L521 230',
 'tail_fin':'M507 325 L483 346 L536 327',
 'cockpit':'M661 276 Q670 238 704 228 Q741 223 769 256',
 'pilot_head':D.ellipse(698,253,14,15,0,50)+[(712,253)],
 'pilot_body':'M698 269 L695 300 M697 275 L716 282 L731 275',
 'window_line':'M769 256 L754 290 L918 271',
 'nine':'M666 135 Q653 134 654 148 Q654 164 667 162 Q681 159 675 140 Q663 127 655 140 M676 153 L666 173',
 'g':'M721 139 Q704 128 701 148 Q696 171 714 173 Q727 170 728 157 L716 157'
}

def jet(first,last,opacity_keys,position_keys=None):
    start=set(bpy.data.objects)
    for i,(name,p) in enumerate(JET.items()):stroke('chalk_jet_'+name,p,None,None,1.1,18,610+i)
    chalk_materials(set(bpy.data.objects)-start,612);H.opacity(set(bpy.data.objects)-start,opacity_keys,'jet_ink_dissolve')
    particle_cloud('jet_gathering_stipple',list(JET.values())[:7],4038,4057,4072,124,650,32,18.5)
    if last>4080:
        cloud=particle_cloud('jet_disappearing_stipple',list(JET.values()),4082,4084,4112,197,720,56,18.5)
        target=cloud.data.shape_keys.key_blocks['gathered_to_strokes']
        for f,val in [(4082,1),(4084,.9),(4112,0)]:target.value=val;target.keyframe_insert('value',frame=f)
    root=A.group('chalk_jet_diagram',set(bpy.data.objects)-start,(480,270));A.pose(root,position_keys or [(first,480,270,1,0),(last,480,270,1,0)])
    return {'root':root,'objects':set(bpy.data.objects)-start}

SLED={
 'body':'M507 356 L535 348 L694 348 L808 381 L758 426 L514 423 Z',
 'base_rail':'M517 420 L757 424 L803 382',
 'rear_seat':'M593 348 L580 274 L598 261',
 'rider_head':D.ellipse(710,302,29,18,0,72)+[(739,302)],
 'rider_torso':'M691 321 L653 341 L697 348',
 'rider_arm':'M696 323 L728 333 L753 346',
 'rider_leg':'M661 341 L742 369 L794 386',
 'rider_eye':'M699 298 L713 298',
 'rider_mouth':'M704 311 L718 310'
}

SLED_EARLY=dict(SLED)
SLED_EARLY.update({
 'rear_seat':'M662 348 L674 307 L683 290',
 'rider_head':D.ellipse(710,302,18,21,0,72)+[(728,302)],
 'rider_torso':'M710 324 L700 349 L694 369',
 'rider_arm':'M705 333 L691 347 L675 350',
 'rider_leg':'M694 369 L650 373 L640 418',
 'rider_eye':'M699 300 L706 301',
 'rider_mouth':'M699 312 L707 314'
})

def sled(first,last):
    start=set(bpy.data.objects)
    # Track and stop stay fixed while the rider changes from upright to the
    # foreshortened final pose. The source accelerates mainly afterF4170.
    for i,p in enumerate(['M-250 446 L974 462','M-250 454 L979 470','M824 335 L843 334 L861 451 L819 450 Z','M845 336 L945 492','M800 449 L803 482','M599 448 L596 462','M754 454 L758 468']):
        stroke('chalk_track_and_endstop',p,4114+i,4125+i,1.0,16,811+i)
    chalk_materials(set(bpy.data.objects)-start,811)
    main=None
    for ghost in [3,2,1,0]:
        before=set(bpy.data.objects);D.Z=18+.04*ghost
        for i,(name,p) in enumerate(SLED.items()):
            A.morph('chalk_sled_'+name,{first:SLED_EARLY[name],4178:SLED_EARLY[name],4199:p},None,'#e8e3ce',1.0 if ghost else 1.2,110,name=='body')
        obs=set(bpy.data.objects)-before;chalk_materials(obs,892)
        if ghost:H.opacity(obs,[(first,0),(4160,0),(4170,.12),(4185,.24),(last,.04)],'sled_native_motion_trail')
        else:H.opacity(obs,[(first,0),(4116,0),(4123,.95),(last,1)],'sled_visible')
        root=A.group('chalk_sled_motion_trail' if ghost else 'chalk_sled_main',obs,(480,270))
        lag=ghost*30
        keys=[(first,-43-lag,248,1,0),(4125,-43-lag,248,1,0),(4155,-53-lag,248,1,0),(4170,-10-lag,244,1,0),(4185,155-lag,238,1,0),(last,480-lag,270,1,0)]
        A.pose(root,keys)
        if ghost==0:main=root
    for i,p in enumerate(['M595 207 L610 198 L613 251','M653 211 L657 251','M715 203 L733 191 L741 249']):stroke('chalk_uncertain_upper_notation',p,4181+i,4194+i,.9,19,950+i,alpha=.6)
    particle_cloud('chalk_track_assembly_particles',['M-250 447 L980 463','M825 335 L842 335 L859 451'],4106,4127,4142,216,700,35,18)
    return {'objects':set(bpy.data.objects)-start,'main_sled':main,'track_height':(446,470)}

def gauge_pointer(gauge,keys,base_angle=-139):
    """Rotate only authored needle/counterweight in native gauge-local space."""
    pivot=bpy.data.objects.new('source_gauge_pointer_pivot',None);bpy.context.collection.objects.link(pivot);pivot.parent=gauge
    children=[o for o in gauge.children if o.name.startswith('gauge_needle_at_5') or o.name.startswith('gauge_counterweight')]
    for ob in children:ob.parent=pivot
    for frame,angle in keys:pivot.rotation_euler.z=-math.radians(angle-base_angle);pivot.keyframe_insert('rotation_euler',frame=frame)
    return pivot

def dim_dip(first,last):
    ob=A.shape('source_dark_dip_overlay',[(-500,-500),(1500,-500),(1500,1000),(-500,1000)],'#080917',None,z=300,alpha=1)
    H.opacity([ob],[(first,0),(4073,0),(4078,.88),(4079,.88),(4084,.53),(4088,.08),(4091,0),(max(last,4092),0)],'source_dip')
    return ob
