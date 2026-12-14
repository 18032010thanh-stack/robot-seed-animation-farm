"""Shared, authored 3D sections for the cleaner R02 skin and cloth.

Coordinates are anatomical controls, not source raster samples. Every front
ink and rear hair point uses the same closed skull support. Local front -Y.
"""
from __future__ import annotations
import math

# z, frontal half-width, front-Y, back-Y, all in half-head-height units.
# The cheek/chin and occiput deliberately differ from an ellipsoid.
SKULL_SECTIONS=(
    (-1.,0.,-.24,-.24),(-.96,.23,-.65,.13),(-.86,.46,-.85,.46),
    (-.68,.69,-.91,.77),(-.45,.85,-.96,.96),(-.15,.93,-1.02,1.04),
    (.15,.95,-.99,1.055),(.40,.92,-.91,.98),(.64,.80,-.77,.83),
    (.82,.60,-.56,.63),(.94,.35,-.31,.35),(1.,0.,0.,0.))


def section(z):
    z=max(-1.,min(1.,float(z)))
    for a,b in zip(SKULL_SECTIONS,SKULL_SECTIONS[1:]):
        if a[0]<=z<=b[0]:
            t=(z-a[0])/(b[0]-a[0]);t=t*t*(3.-2.*t)
            return tuple(a[i]+(b[i]-a[i])*t for i in (1,2,3))
    return SKULL_SECTIONS[-1][1:]


def point(radius,z,theta,offset=0.):
    rx,front,back=section(z);centre=(front+back)*.5;ry=(back-front)*.5
    return ((rx*radius+offset)*math.cos(theta),centre*radius+(ry*radius+offset)*math.sin(theta),z*radius)


def front_depth(x,z,radius,offset=0.):
    rx,front,back=section(z/radius);rx=max(1e-8,rx*radius)
    centre=(front+back)*radius*.5;ry=(back-front)*radius*.5
    return centre-ry*math.sqrt(max(0.,1.-(x/rx)**2))-offset


def facial_x(x,z,radius):
    # Preserve inherited angular feature placement while changing support.
    old=radius*(.91 if z<0 else .98)*math.sqrt(max(.01,1-(z/radius)**2))
    new=section(z/radius)[0]*radius
    return x*new/old


# z,width,front,back; the back is buried in the continuous facial support.
NOSE_SECTIONS=((.36,.025,-.985,-.87),(.26,.065,-1.075,-.87),
               (.12,.10,-1.19,-.88),(-.03,.155,-1.29,-.88),
               (-.18,.205,-1.325,-.88),(-.29,.19,-1.29,-.87),
               (-.38,.125,-1.14,-.86),(-.43,.02,-.94,-.85))
