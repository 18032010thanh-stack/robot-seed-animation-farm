"""Scoped front/quarter-view fatigue actor with observed expression phases."""
import importlib.util,json,math,random
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('fatigue_room',HERE/'environment.py');W=importlib.util.module_from_spec(sp);sp.loader.exec_module(W)
spc=importlib.util.spec_from_file_location('pressure_r02_controls',HERE/'action_controls.py');C=importlib.util.module_from_spec(spc);spc.loader.exec_module(C)
E=W.E;INK='#211b2d';SKIN='#d8d4e0'
HEAD={row['frame']:row for row in json.loads((HERE/'head_motion.json').read_text())['frames']}
BODY={4396:(1,1),4417:(1.015,1.08),4450:(1.04,1.17),4480:(1.07,1.25),4490:(1.10,1.23),4500:(.97,1.04),4515:(.75,.75),4530:(.66,.63),4541:(.66,.63)}
SHAPES={
'far_foot':'M545 369 L578 368 L609 379 L624 381 Q630 386 621 391 L599 390 L576 386 L545 389 Z',
'far_arm':'M372 269 L393 271 L387 301 L381 332 L375 361 L380 388 L368 398 L356 394 L361 375 L358 348 L365 322 L369 297 Z',
'far_hand':'M366 386 L380 388 L380 397 L373 402 L363 405 L358 407 L353 405 L357 401 L348 405 L346 402 L351 397 L359 393 Z',
'pants':'M486 303 Q516 305 539 322 L535 343 L525 363 L560 363 Q574 364 578 377 L576 395 Q574 402 560 404 L502 408 Q482 410 473 395 L466 380 L475 347 Z',
'pants_shadow':'M489 318 L512 329 L494 365 L486 385 Q491 397 508 399 L570 395 L570 400 L505 407 Q484 412 474 396 L469 381 L480 345 Z',
'shirt':'M397 222 Q424 218 449 228 L468 236 Q494 247 519 259 Q548 270 550 291 Q553 314 539 332 Q532 340 518 335 L453 307 L429 284 L400 273 Z',
'shirt_shadow':'M402 255 L437 277 L460 294 L520 321 Q536 329 544 309 L540 328 Q536 339 524 337 L453 308 L429 285 L400 274 Z',
'neck':'M391 236 L405 226 Q414 225 423 229 L442 240 L433 252 Q438 263 430 280 Q425 294 411 285 L395 273 L382 251 Z',
'near_arm':'M444 272 L467 275 L459 298 L449 326 L441 351 L429 376 L426 393 L410 400 L398 395 L410 380 L414 355 L420 330 L425 313 L430 292 Z',
'near_hand':'M410 389 L427 390 L426 398 L414 404 L405 407 L400 410 L394 409 L398 405 L388 410 L382 409 L385 405 L377 410 L371 408 L380 402 L388 397 Z',
'near_sleeve':'M440 230 Q458 225 473 238 L477 255 L472 278 L440 274 L431 265 Z',
'far_sleeve':'M375 235 L396 240 L409 263 L398 278 L373 277 L369 266 Z'}

def state(frame):
    h=HEAD[frame];sx,sy=W.lerp_keys(BODY,frame);return h['cx'],h['cy'],h['radius']/80,sx,sy

def body_point(frame,x,y):
    hx,hy,hs,sx,sy=state(frame);return hx+(x-342)*sx,hy+(y-173)*sy

def contact(frame):return body_point(frame,448,405)

def build(frame):
    p=E.Draw('FATIGUE_CHILD_NATIVE');hx,hy,hs,sx,sy=state(frame)
    phase=C.profile_phase(frame)
    targets={SHAPES[key]:value for key,value in C.PROFILE_SHAPES.items()}
    targets.update(C.PROFILE_DETAILS)
    def qpath(path):
        points=E.lib.path(path)
        if path in targets:
            points=C.morph_path(points,E.lib.path(targets[path]),phase,path.rstrip().endswith('Z'))
        if path in C.SHIN_BONE_PATHS:
            points=[(x-26*phase,y) for x,y in points]
        return [body_point(frame,x,y) for x,y in points]
    order=['far_foot','far_arm','far_hand','pants','pants_shadow','shirt','shirt_shadow','far_sleeve','neck','near_arm','near_hand','near_sleeve']
    for j,key in enumerate(order):
        color='#8b8790' if key=='pants' else '#696677' if key=='pants_shadow' else '#a4a1a5' if key=='shirt' else '#777582' if key=='shirt_shadow' else '#a5a1a6' if 'sleeve' in key else SKIN
        points=qpath(SHAPES[key]);z=10+j*.65;p.poly(points,color,z)
        if not key.endswith('shadow'):p.stroke(points,INK,2.5*max(.6,hs),z+.04,closed=True)
    for path in ['M380 292 Q377 321 369 340 L370 374','M446 291 L438 323 Q431 340 431 357 L418 384','M490 330 L479 370 Q477 390 485 396','M564 369 L566 391','M575 372 L578 388','M469 243 L466 267','M379 253 L378 269','M406 275 Q419 267 427 275']:
        p.stroke(qpath(path),'#635b72',1.25*max(.5,hs),22.4)
    for path in ['M368 391 L360 401','M373 392 L365 401','M408 398 L397 405','M400 399 L389 406','M391 400 L380 406']:
        p.stroke(qpath(path),INK,1.0*max(.55,hs),22.6)
    # Source gold rim is deliberately a narrow native contour.
    p.stroke(qpath('M405 224 Q449 217 469 236 Q496 246 522 262 Q553 275 553 295 L542 327'),'#dfaf61',2.0*max(.5,hs),22.8,alpha=.8)
    # The changing rear-view shoulder mark is not invented as a readable label.
    if frame>=4490:
        alpha=min(1,(frame-4490)/12)
        for path in ['M464 236 L475 241','M468 242 L480 248']:p.stroke(qpath(path),'#686475',2.1*hs,23,alpha=alpha)
    # The source develops a native bone/chalk insert on the shin.
    if frame>=4402:
        rng=random.Random(4419);progress=max(0,min(1,(frame-4402)/40))
        for i in range(85):
            x=rng.uniform(492,568);y=rng.uniform(372,398)
            if rng.random()>progress:continue
            xx,yy=body_point(frame,x-26*phase,y);p.ellipse(xx,yy,.45*hs,.55*hs,'#d9e2c7',23.4+i*.0002,n=7,alpha=.65)
        if frame>=4425:
            alpha=min(1,(frame-4425)/35)
            bones=['M494 378 Q490 373 494 370 Q497 368 501 372 L560 377 L563 380 L562 388 L501 384 Q497 388 493 385 Q491 382 494 378','M500 376 L556 381','M501 380 L558 385']
            for i,path in enumerate(bones):p.stroke(qpath(path),'#dbe8cb',.9*max(.5,hs),24+i*.005,alpha=alpha*.85)
    # Front/quarter head with independent features, rather than a rear head.
    rx=80*hs;ry=80*hs;p.ellipse(hx,hy,rx,ry,'#e1dbe1',25,n=150);p.ring(hx,hy,rx,ry,INK,3.3*hs,25.1,n=150)
    crescent=[(hx+rx*math.cos(a),hy+ry*math.sin(a)) for a in [i*math.pi/42 for i in range(43)]]
    # A smooth cubic boundary avoids angular shading across the round face.
    for i in range(1,61):
        t=i/60;s=1-t
        x=s**3*(-rx)+3*s*s*t*(-rx*.70)+3*s*t*t*(rx*.65)+t**3*rx
        y=3*s*s*t*(ry*.90)+3*s*t*t*(ry*1.05)+t**3*(ry*.02)
        crescent.append((hx+x,hy+y))
    # Separate shaded lower arc follows the source's illustrated volume.
    p.poly(crescent,'#aca8bf',25.2,alpha=.72)
    p.stroke([(hx+rx*math.cos(a),hy+ry*math.sin(a)) for a in [math.pi+(.18+i*.026) for i in range(105)]],'#e8bc72',1.4*hs,25.3,alpha=.75)
    def headpath(path):return [(hx+(x-342)*hs,hy+(y-173)*hs) for x,y in (E.lib.path(path) if isinstance(path,str) else path)]
    p.stroke(headpath('M337 92 Q346 82 338 69 Q331 58 320 64 Q310 71 316 80 Q321 84 327 79 Q331 73 325 72'),INK,4.7*hs,27)
    p.ellipse(hx-(13+20*phase)*hs,hy+19*hs,14*hs,5*hs,'#c588a5',27.2,n=40,alpha=min(.7,.2+max(0,frame-4415)/65))
    if 4443<=frame<=4453:
        for path in ['M280 157 L291 165 L282 174','M319 157 L307 165 L318 174']:p.stroke(headpath(path),INK,2.5*hs,28)
    else:
        for x in [280,324]:
            visible=1.0 if x==280 else 1.0-phase
            if visible>0:
                p.ellipse(hx+(x-342)*hs,hy-7*hs,5.2*hs,8*hs,INK,28,n=40,alpha=visible)
                p.stroke(headpath([(x-8,159),(x+10,162)]),INK,2.5*hs,28.2,alpha=visible)
    p.stroke(headpath('M272 144 L287 138'),INK,3.4*hs,28.4);p.stroke(headpath('M315 137 L338 146'),INK,3.4*hs,28.5,alpha=1.0-phase)
    if frame<4417:p.stroke(headpath('M297 196 L309 196'),INK,2.5*hs,28.6)
    elif frame<4478:
        pts=headpath('M295 188 L307 188 Q312 190 310 198 L296 198 Q292 197 293 192 Z');p.poly(pts,'#d9d8d7',28.6);p.stroke(pts,INK,1.6*hs,28.7,closed=True)
        for x in [298,303,307]:p.stroke(headpath([(x,189),(x,197)]),INK,.7*hs,28.8)
        p.stroke(headpath('M294 193 L310 193'),INK,.75*hs,28.9)
    else:
        p.ellipse(hx-(48+4*phase)*hs,hy+28*hs,6.5*hs,10*hs,'#351c35',28.7,n=50);p.ring(hx-(48+4*phase)*hs,hy+28*hs,6.5*hs,10*hs,INK,1.3*hs,28.8,n=50);p.ellipse(hx-(48+4*phase)*hs,hy+33*hs,3.4*hs,3*hs,'#c56d91',28.9,n=30)
    if frame>=4417:
        sweat=headpath('M406 133 Q401 140 403 145 Q407 151 411 145 Q413 142 409 139 Z');p.poly(sweat,'#d7dfe0',29);p.stroke(sweat,INK,1.2*hs,29.1,closed=True)
    p.flush();E.material_grain(p,['#8b8790','#a4a1a5','#a5a1a6',SKIN],scale=105,strength=.026)
    ma=p.materials[next(k for k in p.materials if k[0]=='#e1dbe1')];nt=ma.node_tree;n=nt.nodes;l=nt.links;em=next(a for a in n if a.type=='EMISSION');tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0]);ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.05;ramp.color_ramp.elements[0].color=E.lib.rgba('#cac5d7');ramp.color_ramp.elements[1].position=.86;ramp.color_ramp.elements[1].color=E.lib.rgba('#e9e0d7');l.new(sep.outputs['X'],ramp.inputs[0]);l.new(ramp.outputs[0],em.inputs['Color'])
    for ob in p.objects: ob["pressure_profile_phase"]=float(phase)
    return p.objects
