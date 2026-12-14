import argparse,bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ap=argparse.ArgumentParser();ap.add_argument('--blend',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);p=a.blend
bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False)
s=bpy.context.scene;c=s.camera;rows=[]
for frame in (8376,8397):
 s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 objects=[]
 for o in s.objects:
  if o.type!='MESH' or o.hide_render or not o.visible_camera:continue
  if o.get('gravity_hybrid_version') or o.get('gravity_geometry_role')=='connected_thick_window_reveal':
   objects.append((o,BVHTree.FromObject(o,dg),o.matrix_world.inverted()))
 probes=[]
 for x,y in ((300,520),(300,538),(210,530),(430,510),(289,149),(130,450)):
  direction=(c.matrix_world.to_3x3()@Vector(((x-480)/1000,(270-y)/1000,-1))).normalized();hits=[]
  for o,bvh,inv in objects:
   loc,n,i,d=bvh.ray_cast(inv@c.location,(inv.to_3x3()@direction).normalized())
   if loc is not None:hits.append({'name':o.name,'depth_m':(o.matrix_world@loc-c.location).length,'actor':bool(o.get('gravity_hybrid_version')),'role':o.get('gravity_geometry_role')})
  hits.sort(key=lambda v:v['depth_m']);probes.append({'design_pixel':[x,y],'hits':hits[:4]})
 rows.append({'frame':frame,'probes':probes});print('WINDOW_OWNER '+json.dumps(rows[-1]))
for row in rows:
 for q in row['probes']:
  if not q['hits'] or not q['hits'][0]['actor']:raise RuntimeError('Window sill incorrectly occludes a source-visible actor probe')
a.out.write_text(json.dumps(rows,indent=2))
