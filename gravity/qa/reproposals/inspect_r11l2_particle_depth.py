"""Read-only native L/L2 saved-scene validation; no render or scene save.
Reuses the independent clipping/material readers from the L diagnosis.
"""
from pathlib import Path
import ast,json,hashlib,math
import bpy
R=Path(__file__).resolve().parents[2]
OUT=R/'outputs/compare-r11l2-fx';OUT.mkdir(parents=True,exist_ok=True)
helper=R/'qa/reproposals/inspect_r11l_plume_overlap.py'
tree=ast.parse(helper.read_text())
tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'num','material','cross','intersection'}]
exec(compile(tree,str(helper),'exec'),globals())
sha=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
file_sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
FILES={
 'L':R/'outputs/source-snapshots/wide-r11l-fx/outputs/native-bfbfc44046f0c1d8/F008093.blend',
 'L2':R/'outputs/source-snapshots/wide-r11l2-fx/outputs/native-db4e57bc1e6837bc/F008093.blend'}
report={'status':'SAVED_SCENE_DEPTH_VALIDATION_NOT_VISUAL_PASS','frame':8093,
 'independent_overlap_method':'Positive-area Sutherland-Hodgman triangle clipping from the prior diagnosis; emitter uses a separate SAT planner.',
 'helper':str(helper.relative_to(R)),'helper_sha256':file_sha(helper),'scenes':{}}
for tag,path in FILES.items():
 bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene
 batches=[];islands={};overlaps=[];same_depth=[]
 for obj in scene.objects:
  raw=obj.get('particle_parent_fragment_ids')
  if not raw:continue
  ids=raw.split(',');mesh=obj.data;uv=mesh.uv_layers.active
  assert len(mesh.polygons)==len(ids)*6
  matgraph=material(mesh.materials[0]);mh=sha(matgraph)
  data=[]
  for j,ident in enumerate(ids):
   faces=list(mesh.polygons)[j*6:(j+1)*6];pieces=[];zs=[]
   for face in faces:
    points=[obj.matrix_world@mesh.vertices[v].co for v in face.vertices]
    pieces.append({'xy_pixels':[(v.x*2.,-v.y*2.) for v in points],'uv':[list(uv.data[i].uv) for i in face.loop_indices]})
    zs.extend(v.z for v in points)
   assert max(zs)-min(zs)<1e-7,(tag,ident,'island not planar')
   bounds=(min(x for p in pieces for x,y in p['xy_pixels']),min(y for p in pieces for x,y in p['xy_pixels']),
           max(x for p in pieces for x,y in p['xy_pixels']),max(y for p in pieces for x,y in p['xy_pixels']))
   d={'identity':ident,'object':obj.name,'canvas_order':obj.get('canvas_order'),'z':zs[0],'bbox_original_pixels':bounds,
      'XY_topology_UV_sha256':sha(pieces),'material_graph_sha256':mh,'pieces':pieces}
   islands[ident]=d;data.append(d)
  for j,a in enumerate(data):
   ab=a['bbox_original_pixels']
   for b in data[j+1:]:
    bb=b['bbox_original_pixels']
    if ab[2]<=bb[0] or bb[2]<=ab[0] or ab[3]<=bb[1] or bb[3]<=ab[1]:continue
    area=sum(intersection(ta['xy_pixels'],tb['xy_pixels']) for ta in a['pieces'] for tb in b['pieces'])
    if area<=1e-6:continue
    row={'object':obj.name,'identities':[a['identity'],b['identity']],'overlap_area_pixels2':area,
         'Z_world':[a['z'],b['z']],'depth_separation_world':abs(a['z']-b['z'])}
    overlaps.append(row)
    if abs(a['z']-b['z'])<1e-7:same_depth.append(row)
    if tag=='L2':
     aa=tuple(map(int,a['identity'].split(':')));bi=tuple(map(int,b['identity'].split(':')))
     assert (a['z']<b['z'])==(aa<bi),('stable ID depth order violated',row)
  layers=obj.get('particle_depth_ID_layers','')
  batch={'name':obj.name,'canvas_order':obj.get('canvas_order'),'base_z':obj.location.z,'max_world_z':max(v['z'] for v in data),
   'island_ids':ids,'vertices':len(mesh.vertices),'polygons':len(mesh.polygons),'material_graph_sha256':mh,
   'depth_step':obj.get('particle_depth_step'),'max_layer':obj.get('particle_depth_max_layer'),
   'recorded_pairs':obj.get('particle_depth_overlap_pair_count'),'ID_layers':layers}
  if tag=='L2':assert batch['max_world_z']<obj.location.z+.003-1e-7
  batches.append(batch)
 report['scenes'][tag]={'blend':str(path.relative_to(R)),'blend_sha256':file_sha(path),'particle_batches':batches,
  'islands':islands,'positive_area_overlap_pairs':overlaps,'same_depth_overlap_pairs':same_depth,
  'mesh_objects':sum(o.type=='MESH' for o in scene.objects),'triangles':sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH')}
L,L2=report['scenes']['L'],report['scenes']['L2'];assert set(L['islands'])==set(L2['islands'])
for ident,a in L['islands'].items():
 b=L2['islands'][ident]
 assert a['XY_topology_UV_sha256']==b['XY_topology_UV_sha256'],ident
 assert a['material_graph_sha256']==b['material_graph_sha256'],ident
 assert a['object']==b['object'] and a['canvas_order']==b['canvas_order'],ident
assert len(L['particle_batches'])==len(L2['particle_batches'])
assert not L2['same_depth_overlap_pairs']
assert L['mesh_objects']==L2['mesh_objects'] and L['triangles']==L2['triangles']
report['validation']={'same_particle_identity_count':len(L['islands']),
 'same_material_batch_count':len(L['particle_batches']),'all_XY_topology_UV_material_equal_L':True,
 'all_object_names_and_canvas_base_order_equal_L':True,'mesh_and_triangle_count_equal_L':True,
 'old_same_depth_overlap_pairs':len(L['same_depth_overlap_pairs']),
 'L2_same_depth_overlap_pairs':0,
 'all_overlaps_have_stable_ID_depth_order':True,
 'minimum_actual_depth_separation_world':min(v['depth_separation_world'] for v in L2['positive_area_overlap_pairs']),
 'maximum_actual_depth_separation_world':max(v['depth_separation_world'] for v in L2['positive_area_overlap_pairs']),
 'all_depth_offsets_remain_below_next_canvas_layer':True,
 'limits':'This validates actual8093 saved geometry only; visual alpha compositing and full sequence remain separate gates.'}
p=OUT/'SAVED_DEPTH_VALIDATION_F008093.json';p.write_text(json.dumps(report,indent=2)+'\n')
print('VALIDATION '+json.dumps({'path':str(p.relative_to(R)),'sha256':file_sha(p),**report['validation']}))
