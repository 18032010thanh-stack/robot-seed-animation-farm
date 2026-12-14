"""One anatomical rest-length diagnostic; never renders or mutates a frozen source."""
import sys,json,time,math
from pathlib import Path
ROOT=Path('/workspace/scratch/5c12038a128a/gravity_repo/gravity')
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
import bpy
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
from research.office_actor_r17_staging.entry import load_modules
office,actor,driver,surface=load_modules();base=actor.base
original_rest=base._rest;rest_evidence={}
contact_rotation=Matrix.Rotation(math.radians(20.),3,'X')
base.jaw_contact.ANCHOR=base.jaw_contact.HEAD+contact_rotation@(base.jaw_contact.ANCHOR-base.jaw_contact.HEAD)
base.jaw_contact.ORIENTATION=contact_rotation@base.jaw_contact.ORIENTATION
def rest(hero):
 j=original_rest(hero)
 if hero:
  s,e,w=[j[k+'.L'].copy() for k in ('shoulder','elbow','wrist')]
  rs,re,rw=[j[k+'.R'] for k in ('shoulder','elbow','wrist')]
  l1=(re-rs).length;l2=(rw-re).length
  rest_evidence.update(before_left=[(e-s).length,(w-e).length],right=[l1,l2])
  j['elbow.L']=s+(e-s).normalized()*l1
  j['wrist.L']=j['elbow.L']+(w-e).normalized()*l2
 return j
base._rest=rest;started=time.perf_counter()
try:scene,state=driver.build_scene(with_actors=True)
finally:base._rest=original_rest
pair=state['actor_pair'];hero=pair['hero'];rows=[]
weak={330:(583.,432.),350:(807.,366.),351:(834.,416.),352:(859.,461.),353:(878.,505.),354:(889.,530.)}
for f in range(309,355):
 office.set_frame(state,f);r=actor.set_frame(pair,f);bpy.context.view_layer.update()
 def project(p):
  q=world_to_camera_view(scene,scene.camera,hero['rig'].matrix_world@p);return [q.x*1920,(1-q.y)*1080]
 bones=hero['rig'].pose.bones;elbow=project(bones['upper_arm.L'].tail);wrist=project(bones['forearm.L'].tail)
 lengths={n:abs((b.tail-b.head).length-hero['bone_lengths'][n]) for n,b in bones.items() if n in hero['bone_lengths']}
 row={'frame':f,'shoulder_px':project(bones['upper_arm.L'].head),'elbow_px':elbow,'wrist_px':wrist,'joint_to_source_region_distance_px':math.dist(elbow,weak[f]) if f in weak else None,'native_clavicle_length':hero['bone_lengths']['clavicle.L'],'maximum_link_error_m':max(lengths.values()),'arm_clearance':dict(hero['arm_clearance_diagnostic'])}
 rows.append(row)
result={'schema':'gravity-office-one-bilateral-rest-diagnostic/1','candidate':'FIXED_BILATERAL_ARM_LENGTHS_PLUS_SOURCE_UNDERJAW_LATITUDE20_NO_DEPTH_OR_POLE_CHANGES','reference_regions_are_weak_not_recovered_joints':True,'source_regions_px':weak,'rest_design':rest_evidence,'after_bind_lengths':{s:[hero['bone_lengths']['upper_arm.'+s],hero['bone_lengths']['forearm.'+s]] for s in ('L','R')},'all46':rows,'seconds':time.perf_counter()-started,'render_calls':0,'G1':False,'G2':False,'G3':False}
Path('/workspace/scratch/5c12038a128a/work/office_bilateral_underjaw_diagnostic.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='all46'}))
print('KEYS',json.dumps([r for r in rows if r['frame'] in weak]))
print('REACH_FAILURES',json.dumps([{'frame':r['frame'],'error':r['arm_clearance']['fixed_link_reach_error_m']} for r in rows if r['arm_clearance']['fixed_link_reach_error_m']>1e-5]))
