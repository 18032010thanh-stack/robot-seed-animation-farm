"""Read fixed V1 shot/prop/head geometry into object-bound solve contexts."""
from __future__ import annotations

import json
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from volumetric import character as native, props
from volumetric.camera import make_camera, set_camera
from volumetric.materials import make_materials, add_outline
from volumetric.face import build_face, set_expression
from research.cup_construction_r10d.family import _candidate_pose_state
from research.cup_bowl_r10.candidate import apply_geometry
from research.cup_grasp_r10c.depth_model import (attach_head_relief,set_head_relief,actor_local_geometry,VESSEL_SCALE)


def build_contexts(frames):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.resolution_percentage=100;scene.render.fps=30
    materials=make_materials();actor=native.build_actor(materials);bowl=props.build_bowl(materials)
    add_outline(actor['head'],.027);face=build_face(actor['head'],materials);camera=make_camera(scene)
    for bone in actor['rig'].data.bones:
        if bone.name.startswith(('hand.','finger','thumb.')):bone.inherit_scale='NONE'
    apply_geometry(bowl,widen_foot=False)
    attach_head_relief(scene,actor)
    source=json.loads((Path(__file__).parent/'source_observations.json').read_text())
    contexts=[]
    for frame in frames:
        scene.frame_set(frame)
        set_camera(camera,frame,'cup');set_expression(face,frame,'cup')
        state=_candidate_pose_state(frame);stage=state['source'];rig=actor['rig']
        rig.location=stage['actor_offset'];rig.rotation_mode='XYZ'
        rig.rotation_euler=(0.,0.,stage['actor_yaw'])
        native.set_pose(actor,frame,'cup',keyframe=False)
        bowl['root'].scale=VESSEL_SCALE
        props.set_bowl_pose(bowl['root'],state['bowl_position'],state['bowl_quaternion'])
        set_head_relief(actor['cup_head_relief'],camera,frame,keyframe=False)
        bpy.context.view_layer.update()
        inv=rig.matrix_world.inverted();rotation=inv.to_3x3()
        cam_rotation=camera.matrix_world.to_quaternion()
        # Shoulder positions come from the unchanged native source-frame body.
        shoulders={side:rig.pose.bones['upper_arm.'+side.upper()].head.copy() for side in ('l','r')}
        context={'frame':frame,'rig':rig,'state':state,'source':source['frames'].get(str(frame)),
            'actor_matrix':rig.matrix_world.copy(),
            'camera_actor':inv@camera.matrix_world.translation,
            'camera_forward_actor':rotation@(cam_rotation@Vector((0.,0.,-1.))),
            'camera_right_actor':rotation@(cam_rotation@Vector((1.,0.,0.))),
            'camera_up_actor':rotation@(cam_rotation@Vector((0.,1.,0.))),
            'focal_px':1920.*camera.data.lens/camera.data.sensor_width,
            'bowl_position_actor':Vector(state['bowl_position_actor']),
            'bowl_rotation_actor':state['bowl_actor_rotation'].copy(),
            'shoulders':shoulders}
        for label,obj in (('head',actor['head']),('bowl',bowl['body'])):
            geometry=actor_local_geometry(obj,rig)
            context[label+'_geometry']=geometry
            context[label+'_tree']=BVHTree.FromPolygons(geometry['points'],geometry['faces'])
        contexts.append(context)
    return {'scene':scene,'actor':actor,'bowl':bowl,'camera':camera,'face':face,'contexts':contexts}
