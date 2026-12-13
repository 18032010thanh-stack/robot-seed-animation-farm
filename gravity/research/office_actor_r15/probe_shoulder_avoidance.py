"""Read saved actors; study a common shoulder+elbow solve within existing limits.
Does not pose the scene, edit geometry, render, or establish a surface gate.
"""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(P))
import office_grip_constraints_r15 as helper
scene=bpy.context.scene;hero=bpy.data.objects['OFFICE HERO Rig'];main=bpy.data.objects['OFFICE PROTAGONIST Rig']
head=bpy.data.objects['OFFICE PROTAGONIST circular adult head'];rows=[]
def px(local):
 q=world_to_camera_view(scene,scene.camera,hero.matrix_world@local);return [q.x*1920,(1-q.y)*1080]
for f in (309,311,316,318,319,320,321,330,335,346,350,354):
 scene.frame_set(f);bpy.context.view_layer.update()
 chest=hero.data.bones['clavicle.L'].head_local.copy();shoulder=hero.data.bones['clavicle.L'].tail_local.copy()
 wrist=hero.pose.bones['hand.L'].head.copy();clav=shoulder-chest;axis=clav.cross(wrist-chest).normalized()
 actor={'bone_lengths':{k:hero.data.bones[k].length for k in ('upper_arm.L','forearm.L')},
 'jaw_contact':{'head_local_hero':hero.matrix_world.inverted()@head.matrix_world.translation,'head_radius_hero':.30*main.matrix_world.to_scale().x/hero.matrix_world.to_scale().x},
 'arm_radius_profile':(.105,.108,.100,.080,.057,.055,.066,.052,.034)}
 candidates=[]
 for angle in range(13):
  sh=chest+Quaternion(axis,math.radians(angle))@clav
  e,w,error=helper.arm(actor,sh,wrist,sh+Vector((-.25,-.55,-.25)))
  candidates.append({'clavicle_protraction_deg':angle,'shoulder_px':px(sh),'elbow_px':px(e),'wrist_px':px(w),
    'reach_error_m':error,**actor['arm_clearance_diagnostic']})
 valid=[c for c in candidates if c['reach_error_m']<1e-6 and c['capsule_feasible_within_80degree_swing']]
 selected=min(valid,key=lambda c:(c['clavicle_protraction_deg'],abs(c['elbow_pole_swing_rad']))) if valid else None
 rows.append({'frame':f,'actual_saved_shoulder_px':px(hero.pose.bones['upper_arm.L'].head),
   'actual_saved_elbow_px':px(hero.pose.bones['forearm.L'].head),'actual_saved_wrist_px':px(wrist),
   'selected':selected,'candidates':candidates})
 print(f,'selected',None if selected is None else (selected['clavicle_protraction_deg'],round(math.degrees(selected['elbow_pole_swing_rad']),2)),flush=True)
out={'schema':'gravity.office.r15.shoulder-elbow-constraint-study.v1','status':'READ_ONLY_CANDIDATE_DECISION_NOT_MESH_VALIDATION',
 'source_blend':bpy.data.filepath,'renders':0,'scene_mutated':False,'rows':rows,
 'limits':'Existing12-degree clavicle and80-degree exploratory pole range. Capsules do not validate curved/skinned surfaces; independent source silhouette and actual mesh checks remain necessary. No geometry/anatomy/runtime changes.'}
(P/'shoulder_avoidance_study.json').write_text(json.dumps(out,indent=2)+'\n')
