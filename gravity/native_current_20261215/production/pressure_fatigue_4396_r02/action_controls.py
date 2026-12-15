"""Pressure action controls in inherited960x540 design space.

One authored profile keypose and two action phases; no per-frame coordinate
collection. Reference numeric head/camera path stays in the frozen R01 source.
"""
import math

def clamp(x):
    return max(0.0, min(1.0, x))

def smooth(x):
    x = clamp(x)
    return x*x*(3.0-2.0*x)

def profile_phase(frame):
    return smooth((frame-4489.0)/12.0)

PROFILE_SHAPES = {
    'far_arm': 'M407 269 L425 271 L425 303 L422 331 L417 357 L418 384 L407 399 L393 396 L399 377 L398 349 L403 321 L405 295 Z',
    'far_hand': 'M406 386 L419 388 L420 397 L413 402 L401 405 L393 408 L389 406 L395 400 L383 405 L380 402 L390 395 L399 392 Z',
    'pants': 'M486 303 Q516 305 539 322 L535 343 L499 363 L534 363 Q548 364 552 377 L550 395 Q548 402 534 404 L476 408 Q456 410 447 395 L440 380 L458 347 Z',
    'pants_shadow': 'M489 318 L512 329 L471 365 L460 385 Q465 397 482 399 L544 395 L544 400 L479 407 Q458 412 448 396 L443 381 L463 345 Z',
    'shirt': 'M394 224 Q405 218 422 226 L451 240 Q489 258 519 274 Q543 286 547 296 L531 331 Q528 338 517 333 L456 305 L417 283 L397 267 Z',
    'shirt_shadow': 'M402 259 L432 280 L459 294 L521 320 Q536 328 542 310 L534 329 Q530 338 519 334 L453 305 L416 283 L398 269 Z',
    'neck': 'M382 234 L398 222 Q409 223 421 230 L414 246 L406 263 L394 253 L382 244 Z',
    'near_arm': 'M398 274 L420 275 L417 304 L414 331 L409 355 L405 379 L387 388 L376 384 L384 372 L386 352 L385 335 L390 314 L392 294 Z',
    'near_hand': 'M384 382 L409 385 L407 396 L390 402 L380 406 L366 411 L360 409 L373 401 L354 408 L349 405 L362 397 L343 406 L339 403 L354 394 L372 388 Z',
    'near_sleeve': 'M397 234 Q408 225 418 233 L425 247 L420 277 L394 274 L391 261 Z',
    'far_sleeve': 'M407 235 L424 244 L431 263 L417 277 L404 271 L401 255 Z',
}

PROFILE_DETAILS = {
    'M380 292 Q377 321 369 340 L370 374': 'M416 291 Q419 319 411 341 L409 376',
    'M446 291 L438 323 Q431 340 431 357 L418 384': 'M405 289 L400 321 Q395 340 397 354 L390 380',
    'M490 330 L479 370 Q477 390 485 396': 'M490 330 L453 370 Q451 390 459 396',
    'M564 369 L566 391': 'M538 369 L540 391',
    'M575 372 L578 388': 'M549 372 L552 388',
    'M469 243 L466 267': 'M416 241 L413 267',
    'M379 253 L378 269': 'M417 252 L418 270',
    'M406 275 Q419 267 427 275': 'M393 247 Q400 251 406 253',
    'M368 391 L360 401': 'M409 392 L399 402',
    'M373 392 L365 401': 'M414 393 L405 402',
    'M408 398 L397 405': 'M382 397 L368 404',
    'M400 399 L389 406': 'M374 398 L357 405',
    'M391 400 L380 406': 'M364 398 L347 404',
    'M405 224 Q449 217 469 236 Q496 246 522 262 Q553 275 553 295 L542 327': 'M398 223 Q417 220 443 236 Q482 252 519 274 Q543 285 548 295 L534 328',
    'M464 236 L475 241': 'M439 239 L455 246',
    'M468 242 L480 248': 'M443 245 L459 252',
}

SHIN_BONE_PATHS = [
    'M494 378 Q490 373 494 370 Q497 368 501 372 L560 377 L563 380 L562 388 L501 384 Q497 388 493 385 Q491 382 494 378',
    'M500 376 L556 381',
    'M501 380 L558 385',
]

def resample(points, count, closed=False):
    pts = [tuple(p) for p in points]
    if closed and math.dist(pts[0], pts[-1]) > 1e-8:
        pts.append(pts[0])
    lengths = [0.0]
    for a,b in zip(pts,pts[1:]):
        lengths.append(lengths[-1]+math.dist(a,b))
    total=lengths[-1]
    if total < 1e-8:
        return [pts[0]]*count
    result=[]; j=0
    for i in range(count):
        at=total*i/(count if closed else count-1)
        while j+1<len(lengths)-1 and lengths[j+1]<at:
            j+=1
        mix=(at-lengths[j])/max(1e-12,lengths[j+1]-lengths[j])
        result.append(tuple(pts[j][k]*(1-mix)+pts[j+1][k]*mix for k in range(2)))
    return result

def morph_path(original, target, phase, closed=False):
    if phase <= 0:
        return original
    n=max(64,len(original),len(target))
    a=resample(original,n,closed); b=resample(target,n,closed)
    return [(x*(1-phase)+u*phase,y*(1-phase)+v*phase) for (x,y),(u,v) in zip(a,b)]

def glyph_progress(frame):
    # Four phase keys: release, pass above thigh, pass left of face, arrive.
    keys=[(4513.0,0.0),(4516.0,0.23),(4521.0,0.79),(4526.0,1.0)]
    if frame<=keys[0][0]:return 0.0
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if frame<=b:
            t=(frame-a)/(b-a)
            return x+(y-x)*t
    return 1.0

def glyph_state(frame, actor_state, chalk_pose):
    hx,hy,hs,sx,sy=actor_state
    ax,ay,ascale=chalk_pose
    start=(hx+(503-342)*sx,hy+(379-173)*sy)
    target=(ax+(418-360)*ascale,ay+(298-230)*ascale)
    p0=start;p1=(start[0],start[1]-40*hs)
    p2=(target[0]+40*ascale,target[1]-35*ascale);p3=target
    t=glyph_progress(frame);s=1-t
    center=tuple(s**3*p0[k]+3*s*s*t*p1[k]+3*s*t*t*p2[k]+t**3*p3[k] for k in range(2))
    angle=math.radians(-90*smooth((frame-4517.0)/4.0))
    return {'visible':frame>=4513,'alpha':smooth((frame-4512.0)/2.0),
            'progress':t,'center':center,'start':start,'target':target,
            'angle_radians':angle,'scale':(sx,sy),'keeps_original_shin_bone':True}

def glyph_points(path_points, state):
    co=math.cos(state['angle_radians']);si=math.sin(state['angle_radians'])
    cx,cy=state['center'];sx,sy=state['scale']
    return [(cx+(x-529)*sx*co-(y-379)*sy*si,
             cy+(x-529)*sx*si+(y-379)*sy*co) for x,y in path_points]
