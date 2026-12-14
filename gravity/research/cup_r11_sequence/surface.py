"""Persistent CUP camera artwork bound to the retained 58-bone rig.

One mesh per authored component, with native relative pose keys at every
source frame. View changes do not create a new mesh bank for every frame.
No source image, compositor character card, or render result is an input.
"""
from __future__ import annotations

import bpy
import numpy as np
from mathutils import Matrix, Vector
from research.cup_r11_art import art as retained_art
from volumetric.garment_kinematic import _shape
from . import tracks

VERSION = 'GRAVITY_V1_CUP_R11_REUSABLE_NATIVE_SEQUENCE_SURFACES_1'


def _hook(canvas):
    p=canvas; p.domain='hook_l'
    fill=p.grad((0,0,54,10),['b4aab9','d9cdd0','ead8cb'])
    # One packed curled silhouette with selectively separated distal caps.
    p.path([0,22,(0,12,4,7,9,7),(14,6,16,8,17,12),
            (16,4,20,1,25,1),(30,0,33,4,33,9),
            (34,2,38,1,42,3),(48,4,49,10,48,14),
            (54,11,57,15,57,20),(58,26,54,29,49,28),
            (44,30,38,28,35,25),(31,30,23,30,20,26),
            (15,30,8,28,7,23),(3,24,1,24,0,22),'Z'],
           fill, retained_art.HAND_INK,2.1)
    for x in (18.,33.,47.):
        p.line([x,9,(x-1,17,x+1,23,x-2,27)],retained_art.HAND_INK+'cf',1.45)
    for x,y in ((10,13),(25,8),(40,9),(52,18)):
        p.path([x-4,y,(x-4,y-3,x+4,y-4,x+4,y),
                (x+4,y+3,x-4,y+3,x-4,y),'Z'],None,'9c87949f',.9)


def install(scene, rig, head, camera):
    retained_art.smooth_head_form_normal(head)
    hidden=retained_art._hide_body_construction(scene,rig,head)
    canvas=retained_art.ArtCanvas((0,0,960,540),2,
                                  name='CUP R11 sequence persistent art',scene=scene)
    retained_art.draw(canvas); _hook(canvas)
    stats=canvas.finalize()
    if stats['render_layers'] or stats['opacity_groups']:
        raise RuntimeError('CUP actor art must use real shared scene depth')
    objects=[o for o in canvas.collection.all_objects if o.type=='MESH']
    templates={}; weights={}; canonical={}
    for obj in objects:
        domain=obj['gravity_art_domain']
        xy=np.array([(v.co.x,-v.co.y) for v in obj.data.vertices])
        templates[obj.name]=tracks.prepare(domain,xy)
        weight_xy=xy if domain!='hook_l' else xy+np.array((449.,333.))
        weight_domain='hand_l' if domain=='hook_l' else domain
        wm=[];groups={}
        for i,point in enumerate(weight_xy):
            if domain=='hook_l':
                digit=max(1,min(4,int(xy[i,0]/14.4)+1))
                item={f'finger{digit}.3.L':.8,'hand.L':.2}
            else:
                item=retained_art._weight(weight_domain,point)
            # Rigid ownership avoids ill-conditioned LBS blends during
            # the nearly 180 degree early palm view change. Geometry is
            # authored through native correctives, not bone stretching.
            owner=max(item,key=item.get); item={owner:1.}
            wm.append(item)
            if owner not in groups:groups[owner]=obj.vertex_groups.new(name=owner)
            groups[owner].add([i],1.,'REPLACE')
        weights[obj.name]=wm;canonical[obj.name]=weight_xy
        obj.parent=rig;obj.matrix_parent_inverse=Matrix.Identity(4)
        obj.matrix_basis=Matrix.Identity(4)
        mod=obj.modifiers.new('CUP persistent actual rig deformation','ARMATURE')
        mod.object=rig;mod.use_deform_preserve_volume=False
        obj.shape_key_add(name='Basis',from_mix=False)
        for name in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):
            setattr(obj,name,False)
        obj['gravity_r11_owner']=VERSION
        obj['gravity_reference_image_inputs']=0
        obj['gravity_surface_role']='native_nonplanar_skinned_art_source_camera_family'
    return {'objects':objects,'templates':templates,'weights':weights,'canonical':canonical,
            'rig':rig,'head':head,'camera':camera,'frames':[],
            'receipt':{'version':VERSION,'draw_stats':stats,
                'persistent_mesh_objects':len(objects),
                'vertices':sum(len(o.data.vertices) for o in objects),
                'camera_hidden_construction':hidden,
                'mesh_bank_per_frame':False,'reference_image_inputs':0,
                'contact_status':'VIEW_ART_CANDIDATE_REQUIRES_ACTUAL_RISK_FRAME_REVIEW',
                'G1':False,'G2':False,'G3':False}}


def set_frame(state, frame):
    rig,head,camera=state['rig'],state['head'],state['camera']
    origin=camera.matrix_world.translation.copy();rotation=camera.matrix_world.to_quaternion()
    right,up,forward=(rotation@Vector(v) for v in ((1,0,0),(0,1,0),(0,0,-1)))
    focal=960.*camera.data.lens/camera.data.sensor_width
    head_depth=(head.matrix_world.translation-origin).dot(forward)
    inverse_root=rig.matrix_world.inverted()
    matrices={b.name:(b.matrix@rig.data.bones[b.name].matrix_local.inverted()).inverted()@inverse_root
              for b in rig.pose.bones}
    depth_range=[float('inf'),-float('inf')]
    for obj in state['objects']:
        template=state['templates'][obj.name];domain=template['domain']
        xy=tracks.positions(template,frame);points=[]
        order=int(obj['canvas_order'])
        for i,(pixel,canonical) in enumerate(zip(xy,state['canonical'][obj.name])):
            depth=retained_art._depth('hand_l' if domain=='hook_l' else domain,
                                      canonical,head_depth,order)
            world=origin+forward*depth+right*((pixel[0]-480.)*depth/focal)+up*((270.-pixel[1])*depth/focal)
            owner=next(iter(state['weights'][obj.name][i]))
            points.append(matrices[owner]@world)
            depth_range[0]=min(depth_range[0],depth);depth_range[1]=max(depth_range[1],depth)
        _shape(obj,points,frame,'cup_r11',True)
        hide=not tracks.visible(domain,frame)
        # Keep both views evaluated in native viewport/inspection mode.
        # Animated hide_viewport makes Blender lazily retain stale evaluated
        # meshes, which breaks deterministic reverse scrub and save replay.
        # Render visibility alone selects the source-timed drawing variant.
        obj.hide_render=hide;obj.hide_viewport=False
        obj.keyframe_insert(data_path='hide_render',frame=frame)
        obj.keyframe_insert(data_path='hide_viewport',frame=frame)
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for key in fc.keyframe_points:key.interpolation='CONSTANT'
    bpy.context.view_layer.update()
    row={'frame':frame,'camera_depth_range_m':depth_range,
         'far_hand_view':'hooked_distal_caps' if frame<7969 else 'dorsal_packed_mass',
         'hand_controls':{s:tracks.hand_control(s,frame).tolist() for s in ('l','r')}}
    state['frames'].append(row)
    return row
