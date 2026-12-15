"""Native costumes, articulated arms and exact-cut acting for bridge854..1140."""
import math
from native import halo
from drawing import Actor,star,INK,FINE,SUIT,SHADE,GOLD,GOLD_LIGHT
from common import pose,clamp,lerp,ease,keyed,ArtAdapter,morph
from heads import hero_head,receiver_head,FACE,FACESH
from receiver_body import receiver_body

def hanging_hand(d):
    d.path('M -14 -3 L 13 -3 L 13 29 L 17 41 L 15 52 L 10 61 L 7 61 L 7 49 L 5 65 L 1 69 L -2 68 L -2 51 L -4 68 L -8 70 L -11 67 L -10 50 L -14 64 L -18 65 L -20 61 L -17 44 L -24 51 L -27 48 L -24 38 L -17 29 Z',FACE,INK,2.4)
    d.path('M -15 3 L -8 3 L -8 32 L -12 45 L -17 61 L -19 62 L -17 44 L -23 49 L -24 47 L -20 36 L -16 27 Z',FACESH,None)
    for p in ['M -7 38 L -9 51','M 0 39 L -1 53','M 7 37 L 6 49']:d.line(p,'8E6350',1)

def gesture_hand(d):
    # Wrist anchored at (0,0); palm and each of five fingers stay distinct.
    d.path('M -4 -18 Q 16 -10 24 -24 L 28 -43 L 28 -66 Q 30 -75 36 -70 L 39 -59 L 39 -43 Q 43 -29 49 -34 L 80 -61 L 92 -73 Q 98 -78 102 -72 Q 104 -68 99 -63 L 76 -40 L 104 -63 Q 111 -70 116 -64 Q 119 -59 112 -54 L 86 -30 L 112 -49 Q 120 -54 123 -48 Q 125 -44 118 -39 L 92 -19 L 111 -31 Q 118 -34 120 -29 Q 123 -24 115 -20 L 96 -6 L 74 9 L 48 22 L 28 28 L -3 28 Z',FACE,INK,3.2)
    d.path('M 0 -15 Q 17 -6 26 -24 L 28 -44 L 28 -65 Q 31 -70 33 -66 L 35 -40 Q 33 -17 23 -9 L 16 -5 L 1 -4 Z',FACESH,None)
    d.path('M 113 -24 Q 99 -13 88 -6 L 65 12 L 45 23 L 26 27 L 23 21 L 51 12 L 75 0 L 93 -13 Z','D39B64',None)
    for p in ['M 50 -34 Q 58 -42 76 -55','M 60 -20 L 85 -44','M 67 -9 L 93 -29','M 39 -43 L 43 -31']:
        d.line(p,'8D604B',1.2)
    for x,y in [(34,-64),(96,-68),(111,-60),(117,-44),(115,-26)]:d.ellipse(x,y,2.2,3.8,'E7BD8B','A57451',.65,angle=.65,n=20)

def sleeve(d,shoulder,elbow,wrist,upper=34,lower=24):
    # A broad tailored sleeve with biceps, elbow plane and tapered wrist.
    sx,sy=shoulder;ex,ey=elbow;wx,wy=wrist
    def normal(a,b,w):
        dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy) or 1
        return -dy/l*w,dx/l*w
    ns=normal(shoulder,elbow,upper);ne=normal(shoulder,wrist,lower*1.2);nw=normal(elbow,wrist,lower*.72)
    pts=[(sx+ns[0],sy+ns[1]),(ex+ne[0],ey+ne[1]),(wx+nw[0],wy+nw[1]),(wx-nw[0],wy-nw[1]),(ex-ne[0],ey-ne[1]),(sx-ns[0],sy-ns[1])]
    a,b,c,e,f,g=pts
    path=f'M {a[0]} {a[1]} Q {sx+ns[0]*1.4} {sy+ns[1]*1.4} {b[0]} {b[1]} Q {ex+ne[0]*1.3} {ey+ne[1]*1.3} {c[0]} {c[1]} L {e[0]} {e[1]} Q {ex-ne[0]*.5} {ey-ne[1]*.5} {f[0]} {f[1]} Q {sx-ns[0]*1.4} {sy-ns[1]*1.4} {g[0]} {g[1]} Q {sx} {sy-upper} {a[0]} {a[1]} Z'
    d.path(path,SUIT,INK,2.8)
    d.path([a,b,c,(wx+nw[0]*.15,wy+nw[1]*.15),(ex+ne[0]*.1,ey+ne[1]*.1),(sx+ns[0]*.28,sy+ns[1]*.28)],SHADE,None)
    d.line([(sx+ns[0]*.63,sy+ns[1]*.63),(ex+ne[0]*.63,ey+ne[1]*.63),(wx+nw[0]*.65,wy+nw[1]*.65)],GOLD,2.2)
    d.line([(ex-ne[0]*.65,ey-ne[1]*.65),(ex+ne[0]*.3,ey+ne[1]*.3)],FINE,.9)
    dx=wx-ex;dy=wy-ey;ll=math.hypot(dx,dy) or 1;ux=dx/ll;uy=dy/ll
    d.path([(wx+nw[0],wy+nw[1]),(wx-nw[0],wy-nw[1]),(wx-nw[0]+ux*8,wy-nw[1]+uy*8),(wx+nw[0]+ux*8,wy+nw[1]+uy*8)],GOLD,INK,1.7)

def speech_body(d):
    # Complete clothing mass for the settled final camera at frame915.
    d.path('M 419 467 Q 495 485 568 466 L 590 533 L 578 633 L 540 735 L 502 730 L 517 620 L 506 547 L 483 646 L 450 741 L 408 739 L 421 641 L 404 547 Z',SUIT,INK,3)
    d.path('M 422 478 L 449 489 L 440 541 L 455 569 L 439 648 L 422 734 L 409 737 L 421 642 L 404 546 Z',SHADE,None)
    d.path('M 504 548 L 529 544 L 539 638 L 527 732 L 502 731 L 517 621 Z',SHADE,None)
    d.line('M 574 491 Q 590 538 573 617 L 547 699',GOLD,2)
    d.line('M 412 529 Q 438 548 461 551',FINE,.8);d.line('M 526 551 Q 548 549 568 533',FINE,.8)
    # Far sleeve: the same cuff and hand persist during the camera push.
    d.path('M 604 236 Q 633 228 648 256 L 672 310 L 713 382 Q 735 403 730 433 L 717 492 L 674 494 L 657 456 L 655 414 L 627 385 L 601 347 Q 573 310 584 271 Z',SUIT,INK,3)
    d.path('M 611 238 Q 635 240 645 269 L 664 317 L 699 380 L 718 409 L 713 420 L 685 414 L 663 393 L 630 366 L 611 338 L 600 292 Z',SHADE,None)
    d.path('M 656 418 L 681 418 L 688 493 L 674 492 L 659 456 Z',SHADE,None)
    d.line('M 642 276 L 657 315 L 703 392 Q 722 418 711 460 L 704 485',GOLD,2.2)
    d.line('M 662 417 L 704 414',FINE,.8)
    d.path('M 675 486 Q 697 479 719 487 L 717 500 Q 696 493 678 501 Z',GOLD,INK,1.7)
    hanging_hand(pose(d,698,500,1.02,0))
    # Torso with continuous waist seams, tailored chest and collar shadow.
    d.path('M 403 237 Q 432 221 488 223 L 579 231 L 614 253 L 616 301 L 610 353 L 573 424 L 568 468 Q 498 490 419 466 L 424 408 L 421 359 L 403 312 L 390 269 Z',SUIT,INK,3.1)
    d.path('M 408 241 L 433 243 L 443 271 L 439 319 L 446 378 L 432 428 L 430 469 L 419 466 L 424 408 L 421 359 L 403 312 L 393 269 Z',SHADE,None)
    d.path('M 570 233 L 608 249 L 614 273 L 611 303 L 592 294 L 578 265 Z','B5AFC2',None)
    d.path('M 607 333 L 614 343 L 574 426 L 568 469 L 548 475 L 560 422 Z','CEBC9F',None)
    d.line('M 441 303 L 464 357 L 454 397 L 453 474',GOLD,3.4)
    d.line('M 576 298 L 551 344 L 542 379 L 546 420 L 535 479',GOLD,3)
    d.line('M 463 401 Q 480 411 491 409',FINE,.85);d.line('M 510 410 Q 534 415 552 399',FINE,.85)
    star(d,495,380,1.28,-.08)
    d.path('M 420 465 Q 492 482 568 466 L 566 487 Q 490 510 423 488 Z',GOLD,INK,2.7)
    d.path('M 421 466 Q 438 475 453 475 L 457 496 L 425 488 Z','986623',None)
    d.ellipse(495,489,12.8,6.7,'E7B757','6E4C29',1.3)

def speech_collar(d):
    d.path('M 466 198 Q 453 211 424 224 Q 405 234 405 247 Q 410 271 504 277 L 505 229 Q 484 224 466 198 Z',SUIT,INK,2.5)
    d.path('M 466 199 L 449 216 L 423 229 L 408 246 Q 408 257 442 267 L 475 232 L 501 227 Z',SHADE,None)
    d.path('M 511 229 L 512 277 Q 590 281 608 259 Q 615 250 598 237 L 559 213 L 551 198 Q 539 221 511 229 Z',SUIT,INK,2.5)
    d.line('M 470 210 Q 481 222 501 228',GOLD,2.2);d.line('M 516 230 Q 536 230 551 220',GOLD,2.1)

def hero_speech(c,frame):
    t=ease((frame-854)/61)
    def bodywarp(x,y):
        yy=keyed(y,[(190,168),(235,190),(300,233),(350,270),(420,310),(470,337),(500,357),(600,447),(740,574)])
        return (lerp(496+(x-500)*.59,x,t),lerp(yy,y,t))
    d=Actor(c,warp=bodywarp)
    hx=lerp(492,513,t);hy=lerp(140,138,t);hs=lerp(.32,.50,t)
    halo(c,lerp(503,513,t),lerp(116,125,t),lerp(56,91,t),lerp(57,95,t),lerp(-.12,0,t),1.15)
    speech_body(d)
    # Head tilts up before the hand reaches the chest.
    down=1-ease((frame-854)/23)
    mouth=keyed(frame,[(854,.05),(861,.45),(867,.15),(873,.7),(879,.2),(885,.7),(891,.2),(899,.55),(907,.35),(915,.8)])
    closed=keyed(frame,[(854,.65),(866,.15),(878,.05),(888,.25),(899,.7),(905,1),(915,1)])
    hero_head(pose(c,hx,hy,hs,0,(500,150)),down=down,expression='speech' if frame>859 else 'rest',mouth=mouth,closed=closed)
    speech_collar(d)
    # The foreground left arm changes shoulder, elbow and wrist landmarks.
    u=ease((frame-865)/35)
    shoulder=(lerp(421,390,t),lerp(205,268,t))
    elbow=(lerp(367,372,u),lerp(279,432,u))
    wrist=(lerp(373,480,u),lerp(333,420,u))
    fore=Actor(c)
    morph(fore,'M 441 190 Q 413 171 399 197 L 352 262 Q 342 278 349 302 L 356 337 L 384 338 L 394 285 Q 423 264 442 232 Z',
          'M 401 239 Q 370 222 354 242 Q 343 258 349 313 L 349 383 Q 344 424 359 444 Q 376 466 410 463 L 477 450 L 474 402 L 414 393 Q 416 349 422 310 L 432 271 Z',u,SUIT,INK,3)
    morph(fore,'M 405 190 Q 415 181 429 187 L 408 222 L 361 273 Q 350 289 359 311 L 364 334 L 355 336 L 348 302 Q 342 278 352 262 Z',
          'M 370 234 Q 355 245 353 270 L 357 385 Q 352 422 365 442 Q 384 460 407 455 L 475 444 L 474 450 L 410 463 Q 376 466 359 444 Q 344 424 349 383 L 349 313 Q 343 258 354 242 Z',u,SHADE,None,0)
    morph(fore,'M 410 204 L 365 271 Q 348 286 361 322 L 364 335',
          'M 380 292 L 375 391 Q 370 431 391 436 L 472 437',u,None,GOLD,2.1,False)
    # Cuff and palm follow the same wrist, with a continuous finger opening.
    wc=pose(c,wrist[0]+3,wrist[1]+5,lerp(.80,.95,u))
    wc.path('M -19 -5 Q 0 -12 19 -5 L 18 3 Q 0 -4 -18 3 Z',GOLD,INK,1.5)
    hang='M -14 -3 L 13 -3 L 13 29 L 17 41 L 15 52 L 10 61 L 7 61 L 7 49 L 5 65 L 1 69 L -2 68 L -2 51 L -4 68 L -8 70 L -11 67 L -10 50 L -14 64 L -18 65 L -20 61 L -17 44 L -24 51 L -27 48 L -24 38 L -17 29 Z'
    gest='M -4 -18 Q 16 -10 24 -24 L 28 -43 L 28 -66 Q 30 -75 36 -70 L 39 -59 L 39 -43 Q 43 -29 49 -34 L 80 -61 L 92 -73 Q 98 -78 102 -72 Q 104 -68 99 -63 L 76 -40 L 104 -63 Q 111 -70 116 -64 Q 119 -59 112 -54 L 86 -30 L 112 -49 Q 120 -54 123 -48 Q 125 -44 118 -39 L 92 -19 L 111 -31 Q 118 -34 120 -29 Q 123 -24 115 -20 L 96 -6 L 74 9 L 48 22 L 28 28 L -3 28 Z'
    morph(wc,hang,gest,u,FACE,INK,2.8)
    morph(wc,'M -15 3 L -8 3 L -8 32 L -12 45 L -17 61 L -19 62 L -17 44 L -23 49 L -24 47 L -20 36 L -16 27 Z',
          'M 0 -15 Q 17 -6 26 -24 L 28 -44 L 28 -65 Q 31 -70 33 -66 L 35 -40 Q 33 -17 23 -9 L 16 -5 L 1 -4 Z',u,FACESH,None,0)
    for a,b in [('M -7 38 L -9 51','M 50 -34 Q 58 -42 76 -55'),('M 0 39 L -1 53','M 60 -20 L 85 -44'),('M 7 37 L 6 49','M 67 -9 L 93 -29')]:morph(wc,a,b,u,None,'8D604B',1.1,False)

def hero_close(c,f):
    # Exact decoded996 is frontal;997 cuts to the side drawing in the source.
    u=0 if f<=996 else 1
    x=keyed(f,[(985,506),(995,475),(996,483),(997,609),(1006,715)])
    y=keyed(f,[(985,150),(995,225),(996,228),(997,271),(1006,260)])
    hs=keyed(f,[(985,1),(996,1),(997,.90),(1006,1)])
    # Shoulders slide with the torso; the head turns around the neck separately.
    bodyx=keyed(f,[(985,500),(995,465),(996,468),(997,480),(1006,558)])
    bodyy=keyed(f,[(985,0),(995,72),(996,75),(997,92),(1006,92)])
    d=pose(c,bodyx,bodyy,1,0,(500,0))
    halo(c,lerp(x+4,x-90,u),lerp(y-9,y-74,u),185,202,lerp(0,.48,u),2.8)
    d.path('M 111 571 Q 145 439 218 383 Q 269 343 339 368 L 424 294 L 561 305 L 646 383 Q 720 365 764 410 Q 799 451 818 574 Z',SUIT,INK,4.3)
    d.path('M 139 539 Q 194 411 242 385 Q 283 357 334 368 L 364 403 Q 277 393 247 473 L 210 567 Z',SHADE,None)
    d.path('M 676 385 Q 744 384 774 436 L 805 538 L 780 562 L 739 450 Z','B2ADC0',None)
    d.line('M 219 415 Q 194 454 172 521',GOLD,4.1)
    d.line('M 373 383 Q 465 438 515 519',GOLD,4.1)
    d.line('M 660 402 Q 723 435 710 513',GOLD,3.7)
    hero_head(pose(c,x,y,hs,0,(500,150)),turn=u,expression='grin')
    # Collar endpoints follow the neck, keeping the side turn connected.
    col=pose(c,bodyx,bodyy,1,0,(500,0))
    col.path('M 428 289 L 526 303 L 566 386 L 337 383 Q 391 346 405 309 Z',SUIT,INK,3.1)
    col.path('M 428 291 L 450 299 L 377 381 L 339 382 Q 389 348 405 309 Z',SHADE,None)
    col.path('M 553 307 L 585 312 Q 611 365 676 397 L 579 387 Z',SUIT,INK,3)
    col.line('M 410 307 L 443 304',GOLD,3.1);col.line('M 459 309 L 516 311',GOLD,2.5);col.line('M 560 313 L 582 316',GOLD,2.6)

def receiver_legs(d,phase=0):
    # Trouser knees and bare feet are articulated under the copied pocket pose.
    for side in (1,-1):
        x=584 if side<0 else 674
        k=math.sin(phase+(0 if side<0 else math.pi));hipy=670
        knee=(x+12*k,825-18*max(0,k));ankle=(x+24*k,1008-48*max(0,-k))
        d.path(f'M {x-37} {hipy} L {x+36} {hipy} Q {x+24} 761 {knee[0]+24} {knee[1]} L {ankle[0]+20} {ankle[1]} Q {ankle[0]} {ankle[1]+9} {ankle[0]-21} {ankle[1]} L {knee[0]-27} {knee[1]} Z','817D7F',INK,4)
        d.path(f'M {x-34} 692 L {x-17} 695 L {knee[0]-8} {knee[1]} L {ankle[0]-6} {ankle[1]} L {ankle[0]-19} {ankle[1]} L {knee[0]-26} {knee[1]} Z','AFA19B',None)
        d.line(f'M {knee[0]-22} {knee[1]-5} L {knee[0]+11} {knee[1]+3} L {knee[0]-9} {knee[1]+12}',FINE,2.1)
        d.line(f'M {x-34} 705 L {knee[0]-25} {knee[1]} L {ankle[0]-19} {ankle[1]}','F1BE7C',2)
        d.path(f'M {ankle[0]-17} {ankle[1]+1} L {ankle[0]+14} {ankle[1]+1} L {ankle[0]+18} {ankle[1]+29} L {ankle[0]+27} {ankle[1]+40} Q {ankle[0]+4} {ankle[1]+49} {ankle[0]-26} {ankle[1]+40} L {ankle[0]-14} {ankle[1]+22} Z','DED5D5',INK,3)
        d.line(f'M {ankle[0]-14} {ankle[1]+4} L {ankle[0]-11} {ankle[1]+26} L {ankle[0]-24} {ankle[1]+39}','F6C385',2.1)

def protagonist(c,f):
    if 946<=f<=984:
        t=ease((f-946)/38);s=lerp(.208,.315,t)
        d=pose(c,lerp(480,478,t),lerp(189,178,t),s,0,(644,313))
        receiver_legs(d,(f-946)*.18+1.2)
        receiver_body(ArtAdapter(d),full=True);receiver_head(d)
    elif 1007<=f<=1033:
        t=ease((f-1020)/13);x=lerp(450,517,t);y=lerp(306,307,t)
        d=pose(c,x,y,lerp(1.32,1.37,t),lerp(-.035,.055,t),(644,313))
        receiver_body(ArtAdapter(d));receiver_head(d,closed=ease((f-1021)/4))
    elif 1094<=f<=1109:
        t=ease((f-1094)/15);d=pose(c,lerp(487,482,t),lerp(184,174,t),1.065,lerp(-.07,-.035,t),(644,313))
        receiver_body(ArtAdapter(d));receiver_head(d,closed=ease((f-1100)/4),turn=.55)
        if f>=1107:
            d.ellipse(756,463,8,4.4,'A5A2AF',None,n=32);d.ellipse(753,461,4,2,'F3DDA7',None,n=20)

def draw_actors(c,f):
    if 854<=f<=915:hero_speech(c,f)
    elif 985<=f<=1006:hero_close(c,f)
    elif 946<=f<=984 or 1007<=f<=1033 or 1094<=f<=1109:protagonist(c,f)

