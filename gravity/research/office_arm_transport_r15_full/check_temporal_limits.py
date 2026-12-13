"""Read-only temporal evaluation outside Blender's key snap tolerance."""
from pathlib import Path
import hashlib,json,math,sys
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT)]
import bpy
from native_geometry import mesh_geometry

raw=json.loads((HERE/'native_full46_receipt.json').read_text());source=Path(raw['saved_blend'])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)==raw['saved_blend_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False);scene=bpy.context.scene
arm=bpy.data.objects['OFFICE HERO C1 transported arm L full46'];rig=arm.find_armature()
keys=[]
for frame in range(310,354):
    row={'frame':frame,'source_hidden':raw['rows'][frame-309]['source_hidden'],'probes':[]}
    for delta in (.0001,.001,.01):
        states=[];evaluated_times=[];weights=[]
        for time in (frame-delta,frame+delta):
            scene.frame_set(math.floor(time),subframe=time-math.floor(time));bpy.context.view_layer.update()
            pp,_=mesh_geometry(arm,space=rig);states.append(np.asarray(pp));evaluated_times.append(scene.frame_current+scene.frame_subframe)
            weights.append(arm.data.shape_keys.key_blocks[f'CommonSweep_F{frame:06d}'].value)
        row['probes'].append({'requested_half_width_frames':delta,'native_evaluation_times':evaluated_times,
            'key_values':weights,'maximum_rig_displacement_m':float(np.linalg.norm(states[1]-states[0],axis=1).max())})
    keys.append(row)
rowmap={r['frame']:r for r in raw['rows']}
visible_mid=[r for r in raw['temporal_subframe_checks'] if not rowmap[int(r['frame'])]['source_hidden'] and not rowmap[int(r['frame'])+1]['source_hidden']]
visible_intervals=[r for r in raw['temporal_intervals'] if all(not rowmap[f]['source_hidden'] for f in r['frames'])]
physical_angles=[]
for r in visible_intervals:
    a,b=[rowmap[f] for f in r['frames']]
    for x,y in zip(a['field']['sections'],b['field']['sections']):
        R=np.asarray(x['frame']).T@np.asarray(y['frame'])
        physical_angles.append(math.degrees(math.acos(np.clip((np.trace(R)-1.)*.5,-1.,1.))))
limiting=[]
for r in keys:
    if all(not rowmap[f]['source_hidden'] for f in (r['frame']-1,r['frame'],r['frame']+1)):
        small=r['probes'][1]['maximum_rig_displacement_m'];large=r['probes'][2]['maximum_rig_displacement_m']
        limiting.append({'frame':r['frame'],'small_large_displacement_ratio':small/large if large else None,
            'small_span_m':small,'large_span_m':large})
report={'status':'READ_ONLY_SAVED_FIELD_TEMPORAL_DIAGNOSTIC_NOT_G2_PASS',
    'native_scene_sha256':sha(source),'checker_sha256':sha(Path(__file__)),
    'original_zero_limit_read_is_not_a_continuity_proof':True,
    'reason':'Blender snaps both key values and bone channels within about1e-4 frame of an exact key. Wider probes are required.',
    'key_limit_probes':keys,'continuous_visible_triplets':limiting,
    'visible_to_visible_half_frame_count':len(visible_mid),
    'visible_half_frame_max_saved_vs_direct_field_error_rig_m':max(r['saved_shape_interpolation_vs_direct_field_error_rig_m'][-1] for r in visible_mid),
    'visible_half_frame_saved_self_pairs':sum(r['saved_shape_interpolation_self']['proper_crossing_pairs'] for r in visible_mid),
    'visible_half_frame_direct_field_self_pairs':sum(r['direct_field_self']['proper_crossing_pairs'] for r in visible_mid),
    'visible_interval_max_handle_step':max(abs(r['handle_step']) for r in visible_intervals),
    'visible_interval_max_physical_SO3_section_step_deg':max(physical_angles),
    'raw_quaternion_angle_may_use_complementary_360degree_branch':True,
    'notes':['Source hide frames310,322–325,336–345 and view-family cuts are reported, not treated as a continuous visible action.',
        'The0.11143m maximum across all half frames is between hidden324/325. It is not evidence of a visible arm pop.',
        'The direct field, native interpolated shape keys, source camera and visibility are separate measured quantities.',
        'Subframe motion blur through source hidden/cut intervals is not approved by this30fps integer-frame study.',
        'No rendered motion or source silhouette comparison is performed here; arm/head contact failures remain open.'],
    'render_calls':0,'runtime_changed':False,'G1':False,'G2':False,'G3':False}
(HERE/'temporal_limits_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print('OFFICE_TEMPORAL_LIMITS',json.dumps({k:v for k,v in report.items() if k not in ('key_limit_probes','continuous_visible_triplets')}),flush=True)
