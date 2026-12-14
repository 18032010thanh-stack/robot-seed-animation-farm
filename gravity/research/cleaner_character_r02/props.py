"""Constant-radius native cleaner shaft with one capped grip construction."""
from __future__ import annotations
import math
from . import head

LOCAL_ENDPOINT=1.4
# Shared forward/reverse gauge candidate. The source bottom is unobserved.
CANONICAL_WORLD_LENGTH=1.0659124005141902
CANONICAL_WORLD_WOOD_DIAMETER=.03203135


def build_mop(collection,parent):
    wood=head._flat('Cleaner R02 worn shaft wood','94804b')
    dark=head._flat('Cleaner R02 dark upper grip','27252d')
    marking=head._flat('Cleaner R02 grip ochre marks','ad9b61')
    def loft(name,sections,material):
        segments=48;verts=[];faces=[]
        for z,radius in sections:
            for i in range(segments):
                a=math.tau*i/segments;verts.append((radius*math.cos(a),radius*math.sin(a),z))
        for j in range(len(sections)-1):
            for i in range(segments):
                a=j*segments+i;b=j*segments+(i+1)%segments;faces.append((a,b,b+segments,a+segments))
        faces.extend((tuple(reversed(range(segments))),tuple((len(sections)-1)*segments+i for i in range(segments))))
        return head._mesh(name,verts,faces,material,collection,parent,.0007)
    shaft,objects=loft('Cleaner R02 constant diameter wood shaft',((0,.011),(.015,.011),(1.385,.011),(1.393,.0095),(1.398,.006),(1.4,.0002)),wood)
    wrap,items=loft('Cleaner R02 source dark grip sleeve',((.98,.0128),(1.382,.0128),(1.392,.011),(1.397,.006)),dark);objects+=items
    # The visible face carries8 curved ochre ovals. They are genuine wrap
    # surface patches, seen edge-on in the forward profile and head-on later.
    for j in range(8):
        centre=1.011+j*.048;verts=[]
        for i in range(48):
            a=math.tau*i/48;x=.0098*math.cos(a);z=centre+.018*math.sin(a)
            y=-math.sqrt(max(0.,.0131**2-x*x));verts.append((x,y,z))
        obj,items=head._mesh('Cleaner R02 native grip oval '+str(j),verts,[tuple(range(48))],marking,collection,parent,0.);objects+=items
    cap,items=loft('Cleaner R02 rounded wood cap',((1.392,.0095),(1.397,.007),(1.4,.0002)),marking);objects+=items
    for obj in objects:
        obj['gravity_mop_endpoint_local_z']=LOCAL_ENDPOINT
        obj['gravity_mop_construction']='constant cylinder, rounded capped grip, independent axial/radial gauge'
    return objects


def set_world_gauge(actor,world_length=CANONICAL_WORLD_LENGTH,world_diameter=CANONICAL_WORLD_WOOD_DIAMETER):
    s=float(actor['root'].scale.x)
    radial=world_diameter/(.022*s);axial=world_length/(LOCAL_ENDPOINT*s)
    actor['mop_root'].scale=(radial,radial,axial)
    actor['shaft_world_length_m']=world_length
    actor['shaft_world_diameter_m']=world_diameter
    return {'length_m':world_length,'wood_diameter_m':world_diameter,'root_scale':[radial,radial,axial],
            'absolute_gauge_observed':False,'floor_contact_pass':False}
