"""Source-directed native guards, hands and child view, F4307..4395.

All coordinates are authored paths. No raster/source asset is read.
The child body paths adapt the frozen all-fours construction by visual_reference:
chamber_chalk_3900_r01/art.py SHA99926e012ef7d2f1919214a11f5c932816a00c686b45c69e10b32d98ab61e341.
Its fixed rear-quarter pose is locally narrowed for the observation-window view.
"""
import math,random
from native import Canvas,path_points,mix
from support import Draw,keyed,ease,clamp

INK='211D30';OLIVE='908E7F';LIT='A6A193';MID='7D7D75';SHADE='494858';DEEP='2A2A45';SKIN='D6A16F';SKSH='9F725C'

def subdraw(d,x,y,s=1,sy=None,angle=0):
    xx,yy=d.points([(x,y)])[0];return Draw(d.c,xx,yy,d.sx*s,d.sy*(s if sy is None else sy),d.angle+angle)

def vec(f,keys):return tuple(keyed(f,[(a,p[i]) for a,p in keys]) for i in range(len(keys[0][1])))

def sample_path(p,n=100,closed=True):
    pts=path_points(p)
    if closed:pts=pts+[pts[0]]
    lengths=[0]
    for a,b in zip(pts,pts[1:]):lengths.append(lengths[-1]+math.dist(a,b))
    out=[];i=0
    for k in range(n):
        u=lengths[-1]*k/(n if closed else max(1,n-1))
        while i<len(lengths)-2 and lengths[i+1]<u:i+=1
        t=(u-lengths[i])/max(1e-9,lengths[i+1]-lengths[i]);a,b=pts[i:i+2];out.append((a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t))
    return out

def blend(a,b,t,n=110,closed=True):
    aa,bb=sample_path(a,n,closed),sample_path(b,n,closed)
    return [(x*(1-t)+u*t,y*(1-t)+v*t) for (x,y),(u,v) in zip(aa,bb)]

def path_morph(d,a,b,t,fill,stroke=INK,w=1.5):d.path(blend(a,b,t),fill,stroke,w)

def coin(d,x,y,rx=15,ry=8,tilt=0,glint=0):
    p=subdraw(d,x,y,1,angle=tilt)
    p.ellipse(0,0,rx,ry,'DCA93B','71532A',1.6,n=72)
    p.ellipse(-rx*.06,-ry*.08,rx*.79,ry*.73,'F1C454','A5792D',1,n=72)
    p.line([(-rx*.6,-ry*.54),(0,-ry*.76),(rx*.54,-ry*.5)],'FFE2A2',.8)
    if glint:
        r=glint;p.path([(-rx-r,0),(-rx-1,-1),(-rx,-r),(-rx+1,-1),(-rx+r,0),(-rx+1,1),(-rx,r),(-rx-1,1)],(1.6,1.4,.96,1),None)

def hand_down(d,x,y,s=1,angle=0,open=False):
    p=subdraw(d,x,y,s,angle=angle)
    if open:
        p.path('M -7 -5 L 7 -4 L 10 7 L 14 17 L 14 28 L 11 31 L 8 18 L 9 34 L 6 37 L 3 19 L 3 38 L 0 39 L -3 20 L -3 35 L -6 34 L -7 16 L -11 7 L -10 0 Z',SKIN,INK,1.4)
        p.line('M -3 8 L 2 15 M 1 5 L 7 12 M -3 21 L -2 28 M 6 21 L 7 28','86604F',.7)
    else:
        p.path('M -7 -6 L 7 -3 L 10 9 L 17 16 Q 25 20 24 25 L 20 28 L 15 23 L 18 31 L 14 35 L 7 30 L 3 32 L -4 27 L -9 17 L -11 4 Z',SKIN,INK,1.4)
        p.path('M -8 9 L -3 17 L 7 22 L 18 26 L 18 30 L 13 33 L 6 28 L 2 30 L -5 25 Z',SKSH,None)
        p.line('M 9 14 Q 17 14 19 21 L 14 25 M 5 21 L 9 28 M 0 18 L 4 25','62494A',.8)

def near_head(d,turn=0):
    a='M -18 0 Q -41 5 -46 32 Q -49 56 -35 80 L -28 100 L -11 120 Q 8 133 23 123 L 31 110 L 29 99 L 40 95 L 30 85 L 33 64 Q 36 36 21 14 Q 2 -6 -18 0 Z'
    b='M -18 0 Q -43 7 -45 34 Q -48 58 -38 83 L -30 108 Q -13 134 7 137 Q 27 136 36 111 L 42 83 L 43 49 Q 39 15 18 4 Q 1 -7 -18 0 Z'
    path_morph(d,a,b,turn,SKIN,INK,1.6)
    a='M -42 25 L -35 50 L -27 67 L -14 75 L -2 104 L 19 123 Q 7 134 -12 119 L -28 100 L -35 80 Q -49 56 -42 25 Z'
    b='M -44 28 L -28 51 L -24 73 L -8 87 L -4 111 L 20 134 Q 1 145 -17 126 L -30 108 L -39 80 Z'
    path_morph(d,a,b,turn,'795A50',None,0)
    a='M -44 31 Q -42 7 -18 0 Q 2 -6 21 14 L 32 34 L 12 32 L -9 44 L -30 52 L -33 71 L -41 60 Z'
    b='M -44 31 Q -42 7 -18 0 Q 1 -7 18 4 Q 35 13 42 38 L 22 31 L 2 33 L -22 49 L -29 65 L -39 59 Z'
    path_morph(d,a,b,turn,'805F3D',INK,1.1)
    d.path('M -45 32 L -34 39 L -30 55 L -30 76 L -38 75 L -44 60 Z','302C38',None)
    p=subdraw(d,-27+turn*2,62)
    p.path('M -4 -9 Q 6 -14 9 -2 L 10 13 L 5 19 L -2 13 Q -8 4 -4 -9 Z','C3946C','6D4E43',.9)
    p.line('M -2 -5 Q 6 -9 6 3 L 2 8 L 5 14','8A604D',.7)
    ex=25*(1-turn)+5*turn;ey=64+7*turn
    d.path([(ex-7,ey-12),(ex-1,ey-16),(ex+6,ey-12),(ex+7,ey-8),(ex-5,ey-8)],'3B2B29',None)
    d.line([(ex-5,ey),(ex+3,ey+2),(ex+6,ey)],'392A2D',1.7)
    if turn>.08:
        ex2=30+turn*3;ey2=64+4*turn
        d.path([(ex2-4,ey2-12),(ex2+2,ey2-15),(ex2+5,ey2-11),(ex2+4,ey2-7),(ex2-4,ey2-8)],'3B2B29',None)
        d.line([(ex2-3,ey2),(ex2+4,ey2)],'392A2D',1.5)
    d.line(blend('M25 72 L28 86 L38 93 L27 95','M15 77 L13 96 Q21 102 30 96',turn,30,False),'674B40',1.5)
    path_morph(d,'M26 102 Q31 106 35 103 L32 108 L27 108 Z','M7 111 Q19 116 30 109 Q25 123 14 120 Z',turn,'5A3D37',None,0)
    d.line(blend('M25 113 L29 114','M10 126 Q18 130 25 125',turn,16,False),'E2AB76',1.0)
    d.line([(-9,81),(-5+turn*12,98),(3+turn*10,111)],'A87853',.7)
    d.line([(29,108),(42,110)],'D9BB7B',.65)

def far_head(d,tilt=0):
    p=subdraw(d,0,0,1,angle=tilt)
    p.path('M -28 23 Q -29 4 -9 0 Q 15 -2 30 14 L 34 36 L 30 59 L 36 65 L 26 69 L 25 80 Q 20 94 11 92 L -8 78 L -24 62 L -29 45 Z','D2AA7A',INK,1.3)
    p.path('M -27 22 L -16 36 L -14 55 L -2 68 L 9 91 L -8 78 L -24 62 L -29 45 Z','756255',None)
    p.path('M -27 24 Q -29 4 -9 0 Q 15 -2 30 14 L 34 26 L 17 24 L 4 20 L -14 22 L -17 41 L -27 45 Z','84613D',INK,1.2)
    p.path('M -13 2 Q 4 -3 27 13 L 31 23 L 7 14 L -17 8 Z','B18B50',None)
    p.path('M 24 12 Q 28 0 36 -1 L 44 0 L 35 5 L 30 12 L 39 3 L 44 3 L 34 11 Z','92703E',INK,.8)
    p.path('M -18 38 Q -11 34 -8 43 L -7 53 L -12 56 L -17 50 Z','C3956A','80614D',.7)
    p.line('M -15 41 L -12 45 L -13 50','86634D',.6)
    p.path('M 13 40 Q 21 36 27 41 L 26 45 Q 19 41 13 44 Z','59412F',None)
    p.path('M 13 48 Q 21 43 28 48 Q 24 56 17 54 Z','E4DDC4',INK,.75)
    p.ellipse(23,49,2.2,4.0,'657875','302B36',.5,n=32);p.ellipse(24,48,1,1.8,'292735',None,n=20)
    p.line('M 26 51 L 26 60 L 32 64 L 26 66 M 16 72 L 27 74 M 18 80 L 23 81','795945',.75)

def near_guard(d,turn=0):
    # Absolute source4320 body view; the shoulder/arm and head have local pose keys.
    x=-38*turn;y=7*turn;p=subdraw(d,494+x,9+y)
    p.path('M 45 349 L 118 374 Q 160 394 172 435 L 183 566 L 144 570 L 122 454 L 27 425 Z',OLIVE,INK,1.7)
    p.path('M 79 385 L 137 415 L 148 444 L 157 562 L 145 566 L 122 454 L 57 431 Z',SHADE,None)
    p.path('M -64 371 Q -12 365 59 389 L 89 411 Q 105 432 100 450 L 107 565 L 47 566 L 39 451 L -40 446 Q -70 432 -73 409 Z',OLIVE,INK,1.7)
    p.path('M -66 385 Q -20 390 14 407 L 39 444 L 81 447 L 99 440 L 90 453 L 39 451 L -40 446 Q -72 431 -73 408 Z',DEEP,None)
    p.path('M 67 451 L 79 453 L 87 558 L 72 560 Z',MID,None)
    p.line('M 45 452 L 50 560 M 86 453 L 94 559 M 52 398 Q 63 416 78 422 L 89 415','555350',.9)
    p.path('M -46 113 L -63 151 Q -82 157 -96 176 L -69 225 L -66 295 L -68 369 L -45 390 L 55 380 L 65 316 L 54 244 L 49 184 Q 32 164 8 166 L -17 168 Z',OLIVE,INK,1.7)
    p.path('M -63 154 Q -76 163 -80 186 L -51 216 L -51 263 L -35 300 L -29 368 L 2 382 L -49 388 L -68 370 L -65 294 L -69 225 L -96 176 Z',MID,None)
    p.path('M -52 190 L -39 205 L -35 227 L -9 245 L 23 250 L 34 273 L 47 348 L 53 380 L 65 316 L 54 244 L 49 184 L 27 168 L 8 168 Z','959384',None)
    p.path('M -39 101 L -16 103 L 3 127 L 18 159 L -29 165 L -56 166 Z',SKIN,INK,1.1)
    p.path('M -39 103 L -30 108 L -19 151 L -27 158 L -41 137 Z','7D6258',None)
    p.path('M -42 103 L -32 103 L -17 157 L -2 164 L 24 158 L 22 167 L -59 168 L -51 139 Z','6F756F',INK,1.1)
    p.path('M -46 119 L -32 119 L -24 158 L -48 160 Z',DEEP,None)
    p.line('M -48 165 L 22 167 L 17 177 L -49 176','B9A488',1)
    p.line('M 13 178 Q 27 213 31 260 L 37 318 L 30 368','4E4947',1.0)
    for yy,xx in [(181,13),(224,26),(280,33),(334,36)]:p.ellipse(xx,yy,1.5,2.1,'353236',None,n=24)
    p.line('M -48 256 Q -20 247 -8 261 M 42 263 Q 53 253 59 259 M -60 303 Q -49 309 -45 323','5E5B52',.9)
    p.path('M -71 369 L 56 365 L 57 380 L -68 390 Z','201D29',INK,1.1)
    p.path('M -64 388 L 55 380 L 54 391 L -64 402 Z','A29C8A','4B4449',.8)
    # Far arm remains attached at the shoulder and rests beside the thigh.
    p.path('M 38 180 Q 50 174 60 199 L 75 253 L 97 325 L 106 363 L 90 370 L 72 332 L 53 280 L 35 233 Z',OLIVE,INK,1.5)
    p.path('M 48 189 L 57 207 L 70 254 L 88 325 L 99 362 L 91 367 L 72 332 L 53 280 L 40 236 Z',MID,None)
    hand_down(p,104,370,.85,-.1,True)
    aa='M -84 167 Q -102 165 -110 184 L -137 276 Q -153 312 -133 329 L -40 373 L -14 355 L -85 309 L -54 242 Q -43 200 -57 180 Z'
    bb='M -81 172 Q -99 169 -111 190 L -165 291 Q -182 316 -159 336 L -66 415 L -39 400 L -115 320 L -66 258 Q -40 208 -58 185 Z'
    path_morph(p,aa,bb,turn,LIT,INK,1.8)
    path_morph(p,'M -124 295 L -137 305 L -133 322 L -39 367 L -20 355 L -85 310 Z','M -155 307 L -165 316 L -154 331 L -64 408 L -45 398 L -115 320 Z',turn,SHADE,None,0)
    path_morph(p,'M -88 184 L -98 213 L -110 255 L -118 283 L -96 291 L -76 252 L -61 219 Z','M -85 190 L -100 215 L -116 252 L -139 288 L -121 302 L -87 265 L -62 225 Z',turn,OLIVE,None,0)
    wx=-14-25*turn;wy=355+45*turn
    p.path([(wx-11,wy-6),(wx+4,wy-2),(wx+5,wy+8),(wx-9,wy+12)],'6C6B67',INK,1)
    hand_down(p,wx+5,wy+12,1.0,-.16)
    hp=subdraw(p,0,-4*turn,1,angle=-.04*turn);near_head(hp,turn)

def far_guard(d,turn=0):
    p=subdraw(d,660-4*turn,112+3*turn)
    p.path('M -37 253 Q 11 245 64 276 L 82 306 L 87 410 L 60 423 L 48 320 L -8 310 Z',OLIVE,INK,1.4)
    p.path('M 12 268 L 50 294 L 58 320 L 68 420 L 60 423 L 48 320 L 7 309 Z',MID,None)
    p.path('M -52 251 L -10 251 L 44 278 L 58 307 L 57 411 L 20 417 L 9 321 L -43 306 Z',OLIVE,INK,1.4)
    p.path('M -35 270 L 1 286 L 14 314 L 25 414 L 20 417 L 9 321 L -43 306 Z',SHADE,None)
    p.line('M 32 313 L 38 408 M 67 313 L 75 400 M 9 289 L 25 302 L 38 299','58594F',.8)
    for x,y in [(22,391),(61,372)]:
        p.path([(x-10,y),(x+12,y-2),(x+12,y+47),(x+28,y+54),(x+32,y+63),(x-11,y+65),(x-14,y+55)],'282327',INK,1.3)
        p.line([(x-7,y+6),(x-4,y+43),(x+14,y+50)],'51443E',.7)
    p.path('M -26 67 L -38 84 L -53 88 Q -72 100 -80 116 L -72 175 L -48 254 L 20 273 L 37 246 L 15 176 L 0 123 L -11 101 Z',OLIVE,INK,1.5)
    p.path('M -48 96 L -62 111 L -54 145 L -35 170 L -25 226 L -6 262 L -48 254 L -72 175 L -80 116 Z',MID,None)
    p.path('M -27 67 L -11 74 L -10 105 L -25 112 L -38 92 Z',SKIN,INK,1)
    p.path('M -32 84 L -25 98 L -12 108 L -9 118 L -50 105 L -41 89 Z','79827B',INK,.9)
    p.line('M -15 121 L -6 169 L 4 211 L 13 257','55544B',.8)
    for x,y in [(-13,129),(-5,174),(3,213),(10,246)]:p.ellipse(x,y,1.2,1.7,'3C3837',None,n=22)
    p.path('M -4 119 Q 7 118 15 141 L 38 185 L 54 226 L 72 260 L 62 270 L 47 250 L 28 208 L 1 170 Z',LIT,INK,1.3)
    p.path('M 15 143 L 37 185 L 52 227 L 68 259 L 62 265 L 47 250 L 28 208 Z',MID,None)
    hand_down(p,68,267,.75,.05,True)
    p.path('M -64 104 Q -74 100 -79 120 L -57 175 L 13 265 L 36 269 L 36 253 L -22 181 L -39 125 Z',LIT,INK,1.5)
    p.path('M -69 125 L -52 170 L 19 259 L 34 265 L 36 269 L 13 265 L -57 175 L -79 121 Z',SHADE,None)
    p.line('M -59 128 L -44 158 M -25 183 L -7 212','6B6A5E',.8)
    hand_down(p,32,268,.95,-.12,True)
    far_head(p,turn*.12)

# Adapted semantic path recipe, not image-derived geometry. Original frozen
# low pose lowers shoulders while the palms and knees remain grounded.
CHILD={
'pants':'M345 374 Q366 377 372 397 L369 428 L358 454 L354 477 L320 490 L291 492 L283 485 L291 460 L302 420 L313 392 Q327 378 345 374 Z',
'pants_shadow':'M345 383 Q358 395 352 421 L339 452 L335 478 L300 487 L291 492 L283 485 L291 460 L302 420 L313 392 Q327 378 345 374 Z',
'far_arm':'M269 372 L283 383 L278 415 L273 447 L282 480 L277 490 L265 490 L264 478 L258 443 L258 409 Z',
'far_hand':'M279 478 L291 480 L291 490 L281 496 L269 493 L264 495 L259 491 L269 485 Z',
'shirt':'M277 341 Q301 343 324 356 L349 374 L344 403 L313 394 L285 379 L271 361 Z',
'shirt_shadow':'M277 359 L304 374 L345 395 L344 403 L313 394 L285 379 L271 361 Z',
'far_foot':'M355 452 L367 452 Q376 454 385 460 L398 454 Q405 454 410 461 L424 475 Q431 481 426 485 Q423 490 417 486 L402 478 L392 474 L370 475 L355 467 Z',
'near_foot':'M329 469 Q336 463 341 465 Q347 468 349 476 L364 481 Q374 482 373 487 Q372 491 362 493 L345 487 Q333 488 328 483 Z',
'near_sleeve':'M223 354 Q231 348 243 354 L253 383 L232 389 Z',
'near_arm':'M234 386 L251 382 L254 408 L261 438 L264 460 L272 480 L263 488 L250 486 L248 477 L247 456 L239 432 L236 410 Z',
'near_hand':'M252 478 L267 480 L274 486 L270 492 L257 495 L246 493 L241 495 L238 491 L242 486 L251 484 Z'}

def window_child(d,f):
    x,y=vec(f,[(4337,(380,377)),(4395,(373,348))]);sx,sy=.48,.7
    p=subdraw(d,x-300*sx,y-490*sy,sx,sy)
    p.ellipse(326,493,115,12,'51525E',None,n=72)
    for key in ['far_foot','pants','pants_shadow','far_arm','far_hand','shirt','shirt_shadow','near_foot','near_sleeve','near_arm','near_hand']:
        q=path_points(CHILD[key])
        if key in ['shirt','shirt_shadow','near_sleeve','near_arm','far_arm']:q=[(xx,yy+19*clamp((490-yy)/145)) for xx,yy in q]
        col='828391' if key=='pants' else '636878' if key=='pants_shadow' else '89949F' if key in ['shirt','near_sleeve'] else '617586' if key=='shirt_shadow' else 'CAD0D8'
        p.path(q,col,None if 'shadow' in key else INK,2.3)
    for q in ['M242 403 L247 430 L256 478','M267 419 L272 478','M340 391 Q330 420 322 447 L314 475','M350 433 L343 451 M356 458 L366 463','M245 490 L260 489 M265 491 L280 489','M338 477 L351 483 M398 463 L415 478']:p.line(q,'555E70',1.2)
    for q in ['M289 369 L298 372 L295 379 L289 376 L287 384 L294 386','M307 376 Q300 372 301 381 Q302 389 308 388 L309 383 L305 382']:p.line(q,'4B5C68',1.4)
    hx,hy=x+(230-300)*sx,y+(349-490)*sy
    hp=subdraw(d,hx,hy,.7)
    hp.ellipse(0,0,43,44,'CFD4D8',INK,2.2,n=100)
    hp.path('M -40 -7 Q -30 26 -4 36 Q 25 38 40 18 Q 30 44 1 44 Q -28 44 -40 22 Z','A9BCC8',None)
    hp.ellipse(0,0,43,44,None,INK,2.2,n=100)
    hp.line('M -6 -43 Q -12 -58 -1 -59 Q 10 -60 11 -52 Q 10 -44 2 -48 Q -2 -50 2 -53',INK,2.1)
    return hx,hy
