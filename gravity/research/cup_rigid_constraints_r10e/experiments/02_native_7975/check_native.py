"""Build, inspect, save and replay authored risk poses; never render."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]))
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.native import bake
from research.cup_contact_reassessment_r10d.inspect_construction_stages import raw_geometry
from research.cup_contact_reassessment_r10d.inspect_native import enrich,check_pairs
from research.cup_bowl_r10.check_candidate import _geometry
from research.cup_grasp_r10c.native_proof import capture,compare_capture,make_inspection_cameras,alternate_geometry
from volumetric.camera import set_camera
from volumetric.face import set_expression


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--parameters',required=True);p.add_argument('--output',required=True)
    p.add_argument('--frames',default='7962,7969,7975')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);started=time.monotonic()
    saved=json.loads(Path(args.parameters).read_text());parameters=dict(zip(saved['frames'],saved['parameters']))
    frames=sorted({int(x) for x in args.frames.split(',')});env=build_contexts(frames)
    scene,actor,bowl,camera,face=(env[k] for k in ('scene','actor','bowl','camera','face'))
    def callback(frame):set_camera(camera,frame,'cup');set_expression(face,frame,'cup')
    state=bake(env,parameters,frames=frames,frame_callback=callback)
    objects=[actor['rig'].name,bowl['root'].name,actor['head'].name,camera.name,*[o.name for o in state['objects']]]
    rows=[];snapshots={}
    for frame in frames:
        scene.frame_set(frame);bpy.context.view_layer.update();context=next(c for c in env['contexts'] if c['frame']==frame)
        skins={s:enrich(state['skin'][s],_geometry(state['skin'][s])) for s in ('l','r')}
        head=enrich(actor['head'],_geometry(actor['head']));prop=enrich(bowl['body'],_geometry(bowl['body']))
        row={'frame':frame,'hands':{},'inter_hand':check_pairs(skins['l'],skins['r'],scene=scene),
            'bowl_head':check_pairs(prop,head,scene=scene),
            'root_matrix_max_error':max(abs(actor['rig'].matrix_world[r][c]-context['actor_matrix'][r][c]) for r in range(4) for c in range(4))}
        for side in ('l','r'):
            raw=state['geometry'][frame][side]['raw'];rawgeo=raw_geometry(raw['points'],raw['faces'],raw['all_weights'],actor['rig'].matrix_world)
            row['hands'][side]={'raw_self':check_pairs(rawgeo,rawgeo,same=True,scene=scene),
                'subdivision_self':check_pairs(skins[side],skins[side],same=True,scene=scene),
                'head':check_pairs(skins[side],head,scene=scene),'bowl':check_pairs(skins[side],prop,scene=scene),
                'topology':skins[side]['topology'],'vertices':len(skins[side]['vertices']),
                'triangle_topology_sha256':hashlib.sha256(json.dumps(skins[side]['triangles']).encode()).hexdigest()}
        rows.append(row);snapshots[frame]=capture(scene,objects)
        print('RIGID_NATIVE_GATE',frame,json.dumps({'inter_hand':row['inter_hand']['proper_crossing_pairs'],
            'hands':{s:{k:h[k]['proper_crossing_pairs'] for k in ('raw_self','subdivision_self','head','bowl')} for s,h in row['hands'].items()}}),flush=True)
    inspect=make_inspection_cameras(scene,camera,actor['head']);camera_name=camera.name;head_name=actor['head'].name
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True);path=out/'cup_rigid_constraints_native.blend'
    scene.frame_start=min(frames);scene.frame_end=max(frames)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene;replay=[]
    for frame in frames:
        scene.frame_set(frame);bpy.context.view_layer.update();replay.append({'frame':frame,**compare_capture(snapshots[frame],capture(scene,objects))})
    alternate=alternate_geometry(scene,bpy.data.objects[camera_name],inspect,bpy.data.objects[head_name])
    replay_pass=all(max(r['world_matrix_max_error'],r['bone_matrix_max_error'],r['evaluated_skin_sample_max_error_m'])<5.e-5 and r['face_visibility_equal'] for r in replay)
    crossing_pass=all(r['inter_hand']['proper_crossing_pairs']==0 and r['bowl_head']['proper_crossing_pairs']==0 and
        all(h[k]['proper_crossing_pairs']==0 for h in r['hands'].values() for k in ('raw_self','subdivision_self','head','bowl')) for r in rows)
    result={'status':'NATIVE_AUTHORED_RISK_FRAMES_NO_VISUAL_APPROVAL','source_frames':frames,
        'proper_crossing_gate':crossing_pass,'saved_replay_pass':replay_pass,'native_geometry':rows,
        'bake':state['receipt'],'saved_replay':replay,'alternate_camera_geometry':alternate,
        'saved_scene_sha256':digest(path),'input_parameters_sha256':digest(args.parameters),
        'source_modules':{n:digest(HERE/n) for n in ('native.py','check_native.py','kinematics.py','cage.py','buffers.py','context.py')},
        'seconds':time.monotonic()-started,'consecutive_41_frame_motion_scope':False,
        'G1':False,'G2':False,'G3':False,'local_render_calls':0,'source_image_inputs':0,
        'limitations':['Contact patch distances and source features are recorded by the parameter solve; triangle clearance alone is not a grasp pass.',
            'Saved replay proof covers authored risk frames only. Unauthored interpolated frames are not approved.',
            'Head remains the common approximately 63 mm illustrative relief. Alternate cameras inspect fixed object geometry.',
            'Visible style, fingertip packing, rim occlusion and motion still require real GitHub renders.']}
    (out/'native_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print('RIGID_NATIVE_RESULT',crossing_pass,replay_pass,flush=True)


if __name__=='__main__':main()
