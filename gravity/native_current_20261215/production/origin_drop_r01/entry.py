"""Native origin chamber/drop sequence, global frames1945..2281.

All scene inputs are authored Python geometry and native materials. Source
frames are private visual research only. Saved blends are single-frame snapshots.
"""
import argparse,hashlib,json,math,os,sys,time
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parent
for q in (ROOT.parent/'opening_r01',ROOT):
    if str(q) not in sys.path:sys.path.insert(0,str(q))
from native import Canvas,initialize_scene,new_collection,mix
from support import Draw,keyed,ease,clamp,tint_object,screen_object,project
from world import build_world,camera_pose,floor_art
from art import macro_background,macro_foreground,macro_params,free_drop,gauge,chalk,streaks,impact,residual

SHOTS=[('OPEN_085',1945,2024),('OPEN_086+PART02_001',2025,2104),('PART02_002',2105,2126),('PART02_003',2127,2172),('PART02_004',2173,2266),('PART02_005',2267,2268),('PART02_006',2269,2281)]

def parse_frames(spec):
    result=[]
    for token in spec.split(','):
        if ':' in token or '-' in token:
            a,b=map(int,token.replace('-',':').split(':'));result.extend(range(a,b+1))
        else:result.append(int(token))
    if not result or min(result)<1945 or max(result)>2281:raise ValueError('Scope1945..2281')
    return sorted(set(result))

def composite(scene,bg,fg,reflection,f):
    while len(scene.view_layers)>1:scene.view_layers.remove(scene.view_layers[-1])
    back=scene.view_layers[0];back.name='ORIGIN_WORLD';front=scene.view_layers.new('ORIGIN_NATIVE_FX')
    back.layer_collection.children[fg.name].exclude=True;front.layer_collection.children[bg.name].exclude=True
    if reflection:
        reflected=scene.view_layers.new('ORIGIN_NATIVE_REFLECTION')
        for layer,kept in [(back,bg),(front,fg),(reflected,reflection)]:
            for collection in (bg,fg,reflection):layer.layer_collection.children[collection.name].exclude=collection!=kept
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear();n=nt.nodes;l=nt.links
    b=n.new('CompositorNodeRLayers');b.layer=back.name;a=n.new('CompositorNodeRLayers');a.layer=front.name
    if f<=2024:blur_px=15
    elif 2025<=f<=2104:blur_px=1.3
    elif 2105<=f<=2126:blur_px=.6
    elif 2127<=f<=2172:blur_px=27
    else:blur_px=keyed(f,[(2173,6),(2190,13),(2203,33),(2220,27),(2266,26),(2269,22),(2281,22)])
    blur=n.new('CompositorNodeBlur');blur.filter_type='FAST_GAUSS';blur.size_x=max(1,int(blur_px*scene.render.resolution_x/1920));blur.size_y=max(1,int(blur_px*scene.render.resolution_y/1080));l.new(b.outputs['Image'],blur.inputs[0])
    over=n.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1;l.new(blur.outputs[0],over.inputs[1]);l.new(a.outputs['Image'],over.inputs[2]);output=over.outputs[0]
    if reflection:
        cx,cy,rx,ry=macro_params(f)
        ref=n.new('CompositorNodeRLayers');ref.layer=reflected.name
        # Ellipse mask dimensions both use the image width as the unit.
        mask=n.new('CompositorNodeEllipseMask');mask.x=cx/960;mask.y=1-cy/540;mask.mask_width=2*rx*.88/960;mask.mask_height=2*ry*.89/960
        opacity=n.new('CompositorNodeMath');opacity.operation='MULTIPLY';opacity.inputs[1].default_value=keyed(f,[(1966,.025),(1996,.08),(2006,.28),(2012,.78),(2023,.98)]);l.new(mask.outputs[0],opacity.inputs[0])
        alpha=n.new('CompositorNodeSetAlpha');alpha.mode='APPLY';l.new(ref.outputs['Image'],alpha.inputs[0]);l.new(opacity.outputs[0],alpha.inputs[1])
        ref_over=n.new('CompositorNodeAlphaOver');ref_over.inputs[0].default_value=1;l.new(output,ref_over.inputs[1]);l.new(alpha.outputs[0],ref_over.inputs[2]);output=ref_over.outputs[0]
    if f<=1957:
        value=keyed(f,[(1945,0),(1954,0),(1955,.18),(1956,.65),(1957,1)])
        fade=n.new('CompositorNodeMixRGB');fade.blend_type='MIX';fade.inputs[0].default_value=value;fade.inputs[1].default_value=(0,0,0,1);l.new(output,fade.inputs[2]);output=fade.outputs[0]
    flash=keyed(f,[(1945,0),(2023,0),(2024,.68),(2025,.52),(2026,.13),(2028,0),(2091,0),(2093,.12),(2095,0),(2281,0)])
    if flash:
        node=n.new('CompositorNodeMixRGB');node.blend_type='MIX';node.inputs[0].default_value=flash;node.inputs[2].default_value=(1,.91,.8,1);l.new(output,node.inputs[1]);output=node.outputs[0]
    glow=n.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='MEDIUM';glow.threshold=1.08;glow.size=7;l.new(output,glow.inputs[0]);output=glow.outputs[0]
    out=n.new('CompositorNodeComposite');l.new(output,out.inputs[0])

def build(f,width,height,samples,threads):
    scene=initialize_scene(f,100,samples);scene.frame_start=1945;scene.frame_end=2281;scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.threads=threads
    scene.cycles.transparent_max_bounces=8;scene.cycles.max_bounces=2
    scene['production_method']='Native authored geometry, shared world-space chamber/floor, perspective camera orbit/dolly, native reflection render pass with analytic compositor mask; no image inputs'
    scene['global_source_shot']=next(s for s,a,b in SHOTS if a<=f<=b)
    bg=new_collection('ORIGIN_CHAMBER_WORLD');fg=new_collection('ORIGIN_DROP_AND_NATIVE_FX')
    camera=scene.camera;camera_pose(camera,f)
    reflection=None
    if 2025<=f<=2104 or 2173<=f<=2281:
        build_world(bg,f)
        light=Canvas('ORIGIN_FLOOR_HIGHLIGHT',bg,3,.0)
        x=keyed(f,[(2173,450),(2203,450),(2207,465),(2235,464),(2266,464)]) if f>=2173 else 450
        y=keyed(f,[(2173,210),(2190,199),(2203,210)]) if f>=2173 else 210
        if f>=2204:light.ellipse(x,y,14,14,'514658',None,n=72)
        for k in range(22,0,-1):
            r=k*(10/22 if f>=2204 else 1)
            light.ellipse(x,y,r,r*.75,mix('E4A966','9D817A',(k/22)**.38),None,n=48)
        light.ellipse(x,y,1.8 if f>=2204 else 1.9,1.3 if f>=2204 else 1.8,(3,1.8,.9,1) if f>=2204 else (1.6,.9,.38,1),None,n=24)
        if f>=2173:light.mesh()
    else:
        back=Canvas('ORIGIN_MACRO_NATIVE_BACKDROP',bg,0,.12);d=Draw(back)
        if f<=2024:macro_background(d,f)
        elif f<=2126:
            d.path([(-300,-300),(1260,-300),(1260,840),(-300,840)],'A58C80',None)
        else:macro_background(d,f,True)
        screen_object(back.mesh(),camera,200)
    front=Canvas('ORIGIN_SHARP_NATIVE_DRAWING',fg,20,.02);d=Draw(front)
    if f<=2024:
        macro_foreground(d,f)
        screen_object(front.mesh(),camera,100)
        if f>=1966:
            reflection=new_collection('ORIGIN_AUTHORED_REFLECTION_PASS')
            cx,cy,rx,ry=macro_params(f);ref=Canvas('ORIGIN_AUTHORED_FLOOR_REFLECTION',reflection,30,.055)
            sx=-rx/270;sy=ry/225
            dd=Draw(ref,cx+rx*.50-sx*388,cy+ry*.125-sy*250,sx,sy)
            floor_art(dd,paper=False,full=False)
            obj=ref.mesh();tint_object(obj,max(0,.63*(1-ease((f-2006)/9))),'EFCFA1')
            screen_object(obj,camera,99)
        if f>=2010:
            fx=Canvas('ORIGIN_MACRO_ZOOM_STREAKS',fg,40,0);streaks(Draw(fx),f);screen_object(fx.mesh(),camera,95)
    elif 2025<=f<=2104:
        if f<=2029 or 2092<=f<=2096:streaks(d,f)
        # Soft dust puffs are native concentric pigment geometry, behind fine FX.
        if f>=2033:
            import random
            rng=random.Random(682)
            for i in range(6):
                x=keyed(f,[(2033,695),(2104,650)])+rng.uniform(-35,40);y=keyed(f,[(2033,190),(2104,250)])+rng.uniform(-12,20)
                for r in range(16,0,-2):d.ellipse(x,y,r,r*.75,mix('D2BAB0','A08B86',(r/16)**.4),None,n=24)
        if front.verts:screen_object(front.mesh(),camera,100)
    elif 2105<=f<=2126:
        gauge(d,f);screen_object(front.mesh(),camera,100)
    elif 2127<=f<=2172:
        macro_foreground(d,f);screen_object(front.mesh(),camera,100)
    elif 2173<=f<=2266:
        # Source-observed view drawing stays centered during the world camera move.
        # It is an illustrative layer, not a simulated physical drop trajectory.
        p=(480,keyed(f,[(2173,219),(2190,219),(2200,166),(2203,138),(2207,127),(2235,120),(2266,132.5)]))
        radius=keyed(f,[(2173,23),(2190,23),(2203,23),(2220,34),(2266,34)])
        free_drop(d,p[0],p[1],radius,radius*keyed(f,[(2173,1.08),(2190,1.08),(2203,1.30),(2207,1.13),(2220,1.08)]))
        if f<=2204:streaks(d,f)
        chalk(d,f);screen_object(front.mesh(),camera,100)
    elif f<=2268:
        impact(d,f);screen_object(front.mesh(),camera,100)
    else:
        residual(d,f);screen_object(front.mesh(),camera,100)
    composite(scene,bg,fg,reflection,f)
    assert not [im for im in bpy.data.images if im.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    meshes=[o for o in scene.objects if o.type=='MESH']
    return scene,{'shot':scene['global_source_shot'],'objects':len(scene.objects),'meshes':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),'paths':sum(o.get('native_authored_paths',0) for o in meshes),'external_image_inputs':0,'camera_location':list(camera.location),'camera_rotation':list(camera.rotation_euler),'camera_type':camera.data.type,'camera_lens':camera.data.lens,'camera_scale':camera.data.ortho_scale}

def main():
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p=argparse.ArgumentParser();p.add_argument('--frames',default='1956,1976,2023,2050,2126,2145,2173,2190,2203,2235,2267,2268,2281');p.add_argument('--out',required=True)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3);p.add_argument('--save-blend',action='store_true');args=p.parse_args(argv)
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    deps=sorted(ROOT.glob('*.py'))+[ROOT.parent/'opening_r01/native.py']
    receipt={'schema':'gravity-origin-drop-native/1','status':'CANDIDATE_NOT_FINAL','G1':'HOLD','G2':'NOT_REVIEWED_FULL337','scope':[1945,2281],'requested_frames':parse_frames(args.frames),'fps':30,'resolution':[args.width,args.height],'samples':args.samples,'threads':args.threads,'engine':'CYCLES','blender':bpy.app.version_string,'backend':'native-github' if os.getenv('GITHUB_ACTIONS') else 'native-cloud','source':{str(q.relative_to(ROOT.parent)):hashlib.sha256(q.read_bytes()).hexdigest() for q in deps},'frames':[]}
    if os.getenv('GITHUB_ACTIONS'):receipt['execution']={k:os.getenv(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA')}
    for f in receipt['requested_frames']:
        started=time.monotonic();scene,stats=build(f,args.width,args.height,args.samples,args.threads);stats.update(frame=f,build_seconds=round(time.monotonic()-started,3))
        if args.save_blend or f==receipt['requested_frames'][0]:
            path=out/f'ORIGIN_DROP_CANDIDATE_F{f:06d}_SNAPSHOT.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);stats['native_snapshot']=str(path)
        path=out/f'F{f:06d}.png';scene.render.filepath=str(path);started=time.monotonic();bpy.ops.render.render(write_still=True)
        payload=path.read_bytes()
        assert payload[:8]==b'\x89PNG\r\n\x1a\n' and payload[-12:-4]==b'\x00\x00\x00\x00IEND','Incomplete native PNG: possible disk-capacity failure'
        stats.update(png=str(path),png_sha256=hashlib.sha256(payload).hexdigest(),render_seconds=round(time.monotonic()-started,3));receipt['frames'].append(stats)
        (out/'native_execution_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('ORIGIN_DROP_FRAME_COMPLETE '+json.dumps(stats),flush=True)
    print('ORIGIN_DROP_NATIVE_COMPLETE '+str(out/'native_execution_receipt.json'),flush=True)

if __name__=='__main__':main()
