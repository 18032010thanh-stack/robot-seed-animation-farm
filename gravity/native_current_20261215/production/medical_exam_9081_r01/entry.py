"""Render only the307 examination frames9081..9387 from immutable R03 scene art."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/'production/medical_exam_9009_r03'
sys.path.insert(0,str(SOURCE))
import art as A

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def source_hashes():
    frozen=json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    rows=[]
    for path,expected in frozen['source_pins'].items():
        actual=sha(ROOT/path)
        if actual!=expected:raise RuntimeError('Native source freeze mismatch: '+path)
        rows.append({'path':path,'sha256':actual})
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
    p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3)
    p.add_argument('--save-native',action='store_true');p.add_argument('--no-denoise',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    frames=list(map(int,args.frames.split(',')))
    if not frames or frames!=sorted(set(frames)) or not set(frames)<=set(range(9081,9388)):
        raise ValueError('This independent unit permits only unique ascending frames9081..9387; wide9009..9080 remains HOLD')
    if args.width*9!=args.height*16:raise ValueError('Preserve exact16:9 camera')
    if not 1<=args.threads<=8:raise ValueError('Threads must be in1..8')
    sources=source_hashes()
    args.out.mkdir(parents=True,exist_ok=True)
    evidence=args.out/'native_evidence';evidence.mkdir(exist_ok=True)
    print('MEDICAL_EXAM9009_BUILD_START',flush=True)
    start=time.perf_counter()
    scene=A.E.lib.init_scene('MEDICAL_EXAM9009_NATIVE',args,A.FIRST,A.LAST)
    scene.cycles.use_denoising=not args.no_denoise
    scene.cycles.transparent_max_bounces=96
    stats=A.build();build_seconds=time.perf_counter()-start
    attachment=A.attachment_gate()
    (evidence/'evaluated_attachment_gate.json').write_text(json.dumps(attachment,indent=2)+'\n')
    if attachment['status']!='PASS_STRUCTURAL_ONLY':
        raise RuntimeError('Native control attachment check failed before render')
    if any(i.source=='FILE' and i.filepath for i in bpy.data.images):
        raise RuntimeError('File-based raster production input is forbidden')
    if any(n.type=='TEX_IMAGE' for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes):
        raise RuntimeError('No image texture nodes are authorized')
    scene['quality_status']='HOLD_NATIVE_CANDIDATE_NOT_FINAL'
    scene['native_source_freeze_sha256']=sha(HERE/'SOURCE_FREEZE.json')
    receipt={'schema':'gravity-medical-exam9009-native/1',
             'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud',
             'source_scope':[9081,9387],'inherited_scene_scope':[A.FIRST,A.LAST],
             'excluded_held_wide':[9009,9080],'requested_frames':frames,
             'source_files':sources,'source_pixels_loaded':False,'ai_images':False,
             'scene_build_count':1,'build_seconds':build_seconds,
             'native_object_count':stats['objects'],'native_mesh_vertices':stats['mesh_vertices'],
             'native_controls':stats,'authored_shots':[s for s in A.SHOTS if s[0]>=9081],
             'evaluated_attachment_gate':attachment,
             'native_geometry_rebuilt_per_frame':False,
             'render':{'size':[args.width,args.height],'fps':'30/1','samples':args.samples,
                       'engine':'CYCLES','threads':args.threads,'denoise':not args.no_denoise},
             'visual_status':'HOLD','final_approved_frames':0,'frames':[]}
    if args.save_native:
        path=evidence/'MEDICAL_EXAM307_F009081_F009387_NATIVE.blend'
        scene.frame_set(A.FIRST);A.activate_camera(A.FIRST);bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        receipt['native_checkpoint']={'path':path.name,'bytes':path.stat().st_size,'sha256':sha(path),'saved_before_first_render':True}
    report=evidence/'render_receipt.json';report.write_text(json.dumps(receipt,indent=2)+'\n')
    print('MEDICAL_EXAM9009_BUILD_COMPLETE',json.dumps({'seconds':build_seconds,'objects':stats['objects']}),flush=True)
    for frame in frames:
        path=args.out/f'F{frame:06d}.png'
        if path.exists():raise RuntimeError('Refusing to overwrite native evidence: '+path.name)
        scene.frame_set(frame);A.activate_camera(frame);bpy.context.view_layer.update();scene.render.filepath=str(path)
        start=time.perf_counter();bpy.ops.render.render(write_still=True)
        receipt['frames'].append({'frame':frame,'path':path.name,'bytes':path.stat().st_size,
                                 'sha256':sha(path),'render_seconds':time.perf_counter()-start})
        report.write_text(json.dumps(receipt,indent=2)+'\n')
        print('MEDICAL_EXAM9009_FRAME_COMPLETE',frame,flush=True)
    print('MEDICAL_EXAM9009_COMPLETE',frames,flush=True)

if __name__=='__main__':main()
