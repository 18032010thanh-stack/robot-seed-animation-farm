"""Linked contact revision for only F1410-F1464; final quality remains HOLD."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,sys,time
import bpy

HERE=Path(__file__).resolve().parent
BASE=Path(os.environ.get('GRAVITY_NATIVE_PRODUCTION_ROOT',str(HERE.parent))).resolve()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
L=load('proof_frozen_single_lamp',BASE/'opening_lamp_1324_r01/entry.py')
F=load('proof_frozen_lampfight',BASE/'opening_lampfight_1456_r01/entry.py')
R=load('isolated_finger_joint_controls',HERE/'grip_controls.py')

def shot_for_frame(frame):
    for shot,a,b in [(59,1410,1415),(60,1416,1417),(61,1418,1447),
                     (62,1448,1449),(63,1450,1455),(64,1456,1464)]:
        if a<=frame<=b:return shot
    raise ValueError(frame)

def build(args,frame):
    assert 1410<=frame<=1464,'Only the55-frame grip family is enabled'
    module=L if frame<1456 else F.L
    R.bind(module)
    original=module.compressed_hand
    frozen=F.C.freeze_geometry
    module.compressed_hand=R.compressed_hand
    try:
        if frame>=1456:
            # The shared parent helper preserves point-animation coordinates.
            # Keep new linked finger animation instead of freezing at1456.
            F.C.freeze_geometry=lambda objects,f:bpy.context.scene.frame_set(f)
        shot=shot_for_frame(frame)
        scene=L.build(args,shot) if frame<1456 else F.build(args,64)
    finally:
        module.compressed_hand=original
        F.C.freeze_geometry=frozen
    if frame>=1456:
        for ob in scene.objects:
            if ob.type!='CURVE' or not ob.name.startswith(('protagonist_gripping_hand','hand_cool_cel_shadow')):continue
            anim=ob.data.animation_data
            if not anim or not anim.action:continue
            for fc in anim.action.fcurves:
                if fc.array_index!=0 or not fc.data_path.endswith('.co'):continue
                for kp in fc.keyframe_points:
                    if kp.co.y>540:kp.co.y=2.8*kp.co.y-972
                fc.update()
    scene.render.threads_mode='FIXED';scene.render.threads=args.threads
    scene['quality_status']='ISOLATED_GRIP_PROOF_NOT_APPROVED_FOR_INTEGRATION'
    scene['reference_pixels_loaded']=False
    assert not [im for im in bpy.data.images if im.source=='FILE']
    assert not [node for mat in bpy.data.materials if mat.use_nodes for node in mat.node_tree.nodes if node.type=='TEX_IMAGE']
    scene.frame_set(frame)
    return scene

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',default='1410,1455,1456,1464');p.add_argument('--out',required=True,type=Path)
    p.add_argument('--width',type=int,default=640);p.add_argument('--height',type=int,default=360)
    p.add_argument('--samples',type=int,default=8);p.add_argument('--threads',type=int,default=2)
    p.add_argument('--no-denoise',action='store_true');p.add_argument('--save-native',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out.mkdir(parents=True,exist_ok=True)
    frames=list(map(int,args.frames.split(',')));assert frames and all(1410<=f<=1464 for f in frames)
    receipt={'schema':'gravity-lamp-grip-contact-r04/1','source_frames':frames,
             'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud',
             'resolution':[args.width,args.height],'samples':args.samples,'threads':args.threads,
             'source':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')},
             'reference_pixels_loaded':False,'approved_for_integration':False,
             'approved_final_frames':0,'quality_status':'HOLD_PROOF_ONLY','frames':[]}
    active_shot=None
    for frame in frames:
        shot=shot_for_frame(frame);t=time.monotonic()
        reused=active_shot==shot
        if not reused:
            scene=build(args,frame);active_shot=shot
        scene.frame_set(frame);build_seconds=time.monotonic()-t
        if args.save_native:
            bpy.ops.wm.save_as_mainfile(filepath=str(args.out/f'GRIP_PROOF_F{frame:06d}.blend'),compress=True)
        path=args.out/f'F{frame:06d}.png';scene.render.filepath=str(path);t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        receipt['frames'].append({'frame':frame,'scene_reused':reused,'build_seconds':build_seconds,
             'render_seconds':time.monotonic()-t,'objects':len(scene.objects),
             'png':str(path),'png_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
        (args.out/'PROOF_EXECUTION.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('GRIP_PROOF_FRAME '+json.dumps(receipt['frames'][-1]),flush=True)

if __name__=='__main__':main()
