"""Build the independent CUP41 sequence candidate; GitHub rendering only.

The frozen canary entry remains restricted to F7975. This entry constructs
that same one-frame anchor through its immutable native modules, then owns
a separate, explicitly unapproved full-shot trajectory and camera art.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent;GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]
VERSION='GRAVITY_V1_CUP_R11_NATIVE_PERSISTENT_ART_SEQUENCE_1'
START,END,REFERENCE=7954,7994,7975
RISKS=(7954,7962,7969,7975,7990,7994)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_identity():
    contract=json.loads((GRAVITY/'research/cup_7975_canary_r10e/source_closure.json').read_text())
    paths=set(contract['files'])
    paths.add('research/cup_7975_canary_r10e/source_closure.json')
    paths.add('research/cup_r11_art/art.py')
    paths.update(p.relative_to(GRAVITY).as_posix() for p in HERE.glob('*.py'))
    h=hashlib.sha256();hashes={}
    for relative in sorted(paths):
        path=GRAVITY/relative;digest=sha(path)
        if relative in contract['files'] and digest!=contract['files'][relative]:
            raise RuntimeError('Preserved CUP source changed: '+relative)
        hashes[relative]=digest;h.update(relative.encode());h.update(b'\0');h.update(path.read_bytes())
    return h.hexdigest(),hashes


def scene_frame(frame):
    import bpy
    for scene in bpy.data.scenes:scene.frame_set(frame)
    bpy.context.view_layer.update()


def capture(names,rig_name,camera_name):
    import bpy
    deps=bpy.context.evaluated_depsgraph_get();result={'objects':{}}
    for name in names:
        obj=bpy.data.objects[name];evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
        ids=sorted({0,len(mesh.vertices)-1,*range(0,len(mesh.vertices),19)})
        result['objects'][name]={'visible':not obj.hide_render,
            'vertices':[list(evaluated.matrix_world@mesh.vertices[i].co) for i in ids]}
        evaluated.to_mesh_clear()
    rig=bpy.data.objects[rig_name];camera=bpy.data.objects[camera_name]
    result['bones']={b.name:[list(row) for row in b.matrix] for b in rig.pose.bones}
    result['root']=[list(row) for row in rig.matrix_world]
    result['camera']=[list(row) for row in camera.matrix_world]
    result['camera_lens']=camera.data.lens
    result['face']={o.name:not o.hide_render for o in bpy.data.objects
                    if o.get('gravity_face_state') or o.name.startswith('Face')}
    return result


def compare(a,b):
    mesh=max((math.dist(p,q) for n,v in a['objects'].items()
              for p,q in zip(v['vertices'],b['objects'][n]['vertices'])),default=0.)
    visibility=all(v['visible']==b['objects'][n]['visible'] for n,v in a['objects'].items())
    delta=lambda x,y:max(abs(u-v) for r,s in zip(x,y) for u,v in zip(r,s))
    matrix=max([delta(a['root'],b['root']),delta(a['camera'],b['camera']),
                *[delta(m,b['bones'][n]) for n,m in a['bones'].items()]])
    face=a['face']==b['face'];lens=abs(a['camera_lens']-b['camera_lens'])
    result={'sampled_surface_error_m':mesh,'matrix_max_error':matrix,
            'camera_lens_error':lens,'art_visibility_equal':visibility,'face_visibility_equal':face}
    result['pass']=max(mesh,matrix,lens)<1.e-5 and visibility and face
    if not result['pass']:raise RuntimeError('Saved native sequence replay mismatch: '+json.dumps(result))
    return result


def crossing_diagnostics(actor,bowl,surfaces,frames):
    """Report real construction failures without treating hidden art as a fix."""
    from research.cup_grasp_r10c.depth_model import actor_local_geometry
    import bpy
    rows=[]
    for frame in frames:
        scene_frame(frame);parts={}
        for key,obj in [('head',actor['head']),('bowl',bowl['body']),
                        ('l',bpy.data.objects['GravityArmHand.L']),
                        ('r',bpy.data.objects['GravityArmHand.R'])]:
            geo=actor_local_geometry(obj,actor['rig'])
            parts[key]=surfaces.Surface(geo['points'],geo['faces'],orient=False)
        counts={}
        for a,b in (('l','r'),('l','head'),('r','head'),('l','bowl'),('r','bowl'),('head','bowl')):
            gate=parts[a].crossing_gate(parts[b]);counts[a+'/'+b]=gate['proper_crossing_pairs']
        rows.append({'frame':frame,'proper_crossing_pairs':counts,'pass':not any(counts.values())})
        print('CUP_R11_CONSTRUCTION',json.dumps(rows[-1]),flush=True)
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--start',type=int,default=START)
    p.add_argument('--end',type=int,default=END);p.add_argument('--out',type=Path)
    p.add_argument('--save-scene',action='store_true');p.add_argument('--build-only',action='store_true')
    p.add_argument('--source-id',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    sid,sources=source_identity()
    if args.source_id:print(sid);return
    if not START<=args.start<=args.end<=END:raise ValueError('CUP41 global frame range is 7954..7994')
    if args.out is None:raise ValueError('--out is required')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':
        raise RuntimeError('User requires actual rendering on GitHub Actions')
    import bpy
    import native_canvas
    sys.modules['ink']=native_canvas
    from research.cup_7975_canary_r10e.load_snapshot import load
    modules=load()
    from research.cup_7975_canary_r10e import entry as frozen
    from research.cup_r11_sequence import surface,pose
    from volumetric import props
    from research.cup_bowl_r10.candidate import apply_geometry
    original_bowl=props.build_bowl
    props.build_bowl=lambda materials:apply_geometry(original_bowl(materials),widen_foot=False)
    import volumetric
    from research.cup_grasp_r10c import cup_fx_candidate as fx
    sys.modules['volumetric.cup_fx']=fx;volumetric.cup_fx=fx
    driver=importlib.import_module('build_volume');started=time.monotonic()
    scene,camera,room,actor,face=driver.build_scene('cup',(START,END),garment_profile='kinematic')
    bowl=actor['bowl'];face['keyframe_expressions']=True
    from research.cup_grasp_r10c.depth_model import attach_head_relief,preserve_art_normals
    from research.cup_construction_r10d.family import _candidate_pose_state
    attach_head_relief(scene,actor);preserve_art_normals(actor['materials'])
    driver._frame_state(scene,camera,actor,face,REFERENCE,'cup',keyframe=True)
    saved=json.loads((GRAVITY/'research/cup_7975_canary_r10e/snapshot/parameters_receipt.json').read_text())
    parameters=saved['parameters'][saved['frames'].index(REFERENCE)]
    observations=json.loads((GRAVITY/'research/cup_7975_canary_r10e/snapshot/source_observations.json').read_text())['frames'][str(REFERENCE)]
    context=frozen.full_context(scene,camera,actor,bowl,_candidate_pose_state(REFERENCE),observations)
    env=dict(scene=scene,camera=camera,room=room,actor=actor,face=face,bowl=bowl,contexts=[context])
    # The frozen native baker is used only for its actual proven frame.
    anchor=modules['native'].bake(env,{REFERENCE:parameters},frames=[REFERENCE],
        frame_callback=lambda f:driver._frame_state(scene,camera,actor,face,f,'cup',keyframe=True))
    actor['mesh_topology']={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in actor['objects']}
    scene_frame(REFERENCE);protected=frozen.capture(scene,actor,bowl)
    controller=pose.initialize(camera,actor,parameters,modules['kinematics'])
    art=surface.install(scene,actor['rig'],actor['head'],camera)
    pose_rows=[];art_rows=[];frame_states={}
    from volumetric.cup_lighting import set_frame as lighting_frame
    for frame in range(START,END+1):
        driver._frame_state(scene,camera,actor,face,frame,'cup',keyframe=True)
        staging,pose_row=pose.set_frame(controller,camera,actor,bowl,frame)
        staging['version']+='/'+VERSION
        staging['grips']['contact_status']='R11_WHOLE_POSE_NEW_TRAJECTORY_UNAPPROVED'
        actor['cup_staging']=staging
        emitters=lighting_frame(actor['cup_lighting'],staging,frame,keyframe=True)
        fx_state=fx.set_frame(actor['cup_fx'],staging,frame,keyframe=True)
        art_rows.append(surface.set_frame(art,frame));pose_rows.append(pose_row)
        frame_states[frame]={'cup_stage':staging,'cup_lighting_emitters':emitters,'cup_fx_state':fx_state}
        print('CUP_R11_SEQUENCE_FRAME',frame,'link_error',pose_row['maximum_link_error_m'],flush=True)
    for obj in (actor['rig'],bowl['root'],camera):
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
    for subscene in bpy.data.scenes:
        subscene.frame_start=START;subscene.frame_end=END
        if subscene.render.engine=='CYCLES':subscene.cycles.samples=16
    scene_frame(REFERENCE)
    preserved=frozen.compare(protected,frozen.capture(scene,actor,bowl))
    diagnostics=crossing_diagnostics(actor,bowl,modules['surfaces'],(7962,7969,7975))
    names=[o.name for o in art['objects']]+[actor['head'].name,bowl['body'].name]
    rig_name,camera_name=actor['rig'].name,camera.name
    snapshots={}
    for frame in range(START,END+1):
        scene_frame(frame);snapshots[frame]=capture(names,rig_name,camera_name)
    structure=driver._structure(scene,camera,actor,room)
    scene['pipeline']=VERSION;scene['candidate_status']='FULL41_AUTHORED_CANDIDATE_REQUIRES_RISK_RENDER_REVIEW'
    scene['gravity_r11_source_sha256']=sid;scene['reference_pixels']=0
    art['receipt']['authored_source_frames']=list(range(START,END+1))
    durable=GRAVITY/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True);path=durable/'cup_r11_sequence_7954_7994_animated.blend'
    scene_frame(args.start);scene_name=scene.name
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()),compress=True);saved_sha=sha(path)
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()));scene=bpy.data.scenes[scene_name]
    bpy.context.window.scene=scene;replay=[]
    for frame in reversed(range(START,END+1)):
        scene_frame(frame);replay.append({'frame':frame,**compare(snapshots[frame],capture(names,rig_name,camera_name))})
    receipt=dict(structure,version=VERSION,source_sha256=sid,source_closure=sources,
        commit=os.environ.get('GITHUB_SHA','local-build-only'),run_id=os.environ.get('GITHUB_RUN_ID'),
        runtime=bpy.app.version_string,renderer='CYCLES',device='CPU',samples=16,
        size=[1920,1080],picture_fps=30,source_image_inputs=0,reference_image_inputs=0,external_reference_images=0,
        actor_animation_scope=[START,END],fx_animation_scope=[START,END],full_scene_animation_complete=True,
        native_art=art['receipt'],art_frames=art_rows,native_pose=pose_rows,
        preserved_F7975_construction=preserved,construction_diagnostics=diagnostics,
        construction_all_risk_frames_pass=all(row['pass'] for row in diagnostics),
        saved_scene_sha256=saved_sha,saved_scene=str(path.relative_to(GRAVITY)),saved_replay=replay,
        build_seconds=time.monotonic()-started,local_render_calls=0,G1=False,G2=False,G3=False,
        limitations=['All 41 native states are authored and replayed; actual motion has not been visually approved.',
            'The frozen entry still accepts only F7975. This separate trajectory does not extend its contact proof.',
            'New trajectory maintains a rigid palm chart and fixed links; reported crossings require correction before a contact pass.',
            'View-dependent artwork is limited to the source camera family and is not a generic 360-degree character.',
            'Early hooked far-hand and later dorsal-hand art are explicit view variants at F7969.',
            'Native construction remains available for inspection and shadow; artwork is not proof of hidden clearance.'])
    # The archive contract allows only F######.json and native .blend
    # payloads inside outputs. Each frame receipt contains this full report.
    for frame in range(args.start,args.end+1):
        scene_frame(frame);row=dict(receipt,frame=frame,source_seconds=frame/30.,**frame_states[frame])
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png');t=time.monotonic()
            bpy.ops.render.render(write_still=True,scene=scene.name)
            png=Path(scene.render.filepath)
            if not png.is_file():raise RuntimeError('No actual GitHub Blender output')
            row.update(render_seconds=time.monotonic()-t,png_sha256=sha(png),bytes=png.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(row,indent=2)+'\n')
    print('CUP_R11_SEQUENCE_RECEIPT',json.dumps({'source_sha256':sid,'build_seconds':receipt['build_seconds'],
        'frames':41,'saved_replay_pass':True,'construction_pass':receipt['construction_all_risk_frames_pass'],
        'preserved_F7975':preserved['pass'],'rendered':not args.build_only,'G1':False,'G2':False}),flush=True)


if __name__=='__main__':main()
