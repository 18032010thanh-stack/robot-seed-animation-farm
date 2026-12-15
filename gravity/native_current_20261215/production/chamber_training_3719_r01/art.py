"""Hand-authored native chamber training actors and details.

Coordinates are a 960 x 540 design plane. No images, raster fonts, source
frames, traced paths or external media are read by the production renderer.
The scoped drawing utilities are imported from the immutable window unit.
"""
import importlib.util, math, random
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('frozen_window_drawing',ROOT/'chamber_window_2820_r01/art.py')
A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
D=A.D;C=A.C;B=A.B;N=A.N
shape=A.shape;line=A.line;ellipse=A.ellipse;ring=A.ring;group=A.group;pose=A.pose;visible=A.visible;morph=A.morph
INK='#1b192e';SKIN='#d5d4df';CLOTH='#8f919c';FOLD='#686c7d'

def opacity(objects,keys,name='pose_dissolve'):
    """Native transparent shader keys preserve explicit overlapping poses."""
    copies={}
    for ob in objects:
        if ob.type not in ('CURVE','MESH','FONT'):continue
        for slot in ob.material_slots:
            old=slot.material
            if old is None:continue
            if old.name in copies:slot.material=copies[old.name];continue
            ma=old.copy();ma.name=name+'_'+old.name;n=ma.node_tree.nodes;l=ma.node_tree.links
            out=next(q for q in n if q.type=='OUTPUT_MATERIAL');original=out.inputs['Surface'].links[0].from_socket
            tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
            l.new(tr.outputs[0],mix.inputs[1]);l.new(original,mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
            for f,value in keys:mix.inputs[0].default_value=value;mix.inputs[0].keyframe_insert('default_value',frame=f)
            slot.material=ma;copies[old.name]=ma
    return copies

def disk_material(ob,colors):
    ma=ob.data.materials[0].copy();ob.data.materials[0]=ma;n=ma.node_tree.nodes;l=ma.node_tree.links
    em=next(q for q in n if q.type=='EMISSION');co=n.new('ShaderNodeTexCoord')
    dist=n.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.28,.78,0)
    l.new(co.outputs['Generated'],dist.inputs[0]);r=n.new('ShaderNodeValToRGB')
    r.color_ramp.elements.remove(r.color_ramp.elements[1])
    for i,(pos,col) in enumerate(colors):
        el=r.color_ramp.elements[0] if i==0 else r.color_ramp.elements.new(pos);el.position=pos;el.color=(*D.rgb(col),1)
    l.new(dist.outputs['Value'],r.inputs[0]);l.new(r.outputs[0],em.inputs['Color']);return ma

GLYPHS={
 '1':['M8 10 L18 0 L27 0 L27 40 L18 40 L18 11 L12 17 Z'],
 '5':['M3 0 L28 0 L28 8 L11 8 L11 17 L23 17 L29 23 L29 33 L22 40 L3 40 L3 32 L19 32 L21 30 L21 25 L19 23 L3 23 Z'],
 '4':['M17 0 L27 0 L27 23 L32 23 L32 31 L27 31 L27 40 L19 40 L19 31 L0 31 L0 23 Z','M9 23 L19 23 L19 9 Z'],
 '6':['M8 0 L29 0 L29 8 L12 8 L9 12 L9 17 L24 17 L30 23 L30 34 L24 40 L7 40 L1 34 L1 8 Z','M10 24 L10 32 L21 32 L21 24 Z'],
 '9':['M7 0 L23 0 L30 7 L30 32 L23 40 L2 40 L2 32 L20 32 L22 28 L22 23 L7 23 L1 17 L1 7 Z','M10 8 L10 16 L21 16 L21 8 Z'],
 '0':['M8 0 L23 0 L30 8 L30 32 L23 40 L8 40 L1 32 L1 8 Z','M10 8 L10 32 L21 32 L21 8 Z'],
 'G':['M8 0 L26 0 L32 7 L32 13 L23 13 L23 9 L12 9 L10 11 L10 29 L12 31 L23 31 L23 25 L18 25 L18 17 L32 17 L32 33 L25 40 L8 40 L1 33 L1 7 Z']
}

def stencil(name,text,x,y,height,col,z=30,cut='#bfa668',spacing=.12):
    start=set(bpy.data.objects);scale=height/40;cursor=x
    for ch in text:
        if ch==' ':cursor+=height*.32;continue
        for i,p in enumerate(GLYPHS.get(ch,GLYPHS['0'])):
            q=[(cursor+xx*scale,y+yy*scale) for xx,yy in A.points(p)]
            shape(name+'_'+ch,q,col if i==0 else cut,None,z=z+i*.015)
        # Deliberate stencil bridges remain native geometry.
        if ch in '059G':shape(name+'_bridge',[(cursor+14.6*scale,y),(cursor+16.5*scale,y),(cursor+16.5*scale,y+height),(cursor+14.6*scale,y+height)],cut,None,z=z+.04)
        cursor+=(32+spacing*40)*scale
    return set(bpy.data.objects)-start

def sun_toy(first,last,x=527,y=463,scale=1,angle=12):
    start=set(bpy.data.objects);D.Z=26
    q=[]
    for i in range(64):
        t=math.tau*i/64;r=25+9*(.5+.5*math.cos(8*t))**1.6
        q.append((r*math.cos(t),r*math.sin(t)))
    shape('sun_toy_stuffed_thickness',[(xx,yy+4) for xx,yy in q],'#99762b',INK,2)
    shape('sun_toy_fabric_face',q,'#dfb448',INK,2.1)
    shape('sun_toy_lower_soft_shade',[(xx,yy) for xx,yy in q[0:33]]+[(0,0)],'#ba8f30',None)
    ellipse('toy_face_round_seam',0,0,19,19,'#efc35a','#7a5629',1)
    for j in range(28):
        t=math.tau*j/28;line('toy_sewing',[(20.8*math.cos(t),20.8*math.sin(t)),(22.2*math.cos(t),22.2*math.sin(t))],'#7d5f2e',.55)
    for xx in [-7,7]:
        ellipse('toy_printed_eye_white',xx,-5,5,6,'#f3e7c9',INK,.7)
        ellipse('toy_printed_eye',xx+1,-5,2.6,3.6,'#23202d',None)
        ellipse('toy_eye_highlight',xx+.4,-6.5,.8,1,'#fff4dc',None)
    shape('toy_wide_smile','M-11 3 Q0 9 12 2 Q8 17 -2 17 Q-10 14 -11 3 Z','#26212b','#413131',.6)
    shape('toy_smile_teeth','M-9 5 Q0 9 10 4 L7 9 Q0 12 -7 9 Z','#eee4c9',None)
    line('toy_fold_detail','M-28 -9 L-21 -6 M20 11 L29 15 M-7 -23 L-8 -30','#87622b',.8)
    root=group('native_floor_sun_toy',set(bpy.data.objects)-start,(0,0));pose(root,[(first,x,y,scale,angle),(last,x,y,scale,angle)])
    for f in [first,last]:root.scale.y=scale*.37;root.keyframe_insert('scale',frame=f)
    return root,set(bpy.data.objects)-start

HEADS={'stand':(480,270),'hips':(480,270),'kneel':(480,315),'bend':(534,316)}
PIECES={
 'stand':{
  'pants':'M454 398 L506 398 L511 469 L491 471 L484 420 L477 472 L451 470 Z',
  'pants_shadow':'M455 401 L463 403 L461 467 L451 470 Z',
  'shirt':'M452 329 L466 322 L495 322 L510 331 L518 350 L508 367 L509 405 Q480 413 450 403 L452 364 L444 350 Z',
  'shirt_shadow':'M453 348 L458 359 L458 392 Q478 401 504 399 L509 405 Q480 413 450 403 L452 365 L444 350 Z',
  'left_arm':'M449 345 L456 348 L452 370 L449 388 L451 418 L447 432 L440 428 L439 404 L436 386 L440 369 Z',
  'right_arm':'M507 345 L517 342 L521 367 L523 387 L522 415 L518 431 L511 432 L510 422 L513 392 L509 371 Z',
  'left_sleeve':'M452 329 L459 333 L456 350 L442 350 L444 336 Z',
  'right_sleeve':'M499 326 L511 330 L520 348 L506 353 L503 341 Z',
  'left_hand':'M442 423 L450 425 L449 437 L453 442 L451 445 L447 442 L449 449 L446 451 L442 447 L439 440 L439 431 Z',
  'right_hand':'M512 425 L520 423 L521 434 L519 443 L514 449 L511 447 L514 440 L509 443 L507 440 L511 435 Z',
  'neck':'M468 313 L493 313 L496 326 Q481 333 466 325 Z',
  'left_foot':'M455 467 L474 469 L473 475 Q468 479 454 478 L450 475 Z',
  'right_foot':'M494 469 L509 466 L517 472 Q518 478 492 478 L490 475 Z'
 },
 'hips':{},
 'kneel':{
  'pants':'M455 432 L505 432 L509 453 L501 470 L482 475 L478 462 L470 475 L451 470 L450 452 Z',
  'pants_shadow':'M455 435 L466 439 L460 460 L469 472 L451 470 L450 452 Z',
  'shirt':'M452 372 L466 364 L495 364 L510 373 L517 392 L509 409 L508 435 Q479 442 451 434 L452 409 L444 391 Z',
  'shirt_shadow':'M453 389 L460 400 L458 425 Q479 435 507 429 L508 435 Q479 442 451 434 L452 410 L444 391 Z',
  'left_arm':'M448 388 L456 390 L454 411 L449 429 L449 452 L444 461 L437 458 L438 438 L435 418 L440 403 Z',
  'right_arm':'M507 387 L517 386 L522 407 L520 426 L519 454 L514 461 L508 458 L510 436 L512 415 Z',
  'left_sleeve':'M452 372 L460 375 L456 393 L441 391 L444 380 Z',
  'right_sleeve':'M498 368 L510 372 L518 391 L505 394 L503 380 Z',
  'left_hand':'M438 452 L449 454 L449 465 L447 473 L444 474 L443 464 L442 475 L438 474 L437 461 Z',
  'right_hand':'M509 453 L519 451 L520 464 L516 473 L513 474 L514 464 L511 473 L508 471 L507 462 Z',
  'neck':'M468 359 L492 358 L496 368 Q479 375 465 366 Z',
  'left_foot':'M459 461 L471 465 L477 470 L474 476 L464 476 L457 473 Z',
  'right_foot':'M483 470 L491 461 L500 463 L500 471 L491 477 L483 477 Z'
 },
 'bend':{
  'pants':'M456 403 L497 411 L498 437 L490 472 L468 471 L472 434 L467 427 L462 473 L440 470 L443 435 L441 414 Z',
  'pants_shadow':'M456 406 L464 420 L454 467 L440 470 L443 435 L441 414 Z',
  'shirt':'M467 358 L483 349 L512 351 L536 363 L525 381 L507 393 L494 414 L457 404 L450 382 L453 369 Z',
  'shirt_shadow':'M453 370 L466 376 L477 387 L462 397 L491 411 L494 414 L457 404 L450 382 Z',
  'left_arm':'M467 357 L457 365 L447 379 L450 391 L459 395 L465 388 L457 382 L465 373 L475 369 Z',
  'right_arm':'M526 362 L538 368 L534 391 L522 416 L510 441 L501 437 L508 416 L516 390 L517 374 Z',
  'left_sleeve':'M466 357 L478 359 L473 373 L458 373 L457 368 Z',
  'right_sleeve':'M523 356 L537 363 L540 372 L528 381 L516 374 Z',
  'left_hand':'M451 387 L460 389 L467 394 L465 399 L458 398 L452 397 Z',
  'right_hand':'M502 434 L512 438 L509 447 L503 456 L498 458 L496 454 L501 447 L495 451 L493 448 L499 440 Z',
  'neck':'M513 353 L521 343 L542 348 L538 364 Q526 369 513 361 Z',
  'left_foot':'M442 467 L463 469 L463 476 Q455 481 440 478 L438 475 Z',
  'right_foot':'M471 469 L490 468 L499 473 L500 478 L468 479 L466 476 Z'
 }
}
PIECES['hips']=dict(PIECES['stand'])
PIECES['hips'].update({
 'left_arm':'M448 342 L457 349 L449 372 L455 383 L465 392 L460 401 L445 391 L435 377 L437 359 Z',
 'right_arm':'M507 343 L517 339 L526 359 L529 376 L518 391 L505 401 L500 393 L513 381 L515 374 Z',
 'left_hand':'M455 382 L465 387 L469 396 L467 401 L462 398 L458 398 L452 390 Z',
 'right_hand':'M514 382 L505 388 L501 396 L503 401 L509 398 L513 397 L519 390 Z'
})

def bend_adjust(key,points):
    out=[]
    for x,y in points:
        if key in ('pants','pants_shadow','left_foot','right_foot','pants_seams','toe_folds'):
            t=max(0,min(1,(y-403)/75));dx=15+10*t;dy=-12*(1-t)
        elif key in ('shirt','shirt_shadow','hem'):
            t=max(0,min(1,(y-360)/45));dx=15*t;dy=-12*t
        elif key in ('right_arm','right_hand','right_sleeve','finger_folds','arm_shade'):
            t=max(0,min(1,(y-363)/75));dx=8+14*t;dy=-12*t
        else:dx=dy=0
        out.append((x+dx,y+dy))
    return out

for component in list(PIECES['bend']):PIECES['bend'][component]=bend_adjust(component,A.points(PIECES['bend'][component]))

def head(first,last,poses,quarter=False):
    start=set(bpy.data.objects);D.Z=70
    ob=ellipse('child_bald_round_head',480,270,48,49,'#d6d6dd',INK,2.5)
    disk_material(ob,[(0,'#eee9e1'),(.35,'#dddde4'),(.72,'#bfc0d2'),(1.1,'#9499b5')])
    lower=shape('child_head_lower_shade',[(960-x,y) for x,y in A.points('M435 262 Q440 304 476 314 Q510 320 526 285 Q526 313 498 319 Q462 327 443 304 Q431 288 435 262 Z')],'#acabc1',None)
    C.clip_materials([lower],A.p2(D.ellipse(480,270,46.6,47.6,0,100)),'child_head_round_shade_aperture')
    line('child_head_warm_edge','M435 262 Q440 233 462 225 Q482 218 495 222','#f7d6a0',1.2,alpha=.85)
    line('child_single_curl','M491 221 Q488 206 496 203 Q507 200 510 209 Q511 218 502 219 Q495 218 498 211 Q500 209 503 213',INK,4)
    if quarter:
        line('child_edge_eye','M438 250 Q442 252 444 246 Q445 242 442 239','#36404e',1.6)
        line('child_small_cheek','M434 258 L435 262','#e8dec9',1.4)
    root=group('child_head_art',set(bpy.data.objects)-start,(480,270))
    pose(root,[(f,*HEADS[p],1,0) for f,p in poses.items()]);return root,set(bpy.data.objects)-start

def child(first,last,poses=None,placement=None,alpha_keys=None,quarter=False,name='child'):
    poses=poses or {first:'stand',last:'stand'};start=set(bpy.data.objects);D.Z=40
    ellipse(name+'_floor_contact_shadow',480,478,42,7,'#16192b',None,z=35,alpha=.28)
    # Far limbs, trouser silhouette, near limbs and cloth each have separate
    # native contours. Hands are positioned against thighs/knees, never floated.
    order=['pants','pants_shadow','left_foot','right_foot','left_arm','left_hand','shirt','shirt_shadow','right_arm','right_hand','left_sleeve','right_sleeve','neck']
    for key in order:
        col=('#797b87' if key=='pants' else '#656b7e' if key=='pants_shadow' else FOLD if key=='shirt_shadow' else CLOTH if key in ['shirt','left_sleeve','right_sleeve'] else SKIN)
        stroke=None if key.endswith('shadow') else INK
        morph(name+'_'+key,{f:PIECES[p][key] for f,p in poses.items()},col,stroke,1.8 if stroke else 0,100)
    # Source grey shirt carries a stencil, not a substituted school emblem.
    mark=set(bpy.data.objects)
    stencil('child_5G_shirt','5 G',455,344,23,'#515664',D.Z+.2,CLOTH)
    stamp=group('child_back_5G_stamp',set(bpy.data.objects)-mark,(480,356))
    stampkeys=[]
    for f,p in poses.items():
        stampkeys.append((f,480,397,.94,0) if p=='kneel' else (f,489,369,.46,44) if p=='bend' else (f,480,356,1,0))
    pose(stamp,stampkeys)
    # Cloth hems, bend folds and skin finger separations are authored for each view.
    for component in ['hem','pants_seams','arm_shade','finger_folds','toe_folds']:
        paths={
         'hem':{'stand':'M451 399 Q482 407 508 400','hips':'M451 399 Q482 407 508 400','kneel':'M452 430 Q481 437 508 431','bend':'M458 401 L491 411'},
         'pants_seams':{'stand':'M481 419 L477 469 M456 463 L474 466 M493 464 L510 461','hips':'M481 419 L477 469 M456 463 L474 466 M493 464 L510 461','kneel':'M480 438 L480 459 M454 449 Q466 449 470 459 M490 446 L503 452','bend':'M466 426 L460 442 L465 446 M447 462 L463 466 M471 465 L490 463'},
         'arm_shade':{'stand':'M445 354 L442 383 L445 407 M515 353 L518 385 L516 418','hips':'M446 354 L442 374 L454 386 M517 353 L522 374 L510 388','kneel':'M446 399 L441 420 L444 448 M516 396 L518 419 L514 448','bend':'M531 374 L525 398 L507 434'},
         'finger_folds':{'stand':'M442 435 L444 445 M445 434 L447 442 M516 433 L513 442','hips':'M460 391 L465 396 M509 391 L504 396','kneel':'M441 460 L441 471 M445 460 L445 470 M512 459 L511 470 M516 458 L515 469','bend':'M502 445 L498 453 M505 447 L501 455'},
         'toe_folds':{'stand':'M454 474 L456 476 M459 473 L461 476 M464 473 L466 475 M509 472 L511 475 M504 473 L506 476 M499 474 L501 476','hips':'M454 474 L456 476 M459 473 L461 476 M464 473 L466 475 M509 472 L511 475 M504 473 L506 476 M499 474 L501 476','kneel':'M461 470 L463 473 M465 469 L467 472 M491 470 L493 473 M495 467 L497 470','bend':'M442 474 L444 477 M447 473 L449 477 M452 474 L454 476 M491 474 L493 477 M486 475 L488 478'}
        }[component]
        # Split each disconnected stroke first; preserve semantic subpaths.
        if len(set(poses.values()))==1:line(name+'_'+component,paths[next(iter(poses.values()))],'#535d71' if component!='finger_folds' else '#74758b',.8)
        else:
            # Different disconnected crease layouts switch at pose midpoint;
            # broad anatomy remains continuously deformed native geometry.
            for p in sorted(set(poses.values())):
                before=set(bpy.data.objects)
                if p=='bend':
                    import re
                    for pp in re.findall('[Mm][^Mm]*',paths[p]):line(name+'_'+component,bend_adjust(component,A.points(pp)),'#606779',.8)
                else:line(name+'_'+component,paths[p],'#606779',.8)
                ks=[f for f,pp in poses.items() if pp==p];visible(set(bpy.data.objects)-before,min(ks),max(ks))
    h,ho=head(first,last,poses,quarter)
    obs=set(bpy.data.objects)-start;root=group(name+'_root',obs,(480,478))
    pose(root,placement or [(first,480,478,1,0),(last,480,478,1,0)])
    visible(obs,first,last)
    if alpha_keys:opacity(obs,alpha_keys,name+'_crossfade')
    return {'root':root,'objects':obs,'head':h,'feet_anchor':(480,478),'poses':poses}

def blue_hand(first,last):
    start=set(bpy.data.objects);D.Z=20
    # The crop does not establish identity. The sleeve and skin hand are authored
    # independently, with their common wrist enclosed by the cuff throughout.
    shape('anonymous_blue_torso','M864 -90 L1100 -70 L1100 700 L886 641 L851 507 L789 382 L771 276 L781 171 L810 80 Z','#111b34',INK,2)
    shape('torso_cool_plane','M864 -50 L885 43 L848 157 L823 271 L831 397 L886 535 L862 499 L806 395 L774 285 L782 179 L811 86 Z','#1b2d49',None)
    for p in ['M900 -20 L917 139 L933 296','M796 351 L849 304 L832 329','M840 435 L883 385 L865 419','M796 200 L828 174 L818 184']:
        line('blue_torso_folds',p,'#344b6c',3,alpha=.4)
    armstart=set(bpy.data.objects)
    shape('blue_extended_arm','M360 177 Q377 144 411 149 L501 143 Q534 137 568 146 L651 124 L721 96 L772 66 L824 52 L802 121 L784 215 L695 240 L576 282 L521 286 L412 265 L366 254 Z','#416989',INK,2.5)
    shape('extended_arm_upper_shadow','M552 147 L654 122 L721 97 L771 67 L819 54 L793 111 L765 135 L714 127 L644 156 L579 181 Z','#111e3c',None)
    shape('extended_arm_lower_light','M586 178 L639 167 L678 159 L712 176 L773 160 L784 214 L690 241 L575 280 L557 278 Z','#507797',None)
    shape('blue_cuff_upper_plane','M362 178 Q378 144 409 151 L503 143 Q536 141 563 152 L578 183 L559 177 L505 171 L426 175 Z','#6e9dbf',None)
    shape('blue_cuff_lower_plane','M366 236 Q389 268 424 260 L519 281 L558 277 L577 232 L570 273 L554 284 L515 284 L411 265 L367 253 Z','#77a7cb',None)
    line('cuff_curve_seam','M401 152 Q427 173 431 209 Q431 239 407 255','#263e5d',1.6)
    line('cuff_curve_highlight','M404 153 Q430 175 433 211 Q431 239 410 256','#afc7dd',.8)
    line('upper_sleeve_glint','M567 147 Q652 128 717 99 Q772 62 820 55','#80a5c7',1.4)
    line('sleeve_elbow_folds','M533 147 Q558 159 570 193 L578 211 M570 183 L591 209','#203d5b',1.5)
    shape('pale_cuff_oval_patch','M462 184 Q467 174 474 189 Q479 207 472 228 Q466 250 456 250 Q440 249 443 236 L447 223 Q443 213 449 202 L455 195 Z','#d6e3eb','#263954',1.5)
    line('cuff_patch_relief','M459 197 Q452 209 457 219 Q451 230 455 237','#a0b7c9',1.3)
    handstart=set(bpy.data.objects)
    # Fingers are separate closed native contours behind a continuous palm.
    # This preserves actual negative space without a self-crossing outline.
    for part,p in [
      ('index','M286 194 L256 199 L224 205 L192 215 L178 223 Q171 230 176 235 Q180 239 190 234 L215 228 L244 225 L268 220 L286 215 Z'),
      ('middle','M287 212 L254 220 L222 230 L183 240 Q170 240 170 249 Q170 259 182 257 L215 249 L245 246 L273 236 L290 230 Z'),
      ('ring','M286 232 L261 239 L227 254 L198 268 Q190 273 192 279 Q196 284 204 278 L232 264 L258 258 L286 246 Z'),
      ('pinky','M291 245 L273 249 L253 261 L235 278 Q229 283 233 288 Q239 292 245 284 L264 269 L287 258 L301 255 Z')]:
        shape('cropped_human_'+part+'_finger',p,'#e8b587',INK,1.6)
    shape('cropped_human_open_palm','M358 175 Q344 175 330 180 L312 179 Q299 179 288 187 L270 188 L253 197 Q246 204 252 210 L272 212 L286 217 L280 236 L282 250 Q298 261 316 255 L353 241 L365 247 Q353 238 356 228 L360 204 Z','#e8b587',None)
    line('human_wrist_top_and_bottom','M358 175 Q344 175 330 180 L312 179 Q299 179 288 187 L270 188 L253 197 M284 253 Q299 260 316 255 L353 241 L365 247',INK,1.7)
    shape('palm_warm_plane','M354 182 L353 226 L337 231 L314 234 L297 223 L278 220 L262 220 L247 225 L238 222 L259 211 L277 207 L298 213 L316 210 L334 203 Z','#eab88c',None)
    line('hand_palm_creases','M246 199 Q246 212 263 211 L289 211 L304 219 M272 222 L289 231 L300 251 M290 226 L315 231 L328 231 M285 237 L299 250','#a17f7b',.9)
    line('finger_knuckle_folds','M211 228 L220 226 M226 243 L236 239 M242 259 L250 252 M283 188 L292 187','#ba8c77',.7)
    hroot=group('blue_hand_wrist_rotation',set(bpy.data.objects)-handstart,(356,209))
    pose(hroot,[(first,356,209,1,0),(last,353,221,1,0)])
    limb=group('anonymous_arm_motion',set(bpy.data.objects)-armstart,(793,148))
    pose(limb,[(first,793,148,1,0),(last,786,154,1,9)])
    return group('blue_uniform_crop',set(bpy.data.objects)-start,(480,270))
