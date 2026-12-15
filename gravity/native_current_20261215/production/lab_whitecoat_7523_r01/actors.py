"""Gray-haired clinician, observed gesture and native scan diagram."""
import importlib.util,math,random
from pathlib import Path
HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('whitecoat_environment',HERE/'environment.py');W=importlib.util.module_from_spec(sp);sp.loader.exec_module(W)
E=W.E;INK='#292839';SKIN='#d5b5a3'

def keyed(keys,f):
    if f<=keys[0][0]:return keys[0][1]
    for a,b in zip(keys,keys[1:]):
        if f<=b[0]:
            t=(f-a[0])/(b[0]-a[0]);return a[1]*(1-t)+b[1]*t
    return keys[-1][1]

def resample(points,count=100):
    pts=E.lib.path(points) if isinstance(points,str) else list(points);edges=[];length=0
    for a,b in zip(pts,pts[1:]+pts[:1]):
        dist=math.dist(a,b);edges.append((length,length+dist,a,b));length+=dist
    result=[]
    for i in range(count):
        pos=i*length/count
        for lo,hi,a,b in edges:
            if pos<=hi:
                t=(pos-lo)/max(1e-6,hi-lo);result.append((a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t));break
    return result

DOWN='M501 279 Q483 284 484 312 L482 382 L478 464 L482 551 L508 552 L514 486 L529 414 L535 344 L531 294 Z'
UP='M500 278 Q485 277 473 289 L443 328 L402 375 L369 416 Q362 430 375 442 Q389 459 410 456 L485 441 Q503 438 508 423 L499 392 L414 395 L455 356 L530 316 L530 288 Z'
END='M500 278 Q480 279 470 295 L431 346 L381 412 Q365 430 376 443 L467 511 Q483 522 496 511 L511 496 L492 477 L418 427 L460 377 L530 319 L529 289 Z'
RAISED_HAND='M495 398 Q499 389 503 393 L505 412 L507 409 L508 389 Q512 383 515 389 L514 408 L518 404 L520 386 L521 375 Q517 372 521 367 Q526 362 529 368 L530 376 L526 385 L526 401 Q531 408 525 415 L513 422 Q501 425 496 416 Z'

def build(frame):
    p=E.Draw('WHITECOAT_NATIVE_CLINICIAN');d=W.Painter(p,frame)
    raised=keyed([(7523,0),(7549,0),(7550,.43),(7551,.79),(7552,.97),(7553,1),(7628,1),(7629,.92),(7630,.63),(7631,.22)],frame)
    late=max(0,min(1,(frame-7628)/3))
    # Coat torso preserves the strong diagonal source shadow and small seams.
    d.shape('M556 259 L538 267 L520 268 L509 278 L495 282 L507 342 L522 411 L536 492 L524 570 L678 570 L659 501 L659 427 L679 351 L696 284 L677 271 L654 268 L639 258 Z','#dbe1eb',2,INK,2)
    d.shape('M536 280 Q529 326 552 354 Q577 382 617 395 Q640 400 630 411 Q616 425 588 432 L549 442 L534 496 L519 389 L514 344 Z','#64627f',2.2,None)
    d.shape('M570 271 Q576 300 599 302 Q619 299 630 276 Z','#3e465d',2.4,None)
    d.line('M599 301 L599 529','#8b92a1',.9,2.6)
    for y in [301,357,413,471]:d.ellipse(599,y,1.7,2.1,'#788595',2.7,n=24)
    d.line('M532 289 L526 307 M650 275 L656 295 M537 475 L535 501','#515366',1.1,2.8)
    # The near arm holds the clipboard throughout the shot.
    d.shape('M671 272 Q687 272 701 284 L713 317 L727 379 L742 454 Q748 468 736 478 L665 520 L640 533 L636 504 L689 465 L674 413 L657 359 L648 322 Q645 303 652 293 Z','#dde3ec',3,INK,2)
    d.shape('M654 294 Q662 295 669 315 L680 350 L698 406 L706 445 L689 444 L674 408 L659 366 L649 334 Q641 309 654 294 Z','#62617d',3.2,None)
    d.line('M696 326 L698 358 M684 463 L694 455 L690 467 M655 507 L668 497','#616576',1.1,3.4)
    # The left elbow and wrist follow the actual short raise/lower intervals.
    a=resample(DOWN);b=resample(UP);c=resample(END)
    arm=[(x*(1-raised)+u*raised,y*(1-raised)+v*raised) for (x,y),(u,v) in zip(a,b)]
    if late:arm=[(x*(1-late)+u*late,y*(1-late)+v*late) for (x,y),(u,v) in zip(b,c)]
    d.shape(arm,'#dce3ed',4,INK,2)
    if raised>.75 and late<.6:
        d.shape('M369 416 Q380 426 408 425 L484 416 L489 436 L410 453 Q387 459 375 442 Q367 434 369 416 Z','#5e5d7a',4.1,None)
        d.shape('M484 391 L496 392 Q492 409 502 430 L489 438 Q481 424 481 410 Z','#ebedf1',4.3,None)
        d.line('M403 397 Q427 391 457 393 M456 318 L442 344','#646879',.9,4.4)
    elif not late:
        d.shape('M486 304 Q498 311 500 336 L497 405 L493 463 L482 468 L479 419 L482 356 Z','#65617d',4.1,None,alpha=1-raised)
    # Hand is a separate, anatomically articulated native contour.
    wrist_y=409+(1-raised)*140 if not late else 409+late*86
    wrist_x=511 if not late else 511-late*4
    angle=math.radians((1-raised)*26+late*19)
    def handpt(x,y):
        dx=x-511;dy=y-409;return wrist_x+dx*math.cos(angle)-dy*math.sin(angle),wrist_y+dx*math.sin(angle)+dy*math.cos(angle)
    d.shape([handpt(x,y) for x,y in E.lib.path(RAISED_HAND)],SKIN,5,INK,1.6)
    for path in ['M501 396 L502 409 Q503 415 508 414','M508 391 L509 407 Q508 413 514 414','M519 390 L519 404 Q517 409 521 410','M500 416 Q510 421 520 415','M522 369 L526 372']:
        d.line([handpt(x,y) for x,y in E.lib.path(path)],'#815f65',.9,5.2)
    # Long neck, stiff collar and head use their observed independent contour.
    d.shape('M567 181 L565 224 L579 267 L606 266 L624 223 L622 184 Z',SKIN,6,INK,1.3)
    d.shape('M567 184 L593 198 L592 264 L578 266 L566 224 Z','#775865',6.2,None)
    d.shape('M564 217 L575 242 L592 266 L606 266 L623 218 L633 219 L646 273 L552 273 Z','#e0e5ee',6.4,INK,1.1)
    d.shape('M564 218 L576 242 L592 267 L575 270 L551 271 Z','#626078',6.5,None)
    # Head shifts slightly down relative to the zoom, as in the authored source.
    headshift=8*max(0,min(1,(frame-7523)/108))
    def hp(path):
        pts=E.lib.path(path) if isinstance(path,str) else path;return [(x,y+headshift) for x,y in pts]
    def hs(path,col,z,stroke=INK,width=1.2):d.shape(hp(path),col,z,stroke,width)
    def hl(path,col,width,z):d.line(hp(path),col,width,z)
    hs('M557 105 Q552 68 572 49 Q586 40 601 40 Q622 43 635 59 Q645 76 644 103 L639 133 L558 135 Z','#7c8595',7,INK,1.7)
    hs('M562 85 Q575 72 590 70 Q610 69 636 87 L640 129 Q638 159 628 180 Q620 197 607 205 Q597 212 586 203 Q568 190 559 164 L554 131 Z',SKIN,7.2,INK,1.4)
    hs('M561 79 Q570 100 588 107 L607 115 L619 117 L602 121 L594 137 L594 150 L588 159 L596 174 L608 181 L605 191 L611 193 Q604 207 595 207 Q578 201 566 177 Q557 159 555 135 Z','#715967',7.4,None)
    hs('M558 119 Q549 111 551 128 L552 142 Q553 150 560 148 Z',SKIN,7.6,INK,1.2)
    hs('M642 118 Q649 113 646 133 L645 144 Q642 151 638 146 Z',SKIN,7.6,INK,1.1)
    hl('M555 123 L556 142 M643 122 L642 142','#8d6e74',1,7.7)
    hs('M558 89 Q563 69 578 57 L600 45 Q618 51 631 68 L641 92 L635 86 Q610 68 588 71 Q571 72 558 89 Z','#a4adba',7.8,None)
    hs('M558 102 L554 102 Q555 72 574 52 L597 40 L601 45 Q577 52 565 73 Z','#4d586c',7.9,None)
    hl('M558 100 Q556 70 578 53 L600 41 Q626 49 638 75 L642 103','#292d3c',1.4,8)
    hl('M601 42 L601 51 M601 49 L578 62 M604 51 L628 69 M566 68 L578 57','#4a5366',1.3,8.1)
    hl('M582 94 Q597 90 608 98 M605 107 Q617 104 626 110','#9a7b78',.8,8.2)
    # Brows, lids and pupils preserve both irregular eye shapes and gaze.
    hl('M568 116 Q580 111 591 119','#4a3b48',2.5,8.3)
    hl('M610 115 Q621 109 629 117','#5f4b53',2.0,8.3)
    closed=(7590<=frame<=7593) or (7598<=frame<=7601)
    partial=frame in [7589,7594,7597,7602]
    for side,(x,y) in enumerate([(580,128),(619,128)]):
        if closed:
            hl([(x-10,y),(x-4,y+3),(x+3,y+3),(x+9,y)],'#342c3b',1.5,8.7)
        else:
            h=2.1 if partial else 5
            eye=[(x-11,y-1),(x-5,y-h),(x+4,y-h*.6),(x+10,y),(x+5,y+h),(x-4,y+h*.8)]
            hs(eye,'#d8d6d6',8.5,'#3c303d',.9)
            d.ellipse(x,y+headshift,3.8,h,'#343343',8.6,n=36)
            if not partial:d.ellipse(x-1,y-1+headshift,.9,1.3,'#b6c2d0',8.7,n=20)
            hl([(x-11,y-1),(x-5,y-h),(x+4,y-h*.6),(x+10,y)],'#342b3a',1.6,8.8)
    # Fine single spectacle rim, as seen on the screen-right eye.
    d.ellipse(618,128+headshift,13.4,12.3,None,8.9,'#ad8e7d',.9,n=90)
    hl('M605 125 L599 124 M631 124 L639 122','#967b71',.7,9)
    hs('M598 126 L597 143 L591 156 Q595 162 603 162 L606 158 L601 155 Z','#a1827e',9.1,None)
    hl('M599 128 L596 146 L591 156 Q596 162 604 160','#6d5360',1.1,9.2)
    hl('M607 137 Q606 153 611 169 M618 151 Q615 165 614 174','#ae8d83',.7,9.2)
    hs('M591 180 Q598 176 606 181 L602 184 Q597 186 591 182 Z','#956e73',9.3,None)
    hl('M591 181 Q598 180 605 182','#614553',.8,9.4)
    hl('M593 190 Q599 191 604 190','#ba948a',.9,9.4)
    # Board remains in front of the resting arm; native fingers grip its face.
    d.shape([(552,429),(677,465),(638,549),(501,527)],'#b5a072',11,'#73634e',1.5)
    d.shape([(554,440),(669,473),(639,540),(511,521)],'#d8d9de',11.2,None)
    d.shape([(546,460),(660,491),(638,540),(511,521)],'#5e6172',11.3,None)
    d.shape('M587 500 Q588 494 594 495 Q593 488 600 491 L607 495 Q611 492 615 498 L620 500 L627 506 L634 509 L632 522 L618 522 L608 519 Q599 520 595 516 L588 509 Z',SKIN,12,INK,1.5)
    for path in ['M593 497 Q597 502 602 502 L610 509','M589 501 Q593 508 598 510 L605 514','M594 511 Q601 516 609 516','M600 493 L604 498']:
        d.line(path,'#836067',.9,12.2)
    p.flush();E.material_grain(p,['#dbe1eb','#dde3ec','#dce3ed',SKIN,'#715967'],140,.018)
    return p.objects

FIGURE='M282 540 L280 478 L275 417 L274 351 L271 283 L263 329 L261 361 L252 376 L246 359 L249 291 L251 234 L256 217 L271 201 L298 191 L324 191 L348 199 L362 216 L368 254 L371 319 L376 361 L369 375 L362 365 L357 327 L349 285 L347 350 L345 418 L341 478 L345 539 L331 542 L321 530 L316 457 L311 372 L304 457 L300 528 L292 541 Z'

def diagram(frame):
    if not 7571<=frame<=7623:return []
    p=E.Draw('NATIVE_WHITE_SCAN_DIAGRAM');xshift=-.045*(frame-7581)
    cut=keyed([(7571,537),(7572,513),(7573,482),(7574,445),(7575,400),(7576,350),(7577,302),(7578,248),(7579,192),(7580,146),(7581,132)],frame)
    scan=keyed([(7591,132),(7594,164),(7597,202),(7600,245),(7603,295),(7606,344),(7609,390),(7612,437),(7615,484),(7618,528),(7621,566)],frame)
    if frame>=7591:cut=scan
    shapes=[E.lib.path(FIGURE),[(312+28*math.cos(i*math.tau/100),162+28*math.sin(i*math.tau/100)) for i in range(100)]]
    for points in shapes:
        points=E.PL.geo.clip_half(points,0,-1,-cut)
        if len(points)>=3:p.poly([(x+xshift,y) for x,y in points],'#f1f5fb',18)
    if 7591<=frame<=7623:
        fade=1 if frame<7620 else max(0,(7624-frame)/4)
        for layer in range(14,0,-1):
            alpha=.018*fade;rx=45+layer*2.0;ry=2+layer*.8
            p.ellipse(312+xshift,scan,rx,ry,'#ffe6a4',19+(15-layer)*.002,n=70,alpha=alpha)
        p.poly([(270+xshift,scan-2.6),(354+xshift,scan-2.6),(354+xshift,scan+2.6),(270+xshift,scan+2.6)],'#fff1bb',19.1,alpha=.85*fade)
        for i in range(30):
            birth=7591+i;age=frame-birth
            if not 0<=age<=11:continue
            rng=random.Random(76000+i);x=rng.uniform(248,375)+xshift;y=keyed([(7591,132),(7597,202),(7603,295),(7609,390),(7615,484),(7621,566)],birth)-age*rng.uniform(.8,2.2)
            p.ellipse(x,y,rng.uniform(.8,1.7),rng.uniform(.8,1.8),'#fff9d4',19.2+i*.0001,n=16,alpha=(1-age/12)*fade)
    p.flush();return p.objects
