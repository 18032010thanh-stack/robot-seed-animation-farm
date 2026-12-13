"""One native build/reload comparison after import-only runtime extraction."""
from pathlib import Path
import hashlib,json,random,sys,time
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORK=ROOT.parents[1]
sys.path[:0]=[str(HERE),str(ROOT)]
import bpy
from mathutils import Vector
import surface
from research.office_arm_transport_r15_full.native_geometry import mesh_geometry
from check_native import pose_camera

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
start=time.monotonic();previous=json.loads((HERE/'native_receipt.json').read_text())
baseline=Path(previous['saved_blend']);source=WORK/'office_research/office_actor_r15_staging_candidate.blend'
assert sha(baseline)==previous['saved_blend_sha256'] and sha(source)==previous['source_saved_blend_sha256']
runtime={n:sha(HERE/n) for n in ('surface.py','field.py','construction.py','geometry.py','bindings.py')}
names=[surface.ARM,surface.ARM+'_outline','OFFICE HERO gold wrist cuff L','OFFICE HERO gold wrist cuff L_outline','OFFICE HERO arm gold piping L']
expected={};state={}
bpy.ops.wm.open_mainfile(filepath=str(baseline),use_scripts=False);scene=bpy.context.scene
for f in range(309,355):
    scene.frame_set(f);bpy.context.view_layer.update()
    expected[f]={n:[list(p) for p in mesh_geometry(bpy.data.objects[n])[0]] for n in names};state[f]=pose_camera(scene)
bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False);scene=bpy.context.scene
build=surface.bake(scene,range(309,355));maximum=0.
for f in range(309,355):
    scene.frame_set(f);bpy.context.view_layer.update();assert pose_camera(scene)==state[f]
    for n in names:
        actual,_=mesh_geometry(bpy.data.objects[n]);maximum=max(maximum,max((p-Vector(q)).length for p,q in zip(actual,expected[f][n])))
assert maximum<1.e-7
scene.frame_set(330);out=WORK/'office_research/office_r15_joint_surface_bundled_full46.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);blend_sha=sha(out)
bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False);scene=bpy.context.scene
order=list(range(309,355));random.Random(1505).shuffle(order);reload_error=0.
for f in order:
    scene.frame_set(f);bpy.context.view_layer.update();assert pose_camera(scene)==state[f]
    for n in names:
        actual,_=mesh_geometry(bpy.data.objects[n]);reload_error=max(reload_error,max((p-Vector(q)).length for p,q in zip(actual,expected[f][n])))
assert reload_error<1.e-7 and runtime=={n:sha(HERE/n) for n in runtime}
assert sha(baseline)==previous['saved_blend_sha256'] and sha(source)==previous['source_saved_blend_sha256']
report={'status':'RUNTIME_ONLY_BUNDLE_NATIVE_GEOMETRY_IDENTICAL_TO_FULL_JOINT_PROOF',
    'source_stage2_sha256':sha(source),'pre_extraction_proof_sha256':sha(HERE/'native_receipt.json'),
    'pre_extraction_saved_blend_sha256':sha(baseline),'runtime_sources':runtime,
    'extraction_receipt_sha256':sha(HERE/'source_extraction_receipt.json'),
    'checked_frames':46,'objects':names,'maximum_pre_save_world_mesh_difference_m':maximum,
    'maximum_reloaded_shuffled_world_mesh_difference_m':reload_error,
    'bone_root_camera_visibility_states_identical':True,'frame_order':order,
    'saved_blend':str(out),'saved_blend_sha256':blend_sha,'saved_blend_bytes':out.stat().st_size,
    'checker_sha256':sha(Path(__file__)),'elapsed_seconds':time.monotonic()-start,
    'render_calls':0,'G1':False,'G2':False,'G3':False,
    'scope':'No duplicate collision/visibility audit: all five native surfaces and all pose/camera/visibility states match the previously audited scene exactly.'}
(HERE/'bundle_native_comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print('JOINT_RUNTIME_BUNDLE',json.dumps(report),flush=True)
