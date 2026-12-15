"""Source-specific native uniform, actual back, temple hand and buttoning poses."""
import math
from native import Canvas,mix
from support import Draw,keyed,ease,clamp
from common import subdraw,limb,smooth_limb,star,vec_key

INK='292533';WHITE='E9E6DA';SHADE='ADA7C0';DEEP='787387';GOLD='D5A33A';SKIN='DDB789';SKSH='967C6B'

def hanging_hand(d,x,y,s=1,angle=0):
    p=subdraw(d,x,y,s,angle)
    p.path('M -6 -2 L 6 -2 L 7 5 L 10 11 L 10 18 L 7 18 L 4 10 L 5 23 L 2 24 L 0 13 L 0 26 L -3 26 L -5 12 L -6 22 L -9 21 L -9 9 L -12 4 L -9 1 L -6 5 Z',SKIN,INK,1.1)
    p.path('M -6 1 L -2 2 L -1 10 L 2 21 L 1 24 L -3 25 L -5 12 L -6 21 L -8 20 L -8 9 Z',SKSH,None)
    p.line('M -4 7 L 1 9 L 4 6 M -6 14 L -3 16 M 1 15 L 4 17','756051',.65)

def pinch_hand(d,x,y,s=1,angle=0):
    p=subdraw(d,x,y,s,angle)
    p.path('M -7 18 L -9 5 Q -12 -2 -6 -8 L 3 -14 Q 9 -16 13 -11 Q 19 -11 20 -4 Q 24 -1 20 5 L 13 9 L 8 16 L 5 24 L -5 24 Z',SKIN,INK,1.2)
    p.path('M -7 16 L -3 13 L 1 7 L 8 4 L 13 0 L 18 3 L 12 10 L 8 18 L 6 24 L -5 23 Z',SKSH,None)
    p.path('M -4 5 Q -5 -1 2 -4 L 8 -4 L 13 0 L 8 4 L 2 5 Z','24212D',INK,.7)
    p.path('M -1 1 L 5 -1 L 8 1 L 4 3 L 0 3 Z','DDD9CA',None)
    p.line('M -7 -1 L -1 -6 L 7 -8 L 13 -5 M -3 -8 L 3 -11 L 9 -10 M -4 9 Q 1 4 7 5','765A4A',.7)

def flat_button_hand(d,x,y,s=1,angle=0):
    p=subdraw(d,x,y,s,angle)
    p.path('M -8 25 L -10 16 L -13 9 L -10 5 L -3 8 L -9 -2 L -7 -6 L -3 -5 L 5 5 L 0 -8 L 3 -12 L 7 -9 L 14 3 L 11 -6 L 14 -9 L 18 -5 L 22 7 L 21 16 L 11 31 Z',SKIN,INK,1.1)
    p.path('M -7 20 L -2 18 L 9 22 L 17 17 L 21 12 L 20 18 L 11 30 Z',SKSH,None)
    p.line('M -4 10 L 5 16 M 5 6 L 12 14 M 13 5 L 17 12 M -4 22 L 7 25','8C6E57',.65)

def button_fist(d,x,y,s=1,angle=0):
    p=subdraw(d,x,y,s,angle)
    p.path('M -16 0 Q -24 -7 -18 -14 L -10 -14 Q -15 -23 -7 -25 L 2 -20 Q 7 -26 14 -19 L 20 -11 L 26 4 L 28 16 L 40 25 L 28 39 L 15 30 L -5 13 Q -15 10 -16 0 Z',SKIN,INK,1.8)
    p.path('M 20 -10 L 26 4 L 28 16 L 40 25 L 28 39 L 18 31 L 22 20 L 18 10 Z',SKSH,None)
    p.line('M -15 -11 Q -2 -5 10 7 M -8 -21 Q 4 -15 17 0 M -15 0 Q -3 8 6 12 M -2 15 L 11 22','82644f',1.0)

def collar(d):
    d.path('M -17 34 L 17 34 L 21 46 L 36 51 L 58 70 L 3 72 L 2 48 L -1 47 L -2 72 L -58 70 L -35 51 L -21 46 Z',WHITE,INK,1.2)
    d.path('M 7 48 L 21 46 L 36 51 L 57 69 L 7 69 Z',SHADE,None)
    d.path('M -20 44 Q -6 49 -2 47 L -2 51 Q -13 51 -22 47 Z',GOLD,None)
    d.path('M 4 48 L 21 44 L 23 48 L 8 52 Z',GOLD,None)

def front_uniform(d,f,button=False):
    d.path('M -14 32 L 15 31 L 18 48 L 0 56 L -17 46 Z',SKIN,INK,1.2)
    d.path('M 6 34 L 15 32 L 17 47 L 2 50 Z',SKSH,None)
    d.path('M -47 199 L 49 199 L 54 232 L 52 303 L 27 332 L 5 329 L 1 247 L -9 332 L -32 329 L -54 310 L -51 234 Z','DFDEE0',INK,1.1)
    d.path('M -47 220 L -30 227 L -20 300 L -31 326 L -51 309 Z',SHADE,None)
    d.path('M 11 225 L 31 235 L 49 234 L 51 303 L 31 324 L 16 300 Z',SHADE,None)
    d.line('M -45 227 Q -24 236 -10 231 M 11 231 Q 27 243 46 236','918B94',.65)
    d.path('M -34 51 Q -51 54 -59 67 L -59 102 Q -54 130 -50 158 L -45 202 Q -2 210 46 202 L 53 164 L 57 106 L 58 70 Q 51 55 33 51 Z',WHITE,INK,1.3)
    d.path('M -40 56 Q -53 63 -54 83 L -46 111 L -35 140 L -28 197 L -44 203 L -51 157 L -58 102 L -57 69 Z',SHADE,None)
    d.path('M 38 55 Q 51 61 54 77 L 48 113 L 35 145 L 29 201 L 46 202 L 53 162 L 57 106 L 58 70 Z',SHADE,None)
    d.line('M -31 69 Q -20 91 -13 112 Q -22 137 -20 160 L -13 200',GOLD,2.2)
    d.line('M 33 69 Q 18 91 13 111 Q 23 135 21 160 L 16 201',GOLD,2.2)
    d.line('M -34 125 Q -3 134 29 124 M -25 163 L -9 168 M 12 167 L 30 160','918B91',.7)
    if button:
        close=ease((f-3687)/20);bottom=190-118*close;gap=27*(1-close)
        if gap>.6:
            d.path([(-gap,71),(gap,71),(4,bottom),(-3,bottom+3)],'D2AF87','514238',1.0)
            d.path([(2,73),(gap,72),(4,bottom),(-1,bottom)],'8D6E59',None)
            d.line([(-gap,73),(-3,bottom+3),(4,bottom),(gap,72)],GOLD,1.4)
        for y in [83,107,131,155,179]:
            if y<bottom-4:
                x=gap*(bottom-y)/max(1,bottom-71);d.ellipse(x+2,y,2.8,3.2,GOLD,'695232',.6,n=32)
            else:d.ellipse(1,y,2.8,3.2,GOLD,'695232',.6,n=32)
        if close>.43:star(d,0,163,17)
    else:star(d,-1,113,17)
    d.path('M -47 197 Q -1 204 48 197 L 48 214 Q -1 220 -48 212 Z',GOLD,INK,1.1)
    d.path('M 12 201 L 48 197 L 48 214 L 13 217 Z','8A631D',None)
    d.ellipse(-1,207,8,6.6,'D6AE52','6D4F24',.7,n=48)
    collar(d)
    if button:
        for sign in [-1,1]:
            d.path([(sign*35,68),(sign*63,69),(sign*82,73),(sign*93,87),(sign*92,105),(sign*62,121),(sign*51,100)],WHITE,INK,1.5)
            d.path([(sign*57,74),(sign*76,78),(sign*82,100),(sign*62,116),(sign*54,98)],SHADE,None)
        left=vec_key(f,[(3677,(-18,207)),(3690,(-16,201)),(3700,(-18,124)),(3705,(-22,87)),(3710,(-22,86)),(3718,(-42,259))])
        right=vec_key(f,[(3677,(22,207)),(3690,(14,166)),(3700,(21,135)),(3705,(29,111)),(3710,(25,96)),(3718,(50,257))])
        raised=ease((190-left[1])/100)
        cuffs=[(-1,(left[0]-15,left[1]+34)),(1,(right[0]+29,right[1]+32))]
        for sign,end in cuffs:
            start=(sign*84,99);elbow=(sign*(94 if sign<0 else 101),169+46*raised)
            smooth_limb(d,[start,elbow,end],[52,45,28],WHITE,INK,1.9)
            smooth_limb(d,[(start[0]+sign*10,start[1]-3),(elbow[0]+sign*9,elbow[1]-7),(end[0]+sign*6,end[1])],[20,22,8],SHADE,None)
            d.line([(start[0]-sign*10,start[1]+7),(elbow[0]-sign*13,elbow[1]),(end[0]-sign*6,end[1])],GOLD,1.6)
            ang=math.atan2(end[1]-elbow[1],end[0]-elbow[0])-math.pi/2;p=subdraw(d,end[0],end[1],1,ang)
            p.path([(-14,-7),(14,-7),(14,6),(-14,6)],GOLD,INK,1.4)
        pinch_hand(d,left[0],left[1],1.2,angle=.35)
        button_fist(d,right[0],right[1],1.0)
    else:
        for sign in [-1,1]:
            sx=sign;end=(sx*(95 if sx<0 else 111),217)
            d.path([(sx*50,62),(sx*69,59),(sx*80,70),(sx*87,96),(sx*86,125),(sx*98,155),(end[0]+sx*5,211),(end[0]-sx*16,219),(sx*78,164),(sx*65,139),(sx*57,104)],WHITE,INK,1.3)
            d.path([(sx*64,63),(sx*76,69),(sx*83,92),(sx*79,115),(sx*87,145),(end[0]+sx*1,207),(end[0]-sx*9,211),(sx*75,160),(sx*62,137),(sx*59,105)],SHADE,None)
            d.line([(sx*74,81),(sx*80,105),(sx*77,125),(sx*90,161),(end[0],205)],GOLD,1.0)
            p=subdraw(d,end[0]-sx*5,214,1,-sx*.17);p.path([(-11,-4),(11,-4),(11,6),(-11,6)],GOLD,INK,.9)
            hanging_hand(d,end[0]-sx*6,222,.78,angle=-sx*.08)

def back_uniform(d):
    d.path('M -47 200 L 49 199 L 57 251 L 49 340 L 18 341 L 1 260 L -14 343 L -49 340 L -54 249 Z','DDDEE0',INK,1.2)
    d.path('M -42 221 L -25 227 L -19 271 L -32 282 L -30 306 L -44 304 L -51 279 Z',SHADE,None)
    d.line('M -39 248 L -30 272 M 28 281 L 34 335',GOLD,2)
    d.path('M -30 49 Q -55 55 -66 74 L -58 123 L -48 159 L -43 204 Q -1 214 47 202 L 52 156 L 62 112 L 65 75 Q 53 57 31 49 Z',WHITE,INK,1.3)
    d.path('M -32 55 L -18 62 Q -25 93 -19 116 L -7 137 L -2 205 L -37 204 L -44 161 L -57 117 Z',SHADE,None)
    d.path('M 8 67 Q 19 92 15 119 L 4 138 L 10 204 L 44 202 L 51 157 L 60 110 L 57 75 L 32 57 Z',SHADE,None)
    d.line('M -31 83 Q -27 119 -8 135 M -4 82 L -2 130 L 7 166 M 16 117 Q 10 130 4 135','5E5968',.7)
    d.line('M -39 151 L -33 197 M 43 151 L 37 198',GOLD,1.8)
    d.path('M -44 199 Q 1 210 48 199 L 49 217 Q 1 227 -46 217 Z',GOLD,INK,1.2)
    d.path('M 9 207 L 48 199 L 49 216 L 9 223 Z','9A7025',None)
    # The source is a three-quarter back view: the left forearm stays beside
    # the torso, while the visible right arm reaches farther outward.
    d.path('M -52 62 Q -68 60 -73 80 Q -77 109 -69 143 L -57 185 L -39 220 L -27 217 L -40 170 L -46 138 L -47 107 L -44 82 Z',WHITE,INK,1.7)
    d.path('M -61 68 Q -70 93 -65 121 L -57 148 L -49 177 L -33 216 L -39 220 L -57 185 L -69 143 Q -77 109 -73 82 Z',SHADE,None)
    d.line('M -67 84 Q -73 108 -65 137 L -51 180 L -35 216',GOLD,1.6)
    p=subdraw(d,-36,220,1,-.4);p.path([(-10,-3),(10,-3),(10,8),(-10,8)],GOLD,INK,1.0)
    hanging_hand(d,-34,228,.92,angle=-.28)
    for sign in [1]:
        sx=sign
        d.path([(sx*52,62),(sx*70,64),(sx*83,80),(sx*87,106),(sx*89,140),(sx*125,217),(sx*126,230),(sx*108,238),(sx*94,224),(sx*64,177),(sx*54,143),(sx*47,110),(sx*45,85)],WHITE,INK,1.4)
        d.path([(sx*62,65),(sx*74,75),(sx*82,94),(sx*83,116),(sx*79,144),(sx*104,222),(sx*100,230),(sx*88,225),(sx*66,174),(sx*56,141),(sx*50,112),(sx*49,90)],SHADE,None)
        d.line([(sx*50,76),(sx*48,100),(sx*54,141),(sx*71,182),(sx*95,228)],'D3EFF1',1.7)
        d.line([(sx*78,166),(sx*105,224)],GOLD,1.2)
        p=subdraw(d,sx*117,232,1,-sx*.28);p.path([(-10,-3),(10,-3),(10,8),(-10,8)],GOLD,INK,.8)
        hanging_hand(d,sx*117,240,.92,angle=-sx*.17)
    # Actual rear head, neckline and asymmetric crown, with no halo.
    d.path('M -20 27 L -22 46 L -15 53 L 20 52 L 23 30 Z','B99D81',INK,1)
    d.path('M -29 18 L -30 -18 Q -29 -42 -4 -44 Q 22 -45 29 -29 L 28 22 L 24 38 L 12 42 L -15 38 Z','B89E83',INK,1.4)
    d.path('M -29 18 L -30 -18 Q -29 -42 -4 -44 Q 22 -45 29 -29 L 28 -5 L 22 -1 L 20 18 L 15 16 L 11 27 L 7 22 L 3 30 L -1 24 L -5 32 L -10 25 L -14 31 L -18 20 L -22 23 Z','706D58',INK,1.0)
    d.path('M -28 9 L -29 -17 Q -27 -37 -15 -41 L -12 -31 L -15 -11 L -12 15 L -15 24 L -19 17 L -22 19 Z','C6BB91',None)
    for x in [-25,-21,-17,-11,-5,7,15]:d.line([(x,-33),(x-1,-15),(x+2,7)],'9A9573' if x>-15 else 'E2D6A8',.65)
    d.path('M 18 3 Q 21 0 22 5 L 21 20 Q 18 25 17 18 Z','AF9078',INK,.7)
    d.path('M -22 43 L 23 42 L 24 49 L -23 51 Z',WHITE,INK,1)
    d.path('M -23 51 L 24 49 L 42 59 L 58 73 Q 4 79 -58 72 L -40 60 Z',WHITE,INK,1.2)
    d.path('M 2 51 L 24 49 L 42 59 L 57 72 L 3 75 Z',SHADE,None)
    d.line('M -23 51 L 25 49',GOLD,1.7)

def temple_arm(d,f):
    dx=keyed(f,[(3559,-130),(3563,-130),(3564,-17),(3565,0),(3570,0),(3585,-70),(3591,-74)])
    dy=keyed(f,[(3559,340),(3563,340),(3564,175),(3565,78),(3566,20),(3570,0),(3585,-42),(3591,-43)])
    p=subdraw(d,dx,dy)
    p.path('M 458 568 Q 380 488 306 452 Q 218 487 149 452 Q 68 427 26 395 Q 23 338 67 296 Q 110 269 174 274 L 291 279 L 329 290 L 339 399 Q 301 415 253 432 L 330 468 L 438 514 Z',WHITE,INK,4.2)
    p.path('M 111 397 L 150 392 L 177 344 L 202 352 L 222 393 L 259 373 L 279 338 L 291 283 L 327 293 L 336 396 L 291 414 L 251 432 L 337 482 L 438 523 L 457 568 L 343 534 L 255 483 L 169 448 Z',SHADE,None)
    p.line('M 34 401 Q 67 458 149 491 Q 226 522 297 537','B6AC8C',1.4)
    p.path('M 291 278 L 332 283 L 340 399 L 299 413 Z',GOLD,INK,4)
    p.path('M 300 345 L 335 340 L 340 397 L 301 410 Z','8B611B',None)
    p.path('M 334 306 Q 396 304 454 282 L 471 270 Q 479 259 486 258 Q 483 246 490 239 Q 500 231 509 235 Q 517 222 525 227 Q 538 234 540 255 L 540 270 Q 548 288 537 310 Q 521 330 515 346 Q 499 361 475 352 L 454 354 L 341 384 Z',SKIN,INK,4)
    p.path('M 340 356 Q 397 354 451 328 L 474 308 L 482 293 L 492 300 L 482 329 L 473 349 L 454 352 L 341 381 Z',SKSH,None)
    p.line('M 487 257 Q 505 248 522 265 Q 529 273 528 281 M 493 239 Q 515 233 532 255 M 475 271 Q 489 264 501 278 Q 506 285 497 295 L 480 311 M 486 287 Q 499 277 505 286 Q 504 298 489 313 M 497 304 L 484 322 M 465 310 L 462 319','6D5143',2.6)
    p.ellipse(423,300,7,3,'554435',None,angle=-.35,n=30)
    return 500+dx,258+dy

def sepia_child(d,f):
    d.path('M -24 109 L 24 109 L 24 143 Q 13 149 3 144 L 0 126 L -3 144 Q -16 150 -26 143 Z','B8B0A1',INK,1.7)
    for x in [-15,13]:d.path([(x-6,143),(x+5,143),(x+4,149),(x,151),(x-5,148)],'CECCBF',INK,1.5)
    d.path('M -12 37 L 12 37 L 17 44 L 27 48 L 34 111 Q 1 119 -35 111 L -28 48 L -17 44 Z',WHITE,INK,1.7)
    d.path('M 15 46 L 27 49 L 34 109 L 25 111 L 20 78 Z','B4B0AB',None)
    d.line('M -15 46 Q -1 51 15 46 M -24 78 Q -4 85 21 78','9E998D',.8)
    for sign in [-1,1]:
        x=sign*26;limb(d,[(x,53),(sign*29,77),(sign*30,100)],[10,7,6],WHITE,INK,1.2)
        p=subdraw(d,sign*30,101,.43,angle=-sign*.18);p.path('M -5 -4 L 5 -4 L 7 3 L 6 11 L 2 17 L -4 15 L -8 8 L -6 0 Z',WHITE,INK,2)
        p.line('M -4 2 L 2 6 L 4 2 M -4 7 L 1 10 M -3 11 L 1 13','797469',1.4)
        d.path([(sign*18,43),(sign*31,46),(sign*35,68),(sign*19,70)],WHITE,INK,1.6)
        d.line([(sign*28,49),(sign*29,62)],'9D998D',.7)
    d.ellipse(0,0,37,39,'F0F0D5',INK,2,n=120)
    d.path('M 22 -31 Q 38 -16 36 7 Q 31 35 4 38 L -12 37 Q 20 30 23 6 Q 28 -11 22 -31 Z','C3BEA3',None)
    d.ellipse(0,0,37,39,None,INK,2.8,n=120)
    d.path('M -9 -38 Q -15 -51 -8 -56 Q 0 -61 4 -54 Q 7 -47 -1 -45 Q -7 -45 -7 -51 L -4 -52 Q -3 -48 0 -49 Q 4 -51 0 -54 Q -6 -57 -9 -51 Q -11 -46 -6 -39 Z',INK,None)
