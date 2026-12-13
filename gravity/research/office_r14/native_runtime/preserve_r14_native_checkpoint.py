from pathlib import Path
import json,hashlib,gzip,shutil
W=Path('/workspace/scratch/0caf86e1af75');R=W/'gravity_repo';G=R/'gravity';S=W/'office_research';OUT=G/'research/office_r14/native_runtime'
def sha(b):return hashlib.sha256(b).hexdigest()
def write(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n')
def full(src,dst):
 b=src.read_bytes();z=gzip.compress(b,compresslevel=9,mtime=0);dst.write_bytes(z)
 return {'path':dst.relative_to(R).as_posix(),'compression':'gzip','full_uncompressed_sha256':sha(b),'full_uncompressed_bytes':len(b),'compressed_sha256':sha(z),'compressed_bytes':len(z)}
raw=S/'actor_native_build_receipt_r14.json';d=json.loads(raw.read_text());e=full(raw,G/'data/office_actor_native_build_r14.full.json.gz')
short={k:v for k,v in d.items() if k not in ('frame_evidence','saved_native_visibility','saved_blend_frame_set_only')}
short['saved_native_visibility']={k:v for k,v in d['saved_native_visibility'].items() if k!='rows'}
short['saved_native_visibility']['frame_results']=[{'frame':r['frame'],'visible_sample_count':r['visible_sample_count'],'unexpected_environment_blocked_count':r['unexpected_environment_blocked_count']} for r in d['saved_native_visibility']['rows']]
short['saved_blend_frame_set_only']={k:v for k,v in d['saved_blend_frame_set_only'].items() if k!='row_evidence'}
short['full_evidence']=e;short['source_frame_identities']=list(range(309,355));short['quality_gate']={'structural_only':True,'visual_pass':False,'motion_pass':False,'actual_canary_required':[309,311,316,319,321,330,335,340,346,350,354]}
write(G/'data/office_actor_native_build_r14.json',short)
for source,base in [('actor_native_build_receipt_r14_pre_depth.json','actor_native_build_r14_pre_depth'),('office_r14_visibility_solve_candidate.json','office_r14_visibility_solve_candidate')]:
 p=S/source;v=json.loads(p.read_text());ev=full(p,OUT/(base+'.full.json.gz'))
 if 'saved_native_visibility' in v:
  summary={'status':'REJECTED_PRE_DEPTH_JOINT_NATIVE_CANDIDATE','source_driver_sha256':v['driver_source_sha256'],'source_reference_sha256':v['source_reference_sha256'],
   'all46_frames':True,'unexpected_structural_obstructions':v['saved_native_visibility']['unexpected_obstructions'],
   'blocked_frames':[{'frame':r['frame'],'count':r['unexpected_environment_blocked_count']} for r in v['saved_native_visibility']['rows'] if r['unexpected_environment_blocked_count']],
   'max_visible_grip_gap_m':v['visible_maximum_grip_gap_m'],'bone_replay_error_m':v['saved_blend_frame_set_only']['max_bone_world_replay_error_m'],
   'probe_limit':'Initial environment signature sampled only material Actions existing at each capture time and before driver interpolation finalization; its mismatch was a probe-phase mismatch, not established shader corruption.',
   'render_calls':0,'visual_pass':False,'full_evidence':ev}
 else:
  summary={k:v[k] for k in ('schema','environment_source_sha256','actor_source_sha256_before_depth_write','blender','render_invoked','all46_frames','method','source_size_only_is_insufficient','initial_depth_track','solved_depth_track','final_unexpected_environment_obstructions','elapsed_seconds','status','unchanged_clear_camera_families')}
  summary['full_evidence']=ev
 write(OUT/(base+'_summary.json'),summary)
# Update archived proof after its final bake-phase correction.
shutil.copyfile(S/'joint_native_check_r14.py',OUT/'joint_native_check_r14.py')
shutil.copyfile(S/'preserve_r14_native_checkpoint.py',OUT/'preserve_r14_native_checkpoint.py')
# Improve prose spacing without modifying the frozen initial research snapshot.
p=G/'research/office_r14/OFFICE_R14_NATIVE_IMPLEMENTATION.md';t=p.read_text()
for a,b in [('all46','all 46'),('at309','at 309'),('at350','at 350'),('at354','at 354'),('at321','at 321'),('at330','at 330'),('at340','at 340'),('at316','at 316'),('at319','at 319'),('source309','source 309'),('source319','source 319'),('source330','source 330'),('source354','source 354'),('source313','source 313'),('source316','source 316'),('source321','source 321'),('lower354','lower 354'),('lower346','lower 346'),('rectangle androw','rectangle and row'),('A3.94m','A 3.94m'),('a3.12mm','a 3.12mm'),('found79','found 79'),('residuals are7.41px','residuals are 7.41px'),('6.69px','6.69px'),('full34015','full 34015'),('only309','only 309')]:t=t.replace(a,b)
p.write_text(t)
production=['gravity/build_office.py','gravity/illustrated_office.py','gravity/office_actors.py','gravity/data/office_actors_309_354.json','gravity/data/office_309_354.json','gravity/volumetric/character.py','gravity/volumetric/materials.py','gravity/native_canvas.py','gravity/rise_head_track.py','gravity/render_config.json']
entries=[{'path':n,'sha256':sha((R/n).read_bytes()),'bytes':(R/n).stat().st_size} for n in production]
h=hashlib.sha256()
for n in sorted(production):h.update((R/n).relative_to(G).as_posix().encode()+b'\0');h.update((R/n).read_bytes())
assert h.hexdigest()==d['driver_source_sha256'],(h.hexdigest(),d['driver_source_sha256'])
manifest={'schema':'gravity-office-r14-native-checkpoint/1','reference_sha256':d['source_reference_sha256'],
 'driver_source_id':d['driver_source_sha256'],'environment_source_id':d['environment_source_sha256'],'actor_source_id':d['source_sha256'],
 'production_frozen':True,'source_scope':[309,354],'source_frame_count':46,'actual_canary_frames':[309,311,316,319,321,330,335,340,346,350,354],
 'render_calls_local':0,'reference_image_inputs':0,'G1_visual_pass':False,'G2_motion_pass':False,
 'native_result':{'visible_samples':d['saved_native_visibility']['visible_sample_count'],'structural_blockers':d['saved_native_visibility']['unexpected_obstructions'],
 'sequential_and_shuffle_bone_replay_error_m':d['saved_blend_frame_set_only']['max_bone_world_replay_error_m'],
 'max_visible_grip_gap_m':d['saved_blend_frame_set_only']['max_visible_grip_gap_m'],
 'environment_signatures_match':d['saved_blend_frame_set_only']['all_environment_animation_signatures_match'],
 'shuffled_environment_signatures_match':d['saved_blend_frame_set_only']['all_shuffled_environment_animation_signatures_match']},
 'saved_local_build_sha256':d['saved_scene_sha256_after'],'saved_local_build_is_not_a_render':True,
 'production_dependencies':entries,'shared_dependencies':[n for n in production if n.startswith('gravity/volumetric/') or n in ('gravity/native_canvas.py','gravity/rise_head_track.py')],
 'supporting_files':[]}
paths=list(OUT.iterdir())+[G/'research/office_r14/OFFICE_R14_NATIVE_IMPLEMENTATION.md',G/'data/office_actor_native_build_r14.json',G/'data/office_actor_native_build_r14.full.json.gz']
for p in sorted(paths):
 if p.is_file():manifest['supporting_files'].append({'path':p.relative_to(R).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size})
write(G/'research/office_r14/native_checkpoint_manifest.json',manifest)
print('NATIVE_R14_CHECKPOINT',h.hexdigest(),'supporting files',len(manifest['supporting_files']))
print('receipt',sha((G/'data/office_actor_native_build_r14.json').read_bytes()))
print('manifest',sha((G/'research/office_r14/native_checkpoint_manifest.json').read_bytes()))
print('production changed',json.dumps([e for e in entries if e['path'] in ['gravity/illustrated_office.py','gravity/office_actors.py','gravity/data/office_actors_309_354.json','gravity/data/office_309_354.json']],indent=2))
