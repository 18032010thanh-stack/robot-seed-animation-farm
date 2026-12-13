"""Read-only cause audit of the private rest-envelope outlier; no new bake."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path('/workspace/scratch/21938aeb3c20/private_qa/r08_garment_candidate')
bpy.ops.wm.open_mainfile(filepath=str(P/'rise/rise_native_prebake.blend'));rig=bpy.data.objects['GravityV1Rig'];rig.data.pose_position='REST';bpy.context.view_layer.update();shirt=bpy.data.objects['GravityShirt'];pelvis=rig.data.bones['pelvis'].head_local;chest=rig.data.bones['chest'].head_local;right=(rig.data.bones['clavicle.R'].tail_local-rig.data.bones['clavicle.L'].tail_local).normalized();front=Vector((right.y,-right.x,0)).normalized();up=front.cross(right).normalized();hem=pelvis+Vector((0,0,-.10));trees=[]
for name in ['GravityTorsoNeck','GravityConnectedPants']:
 o=bpy.data.objects[name];ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();trees.append((name,BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons])));ev.to_mesh_clear()
rows=[]
for ri in range(6):
 v=ri/9
 for ci in range(2,15):
  u=-1+ci/8;top_height=-.23+.36*min(1,abs(u)/.625)**2;top=chest+right*(.425*u)+up*top_height+front*(.19*math.sqrt(max(0,1-u*u))+.07*abs(u)**6);lower=hem+Vector((.335*u,-.225*math.sqrt(max(0,1-u*u)),0));original=lower.lerp(top,v)+front*(.035*math.sin(math.pi*v)*(1-u*u));actual=shirt.data.vertices[ri*17+ci].co;delta=actual-original
  if delta.length<.1:continue
  near=[]
  for name,t in trees:
   q,n,index,d=t.find_nearest(original);hits=0;point=original.copy();direction=Vector((.927,.233,.294)).normalized()
   for k in range(100):
    loc,norm,idx,dist=t.ray_cast(point,direction,10.)
    if loc is None:break
    hits+=1;point=loc+direction*.00001
   near.append({'object':name,'nearest_distance':d,'signed_nearest_normal':(original-q).dot(n),'ray_crossings':hits,'inside_parity_proxy':bool(hits%2)})
  rows.append({'vertex':ri*17+ci,'row':ri,'column':ci,'region':'front_lower_panel','original':list(original),'after_envelope':list(actual),'shift':delta.length,'delta':list(delta),'neighbours':near})
rows.sort(key=lambda r:r['shift'],reverse=True)
out={'status':'REST_INITIALIZATION_FAIL_NOT_READY_FOR_RENDER','root_cause':'Frontmost anatomical ray envelope is not a collision projection. It can move a vertex already outside the trousers to a different surface across the raised thigh, introducing large material surplus. A folded/crouched bind is unsuitable for constructing this pattern by such envelope rays.','top_culprits':rows[:12],'scope':'Read saved initial mesh and evaluated rest colliders; no geometry edit, new bake or render.'};(P/'rest_envelope_diagnosis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
