"""R08 private garment cage: one anatomical pattern, no frame/camera input."""
from __future__ import annotations
import math,json
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
VERSION='gravity_private_r08c_reviewed_local_clearance_exception_1'

def ease(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)

def blend(a,b,t):
 d={k:v*(1-t) for k,v in a.items()}
 for k,v in b.items():d[k]=d.get(k,0)+v*t
 return {k:v for k,v in d.items() if v>1e-10}

def spine_weights(t):
 controls=[(0.,'pelvis'),(.30,'spine.lower'),(.67,'spine.upper'),(1.,'chest')]
 for (a,na),(b,nb) in zip(controls,controls[1:]):
  if t<=b:return blend({na:1.},{nb:1.},max(0.,(t-a)/(b-a)))
 return {'chest':1.}

def tube(name,path,radius,material,collection):
 vertices=[];faces=[];n=len(path)
 for i,p in enumerate(path):
  axis=(path[(i+1)%n]-path[(i-1)%n]).normalized();x=Vector((0,0,1));x-=axis*x.dot(axis)
  if x.length<.001:x=Vector((1,0,0))-axis*axis.x
  x.normalize();z=x.cross(axis).normalized()
  for j in range(8):
   a=2*math.pi*j/8;vertices.append(tuple(p+radius*(x*math.cos(a)+z*math.sin(a))))
 for i in range(n):
  for j in range(8):faces.append((i*8+j,i*8+(j+1)%8,((i+1)%n)*8+(j+1)%8,((i+1)%n)*8+j))
 mesh=bpy.data.meshes.new(name+'Mesh');mesh.from_pydata(vertices,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);collection.objects.link(o);mesh.materials.append(material)
 for f in mesh.polygons:f.use_smooth=True
 o['gravity_no_outline']=True;o['gravity_boundary_tube_radius']=radius
 return o

def replace_garment(actor, profile='kinematic'):
 """Install the approved kinematic profile, or explicitly retain R09 research.

 ``cloth_cache`` constructs the preserved neutral research cage for callers
 that deliberately prepare its optional cloth cache. It is not the default.
 """
 if profile=='kinematic':
  from .garment_kinematic import install
  return install(actor)
 if profile!='cloth_cache':raise ValueError('Unknown V1 garment profile '+str(profile))
 return _replace_cloth_research_garment(actor)

def _replace_cloth_research_garment(actor):
 """Replace only R07 shirt/binders in private actor; preserve every bone/pose."""
 rig=actor['rig'];collection=actor['collection'];mats=actor['materials'];old=[o for o in actor['objects'] if o.name=='GravityShirt' or o.name.startswith(('GravityNeckBinding','GravityCuffBinding.'))]
 for o in old:
  actor['objects'].remove(o)
  if o in actor['outline_objects']:actor['outline_objects'].remove(o)
  bpy.data.objects.remove(o,do_unlink=True)
 original=rig.data.pose_position;original_basis={pb.name:pb.matrix_basis.copy() for pb in rig.pose.bones};rig.data.pose_position='POSE'
 from .neutral_pose import set_neutral
 neutral=set_neutral(actor)
 try:
  pelvis=rig.pose.bones['pelvis'].head.copy();chest=rig.pose.bones['chest'].head.copy()
  shoulder={s:rig.pose.bones['clavicle.'+s].tail.copy() for s in ['L','R']}
  right=(shoulder['R']-shoulder['L']).normalized();front=Vector((right.y,-right.x,0)).normalized();up=front.cross(right).normalized()
  hem=pelvis+Vector((0,0,-.10));N=17;R=10;us=[-1+2*i/(N-1) for i in range(N)];rows=[i/(R-1) for i in range(R)]
  vertices=[];faces=[];weights=[];pins=[];regions=[];indices={}
  def add(p,w,pin,region):
   vertices.append(Vector(p));weights.append(w);pins.append(pin);regions.append(region);return len(vertices)-1
  for panel,sign in [('front',1),('back',-1)]:
   grid=[]
   for ri,v in enumerate(rows):
    row=[]
    for ci,u in enumerate(us):
     w=.335+(.425-.335)*ease(v)
     top_height=(-.23+.36*min(1,abs(u)/.625)**2 if sign==1 else .045+.085*abs(u))
     top=chest+right*(.425*u)+up*top_height+front*(sign*(.19*math.sqrt(max(0,1-u*u))+.07*abs(u)**6))
     lower=hem+Vector((.335*u,0,0))+Vector((0,-sign*.225*math.sqrt(max(0,1-u*u)),0))
     p=lower.lerp(top,v)
     # Extra material circumference is smooth, not a per-frame belly patch.
     p+=front*(sign*.035*math.sin(math.pi*v)*(1-u*u))
     sw=spine_weights(v)
     if v>.60:
      lateral=ease((abs(u)-.45)/.55)*ease((v-.60)/.40)
      sw=blend(sw,{'clavicle.'+('L' if u<0 else 'R'):.75,'chest':.25},lateral)
     if ri==R-1:sw={'chest':1.} if abs(u)<=.625 else {'chest':.25,'clavicle.'+('L' if u<0 else 'R'):.75}
     pin=0. if v<.62 else .20*ease((v-.62)/.26)
     if ri==R-2:pin=.75
     if ri==R-1:pin=1.
     if panel=='back' and ci in (0,N-1) and ri<=4:idx=indices['front'][ri][ci]
     else:idx=add(p,sw,pin,0 if panel=='front' else 1)
     row.append(idx)
    grid.append(row)
   indices[panel]=grid
   for r in range(R-1):
    for c in range(N-1):
     q=(grid[r][c],grid[r][c+1],grid[r+1][c+1],grid[r+1][c]);faces.append(q if sign==1 else tuple(reversed(q)))
  bridge={}
  for c,u in enumerate(us):
   if abs(u)<.625:continue
   p=(vertices[indices['front'][-1][c]]+vertices[indices['back'][-1][c]])*.5+up*.012
   bridge[c]=add(p,{'chest':.2,'clavicle.'+('L' if u<0 else 'R'):.8},1.,2)
  for c in [*range(0,3),*range(13,16)]:
   faces.extend([(indices['front'][-1][c],indices['front'][-1][c+1],bridge[c+1],bridge[c]),(bridge[c],bridge[c+1],indices['back'][-1][c+1],indices['back'][-1][c])])
  cuffs={};ports={};original_positions=[p.copy() for p in vertices]
  for s,c in [('L',0),('R',16)]:
   loop=[indices['front'][r][c] for r in range(4,R)]+[bridge[c]]+[indices['back'][r][c] for r in reversed(range(5,R))]
   axis=(rig.pose.bones['upper_arm.'+s].tail-shoulder[s]).normalized()
   inside=chest-shoulder[s]-up*.18;inside-=axis*inside.dot(axis);inside.normalize()
   f=axis.cross(inside).normalized()
   if f.dot(front)<0:f=-f
   # The sleeve seam belongs to the emerging deltoid, not the joint
   # centre inside the torso. Keep the original cuff station/hem.
   seam_station=.18*rig.data.bones['upper_arm.'+s].length
   cuff_station=.160
   if seam_station>=cuff_station-.02:raise ValueError('Insufficient short sleeve span')
   center=shoulder[s]+axis*seam_station
   for j,i in enumerate(loop):
    a=2*math.pi*j/len(loop);vertices[i]=center+inside*(.15*math.cos(a))+f*(.153*math.sin(a));weights[i]={'chest':.15,'clavicle.'+s:.65,'upper_arm.'+s:.20};pins[i]=.95
   # Keep adjacent wall-strip material coordinates. The earlier .35 lift
   # toward the port cut a diagonal through the chest surface and produced
   # the 47 mm torso intrusion. The sewn shared quad junction itself spans
   # wall to sleeve, without translating the wall into the upper chest.
   old=loop
   for step in [1,2,3]:
    t=step/3;distance=seam_station+(cuff_station-seam_station)*t
    ring=[]
    for j in range(len(loop)):
     a=2*math.pi*j/len(loop);p=shoulder[s]+axis*distance+inside*((.15-.014*t)*math.cos(a))+f*((.153-.014*t)*math.sin(a))
     ring.append(add(p,blend({'chest':.15,'clavicle.'+s:.65,'upper_arm.'+s:.2},{'upper_arm.'+s:1},ease(t)),.95,3 if s=='L' else 4))
    for j in range(len(loop)):faces.append((old[j],old[(j+1)%len(loop)],ring[(j+1)%len(loop)],ring[j]))
    old=ring
   cuffs[s]=old;ports[s]={'root':loop,'cuff':old,'regular_steps_degrees':360/len(loop),'side':s,'seam_station':seam_station,'cuff_station':cuff_station,'wall_lift_removed':True}
  # Local clearance only after true volume-intersection qualification.
  # The pants render surface has openings: add temporary caps to its outer
  # diagnostic surface, without modifying the R07 object or using its hull.
  trees=[]
  for name in ['GravityTorsoNeck','GravityConnectedPants','GravityArmHand.L','GravityArmHand.R']:
   o=bpy.data.objects[name];disabled=[]
   for mod in o.modifiers:
    if mod.type=='SOLIDIFY':disabled.append((mod,mod.show_viewport));mod.show_viewport=False
   bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();vs=[v.co.copy() for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons]
   edges={}
   for face in fs:
    for x,y in zip(face,face[1:]+face[:1]):key=tuple(sorted((x,y)));edges[key]=edges.get(key,0)+1
   links={}
   for (x,y),count in edges.items():
    if count==1:links.setdefault(x,[]).append(y);links.setdefault(y,[]).append(x)
   seen=set();caps=0
   for first in links:
    if first in seen:continue
    loop=[first];seen.add(first);prev=None;cur=first
    while True:
     choices=[x for x in links[cur] if x!=prev]
     nxt=next((x for x in choices if x not in seen),first)
     if nxt==first:break
     loop.append(nxt);seen.add(nxt);prev,cur=cur,nxt
    if len(loop)>2:fs.append(tuple(reversed(loop)));caps+=1
   trees.append((name,BVHTree.FromPolygons(vs,fs),caps));ev.to_mesh_clear()
   for mod,enabled in disabled:mod.show_viewport=enabled
  bpy.context.view_layer.update()
  def inside(tree,point):
   votes=0
   for direction in [Vector((.927,.233,.294)),Vector((-.317,.911,.263)),Vector((.243,-.357,.902))]:
    direction.normalize();cursor=point.copy();crossings=0
    for _ in range(80):
     hit=tree.ray_cast(cursor,direction,10.)
     if hit[0] is None:break
     crossings+=1;cursor=hit[0]+direction*.00002
    votes+=crossings%2
   return votes>=2,votes
  events=[];failures=[];canonical_original=[v.copy() for v in vertices]
  for i,p in enumerate(vertices):
   current=p.copy()
   for name,tree,caps in trees:
    q,n,index,distance=tree.find_nearest(current)
    if q is None:continue
    signed=(current-q).dot(n)
    if signed>=0:continue
    is_inside,votes=inside(tree,current)
    if not is_inside:continue
    shift=distance+.012
    record={'vertex':i,'region':regions[i],'collider':name,'nearest_m':distance,'signed_gap_m':signed,'inside_votes':votes,'temporary_caps':caps,'original':list(current),'proposed_local_shift_m':shift}
    if shift>.045:
     failures.append(record);continue
    corrected=q+n*.012;record['applied_shift_m']=(corrected-current).length;events.append(record);current=corrected
   if (current-p).length>.045:failures.append({'vertex':i,'region':regions[i],'reason':'cumulative_clearance_exceeds45mm','proposed_local_shift_m':(current-p).length})
   vertices[i]=current
  # Exact inverse LBS maps neutral garment coordinates to the unchanged bind.
  canonical_vertices=[v.copy() for v in vertices];determinants=[];inverse_error=0.
  for i,wm in enumerate(weights):
   matrix=Matrix([[0.,0.,0.,0.] for _ in range(4)])
   for name,weight in wm.items():matrix+=neutral['skin_matrices'][name]*weight
   det=matrix.to_3x3().determinant();determinants.append(det)
   if abs(det)<.08:raise ValueError('Ill-conditioned neutral inverse bind')
   vertices[i]=matrix.inverted()@canonical_vertices[i]
   inverse_error=max(inverse_error,(matrix@vertices[i]-canonical_vertices[i]).length)
  clearance={'status':'REVIEWED_LOCAL_CLEARANCE_EXCEPTION_NOT_VISUAL_PASS' if not failures else 'FAIL_REVIEWED_45MM_LOCAL_CLEARANCE_NO_BAKE','max_allowed_local_shift_m':.045,'original_research_guard_m':.035,'cumulative_limit_m':.045,'review_reason':'Root explicitly reviewed true torso-inside27.15/24.37mm plus unchanged12mm clearance.45mm is a bounded research exception; the original35mm failure is preserved and this is not a source-quality pass.','max_applied_shift_m':max((x['applied_shift_m'] for x in events),default=0.),'moved_vertices':len(set(x['vertex'] for x in events)),'applied_events':events,'rejected_deep_intersections':failures,'frontmost_ray_projection':False,'material_envelope_expansion':False,'neutral_inverse_reprojection_max_m':inverse_error,'minimum_inverse_skin_determinant':min(determinants)}
  mesh=bpy.data.meshes.new('GravityGarmentR08Mesh');mesh.from_pydata([tuple(p) for p in vertices],[],faces);mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(mesh);bm.free();mesh.update()
  shirt=bpy.data.objects.new('GravityShirt',mesh);collection.objects.link(shirt);shirt.parent=rig;shirt.matrix_parent_inverse=Matrix.Identity(4);mesh.materials.append(mats['shirt'])
  for p in mesh.polygons:p.use_smooth=True
  groups={}
  for i,wm in enumerate(weights):
   for n,w in wm.items():
    if n not in groups:groups[n]=shirt.vertex_groups.new(name=n)
    groups[n].add([i],w,'REPLACE')
  pg=shirt.vertex_groups.new(name='GravityGarmentPins')
  for i,pin in enumerate(pins):
   if pin>0:pg.add([i],pin,'REPLACE')
  region=mesh.attributes.new('gravity_garment_region','INT','POINT')
  for v,k in zip(region.data,regions):v.value=k
  arm=shirt.modifiers.new('GravityArmature','ARMATURE');arm.object=rig;arm.use_deform_preserve_volume=False
  sub=shirt.modifiers.new('Garment surface smoothing','SUBSURF');sub.levels=1;sub.render_levels=1
  solid=shirt.modifiers.new('GarmentThickness','SOLIDIFY');solid.thickness=.008;solid.offset=0;solid.use_even_offset=False
  neck=indices['front'][-1][3:14]+[bridge[13]]+list(reversed(indices['back'][-1][3:14]))+[bridge[3]]
  boundaries={'GravityNeckBinding':neck,**{'GravityCuffBinding.'+s:ids for s,ids in cuffs.items()}}
  binders=[]
  for name,ids in boundaries.items():
   b=tube(name,[vertices[i] for i in ids],.007 if 'Neck' in name else .0055,mats['ink'],collection);b.parent=rig;b.matrix_parent_inverse=Matrix.Identity(4);b['gravity_boundary_indices']=json.dumps(ids);binders.append(b)
  shirt['gravity_outline_thickness_hint']=.018;shirt['gravity_garment_version']=VERSION;shirt['gravity_boundary_indices']=json.dumps(boundaries);shirt['gravity_no_camera_inputs']=True
  actor['objects']+=[shirt,*binders];actor['outline_objects'].append(shirt);actor['mesh_topology']={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in actor['objects']}
  state={'shirt':shirt,'binders':binders,'boundaries':boundaries,'rig':rig,'actor':actor,'pins':pins,'base_vertices':vertices,'ports':ports,'neutral_pose':neutral['pose'],'neutral_clearance':clearance,'canonical_vertices':canonical_vertices}
  receipt={'version':VERSION,'vertices':len(vertices),'faces':len(faces),'bone_count':len(rig.data.bones),'hem_z_unchanged':float(hem.z),'old_hem_z':float(pelvis.z-.10),'port_steps_degrees':{s:p['regular_steps_degrees'] for s,p in ports.items()},'new_bones':0,'camera_inputs':False,'per_frame_geometry_rebuilds':0,'neutral_clearance':clearance,'neutral_pose_definition':neutral['definition'],'pin_group':'GravityGarmentPins','upper_pins':sum(x>=.9 for x in pins),'free_vertices':sum(x==0 for x in pins),'status':'REVIEWED_LOCAL_CLEARANCE_EXCEPTION_NOT_VISUAL_PASS','limits':['Canonical pattern and hidden fullness remain inferred; no source silhouette approval.','Native cloth bake and contact QA required.','Source garment back pattern remains inferred.']}
  state['receipt']=receipt;actor['garment_state']=state;actor['surface_receipts']['garment_r08']=receipt
  return state
 finally:
  for pb in rig.pose.bones:pb.matrix_basis=original_basis[pb.name]
  rig.data.pose_position=original;bpy.context.view_layer.update()
