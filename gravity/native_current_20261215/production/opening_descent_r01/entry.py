"""Render native OPEN_016..019 candidate, global source frames 355..428."""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parent
for q in (ROOT,ROOT.parent/'opening_r01'):
    if str(q) not in sys.path:sys.path.insert(0,str(q))
# Local names take priority over the frozen helper's sibling modules.
sys.path.remove(str(ROOT));sys.path.insert(0,str(ROOT))
from native import Canvas,initialize_scene,new_collection
from characters import draw_pair
from environment import draw_environment

def frames(spec):
    out=[]
    for token in spec.split(','):
        if ':' in token or '-' in token:
            a,b=map(int,token.replace('-',':').split(':'));out.extend(range(a,b+1))
        else:out.append(int(token))
    if any(f<355 or f>428 for f in out):raise ValueError('Scope 355..428')
    return sorted(set(out))

def composite(scene,bg,fg):
    while len(scene.view_layers)>1:scene.view_layers.remove(scene.view_layers[-1])
    back=scene.view_layers[0];back.name='FACADE'
    front=scene.view_layers.new('ACTORS')
    back.layer_collection.children[fg.name].exclude=True
    front.layer_collection.children[bg.name].exclude=True
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear()
    b=nt.nodes.new('CompositorNodeRLayers');b.layer=back.name
    a=nt.nodes.new('CompositorNodeRLayers');a.layer=front.name
    blur=nt.nodes.new('CompositorNodeDBlur');blur.iterations=4;blur.distance=.005;blur.angle=1.43
    nt.links.new(b.outputs['Image'],blur.inputs['Image'])
    over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1
    nt.links.new(blur.outputs[0],over.inputs[1]);nt.links.new(a.outputs['Image'],over.inputs[2])
    glow=nt.nodes.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='MEDIUM';glow.threshold=1.05;glow.size=7
    nt.links.new(over.outputs[0],glow.inputs[0])
    output=nt.nodes.new('CompositorNodeComposite');nt.links.new(glow.outputs[0],output.inputs[0])

def build(frame,width,height,samples,threads):
    scene=initialize_scene(frame,100,samples)
    scene.frame_start=355;scene.frame_end=428;scene.render.threads=threads
    scene.render.resolution_x=width;scene.render.resolution_y=height
    bg=new_collection('DESCENT_FACADE');fg=new_collection('DESCENT_ACTORS')
    env=Canvas('DESCENT_NATIVE_ENVIRONMENT',bg,0,.09);draw_environment(env,frame);env.mesh()
    ghost_paths=0
    # Two actual native translucent silhouettes reproduce the short temporal
    # afterimages on the source's cut-in frames. They are not raster overlays.
    start=355 if frame<383 else (396 if frame<=412 else None)
    if start is not None and 0<=frame-start<4:
        fade=1-(frame-start)/4
        for j,(dx,dy,opacity) in enumerate([(18,-51,.16),(38,-99,.09)]):
            ghost=Canvas(f'DESCENT_NATIVE_AFTERIMAGE_{j}',fg,10+j,0)
            draw_pair(ghost,frame)
            for k,v in enumerate(ghost.verts):ghost.verts[k]=(v[0]+dx,v[1]-dy,v[2])
            obj=ghost.mesh();ghost_paths+=ghost.path_count
            nt=obj.data.materials[0].node_tree
            emission=next(n for n in nt.nodes if n.type=='EMISSION')
            output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
            trans=nt.nodes.new('ShaderNodeBsdfTransparent')
            blend=nt.nodes.new('ShaderNodeMixShader');blend.inputs[0].default_value=opacity*fade
            nt.links.new(trans.outputs[0],blend.inputs[1]);nt.links.new(emission.outputs[0],blend.inputs[2]);nt.links.new(blend.outputs[0],output.inputs[0])
    actor=Canvas('DESCENT_NATIVE_CONTOURS',fg,20,.012);draw_pair(actor,frame);actor.mesh()
    composite(scene,bg,fg)
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    return scene,{'objects':len(scene.objects),'meshes':sum(o.type=='MESH' for o in scene.objects),
        'vertices':sum(len(o.data.vertices) for o in scene.objects if o.type=='MESH'),
        'paths':env.path_count+actor.path_count+ghost_paths,'external_image_inputs':0}

def main():
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p=argparse.ArgumentParser();p.add_argument('--frames',default='355,383,396,413,428');p.add_argument('--out',required=True)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
    p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3)
    p.add_argument('--save-blend',action='store_true');args=p.parse_args(argv)
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    dependencies=list(sorted(ROOT.glob('*.py')))+[ROOT.parent/'opening_r01'/'native.py']
    receipt={'schema':'gravity-descent-native/1','status':'CANDIDATE_NOT_FINAL','G1':'HOLD','G2':'NOT_REVIEWED',
      'scope':[355,428],'requested_frames':frames(args.frames),'fps':30,'resolution':[args.width,args.height],
      'samples':args.samples,'threads':args.threads,'engine':'CYCLES','blender':bpy.app.version_string,
      'backend':'native-github' if os.getenv('GITHUB_ACTIONS') else 'native-cloud',
      'source':{str(q.relative_to(ROOT.parent)):hashlib.sha256(q.read_bytes()).hexdigest() for q in dependencies},'frames':[]}
    if os.getenv('GITHUB_ACTIONS'):
        receipt['execution']={k:os.getenv(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA')}
    for f in receipt['requested_frames']:
        started=time.monotonic();scene,stats=build(f,args.width,args.height,args.samples,args.threads)
        stats['frame']=f;stats['build_seconds']=round(time.monotonic()-started,3)
        if args.save_blend or f==receipt['requested_frames'][0]:
            blend=out/f'DESCENT_CANDIDATE_F{f:06d}_SNAPSHOT.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True);stats['native_snapshot']=str(blend)
        path=out/f'F{f:06d}.png';scene.render.filepath=str(path);started=time.monotonic();bpy.ops.render.render(write_still=True)
        stats.update(png=str(path),png_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),render_seconds=round(time.monotonic()-started,3))
        receipt['frames'].append(stats);(out/'native_execution_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('DESCENT_FRAME_COMPLETE '+json.dumps(stats),flush=True)
    print('DESCENT_NATIVE_COMPLETE '+str(out/'native_execution_receipt.json'),flush=True)

if __name__=='__main__':main()
