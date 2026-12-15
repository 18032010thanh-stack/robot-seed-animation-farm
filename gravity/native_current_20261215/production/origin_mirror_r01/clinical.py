"""Observed dark tiled room: two silhouettes and visible furnishings only.

No identities, procedure, purpose or handheld-object type are inferred.
All elements are authored native polygons and curves in the canted view.
"""
import math,random
from native import mix
from support import Draw,keyed
from common import subdraw

INK='262519'

def quadpoint(q,u,v):
    a,b,c,d=q
    return ((1-u)*(1-v)*a[0]+u*(1-v)*b[0]+u*v*c[0]+(1-u)*v*d[0],(1-u)*(1-v)*a[1]+u*(1-v)*b[1]+u*v*c[1]+(1-u)*v*d[1])

def tray(d,q,color='797452'):
    d.path(q,color,INK,2)
    for i in [0,1,2,3]:
        x,y=q[i];d.line([(x,y+3),(x+5,y+75)],'413F2B',3)
    d.line([(q[0][0]+4,q[0][1]+63),(q[2][0]+4,q[2][1]+63)],'393927',3)

def room(d,f):
    d.path([(-300,-200),(1250,-200),(1250,850),(-300,850)],'393729',None)
    floor=[(-100,285),(970,143),(1220,800),(-350,800)]
    rng=random.Random(3633)
    for i in range(22):
        for j in range(15):
            u,v=i/22,j/15;du,dv=1/22,1/15
            q=[quadpoint(floor,u,v),quadpoint(floor,u+du,v),quadpoint(floor,u+du,v+dv),quadpoint(floor,u,v+dv)]
            x,y=quadpoint(floor,u+du/2,v+dv/2);light=math.exp(-((x-505)/270)**2-((y-397)/210)**2)
            col=mix('353728','A59862',light*.72+rng.random()*.07);d.path(q,col,'3A3C2D',.7)
            if rng.random()<.18:d.line([(x-4,y-3),(x+3,y+4),(x+8,y+2)],'484939',.65)
    # Wall tiles and the large interior window retain the canted angle.
    lower=[(-80,153),(824,82),(829,191),(-80,284)]
    for i in range(37):
        for j in range(5):
            q=[quadpoint(lower,i/37,j/5),quadpoint(lower,(i+1)/37,j/5),quadpoint(lower,(i+1)/37,(j+1)/5),quadpoint(lower,i/37,(j+1)/5)]
            d.path(q,mix('535641','6C6D51',rng.random()*.35),INK,.5)
    d.path([(-100,-100),(822,-100),(824,82),(-100,158)],'5B5941',INK,3)
    for xx in [-60,100,310,500,682,810]:d.path([(xx,-100),(xx+10,-100),(xx+46,91),(xx+37,95)],'2D3023','191E17',1)
    d.line([(-100,149),(820,83)],'969172',3)
    d.line([(-100,130),(820,63)],'292B20',4)
    for q in [[(110,-25),(151,-25),(15,150),(-32,154)],[(206,-38),(224,-38),(80,143),(59,146)],[(640,-50),(687,-50),(535,105),(492,110)],[(729,-48),(751,-48),(604,97),(582,99)]]:d.path(q,'9E9971',None)
    # Distant counter, sink-like basin and framed wall marks, without labels.
    d.line([(-30,102),(171,84),(215,95),(148,112),(-25,128)],'333629',3)
    d.path([(33,101),(108,94),(137,105),(60,112)],'7E7D60','2C3024',1.5)
    d.line('M 165 104 L 163 92 L 174 90 L 186 94','3A3D2C',3)
    for x,y,w,h in [(297,15,76,48),(411,-4,51,51),(480,2,32,44)]:
        d.path([(x,y),(x+w,y-7),(x+w,y+h-7),(x,y+h)],'25291F',INK,1)
        d.path([(x+9,y+6),(x+w-9,y),(x+w-9,y+h-15),(x+9,y+h-9)],'86866A',None)
    d.path([(827,-100),(1080,-100),(1080,190),(829,191)],'262C20','181D16',3)
    for x in [846,902,958]:
        d.path([(x,29),(x+18,28),(x+18,48),(x,49)],'11170F',None);d.line([(x+23,69),(x+23,91)],'6D7053',2)
    d.path([(742,116),(767,113),(771,180),(747,185)],'292D20',INK,1.4)
    for x in range(750,766,4):d.line([(x,125),(x+2,174)],'5B5E43',.8)
    # Broad cast shadows under fixtures and the standing figures are native polygons.
    for q in [[(451,270),(480,261),(691,348),(724,391),(691,404),(465,299)],[(469,414),(533,422),(410,701),(288,710)],[(234,331),(297,321),(186,624),(83,651)],[(747,425),(795,431),(932,606),(879,627)]]:d.path(q,'343524',None)
    # Rear trolley and thin stand.
    tray(d,[(148,245),(324,223),(339,270),(165,293)],'5E6247')
    d.ellipse(201,254,27,9,'8A8B65',INK,2,angle=-.15,n=60)
    for j in range(8):d.ellipse(181+j*6,253,1,2,'353B2B',None,n=12)
    d.path([(242,248),(285,241),(295,253),(251,261)],'8A8967',INK,1.5)
    for j in range(6):d.line([(251+j*5,248),(255+j*5,255)],'464B35',1)
    d.line('M 175 117 L 248 111 M 189 117 L 232 354 M 233 351 L 196 363 M 233 351 L 265 355','5F6248',4)
    d.line('M 193 119 L 235 353','929273',1)
    d.path([(181,128),(195,127),(202,164),(188,166)],'B5B191','454933',1.2)
    d.line('M 192 165 Q 196 191 204 208 L 211 251','585D40',1.1)
    # Long central table/bed, mattress, rails, wheels and lower pedestal.
    d.path([(235,298),(642,244),(666,309),(251,366)],'3C432F',INK,2.5)
    d.path([(255,292),(628,249),(645,294),(269,344)],'7E8060',INK,2)
    d.path([(388,283),(544,263),(554,305),(380,330)],'D1C99C','8B8A62',2)
    d.path([(261,298),(323,287),(334,316),(271,331)],'41452E',INK,2)
    d.path([(580,265),(601,260),(613,292),(591,296)],'3B412C',INK,2)
    d.line('M 240 300 L 632 247 Q 654 247 658 260 L 665 303 Q 664 316 648 318 L 254 371','565B41',6)
    d.line('M 239 300 L 632 247 Q 654 247 658 260 L 665 303','979674',1.6)
    d.line('M 254 349 L 650 301 M 255 361 L 656 313','282F20',4)
    for x,y in [(253,352),(647,304)]:
        d.line([(x,y),(x+5,y+24)],'494E36',4);d.ellipse(x+5,y+27,10,6,'252D1D','41492E',1,n=36)
    d.path([(436,341),(515,333),(533,401),(421,415)],'62664A',INK,2)
    d.path([(410,391),(557,373),(568,433),(392,454)],'95916B',INK,2)
    d.path([(412,385),(435,383),(435,397),(410,400)],'4A5038',INK,1)
    # Foreground tray and the observed small dish/rectangular pieces.
    tray(d,[(103,374),(225,351),(253,405),(73,427)],'B2AB7C')
    d.ellipse(135,377,20,8,'D0C69B','565B3B',1.6,angle=-.15,n=60)
    d.path([(175,373),(211,368),(216,377),(178,383)],'3B422A',INK,1.0)
    d.path([(176,387),(213,380),(217,390),(178,396)],'3B422A',INK,1.0)
    d.path([(111,395),(142,389),(146,401),(115,407)],'918D65',INK,1.0)
    # Rolling stool at screen right.
    d.ellipse(778,399,39,24,'23291B','151B12',2,n=80)
    d.path('M 739 399 L 741 417 Q 775 441 813 411 L 816 398 Q 778 420 739 399 Z','252C1B',INK,1.4)
    d.line('M 776 422 L 780 477','5E6544',7);d.line('M 778 423 L 782 475','8F9465',1.5)
    for x,y in [(732,463),(815,458),(842,503),(786,522),(737,510)]:
        d.line([(780,473),(x,y)],'555F3E',5);d.ellipse(x,y+3,7,4,'252D1C',INK,1,n=30)
    # Cables and drain remain environmental marks, not procedural claims.
    d.line('M -20 361 Q 92 370 164 357 Q 243 354 284 386 M -20 391 Q 130 398 208 384 M 110 418 Q 161 454 78 550 M 664 335 Q 689 385 640 433 Q 601 466 630 540','2D3522',2)
    d.ellipse(935,519,20,13,'777E51',INK,1,n=64)
    for yy in [-6,0,6]:d.line([(920,519+yy),(950,519+yy)],'343E24',2)
    # Native overhead cylindrical lamp, seen from the high canted angle.
    d.line('M 447 -60 L 455 38','31362A',5)
    d.ellipse(449,57,71,24,'7F8060','282D21',2,n=100)
    d.path('M 378 57 L 381 84 Q 448 112 520 78 L 520 56 Q 450 82 378 57 Z','555B42','292F20',2)
    for i in range(11):
        x=383+i*12;d.line([(x,67+8*math.sin(i/10*math.pi)),(x+2,88+8*math.sin(i/10*math.pi))],'303724',1)
    d.line('M 429 99 L 431 122 M 469 96 L 471 115','252D1E',3)

def silhouettes(d,f):
    # Rear figure's coat/arm and the thin bright object are distinct native marks.
    d.path('M 457 158 Q 449 151 455 138 L 455 132 Q 462 122 472 127 L 478 135 L 476 155 Q 499 165 505 188 L 506 205 Q 524 213 519 230 L 515 264 L 435 275 L 440 217 L 435 190 Q 416 203 403 194 Q 396 187 405 180 L 446 159 Z','020402',None)
    d.line('M 407 166 L 383 154','B7BA8C',1.5)
    # Foreground black silhouette, with no invented face or identifying details.
    d.path('M 490 255 Q 480 247 485 230 Q 483 210 494 205 Q 505 201 514 210 L 521 227 Q 521 243 516 253 L 529 265 Q 550 270 552 296 L 554 319 L 545 340 L 539 428 Q 524 439 503 437 L 459 434 L 465 354 L 464 324 Q 451 341 441 329 Q 434 324 442 309 L 466 273 Z','010301',None)
    d.path('M 468 432 L 491 435 L 496 490 L 494 509 L 477 511 L 470 490 Z','010301',None)
    d.path('M 506 433 L 531 428 L 531 486 L 527 507 L 512 509 L 509 484 Z','010301',None)
    d.ellipse(479,506,19,9,'010301',None,angle=.13,n=54)
    d.path('M 508 490 Q 518 484 529 490 L 533 509 Q 522 521 509 511 Z','010301',None)
    return (386,155)
