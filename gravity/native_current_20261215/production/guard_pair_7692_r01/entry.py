"""Native Cycles candidate: guard medium52, reaction12 and seated wide27."""
import argparse,hashlib,json,os,sys,time
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parent
for p in [ROOT.parent/'opening_r01',ROOT.parent/'origin_drop_r01',ROOT]:sys.path.insert(0,str(p))
from native import Canvas,initialize_scene,new_collection
from support import Draw,keyed
import art as A
import environment as E

RANGES=[(7692,7743),(7786,7797),(7798,7824)]

def frames(spec):
    result=[]
    for p in spec.split(','):
        if ':' in p or '-' in p:
            a,b=map(int,p.replace('-',':').split(':'));result.extend(range(a,b+1))
        else:result.append(int(p))
    result=sorted(set(result))
    if not result or any(not any(a<=f<=b for a,b in RANGES) for f in result):raise ValueError('Only guard91 source ranges are authorized')
    return result

def deps():
    return [ROOT/'entry.py',ROOT/'art.py',ROOT/'environment.py',ROOT.parent/'guard_window_4307_r01/art.py',ROOT.parent/'opening_r01/native.py',ROOT.parent/'origin_drop_r01/support.py']

def build(f,a):
    s=initialize_scene(f,100,a.samples);s.render.resolution_x=a.width;s.render.resolution_y=a.height;s.render.threads_mode='FIXED';s.render.threads=a.threads
    s.render.film_transparent=False;s.cycles.use_denoising=False;s.cycles.transparent_max_bounces=8
    s.frame_start=7692;s.frame_end=7824;s.use_nodes=False
    while len(s.view_layers)>1:s.view_layers.remove(s.view_layers[-1])
    shot='GUARD_MEDIUM' if f<=7743 else 'GUARD_REACTION' if f<=7797 else 'GUARD_WIDE'
    scale=keyed(f,[(7692,1),(7743,1.075)]) if shot=='GUARD_MEDIUM' else keyed(f,[(7798,1),(7824,1.09)]) if shot=='GUARD_WIDE' else 1
    anchor=(480,410) if shot=='GUARD_MEDIUM' else (480,270)
    def drawer(c):return Draw(c,anchor[0]*(1-scale),anchor[1]*(1-scale),scale)
    back=new_collection('GUARD91_CORRIDOR');c=Canvas('GUARD91_NATIVE_WALL_BENCH',back,0,.045);E.draw(drawer(c),f,shot);c.mesh()
    actors=new_collection('GUARD91_ACTORS');c=Canvas('GUARD91_NATIVE_GUARDS',actors,10,.012)
    {'GUARD_MEDIUM':A.medium,'GUARD_REACTION':A.reaction,'GUARD_WIDE':A.wide_pair}[shot](drawer(c),f);c.mesh()
    s['global_source_shot']=shot;s['reference_pixels_loaded']=False;s['quality_status']='HOLD_CANDIDATE_ONLY';s['production_method']='Native batched semantic mesh geometry, independently authored guard faces/limbs and native procedural wall pigment'
    if any(i.source=='FILE' and i.filepath for i in bpy.data.images):raise RuntimeError('No external image inputs authorized')
    if any(n.type=='TEX_IMAGE' for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes):raise RuntimeError('No image texture nodes authorized')
    s.frame_set(f);bpy.context.view_layer.update()
    return s,{'shot':shot,'objects':len(s.objects),'meshes':sum(o.type=='MESH' for o in s.objects),'vertices':sum(len(o.data.vertices) for o in s.objects if o.type=='MESH'),'external_image_inputs':0,'camera_authored_scale':scale}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=1);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);requested=frames(a.frames);a.out.mkdir(parents=True,exist_ok=True)
    r={'schema':'gravity-guard-pair91-native/1','status':'CANDIDATE_NOT_FINAL','quality_gates':{'G1':'HOLD','G2':'HOLD','G3':'HOLD'},'approved_final_frames':0,'resolution':[a.width,a.height],'fps':30,'samples':a.samples,'threads':a.threads,'engine':'CYCLES','blender':bpy.app.version_string,'reference_pixels_loaded':False,'backend':'github' if os.getenv('GITHUB_ACTIONS')=='true' else 'cloud','source_files':{str(p.relative_to(ROOT.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in deps()},'requested_frames':requested,'frames':[]}
    seen=set()
    for f in requested:
        started=time.perf_counter();s,stats=build(f,a)
        if a.save_native or stats['shot'] not in seen:
            native=a.out/f'GUARD91_{stats["shot"]}_F{f:06d}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(native),compress=True);stats['native_snapshot']=str(native)
        seen.add(stats['shot']);p=a.out/f'F{f:06d}.png';s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
        payload=p.read_bytes()
        if payload[:8]!=b'\x89PNG\r\n\x1a\n' or payload[-12:-4]!=b'\x00\x00\x00\x00IEND':raise RuntimeError('Truncated native PNG')
        stats.update(frame=f,png=p.name,sha256=hashlib.sha256(payload).hexdigest(),bytes=len(payload),build_render_seconds=time.perf_counter()-started);r['frames'].append(stats)
        (a.out/'native_execution_receipt.json').write_text(json.dumps(r,indent=2)+'\n');print('GUARD91_FRAME_COMPLETE '+json.dumps(stats),flush=True)
    print('GUARD91_COMPLETE',len(requested),flush=True)

if __name__=='__main__':main()
