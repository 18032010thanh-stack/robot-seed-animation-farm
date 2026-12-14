"""Reverse-only perspective/roll adapter; frozen common scenery is unchanged."""
from pathlib import Path
import json
import math
from mathutils import Vector,Matrix
from research.cleaner_corridor_v1.environment import interpolate
DATA=json.loads((Path(__file__).parent/'camera_controls.json').read_text())
FRAMES=tuple(range(8398,8437))

def values(frame):
    rows=[]
    for f,c in DATA['cameras'].items():
        rows.append([8420 if int(f)==8436 else int(f),*c['location'],c['yaw'],c['pitch'],c['roll'],c['lens_mm']])
    x,y,z,yaw,pitch,roll,lens=interpolate(rows,frame)
    return dict(location=(x,y,z),yaw=yaw,pitch=pitch,roll=roll,lens_mm=lens)

def basis(frame):
    c=values(frame);y,p,r=c['yaw'],c['pitch'],c['roll']
    forward=Vector((math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)))
    right=Vector((math.cos(y),-math.sin(y),0));up=right.cross(forward)
    return Vector(c['location']),right*math.cos(r)+up*math.sin(r),up*math.cos(r)-right*math.sin(r),forward

def project(frame,point):
    o,r,u,f=basis(frame);p=Vector(point)-o;z=p.dot(f)
    if z<=.01:raise ValueError('Reverse point behind camera')
    focal=1920*values(frame)['lens_mm']/36
    return (960+focal*p.dot(r)/z,540-focal*p.dot(u)/z)

def ray(frame,pixel):
    o,r,u,f=basis(frame);fl=1920*values(frame)['lens_mm']/36
    return o,f+r*((pixel[0]-960)/fl)+u*((540-pixel[1])/fl)

def plane(frame,pixel,axis='X',value=0.):
    o,d=ray(frame,pixel);j='XYZ'.index(axis);t=(value-o[j])/d[j]
    if t<=0:raise ValueError('Reverse staging plane behind camera')
    return o+d*t

def set_frame(state,frame,keyframe=False):
    cam=state['camera'];o,r,u,f=basis(frame)
    cam.location=o;cam.rotation_euler=Matrix((r,u,-f)).transposed().to_euler();cam.data.lens=values(frame)['lens_mm']
    if keyframe:
        for p in ('location','rotation_euler'):cam.keyframe_insert(p,frame=frame)
        cam.data.keyframe_insert('lens',frame=frame)

def bake(state):
    for f in FRAMES:set_frame(state,f,True)
