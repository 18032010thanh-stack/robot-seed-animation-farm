from pathlib import Path
import bpy,sys,json,hashlib,importlib.util
ROOT=Path('/workspace/scratch/21938aeb3c20');OUT=ROOT/'private_qa/cup_expression_timing'
sys.path.insert(0,str(ROOT/'gravity_repo/gravity'))
spec=importlib.util.spec_from_file_location('volumetric.face_candidate',OUT/'face_candidate.py')
candidate=importlib.util.module_from_spec(spec);spec.loader.exec_module(candidate)
p=ROOT/'private_qa/volume_r09_b003/outputs/volume-61c232dc5bcc8347/cup_7994_7994_animated.blend'
bpy.ops.wm.open_mainfile(filepath=str(p));scene=bpy.context.scene
head=bpy.data.objects['GravityHeadVolume']
ink=bpy.data.objects['GravityHeadCurl'].data.materials[0]
old=[o for o in list(bpy.data.objects) if o != head and o.get('gravity_face_version')]
before={o.name:tuple(tuple(r) for r in o.matrix_world) for o in scene.objects if o not in old}
for o in old:bpy.data.objects.remove(o,do_unlink=True)
face=candidate.build_face(head,{'ink':ink},.57)
rows=[]
for f in range(7987,7995):
    row=candidate.set_expression(face,f,'cup');rows.append(row)
    assert row['visible_group_count']==1
after={o.name:tuple(tuple(r) for r in o.matrix_world) for o in scene.objects if o.name in before}
assert before==after
assert not [i for i in bpy.data.images if i.source in ('FILE','MOVIE','SEQUENCE')]
# Same semantic source track; other shot families must select exactly the old states.
from volumetric import face as baseline
assert all(candidate._select_group(face,f,'rise')==baseline._select_group(face,f,'rise') for f in range(8058,8266))
expected=['cup_worried','cup_worried','cup_half_smile','cup_low_lid','cup_closed','cup_closed','cup_closed','cup_closed']
assert [r['group'] for r in rows]==expected
receipt={'status':'NATIVE_TIMING_BUILD_ISOLATION_PASS_VISUAL_PENDING','blender_version':bpy.app.version_string,
 'input_blend_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256((OUT/'face_candidate.py').read_bytes()).hexdigest(),
 'source_frames':list(range(7987,7995)),'states':rows,'unrelated_object_transforms_unchanged':len(before),
 'rise_track_8058_8265_unchanged':True,'images_used':0,'local_render':False,
 'limitations':'No native image rendered; early/open glyph placement, anatomy and full source match remain unapproved.'}
(OUT/'native_build_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='states'}))
