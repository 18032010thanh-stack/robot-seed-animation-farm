import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path('/workspace/scratch/21938aeb3c20/private_qa')
OUT=ROOT/'r09_garment_actual';OUT.mkdir(exist_ok=True)
FRAMES=[7954,7969,7994,8058,8064,8087,8117]
NAMES=['GravityShirt','GravityNeckBinding','GravityCuffBinding.L','GravityCuffBinding.R']
PIXELS={7954:[(636,1048),(653,1010),(1006,890),(1032,951)],7969:[(1036,1040),(1053,1038),(1067,1028),(686,1020),(1315,964)],7994:[(664,785),(1185,750),(812,868),(933,1038)],8058:[(913,607),(889,590),(920,482),(1006,541),(900,634)],8064:[(913,612),(920,485),(1004,551)],8087:[(925,644),(928,519),(987,585)],8117:[(944,648),(936,546),(1008,601)]}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def points(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
 a=[v.co.copy() for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];ev.to_mesh_clear();return a,fs
def maximum(a,b):return max(((x-y).length for x,y in zip(a,b)),default=0) if len(a)==len(b) else None
def setf(f):bpy.context.scene.frame_set(f);bpy.context.view_layer.update()
def raw(o,f):return [v.co.copy() for v in o.data.shape_keys.key_blocks['SOURCE_F%06d'%f].data]
def mat(m):return [[float(x) for x in row] for row in m]
def tree(o):
 a,fs=points(o);return BVHTree.FromPolygons([o.matrix_world@p for p in a],fs),a,fs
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
def pin(o,i):
 group=o.vertex_groups.get('GravityGarmentPins')
 if not group:return 0
 return next((g.weight for g in o.data.vertices[i].groups if g.group==group.index),0)
cache={};kinematic={}
for shot,fs in [('cup',FRAMES[:3]),('rise',FRAMES[3:])]:
 path=ROOT/'r09_cloud_garment_cache'/shot/(shot+'_cached_absolute.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path))
 for f in fs:
  setf(f);cache[f]={}
  for n in NAMES:
   o=bpy.data.objects[n];a,faces=points(o)
   cache[f][n]={'raw':raw(o,f),'eval':a,'matrix':o.matrix_world.copy(),'key_time':o.data.shape_keys.eval_time}
  cache[f]['path']=str(path);cache[f]['sha']=sha(path)
 # Original full-shot pose is already keyed, so disable cloth without baking.
 path=ROOT/'r09_cloud_garment_cache'/shot/(shot+'_native_prebake.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path))
 o=bpy.data.objects['GravityShirt']
 for m in o.modifiers:
  if m.type in ['CLOTH','SUBSURF','SOLIDIFY']:m.show_viewport=False
 for f in fs:
  setf(f);kinematic[f]=points(o)[0]
result={'status':'ACTUAL_RENDER_NATIVE_DIAGNOSIS_NOT_NEW_RENDER','frames':[]}
for i,f in enumerate(FRAMES,1):
 paths=list((ROOT/('volume_r09_b%03d'%i)).glob('outputs/volume-*/*animated.blend'));assert len(paths)==1,paths
 path=paths[0];bpy.ops.wm.open_mainfile(filepath=str(path));setf(f);scene=bpy.context.scene
 record={'frame':f,'native_path':str(path),'native_sha256':sha(path),'cache_path':cache[f]['path'],'cache_sha256':cache[f]['sha'],'objects':{}}
 for n in NAMES:
  o=bpy.data.objects[n];a,faces=points(o);c=cache[f][n]
  record['objects'][n]={'raw_key_max_delta_m':maximum(raw(o,f),c['raw']),'evaluated_local_max_delta_m':maximum(a,c['eval']),'world_matrix_max_delta':max(abs(o.matrix_world[r][s]-c['matrix'][r][s]) for r in range(4) for s in range(4)),'cache_eval_time':c['key_time'],'native_eval_time':o.data.shape_keys.eval_time,'vertex_count':len(a),'modifiers':[{'type':m.type,'name':m.name,'viewport':m.show_viewport,'render':m.show_render,**({'thickness':m.thickness,'even_offset':m.use_even_offset} if m.type=='SOLIDIFY' else {})} for m in o.modifiers],'materials':[m.name for m in o.data.materials],'parent':o.parent.name if o.parent else None}
 shirt=bpy.data.objects['GravityShirt'];arr=raw(shirt,f);base=kinematic[f];regions=[x.value for x in shirt.data.attributes['gravity_garment_region'].data]
 dis=[(arr[j]-base[j]).length for j in range(len(arr))]
 record['cloth_vs_pinned_kinematic']={'max_all_m':max(dis),'by_region':{str(k):{'count':regions.count(k),'max_m':max(dis[j] for j in range(len(dis)) if regions[j]==k),'mean_m':sum(dis[j] for j in range(len(dis)) if regions[j]==k)/regions.count(k)} for k in sorted(set(regions))},'top':[{'vertex':j,'region':regions[j],'pin':pin(shirt,j),'delta_m':dis[j]} for j in sorted(range(len(dis)),key=dis.__getitem__,reverse=True)[:8]]}
 # Distinguish pinned sleeve / post-subdivision geometry from broad shirt contact proxies.
 record['sleeve_contact']={}
 ea,efs=points(shirt)
 eva=shirt.evaluated_get(bpy.context.evaluated_depsgraph_get());eme=eva.to_mesh()
 ereg=[v.value for v in eme.attributes['gravity_garment_region'].data] if eme.attributes.get('gravity_garment_region') else []
 eva.to_mesh_clear()
 for side,reg in [('L',3),('R',4)]:
  arm=bpy.data.objects['GravityArmHand.'+side];bt,_,_=tree(arm)
  stages={}
  for label,ids,positions in [('raw_cloth',[j for j,k in enumerate(regions) if k==reg],arr),('post_subsurf_solidify',[j for j,k in enumerate(ereg) if k==reg],ea)]:
   intr=[]
   for j in ids:
    p=shirt.matrix_world@positions[j];q,n,fi,d=bt.find_nearest(p)
    if q is not None and (p-q).dot(n)<0 and inside(bt,p):intr.append({'vertex':j,'depth_m':d,'point_world':list(p)})
   stages[label]={'sample_vertices':len(ids),'inside_count':len(intr),'max_depth_m':max((x['depth_m'] for x in intr),default=0),'worst':sorted(intr,key=lambda x:x['depth_m'],reverse=True)[:3]}
  ids=json.loads(shirt['gravity_boundary_indices'])['GravityCuffBinding.'+side];center=sum((arr[j] for j in ids),Vector())/len(ids)
  rig=shirt.parent;bone=rig.pose.bones['upper_arm.'+side];axis=(bone.tail-bone.head).normalized();v=center-bone.head
  stages['cuff_center']={'actor_local':list(center),'upperarm_fraction':v.dot(axis)/bone.length,'distance_to_upperarm_axis_m':(v-axis*v.dot(axis)).length,'mean_radius_m':sum((arr[j]-center).length for j in ids)/len(ids),'cloth_vs_kinematic_center_delta_m':(center-sum((base[j] for j in ids),Vector())/len(ids)).length}
  record['sleeve_contact'][side]=stages
 # Long cloth edges and narrow faces are geometric, independent of material.
 edges=[(e.index,(arr[e.vertices[0]]-arr[e.vertices[1]]).length,tuple(e.vertices)) for e in shirt.data.edges]
 record['longest_raw_edges']=[{'edge':j,'length_m':length,'vertices':ids,'regions':[regions[k] for k in ids],'pins':[pin(shirt,k) for k in ids]} for j,length,ids in sorted(edges,key=lambda x:x[1],reverse=True)[:8]]
 cam=scene.camera;vf=cam.data.view_frame(scene=scene);left=min(v.x for v in vf);right=max(v.x for v in vf);bottom=min(v.y for v in vf);top=max(v.y for v in vf);z=vf[0].z;origin=cam.matrix_world.translation
 trees={}
 for o in scene.objects:
  if o.type=='MESH' and o.name.startswith(('GravityShirt','GravityNeckBinding','GravityCuffBinding','GravityArmHand','GravityTorsoNeck','GravityConnectedPants')) and not o.hide_render:
   bt,a,faces=tree(o);trees[o.name]=(bt,o)
 rays=[]
 for px,py in PIXELS[f]:
  d=(cam.matrix_world.to_3x3()@Vector((left+(right-left)*px/1920,bottom+(top-bottom)*(1-py/1080),z))).normalized();hits=[]
  for name,(bt,o) in trees.items():
   cursor=origin.copy()
   for _ in range(8):
    q,n,fi,dd=bt.ray_cast(cursor,d,50)
    if q is None:break
    distance=(q-origin).length;nd=n.dot(d);outline=bool(o.get('gravity_outline_source'))
    hits.append({'object':name,'distance_m':distance,'face':fi,'normal_dot_ray':nd,'outline':outline,'transparent_front_hull':outline and nd<0,'materials':[m.name for m in o.data.materials]})
    cursor=q+d*.00001
  hits.sort(key=lambda h:h['distance_m'])
  rays.append({'pixel':[px,py],'hits':hits[:14]})
 record['actor_rays']=rays
 result['frames'].append(record)
 print('R09_DIAGNOSED',f,flush=True)
(OUT/'native_geometry_diagnosis.json').write_text(json.dumps(result,indent=2))
print('R09_NATIVE_DIAGNOSIS_SAVED',flush=True)

