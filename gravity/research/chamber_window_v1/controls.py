"""Source-frame controls for the actual frontal chamber-window exchange."""
import json
import math
from pathlib import Path

START,END=8376,8397
RISK_FRAMES=(8376,8386,8392,8397)
VERSION='GRAVITY_V1_CHAMBER_WINDOW_NATIVE_1'
DATA=json.loads(Path(__file__).with_name('source_anchors.json').read_text())
FOCAL=1000.
DESIGN_POSITION=(0.,-4.,3.35)
# Retain V1's fixed chamber viewing pitch. The frontal cut has its own
# measured dolly, not a reuse/retiming of the downward-camera solve.
FORWARD=(0.,10/math.sqrt(103.24),-1.8/math.sqrt(103.24))
UP=(0.,-FORWARD[2],FORWARD[1])
RIGHT=(1.,0.,0.)


def chart_point(x,y,depth=4.):
    return tuple(DESIGN_POSITION[i]+depth*(FORWARD[i]+RIGHT[i]*(x-480)/FOCAL
                  +UP[i]*(270-y)/FOCAL) for i in range(3))


def interpolate(frame,rows):
    rows=sorted(rows)
    if frame<=rows[0][0]:return tuple(rows[0][1:])
    if frame>=rows[-1][0]:return tuple(rows[-1][1:])
    i=next(i for i in range(len(rows)-1) if rows[i][0]<=frame<=rows[i+1][0])
    a,b=rows[i],rows[i+1];h=b[0]-a[0];t=(frame-a[0])/h
    def slope(j,c):
        if j==0:return (rows[1][c]-rows[0][c])/(rows[1][0]-rows[0][0])
        if j==len(rows)-1:return (rows[-1][c]-rows[-2][c])/(rows[-1][0]-rows[-2][0])
        ha=rows[j][0]-rows[j-1][0];hb=rows[j+1][0]-rows[j][0]
        da=(rows[j][c]-rows[j-1][c])/ha;db=(rows[j+1][c]-rows[j][c])/hb
        if da*db<=0:return 0.
        u,v=2*hb+ha,hb+2*ha
        return (u+v)/(u/da+v/db)
    return tuple((2*t**3-3*t*t+1)*a[c]+(t**3-2*t*t+t)*h*slope(i,c)
          +(-2*t**3+3*t*t)*b[c]+(t**3-t*t)*h*slope(i+1,c) for c in range(1,len(a)))


def camera(frame):
    if frame!=int(frame) or not START<=frame<=END:raise ValueError('Window scope is8376–8397')
    rows=[(int(f),*r['head_center'],r['inner_head_radius']) for f,r in DATA['head_measurements'].items()]
    x,y,r=interpolate(frame,rows);first=DATA['head_measurements'][str(START)]
    depth=4.*first['inner_head_radius']/r
    head=chart_point(*first['head_center'])
    position=tuple(head[i]-depth*(FORWARD[i]+RIGHT[i]*(x-480)/FOCAL
                    +UP[i]*(270-y)/FOCAL) for i in range(3))
    return {'position':position,
            'lens':37.5,'observed_head_center':(x,y),'dolly_m':4-depth,
            'observed_inner_head_radius':r,'observed_actor_scale':r/first['inner_head_radius']}


def face(frame):
    relaxed=max(0.,min(1.,(frame-8387)/3.))
    blink=interpolate(frame,[(8376,1),(8389,1),(8391,.08),(8392,.08),(8394,1),(8397,1)])[0]
    mouth=max(0.,min(1.,(frame-8387)/2.))
    return {'brow_relax':relaxed,'eye_open':blink,'mouth_open':mouth}


def mop(frame):
    x,y=interpolate(frame,DATA['mop_screen_top_keys'])
    age=frame-8386
    return {'screen_top':(x,y),'contact':max(0.,1-abs(age)/3.) if age<3 else 0.,
            'return_ring':max(0.,1-abs(frame-8392)/7.),'tilt_radians':-.025}


POSE={
 'head':(288.9526995597043,148.60856513154016,143.2),
 'shoulder_l':(146,386),'shoulder_r':(426,390),
 'elbow_l':(129,497),'elbow_r':(428,498),
 'wrist_l':(122,617),'wrist_r':(427,618),
 'pelvis':(287,598),'chest':(287,370),
 'ankle_l':(-.98,0.,.10),'ankle_r':(-.52,.06,.10),
}
