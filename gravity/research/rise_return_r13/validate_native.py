"""Bounded saved native replay; no room rebuild and no render calls."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry
import bpy
from volumetric.materials import make_materials
from volumetric.camera import make_camera


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter();bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.frame_start=entry.START;scene.frame_end=entry.END
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;camera=make_camera(scene);actor=entry.character.build_actor(make_materials())
    pose_bake_matrices={}
    for f in range(entry.START,entry.END+1):
        entry.frame_state(scene,camera,actor,f,keyframe=True)
        pose_bake_matrices[f]={b.name:[list(row) for row in b.matrix] for b in actor['rig'].pose.bones}
    design=entry.illustration._design_camera(scene);states={}
    for f in entry.RISK_FRAMES:
        print('RETURN_VALIDATION_ART '+str(f),flush=True)
        entry.frame_state(scene,camera,actor,f)
        state=entry.build_art(scene,actor,f,design);fx=entry.build_fx(scene,design,f)
        state['fx_receipt']=fx['receipt'];state['fx_objects']=fx['objects']
        state['expected_pose']={b.name:[list(row) for row in b.matrix] for b in actor['rig'].pose.bones}
        entry.illustration.visibility_keys(state['objects']+state['fx_objects'],f,entry.START,entry.END)
        states[f]=state
    hidden=entry.illustration.hide_support_from_camera(scene,actor)
    bundle=dict(scene=scene,camera=camera,actor=actor,states=states,pose_bake_matrices=pose_bake_matrices)
    checked=entry.validate(bundle);path=args.out/'RISE_RETURN_R13_7KEYS_BUILD_ONLY.blend'
    names={f:{k:[o.name for o in s[k]] for k in ('objects','fx_objects')} for f,s in states.items()}
    rig_name=actor['rig'].name;camera_name=camera.name
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(path));bundle['scene']=bpy.context.scene
    bundle['camera']=bpy.data.objects[camera_name];actor['rig']=bpy.data.objects[rig_name]
    for f,s in states.items():
        for key in ('objects','fx_objects'):s[key]=[bpy.data.objects[n] for n in names[f][key]]
    checked=entry.validate(bundle,reopened=True)
    limb_errors=[];pose_rows=[]
    for f in range(entry.START,entry.END+1):
        t=entry.targets(f);j=t['fitted_joints'];row={'frame':f,'ray_fit_residuals':t['fitting_residuals']}
        for side in ('l','r'):
            for a,b,length in (('hip','knee',.84),('knee','ankle',.72),('shoulder','elbow',.62),('elbow','wrist',.49)):
                limb_errors.append(abs((j[a+'_'+side]-j[b+'_'+side]).length-length))
        pose_rows.append(row)
    receipt={'schema':'gravity.v1.rise_return.r13.native_structure.v1','version':entry.VERSION,
       'status':'SOURCE_READY_GITHUB_VISUAL_QA_REQUIRED','source_sha256':entry.source_id(),
       'source_closure':entry.source_closure(),'source_range':[entry.START,entry.END],
       'risk_frames':list(entry.RISK_FRAMES),'actor_animation_frames':122,'native_art_states':7,
       'saved_scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'saved_scene':path.name,'scene_scope':'retained actor camera plus7art and FX states; unchanged chamber excluded',
       'max_limb_length_error_m':max(limb_errors),
       'max_joint_ray_fit_residual_m':max(v for row in pose_rows for v in row['ray_fit_residuals'].values()),
       'pose_residuals':pose_rows,'validation':checked,'hidden_support':hidden,
       'art_receipts':{f:s['receipt'] for f,s in states.items()},
       'event_receipts':{f:s['fx_receipt'] for f,s in states.items()},
       'build_seconds':time.perf_counter()-start,'render_calls':0,'external_image_inputs':0,
       'visual_gates':{'G1_graphics':False,'G2_motion':False,'G3_complete_video':False},
       'limits':['This bounded replay excludes the already retained chamber rebuild.',
                 'Seven cleanup states validate native construction, not122-frame visual motion.',
                 'Hidden joint depths and camera similarity are inferred; source silhouettes require actual GitHub comparison.',
                 'Return body, hands, leg anatomy, floor contacts and chalk timing are not visually approved.']}
    (args.out/'native_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('RETURN_NATIVE_VALIDATION '+json.dumps({k:v for k,v in receipt.items() if k not in ('source_closure','pose_residuals','art_receipts','event_receipts')}),flush=True)


if __name__=='__main__':main()
