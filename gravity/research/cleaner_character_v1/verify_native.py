"""Build/save/reopen fixture only. No camera, renderer invocation or pixels."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parents[1]))
import bpy,numpy as np
from research.cleaner_character_v1 import character
from research.cleaner_character_v1.source_identity import source_identity

DEMONSTRATIONS=[(8316,{'lean':.18}),(8356,{'lean':.32,'grip_upper':.96,'grip_lower':.75}),
    (8371,{'lean':.28,'grip_upper':1.04,'grip_lower':.78}),(8398,{'lean':.14,'head_view':'source_front'}),
    (8416,{'lean':.18,'grip_upper':1.13,'grip_lower':.80}),(8436,{'lean':.20,'grip':.35,'blink':1.})]


def capture(names,rig_name,frame):
    scene=bpy.context.scene;scene.frame_set(frame);bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get();digest=hashlib.sha256();flags={}
    for name in names:
        obj=bpy.data.objects[name];ev=obj.evaluated_get(deps)
        digest.update(name.encode());digest.update(np.array(ev.matrix_world,dtype=np.float32).tobytes())
        if obj.type in {'MESH','CURVE'}:
            mesh=ev.to_mesh();coords=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get('co',coords);digest.update(coords.tobytes());ev.to_mesh_clear()
        flags[name]=[bool(obj.hide_render),bool(obj.hide_viewport),bool(obj.visible_camera)]
    rig=bpy.data.objects[rig_name]
    return {'complete_native_geometry_and_transform_sha256':digest.hexdigest(),
        'bones':{b.name:[list(row) for row in b.matrix] for b in rig.pose.bones},'visibility':flags}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out.mkdir(parents=True,exist_ok=True)
    sid,files=source_identity()
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    state=character.build(scene);rows=[]
    for frame,controls in DEMONSTRATIONS:
        row=character.pose(state,controls,frame=frame);rows.append(row)
        if row['maximum_bone_head_error_m']>1e-5 or row['maximum_link_length_error_m']>1e-5:
            raise RuntimeError('Fixed-link articulation invariant failed')
    names=sorted(o.name for o in state['collection'].all_objects);rig_name=state['rig'].name
    snapshots={str(f):capture(names,rig_name,f) for f,c in DEMONSTRATIONS}
    counts={k:len(v) for k,v in state['parts'].items()};bone_count=len(state['rig'].data.bones)
    lengths=dict(state['rest_lengths']);scene['cleaner_source_sha256']=sid
    path=args.out/'cleaner_native_asset_build_only.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False)
    replay=[]
    for frame,controls in reversed(DEMONSTRATIONS):
        actual=capture(names,rig_name,frame)
        if actual!=snapshots[str(frame)]:raise RuntimeError('Saved native cleaner geometry/bones/visibility replay differs')
        replay.append({'frame':frame,'complete_geometry_transforms_bones_visibility_equal':True})
    if bpy.data.images:raise RuntimeError('Unexpected image inputs in native cleaner')
    report={'status':'BUILD_ONLY_REUSABLE_ASSET_NOT_SOURCE_POSE_OR_VISUAL_PASS','source_sha256':sid,'source_closure':files,
        'bone_count':bone_count,'part_counts':counts,'fixed_rest_lengths_m':lengths,'poses':rows,'saved_replay':replay,
        'saved_scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'image_inputs':0,'local_render_calls':0,
        'reference_images_in_runtime':False,'G1':False,'G2':False,'G3':False,
        'limitations':['Six demonstration poses exercise the rig; they are not fitted source poses.',
            'Continuous60-pose performance, continuous eyelid motion and grip/contact checks remain open.',
            'Head/coat/hand appearance requires actual GitHub rendering and same-frame source comparison.']}
    (args.out/'native_build_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print('CLEANER_NATIVE_ASSET',json.dumps({'source_sha256':sid,'bone_count':bone_count,'part_counts':counts,
        'six_saved_replays_equal':True,'local_render_calls':0}),flush=True)

if __name__=='__main__':main()
