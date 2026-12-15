"""Native source-observed office breach and end-of-opening sequence1835..1944."""
import argparse,hashlib,json,math,os,sys,time
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parent
for p in [ROOT.parent/'opening_r01',ROOT.parent/'origin_drop_r01',ROOT]:
    if str(p) not in sys.path:sys.path.insert(0,str(p))
from native import Canvas,initialize_scene,new_collection
from support import Draw,keyed,screen_object,project
from geometry import camera_world,deep_office,blue_room,shaft_world
import drawings

SHOTS=[('OPEN_079',1835,1862),('OPEN_080',1863,1884),('OPEN_081',1885,1902),('OPEN_082',1903,1905),('OPEN_083',1906,1918),('OPEN_084',1919,1944)]

def composite(scene,bg,fg,f):
    while len(scene.view_layers)>1:scene.view_layers.remove(scene.view_layers[-1])
    back=scene.view_layers[0];back.name='OFFICE_WORLD';front=scene.view_layers.new('OFFICE_FOREGROUND')
    back.layer_collection.children[fg.name].exclude=True;front.layer_collection.children[bg.name].exclude=True
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear();n=nt.nodes;l=nt.links
    b=n.new('CompositorNodeRLayers');b.layer=back.name;a=n.new('CompositorNodeRLayers');a.layer=front.name
    blur=n.new('CompositorNodeBlur');blur.filter_type='FAST_GAUSS'
    size=keyed(f,[(1835,0),(1840,0),(1844,3),(1850,7),(1854,2),(1862,.8),(1863,.7),(1876,.7),(1884,5),(1885,1),(1902,1),(1903,0),(1905,0),(1906,7),(1912,8),(1918,.7),(1919,.7),(1944,.7)])
    blur.size_x=max(1,round(size*scene.render.resolution_x/1920));blur.size_y=max(1,round(size*scene.render.resolution_y/1080));l.new(b.outputs['Image'],blur.inputs[0])
    over=n.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1;l.new(blur.outputs[0],over.inputs[1]);l.new(a.outputs['Image'],over.inputs[2])
    glow=n.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='MEDIUM';glow.threshold=1.08;glow.size=7;l.new(over.outputs[0],glow.inputs[0]);out=n.new('CompositorNodeComposite');l.new(glow.outputs[0],out.inputs[0])

def build(f,width,height,samples,threads):
    scene=initialize_scene(f,100,samples);scene.frame_start=1835;scene.frame_end=1944;scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.threads=threads
    scene['production_method']='New authored native office world, perspective cameras, native actor view drawings and native effects; no external images'
    scene['source_shot']=next(s for s,a,b in SHOTS if a<=f<=b)
    bg=new_collection('OFFICE_NATIVE_ENVIRONMENT');fg=new_collection('OFFICE_NATIVE_ACTORS_AND_EFFECTS');cam=scene.camera
    if f<=1862:
        camera_world(cam,f);deep_office(bg,f)
        if f>=1847:shaft_world(bg,f)
    elif f<=1884:
        camera_world(cam,f,True);blue_room(bg,f)
        if f>=1876:shaft_world(bg,f,True)
    else:
        cam.data.clip_end=5000
    bpy.context.view_layer.update()
    if f<=1884:
        c=Canvas('OFFICE_NATIVE_BREAKAGE_AND_FEET',fg,0,.04);d=Draw(c)
        if f<=1862:drawings.office_debris(d,f)
        else:drawings.low_feet(d,f,project(cam,(-3.63,6.83,5)));drawings.office_debris(d,f,True)
        if c.verts:screen_object(c.mesh(),cam,70)
    else:
        c=Canvas('OFFICE_NATIVE_VIEW_BACKDROP',bg,0,.08);d=Draw(c);drawings.background(d,f);screen_object(c.mesh(),cam,200)
        c=Canvas('OFFICE_NATIVE_ACTOR_DRAWING',fg,0,.035);d=Draw(c);drawings.foreground(d,f);screen_object(c.mesh(),cam,100)
    composite(scene,bg,fg,f)
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    meshes=[o for o in scene.objects if o.type=='MESH']
    return scene,{'shot':scene['source_shot'],'objects':len(scene.objects),'meshes':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),'external_image_inputs':0,'camera_type':cam.data.type,'camera_location':list(cam.location),'camera_rotation':list(cam.rotation_euler)}

def frames(spec):
    a=[]
    for t in spec.split(','):
        if ':' in t or '-' in t:
            x,y=map(int,t.replace('-',':').split(':'));a.extend(range(x,y+1))
        else:a.append(int(t))
    if not a or min(a)<1835 or max(a)>1944:raise ValueError('Scope1835..1944')
    return sorted(set(a))

def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',default='1835,1851,1862,1863,1884,1885,1902,1903,1905,1906,1912,1918,1919,1944');p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3);p.add_argument('--save-blend',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    deps=sorted(ROOT.glob('*.py'))+[ROOT.parent/'opening_r01/native.py',ROOT.parent/'origin_drop_r01/support.py']
    rec={'schema':'gravity-officebreach-native/1','scope':[1835,1944],'status':'CANDIDATE_NOT_FINAL','G1':'HOLD','G2':'NOT_REVIEWED_FULL110','source':{str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in deps},'resolution':[args.width,args.height],'fps':30,'samples':args.samples,'threads':args.threads,'engine':'CYCLES','blender':bpy.app.version_string,'backend':'native-github' if os.getenv('GITHUB_ACTIONS') else 'native-cloud','frames':[]}
    if os.getenv('GITHUB_ACTIONS'):rec['execution']={k:os.getenv(k) for k in ['GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA']}
    for f in frames(args.frames):
        t=time.monotonic();scene,stats=build(f,args.width,args.height,args.samples,args.threads);stats.update(frame=f,build_seconds=round(time.monotonic()-t,3))
        if args.save_blend or not rec['frames']:
            p=out/f'OFFICEBREACH_CANDIDATE_F{f:06d}_SNAPSHOT.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True);stats['native_snapshot']=str(p)
        p=out/f'F{f:06d}.png';scene.render.filepath=str(p);t=time.monotonic();bpy.ops.render.render(write_still=True);data=p.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n' and data[-12:-4]==b'\x00\x00\x00\x00IEND','Incomplete render PNG'
        stats.update(png=str(p),png_sha256=hashlib.sha256(data).hexdigest(),render_seconds=round(time.monotonic()-t,3));rec['frames'].append(stats);(out/'native_execution_receipt.json').write_text(json.dumps(rec,indent=2)+'\n');print('OFFICEBREACH_FRAME_COMPLETE '+json.dumps(stats),flush=True)
    print('OFFICEBREACH_NATIVE_COMPLETE '+str(out/'native_execution_receipt.json'),flush=True)

if __name__=='__main__':main()
