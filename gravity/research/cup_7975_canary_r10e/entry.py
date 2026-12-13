"""One-frame native CUP diagnostic in the real V1 room; GitHub render only.

No production source is edited. The preserved, geometry-valid F7975 skin
is compared with an isolated rebuild before rendering the full scene.
This entry intentionally refuses every other frame and all motion claims.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent;GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours'),str(HERE)]
FRAME=7975
VERSION='GRAVITY_V1_CUP_F7975_FROZEN_RIGID_PALM_FULL_SCENE_DIAGNOSTIC_1'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_identity():
    contract=json.loads((HERE/'source_closure.json').read_text());h=hashlib.sha256()
    for relative,expected in sorted(contract['files'].items()):
        path=GRAVITY/relative;actual=sha(path)
        if actual!=expected:raise RuntimeError('Canary source closure changed: '+relative)
        h.update(relative.encode());h.update(b'\0');h.update(path.read_bytes())
    return h.hexdigest(),contract


def capture(scene,actor,bowl):
    import bpy
    deps=bpy.context.evaluated_depsgraph_get();meshes={}
    for role,obj in [('head',actor['head']),('bowl',bowl['body']),
                     ('hand.L',bpy.data.objects['GravityArmHand.L']),('hand.R',bpy.data.objects['GravityArmHand.R'])]:
        evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
        points=[tuple(evaluated.matrix_world@v.co) for v in mesh.vertices]
        faces=[tuple(p.vertices) for p in mesh.polygons];evaluated.to_mesh_clear()
        meshes[role]={'points':points,'faces':faces}
    matrices={b.name:[list(row) for row in b.matrix] for b in actor['rig'].pose.bones}
    return {'meshes':meshes,'bones':matrices,'rig_world':[list(r) for r in actor['rig'].matrix_world],
        'camera_world':[list(r) for r in scene.camera.matrix_world],'camera_lens':scene.camera.data.lens}


def summary(capture):
    return {name:{'vertices':len(g['points']),'faces':len(g['faces']),
        'face_sha256':hashlib.sha256(json.dumps(g['faces'],separators=(',',':')).encode()).hexdigest(),
        'world_vertices_rounded_5_sha256':hashlib.sha256(json.dumps([[round(x,5) for x in p] for p in g['points']],separators=(',',':')).encode()).hexdigest()}
        for name,g in capture['meshes'].items()}


def compare(a,b):
    import math
    rows={}
    for name,A in a['meshes'].items():
        B=b['meshes'][name]
        if A['faces']!=B['faces'] or len(A['points'])!=len(B['points']):raise RuntimeError('Anatomy topology differs: '+name)
        rows[name]=max(math.dist(x,y) for x,y in zip(A['points'],B['points']))
    matrix=lambda a,b:max(abs(x-y) for r,s in zip(a,b) for x,y in zip(r,s))
    result={'evaluated_mesh_max_distance_m':rows,
        'pose_bone_matrix_max_error':max(matrix(a['bones'][n],b['bones'][n]) for n in a['bones']),
        'rig_world_matrix_max_error':matrix(a['rig_world'],b['rig_world']),
        'camera_world_matrix_max_error':matrix(a['camera_world'],b['camera_world']),
        'camera_lens_error':abs(a['camera_lens']-b['camera_lens'])}
    result['pass']=max([*rows.values(),*[v for k,v in result.items() if k!='evaluated_mesh_max_distance_m']])<1.e-5
    if not result['pass']:raise RuntimeError('Protected anatomy/pose changed in full scene: '+json.dumps(result))
    return result


def full_context(scene,camera,actor,bowl,model_state,source):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from volumetric import character as native,props
    from research.cup_grasp_r10c.depth_model import set_head_relief,actor_local_geometry,VESSEL_SCALE
    stage=model_state['source'];rig=actor['rig']
    rig.location=stage['actor_offset'];rig.rotation_mode='XYZ';rig.rotation_euler=(0.,0.,stage['actor_yaw'])
    native.set_pose(actor,FRAME,'cup',keyframe=False)
    bowl['root'].scale=VESSEL_SCALE;props.set_bowl_pose(bowl['root'],model_state['bowl_position'],model_state['bowl_quaternion'])
    set_head_relief(actor['cup_head_relief'],camera,FRAME,keyframe=False);bpy.context.view_layer.update()
    inv=rig.matrix_world.inverted();rotation=inv.to_3x3();cam=camera.matrix_world.to_quaternion()
    context={'frame':FRAME,'rig':rig,'state':model_state,'source':source,'actor_matrix':rig.matrix_world.copy(),
        'camera_actor':inv@camera.matrix_world.translation,'camera_forward_actor':rotation@(cam@Vector((0.,0.,-1.))),
        'camera_right_actor':rotation@(cam@Vector((1.,0.,0.))),'camera_up_actor':rotation@(cam@Vector((0.,1.,0.))),
        'focal_px':1920.*camera.data.lens/camera.data.sensor_width,
        'bowl_position_actor':Vector(model_state['bowl_position_actor']),
        'bowl_rotation_actor':model_state['bowl_actor_rotation'].copy(),
        'shoulders':{s:rig.pose.bones['upper_arm.'+s.upper()].head.copy() for s in ('l','r')}}
    for label,obj in (('head',actor['head']),('bowl',bowl['body'])):
        geometry=actor_local_geometry(obj,rig);context[label+'_geometry']=geometry
        context[label+'_tree']=BVHTree.FromPolygons(geometry['points'],geometry['faces'])
    return context


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--start',type=int,default=FRAME);parser.add_argument('--end',type=int,default=FRAME)
    parser.add_argument('--out',type=Path);parser.add_argument('--build-only',action='store_true');parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--source-id',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid,closure=source_identity()
    if args.source_id:print(sid);return
    if args.start!=FRAME or args.end!=FRAME:raise ValueError('Frozen canary accepts F7975 only')
    if args.out is None:raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('User requires Blender rendering on GitHub Actions only')
    import bpy
    import native_canvas
    sys.modules['ink']=native_canvas
    from load_snapshot import load
    modules=load();started=time.monotonic()
    saved=json.loads((HERE/'snapshot/parameters_receipt.json').read_text())
    parameters={FRAME:saved['parameters'][saved['frames'].index(FRAME)]}
    parameter_hash=hashlib.sha256(json.dumps(parameters,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    print('CUP7975_CANARY_STAGE','isolated frozen anatomy',flush=True)
    baseline=modules['context'].build_contexts([FRAME])
    from volumetric.camera import set_camera
    from volumetric.face import set_expression
    def baseline_callback(frame):set_camera(baseline['camera'],frame,'cup');set_expression(baseline['face'],frame,'cup')
    native_state=modules['native'].bake(baseline,parameters,frames=[FRAME],frame_callback=baseline_callback)
    baseline['scene'].frame_set(FRAME);bpy.context.view_layer.update();expected=capture(baseline['scene'],baseline['actor'],baseline['bowl'])
    baseline_summary=summary(expected)
    # Isolated adapters reuse the production assembler. They live only in
    # this process; no volumetric source or frozen snapshot is rewritten.
    from volumetric import props
    from research.cup_bowl_r10.candidate import apply_geometry
    original_build_bowl=props.build_bowl
    def build_fixed_bowl(materials):return apply_geometry(original_build_bowl(materials),widen_foot=False)
    props.build_bowl=build_fixed_bowl
    import volumetric
    from research.cup_grasp_r10c import cup_fx_candidate as fx
    sys.modules['volumetric.cup_fx']=fx;volumetric.cup_fx=fx
    driver=importlib.import_module('build_volume')
    print('CUP7975_CANARY_STAGE','full production room and materials',flush=True)
    scene,camera,room,actor,face=driver.build_scene('cup',(FRAME,FRAME),garment_profile='kinematic');bowl=actor['bowl']
    scene.cycles.samples=16;scene.frame_start=FRAME;scene.frame_end=FRAME
    from research.cup_grasp_r10c.depth_model import attach_head_relief,preserve_art_normals
    attach_head_relief(scene,actor);preserve_art_normals(actor['materials'])
    driver._frame_state(scene,camera,actor,face,FRAME,'cup',keyframe=True)
    from research.cup_construction_r10d.family import _candidate_pose_state
    state=_candidate_pose_state(FRAME)
    observations=json.loads((HERE/'snapshot/source_observations.json').read_text())['frames'][str(FRAME)]
    context=full_context(scene,camera,actor,bowl,state,observations)
    environment={'scene':scene,'camera':camera,'room':room,'actor':actor,'face':face,'bowl':bowl,'contexts':[context]}
    def callback(frame):driver._frame_state(scene,camera,actor,face,frame,'cup',keyframe=True)
    def after(frame,actor,bowl):
        stage=state['staging'];stage['version']+='/'+VERSION
        stage['grips']['contact_status']='SINGLE_FRAME_FROZEN_GEOMETRY_DIAGNOSTIC_NOT_VISUAL_PASS'
        for side,role in (('l','far'),('r','near')):
            for kind in ('wrist','palm'):
                point=actor['landmarks'][kind+'_'+side]
                from mathutils import Vector
                world=actor['rig'].matrix_world@Vector(point)
                stage['grips'][role][kind+'_actor']=list(point);stage['grips'][role][kind+'_world']=list(world)
                stage['grips'][role][kind+'_bowl_local']=list(bowl['root'].matrix_world.inverted()@world)
        actor['cup_staging']=stage
        from volumetric.cup_lighting import set_frame as light_frame
        actor['cup_lighting_emitters']=light_frame(actor['cup_lighting'],stage,frame,keyframe=True)
        actor['cup_fx_state']=fx.set_frame(actor['cup_fx'],stage,frame,keyframe=True)
    baked=modules['native'].bake(environment,parameters,frames=[FRAME],frame_callback=callback,post_pose_callback=after)
    actor['mesh_topology']={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in actor['objects']}
    for subscene in bpy.data.scenes:
        subscene.frame_start=FRAME;subscene.frame_end=FRAME;subscene.frame_set(FRAME)
        if subscene.render.engine=='CYCLES':subscene.cycles.samples=16
    scene.frame_set(FRAME);bpy.context.view_layer.update()
    actual=capture(scene,actor,bowl);matching=compare(expected,actual)
    image_inputs=[im.name for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if image_inputs:raise RuntimeError('External/reference image-backed inputs prohibited')
    structure=driver._structure(scene,camera,actor,room)
    scene['pipeline']=VERSION;scene['candidate_status']='SINGLE_FRAME_DIAGNOSTIC_NOT_VISUALLY_APPROVED'
    scene['gravity_canary_source_sha256']=sid;scene['gravity_frozen_parameter_sha256']=parameter_hash
    args.out.mkdir(parents=True,exist_ok=True);durable=GRAVITY/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    path=durable/'cup_7975_7975_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()),compress=True)
    saved_sha=sha(path);names={'rig':actor['rig'].name,'head':actor['head'].name,'body':bowl['body'].name,'root':bowl['root'].name,'scene':scene.name}
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()));scene=bpy.data.scenes[names['scene']]
    for subscene in bpy.data.scenes:subscene.frame_set(FRAME)
    bpy.context.view_layer.update()
    replay_actor={'rig':bpy.data.objects[names['rig']],'head':bpy.data.objects[names['head']]}
    replay_bowl={'body':bpy.data.objects[names['body']],'root':bpy.data.objects[names['root']]}
    replay=compare(actual,capture(scene,replay_actor,replay_bowl))
    receipt=dict(structure,source_sha256=sid,commit=os.environ.get('GITHUB_SHA','local-build-only'),
        run_id=os.environ.get('GITHUB_RUN_ID'),frame=FRAME,source_seconds=FRAME/30.,runtime=bpy.app.version_string,
        renderer='CYCLES',device='CPU',samples=16,size=[1920,1080],picture_fps=30,version=VERSION,
        build_seconds=time.monotonic()-started,art_profile='frozen_F7975_rigid_palms_in_production_room',
        actor_animation_scope=[FRAME,FRAME],fx_animation_scope=[FRAME,FRAME],full_scene_animation_complete=False,
        rendered_scope='ONE_AUTHORED_FRAME_NO_CONTIGUOUS_MOTION',source_image_inputs=0,external_reference_images=0,
        prior_isolated_scene_sha256=json.loads((HERE/'snapshot/native_receipt.json').read_text())['saved_scene_sha256'],
        parameter_sha256=parameter_hash,frozen_anatomy_summary=baseline_summary,
        full_scene_anatomy_match=matching,saved_replay=replay,saved_scene_sha256=saved_sha,
        cup_stage=state['staging'],cup_lighting_emitters=actor['cup_lighting_emitters'],cup_fx_state=actor['cup_fx_state'],
        frozen_native_controller=baked['receipt'],reference_image_inputs=0,
        production_source_files_mutated=0,source_closure_file_count=len(closure['files']),G1=False,G2=False,G3=False,
        limitations=['F7962/F7969 remain invalid and are not rendered by this entry.',
            'The saved scene has only one authored corrective frame; no 41-frame motion approval.',
            'Frozen tension0.72 actual F7975 mesh/subdivision passes crossing gates; analytic continuous sweep field is not approved.',
            'The common head remains approximately63mm illustrative relief, not generic3D head approval.',
            'Real room/lighting/material/FX integration is newly exposed by this diagnostic and needs actual source comparison.'])
    if not args.build_only:
        scene.render.filepath=str(args.out.resolve()/f'frame_{FRAME:06d}.png');t=time.monotonic()
        bpy.ops.render.render(write_still=True,scene=scene.name)
        png=Path(scene.render.filepath)
        if not png.is_file():raise RuntimeError('No actual Blender output')
        receipt.update(render_seconds=time.monotonic()-t,png_sha256=sha(png),bytes=png.stat().st_size)
    (durable/f'F{FRAME:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('CUP7975_NATIVE_RECEIPT',json.dumps({'source_sha256':sid,'anatomy_match':matching['pass'],'saved_replay':replay['pass'],
        'seconds':receipt['build_seconds'],'saved_scene_sha256':saved_sha,'rendered':not args.build_only,'G1':False,'G2':False}),flush=True)


if __name__=='__main__':main()
