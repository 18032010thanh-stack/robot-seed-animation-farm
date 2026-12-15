"""Isolated14-frame bronze/camera correction; reuse the frozen monument scene."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,sys,time
import bpy

HERE=Path(__file__).resolve().parent
BASE=Path(os.environ.get('GRAVITY_NATIVE_PRODUCTION_ROOT',str(HERE.parent))).resolve()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
M=load('arc_r03_frozen_monument',BASE/'opening_monument_r01/entry.py')
C=load('arc_r03_local_bronze_controls',HERE/'bronze_controls.py')
A=M.A;P=M.P;lib=M.lib;PL=M.PL

def remove_city_sky(p):
    # Keep the existing facade/paving assets but use one persistent sky.
    discard={m.name for k,m in p.materials.items() if k[0]=='#223748'}
    kept=[]
    for ob in p.objects:
        if any(m.name in discard for m in ob.data.materials):
            bpy.data.objects.remove(ob,do_unlink=True)
        else:kept.append(ob)
    p.objects=kept
    return kept

def build(args):
    s=lib.init_scene('OPEN_036_NATIVE_MONUMENT_ARC_R03',args,745,758)
    p=P('ARC_R03_PERSISTENT_SKY')
    p.poly([(-1000,-1000),(2300,-1000),(2300,1700),(-1000,1700)],'#1b2a3b',-200)
    for spec in [
        'M-140 104 Q170 4 355 88 L617 166 Q821 195 1115 110 L1410 40 L1410 129 Q1106 192 920 228 L635 215 L371 143 L147 163 Z',
        'M-70 297 Q196 249 329 299 L602 363 L854 335 L1158 237 L1420 244 L1420 314 L1141 327 L867 420 L626 432 L342 355 L69 367 Z',
        'M-120 534 L129 467 L419 516 L667 537 L922 475 L1154 458 L1390 418 L1390 478 L1118 535 L927 553 L722 610 L437 604 L188 543 L-120 600 Z']:
        p.poly(spec,'#273d50',-199)
    p.flush()
    city=A.city('lift')
    tower=A.group('ARC_R03_TOWER_PITCH_FOLLOW',remove_city_sky(city),(640,360),0)
    A.pose(tower,[(745,191,513,1,26),(750,-150,-20,1,30),(758,-600,-900,1,30)])
    city=A.city()
    plaza=A.group('ARC_R03_PLAZA_PITCH_FOLLOW',remove_city_sky(city),(640,360),0)
    A.pose(plaza,[(745,1600,1600,1.1,-35),(750,1350,970,1.2,-30),
                  (752,1080,1000,1.35,-14),(755,640,670,1.65,0),(758,640,200,1.3,0)])
    before=set(bpy.data.objects);M.crater()
    crater=A.group('ARC_R03_CRATER_PITCH_FOLLOW',[o for o in set(bpy.data.objects)-before if o.type=='MESH'],(640,360),0)
    A.pose(crater,[(745,640,1800,1,0),(750,640,1700,1,0),(754,640,950,1.2,0),
                  (755,640,730,1.2,0),(758,640,200,1.3,0)])
    statue=C.refined_bronze(A)
    # Parenting must translate both base and every native shape-key block.
    root=lib.empty('ARC_R03_AIRBORNE_MONUMENT_TURN')
    root.location=(960,(720-355)*1.5,30)
    for ob in statue:
        ob.parent=root
        for key in ob.data.shape_keys.key_blocks:
            for v in key.data:v.co.x-=960;v.co.y-=(720-355)*1.5
    A.pose(root,[(745,630,355,.96,180),(750,645,353,1.18,225),
                 (755,651,202,1.55,283),(758,652,338,1.28,326)])
    hero=M.flying_hero('ARC_R03_HERO_RELEASE','up')
    A.pose(hero,[(745,647,511,1.25,8),(750,477,532,1.2,-12),
                 (755,319,253,1.55,-16),(756,365,209,1.45,-10)])
    for ob in hero.children:PL.visible_between(ob,745,756)
    hero=M.flying_hero('ARC_R03_HERO_FOLLOW_THROUGH','throw')
    A.pose(hero,[(757,420,193,1.3,-8),(758,462,158,1.2,-8)])
    for ob in hero.children:PL.visible_between(ob,757,758)
    for j in range(6):
        root=A.smoke('ARC_R03_NATIVE_SMOKE_'+str(j),700+(j-3)*110,590,80+(j%3)*16,j,45+j*.1)
        A.pose(root,[(745,650,1000,0,0),(753,650+(j-3)*100,850,0,0),
                     (755,650+(j-3)*100,740,.22,0),(758,650+(j-3)*110,410+(j%3)*70,.75,0)])
    A.flying_debris(745,758,745,18)
    s['revision_scope']='745..758 only; bronze view and linked sky/plaza camera'
    s['reference_pixels_loaded']=False;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL'
    assert not [im for im in bpy.data.images if im.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    return s

def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',required=True)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
    p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3)
    p.add_argument('--no-denoise',action='store_true');p.add_argument('--save-native',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,args.frames.split(','))))
    assert frames and all(745<=f<=758 for f in frames),'Only14 authored frames745..758'
    args.out.mkdir(parents=True,exist_ok=True)
    if any((args.out/f'F{f:06d}.png').exists()for f in frames):raise RuntimeError('Refuse to replace proof/native output')
    t=time.monotonic();scene=build(args);build_s=time.monotonic()-t
    receipt={'schema':'gravity-monument-arc-r03/1','backend':'github'if os.getenv('GITHUB_ACTIONS')else'cloud',
       'source_frames':frames,'authored_scope':[745,758],'resolution':[args.width,args.height],
       'samples':args.samples,'threads':args.threads,'build_seconds':build_s,
       'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in HERE.glob('*.py')},
       'one_build_per_batch':True,'reference_pixels_loaded':False,'final_approved_frames':0,'quality_status':'HOLD','frames':[]}
    scene.frame_set(745)
    if args.save_native:
        path=args.out/'MONUMENT_ARC_R03_ANIMATED_NATIVE.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        receipt['native_checkpoint']={'path':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'animated_frames':[745,758]}
    for f in frames:
        scene.frame_set(f);path=args.out/f'F{f:06d}.png';scene.render.filepath=str(path);t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        record={'frame':f,'png':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'render_seconds':time.monotonic()-t,'objects':len(scene.objects)}
        receipt['frames'].append(record)
        (args.out/'MONUMENT_ARC_R03_EXECUTION.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('MONUMENT_ARC_R03_FRAME '+json.dumps(record),flush=True)

if __name__=='__main__':main()
