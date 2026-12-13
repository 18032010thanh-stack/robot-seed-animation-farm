import sys,json,time,math
from pathlib import Path
sys.path.insert(0,'/workspace/scratch/0caf86e1af75/gravity_repo/gravity')
import bpy
import illustrated_office,office_actors
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
start=time.perf_counter();env=illustrated_office.build(scene,309);pair=office_actors.build(scene,env)
reports=[];stages=dict(pair['contract'].get('stage_depth_track',{}));initial_stages=dict(stages)
for frame in range(309,355):
 illustrated_office.set_frame(env,frame)
 before=None
 for iteration in range(6):
  state=office_actors.set_frame(pair,frame);report=office_actors.audit_scene_visibility(scene)
  if before is None:before=report
  rows=[r for r in report['samples'] if r['onscreen'] and not r['actor_hidden'] and r['environment_obstruction_before_target']]
  if not rows or 313<=frame<=315:break
  factor=min(r['first_hit_camera_depth_m']/r['target_camera_depth_m'] for r in rows)*.92
  depth=state['native_stage_depth_m']*factor
  if depth<.3:raise RuntimeError(f'Visibility stage impossible at source frame {frame}: depth {depth}')
  stages[str(frame)]=depth;pair['contract']['stage_depth_track']=dict(stages)
 reports.append({'frame':frame,'initial_blocked':before['unexpected_environment_blocked_count'],'final_blocked':report['unexpected_environment_blocked_count'],'native_depth':state['native_stage_depth_m'],'uniform_scale':state['native_uniform_illustration_scale'],'iterations':iteration+1,'audit':report})
 print('DEPTH',frame,'initial',before['unexpected_environment_blocked_count'],'final',report['unexpected_environment_blocked_count'],'depth',state['native_stage_depth_m'],flush=True)
# Smooth only by bringing depth inward, so tested visibility caps cannot be
# crossed. The actor is not rendered as a separate layer and no occluder is
# hidden. Native constant-size projection remains invariant under this scale.
for lo,hi in [(309,312),(316,321),(326,335),(346,354)]:
 if not any(r["initial_blocked"] for r in reports if lo<=r["frame"]<=hi):continue
 cap=[float(stages[str(f)]) for f in range(lo,hi+1)];v=cap[:]
 for step in range(4):v=[min(cap[i],.25*v[max(0,i-1)]+.5*v[i]+.25*v[min(len(v)-1,i+1)]) for i in range(len(v))]
 for f,z in zip(range(lo,hi+1),v):stages[str(f)]=round(z,9)
pair['contract']['stage_depth_track']=dict(stages)
final=[]
for frame in range(309,355):
 illustrated_office.set_frame(env,frame);office_actors.set_frame(pair,frame)
 report=office_actors.audit_scene_visibility(scene);final.append(report)
blocked=sum(r['unexpected_environment_blocked_count'] for r in final if not 313<=r['frame']<=315)
result={'schema':'gravity-office-native-depth-solve/1','environment_source_sha256':illustrated_office.source_id(),'actor_source_sha256_before_depth_write':office_actors.source_id(),'blender':bpy.app.version_string,'render_invoked':False,'all46_frames':True,'method':'Native evaluated ray constraints on head extents, halo, chest, pelvis, arms and feet; retain environment occlusion; set depth and uniform illustration scale together; smooth inward within visible blocks','source_size_only_is_insufficient':True,'initial_depth_track':initial_stages,'solved_depth_track':stages,'final_unexpected_environment_obstructions':blocked,'initial_and_solve_rows':reports,'final_all46_rows':final,'elapsed_seconds':time.perf_counter()-start,'status':'NUMERIC_VISIBILITY_NOT_VISUAL_APPROVAL'}
Path('/workspace/scratch/0caf86e1af75/office_research/office_r14_visibility_solve_candidate.json').write_text(json.dumps(result,indent=2)+'\n')
if blocked:raise RuntimeError('Native visibility remains blocked: '+str(blocked))
# Candidate only: preserve root-owned actor contract until joint review.
print('NATIVE_VISIBILITY_SOLVED',blocked,'seconds',time.perf_counter()-start,flush=True)
