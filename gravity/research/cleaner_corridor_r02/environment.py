"""Preserved corridor camera/shell with bounded actual-derived surface art.

This wrapper changes only the inherited oversized pane/wear features. No
camera, aperture, room dimension, station or wall geometry is moved.
"""
from __future__ import annotations
import math,random
import bpy
from mathutils import Vector
from research.cleaner_corridor_v1.environment import *
from research.cleaner_corridor_v1 import environment as inherited
from research.mountain_landscape_v1.geometry import Mesh,polyline


def build(scene):
    state=inherited.build(scene);collection=state['collection'];window=state['world_window']
    removed=[]
    for obj in list(window['highlights']):
        removed.append(obj.name);bpy.data.objects.remove(obj,do_unlink=True)
    # Sparse observed bounds are intersected with the real shared pane. All
    # intermediate projections follow the untouched physical camera; there
    # is no per-frame plane motion, warp, sampled image or screen mask.
    anchors=[[(553,842),(584,837),(891,270),(891,221)],
             [(708,823),(727,819),(892,463),(892,427)]]
    mat=pigment('R02 finite pane reflection','b6c3d4',alpha=.38,light=False)
    highlights=[];receipt=[]
    for i,points in enumerate(anchors):
        world=[ray_to_plane(8356,*p,axis='X',value=window['plane_x']+.002) for p in points]
        obj=plane('observation diagonal reflection R02 '+str(i),world,collection,mat)
        obj['surface_owner']=window['glass'].name;obj['source_observation_frame']=8356
        highlights.append(obj);receipt.append({'source_frame':8356,'source_sparse_corners':points,'world_corners':[list(p) for p in world]})
    window['highlights']=highlights
    old=bpy.data.objects.get('CORRIDOR chamber blue panel paint loss')
    if old:removed.append(old.name);bpy.data.objects.remove(old,do_unlink=True)
    rng=random.Random(2038316);mesh=Mesh();depth=WORLD['room_depth'];yn=WORLD['window_y_near'];yf=WORLD['window_y_far'];ry0=yn-.75;ry1=yf+.9
    materials=[pigment('R02 seam paint wear','65667b',light=False),pigment('R02 seam exposed dark','313b52',light=False)]
    # Source chips accumulate around actual chamber panel joints. Small
    # irregular flakes replace the former detached0.2m bright polygons.
    for i in range(2100):
        if i%3==0:
            u=ry0+(i%8)*.46+rng.uniform(-.018,.018);v=rng.uniform(.12,WORLD['ceiling']-.05)
        else:
            u=rng.uniform(ry0,ry1);v=.12+(i%7)*.48+rng.uniform(-.018,.018)
        w=rng.uniform(.0025,.016);h=rng.uniform(.0018,.0075)
        pts=[]
        for j in range(6):
            a=math.tau*j/6;r=rng.uniform(.65,1.15);pts.append((-depth+.007,u+math.cos(a)*w*r,v+math.sin(a)*h*r))
        mesh.face(pts,i%2)
    wear=mesh.object('CORRIDOR R02 seam-owned fine chamber paint loss',collection,materials)
    wear['surface_owner']='CORRIDOR chamber back panel wall';wear['source_image_inputs']=0
    vault=bpy.data.objects.get('CORRIDOR vault irregular paint chips')
    if vault:
        # Every flake has independent vertices in inherited Mesh.face.
        for face in vault.data.polygons:
            centre=sum((vault.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
            for index in face.vertices:vault.data.vertices[index].co=centre+(vault.data.vertices[index].co-centre)*.48
        vault.data.update()
        vault['R02_reason']='oversized bright detached chips in actualV1; same circular owner/centres'
    state['surface_art_receipt']={'removed_features':removed,'pane_corner_observations':receipt,
        'fine_chamber_flakes':2100,'vault_chip_linear_scale':.48,'camera_changes':0,'shell_changes':0,
        'reference_images':0,'G1':False,'source_lighting_fields_still_open':True}
    return state
