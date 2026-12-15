"""Source-observed actor views, authored native paths and expression landmarks.

Uses the same native contour/pigment conventions as the frozen opening actors.
These view-specific contours are authored for1885/1902/1906/1919/1944.
"""
import math,re
from native import path_points,mix
from support import Draw,keyed,ease,lerp,clamp,arc
INK='24212E';SUIT='DCDBE5';SHADE='B4AEC7';GOLD='B4994E'

def sampled(p,n=80,closed=True):
    p=path_points(p,18)
    if closed:p=p+[p[0]]
    lengths=[0]
    for a,b in zip(p,p[1:]):lengths.append(lengths[-1]+math.dist(a,b))
    out=[];j=0
    for i in range(n):
        t=lengths[-1]*i/(n if closed else n-1)
        while j<len(lengths)-2 and lengths[j+1]<t:j+=1
        a,b=p[j],p[j+1];u=(t-lengths[j])/(lengths[j+1]-lengths[j] or 1);out.append((lerp(a[0],b[0],u),lerp(a[1],b[1],u)))
    return out

def morph(d,a,b,t,fill,stroke=INK,width=1,closed=True):
    a,b=sampled(a,88,closed),sampled(b,88,closed)
    d.path([(lerp(x,u,t),lerp(y,v,t)) for (x,y),(u,v) in zip(a,b)],fill,stroke,width,closed)

def ellipse_clipped(path,rx,ry):
    """Keep a hand-authored shadow inside its native convex head contour."""
    out=[]
    for x,y in path_points(path,24):
        r=math.sqrt((x/rx)**2+(y/ry)**2)
        if r>1:x,y=x/r,y/r
        out.append((x,y))
    return out

def star(d,cx,cy,r):
    d.path([(cx+math.cos(i*math.pi/8)*r*(1 if i%2==0 else .34),cy+math.sin(i*math.pi/8)*r*(1 if i%2==0 else .34)) for i in range(16)],GOLD,'6C582A',1)
    d.ellipse(cx,cy,r*.25,r*.25,'C3AA5A','766031',.8,n=48)

def medium_hero(d,f):
    t=ease((f-1889)/13)
    def p(a,b,col,stroke=INK,w=1.5):morph(d,a,b,t,col,stroke,w)
    def line(a,b,col=INK,w=.8):
        aa,bb=re.findall(r'[Mm][^Mm]*',a),re.findall(r'[Mm][^Mm]*',b)
        assert len(aa)==len(bb),'Semantic line subpaths must correspond'
        for x,y in zip(aa,bb):morph(d,x,y,t,None,col,w,False)
    # Halo stays behind the visible hair, tracking the change to an upward look.
    hx,hy=lerp(489,550,t),lerp(285,315,t)
    for rr,col,w in [(2,'5F5C40',3),(0,'AFA66B',1.2)]:d.ellipse(hx,hy,78+22*t+rr,78+12*t+rr,None,col,w,angle=-.2*t,n=120)
    p('M 534 406 L 572 430 L 611 579 L 517 578 L 505 453 Z','M 577 428 L 634 468 L 681 599 L 546 600 L 539 471 Z','9C742B')
    p('M 551 428 L 571 440 L 596 570 L 547 570 Z','M 601 457 L 628 477 L 661 592 L 600 593 Z','D2A547',None,0)
    p('M 459 353 L 476 355 L 496 355 L 537 354 L 553 383 L 568 389 Q 593 379 617 410 Q 640 448 655 570 L 369 570 Q 357 501 366 457 Q 356 421 379 401 L 407 388 L 431 390 Z','M 491 374 L 552 375 L 572 406 L 584 413 Q 613 399 636 416 Q 678 439 754 570 L 294 570 Q 331 473 349 444 Q 364 413 405 410 L 431 422 L 465 404 Z',SUIT,INK,2)
    p('M 461 354 L 473 357 L 461 392 L 406 399 Q 379 411 373 444 L 370 489 L 377 570 L 369 570 Q 357 501 366 457 Q 356 421 379 401 L 407 388 L 431 390 Z','M 491 374 L 500 380 L 475 412 L 426 439 L 405 423 Q 370 421 351 453 L 328 504 L 301 570 L 294 570 Q 331 473 349 444 Q 364 413 405 410 L 431 422 L 465 404 Z',SHADE,None,0)
    p('M 492 358 L 532 355 L 541 376 L 516 381 L 514 401 L 470 400 Z','M 506 378 L 548 376 L 566 402 L 555 419 L 537 438 L 468 435 Z','B8B1CB',None,0)
    p('M 578 389 Q 608 384 623 419 L 639 469 L 656 570 L 632 570 L 615 472 L 602 436 L 579 423 L 564 410 Z','M 600 408 Q 628 407 650 434 L 690 487 L 750 568 L 718 568 L 660 493 L 637 461 L 614 441 L 585 436 Z','B6B0CA',None,0)
    line('M 460 354 L 473 360 L 460 399 L 409 399 M 491 356 L 493 366 L 481 401 L 547 402','M 492 375 L 504 383 L 477 433 L 412 443 M 518 377 L 524 388 L 511 437 L 581 438',INK,1.5)
    line('M 455 360 L 470 362 M 488 359 L 499 361 L 524 357','M 477 383 L 499 386 M 518 382 L 546 380',GOLD,3.3)
    line('M 398 407 Q 369 435 377 466 M 541 409 Q 475 433 465 479 L 474 569','M 389 438 Q 357 458 351 493 M 577 444 Q 507 473 490 517 L 485 567',GOLD,2.7)
    line('M 582 421 L 602 469 L 620 536','M 601 437 L 633 478 L 683 539','D6AD55',2.0)
    line('M 381 443 Q 416 449 458 441 M 466 483 Q 423 491 380 475','M 356 484 Q 401 494 478 478 M 488 521 Q 423 533 339 515','8F879F',.9)
    line('M 617 410 Q 640 448 655 570','M 636 416 Q 678 439 754 570','CBE8EC',2.4)
    star(d,lerp(427,451,t),lerp(503,565,t),27)
    p('M 459 353 L 476 355 L 496 355 L 537 354 L 553 383 L 568 389 Q 593 379 617 410 Q 640 448 655 570 L 369 570 Q 357 501 366 457 Q 356 421 379 401 L 407 388 L 431 390 Z','M 491 374 L 552 375 L 572 406 L 584 413 Q 613 399 636 416 Q 678 439 754 570 L 294 570 Q 331 473 349 444 Q 364 413 405 410 L 431 422 L 465 404 Z',None,INK,2.2)
    # Neck and face views are explicitly different; facial features tilt with them.
    p('M 479 332 L 476 355 L 495 362 L 531 355 L 530 333 Z','M 490 349 L 489 376 L 514 383 L 551 376 L 545 345 Z','C8BDCA',INK,1)
    p('M 463 272 Q 461 240 477 230 Q 495 220 514 226 Q 536 229 544 250 L 541 311 Q 538 338 530 347 L 507 351 L 480 342 L 470 324 L 463 301 Z','M 491 244 Q 501 215 525 212 Q 549 212 568 237 L 582 267 L 575 305 Q 568 330 547 351 Q 520 375 481 374 Q 460 369 455 351 Q 453 336 464 312 L 471 288 L 480 266 Z','DDD7CC',INK,1.6)
    p('M 465 273 L 480 274 L 482 301 L 491 320 L 482 342 L 474 332 L 469 319 Z','M 491 251 L 508 253 L 495 273 L 486 298 L 477 313 L 470 332 Q 470 352 488 369 Q 463 366 456 351 Q 451 337 463 315 L 473 285 Z','9E90A1',None,0)
    p('M 506 279 L 514 279 L 510 302 L 519 308 L 521 314 L 508 315 L 499 309 Z','M 517 269 L 518 279 L 500 293 L 491 306 L 484 309 L 480 300 L 489 293 L 492 277 Z','A394A3',None,0)
    p('M 462 273 Q 456 244 474 229 Q 488 218 508 225 Q 536 224 544 247 L 546 279 L 539 271 L 535 255 L 534 276 L 528 269 L 525 254 L 520 271 L 515 267 L 512 249 L 507 263 L 501 269 L 502 253 L 495 257 L 490 273 L 485 268 L 482 258 L 476 275 L 474 266 L 468 279 L 465 290 Z','M 481 263 Q 486 218 515 212 Q 544 205 567 227 Q 590 249 588 280 L 578 313 L 571 299 L 572 283 Q 561 272 552 262 L 541 250 Q 519 247 502 256 L 486 268 Z','D5CFB7',INK,1.4)
    p('M 462 272 Q 457 244 475 230 Q 488 220 498 224 L 495 242 L 485 252 L 482 264 L 477 274 L 474 267 L 468 281 L 465 289 Z','M 481 263 Q 486 218 515 212 L 523 213 L 512 226 L 514 245 L 505 254 L 485 268 Z','A49B83',None,0)
    for a,b in [
        ('M 477 235 Q 471 247 474 262','M 502 221 Q 496 233 495 247'),
        ('M 488 230 Q 485 245 489 259','M 515 219 Q 508 232 516 244'),
        ('M 501 229 Q 511 242 501 255','M 532 218 Q 523 228 528 241'),
        ('M 515 230 Q 519 247 515 260','M 548 225 Q 535 233 544 247'),
        ('M 527 236 Q 525 250 531 263','M 561 234 Q 551 240 559 256'),
        ('M 537 246 L 540 265','M 574 249 Q 567 260 575 274')]:line(a,b,'7E775F',.75)
    line('M 486 277 Q 492 273 502 279','M 487 264 Q 497 259 508 267','8A795E',2.2)
    line('M 519 277 Q 528 271 535 279','M 511 263 Q 523 261 533 270','8A795E',2)
    p('M 485 285 Q 494 277 503 286 Q 495 293 486 289 Z','M 481 276 Q 494 268 503 278 Q 493 286 483 280 Z','FAF3E2',INK,.8)
    p('M 518 284 Q 527 277 535 284 L 534 290 Q 526 291 518 287 Z','M 510 276 Q 521 267 532 276 Q 520 286 511 280 Z','FAF3E2',INK,.8)
    for x0,y0,x1,y1 in [(495,286,494,276),(529,285,521,274)]:
        x,y=lerp(x0,x1,t),lerp(y0,y1,t);d.ellipse(x,y,2.1,3.3,'5C7787',INK,.4,n=36);d.ellipse(x+.3,y,1.0,2.4,INK,None,n=24);d.ellipse(x-.5,y-1.3,.6,.6,'FFFFFF',None,n=16)
    line('M 508 287 L 505 304 L 500 309 Q 504 313 510 311 L 518 314','M 498 278 L 489 292 L 480 300 Q 479 307 486 307 L 491 306',INK,.85)
    line('M 498 310 Q 491 314 490 322 M 522 312 L 527 323','M 480 307 Q 469 309 465 316 M 500 306 Q 500 316 495 322','827080',.85)
    p('M 502 328 Q 511 324 520 328 L 523 333 Q 512 330 501 333 Z','M 470 311 Q 480 304 494 308 Q 490 323 478 326 Q 468 326 468 318 Z','4B303E',INK,.7)
    p('M 503 328 Q 512 326 520 329 L 518 331 L 504 330 Z','M 471 312 Q 481 307 491 309 L 489 313 Q 480 312 471 315 Z','F3E8D5',None,0)
    line('M 505 339 Q 512 340 518 338','M 475 338 Q 487 342 500 335','8D7B87',.75)
    p('M 466 285 Q 460 284 461 295 Q 462 304 467 307 L 470 301 L 469 291 Z','M 574 303 Q 581 299 578 314 Q 575 324 569 326 L 568 318 Z','C5B7C6',INK,.8)
    line('M 464 291 L 466 299','M 573 309 L 572 319','8B7A8C',.7)
    p('M 482 291 Q 479 294 481 297 Q 484 298 484 294 Z','M 540 297 Q 537 303 540 305 Q 543 305 542 302 Z','E1DDE1','6F6378',.5)
    line('M 540 268 L 538 321','M 587 272 Q 582 306 569 331','CFE6EC',1.8)

def smile_actor(d,f):
    t=ease((f-1919)/25);s=lerp(1,1.36,t);cx,cy=lerp(392,445,t),lerp(241,183,t)
    p=Draw(d.c,cx,cy,s)
    # The white flag remains behind the neck/head through the camera push.
    p.path('M -130 131 L -65 144 L -74 221 L -139 210 Z','E4E1D5',INK,1.1)
    p.path('M -132 153 L -68 171 L -71 187 L -135 171 Z','D9A942',None)
    p.path('M -29 158 L -20 188 Q -27 197 -48 204 Q -77 220 -89 263 L -102 334 L 236 334 Q 213 259 180 229 L 119 211 Q 80 197 68 165 Z','DED9E5',INK,5)
    p.path('M 43 162 L 68 166 Q 80 198 119 211 L 178 229 Q 209 257 235 334 L 199 334 L 171 264 L 147 241 L 103 224 L 65 208 L 55 186 Z','B1A9C1',None)
    p.path('M -29 160 L -20 188 L -32 200 Q -55 212 -65 238 L -83 287 L -86 334 L -101 334 L -89 263 Q -77 220 -48 204 Q -28 197 -20 188 Z','B6AFC4',None)
    p.line('M -53 219 L -24 232 M -2 240 Q 23 231 50 239 M 126 255 L 125 300','8D83A4',2.4)
    p.path('M 138 264 Q 168 255 195 274 L 204 301 Q 174 283 140 293 Z','9B98A4',INK,3)
    for j in range(7):p.line([(144+j*7,269+j*.7),(146+j*7,284+j*.8)],'625A70',2.5)
    p.ellipse(0,0,167,163,'DEDCE6',None,n=144)
    p.path(ellipse_clipped('M 85 -140 C 144 -114 169 -60 170 -8 C 175 76 116 136 42 158 C -36 180 -98 150 -133 108 C -62 152 43 151 94 87 C 146 18 149 -65 85 -140 Z',166.4,162.4),'A6A0BA',None)
    p.ellipse(0,0,167,163,None,INK,5.5,n=144)
    arc(p,0,0,163,159,-3.03,-1.53,'F8DFB4',3.0)
    p.line('M -11 -166 C -10 -198 -15 -218 -37 -226 C -63 -238 -82 -220 -77 -199 C -73 -179 -49 -178 -36 -187 C -22 -198 -36 -216 -49 -206',INK,8)
    p.ellipse(-49,-206,4,4,INK,None,n=24)
    # Eye placement compresses toward the left as the face turns into its smirk.
    q=Draw(d.c,cx-35*t*s,cy,s*lerp(1,.80,t),s)
    q.line([(-137,-75),(-106,-73)],INK,6)
    by=lerp(-75,-97,t);q.line([(-59,by),(-31,by-3),(-2,by-2)],INK,7)
    q.ellipse(-137,-75,3,3,INK,None,n=20);q.ellipse(-106,-73,3,3,INK,None,n=20)
    q.ellipse(-59,by,3.5,3.5,INK,None,n=20);q.ellipse(-2,by-2,3.5,3.5,INK,None,n=20)
    morph(q,'M -139 -42 L -113 -35 L -118 -14 Q -121 -4 -127 -8 Q -134 -11 -135 -31 Z','M -139 -32 L -113 -36 L -118 -8 Q -123 5 -130 -1 Q -137 -6 -138 -24 Z',t,INK,None)
    morph(q,'M -48 -36 L -8 -43 L -13 -12 Q -19 2 -31 -1 Q -44 -3 -46 -22 Z','M -48 -34 L -8 -30 L -13 -8 Q -19 6 -31 1 Q -44 -2 -46 -19 Z',t,INK,None)
    morph(q,'M -139 -43 L -113 -36','M -139 -32 L -113 -36',t,None,INK,5.3,False)
    morph(q,'M -48 -36 L -8 -43','M -48 -34 L -8 -30',t,None,INK,5.3,False)
    mx=lerp(-90,-111,t);ex=lerp(-62,-75,t);my=lerp(35,42,t);ey=lerp(35,25,t)
    p.line(f'M {mx} {my} Q {lerp(-76,-88,t)} {lerp(35,53,t)} {ex} {ey}',INK,6)
    p.ellipse(mx,my,3,3,INK,None,n=24);p.ellipse(ex,ey,3,3,INK,None,n=24)
    if t>.3:p.ellipse(-73,50,2.2*min(1,(t-.3)/.4),2.2*min(1,(t-.3)/.4),INK,None,n=20)

def arching_hero(d):
    # A reusable arched view, in the source1906 design coordinates.
    d.path('M 423 178 Q 446 173 462 185 L 471 204 L 454 232 L 428 214 Z','B78A2A',INK,1.1)
    d.path('M 431 184 L 455 181 L 462 190 L 450 219 L 439 216 Z','E6BB4D',None)
    d.path('M 443 228 L 456 237 L 450 263 L 436 286 L 438 296 L 429 307 L 420 303 L 417 293 L 429 277 L 436 257 Z','D2CFDF',INK,1.2)
    d.path('M 443 238 L 449 242 L 441 268 L 429 291 L 429 301 L 421 300 L 422 291 L 432 274 Z','8C8AA5',None)
    d.path('M 454 228 L 468 235 Q 483 254 503 279 L 505 291 L 486 315 L 476 329 L 462 324 L 461 317 L 480 291 L 480 283 L 459 264 L 450 251 Z','F1EDE7',INK,1.2)
    d.path('M 464 240 L 477 255 L 490 280 L 490 292 L 471 319 L 479 323 L 500 291 L 498 282 L 478 252 Z','B0AAC3',None)
    d.line('M 428 285 L 437 293 M 478 305 L 489 312',GOLD,2.3)
    d.path('M 421 296 L 430 298 L 435 304 L 431 309 L 419 306 L 415 301 Z','F1ECE4',INK,1)
    d.path('M 463 316 L 470 316 L 478 322 L 483 328 L 478 333 L 464 329 L 458 323 Z','F1ECE4',INK,1)
    d.line('M 416 303 L 429 307 M 461 324 L 478 331','9B97AD',.8)
    d.path('M 383 170 Q 399 167 412 181 L 433 185 L 449 194 L 461 217 L 447 232 L 421 216 L 395 207 L 381 194 Z','EDEAE2',INK,1.2)
    d.path('M 389 185 L 405 187 L 421 199 L 448 219 L 444 229 L 423 216 L 398 208 L 386 198 Z','B7AFC6',None)
    d.line('M 408 180 L 422 190 L 438 206 L 449 221 M 451 218 L 461 219',GOLD,2)
    d.path('M 395 181 Q 378 177 360 188 L 334 208 L 321 214 L 324 221 L 352 212 L 375 203 L 406 201 Z','E4E0E9',INK,1)
    d.path('M 358 192 L 340 209 L 327 216 L 330 219 L 354 211 L 375 202 L 382 192 Z','B7AFC7',None)
    d.path('M 322 213 L 318 216 L 311 218 L 309 225 L 312 231 L 316 230 L 318 225 L 324 221 Z','D6C8C8',INK,.8)
    d.line('M 312 220 L 315 225 M 315 218 L 318 223 M 318 217 L 322 220',INK,.45)
    d.path('M 376 180 L 372 175 L 371 169 L 376 166 L 382 167 L 386 164 L 391 167 L 394 179 L 385 184 Z','DCCBC6',INK,.7)
    d.path('M 371 172 Q 368 165 374 165 L 379 168 L 384 164 Q 389 163 392 168 L 393 174 L 389 170 L 386 172 L 382 169 L 379 172 L 376 168 L 373 174 Z','D7CEAE',INK,.55)
    d.line('M 378 176 L 383 178 M 386 175 L 389 176','6A5662',.55)
    d.ellipse(391,183,18,12,None,'9C8D50',.7,angle=.4,n=60)
    d.line('M 389 191 L 397 194 L 404 194','8E899F',.8)

def front_flying_hero(d):
    d.path('M -9 -15 Q -14 -19 -14 -26 Q -13 -35 -5 -35 Q 5 -35 6 -27 L 4 -18 L -2 -14 Z','D6CCC3',INK,1)
    d.path('M -13 -28 Q -13 -36 -6 -36 Q 3 -37 6 -30 L 4 -25 L 0 -30 L -5 -26 L -8 -30 L -12 -25 Z','D7CFAE',INK,.8)
    d.path('M -9 -15 L 4 -16 L 12 -9 L 8 11 L -6 13 L -13 -7 Z','EAE6E6',INK,1)
    d.path('M -11 -9 L -18 -6 L -27 0 L -35 5 L -32 9 L -20 4 L -7 -3 Z','E1DDE5',INK,.8)
    d.path('M 8 -10 L 17 -3 L 27 4 L 32 12 L 28 14 L 23 8 L 9 2 L 5 -2 Z','E1DDE5',INK,.8)
    d.path('M -6 12 L -5 25 L -1 31 L 3 29 L 1 13 Z','E7E2E8',INK,.8)
    d.path('M 1 12 L 6 25 L 7 31 L 11 30 L 10 22 L 8 10 Z','C4BDD3',INK,.8)
    d.path('M -7 3 L 1 8 L 7 32 L 2 36 L -3 33 Z','B78D30',INK,.8)
    d.line('M -5 -7 L 3 -6 M -5 11 L 8 10',GOLD,1.2)
