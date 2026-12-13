"""Minimal canonical initialization gate only; no simulation or rendering."""
import sys,json,hashlib
from pathlib import Path
import bpy
BASE=Path('/workspace/scratch/21938aeb3c20')
MAIN=BASE/'gravity_repo/gravity';OUT=BASE/'private_qa/r08b_garment_candidate'
for p in [MAIN/'legacy_contours',MAIN,OUT]:sys.path.insert(0,str(p))
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.character import build_actor
from volumetric.materials import make_materials
from garment_cage import replace_garment
from neutral_pose import set_neutral
bpy.ops.wm.read_factory_settings(use_empty=True)
actor=build_actor(make_materials());state=replace_garment(actor)
shirt=state['shirt'];set_neutral(actor)
for m in shirt.modifiers:
 if m.type!='ARMATURE':m.show_viewport=False
bpy.context.view_layer.update()
ev=shirt.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
error=max((v.co-p).length for v,p in zip(mesh.vertices,state['canonical_vertices']))
ev.to_mesh_clear()
report={'status':state['neutral_clearance']['status'],'bone_count':len(actor['rig'].data.bones),'actual_armature_neutral_reprojection_max_m':error,'clearance':state['neutral_clearance'],'pattern':state['receipt']}
assert error<1e-5
(OUT/'neutral_rest_gate.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'neutral_rest_gate.blend'),compress=True)
print('R08B_NEUTRAL_GATE',json.dumps({'status':report['status'],'reprojection_m':error,'moved_vertices':report['clearance']['moved_vertices'],'max_move_m':report['clearance']['max_applied_shift_m'],'rejected':len(report['clearance']['rejected_deep_intersections'])}),flush=True)
