"""Native semantic chamber window and human facial anatomy.
All coordinates are hand-authored geometry in a960x540 design plane.
No image, video, raster texture, external font or reference file is loaded.
"""
import importlib.util,math,os,random,re
from pathlib import Path
import bpy
ROOT=Path(os.environ.get('GRAVITY_NATIVE_PRODUCTION_ROOT',str(Path(__file__).resolve().parents[1])))
sp=importlib.util.spec_from_file_location('frozen_chamber_drawing_core',ROOT/'opening_broadcast_1141_r01/art.py');C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
D=C.D;T=C.T;B=C.B;N=C.N
INK='#342d36';GOLD='#cda04b';WHITE='#e8e6d9';SHADE='#a6a0b2'

def points(p):return D.path(p) if isinstance(p,str) else p
def p2(p):return [(x*2,y*2) for x,y in points(p)]
def shape(name,p,fill,stroke=INK,w=1.5,z=None,alpha=1):return D.draw(name,p2(p),fill,stroke,w*2,z=z,alpha=alpha)
def line(name,p,col=INK,w=1,z=None,alpha=1,strength=1):
    if isinstance(p,str) and len(re.findall('[Mm]',p))>1:return [line(name,s,col,w,z,alpha,strength) for s in re.findall('[Mm][^Mm]*',p)]
    return D.line(name,p2(p),col,w*2,z=z,alpha=alpha,strength=strength)
def ellipse(name,x,y,rx,ry,fill,stroke=None,w=1,z=None,rot=0,alpha=1):return shape(name,D.ellipse(x,y,rx,ry,rot),fill,stroke,w,z,alpha)
def ring(name,x,y,rx,ry,col,w=1,z=None,alpha=1,strength=1):
    q=D.ellipse(x,y,rx,ry,0,100);return line(name,q+[q[0]],col,w,z,alpha,strength)
def morph(name,poses,fill,stroke=INK,w=1.5,n=100,closed=True):return N.morph(name,{f:p2(p) for f,p in poses.items()},fill,stroke,w*2,n,closed)
def group(name,objects,pivot=(480,270)):return B.parent_objects(name,objects,D.xyz((pivot[0]*2,pivot[1]*2),0)[:2])
def pose(ob,keys):return C.pose(ob,[(f,x*2,y*2,s,a) for f,x,y,s,a in keys])
def visible(obs,a,b):
    """Intersect whole-rig bounds with existing component visibility."""
    if not isinstance(obs,(list,set,tuple)):obs=[obs]
    for ob in obs:
        fc=next((x for x in ob.animation_data.action.fcurves if x.data_path=='hide_render'),None) if ob.animation_data and ob.animation_data.action else None
        if fc is None:
            if not ob.hide_render:C.visible(ob,a,b)
            continue
        old=sorted((int(round(k.co.x)),bool(k.co.y>=.5)) for k in fc.keyframe_points)
        def at(f):
            v=old[0][1]
            for k,x in old:
                if k>f:break
                v=x
            return v
        keys=sorted({a-1,a,b,b+1}|{f for f,v in old})
        states={f:True if f<a or f>b else at(f) for f in keys}
        for f,v in states.items():ob.hide_render=v;ob.keyframe_insert('hide_render',frame=f)

def gradient(name,q,colors,z=-40,axis='Y',low=-540,high=540):return T.gradient(name,p2(q),colors,axis,low,high,z)
def glow(name,x,y,r,col,alpha=.3,strength=1,z=10):
    ob=B.soft_glow(name,x*2,y*2,r*2,col,alpha,strength);ob.location.z=z;return ob

def material_color_key(ob,keys):
    ma=ob.data.materials[0].copy();ob.data.materials[0]=ma
    e=next(n for n in ma.node_tree.nodes if n.type=='EMISSION')
    for f,col in keys:e.inputs['Color'].default_value=(*D.rgb(col),1);e.inputs['Color'].keyframe_insert('default_value',frame=f)
    return ma

def halo(x,y,rx,ry,z=20):
    before=set(bpy.data.objects)
    glow('halo_local_warm_air',x,y,max(rx,ry)*1.58,'#ffd873',.30,1,z-2)
    for width,col,a,s in [(12,'#efbf4c',.045,1),(6,'#e6be57',.10,1),(2.4,'#f8d669',.5,1),(1.15,'#ffedaa',1,2)]:
        width*=3.1 if rx>300 else 1
        ring('human_hero_native_halo',x,y,rx,ry,col,width,z,a,s);z+=.025
    return set(bpy.data.objects)-before

# Face proportions are shared by the chamber and sunset views. The eye layers
# contain whites, clipped iris rings, pupils, highlights, upper/lower lids and brows.
def face(first,last,expressions=None,sunset=False,nod=False,gold=False):
    start=set(bpy.data.objects);D.Z=60
    expressions=expressions or {first:'neutral',last:'neutral'}
    skin='#f2b975' if sunset else '#cfb88f';dark='#8a6057' if sunset else '#8e7c70';hair='#c79a61' if sunset else '#b9b28c';hairdark='#503d3c' if sunset else '#777166';lip='#8e5149' if sunset else '#8e665b'
    shape('human_head_outline','M284 324 L276 144 Q270 23 284 -67 Q309 -161 409 -192 Q521 -224 647 -183 Q762 -149 817 -58 Q851 -4 850 137 L845 322 Q834 379 809 450 L784 556 Q759 634 688 680 Q578 719 449 691 Q361 660 324 577 Q307 531 303 466 L298 331 Z',skin,INK,4)
    shape('human_face_right_shadow','M665 97 L733 94 L820 208 L843 318 L806 462 L783 558 Q759 633 688 680 Q660 694 625 699 L634 550 L640 426 L646 319 L655 220 Z',dark,None)
    shape('human_left_temple_half_tone','M282 77 L311 87 L315 281 L287 260 Z','#9b8963' if sunset else '#a39474',None)
    shape('human_ear','M793 276 Q804 270 820 301 Q838 329 831 371 Q823 413 800 446 Q788 454 786 429 L783 306 Q783 282 793 276 Z',dark,INK,3)
    line('ear_inner_fold','M795 287 Q817 300 824 335 Q828 375 805 402', '#5f433f' if sunset else '#665a56',2)
    shape('hair_full_mass','M284 324 L276 143 Q270 23 284 -67 Q309 -161 409 -192 Q521 -224 647 -183 Q762 -149 817 -58 Q851 -4 850 137 L843 282 L815 258 L794 221 L755 169 L705 145 L673 113 L636 80 Q483 63 334 90 L300 165 L294 327 Z',hairdark,INK,3.4)
    shape('hair_blond_plane','M282 80 Q278 -35 317 -109 Q351 -166 438 -184 Q533 -203 627 -168 L648 -104 L637 -45 L652 -6 L630 33 L639 82 L624 123 L602 99 L576 83 L548 78 L507 79 L468 81 L421 86 L382 97 L350 111 L319 151 L302 177 L293 151 L286 170 Z',hair,None)
    # Irregular locks and long thin strands follow the crown, without raster texture.
    locks=[('M302 -59 Q301 21 320 88 L314 154 Q331 107 339 48 Q328 -20 327 -83 Z','#c39a63'),('M339 -120 Q350 -19 361 36 Q353 90 352 172 Q362 135 372 91 Q373 21 391 -29 L401 -67 L386 -82 Q372 -23 357 37 Z',hair),('M388 -173 Q412 -84 411 -23 L400 20 L397 79 Q417 44 439 -12 L450 -69 Q449 -133 438 -186 Z',hair),('M449 -183 Q474 -91 477 -21 Q480 28 470 71 L437 114 Q426 126 434 84 Q447 23 451 -23 Z',hair),('M508 -190 Q491 -90 505 -7 Q518 41 548 103 Q566 129 557 96 Q545 46 550 -10 L558 -105 Z',hair),('M574 -183 Q581 -77 577 -20 L598 60 L622 133 Q635 156 630 112 L625 48 L630 4 L613 -46 L614 -129 Z',hair)]
    for p,col in locks:shape('native_blond_hair_lock',p,col,'#6a624c' if not sunset else '#716044',1.6)
    for p in ['M310 -53 Q318 4 330 53','M344 -136 Q355 -63 355 -9','M374 -135 L385 -60','M417 -158 Q430 -91 432 -44','M471 -178 Q482 -99 478 -55','M523 -171 Q506 -100 515 -57','M571 -141 L580 -48','M660 -131 L651 -8','M723 -109 L707 58','M798 -9 L782 127']:
        line('human_hair_strand',p,'#e0be86' if sunset else '#d9d0a6',1.7,alpha=.55)
    if nod:
        crown0='M672 111 L637 33 L650 -10 L648 -100 Q760 -81 815 70 L843 276 L794 221 L755 169 Z'
        crown1='M284 85 Q275 -18 319 -101 Q390 -190 520 -184 Q722 -163 809 -4 L843 278 L795 222 L756 166 L664 147 L619 114 L584 86 Q489 65 406 25 L343 -8 Z'
        morph('nodding_crown_shadow',({first:crown0,last:crown0} if first==3020 else {first:crown0,first+8:crown0,last:crown1}),hairdark,None,0,150)
        gl=ellipse('crown_soft_highlight',430,-92,50,27,'#e0dec9',None,rot=-25);visible(gl,first+14,last)
    feat=set(bpy.data.objects)
    # Face shadow planes and nose bridge.
    shape('human_nose_side_plane','M494 181 L522 185 L524 223 L534 286 L539 329 L550 374 Q561 404 552 418 Q544 433 517 436 L469 435 L427 424 L449 412 Q472 410 478 386 L478 333 L488 300 Z',dark,None)
    line('human_nose_bridge','M450 216 Q458 259 452 285 L441 329 Q436 346 438 395','#705844' if sunset else '#776751',1.8)
    line('human_nose_tip','M408 387 Q404 407 421 420 Q434 426 449 416 Q464 408 478 416 Q502 425 523 408 Q544 393 529 369','#705044' if sunset else '#77604e',2.1)
    shape('nostril_left','M435 418 Q450 411 463 418 Q455 426 441 425 Z','#5e4039' if sunset else '#716050',None)
    shape('nostril_right','M483 422 Q505 420 521 411 Q514 429 490 429 Z','#60403c' if sunset else '#716050',None)
    line('nose_bottom_highlight','M465 428 Q493 436 514 430','#e6bd90' if sunset else '#ddc99f',1.7)
    line('human_cheek_contours','M313 334 Q325 391 344 421 M690 321 Q679 352 667 365',dark,1.6)
    line('human_smile_folds','M413 374 Q378 421 370 487 M552 391 Q585 438 589 487','#957154' if sunset else '#9a876a',1.3)
    line('human_philtrum','M462 438 L458 507 M483 442 L488 506','#b38965' if sunset else '#ab9673',1.2)
    # Eyeball whites are covered by native upper/lower skin lids as expression changes.
    shape('human_left_upper_lid_plane','M321 248 Q334 224 359 222 Q399 212 423 239 L443 263 L438 268 Q418 240 384 240 Q352 241 333 270 L326 263 Z','#b38970' if sunset else '#ad947a',None)
    shape('human_right_upper_lid_plane','M532 247 Q547 220 575 218 Q618 210 651 237 L675 261 L669 263 Q642 237 600 238 Q560 238 536 267 Z','#a57a68' if sunset else '#a18a73',None)
    eye_data=[('left',384,268,'M333 270 Q352 241 384 240 Q418 240 438 268 Q390 297 353 282 Z'),('right',602,265,'M536 267 Q559 239 600 238 Q641 237 669 263 Q628 292 573 282 Z')]
    def eye_paths(side,mode):
        if side=='left':
            up={'neutral':'M333 270 Q352 241 384 240 Q418 240 438 268','laugh':'M333 267 Q354 251 384 251 Q416 251 438 269','stern':'M333 263 Q368 260 399 263 Q422 266 438 275'}[mode]
            lo={'neutral':'M333 270 Q378 301 438 268','laugh':'M333 267 Q381 283 438 269','stern':'M333 263 Q380 292 438 275'}[mode]
            a,b=310,455
        else:
            up={'neutral':'M536 267 Q560 238 600 238 Q642 237 669 263','laugh':'M536 266 Q565 250 603 249 Q640 249 669 263','stern':'M536 274 Q562 263 600 261 Q641 260 669 261'}[mode]
            lo={'neutral':'M536 267 Q603 300 669 263','laugh':'M536 266 Q603 282 669 263','stern':'M536 274 Q603 291 669 261'}[mode]
            a,b=520,688
        u=points(up);l=points(lo)
        return u,l,[],[]
    for nm,cx,cy,wh in eye_data:
        shape('human_'+nm+'_eye_white',wh,'#efe4cd',None)
        eyes=set(bpy.data.objects)
        ellipse('human_'+nm+'_iris_outer',cx,cy,23 if nm=='left' else 27,27,'#315b65',None)
        iris=ellipse('human_'+nm+'_iris_colored',cx,cy,18 if nm=='left' else 21,23,'#5d8790',None)
        ellipse('human_'+nm+'_iris_lower_light',cx-4,cy+10,12,8,'#8ba7a7',None,alpha=.65)
        ellipse('human_'+nm+'_pupil',cx+3,cy+3,12.8,15,'#51445e',None)
        ellipse('human_'+nm+'_pupil_inner',cx+4,cy+4,8.7,10.5,'#433d58',None)
        ellipse('human_'+nm+'_eye_glint',cx+9,cy-12,7.3,7.3,'#fffbed',None)
        ellipse('human_'+nm+'_small_glint',cx-10,cy+8,4,5,'#babec3',None)
        irises=set(bpy.data.objects)-eyes;C.clip_materials(irises,p2(wh),'human_'+nm+'_iris_aperture')
        if gold:
            for ob in irises:
                if ob.type not in ('MESH','CURVE'):continue
                if 'iris_outer' in ob.name:material_color_key(ob,[(first,'#315b65'),(3150,'#315b65'),(3164,'#bca954'),(last,'#d9cd8b')])
                elif 'iris_colored' in ob.name:material_color_key(ob,[(first,'#5d8790'),(3150,'#5d8790'),(3160,'#dfdc96'),(3166,'#ffef9b'),(last,'#fff1ac')])
                elif 'iris_lower' in ob.name:material_color_key(ob,[(first,'#8ba7a7'),(3150,'#8ba7a7'),(3164,'#fff6d3'),(last,'#fff6d3')])
        neutral_u,neutral_l,_,_=eye_paths(nm,'neutral')
        ups={f:neutral_u+list(reversed(eye_paths(nm,e)[0])) for f,e in expressions.items()}
        los={f:neutral_l+list(reversed(eye_paths(nm,e)[1])) for f,e in expressions.items()}
        morph('human_'+nm+'_upper_lid_skin',ups,skin,None,0,80)
        morph('human_'+nm+'_lower_lid_skin',los,skin,None,0,80)
        morph('human_'+nm+'_upper_lash',{f:eye_paths(nm,e)[0] for f,e in expressions.items()},None,INK,3,80,False)
        morph('human_'+nm+'_lower_lid',{f:eye_paths(nm,e)[1] for f,e in expressions.items()},None,'#79594c' if sunset else '#75654f',1.3,80,False)
        upcrease='M329 248 Q347 223 383 224 Q417 223 443 251' if nm=='left' else 'M533 245 Q562 220 602 221 Q644 223 674 246'
        line('human_'+nm+'_eyelid_crease',upcrease,dark,2)
        lowcrease='M338 300 Q382 314 425 298' if nm=='left' else 'M546 295 Q600 310 659 293'
        line('human_'+nm+'_under_eye',lowcrease,'#a37e59' if sunset else '#a18c6c',1.2)
    browL={'neutral':'M322 222 Q337 198 359 189 Q385 180 414 196 Q437 209 438 220 Q435 231 417 224 L369 211 Q348 209 329 226 Q322 230 322 222 Z','laugh':'M322 218 Q348 191 379 193 Q414 193 438 217 L433 230 Q382 210 337 229 Z','stern':'M322 218 Q354 201 386 207 L438 226 L435 239 Q382 221 334 233 Z'}
    browR={'neutral':'M520 213 Q524 196 553 188 Q591 176 619 185 Q647 194 664 213 Q667 225 650 221 Q614 204 588 205 L541 220 Q519 230 520 213 Z','laugh':'M521 213 Q554 192 597 192 Q640 194 665 218 L655 229 Q593 208 531 230 Z','stern':'M520 225 L565 208 Q617 199 666 216 L666 231 Q608 215 527 239 Z'}
    morph('human_left_brow',{f:browL[e] for f,e in expressions.items()},'#88612e' if sunset else '#82734c','#6e573a',1.3,100)
    morph('human_right_brow',{f:browR[e] for f,e in expressions.items()},'#88612e' if sunset else '#82734c','#6e573a',1.3,100)
    mouths={'neutral':'M398 506 Q433 514 475 509 Q520 508 549 500 Q558 498 553 518 Q548 541 508 546 Q448 553 414 539 Q397 531 398 506 Z','laugh':'M350 480 Q465 511 581 478 Q589 549 551 601 Q475 650 405 608 Q362 573 350 480 Z','stern':'M381 527 Q466 515 568 529 L567 541 Q463 531 383 538 Z'}
    morph('human_mouth_lip',{f:mouths[e] for f,e in expressions.items()},lip,None,0,120)
    cavity={'neutral':'M382 517 Q467 531 573 509 Q467 539 382 520 Z','laugh':'M358 488 Q469 518 574 487 Q576 543 547 582 Q476 620 409 584 Q369 552 358 488 Z','stern':'M381 528 Q467 522 570 531 L570 534 Q467 530 381 532 Z'}
    morph('human_mouth_cavity',{f:cavity[e] for f,e in expressions.items()},'#362a2c',None,0,120)
    laughkeys=[f for f,e in expressions.items() if e=='laugh']
    if laughkeys:
        tooth={}
        for f,e in expressions.items():tooth[f]='M362 490 Q473 520 571 490 L562 534 Q469 551 371 526 Z' if e=='laugh' else 'M397 520 Q475 523 550 520 L548 522 Q474 525 399 522 Z'
        morph('human_upper_teeth',tooth,'#f5e9d0','#75604c',1.3,110)
        for x in [388,414,441,468,494,520,546]:
            ob=line('human_tooth_separation',[(x,508),(x+1,532)],'#a59578',1.2)
            visible(ob,min(laughkeys),max(laughkeys))
        shape('human_lower_teeth','M412 587 Q474 608 545 584 L538 598 Q472 618 421 601 Z','#e9d9b8',None)
        lastobs=[o for o in bpy.data.objects if o.name.startswith('human_lower_teeth')];visible(lastobs,min(laughkeys),max(laughkeys))
    line('human_mouth_corners','M379 504 Q368 513 380 527 M573 499 Q585 510 574 520',INK,2)
    line('human_chin_fold','M418 647 Q498 667 564 640','#a48265' if sunset else '#99896d',1.3)
    features=set(bpy.data.objects)-feat
    if nod:
        fg=group('human_nodding_features',features,(530,270));pose(fg,([(first,510,319,.98,-2),(3026,514,295,.99,-1),(3031,515,280,1,0),(last,515,280,1,0)] if first==3020 else [(first,530,270,1,0),(first+8,530,270,1,0),(last,523,319,.98,1.8)]))
    if not sunset:
        # The medium view shows a shorter crown than the extreme lens view.
        for ob in set(bpy.data.objects)-start:
            if ob.type!='CURVE' or ob.data.animation_data:continue
            for sp in ob.data.splines:
                for pt in sp.points:
                    yy=(540-pt.co.y)/2
                    if yy<50:pt.co.y=540-2*(50+(yy-50)*.67)
    root=group('native_human_face',set(bpy.data.objects)-start,(530,270));return root,set(bpy.data.objects)-start

def side_face(first,last):
    start=set(bpy.data.objects);D.Z=60
    shape('human_profile_neck','M559 507 L659 486 L693 620 L547 628 L532 587 Z','#baa47e',INK,4)
    shape('human_profile_neck_shadow','M569 534 L651 510 L669 613 L567 620 Z','#7d7168',None)
    shape('human_profile_head','M361 12 Q346 -55 394 -122 Q464 -176 577 -152 Q676 -128 699 -46 L711 132 L699 313 Q676 427 613 491 Q554 547 465 560 Q386 559 367 504 L357 444 L363 408 L352 383 L360 349 L350 327 L342 303 L361 274 L363 227 L369 183 L355 115 Z','#d4b88b',INK,4)
    shape('profile_face_side_shadow','M362 196 L389 222 L390 304 L370 344 L388 370 L386 407 L400 448 L411 500 L467 534 L456 559 Q385 558 367 504 L357 444 L363 407 L352 383 L360 349 L350 327 L342 303 L361 274 Z','#877568',None)
    shape('profile_hair_mass','M361 228 L355 145 L346 33 Q339 -52 386 -117 Q445 -169 560 -157 Q661 -144 694 -65 Q714 -17 711 150 L698 194 L653 179 L617 154 L551 130 L492 93 L450 77 L423 103 L400 87 L393 136 L376 125 Z','#b5a477',INK,3)
    shape('profile_hair_shadow','M356 49 L384 70 L398 142 L379 163 L368 230 L359 212 Z','#7a7161',None)
    shape('profile_hair_right_plane','M555 117 Q627 64 691 80 L707 146 L698 192 L653 179 L617 155 Z','#8d835f',None)
    for p in ['M389 -96 Q383 -23 416 50 L429 100','M428 -127 Q455 -41 451 10 L433 76','M478 -143 Q508 -84 487 -14 L469 73','M524 -145 Q558 -70 536 7 L526 89','M573 -132 Q606 -72 582 4 L565 102','M625 -109 Q661 -55 626 31 L610 129']:
        line('profile_hair_strand',p,'#746b4e',2.1)
    shape('profile_ear','M664 206 Q686 190 694 228 Q701 267 677 297 Q658 304 655 276 L651 228 Z','#c5a682',INK,3)
    line('profile_ear_fold','M665 215 Q689 219 680 250 L667 271','#756252',2)
    if first==3020:
        line('turn_threequarter_far_eye_sliver','M363 251 Q372 246 381 251','#463b39',2)
    shape('profile_eye_white','M402 252 Q440 222 478 243 Q452 270 421 265 Z','#e1ddca',INK,2)
    ellipse('profile_iris',442,247,14,17,'#66817d',INK,1)
    ellipse('profile_pupil',443,248,7,10,'#373c48',None)
    ellipse('profile_eye_glint',446,242,4,4,'#f5e9c9',None)
    shape('profile_brow','M401 216 Q440 188 476 219 L476 228 Q440 211 405 233 Z','#7d6d47',None)
    line('profile_eye_crease','M398 238 Q433 215 479 236','#846a4d',2)
    line('profile_nose_cheek','M398 279 L385 320 L392 339 Q410 351 424 332 M451 292 Q448 329 426 339 L410 350','#8b7158',2)
    lipline=line('profile_lips','M368 403 Q400 397 423 410 L402 417 L371 414',INK,2.2)
    if first==3020:
        # One persistent mouth topology follows acknowledge, smile and finish.
        # It never swaps an entire head or abruptly hides the mouth layers.
        lipline.hide_render=True
        cavity={3020:'M367 403 Q394 401 425 407 L424 410 Q394 405 368 406 Z',
                3026:'M367 395 Q392 413 432 393 Q436 439 411 452 Q389 453 374 430 Z',
                3037:'M367 395 Q392 413 432 393 Q436 439 411 452 Q389 453 374 430 Z',
                3042:'M367 403 Q394 401 425 407 L424 410 Q394 405 368 406 Z',
                last:'M367 403 Q394 401 425 407 L424 410 Q394 405 368 406 Z'}
        teeth={f:('M372 398 Q398 415 429 398 L425 414 Q399 428 377 414 Z' if f in (3026,3037)
                  else 'M372 404 Q398 404 424 408 L424 408.4 Q398 404.4 372 404.4 Z') for f in cavity}
        morph('turn_continuous_mouth',cavity,'#4f3430',INK,1.8,96)
        morph('turn_continuous_teeth',teeth,'#e9dcbd',None,0,96)
    elif first in (3032,3038):
        visible(lipline,3040 if first==3032 else 3041,last)
        mstart=set(bpy.data.objects)
        shape('profile_brief_laugh','M367 395 Q392 413 432 393 Q436 439 411 452 Q389 453 374 430 Z','#4f3430',INK,1.8)
        shape('profile_brief_upper_teeth','M372 398 Q398 415 429 398 L425 414 Q399 428 377 414 Z','#e9dcbd','#8a765b',1)
        visible(set(bpy.data.objects)-mstart,first,3039 if first==3032 else 3040)

    line('profile_chin','M400 450 L421 487 Q451 515 480 502','#9c815c',1.5)
    for ob in set(bpy.data.objects)-start:
        if ob.type!='CURVE':continue
        if ob.name.startswith('human_profile_neck'):ob.location.z=34
        for sp in ob.data.splines:
            for pt in sp.points:
                xx=(pt.co.x+960)/2;yy=(540-pt.co.y)/2
                pt.co.x=2*(530+(xx-530)*1.30)-960
                if yy<50:pt.co.y=540-2*(50+(yy-50)*.67)
    root=group('native_profile_human_face',set(bpy.data.objects)-start,(530,270));return root,set(bpy.data.objects)-start

def palm(first,last,keys=None):
    start=set(bpy.data.objects);D.Z=120
    open_path='M233 419 L239 365 L238 328 Q234 310 235 295 Q236 277 244 275 Q250 273 250 286 L250 314 L255 314 L255 266 Q253 250 263 251 Q272 251 272 265 L271 307 L275 251 Q277 239 286 242 Q292 245 292 258 L291 307 L297 257 Q299 248 307 251 Q313 255 312 268 L309 321 Q306 337 307 344 Q324 340 338 329 Q347 320 358 324 Q368 328 360 337 L333 355 Q321 366 316 379 L302 403 L302 430 Q274 450 248 440 Z'
    chest_path='M239 419 Q252 397 279 391 L330 371 L385 345 L425 332 Q443 330 443 338 Q441 344 423 350 L398 361 L433 348 Q450 348 450 357 Q447 366 429 370 L401 381 L430 373 Q444 377 439 385 Q433 391 416 394 L386 402 L411 398 Q426 401 417 410 L379 424 Q351 444 315 445 L269 445 Z'
    chest=first in (2887,2898)
    open_body=set()
    if chest:
        poses={first:chest_path,last:chest_path} if first==2887 else {first:chest_path,2899:chest_path,2904:open_path,last:open_path}
        before_body=set(bpy.data.objects)
        morph('human_waving_palm',poses,'#d9c19a',INK,2.8,190)
        if first==2898:
            visible(set(bpy.data.objects)-before_body,first,2901)
            open_start=set(bpy.data.objects)
            shape('human_open_palm_after_turn',open_path,'#d9c19a',INK,2.8)
            open_body=set(bpy.data.objects)-open_start
            visible(open_body,2902,last)
    else:shape('human_waving_palm',open_path,'#d9c19a',INK,2.8)
    details=set(bpy.data.objects)
    shape('palm_light_plane','M240 346 Q267 351 286 340 L302 313 L306 341 L323 342 L309 369 L294 393 L288 431 L251 437 L243 412 Z','#e3cda1',None)
    shape('palm_base_shadow','M239 395 Q256 420 280 418 L302 403 L302 430 Q274 450 248 440 L233 419 Z','#b3a18e',None)
    line('palm_life_lines','M245 336 Q263 338 277 329 M250 352 Q280 350 295 335 M278 340 Q273 351 271 365 M298 346 L314 353','#aa9580',1.1)
    for x,y in [(242,288),(261,263),(283,254),(303,264)]:
        line('human_finger_nail',f'M{x-3} {y+3} Q{x} {y-2} {x+4} {y+2} L{x+4} {y+10}','#c0a98c',.8)
    line('finger_joint_creases','M240 312 L249 313 M257 304 L267 304 M278 303 L287 303 M298 309 L307 309','#ad967b',.8)
    if chest:
        wavedetails=set(bpy.data.objects)-details
        for ob in wavedetails:
            if first==2887:ob.hide_render=True
            else:visible(ob,2904,last)
        if first==2898:
            # A real hand view change needs a valid open silhouette: the former
            # contour interpolation crossed finger boundaries at F2903.
            og=group('open_palm_turn_after_dorsal_view',open_body|wavedetails,(270,420))
            pose(og,[(2902,270,420,.98,15),(2903,270,420,1,6),(2904,270,420,1,0),(last,270,420,1,0)])
        chestdetails=set(bpy.data.objects)
        line('chest_hand_finger_separations','M325 390 L390 362 M337 405 L400 382 M343 418 L386 402','#9f866d',1.1)
        line('chest_hand_thumb_fold','M265 420 Q289 408 303 416 L321 428','#a28b72',1.2)
        line('chest_hand_knuckle_folds','M364 366 L369 374 M382 359 L386 365 M398 349 L404 356','#af967b',.8)
        visible(set(bpy.data.objects)-chestdetails,first,last if first==2887 else 2899)
        keys=[(first,270,335 if first==2887 else 420,1,0),(last,270,335 if first==2887 else 420,1,0)]
    root=group('human_wrist_pose',set(bpy.data.objects)-start,(270,420));pose(root,keys or [(first,270,420,1,0),(last,270,420,1,0)])
    return root,set(bpy.data.objects)-start


def turn_wrist_pose(frame):
    """Four semantic beats: acknowledge, lower hand, turn, finish speaking."""
    keys=[(3020,170.,480.,0.),(3030,178.,535.,38.),
          (3040,190.,550.,60.),(3053,190.,550.,62.)]
    if frame<=keys[0][0]:return keys[0][1:]
    if frame>=keys[-1][0]:return keys[-1][1:]
    for a,b in zip(keys,keys[1:]):
        if a[0]<=frame<=b[0]:
            t=(frame-a[0])/(b[0]-a[0]);t=t*t*(3-2*t)
            return tuple(a[i]+(b[i]-a[i])*t for i in range(1,4))

def turn_arm_joints(frame):
    """Two equal sleeve bones, solved from the same wrist that drives the hand."""
    sx,sy=359.,316.;wx,wy,angle=turn_wrist_pose(frame)
    upper=145.;forearm=145.;dx,dy=wx-sx,wy-sy
    dist=math.hypot(dx,dy)
    if dist>upper+forearm-0.01:
        ratio=(upper+forearm-0.01)/dist;wx=sx+dx*ratio;wy=sy+dy*ratio
        dx,dy=wx-sx,wy-sy;dist=math.hypot(dx,dy)
    theta=math.atan2(dy,dx)-math.acos(max(-1,min(1,(upper*upper+dist*dist-forearm*forearm)/(2*upper*dist))))
    ex,ey=sx+upper*math.cos(theta),sy+upper*math.sin(theta)
    return (sx,sy),(ex,ey),(wx,wy),angle

def turn_sleeve_contour(frame,shade=False):
    s,e,w,_=turn_arm_joints(frame)
    def normal(a,b):
        dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy)
        return (-dy/n,dx/n)
    n0=normal(s,e);n1=normal(e,w);n=(n0[0]+n1[0],n0[1]+n1[1]);nn=math.hypot(*n);ne=(n[0]/nn,n[1]/nn)
    def offset(p,n,r):return (p[0]+n[0]*r,p[1]+n[1]*r)
    outer=[offset(s,n0,38),offset(e,ne,36),offset(w,n1,28)]
    inner=[offset(w,n1,-28),offset(e,ne,-36),offset(s,n0,-38)]
    points=([s,e,w]+inner) if shade else outer+inner+[(s[0]+8,s[1]-45)]
    # Rounded cloth contours retain an organic shoulder and elbow silhouette.
    result=[f'M{points[0][0]} {points[0][1]}']
    for i,a in enumerate(points):
        before=points[(i-1)%len(points)];b=points[(i+1)%len(points)];after=points[(i+2)%len(points)]
        c1=(a[0]+(b[0]-before[0])/6,a[1]+(b[1]-before[1])/6)
        c2=(b[0]-(after[0]-a[0])/6,b[1]-(after[1]-a[1])/6)
        result.append(f'C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {b[0]} {b[1]}')
    return ' '.join(result)+' Z'

def turn_sleeve(first,last):
    poses={f:turn_sleeve_contour(f) for f in range(first,last+1)}
    morph('turn_linked_near_sleeve',poses,WHITE,INK,2.4,64)
    morph('turn_linked_near_sleeve_shadow',
          {f:turn_sleeve_contour(f,True) for f in range(first,last+1)},'#aaa4b8',None,0,64)
    # The sleeve endpoint, cuff and palm all use the very same solved wrist.
    # Native geometry is built once; curves/poses carry the full34-frame action.

def uniform(first,last,hand_keys=None,profile=False):
    start=set(bpy.data.objects);D.Z=35
    shape('hero_upper_body','M356 301 Q392 284 415 268 L501 267 Q526 285 569 311 L597 344 L596 465 L573 614 L327 614 L307 464 L309 363 Z',WHITE,INK,2.3)
    shape('uniform_far_chest_shadow','M569 312 Q600 333 607 369 Q619 419 603 470 L574 614 L540 614 L554 477 L553 393 Z','#bcb8b4',None)
    if profile:
        turn_sleeve(first,last)
    else:
        shape('hero_near_arm',('M344 312 Q309 293 287 312 Q257 325 232 356 L197 387 Q179 403 186 424 Q197 441 219 432 L279 367 L300 346 L320 340 L345 341 Z' if first==2887 else 'M344 312 Q309 293 287 312 Q257 325 232 356 L186 390 Q161 413 169 463 Q173 499 199 503 Q251 483 307 458 Q355 440 371 389 L366 351 Z'),WHITE,INK,2.4)
        oldarm=set(bpy.data.objects)
        shape('hero_near_arm_shade','M170 449 Q190 466 216 454 L287 418 Q330 401 351 352 L370 360 Q373 406 337 439 L200 503 Q172 499 169 463 Z','#aaa4b8',None)
        line('uniform_lower_elbow_seam','M183 455 Q184 479 198 489 M309 388 Q313 424 295 449','#827a8d',1.4)
        if first==2887:
            for ob in set(bpy.data.objects)-oldarm:ob.hide_render=True
    shape('hero_right_arm','M578 311 Q615 300 638 334 Q658 364 658 416 L644 572 L605 600 L595 570 L609 461 Q616 419 587 374 L569 349 Z',WHITE,INK,2.2)
    shape('right_sleeve_shadow','M581 333 Q605 351 614 386 Q624 424 609 476 L603 559 L619 583 L606 601 L595 569 L609 461 Q615 416 588 374 Z','#a29bb0',None)
    line('right_sleeve_gold','M628 399 L631 455 L620 563',GOLD,2.7)
    line('uniform_left_gold','M333 318 Q366 353 380 383 Q407 419 403 440 L382 614',GOLD,3.5)
    line('uniform_right_gold','M546 327 Q527 373 510 411 Q500 432 510 460 L527 614',GOLD,3.5)
    line('uniform_pectoral_seams','M377 480 Q402 500 431 490 M477 492 Q506 501 531 483','#8c8491',1.1)
    shape('hero_high_collar','M410 266 L453 274 L462 275 L506 267 Q518 291 576 325 L464 325 L461 277 L456 277 L454 325 L376 324 Q395 293 410 266 Z',WHITE,INK,2.3)
    line('collar_gold_edge','M410 273 L445 278 M468 278 L501 274',GOLD,2.8)
    sun(454,454,40)
    wrist_start=set(bpy.data.objects)
    ellipse('gold_near_cuff',252,335 if first==2887 else 415,49,42,GOLD,INK,2,rot=-20)
    ellipse('cuff_inner',255,331 if first==2887 else 411,42,35,'#a7a0b0',INK,1.2,rot=-20)
    palm(first,last,None if profile else hand_keys)
    if profile:
        wrist=group('turn_connected_cuff_and_palm',set(bpy.data.objects)-wrist_start,(270,420))
        keys=[]
        for f in range(first,last+1):
            _,_,w,a=turn_arm_joints(f);keys.append((f,w[0],w[1],1,a))
        pose(wrist,keys)
    return set(bpy.data.objects)-start

def sun(x,y,r):
    q=[]
    for i in range(32):
        a=-math.pi/2+math.tau*i/32;k=i%4
        rr=r if k==0 else r*.91 if k in (1,3) else r*.37
        if k in(1,3):a+=(-1 if k==1 else 1)*.10
        q.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    shape('native_sun_chest',q,'#d7af50','#66513b',1.4)
    ellipse('sun_chest_center',x,y,r*.28,r*.28,'#f0ce68',None)

def hero(first,last,expression='neutral',nod=False,hand_keys=None,turn=False):
    start=set(bpy.data.objects)
    halo(467,180,104,108,20)
    uniform(first,last,hand_keys,profile=turn)
    expr={first:expression,last:expression} if isinstance(expression,str) else expression
    if turn:
        # The reference remains a three-quarter head throughout this shot.
        # Reuse one contour/feature family for nod, smile, turn and finish.
        # The old front->profile swap at3032 is deliberately absent.
        h,obs=side_face(first,last)
        # Pitch the early bow about the same lower-neck anchor. Positive
        # Blender Z rotation lowers the left-facing nose on the screen.
        # Translation compensation keeps the neck attached to the collar.
        keys=[]
        for f,x,y,sy,sx,old_a,new_a in [
                (first,465,197,.245,.251,-10,16),
                (3026,465,188,.247,.253,-6,5),
                (3031,462,184,.25,.255,-2,-2),
                (3040,462,192,.265,.265,1,1),
                (last,459,195,.27,.258,0,0)]:
            vx,vy=104*sx,-330*sy
            def rotated(a):
                c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
                return vx*c-vy*s,vx*s+vy*c
            bx,by=rotated(old_a);nx,ny=rotated(new_a)
            keys.append((f,x+bx-nx,y-by+ny,sy,new_a))
        pose(h,keys)
        # A restrained continuous horizontal compression gives the final yaw.
        for f,sx in [(first,.251),(3026,.253),(3031,.255),(3040,.265),(last,.258)]:
            h.scale.x=sx;h.keyframe_insert('scale',index=0,frame=f)
        visible(obs,first,last)
    else:
        h,obs=face(first,last,expr,False,nod)
        pose(h,[(first,465,181,.21,0),(last,461 if nod else 465,190 if nod else 181,.218 if nod else .21,1.5 if nod else 0)])
    root=group('native_window_hero',set(bpy.data.objects)-start,(465,181))
    return root,set(bpy.data.objects)-start

def room(first,last,cool=False):
    colors=['#595363','#92846e'] if not cool else ['#293246','#3c3d50']
    gradient('window_room_back',[(0,-100),(1100,-100),(1100,700),(0,700)],colors,-50)
    shape('room_ceiling',[(0,-100),(1100,-100),(1100,25),(177,55),(0,-60)],'#726c68' if not cool else '#3d3d51',None,z=-45)
    shape('room_left_wall',[(0,-100),(178,55),(161,650),(0,650)],'#8a8068' if not cool else '#343649',None,z=-44)
    line('room_ceiling_seam',[(177,55),(1100,25)],'#514956',1.5,z=-43)
    line('room_left_seam',[(178,55),(161,650)],'#514956',1.5,z=-43)
    shape('room_distant_door',[(596,302),(711,302),(711,600),(596,600)],'#645c52',None,z=-42)
    shape('room_door_inner',[(610,320),(691,320),(691,591),(610,591)],'#766b57',None,z=-41)
    shape('room_window_metal_edge',[(0,-100),(177,55),(161,650),(145,650),(162,60),(-10,-88)],'#a69a82','#574f5e',1.5,z=195)
    # Broad native reflected ceiling streaks overlay only the left glass area.
    shape('window_diagonal_broad_reflection',[(177,92),(177,154),(524,539),(466,536)],'#eee6cc',None,z=190,alpha=.14)
    shape('window_diagonal_thin_reflection',[(177,70),(177,83),(572,540),(558,540)],'#e7e6d4',None,z=191,alpha=.08)
    glow('warm_glass_cast',465,181,420,'#efcc79',.13,1,z=175)

def sunset(first,last):
    gradient('sunset_atmosphere',[(-500,-400),(1500,-400),(1500,950),(-500,950)],['#e8af77','#e7a67e','#f4cb8b'],-140)
    rng=random.Random(3123)
    for i in range(34):
        x=rng.uniform(-250,1100);y=rng.uniform(-200,800);rx=rng.uniform(80,320);ry=rng.uniform(6,28)
        pts=[]
        for j in range(22):
            a=math.tau*j/22;pts.append((x+rx*math.cos(a),y+ry*math.sin(a)*(1+rng.uniform(-.3,.35))))
        ob=shape('native_sunset_cloud_brush',pts,rng.choice(['#bd8992','#d59a8c','#e8b781','#d8a2a0']),None,z=-135+i*.01,alpha=.48);ob.pass_index=1
    halo(600,259,520,630,-100)
    h,obs=face(first,last,{first:'neutral',last:'neutral'},True,False,True)
    pose(h,[(first,530,270,1,0),(3150,530,270,1.01,0),(last,542,277,1.035,0)])
    return obs
