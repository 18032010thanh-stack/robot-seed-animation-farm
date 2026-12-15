"""Scoped derivative of frozen opening_bridge_r01/heads.py.
Original SHA256 514c0b77a51a2ba15714c2ca04ee2bd8c89471f5ff269bcb0d7c5c3d2a546469 is recorded in source freeze dependencies.
Retains original contour/turn mechanism; adds continuous soft grin and dusk tones.
Hand authored facial views for OPEN_041,044,045,049.

Coordinates describe semantic contours and expression landmarks observed in the
private reference; source pixels are never read by this module.
"""
import math
from drawing import Actor, INK
from common import clamp, lerp, keyed, morph, pose, arc
from native import path_points

FACE='D0A372';FACESH='7E6266';HAIR='BA945D';HAIRSH='54464B'

def hero_head(d,turn=0,down=0,expression='grin',mouth=.5,closed=0):
    turn=clamp(turn)
    if down:
        old=d.warp
        def warp(x,y):
            yy=y+down*keyed(y,[(0,0),(80,64),(150,36),(220,12),(300,0)])
            xx=x-down*12*max(0,1-abs(y-185)/110)
            return old(xx,yy) if old else (xx,yy)
        d=Actor(d.c,d.m,warp)
    def part(a,b,fill,stroke=INK,w=3):morph(d,a,b,turn,fill,stroke,w)
    def line(a,b,color=INK,w=1.4):morph(d,a,b,turn,None,color,w,False)
    part('M 429 253 L 417 315 L 453 354 L 565 349 L 568 272 Z',
         'M 401 114 Q 369 168 353 214 L 331 267 L 445 305 L 468 261 Z',FACESH,INK,3)
    part('M 419 84 C 412 28 442 8 486 6 C 539 0 579 13 593 58 Q 605 88 599 133 L 592 218 Q 590 266 567 285 Q 539 303 499 300 Q 456 301 438 279 Q 422 259 419 220 Z',
         'M 409 95 Q 428 34 480 17 Q 524 13 589 57 L 640 116 L 640 149 L 589 201 L 574 251 Q 572 273 557 273 L 548 269 L 536 285 Q 520 316 488 320 Q 454 321 427 291 Q 388 252 382 201 L 389 151 Z',FACE,INK,4.1)
    part('M 421 87 L 468 89 L 465 168 L 471 214 L 464 258 Q 465 286 481 297 Q 450 294 437 278 Q 423 258 420 214 Z',
         'M 382 143 L 455 146 L 489 155 Q 452 173 453 212 Q 438 260 459 302 L 475 317 Q 444 311 425 289 Q 388 248 381 199 Z',FACESH,None,0)
    part('M 418 87 Q 406 47 427 26 Q 451 -1 492 4 Q 540 -3 572 20 Q 604 44 599 101 L 597 138 L 586 120 L 574 105 L 574 121 L 565 112 L 560 95 L 561 116 L 549 106 L 544 94 L 540 113 L 531 104 L 520 86 L 513 102 L 507 110 L 504 91 L 496 87 L 486 113 L 481 105 L 481 89 L 470 97 L 457 128 L 453 111 L 444 119 L 444 111 L 436 126 L 428 131 L 426 114 L 419 155 Z',
         'M 395 81 Q 426 11 471 -7 Q 502 -20 524 -9 Q 585 14 639 61 Q 664 83 656 108 Q 646 133 607 159 L 599 157 L 618 138 L 578 165 L 569 163 L 590 141 L 552 150 L 536 147 L 559 123 Q 519 141 487 137 L 450 126 Q 409 150 376 147 Z',HAIR,INK,3.2)
    part('M 420 87 Q 410 45 430 26 Q 452 4 491 5 L 491 19 L 479 43 L 474 71 L 459 68 L 448 90 L 437 104 L 428 121 L 420 151 Z',
         'M 395 81 Q 426 11 471 -7 Q 496 -17 511 -11 L 512 66 Q 520 95 494 130 L 467 137 L 451 126 Q 408 151 376 147 Z',HAIRSH,None,0)
    # Irregular strand boundaries; gold side stays visibly separate from shade.
    for a,b in [
        ('M 446 24 Q 430 60 440 102','M 456 12 Q 435 46 420 79'),
        ('M 464 16 Q 447 55 456 94','M 476 3 Q 450 44 452 101'),
        ('M 484 14 Q 492 48 479 80 L 468 103','M 545 15 Q 518 18 519 59 Q 528 91 510 117'),
        ('M 510 13 Q 519 48 506 82','M 568 36 Q 553 60 558 84 Q 560 100 544 120'),
        ('M 536 18 Q 532 47 545 80 L 550 104','M 594 59 Q 601 83 581 108 L 565 134'),
        ('M 555 27 Q 571 52 563 83 L 569 103','M 619 80 Q 617 113 591 132'),
        ('M 576 39 Q 590 70 581 99','M 640 94 Q 646 117 620 136')]:line(a,b,'7D6A43',1.35)
    for a,b in [('M 501 20 Q 494 44 498 70','M 530 31 Q 542 59 535 96'),('M 543 26 Q 551 51 550 70','M 574 68 Q 566 95 566 118'),('M 565 42 L 576 76','M 613 103 Q 609 119 600 129')]:line(a,b,'EED094',2)
    part('M 586 148 Q 595 144 596 158 Q 598 177 588 193 L 585 189 Z',
         'M 418 116 Q 430 111 438 120 Q 440 130 428 138 L 412 154 Q 400 169 395 164 Q 391 150 397 132 Q 403 119 418 116 Z',FACE,INK,2.2)
    line('M 589 154 Q 594 163 589 179','M 400 150 Q 400 130 416 122 Q 427 118 430 125', '885F50',1.6)
    part('M 447 134 Q 467 120 483 132 Q 489 138 483 141 Q 462 136 448 140 Z',
         'M 531 180 Q 555 173 571 187 Q 576 194 569 196 Q 553 186 530 187 Z','9B782F','806238',1)
    if turn<.97:
        part('M 519 134 Q 540 119 559 135 L 559 139 Q 539 135 521 140 Z',
             'M 572 193 L 583 191 L 581 196 L 574 198 Z','9B782F','806238',1)
    eye_open=1-clamp(closed)
    # The far eye compresses smoothly against the side contour on the turn.
    for left in (True,False):
        if not left and turn>=.97:continue
        a=('M 448 153 Q 466 132 486 151 Q 470 172 448 153 Z' if left else 'M 518 151 Q 541 132 559 151 Q 540 169 518 151 Z')
        b=('M 530 185 Q 554 185 565 202 Q 546 215 530 185 Z' if left else 'M 580 195 Q 582 194 584 194 L 582 197 Z')
        if eye_open>.05:
            a=[(xx,(153 if left else 151)+(yy-(153 if left else 151))*eye_open) for xx,yy in path_points(a)]
            b=[(xx,(199 if left else 196)+(yy-(199 if left else 196))*eye_open) for xx,yy in path_points(b)]
            part(a,b,'F5EBD6',INK,1.7*eye_open)
            ex=lerp(467 if left else 540,550 if left else 582,turn)
            ey=lerp(153,199 if left else 196,turn)
            rx=lerp(6.9,6.5 if left else .2,turn)
            d.ellipse(ex,ey,rx,max(.25,7.1*eye_open*(1 if left else 1-turn*.95)),'5F8B93',INK,.8)
            d.ellipse(ex+.2,ey,.49*rx,4.7*eye_open*(1 if left else 1-turn*.95),INK,None)
            d.ellipse(ex-1.8,ey-2.2,max(.15,rx*.28),1.8*eye_open,'FFF4E4',None)
        if closed>.1:
            line('M 449 153 Q 465 160 483 154' if left else 'M 519 152 Q 539 158 557 152',
                 'M 532 191 Q 548 206 561 202' if left else 'M 580 196 L 583 196',INK,2.6*closed)
    line('M 446 147 Q 465 129 485 147','M 531 183 Q 553 183 568 198','785856',2.2)
    if turn<.97:line('M 520 145 Q 540 130 559 146','M 579 193 L 584 193','785856',2.2)
    part('M 495 125 L 502 125 L 500 167 L 498 190 Q 492 207 503 210 L 514 207 L 517 196 Q 526 211 515 214 Q 506 209 496 215 Q 482 215 486 201 L 494 173 Z',
         'M 546 208 Q 532 210 523 218 Q 516 226 530 246 L 540 248 L 548 244 L 542 252 Q 551 267 560 269 L 553 273 Q 542 274 537 264 L 532 257 L 523 256 L 519 249 L 511 237 Q 509 224 518 215 Z',FACESH,None,0)
    line('M 487 196 Q 483 216 496 214 Q 504 211 513 214 Q 522 215 517 197',
         'M 543 245 Q 537 255 549 268 Q 556 272 562 268', '6C493A',2)
    line('M 487 197 Q 474 204 472 218','M 538 247 Q 529 259 515 264','6F4B3F',2.6)
    line('M 520 196 Q 536 205 540 221','M 539 251 L 543 258','6F4B3F',2)
    line('M 444 177 Q 458 192 475 181','M 524 219 Q 528 229 539 230','9A6A52',1.1)
    line('M 527 179 Q 543 189 564 175','M 528 229 Q 530 242 537 245','9A6A52',1.1)
    line('M 539 197 Q 555 197 566 179','M 514 213 Q 512 228 517 239','9A6A52',1.1)
    if expression=='speech':
        o=clamp(mouth);top=233;bot=lerp(241,272,o)
        part(f'M 458 {top} Q 499 {top+4} 542 {top-2} Q 538 {bot} 502 {bot+1} Q 469 {bot+2} 458 {top} Z',
             'M 510 272 Q 524 275 532 283 Q 525 302 513 309 Q 498 299 510 272 Z','3B2428',INK,2.5)
        part(f'M 461 {top+1} Q 499 {top+6} 539 {top} L 535 {top+6} Q 500 {top+10} 465 {top+7} Z',
             'M 511 273 L 528 283 L 526 288 L 510 280 Z','F4E7C6',None,0)
        if o>.4:part(f'M 480 {bot-4} Q 501 {bot-9} 522 {bot-5} Q 504 {bot+1} 480 {bot-4} Z','M 514 297 L 521 292 L 516 302 Z','986252',None,0)
    elif expression=='soft_grin':
        o=clamp(mouth)
        # Same head/turn topology; mouth opens continuously across this shot.
        top=243-9*o;bot=244+17*o
        part(f'M 461 {top} Q 500 {top+7} 541 {top-1} Q 535 {bot} 504 {bot+1} Q 472 {bot+1} 461 {top} Z',
             f'M 510 {281-7*o} Q 523 {287-3*o} 530 {287-2*o} Q 526 {289+11*o} 514 {290+13*o} Q 504 {288+10*o} 510 {281-7*o} Z','745246',INK,1.9)
        if o>.05:
            part(f'M 464 {top+1} Q 502 {top+8} 537 {top+1} Q 531 {top+3+12*o} 505 {top+4+12*o} Q 474 {top+4+9*o} 464 {top+1} Z',
                 f'M 511 {282-6*o} L 527 {288-3*o} L 524 {288+6*o} L 511 {284+4*o} Z','E6D7B6',INK,.65)
    elif expression=='rest':
        line('M 464 242 Q 501 252 533 242','M 510 283 Q 519 290 526 287',INK,2.1)
    else:
        part('M 450 228 Q 498 246 558 227 Q 551 261 505 265 Q 464 266 450 228 Z',
             'M 510 271 Q 523 279 532 282 Q 526 301 512 308 Q 500 302 503 286 Z','745246',INK,2.6)
        part('M 454 230 Q 501 246 554 230 Q 547 254 506 257 Q 470 258 454 230 Z',
             'M 510 274 L 528 285 L 524 293 L 510 283 Z','F5E6C2',INK,1)
        line('M 457 241 Q 504 259 551 241','M 505 286 L 520 297', '79644F',1.1)
        for i in range(13):
            x=470+i*5.4;y=239+8*(1-abs(x-506)/40)
            line(f'M {x} {y-1} L {x+.5} {y+8}',f'M {507+i*.75} {279+i*1.0} L {509+i*.75} {283+i*1.0}','9E8B6F',.75*(1-turn*.6))
    line('M 497 277 Q 492 284 497 288','M 478 290 L 478 313','845741',1.5)
    line('M 444 257 Q 456 276 467 281','M 451 283 Q 457 302 467 308','92664F',1)
    line('M 542 278 Q 555 272 563 258','M 493 313 L 506 308','92664F',1)
