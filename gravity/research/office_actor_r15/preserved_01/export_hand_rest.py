"""Export existing V1 rigid grip shape from actual saved R14, no renders."""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;scene=bpy.context.scene;scene.frame_set(330)
hero=bpy.data.objects['OFFICE HERO Rig'];main=bpy.data.objects['OFFICE PROTAGONIST Rig']
deform=hero.matrix_world@hero.pose.bones['hand.L'].matrix@hero.data.bones['hand.L'].matrix_local.inverted()
inverse=deform.inverted();center=inverse@(main.matrix_world@Vector((.04,-.06,1.45)))
deps=bpy.context.evaluated_depsgraph_get();shapes={}
for o in scene.objects:
 if o.type!='MESH' or o.name.endswith('_outline') or not o.name.startswith('OFFICE HERO'):continue
 if not any(k in o.name for k in ('neck-grip palm','grip finger','opposing grip thumb')):continue
 e=o.evaluated_get(deps);mesh=e.to_mesh()
 points=[list(inverse@(e.matrix_world@v.co)-center) for v in mesh.vertices]
 shapes[o.name]={'points_relative_grip_center_rest':points,'faces':[list(p.vertices) for p in mesh.polygons]}
 e.to_mesh_clear()
(P/'v1_closed_grip_rest.json').write_text(json.dumps({'center_rest':list(center),'shapes':shapes,'render_calls':0},indent=2)+'\n')
print('EXPORTED',len(shapes),'existing hand shapes')
