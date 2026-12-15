"""Native chamber carry/lowering/dial sequence, source2655..2819.

Physical native world and actor contours; authored native floor reflection pass.
Private source frames are used only for human visual research, never loaded here.
"""
import argparse,hashlib,json,os,sys,time
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parent
for p in [ROOT.parent/'opening_r01',ROOT.parent/'origin_drop_r01',ROOT.parent/'opening_officebreach_r01',ROOT]:sys.path.insert(0,str(p))
from native import Canvas,initialize_scene,new_collection
from support import Draw,keyed,project
from room import build_environment,camera_pose
from actors import build_actors
from gauge import dial,glow_params

SHOTS=[('PART02_016',2655,2737),('PART02_017',2738,2769),('PART02_018',2770,2819)]

def parse_frames(spec):
    frames=[]
    for part in spec.split(','):
        if ':' in part or '-' in part:
            a,b=map(int,part.replace('-',':').split(':'));frames.extend(range(a,b+1))
        else:frames.append(int(part))
    frames=sorted(set(frames));assert frames and min(frames)>=2655 and max(frames)<=2819,'Scope2655..2819'
    return frames

def composite(scene,bg,fg,reflection,f):
    while len(scene.view_layers)>1:scene.view_layers.remove(scene.view_layers[-1])
    world=scene.view_layers[0];world.name='CARRY_WORLD';front=scene.view_layers.new('CARRY_ACTORS')
    layers=[(world,bg),(front,fg)];collections=[bg,fg]
    if reflection:
        reflected=scene.view_layers.new('CARRY_FLOOR_REFLECTION');layers.append((reflected,reflection));collections.append(reflection)
    for layer,keep in layers:
        for c in collections:layer.layer_collection.children[c.name].exclude=c!=keep
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear();n=nt.nodes;l=nt.links
    back=n.new('CompositorNodeRLayers');back.layer=world.name;output=back.outputs['Image']
    if reflection:
        ref=n.new('CompositorNodeRLayers');ref.layer=reflected.name
        blur=n.new('CompositorNodeBlur');blur.filter_type='FAST_GAUSS';blur.size_x=max(1,int(scene.render.resolution_x/960*1.5));blur.size_y=max(1,int(scene.render.resolution_y/540*.65));l.new(ref.outputs['Image'],blur.inputs[0])
        over=n.new('CompositorNodeAlphaOver');over.inputs[0].default_value=.74 if f<=2737 else .20;l.new(output,over.inputs[1]);l.new(blur.outputs[0],over.inputs[2]);output=over.outputs[0]
    act=n.new('CompositorNodeRLayers');act.layer=front.name
    over=n.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1;l.new(output,over.inputs[1]);l.new(act.outputs['Image'],over.inputs[2]);output=over.outputs[0]
    if f>=2770:
        gp=glow_params(f)
        if gp:
            cx,cy,rx,ry=gp;outer=n.new('CompositorNodeEllipseMask');inner=n.new('CompositorNodeEllipseMask')
            for mask,r1,r2 in [(outer,rx+7,ry+7),(inner,rx-7,ry-7)]:
                mask.x=cx/960;mask.y=1-cy/540;mask.mask_width=2*r1/960;mask.mask_height=2*r2/960
            ring=n.new('CompositorNodeMath');ring.operation='SUBTRACT';ring.use_clamp=True;l.new(outer.outputs[0],ring.inputs[0]);l.new(inner.outputs[0],ring.inputs[1])
            soft=n.new('CompositorNodeBlur');soft.filter_type='FAST_GAUSS';soft.size_x=max(1,int(scene.render.resolution_x/960*8));soft.size_y=max(1,int(scene.render.resolution_y/540*8));l.new(ring.outputs[0],soft.inputs[0])
            add=n.new('CompositorNodeMixRGB');add.blend_type='ADD';add.inputs[2].default_value=(.75,.64,.38,1);l.new(soft.outputs[0],add.inputs[0]);l.new(output,add.inputs[1]);output=add.outputs[0]
        glow=n.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='HIGH';glow.threshold=.98;glow.size=7;l.new(output,glow.inputs[0]);output=glow.outputs[0]
    out=n.new('CompositorNodeComposite');l.new(output,out.inputs[0])

def build(f,width,height,samples,threads):
    s=initialize_scene(f,100,samples);s.frame_start=2655;s.frame_end=2819;s.render.resolution_x=width;s.render.resolution_y=height;s.render.threads=threads
    s['global_source_shot']=next(name for name,a,b in SHOTS if a<=f<=b)
    s['production_method']='Native authored world-space chamber and actor meshes; physical circular opening and open vault leaf; mirrored native actor geometry floor pass; native dial glyphs and needle. No raster inputs.'
    bg=new_collection('CARRY_CHAMBER_NATIVE_WORLD');fg=new_collection('CARRY_ACTORS_NATIVE');ref=None
    if f<2770:
        camera_pose(s.camera,f);build_environment(bg,'front' if f<=2737 else 'rear')
        ref=new_collection('CARRY_NATIVE_FLOOR_REFLECTION');stats=build_actors(fg,ref,f)
        stats['adult_ground_screen']=project(s.camera,stats['adult_world']);stats['child_head_screen']=project(s.camera,stats['child_head_world'])
    else:
        front=Canvas('CARRY_NATIVE_DIAL',fg,2,.065);stats=dial(Draw(front),f);front.mesh()
    composite(s,bg,fg,ref,f)
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    meshes=[o for o in s.objects if o.type=='MESH']
    stats.update(shot=s['global_source_shot'],objects=len(s.objects),meshes=len(meshes),vertices=sum(len(o.data.vertices) for o in meshes),native_paths=sum(o.get('native_authored_paths',0) for o in meshes),external_image_inputs=0,camera_type=s.camera.data.type,camera_location=list(s.camera.location),camera_rotation=list(s.camera.rotation_euler),camera_lens=s.camera.data.lens)
    return s,stats

def dependencies():
    return [ROOT/name for name in ('entry.py','room.py','actors.py','gauge.py')]+[ROOT.parent/'opening_r01/native.py',ROOT.parent/'origin_drop_r01/support.py',ROOT.parent/'origin_drop_r01/art.py',ROOT.parent/'opening_officebreach_r01/geometry.py']

def main():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p=argparse.ArgumentParser();p.add_argument('--frames',default='2655,2737,2738,2769,2770,2805,2819');p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3);p.add_argument('--save-blend',action='store_true');args=p.parse_args(a)
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    r={'schema':'gravity-origin-carry-native/1','scope':[2655,2819],'status':'CANDIDATE_NOT_FINAL','G1':'HOLD','G2':'NOT_REVIEWED_FULL165','approved_frames':0,'fps':30,'resolution':[args.width,args.height],'samples':args.samples,'threads':args.threads,'engine':'CYCLES','blender':bpy.app.version_string,'backend':'native-github' if os.getenv('GITHUB_ACTIONS') else 'native-cloud','source':{str(q.relative_to(ROOT.parent)):hashlib.sha256(q.read_bytes()).hexdigest() for q in dependencies()},'requested_frames':parse_frames(args.frames),'frames':[]}
    if os.getenv('GITHUB_ACTIONS'):r['execution']={k:os.getenv(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA')}
    for f in r['requested_frames']:
        started=time.monotonic();s,stats=build(f,args.width,args.height,args.samples,args.threads);stats.update(frame=f,build_seconds=round(time.monotonic()-started,3))
        if args.save_blend or f==r['requested_frames'][0]:
            path=out/f'CARRY_CANDIDATE_F{f:06d}_SNAPSHOT.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);stats['native_snapshot']=str(path)
        path=out/f'F{f:06d}.png';s.render.filepath=str(path);started=time.monotonic();bpy.ops.render.render(write_still=True)
        payload=path.read_bytes();assert payload[:8]==b'\x89PNG\r\n\x1a\n' and payload[-12:-4]==b'\x00\x00\x00\x00IEND','Incomplete PNG'
        stats.update(png=str(path),png_sha256=hashlib.sha256(payload).hexdigest(),render_seconds=round(time.monotonic()-started,3));r['frames'].append(stats)
        (out/'native_execution_receipt.json').write_text(json.dumps(r,indent=2)+'\n');print('CARRY_FRAME_COMPLETE '+json.dumps(stats),flush=True)
    print('CARRY_NATIVE_COMPLETE '+str(out/'native_execution_receipt.json'),flush=True)

if __name__=='__main__':main()
