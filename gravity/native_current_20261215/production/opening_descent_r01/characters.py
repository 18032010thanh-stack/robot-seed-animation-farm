"""Native authored actors for the four facade descent camera views.

Anatomical contours are hand-authored in the 960x540 design plane. Actor
transforms retain a common contact point; image files are never loaded here.
"""
import math
from native import path_points, affine, halo
from face_views import human_face

INK='211B2B';FINE='75697B';SUIT='F3EFE7';SHADE='ABA5BE'
WHITE='E9E6EF';PANTS='85858B';GOLD='DFA932';GOLD_LIGHT='FFE2A1'
SKIN='EDC399';SKIN_SHADE='A37B75'

class Actor:
    def __init__(self,c,m=(1,0,0,1,0,0),warp=None):
        self.c=c;self.m=m;self.warp=warp
        self.ws=(math.hypot(m[0],m[2])+math.hypot(m[1],m[3]))/2
    def path(self,p,fill=None,stroke=INK,width=2.7,steps=12,closed=True):
        pts=path_points(p,steps)
        if self.warp:pts=[self.warp(x,y) for x,y in pts]
        self.c.path(affine(pts,self.m),fill,stroke,width*self.ws,closed=closed)
    def line(self,p,color=FINE,width=.8,steps=12):self.path(p,None,color,width,steps,False)
    def ellipse(self,x,y,rx,ry,fill=None,stroke=None,width=1,angle=0,n=72):
        ca,sa=math.cos(angle),math.sin(angle)
        pts=[]
        for i in range(n):
            a=math.tau*i/n;u=rx*math.cos(a);v=ry*math.sin(a)
            pts.append((x+u*ca-v*sa,y+u*sa+v*ca))
        self.path(pts,fill,stroke,width)

def star(d,x,y,s=1,angle=0):
    pts=[]
    for i in range(16):
        a=math.tau*i/16+angle;r=(20 if i%2==0 else 7)*s
        pts.append((x+math.cos(a)*r,y+math.sin(a)*r))
    # Short quadratic corners preserve the source's rounded sun-ray tips.
    rounded=[]
    for i,p in enumerate(pts):
        a=pts[i-1];b=pts[(i+1)%len(pts)]
        q=(p[0]+(a[0]-p[0])*.12,p[1]+(a[1]-p[1])*.12)
        r=(p[0]+(b[0]-p[0])*.12,p[1]+(b[1]-p[1])*.12)
        rounded.append(('M' if not i else 'L')+f' {q[0]} {q[1]} Q {p[0]} {p[1]} {r[0]} {r[1]}')
    d.path(' '.join(rounded)+' Z',GOLD,'6B562D',1)
    d.ellipse(x-1*s,y-1*s,4*s,4*s,GOLD_LIGHT,None)

def receiver(d,blink=0,front=False,turn=0,lower_only=False):
    # Feet are bare, with separately authored ankle and toe articulation.
    d.path('M 425 463 L 443 464 L 442 472 L 457 478 L 463 483 L 460 487 L 434 491 L 427 490 L 426 482 Z',WHITE,INK,2.7)
    d.path('M 456 462 L 470 461 L 473 470 L 492 477 L 500 481 L 498 486 L 474 485 L 458 480 Z',WHITE,INK,2.7)
    d.path('M 428 474 L 434 474 L 433 483 L 449 482 L 458 485 L 436 489 L 428 487 Z',SHADE,None)
    d.path('M 462 470 L 469 469 L 475 477 L 492 480 L 498 483 L 473 482 L 461 477 Z',SHADE,None)
    for p in ['M 450 481 L 452 486','M 455 480 L 459 485','M 480 478 L 481 482','M 485 479 L 487 483','M 490 481 L 493 484']:
        d.line(p,'7A728A',.8)
    # Two trouser legs remain distinct as the knees lean away from the wall.
    d.path('M 417 327 L 447 327 L 459 363 L 478 402 L 481 421 L 481 459 Q 469 468 455 465 L 451 421 L 433 393 L 420 370 Z',PANTS,INK,2.8)
    d.path('M 441 339 L 448 338 L 461 372 L 478 405 L 481 422 L 480 458 L 470 462 L 468 422 L 452 388 Z','606372',None)
    d.path('M 391 327 L 418 327 L 434 364 L 451 398 L 458 414 L 457 461 Q 446 472 428 469 L 427 421 L 414 397 L 403 378 L 390 355 Z',PANTS,INK,2.8)
    d.path('M 393 345 L 403 350 L 414 379 L 432 410 L 437 423 L 438 467 L 430 468 L 428 421 L 414 395 L 402 374 Z','BAB8BC',None)
    d.path('M 439 396 L 451 402 L 457 415 L 456 463 L 449 467 L 449 416 Z','696B77',None)
    for p in ['M 429 401 L 447 404 L 438 410','M 431 414 L 449 412','M 458 399 L 474 400 L 465 406','M 459 414 L 477 411','M 431 463 L 438 464','M 442 464 L 452 462','M 462 461 L 472 459','M 417 338 L 424 334 L 429 339','M 423 344 L 419 353']:
        d.line(p,'535766',1.2)
    if lower_only:return
    # The shirt and pocketed arms are a shaped garment, not stick limbs.
    d.path('M 386 216 L 423 217 Q 434 230 435 254 L 438 286 L 451 322 L 454 328 L 446 335 L 426 330 L 411 334 L 391 331 L 385 319 L 380 289 L 379 260 Z',WHITE,INK,2.8)
    d.path('M 416 222 L 428 225 L 433 252 L 434 286 L 446 318 L 449 327 L 436 330 L 422 322 L 423 295 L 417 278 Z',SHADE,None)
    d.path('M 384 252 L 392 251 Q 389 271 395 288 L 410 299 L 421 313 L 426 321 L 418 333 L 405 323 L 392 314 Q 380 305 380 286 Z',WHITE,INK,2.4)
    d.path('M 386 260 L 391 258 L 389 282 L 397 299 L 416 316 L 419 323 L 412 320 L 393 307 Q 383 297 383 281 Z',SHADE,None)
    for p in ['M 389 255 Q 387 268 381 273','M 395 275 L 392 292','M 397 298 L 408 310','M 404 258 Q 415 266 425 262','M 410 275 L 421 270','M 411 287 L 421 282','M 426 298 L 433 311','M 390 326 Q 400 331 414 329']:
        d.line(p,'9C93AA',1)
    d.path('M 410 326 L 419 333 L 425 326 L 429 329 L 429 335 L 422 341 L 416 338 Z','999394',INK,1.7)
    # Collar, neck and the small dark rear tie break.
    d.path('M 388 209 L 422 209 L 422 222 Q 405 229 388 221 Z',WHITE,INK,2.4)
    d.path('M 414 209 L 422 208 L 421 220 L 411 222 Z',SHADE,None)
    d.path('M 430 256 L 449 267 L 458 272 L 457 276 L 448 275 L 432 268 Z','494653',INK,2)
    # Source receiver face is an asymmetric cel-shaded circle, with profile eyes.
    d.path('M 401 104 C 429 104 451 122 454 151 C 460 183 443 207 416 215 C 391 224 365 215 349 197 C 335 180 333 158 340 138 C 348 116 373 104 401 104 Z',WHITE,INK,3.4)
    d.path('M 399 105 C 431 105 450 126 455 151 C 460 180 444 207 415 215 L 394 219 C 421 211 436 196 441 174 C 444 147 432 125 415 113 Z',SHADE,None)
    d.line('M 400 104 Q 400 88 411 84 Q 422 82 425 89 Q 428 96 420 98 Q 413 98 415 92',INK,4.4)
    if front:
        # Frontal-medium receiver keeps only the near eye visible. The source
        # turns the small face marks while its large head contour stays round.
        ex=428+2*turn;ey=154+6*(1-turn)
        d.line([(ex-8,ey-15),(ex+8,ey-16)],INK,2.7)
        if blink>.75:d.line([(ex-7,ey+3),(ex-3,ey+5),(ex+3,ey+5),(ex+7,ey+2)],INK,2.6)
        else:d.path([(ex-6,ey),(ex+6,ey),(ex+5,ey+7),(ex+2,ey+10),(ex-2,ey+10),(ex-5,ey+6)],INK,None)
        d.line([(ex+3,ey+28),(ex+10,ey+28)],INK,2.1)
        return
    d.line('M 407 143 L 424 138',INK,2.7)
    d.line('M 438 134 L 447 134',INK,2.2)
    if blink>.75:
        d.line('M 412 154 Q 420 157 427 151',INK,2.5)
        d.line('M 441 146 L 449 144',INK,2)
    else:
        d.path('M 412 152 L 426 149 L 425 157 Q 423 165 418 161 L 416 155 Z',INK,None)
        d.path('M 441 145 L 449 143 L 449 153 L 446 156 L 443 152 Z',INK,None)
    d.line('M 431 175 L 440 173',INK,2.2)

def profile_back(d):
    halo(d,518,98,42,46,-.12,1.4)
    d.path('M 524 129 Q 551 131 565 158 L 568 226 L 573 290 L 558 319 L 541 304 L 533 243 L 516 183 Z','D6A02E',INK,2.4)
    d.path('M 553 145 L 564 159 L 568 228 L 573 290 L 558 319 L 549 292 L 554 230 Z','68502B',None)
    d.line('M 556 157 L 561 232 L 560 292','F8CB69',1.1)

def hero_profile(d,head_turn=0,speech=0,grip_shift=0):
    # Far leg, then broad bent near leg, boot shafts and soles.
    d.path('M 545 295 Q 564 287 578 313 Q 591 340 572 367 L 549 408 L 566 435 L 586 455 L 587 478 L 578 487 L 560 475 L 537 444 Q 521 423 526 405 L 548 363 L 530 331 Z',SUIT,INK,2.6)
    d.path('M 567 315 Q 580 340 563 366 L 543 405 L 557 430 L 581 457 L 581 478 L 573 476 L 548 441 Q 533 420 536 405 L 559 361 Z',SHADE,None)
    d.path('M 509 296 L 548 298 L 555 318 Q 548 342 529 367 L 509 399 Q 500 414 508 428 L 535 456 L 563 485 L 570 511 L 559 532 L 537 529 L 511 500 L 488 472 L 477 452 Q 468 429 478 407 L 494 374 L 507 344 Z',SUIT,INK,3)
    d.path('M 537 305 L 548 304 L 553 318 L 535 350 L 514 386 Q 495 413 505 428 L 536 462 L 562 487 L 566 512 L 559 522 L 546 519 L 522 485 L 496 455 Q 482 436 490 416 L 512 373 Z',SHADE,None)
    d.line('M 521 317 Q 508 354 495 382 Q 479 416 490 437 L 525 474',GOLD,2.1)
    d.path('M 514 468 L 543 445 L 550 457 L 524 483 Z',GOLD,INK,.8)
    d.path('M 524 482 L 550 458 Q 569 481 595 491 L 600 507 L 589 525 L 566 534 L 553 525 Z',SUIT,INK,2.5)
    d.path('M 545 470 L 551 463 L 573 485 L 596 497 L 593 509 L 578 521 L 563 526 L 552 512 Z',SHADE,None)
    d.path('M 588 488 L 611 485 L 618 491 L 614 523 L 606 545 L 585 552 L 571 543 L 569 531 L 590 518 L 598 501 Z',SUIT,INK,2.7)
    d.path('M 606 489 L 615 493 L 611 523 L 602 543 L 584 549 L 576 543 L 593 533 L 602 512 Z',SHADE,None)
    d.line('M 605 492 L 609 495 L 604 523 L 595 539',INK,1)
    # Main chest and waist.
    d.path('M 490 146 L 516 139 L 539 131 L 550 148 L 542 183 L 546 216 L 549 250 L 558 283 L 548 299 L 507 302 L 495 280 L 482 250 L 473 218 Q 464 202 471 184 Z',SUIT,INK,2.8)
    d.path('M 487 163 L 491 178 L 480 200 L 486 227 L 498 251 L 510 286 L 511 298 L 505 300 L 494 278 L 481 249 L 473 219 Q 464 203 471 185 Z',SHADE,None)
    d.path('M 535 159 L 543 168 L 540 197 L 547 237 L 549 264 L 557 284 L 548 297 L 537 290 L 535 247 L 529 210 Z','C3BECD',None)
    d.line('M 494 162 Q 477 185 487 216 L 510 282',GOLD,2.1)
    d.line('M 520 151 L 526 182 L 535 217 L 544 275',GOLD,1.8)
    d.path('M 502 288 Q 523 281 547 278 L 558 286 L 552 298 L 511 307 L 506 302 Z',GOLD,INK,1.8)
    d.path('M 546 282 L 557 287 L 551 297 L 541 299 Z','9B7028',None)
    star(d,477.5,217,.64,-.2)
    # Neck remains behind the structured stand collar.
    human_face(d,498,100,.5,.42,turn=head_turn,speech=speech)
    d.path('M 493 143 L 521 128 L 523 143 L 504 155 L 486 172 L 490 152 Z',SUIT,INK,1.8)
    d.line('M 496 143 L 516 132',GOLD,1.1)
    d.line('M 493 151 L 486 169',INK,1.1)
    # Near sleeve rolls back into a bent elbow with the exposed forearm below.
    d.path('M 532 129 Q 548 124 562 139 L 591 169 Q 610 186 617 207 Q 624 229 611 249 L 594 267 L 576 260 L 559 251 L 567 227 Q 574 211 564 202 L 540 186 Q 521 172 517 157 Z',SUIT,INK,2.8)
    d.path('M 552 133 Q 572 150 591 172 Q 610 191 616 209 Q 621 231 607 249 L 595 263 L 581 259 L 589 248 Q 603 228 595 211 L 579 191 L 563 179 Z',SHADE,None)
    d.line('M 537 138 L 563 163 L 585 185 Q 600 205 595 221 L 581 246',GOLD,1.5)
    d.line('M 566 199 Q 571 206 570 215',INK,1)
    d.path('M 559 249 Q 572 245 591 258 L 596 265 L 589 274 Q 576 261 556 262 Z',GOLD,INK,1.7)
    d.path('M 560 257 Q 576 253 588 265 L 578 286 L 571 302 L 569 312 L 572 319 L 580 322 Q 582 327 576 329 L 568 325 L 564 317 L 561 320 L 563 327 L 572 333 Q 573 338 568 338 L 558 333 L 552 326 L 548 314 L 549 300 L 553 285 Z',SKIN,INK,2.5)
    d.path('M 578 263 L 588 265 L 578 286 L 570 302 L 568 313 L 573 322 L 577 326 L 570 324 L 564 315 L 565 301 L 572 285 Z',SKIN_SHADE,None)
    d.line('M 555 303 L 553 316 L 557 325 L 564 331',INK,1.1)
    d.line('M 561 298 L 557 312 L 560 322 L 567 328',INK,1)
    # The grip arm is constrained to the receiver neck, including the first
    # distant pose's larger shoulder-to-contact drop.
    def gripwarp(x,y):return (x,y+grip_shift*max(0,min(1,(473-x)/65)))
    g=Actor(d.c,d.m,warp=gripwarp)
    g.path('M 473 178 Q 482 175 485 189 L 481 217 Q 475 234 460 246 Q 445 259 427 259 L 399 252 Q 392 244 398 232 L 408 226 L 434 229 Q 449 226 452 214 L 458 197 Z',SUIT,INK,2.8)
    g.path('M 475 208 L 480 212 Q 475 234 459 246 Q 443 259 425 258 L 401 252 L 399 247 L 427 252 Q 446 252 458 239 Z',SHADE,None)
    g.line('M 401 251 Q 433 264 459 242 L 479 226',GOLD_LIGHT,1.6)
    g.line('M 437 233 Q 434 242 438 250',FINE,.7)
    g.path('M 400 230 Q 396 238 400 249 L 395 251 Q 387 239 393 231 Z',GOLD,INK,1.5)
    g.path('M 394 232 L 384 229 L 378 224 L 374 224 L 371 228 L 369 229 L 369 232 L 367 234 L 369 238 L 374 240 L 381 247 L 392 250 L 398 247 Q 402 239 394 232 Z',SKIN,INK,2.2)
    g.path('M 370 235 L 378 237 L 384 243 L 397 245 L 394 249 L 382 247 L 374 241 Z',SKIN_SHADE,None)
    for p in ['M 374 227 L 377 232','M 377 225 L 381 230','M 381 228 L 384 233']:
        g.line(p,INK,.75)

def frontal_back(d):
    halo(d,596,235,55,62,-.03,1.5)
    d.path('M 554 293 L 613 300 L 629 411 Q 615 444 584 451 L 548 448 L 487 441 L 492 429 L 515 399 L 541 344 Z','DCA531',INK,2.5)
    d.path('M 579 314 L 609 315 L 620 408 L 599 435 L 549 439 L 508 435 L 523 417 L 562 384 Z','916322',None)

def front_face(d,turn=0,speech=0):
    # Local correction of the reused head design: softly modelled eye sockets,
    # blue irises, irregular blond fringe and the source's restrained smile.
    d.path('M 578 262 L 577 282 L 619 287 L 619 259 Z','A17D78',INK,1.7)
    d.path('M 571 216 C 568 200 576 190 591 188 C 609 185 625 194 628 209 L 628 242 Q 630 262 614 272 Q 594 280 580 265 C 571 253 567 234 571 216 Z',SKIN,INK,2.5)
    d.path('M 613 194 Q 625 199 628 214 L 627 244 Q 629 261 615 271 L 603 275 L 609 266 L 613 250 L 609 236 L 614 221 Z',SKIN_SHADE,None)
    d.path('M 571 220 C 568 208 568 198 576 193 Q 591 183 605 190 Q 622 191 628 207 L 628 220 L 623 218 L 620 208 L 617 216 L 613 205 L 611 216 L 607 213 L 604 203 L 601 215 L 597 211 L 595 203 L 591 216 L 588 211 L 584 218 L 583 211 L 578 222 L 577 213 Z','DDD4AF',INK,1.5)
    d.path('M 609 191 Q 622 193 627 208 L 628 220 L 621 216 L 616 207 L 614 214 L 611 211 L 614 199 Z','96917A',None)
    for p in ['M 579 194 Q 575 204 579 212','M 586 190 Q 581 202 585 210','M 594 190 Q 601 197 596 208','M 605 192 Q 602 203 606 210','M 617 198 L 621 211']:
        d.line(p,'7F7B64',.65)
    d.path('M 573 229 Q 567 226 568 236 Q 569 245 574 247 L 576 242 Z',SKIN,INK,1)
    d.line('M 571 233 L 572 241','8E655E',.7)
    # The face turns subtly during the camera push; its head does not detach.
    old=d.warp
    def fwarp(x,y):
        x+=4*turn
        return old(x,y) if old else (x,y)
    d.warp=fwarp
    d.path('M 578 220 Q 585 216 592 220 L 592 222 Q 584 220 578 223 Z','9D895F',None)
    d.path('M 603 219 Q 610 214 616 219 L 617 221 Q 609 218 603 222 Z','9D895F',None)
    d.path('M 578 226 Q 585 222 592 226 Q 587 231 579 229 Z','6C5157',None)
    d.path('M 603 225 Q 609 221 616 225 L 616 229 Q 609 231 603 228 Z','6C5157',None)
    d.path('M 579 227 Q 585 223 591 227 Q 585 230 579 229 Z','DCD9C6',INK,.55)
    d.path('M 604 226 Q 610 223 616 226 L 615 229 Q 609 230 604 228 Z','DCD9C6',INK,.55)
    d.ellipse(585.5,227,2.0,1.65,'467691',INK,.4)
    d.ellipse(610.5,226.5,1.9,1.7,'467691',INK,.4)
    d.ellipse(585.8,227, .85,1.1,'211C29',None)
    d.ellipse(610.8,226.5,.8,1.1,'211C29',None)
    d.ellipse(585,226.5,.5,.4,'F5ECDD',None)
    d.ellipse(610,226,.45,.4,'F5ECDD',None)
    d.line('M 579 232 Q 585 234 591 231','95706C',.7)
    d.line('M 604 232 Q 610 234 616 231','95706C',.65)
    d.path('M 597 220 L 600 221 L 602 238 L 607 242 L 600 245 L 594 243 L 594 241 L 599 241 Z','BB8E7E',None)
    d.line('M 598 221 L 600 238 L 605 241 Q 599 245 594 242',INK,.8)
    d.path('M 587 236 L 592 240 L 590 244 L 587 249 L 585 247 Z','A27A72',None)
    d.path('M 608 239 L 612 243 L 615 249 L 613 250 L 609 245 Z','AC7F70',None)
    d.line('M 581 237 L 585 242','9E756D',.65)
    y=253+speech*.8
    d.path([(589,y),(594,y-1),(602,y),(611,y-2),(610,y+.5),(603,y+2),(595,y+2)],'462B31',None)
    d.line([(590,y-.4),(596,y-.2),(603,y+.2),(609,y-1)],'F5DAC0',.65)
    d.line('M 594 259 Q 601 261 607 258','AE7E6D',.65)
    d.line('M 583 257 Q 587 263 592 264','A17166',.65)
    d.line('M 600 265 L 599 268',INK,.7)
    d.warp=old

def hero_frontal(d,grip_shift=0,grip_dx=0,speech=0,face_turn=0):
    # Complete legs exist below the medium view for the high-angle shot.
    d.path('M 581 480 L 620 475 Q 637 490 634 514 L 619 555 Q 611 565 619 574 L 646 598 L 661 623 L 654 642 L 639 642 L 617 615 L 591 587 Q 574 572 578 552 L 588 519 Z',SUIT,INK,2.8)
    d.path('M 611 485 L 622 482 L 628 510 L 614 550 Q 603 567 615 581 L 645 613 L 652 628 L 646 638 L 629 615 L 600 586 Q 588 573 592 554 L 601 523 Z',SHADE,None)
    d.path('M 521 476 L 579 483 L 583 514 Q 570 542 549 566 L 535 589 Q 533 600 546 612 L 565 630 L 569 647 L 553 658 L 535 650 L 513 626 Q 494 604 503 581 L 519 551 L 527 517 Z',SUIT,INK,2.8)
    d.path('M 555 489 L 577 489 L 577 515 L 546 565 Q 525 589 537 609 L 562 636 L 563 649 L 551 652 L 523 621 Q 507 603 516 581 L 542 537 Z',SHADE,None)
    d.line('M 539 492 L 540 531 L 517 579 Q 508 598 522 615 L 543 637',GOLD,2)
    d.path('M 537 633 L 559 619 L 565 630 L 546 645 Z',GOLD,INK,1)
    d.path('M 547 645 L 566 630 L 583 650 L 584 660 L 565 669 L 551 663 Z',SUIT,INK,2.5)
    d.path('M 638 624 L 658 613 L 665 626 L 650 640 Z',GOLD,INK,1)
    d.path('M 650 640 L 665 626 L 683 650 L 681 664 L 659 666 L 650 655 Z',SUIT,INK,2.5)
    # Broad athletic chest, continuous side seams and shoulder contour.
    d.path('M 549 298 Q 574 290 596 295 L 636 311 L 650 335 L 647 376 L 632 413 L 620 453 Q 578 463 522 445 L 513 405 L 504 366 L 509 333 Z',SUIT,INK,2.9)
    d.path('M 539 300 Q 554 302 561 319 L 554 337 L 530 354 L 514 368 L 511 344 L 520 318 Z',SHADE,None)
    d.path('M 636 316 L 648 336 L 645 379 L 630 419 L 620 453 L 593 456 L 608 421 L 621 384 Z',SHADE,None)
    d.line('M 537 310 Q 543 329 552 347 L 556 360 L 547 390 L 540 444',GOLD,2.4)
    d.line('M 631 333 L 611 356 Q 605 374 609 388 L 597 426 L 590 456',GOLD,2.1)
    d.line('M 541 389 Q 555 399 571 397',FINE,.8)
    d.line('M 588 401 Q 605 407 619 399',FINE,.8)
    star(d,579,379,1.05,-.1)
    d.path('M 520 445 Q 566 459 620 455 L 618 479 Q 576 488 517 468 Z',GOLD,INK,2.3)
    d.path('M 599 459 L 620 456 L 617 479 L 597 481 Z','926924',None)
    d.ellipse(560,471,8.5,7.7,'F1C66B','6D4F24',1.2)
    front_face(d,turn=face_turn,speech=speech)
    d.path('M 566 275 L 589 285 L 586 312 L 528 302 Z',SUIT,INK,2)
    d.path('M 597 287 L 619 283 L 646 315 L 592 314 Z',SUIT,INK,2)
    d.path('M 616 284 L 623 289 L 646 315 L 624 314 Z',SHADE,None)
    d.line('M 571 278 L 588 284',GOLD,1.3)
    d.line('M 598 287 L 617 286',GOLD,1.3)
    d.line('M 591 286 L 591 311',INK,1.3)
    # Far-side sleeve and hanging hand preserve individual finger masses.
    d.path('M 644 316 Q 667 304 680 327 Q 690 350 695 370 L 715 411 Q 730 431 726 452 L 718 478 L 701 483 L 681 473 L 678 451 L 681 428 L 666 406 L 649 384 Q 629 358 632 337 Z',SUIT,INK,2.8)
    d.path('M 665 316 Q 680 326 687 353 L 695 376 L 716 415 Q 728 434 723 452 L 715 476 L 701 479 L 702 454 L 707 437 L 690 416 L 676 392 L 671 363 Z',SHADE,None)
    d.line('M 679 342 Q 683 364 692 381 L 711 417',GOLD_LIGHT,1.8)
    d.line('M 681 428 L 702 425',FINE,1)
    d.path('M 682 471 Q 704 465 719 478 L 717 486 Q 701 477 682 481 Z',GOLD,INK,1.7)
    d.path('M 686 480 Q 701 477 713 486 L 706 508 L 701 525 L 701 536 L 696 548 L 692 550 L 690 547 L 691 534 L 686 548 L 683 549 L 681 545 L 684 530 L 678 543 L 674 542 L 678 524 L 673 535 L 669 536 L 669 530 L 674 515 L 682 506 Z',SKIN,INK,2.4)
    d.path('M 704 484 L 712 486 L 705 511 L 700 527 L 699 541 L 694 548 L 692 543 L 696 520 L 700 504 Z',SKIN_SHADE,None)
    for p in ['M 691 513 L 686 530','M 685 513 L 679 527','M 695 515 L 691 532']:
        d.line(p,INK,.9)
    # Shoulder-to-grip arm: contact end counteracts the hero's final rise.
    def gripwarp(x,y):
        w=max(0,min(1,(515-x)/90))
        return (x+grip_dx*w,y+grip_shift*w)
    g=Actor(d.c,d.m,warp=gripwarp)
    g.path('M 523 293 Q 535 297 535 312 L 519 338 Q 501 355 480 371 Q 460 388 442 383 Q 427 380 418 363 L 411 340 L 411 328 L 430 316 L 447 327 L 449 342 Q 458 345 467 335 L 484 314 Q 502 293 523 293 Z',SUIT,INK,2.9)
    g.path('M 518 329 L 517 340 L 481 373 Q 461 389 444 383 Q 432 380 424 367 L 415 344 L 415 335 L 424 332 L 426 354 Q 439 382 458 374 L 484 354 Z',SHADE,None)
    g.line('M 416 341 Q 426 380 446 385 Q 466 391 486 370 L 504 357',GOLD_LIGHT,1.9)
    g.line('M 454 349 L 465 350',FINE,1)
    g.line('M 470 365 Q 487 360 496 349',FINE,.8)
    g.path('M 411 326 Q 423 318 432 319 L 429 328 L 415 340 Z',GOLD,INK,1.6)
    g.path('M 428 318 Q 436 310 430 301 L 422 296 L 414 294 L 407 290 L 403 291 L 401 294 L 398 294 L 396 297 L 397 301 L 395 305 L 397 312 L 402 314 L 410 315 L 416 317 Z',SKIN,INK,2.5)
    g.path('M 397 306 L 404 309 L 418 311 L 431 310 L 430 317 L 417 317 L 409 315 L 400 313 Z',SKIN_SHADE,None)
    for p in ['M 402 293 L 406 296','M 407 292 L 411 295','M 415 296 L 419 299']:
        g.line(p,INK,.8)

def draw_pair(c,frame):
    if frame<=395:
        if frame<=382:
            t=(frame-355)/27;s=.38+.12*t;hx=427-14*t;hy=363-64*t
            rise=-65*max(0,1-(frame-355)/8)
        else:
            t=(frame-383)/12;s=1+.27*t;hx=395-25*t;hy=160+4*t;rise=0
        m=(s,0,0,s,hx-395*s,hy-160*s)
        h=(s,0,0,s,m[4],m[5]+rise*s)
        d=Actor(c,h);profile_back(d)
        receiver(Actor(c,m));hero_profile(d,head_turn=.13*t,speech=0,grip_shift=-rise)
    elif frame<=412:
        t=(frame-396)/16
        ps=.33+.11*t;px=332-54*t;py=47-35*t
        hs=.31+.09*t;hx=371-43*t;hy=70-30*t
        # High-angle view has an independent camera-axis foreshortening.
        hm=(hs,.025*hs,-.03*hs,hs,hx-598*hs-230*.025*hs,hy-230*hs+598*.03*hs)
        hd=Actor(c,hm);frontal_back(hd)
        receiver(Actor(c,(ps,0,0,ps,px-395*ps,py-160*ps)))
        # Solve the actual hand target in the current camera axes, not a fixed
        # screen offset. This keeps contact through the high-angle push.
        gx=px+(386-395)*ps;gy=py+(250-160)*ps
        a,b,cc,dd,tx,ty=hm;det=a*dd-b*cc
        lx=(dd*(gx-tx)-b*(gy-ty))/det;ly=(-cc*(gx-tx)+a*(gy-ty))/det
        hero_frontal(hd,grip_shift=ly-305,grip_dx=lx-414,speech=0)
        receiver(Actor(c,(ps,0,0,ps,px-395*ps,py-160*ps)),lower_only=True)
    else:
        t=(frame-413)/15;s=1+.9*t;hx=441-46*t;hy=216-36*t
        tx=hx-441*s;ty=hy-216*s;rise=-20*t
        hm=(s,0,0,s,tx,ty+rise*s);hd=Actor(c,hm)
        frontal_back(hd)
        def lean(x,y):return (x-35*max(0,min(1,(y-205)/55)),y)
        receiver(Actor(c,(s*1.17,0,0,s*1.17,tx-21.15*s,ty+28.8*s),warp=lean),blink=max(0,(t-.65)/.35),front=True,turn=t)
        hero_frontal(hd,grip_shift=-rise,speech=.1+max(0,math.sin(t*math.tau*1.4))*.45,face_turn=t)
