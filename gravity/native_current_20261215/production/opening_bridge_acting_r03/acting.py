"""Two distinct speech gestures in body space, independent of camera push."""
import math
from native import halo
from drawing import Actor, SUIT, SHADE, GOLD, INK
from common import pose, keyed, lerp, ease, morph
from heads import hero_head, FACE, FACESH
from actors import speech_body, speech_collar, sleeve
from controls import arm_pose

def hero_speech(c,frame):
    t=ease((frame-854)/61)
    def bodywarp(x,y):
        yy=keyed(y,[(190,168),(235,190),(300,233),(350,270),(420,310),(470,337),(500,357),(600,447),(740,574)])
        return (lerp(496+(x-500)*.59,x,t),lerp(yy,y,t))
    d=Actor(c,warp=bodywarp)
    hx=lerp(492,513,t);hy=lerp(140,138,t);hs=lerp(.32,.50,t)
    halo(c,lerp(503,513,t),lerp(116,125,t),lerp(56,91,t),lerp(57,95,t),lerp(-.12,0,t),1.15)
    speech_body(d)
    # Preserve the established head, expression and camera controls.
    down=1-ease((frame-854)/23)
    mouth=keyed(frame,[(854,.05),(861,.45),(867,.15),(873,.7),(879,.2),(885,.7),(891,.2),(899,.55),(907,.35),(915,.8)])
    closed=keyed(frame,[(854,.65),(866,.15),(878,.05),(888,.25),(899,.7),(905,1),(915,1)])
    hero_head(pose(c,hx,hy,hs,0,(500,150)),down=down,expression='speech' if frame>859 else 'rest',mouth=mouth,closed=closed)

    # Keep the hanging arm, small offer, release, second offer, and chest beat
    # separate from the shot's camera growth. The old single morph conflated them.
    ctl = arm_pose(frame)
    shoulder, elbow, wrist = ctl['shoulder'], ctl['elbow'], ctl['wrist']
    projected_shoulder = bodywarp(*shoulder)
    wanted_shoulder = (lerp(421,390,t), lerp(205,268,t))
    dx = wanted_shoulder[0] - projected_shoulder[0]
    dy = wanted_shoulder[1] - projected_shoulder[1]
    def armwarp(x,y):
        u,v = bodywarp(x,y)
        return u+dx,v+dy
    fore = Actor(c, warp=armwarp)
    sleeve(fore, shoulder, elbow, wrist, upper=34, lower=24)
    u = ctl['chest_blend']
    hang_angle = math.atan2(wrist[1]-elbow[1], wrist[0]-elbow[0])-math.pi/2
    hand = pose(fore, wrist[0], wrist[1], .90, lerp(hang_angle,0,u))
    hang='M -14 -3 L 13 -3 L 13 29 L 17 41 L 15 52 L 10 61 L 7 61 L 7 49 L 5 65 L 1 69 L -2 68 L -2 51 L -4 68 L -8 70 L -11 67 L -10 50 L -14 64 L -18 65 L -20 61 L -17 44 L -24 51 L -27 48 L -24 38 L -17 29 Z'
    gest='M -4 -18 Q 16 -10 24 -24 L 28 -43 L 28 -66 Q 30 -75 36 -70 L 39 -59 L 39 -43 Q 43 -29 49 -34 L 80 -61 L 92 -73 Q 98 -78 102 -72 Q 104 -68 99 -63 L 76 -40 L 104 -63 Q 111 -70 116 -64 Q 119 -59 112 -54 L 86 -30 L 112 -49 Q 120 -54 123 -48 Q 125 -44 118 -39 L 92 -19 L 111 -31 Q 118 -34 120 -29 Q 123 -24 115 -20 L 96 -6 L 74 9 L 48 22 L 28 28 L -3 28 Z'
    morph(hand,hang,gest,u,FACE,INK,2.8)
    morph(hand,'M -15 3 L -8 3 L -8 32 L -12 45 L -17 61 L -19 62 L -17 44 L -23 49 L -24 47 L -20 36 L -16 27 Z',
          'M 0 -15 Q 17 -6 26 -24 L 28 -44 L 28 -65 Q 31 -70 33 -66 L 35 -40 Q 33 -17 23 -9 L 16 -5 L 1 -4 Z',u,FACESH,None,0)
    for a,b in [('M -7 38 L -9 51','M 50 -34 Q 58 -42 76 -55'),('M 0 39 L -1 53','M 60 -20 L 85 -44'),('M 7 37 L 6 49','M 67 -9 L 93 -29')]:
        morph(hand,a,b,u,None,'8D604B',1.1,False)
    speech_collar(d)
