import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path('/workspace/scratch/21938aeb3c20/private_qa');OUT=ROOT/'r09_garment_actual';FRAMES=[7954,7969,7994,8058,8064,8087,8117]
def setf(f):bpy.context.scene.frame_set(f);bpy.context.view_layer.update()
def points(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();v=[p.co.copy() for p in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];reg=[p.value for p in me.attributes['gravity_garment_region'].data] if me.attributes.get('gravity_garment_region') else [];ev.to_mesh_clear();return v,fs,reg
def tree(o):
 v,fs,_=points(o);return BVHTree.FromPolygons([o.matrix_world@p for p in v],fs)
def inside(t,p):
 votes=0
 for d in [Vector((.927,.233,.294)),Vector((-.317,.911,.263)),Vector((.243,-.357,.902))]:
  d.normalize();cur=p.copy();count=0
  for _ in range(80):
   q,n,fi,dist=t.ray_cast(cur,d,10)
   if q is None:break
   count+=1;cur=q+d*.00002
  votes+=count%2
 return votes>=2
def intrusions(bt,vs,ids,matrix):
 a=[]
 for i in ids:
  p=matrix@vs[i];q,n,fi,d=bt.find_nearest(p)
  if q is not None and (p-q).dot(n)<0 and inside(bt,p):a.append({'vertex':i,'depth_m':d})
 return {'count':len(a),'tested':len(ids),'max_depth_m':max((p['depth_m'] for p in a),default=0),'worst':sorted(a,key=lambda p:p['depth_m'],reverse=True)[:3]}
data={};canonical={};details={}
for shot,fs in [('cup',FRAMES[:3]),('rise',FRAMES[3:])]:
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/'r09_cloud_garment_cache'/shot/(shot+'_cached_absolute.blend')))
 for f in fs:
  setf(f);o=bpy.data.objects['GravityShirt'];data[f]={'cloth_raw':[p.co.copy() for p in o.data.shape_keys.key_blocks['SOURCE_F%06d'%f].data],'cloth_eval':points(o)[0]}
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/'r09_cloud_garment_cache'/shot/(shot+'_native_prebake.blend')))
 o=bpy.data.objects['GravityShirt'];cloth=next(m for m in o.modifiers if m.type=='CLOTH');settings=cloth.settings;details[shot]={'pin_stiffness':settings.pin_stiffness,'pin_group':settings.vertex_group_mass,'dynamic_mesh':settings.use_dynamic_mesh,'mass':settings.mass,'gravity':list(bpy.context.scene.gravity)};cloth.show_viewport=False
 pg=o.vertex_groups.get('GravityGarmentPins');pins=[next((g.weight for g in v.groups if g.group==pg.index),0.) for v in o.data.vertices];regions=[p.value for p in o.data.attributes['gravity_garment_region'].data];boundaries=json.loads(o['gravity_boundary_indices']);faces=[tuple(p.vertices) for p in o.data.polygons];edges=[tuple(e.vertices) for e in o.data.edges]
 ports={}
 for side,region in [('L',3),('R',4)]:
  port=set()
  for face in faces:
   if any(regions[j]==region for j in face) and any(regions[j]!=region for j in face):port.update(j for j in face if regions[j]!=region)
  ports[side]=sorted(port)
 for m in o.modifiers:
  if m.type in ['SUBSURF','SOLIDIFY']:m.show_viewport=False
 setf(bpy.context.scene.frame_start);c=points(o)[0];canonical[shot]={'max_edge_m':max((c[a]-c[b]).length for a,b in edges),'longest':[{'vertices':[a,b],'length_m':(c[a]-c[b]).length} for a,b in sorted(edges,key=lambda e:(c[e[0]]-c[e[1]]).length,reverse=True)[:6]]}
 for f in fs:
  setf(f)
  for m in o.modifiers:
   if m.type in ['SUBSURF','SOLIDIFY']:m.show_viewport=False
  bpy.context.view_layer.update();kin=points(o)[0]
  for m in o.modifiers:
   if m.type in ['SUBSURF','SOLIDIFY']:m.show_viewport=True
  bpy.context.view_layer.update();ke,kfaces,kr=points(o);d=data[f];d['kinematic_raw']=kin;d['kinematic_eval']=ke;d['boundary']=boundaries;d['ports']=ports;d['kin_matrix']=o.matrix_world.copy()
  diff=[(a-b).length for a,b in zip(kin,d['cloth_raw'])]
  d['pin_displacement']={label:{'vertices':len(ids),'max_m':max((diff[j] for j in ids),default=0),'mean_m':sum(diff[j] for j in ids)/max(1,len(ids)),'worst':[{'vertex':j,'pin':pins[j],'region':regions[j],'distance_m':diff[j]} for j in sorted(ids,key=diff.__getitem__,reverse=True)[:5]]} for label,ids in [('hard_1',[i for i,p in enumerate(pins) if p>=.99999]),('soft_095',[i for i,p in enumerate(pins) if .949<p<.951]),('soft_075',[i for i,p in enumerate(pins) if .749<p<.751]),('free_0',[i for i,p in enumerate(pins) if p==0])]}
  d['clearance']={}
  for side,reg in [('L',3),('R',4)]:
   bt=tree(bpy.data.objects['GravityArmHand.'+side]);rawids=sorted(set([i for i,r in enumerate(regions) if r==reg]+ports[side]));eids=[i for i,r in enumerate(kr) if r==reg]
   d['clearance'][side]={'kinematic_raw_port_sleeve':intrusions(bt,kin,rawids,o.matrix_world),'cloth_raw_port_sleeve':intrusions(bt,d['cloth_raw'],rawids,o.matrix_world),'kinematic_evaluated_sleeve':intrusions(bt,ke,eids,o.matrix_world),'cloth_evaluated_sleeve':intrusions(bt,d['cloth_eval'],eids,o.matrix_world)}
  bt=tree(bpy.data.objects['GravityTorsoNeck']);ids=boundaries['GravityNeckBinding'];d['clearance']['neck_raw_boundary']={'kinematic':intrusions(bt,kin,ids,o.matrix_world),'cloth':intrusions(bt,d['cloth_raw'],ids,o.matrix_world)}
  d['edge_shape']={'max_kinematic_m':max((kin[a]-kin[b]).length for a,b in edges),'max_cloth_m':max((d['cloth_raw'][a]-d['cloth_raw'][b]).length for a,b in edges)}
  print('PIN_DIAG',f,flush=True)
result={'status':'READ_ONLY_MECHANISM_DIAGNOSIS','cloth_settings':details,'canonical_first_frame_edges':canonical,'frames':[]}
for n,f in enumerate(FRAMES,1):
 path=next((ROOT/('volume_r09_b%03d'%n)).glob('outputs/volume-*/*animated.blend'));bpy.ops.wm.open_mainfile(filepath=str(path));setf(f);scene=bpy.context.scene;d=data[f];o=bpy.data.objects['GravityShirt'];projection={}
 for name,ids in d['boundary'].items():
  projection[name]={}
  for stage,vertices in [('kinematic',d['kinematic_raw']),('cloth',d['cloth_raw'])]:
   px=[]
   for j in ids:
    p=world_to_camera_view(scene,scene.camera,o.matrix_world@vertices[j]);px.append([p.x*1920,(1-p.y)*1080])
   projection[name][stage]={'points':px,'bbox':[min(p[0] for p in px),min(p[1] for p in px),max(p[0] for p in px),max(p[1] for p in px)]}
 result['frames'].append({'frame':f,'pin_displacement':d['pin_displacement'],'clearance':d['clearance'],'boundary_projection':projection,'edge_shape':d['edge_shape']})
(OUT/'pin_and_pattern_mechanism.json').write_text(json.dumps(result,indent=2));print('PIN_DIAG_SAVED')
