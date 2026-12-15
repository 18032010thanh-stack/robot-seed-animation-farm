"""Render native OPEN_041..051, global source frames854..1140.

Deterministic native mesh drawings, procedural pigment and Blender compositing.
Every saved .blend is an explicitly labelled single-frame snapshot.
"""
import argparse,hashlib,json,os,sys,time
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parent
for q in (ROOT,ROOT.parent/'opening_r01'):
    if str(q) not in sys.path:sys.path.insert(0,str(q))
sys.path.remove(str(ROOT));sys.path.insert(0,str(ROOT))
from native import Canvas,initialize_scene,new_collection
from actors import draw_actors
from city import draw_environment,draw_foreground
from chamber import draw_room_background,draw_room_props
from common import ease

SHOTS=[('OPEN_041',854,915),('OPEN_042',916,945),('OPEN_043',946,984),('OPEN_044',985,1006),('OPEN_045',1007,1033),('OPEN_046',1034,1053),('OPEN_047',1054,1069),('OPEN_048',1070,1093),('OPEN_049',1094,1109),('OPEN_050',1110,1119),('OPEN_051',1120,1140)]

def frames(spec):
    out=[]
    for token in spec.split(','):
        if ':' in token or '-' in token:
            a,b=map(int,token.replace('-',':').split(':'));out.extend(range(a,b+1))
        else:out.append(int(token))
    if any(f<854 or f>1140 for f in out):raise ValueError('Scope854..1140')
    return sorted(set(out))

def room_light(obj,frame,nozzle=False):
    """Native shader-space illumination independent of source image pixels."""
    nt=obj.data.materials[0].node_tree
    em=next(n for n in nt.nodes if n.type=='EMISSION');base=em.inputs['Color'].links[0].from_socket
    geo=nt.nodes.new('ShaderNodeNewGeometry');dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE'
    dist.inputs[1].default_value=(260,-325,0) if not nozzle else (220,-260,0)
    nt.links.new(geo.outputs['Position'],dist.inputs[0])
    remap=nt.nodes.new('ShaderNodeMapRange');remap.clamp=True
    remap.inputs['From Min'].default_value=0;remap.inputs['From Max'].default_value=460 if not nozzle else 750
    remap.inputs['To Min'].default_value=1;remap.inputs['To Max'].default_value=0
    nt.links.new(dist.outputs['Value'],remap.inputs['Value'])
    powr=nt.nodes.new('ShaderNodeMath');powr.operation='POWER';powr.inputs[1].default_value=1.35
    nt.links.new(remap.outputs['Result'],powr.inputs[0])
    ambient=1-ease((frame-1120)/8) if not nozzle else .15
    add=nt.nodes.new('ShaderNodeMath');add.operation='ADD';add.inputs[1].default_value=.45*ambient
    nt.links.new(powr.outputs[0],add.inputs[0])
    tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MIX';tint.use_clamp=False
    tint.inputs[1].default_value=(.42,.50,.85,1) if not nozzle else (.78,.68,.74,1)
    tint.inputs[2].default_value=(1.8,1.30,.93,1) if not nozzle else (1.35,1.18,1.05,1)
    nt.links.new(add.outputs[0],tint.inputs[0])
    mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
    nt.links.new(base,mult.inputs[1]);nt.links.new(tint.outputs[0],mult.inputs[2]);nt.links.new(mult.outputs[0],em.inputs['Color'])

def composite(scene,bg,fg,f):
    while len(scene.view_layers)>1:scene.view_layers.remove(scene.view_layers[-1])
    back=scene.view_layers[0];back.name='BRIDGE_ENVIRONMENT';front=scene.view_layers.new('BRIDGE_ACTORS_PROPS')
    back.layer_collection.children[fg.name].exclude=True;front.layer_collection.children[bg.name].exclude=True
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear()
    b=nt.nodes.new('CompositorNodeRLayers');b.layer=back.name
    a=nt.nodes.new('CompositorNodeRLayers');a.layer=front.name
    if 854<=f<=915:blur_px=12
    elif 985<=f<=1033 or 1094<=f<=1109:blur_px=70
    elif 1054<=f<=1069 or 1110<=f<=1119:blur_px=2.5
    else:blur_px=.6
    blur=nt.nodes.new('CompositorNodeBlur');blur.filter_type='FAST_GAUSS'
    blur.size_x=max(1,int(blur_px*scene.render.resolution_x/1920));blur.size_y=max(1,int(blur_px*scene.render.resolution_y/1080))
    nt.links.new(b.outputs['Image'],blur.inputs['Image'])
    over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1
    nt.links.new(blur.outputs['Image'],over.inputs[1]);nt.links.new(a.outputs['Image'],over.inputs[2])
    output=over.outputs[0]
    flash=next((max(0,1-(f-start)/3) for start in (883,934,1081) if start<=f<start+3),0)
    if flash:
        box=nt.nodes.new('CompositorNodeBoxMask');box.x=.5;box.y=.88;box.width=1.4;box.height=.85
        soft=nt.nodes.new('CompositorNodeBlur');soft.filter_type='FAST_GAUSS';soft.size_x=1;soft.size_y=int(scene.render.resolution_y*.16)
        nt.links.new(box.outputs[0],soft.inputs[0])
        strength=nt.nodes.new('CompositorNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=flash*.97
        nt.links.new(soft.outputs[0],strength.inputs[0])
        screen=nt.nodes.new('CompositorNodeMixRGB');screen.blend_type='MIX';screen.inputs[2].default_value=(1,1,1,1)
        nt.links.new(strength.outputs[0],screen.inputs[0]);nt.links.new(output,screen.inputs[1]);output=screen.outputs[0]
    glow=nt.nodes.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='MEDIUM';glow.threshold=1.05;glow.size=7
    nt.links.new(output,glow.inputs[0]);output=glow.outputs[0]
    comp=nt.nodes.new('CompositorNodeComposite');nt.links.new(output,comp.inputs[0])

def build(f,width,height,samples,threads):
    scene=initialize_scene(f,100,samples);scene.frame_start=854;scene.frame_end=1140
    scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.threads=threads
    scene['production_method']='Manually authored native contours, facade projection, metal and poster geometry; native procedural pigment; no image inputs'
    scene['global_source_shot']=next(name for name,a,b in SHOTS if a<=f<=b)
    bg=new_collection('BRIDGE_NATIVE_ENVIRONMENT');fg=new_collection('BRIDGE_NATIVE_CHARACTERS_AND_PROPS')
    env=Canvas('BRIDGE_ENVIRONMENT_GEOMETRY',bg,0,.12);draw_environment(env,f);draw_room_background(env,f);envobj=env.mesh()
    actor=Canvas('BRIDGE_ACTOR_PROP_GEOMETRY',fg,20,.012);draw_actors(actor,f);draw_room_props(actor,f);actorobj=actor.mesh()
    fore=Canvas('BRIDGE_FOREGROUND_GEOMETRY',fg,30,.07);draw_foreground(fore,f)
    if fore.verts:fore.mesh()
    if 1120<=f<=1140:room_light(envobj,f)
    elif 1054<=f<=1069 or 1110<=f<=1119:
        room_light(envobj,f,True);room_light(actorobj,f,True)
    composite(scene,bg,fg,f)
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    return scene,{'shot':scene['global_source_shot'],'objects':len(scene.objects),'meshes':sum(o.type=='MESH' for o in scene.objects),'vertices':sum(len(o.data.vertices) for o in scene.objects if o.type=='MESH'),'paths':env.path_count+actor.path_count+fore.path_count,'external_image_inputs':0}

def main():
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p=argparse.ArgumentParser();p.add_argument('--frames',default='854,915,916,946,984,985,1006,1007,1034,1053,1054,1070,1094,1110,1119,1120,1140');p.add_argument('--out',required=True)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3)
    p.add_argument('--save-blend',action='store_true');args=p.parse_args(argv)
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    deps=list(sorted(ROOT.glob('*.py')))+[ROOT.parent/'opening_r01'/'native.py']
    receipt={'schema':'gravity-bridge-native/1','status':'CANDIDATE_NOT_FINAL','G1':'HOLD','G2':'NOT_REVIEWED_FULL287','scope':[854,1140],'requested_frames':frames(args.frames),'fps':30,'resolution':[args.width,args.height],'samples':args.samples,'threads':args.threads,'engine':'CYCLES','blender':bpy.app.version_string,'backend':'native-github' if os.getenv('GITHUB_ACTIONS') else 'native-cloud','source':{str(q.relative_to(ROOT.parent)):hashlib.sha256(q.read_bytes()).hexdigest() for q in deps},'frames':[]}
    if os.getenv('GITHUB_ACTIONS'):receipt['execution']={k:os.getenv(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA')}
    for f in receipt['requested_frames']:
        started=time.monotonic();scene,stats=build(f,args.width,args.height,args.samples,args.threads)
        stats['frame']=f;stats['build_seconds']=round(time.monotonic()-started,3)
        if args.save_blend or f==receipt['requested_frames'][0]:
            blend=out/f'BRIDGE_CANDIDATE_F{f:06d}_SNAPSHOT.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True);stats['native_snapshot']=str(blend)
        png=out/f'F{f:06d}.png';scene.render.filepath=str(png);started=time.monotonic();bpy.ops.render.render(write_still=True)
        stats.update(png=str(png),png_sha256=hashlib.sha256(png.read_bytes()).hexdigest(),render_seconds=round(time.monotonic()-started,3))
        receipt['frames'].append(stats);(out/'native_execution_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('BRIDGE_FRAME_COMPLETE '+json.dumps(stats),flush=True)
    print('BRIDGE_NATIVE_COMPLETE '+str(out/'native_execution_receipt.json'),flush=True)

if __name__=='__main__':main()
