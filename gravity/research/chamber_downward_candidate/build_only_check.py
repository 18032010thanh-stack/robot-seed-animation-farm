"""One bounded native build/check. Deliberately no render operator."""
from pathlib import Path
import sys,json,time,hashlib,math
ROOT=Path('/workspace/scratch/21938aeb3c20/gravity_repo/gravity')
PRIVATE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(PRIVATE),str(ROOT),str(ROOT/'legacy_contours')]
import bpy
from mathutils import Vector
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.camera import make_camera,projected_pixel
from volumetric.environment import build_chamber,build_contact
from volumetric.materials import make_materials,add_outline
from volumetric.character import build_actor
from volumetric.face import build_face
import chamber_downward as candidate
start=time.perf_counter()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.render.fps=30
camera=make_camera(scene);room=build_chamber(scene,camera);contact=build_contact(scene,camera)
mats=make_materials();actor=build_actor(mats)
for obj in actor.get('outline_objects',[]):
 if not obj.get('gravity_no_outline',False):add_outline(obj,obj.get('gravity_outline_thickness_hint',.027 if obj==actor['head'] else .022))
face=build_face(actor['head'],mats,radius=.57)
expression=candidate.build_expression_groups(face);glyph=candidate.add_surface_100g(actor);fx=candidate.build_floor_effects()
source_fit=json.loads((PRIVATE/'actor_fit.json').read_text());obs={q['frame']:q['observations'] for q in source_fit['keys']}
rows=[]
for frame in (8266,8272,8280,8296,8304,8305,8306,8315):
 receipt=candidate.set_frame(scene,camera,actor,face,fx,frame,keyframe=False)
 projection={n:projected_pixel(scene,camera,p) for n,p in actor['landmarks_world'].items()}
 footranges={};dg=bpy.context.evaluated_depsgraph_get()
 for obj in actor['objects']:
  if not obj.name.startswith('GravityFoot.'):continue
  eo=obj.evaluated_get(dg);mesh=eo.to_mesh();points=[eo.matrix_world@v.co for v in mesh.vertices]
  footranges[obj.name]={'min_z':min(p.z for p in points),'max_z':max(p.z for p in points),'vertices_finite':all(all(math.isfinite(q) for q in p) for p in points)};eo.to_mesh_clear()
 compared=[]
 for o in obs.get(frame,[]):
  pt=projection[o['name']][:2];compared.append(dict(o,actual_build_projected_pixel=pt,actual_build_error_px=math.dist(pt,o['source_estimated_pixel'])))
 rows.append({'frame':frame,'pose':receipt['pose'],'camera':receipt['camera'],'expression':receipt['face'],'effects':receipt['effects'],'projection_observations':compared,'foot_evaluated_z':footranges,'head_projected':projection['head']})
# Same scene, one shuffled revisit is part of this bounded check; no rebuild.
last=candidate.set_frame(scene,camera,actor,face,fx,8266)
revisit=max(math.dist(actor['landmarks_world'][n],p) for n,p in rows[0]['pose']['landmarks_world'].items())
images=[{'name':im.name,'source':im.source} for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
if images:raise AssertionError('Reference/image-backed input found')
source_files=[ROOT/'volumetric'/n for n in ('character.py','hand_cage.py','pants_cage.py','torso_neck.py','neckline_anchor.py','face.py','camera.py','environment.py','materials.py')]
result={'candidate_version':candidate.VERSION,'scope':[8266,8315],'canonical_reference_sha256':candidate.REFERENCE_SHA256,
 'check_kind':'SINGLE_NATIVE_BUILD_ONLY_NO_RENDER','source_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files},
 'private_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [PRIVATE/'chamber_downward.py',PRIVATE/'candidate_config.json']},
 'armature_bones':len(actor['rig'].data.bones),'actor_objects':len(actor['objects']),'external_reference_images':images,'per_frame_actor_topology_rebuilds':0,
 'frame_checks':rows,'shuffled_revisit_landmark_error_m':revisit,'native_expression_component':expression,'native_100G_component':glyph,
 'native_floor_fx':{k:v for k,v in fx.items() if k not in ('objects','sole','waves','dots')},
 'native_room':room['stats'],'native_contact':contact['stats'],'elapsed_seconds':time.perf_counter()-start,
 'structural_status':'PASS' if len(actor['rig'].data.bones)==58 and revisit<1e-8 and not images else 'FAIL',
 'graphics_status':'FAIL_KNOWN_SOURCE_PROJECTION_RESIDUAL_AND_UNRENDERED','motion_status':'NO_ACTUAL_RENDER_REVIEW','audio_status':'NOT_IMPLEMENTED_FOR_PRIVATE_CANDIDATE','AssetReady':False,
 'limitations':['Final knees miss source by >120px in the bounded fixed-length hypothesis.','Mid-shot feet retain source projection residual despite exact world plant; camera/depth gauge requires revision.','Current R07 garment and feet preserved, including unresolved surface/contact limits.','Native room layout, print size/style, face shape, ring amplitudes and occlusion need actual GitHub render.','Build-only validity does not satisfy G1 or graphics/motion acceptance.']}
(PRIVATE/'build_only_receipt.json').write_text(json.dumps(result,indent=2))
print(json.dumps({'structural_status':result['structural_status'],'seconds':result['elapsed_seconds'],'bones':len(actor['rig'].data.bones),'images':images,'AssetReady':False,'final_knee_errors':[o['actual_build_error_px'] for o in rows[-1]['projection_observations'] if 'knee' in o['name']]},indent=2))
