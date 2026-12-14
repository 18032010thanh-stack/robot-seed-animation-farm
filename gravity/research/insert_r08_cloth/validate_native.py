import sys,json,hashlib,time,importlib.util,argparse
from pathlib import Path
from collections import Counter
import bpy
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
ap=argparse.ArgumentParser();ap.add_argument('--baseline',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);OUT=args.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
start=time.monotonic()
def geometry(scene):
 out=Counter()
 for o in scene.objects:
  if o.type!='MESH':continue
  m=o.matrix_world
  points=[tuple(round(float(v),7) for v in (m@p.co)[:2]) for p in o.data.vertices]
  poly=[tuple(p.vertices) for p in o.data.polygons]
  out[hashlib.sha256(json.dumps([points,poly],separators=(',',':')).encode()).hexdigest()]+=1
 return out
bpy.ops.wm.open_mainfile(filepath=str(args.baseline.resolve()),use_scripts=False)
baseline=geometry(bpy.context.scene);baseline_camera=list(sum([list(row) for row in bpy.context.scene.camera.matrix_world],[]))
spec=importlib.util.spec_from_file_location('r08_art',ROOT/'research/insert_r08_cloth/art.py');art=importlib.util.module_from_spec(spec);spec.loader.exec_module(art);sys.modules['closeup_native']=art
import build_closeup as driver
cfg=json.loads((ROOT/'render_config.json').read_text());rows=[]
for frame in (8118,8126,8130,8137,8143):
 scene,receipt=driver.build(frame,cfg)
 assert not any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)
 target=[o for o in scene.objects if o.get('gravity_component')]
 row={'frame':frame,'mesh_objects':sum(o.type=='MESH' for o in scene.objects),'target_components':dict(Counter(o.get('gravity_component') for o in target)),'image_inputs':0,'render_calls':0}
 assert row['target_components']=={'insert_lower_shirt_shadow':1,'insert_diagonal_shirt_fold':1,'insert_shirt_mark_100G':4},row
 if frame==8137:
  current=geometry(scene);same=sum((current&baseline).values());row['preserved_xy_geometry']={'baseline_meshes':sum(baseline.values()),'candidate_meshes':sum(current.values()),'unchanged_meshes':same,'expected_changed_old_meshes':2,'expected_new_meshes':4,'depth_difference':'Following painter layers shift by four layer increments; projection is orthographic and ordering retained.'}
  assert sum(baseline.values())-same==2,row
  assert sum(current.values())-same==6,row
  assert list(sum([list(v) for v in scene.camera.matrix_world],[]))==baseline_camera
  path=OUT/'INSERT_R08_F008137_BUILD_ONLY.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
  saved=geometry(scene);bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False);assert saved==geometry(bpy.context.scene)
  row['save_reopen_geometry_equal']=True;row['saved_scene_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 rows.append(row)
report={'source_sha256':json.loads((ROOT/'research/insert_r08_cloth/source_closure.json').read_text())['source_sha256'],'status':'BUILD_ONLY_UNAPPROVED','frames':rows,'seconds':time.monotonic()-start,'local_render_calls':0,'G1':False,'G2':False,'G3':False,'limits':'Five independently built states; saved scene is single8137, not animated sequence. No picture equality or visual approval is inferred.'}
(OUT/'native_build_receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
