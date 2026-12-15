"""Three native impact frames using the reviewed R03 three-body bronze rig.

The frozen impact builder still owns every flash, ray, camera, hero and pose.
Only its bronze factory and that asset's shape-key-aware parenting are adapted.
"""
from pathlib import Path
from types import SimpleNamespace
import argparse,hashlib,importlib.util,json,math,os,sys,time
import bpy

HERE=Path(__file__).resolve().parent
BASE=Path(os.environ.get('GRAVITY_NATIVE_PRODUCTION_ROOT',str(HERE.parent))).resolve()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def build(args):
    freeze=json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    for rel,digest in freeze['files'].items():
        path=HERE/'entry.py' if rel=='monument_impact_759_r02/entry.py' else BASE/rel
        assert sha(path)==digest,('Frozen source changed',rel)
    M=load('impact_r02_frozen_monument',BASE/'opening_monument_r01/entry.py')
    C=load('impact_r02_frozen_bronze_r03',BASE/'monument_arc_745_r03/bronze_controls.py')
    A=M.A;lib=M.lib
    original_factory=A.bronze_statue;original_group=A.group
    calls={'bronze_factory':0,'bronze_parent':0}
    bronze=[]

    def same_three_body_bronze(name='BRONZE_THREE_FIGURE',z=0):
        assert name=='IMPACT_MONUMENT_SILHOUETTE' and z==0
        calls['bronze_factory']+=1
        objects=C.refined_bronze(A,name='IMPACT_R02_R03_THREE_BRONZE_BODIES',z=z)
        bronze.extend(objects)
        materials={};seen=set();outline=lib.rgba('#48301f')[:3]
        for ob in objects:
            # Preserve the native view rig. Its last pose is F758; hold that
            # projected shape through the three impact frames, as a linked asset.
            assert ob.data.shape_keys is not None
            action=ob.data.shape_keys.animation_data.action
            for fc in action.fcurves:fc.extrapolation='CONSTANT'
            for mat in ob.data.materials:
                if mat.name in seen:continue
                seen.add(mat.name)
                em=next(n for n in mat.node_tree.nodes if n.type=='EMISSION')
                is_outline=math.dist(tuple(em.inputs[0].default_value)[:3],outline)<1e-5
                # M.impact already maps BRONZE_DARK to its cream ink and every
                # other bronze plane to its dark mass, then animates polarity.
                materials[(A.BRONZE_DARK if is_outline else A.BRONZE,len(seen))]=mat
        return SimpleNamespace(objects=objects,materials=materials)

    def linked_native_group(name,objects,pivot=(640,360),layer=0):
        if name!='IMPACT_NATIVE_STATUE':return original_group(name,objects,pivot,layer)
        assert objects==bronze and pivot==(640,355) and layer==3
        calls['bronze_parent']+=1
        root=lib.empty(name);root.location=(pivot[0]*1.5,(720-pivot[1])*1.5,layer)
        # This is the same parenting operation used by the verified R03 arc.
        # Moving every key block with Basis prevents a shape-key offset jump.
        for ob in objects:
            ob.parent=root
            for key in ob.data.shape_keys.key_blocks:
                for v in key.data:
                    v.co.x-=pivot[0]*1.5;v.co.y-=(720-pivot[1])*1.5
        return root

    A.bronze_statue=same_three_body_bronze;A.group=linked_native_group
    try:
        scene=M.impact(args)
    finally:
        A.bronze_statue=original_factory;A.group=original_group
    assert calls=={'bronze_factory':1,'bronze_parent':1}
    assert scene.frame_start==759 and scene.frame_end==761
    scene['revision_scope']='759..761 only; same R03 bronze identity; frozen impact timing and assets'
    scene['bronze_rig_sha256']=freeze['files']['monument_arc_745_r03/bronze_controls.py']
    scene['reference_pixels_loaded']=False;scene['quality_status']='HOLD_CANDIDATE_NOT_FINAL'
    assert not [im for im in bpy.data.images if im.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    return scene

def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',required=True)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
    p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3)
    p.add_argument('--no-denoise',action='store_true');p.add_argument('--save-native',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,args.frames.split(','))))
    assert frames and all(759<=f<=761 for f in frames),'Only three authored impact frames759..761'
    args.out.mkdir(parents=True,exist_ok=True)
    if any((args.out/f'F{f:06d}.png').exists()for f in frames):raise RuntimeError('Refuse to replace native evidence')
    t=time.monotonic();scene=build(args);build_seconds=time.monotonic()-t
    receipt={'schema':'gravity-monument-impact-r02/1','backend':'github'if os.getenv('GITHUB_ACTIONS')else'cloud',
        'source_frames':frames,'authored_scope':[759,761],'resolution':[args.width,args.height],
        'samples':args.samples,'threads':args.threads,'build_seconds':build_seconds,
        'source_sha256':{'entry.py':sha(HERE/'entry.py'),'SOURCE_FREEZE.json':sha(HERE/'SOURCE_FREEZE.json')},
        'bronze_rig_sha256':scene['bronze_rig_sha256'],'one_build_per_batch':True,
        'frozen_impact_builder_reused':True,'impact_flash_camera_hero_pose_unchanged':True,
        'reference_pixels_loaded':False,'final_approved_frames':0,'quality_status':'HOLD','frames':[]}
    scene.frame_set(759)
    if args.save_native:
        native=args.out/'MONUMENT_IMPACT_R02_ANIMATED_NATIVE.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(native),compress=True)
        receipt['native_checkpoint']={'path':native.name,'sha256':sha(native),'bytes':native.stat().st_size,'animated_frames':[759,761]}
    for frame in frames:
        scene.frame_set(frame);path=args.out/f'F{frame:06d}.png';scene.render.filepath=str(path);t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        row={'frame':frame,'png':path.name,'sha256':sha(path),'render_seconds':time.monotonic()-t,'objects':len(scene.objects)}
        receipt['frames'].append(row)
        (args.out/'MONUMENT_IMPACT_R02_EXECUTION.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('MONUMENT_IMPACT_R02_FRAME '+json.dumps(row),flush=True)

if __name__=='__main__':main()
