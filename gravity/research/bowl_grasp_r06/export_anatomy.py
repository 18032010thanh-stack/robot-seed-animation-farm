"""Read exact R06 native anatomy into text; no image rendering or input edits."""
import bpy,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NATIVE=ROOT.parent/'volume_r06_b002/outputs/volume-ffd5074c7a3f2b8b/cup_7969_7969_animated.blend'
PREVIOUS=ROOT.parent/'cup_solver_r06/scene_inputs.json'
bpy.ops.wm.open_mainfile(filepath=str(NATIVE))
rig=bpy.data.objects['GravityV1Rig'];names=list(rig.data.bones.keys())
old=json.loads(PREVIOUS.read_text())
out={'schema':'gravity-native-grasp-anatomy/1','native_path':str(NATIVE),
 'native_sha256':hashlib.sha256(NATIVE.read_bytes()).hexdigest(),
 'source_commit':'3cb81775b1f949fffda1f785333ddb038d2770d9',
 'source_id':'ffd5074c7a3f2b8b150f957ad7de42adab17f6d57bf0608e1623870e0ffde9b2',
 'source_video_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
 'blender':bpy.app.version_string,'bones':[],'hands':{},'nails':[],'no_render':True}
for bone in rig.data.bones:
 out['bones'].append({'name':bone.name,'parent':bone.parent.name if bone.parent else None,
   'matrix':list(map(list,bone.matrix_local)),'head':list(bone.head_local),'tail':list(bone.tail_local)})
for side,suffix in [('l','L'),('r','R')]:
 ob=bpy.data.objects['GravityArmHand.'+suffix]
 # Recover the exact hand basis from the existing immutable R06 exporter.
 import numpy as np
 olddata=np.load(ROOT.parent/'cup_solver_r06/anatomy_inputs.npz')
 sub=next(m for m in ob.modifiers if m.type=='SUBSURF')
 out['hands'][side]={'object_name':ob.name,
   'vertices':[list(v.co) for v in ob.data.vertices],
   'faces':[list(p.vertices) for p in ob.data.polygons],
   'groups':[g.name for g in ob.vertex_groups],
   'weights':[[[g.group,g.weight] for g in v.groups] for v in ob.data.vertices],
   'basis':olddata['hand_'+side+'_basis'].tolist(),
   'stable_distal_patches':old['metadata']['hand_objects'][side]['stable_distal_patch_vertices'],
   'subdivision':{'type':sub.subdivision_type,'levels':sub.levels,'render_levels':sub.render_levels,
      'quality':sub.quality,'use_limit_surface':sub.use_limit_surface,
      'boundary_smooth':sub.boundary_smooth,'uv_smooth':sub.uv_smooth},
   'modifiers':[m.type for m in ob.modifiers]}
for ob in bpy.data.objects:
 if ob.name.startswith('GravityNail') and ob.type=='MESH':
  out['nails'].append({'name':ob.name,'vertices':[list(v.co) for v in ob.data.vertices],
    'faces':[list(p.vertices) for p in ob.data.polygons],'groups':[g.name for g in ob.vertex_groups],
    'weights':[[[g.group,g.weight] for g in v.groups] for v in ob.data.vertices]})
ob=bpy.data.objects['GravityGoldBowlClosedShell']
out['bowl']={'object_name':ob.name,'vertices':[list(v.co) for v in ob.data.vertices],
   'faces':[list(p.vertices) for p in ob.data.polygons],
   'nominal_dimensions_m':[.420,.420,.270],'fixed_scale':1.0,
   'shell':'actual closed outer wall, thick lip, inner wall and bottom'}
path=ROOT/'anatomy.json';path.write_text(json.dumps(out,separators=(',',':'))+'\n')
print(json.dumps({'status':'EXACT_NATIVE_ANATOMY_EXPORTED_AS_TEXT','bytes':path.stat().st_size,
 'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
 'subdivision':out['hands']['l']['subdivision'],'bone_count':len(out['bones'])},indent=2))
