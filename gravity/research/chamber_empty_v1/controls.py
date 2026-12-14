"""Observed PART05_005 events; one inferred static room and continuous camera."""
import math
START,END=8437,8521
RISK_FRAMES=(8437,8456,8521)
VERSION='GRAVITY_V1_CHAMBER_EMPTY_NATIVE_1'
REFERENCE_SHA256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
DESIGN_POSITION=(0.,-8.,.85)
END_POSITION=(-.3066181307895831,-6.363596363752459,.8303782906793161)
PITCH=math.atan(14./600.)
FOCAL=600.
FORWARD=(0.,math.cos(PITCH),-math.sin(PITCH))
RIGHT=(1.,0.,0.)
UP=(0.,math.sin(PITCH),math.cos(PITCH))
WALL_H=((.6860104137602316,-.028243362808465705,166.00238616117036),
        (-.13360594049479566,.8922502706010391,-1.7136811277030497),
        (-.0005957217586869138,-.00005962458853367384,1.))
WINDOW_OUTER=((509.,62.),(649.,78.),(648.,184.),(508.,175.))
WINDOW_OPENING=((520.,73.),(639.,86.),(638.5,170.),(520.,163.))
BASIN_CENTER=(-.8078919,-4.5016331)
BASIN_RADIUS=1.0759663


def clamp(x):return max(0.,min(1.,float(x)))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def check(frame):
    if frame!=int(frame) or not START<=frame<=END:raise ValueError('Empty chamber scope is8437–8521')


def state(frame):
    check(frame)
    # Source camera settles at8476. The chosen metric dolly is inferred;
    # measured window center/width provide analytic lens/shift controls.
    progress=clamp((frame-START)/39.)**2
    return dict(frame=frame,camera_progress=progress,
        camera_position=tuple(a+(b-a)*progress for a,b in zip(DESIGN_POSITION,END_POSITION)),
        window_center=(578.5-26.*progress,124.75-28.25*progress),
        window_width=141.-4.*progress,
        warm=smooth((frame-8442)/12.),
        dark_print=1.-smooth((frame-8444)/11.),
        white_print=smooth((frame-8463)/13.),
        granular=smooth((frame-8472)/25.),
        cleaner_peek=smooth((frame-8442)/7.),
        glint=math.exp(-((frame-8476.)/3.)**2),
        sweep=math.exp(-((frame-8474.)/5.)**2))


def warp(x,y):
    h=WALL_H;w=h[2][0]*x+h[2][1]*y+h[2][2]
    return ((h[0][0]*x+h[0][1]*y+h[0][2])/w,
            (h[1][0]*x+h[1][1]*y+h[1][2])/w,w)


def chart_ray(x,y):
    d=tuple(FORWARD[i]+RIGHT[i]*(x-480.)/FOCAL+UP[i]*(270.-y)/FOCAL for i in range(3))
    length=math.sqrt(sum(v*v for v in d))
    return DESIGN_POSITION,tuple(v/length for v in d)


def ground_point(x,y,z=0.):
    origin,d=chart_ray(x,y)
    if abs(d[2])<1.e-8:raise ValueError('Ground guide lies on horizon')
    t=(z-origin[2])/d[2]
    if t<=0:raise ValueError('Ground guide is behind camera')
    return tuple(origin[i]+t*d[i] for i in range(3))
