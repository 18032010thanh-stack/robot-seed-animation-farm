"""Read the two completed trials and their native receipts; never optimize."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parent
meta=json.loads((ROOT/'scene_inputs.json').read_text())['metadata'];names=meta['bone_names']
receipt={'schema':'gravity-cup-two-trial-diagnosis/1','status':'BOTH_TRIALS_FAIL_NO_PROMOTION',
 'trials_executed':2,'third_trial_executed':False,'main_source_edited':False,'local_render':False,
 'metric_domain':{'all_frames':[7954,7994],'all_frame_count':41,'active_grasp_frames':[7960,7994],
                  'active_grasp_count':35,'predicate':'grasp_weight > 0.7'},
 'native_validation_seconds':json.loads((ROOT/'native_validation_summary.json').read_text())['elapsed_seconds'],
 'blender_triangle_ray_semantics_check':{'version':'4.3.2','ray_away_from_triangle_returns':None,
    'ray_toward_triangle_returns_hit':True,'purpose':'Confirm proper-crossing tests do not count negative ray parameters.'},
 'source_observation_roles':{
   'f7954':'No hand landmark or hard wrist constraint. Preserve observed partial head-over-bowl occlusion.',
   'f7959':'Held-out finger/bowl projection targets. Visible far fingertips curl over the lip; far palm remains unobserved.',
   'f7984':'Held-out finger/bowl projection targets. Forearms meet the bottom crop; left diagonal and right more vertical. Exact elbow-joint centres are not observed.',
   'f7994':'Fit key with approximate forearm direction/crop constraints. No exact source elbow joint was invented.',
   'held_out_limit':'Camera/head/body/contact-onset priors predate this test and used source chronology. Only bowl/hand projection targets at7959/7984 were excluded from its objective.'},
 'hypotheses':[]}
for h in ('H0_FIXED_SIZE','H1_GLOBAL_SCALE'):
 p=json.loads((ROOT/(h+'_result.json')).read_text());v=json.loads((ROOT/(h+'_native_validation.json')).read_text())
 pose=np.load(ROOT/(h+'_pose.npz'));R=pose['bone_world'][:,:,:3,:3]
 q=Rotation.from_matrix(R.reshape(-1,3,3)).as_quat().reshape(41,-1,4)
 angle=np.degrees(2*np.arccos(np.clip(abs(np.sum(q[1:]*q[:-1],axis=2)),0,1)))
 jumps=[{'from_frame':int(7954+i),'to_frame':int(7955+i),'bone':names[int(j)],'degrees':float(angle[i,j])}
        for i,j in np.argwhere(angle>45)]
 largest=np.unravel_index(np.argmax(angle),angle.shape)
 temporal={'status':'FAIL_ROLL_CONTINUITY',
    'orthogonality_max_error':float(abs(R@R.transpose(0,1,3,2)-np.eye(3)).max()),
    'maximum_bone_rotation_step_degrees':float(angle[largest]),
    'maximum_rotation_to_frame':int(7955+largest[0]),'maximum_rotation_bone':names[int(largest[1])],
    'maximum_rotation_step_ending_in_active_grasp_degrees':float(angle[5:].max()),
    'steps_over_45_degrees_diagnostic_threshold':jumps,
    'hand_translation_max_step_m':{s:float(np.linalg.norm(np.diff(pose['bone_world'][:,names.index('hand.'+s),:3,3],axis=0),axis=1).max()) for s in ('L','R')},
    'bowl':p['temporal'],
    'interpretation':'Smooth bowl spline is insufficient. The prototype reconstructs forearm roll frames independently and does not enforce transported-frame continuity. Observed~180degree twist steps invalidate motion; source camera/head impossibility does not follow.'}
 active=[r for r in v['frames'] if r['active_grasp']]
 comparisons=[]
 for f in (7954,7959,7964,7969,7974,7984,7994):
  a=v['frames'][f-7954];b=p['frames'][f-7954]
  comparisons.append({'frame':f,'held_out':f in (7959,7984),
    'bowl_head_gap_m':a['bowl_head_gap_m'],'actual_bowl_vertices_hidden_by_head':a['bowl_vertices_occluded_by_head'],
    'hands':{s:{'source_cluster':a['hands'][s]['source_visible_cluster_target_px'],
      'fit_proxy_cluster_px':b['hands'][s]['finger_cluster_projection_proxy_px'],
      'fit_proxy_error_px':b['hands'][s]['cluster_proxy_error_px'],
      'actual_visible_bbox_center_px':a['hands'][s]['visible_finger_bbox_center_px'],
      'actual_visible_center_error_px':a['hands'][s]['visible_cluster_center_error_px'],
      'actual_pad_gaps_m':[t['signed_surface_gap_m'] for t in a['hands'][s]['patches']],
      'actual_hand_min_signed_bowl_distance_m':a['hands'][s]['minimum_hand_vertex_to_bowl_signed_m'],
      'native_elbow_wrist_px':a['reach_and_crop'][s]['elbow_wrist_pixels'],
      'crop_x':a['reach_and_crop'][s]['forearm_crop_x']} for s in ('l','r')}})
 row={'hypothesis':h,'status':'FAIL_DIAGNOSTIC_ONLY','global_scale':p['global_bowl_scale'],
     'actual_evaluations':p['actual_model_evaluations'],'actual_optimization_seconds':p['elapsed_seconds'],
     'raw_budget':p['budget'],'optimizer_phases':p['phases'],'selected_evaluation':p['best_evaluation'],
     'native_geometry_identity':v['native_hand_identity'],'native_rest_error':v['native_rest_matrix_error'],
     'native_input':{'path':v['input_native_blend'],'sha256':v['input_native_blend_sha256']},
     'actual_failure_frame_counts':{k:len(a) for k,a in v['failure_frame_groups'].items()},
     'minimum_all_frame_bowl_head_gap_m':min(r['bowl_head_gap_m'] for r in v['frames']),
     'maximum_active_pad_gap_m':max(t['signed_surface_gap_m'] for r in active for hh in r['hands'].values() for t in hh['patches']),
     'minimum_active_hand_vertex_signed_bowl_gap_m':min(hh['minimum_hand_vertex_to_bowl_signed_m'] for r in active for hh in r['hands'].values()),
     'initial_occlusion_correction':'Whole actual head mesh hides bowl vertices at7954. Analytic single-flank witness failure does not establish missing overall source occlusion.',
     'temporal':temporal,'source_key_comparisons':comparisons}
 held=[]
 for f,side,direction,crop_center,crop_tolerance in (
      (7959,'r',(-.19,-.98),1300.,100.),
      (7984,'l',(.83,-.56),710.,100.),
      (7984,'r',(-.48,-.88),1130.,90.)):
  native=v['frames'][f-7954]['reach_and_crop'][side]
  pixels=np.array(native['elbow_wrist_pixels']);axis=pixels[1]-pixels[0];axis/=np.linalg.norm(axis)
  observed=np.array(direction);observed/=np.linalg.norm(observed)
  error=float(np.degrees(np.arccos(np.clip(np.dot(axis,observed),-1,1))))
  held.append({'frame':f,'model_side':side,'observed_feature':'visible forearm axis and bottom-crop entry, not an observed joint centre',
     'approximate_source_axis_xy':observed.tolist(),'direction_uncertainty_degrees':25.,
     'projected_axis_xy':axis.tolist(),'direction_error_degrees':error,'direction_within_bound':error<=25.,
     'approximate_source_crop_x':crop_center,'crop_x_uncertainty_px':crop_tolerance,
     'candidate_crop_x':native['forearm_crop_x'],
     'crop_within_bound':native['forearm_crop_x'] is not None and abs(native['forearm_crop_x']-crop_center)<=crop_tolerance,
     'evidence':f'SOURCE_HELDOUT_F{f:06d}.png','annotation_status':'broad manual visual estimate, excluded from optimization'})
 row['held_out_forearm_checks']=held
 receipt['hypotheses'].append(row)
receipt['failure_taxonomy']={
 'implementation_and_surrogate':[
   'Distal three-vertex centroid/radial wall proxies can be close while complete fingers/palms penetrate the shell. Actual subdivision adds about2mm shift at the primary pad; other gaps reach8.5–9.7mm.',
   'The optimizer did not constrain full arm-hand mutual intersections or actual hatch shell intersections; native post-validation found them. Their presence is a missing hard-condition model, not evidence that no physical grasp exists.',
   'Native arm-plus-hand mesh mutual-crossing counts include forearms; their anatomical location was not classified, so do not call every pair a finger-finger collision.',
   'Projected all-finger centroid is not the same feature as an occlusion-dependent observed nail/finger cluster. However, at7969 H1 already has proxy errors132/202px versus actual visible-centre errors157/218px: most of the mismatch is wrong whole-hand placement, not merely the proxy/visibility definition.',
   'Observed finger projection terms were soft during feasibility reduction. Their large residuals remain explicit failures; none was converted into a source PASS.',
   'The independent per-frame pole/roll construction introduces near180degree twist steps. A continuous transported frame and joint-angle continuity constraints are needed.'
 ],
 'contact_mode_and_source_semantics':[
   'Both trials assume four distal pads against the outer wall with one fixed contact identity per hand and constant held flexion synergies. The source early far fingertips visibly curl over the lip while the far palm is hidden. This over-lip-to-front-hold phase was not represented.',
   'One scalar flexion per digit with fixed joint ratios is a restricted subset of the real MCP/PIP/DIP articulation. It may close a distal gap while placing an intermediate phalanx through the bowl.',
   'The initial bowl is wall-presented without visible hands, and source contact support is uncertain. The inferred fixed hatch pane/back depth is not observed physical truth.'
 ],
 'global_scene_assumptions':[
   'H0 retains two bowl-head violations and large source bowl-edge residuals, but its bounded optimizer exhausted the budget; this is not a global infeasibility certificate.',
   'H1 demonstrates that constant scale .85241 with the current sphere/camera can clear the head at all41 tested integer frames while retaining initial partial head/bowl occlusion. It still fails source pose, contacts, reach and hatch clearances.',
   'Neither trial isolates the camera or sphere hypothesis because intrinsic grasp/contact-mode and temporal-frame failures already invalidate the candidates. Do not conclude head/camera or limb lengths are impossible.',
   'Hatch frame/pane collisions are real against current meshes, but pane depth and delivery mechanics remain inferred. They must be included in the next shared scene-level clearance model, with their uncertainty preserved.'
 ]}
receipt['next_method_proposal_only']={
 'name':'Bowl-local articulated grasp asset with evaluated-surface gate, then shared scene trajectory',
 'asset_gate':[
   'Use the exact frozen R06 skin/cage/subdivision, one bowl profile and one chosen size in bowl-local coordinates. Pose true finger joints and thumb opposition; derive wrist transforms from stable semantic surface contacts.',
   'Represent two source-supported grasp phases: early far fingertips over lip plus near wrapping fingers; later two front-facing grips. Missing palms remain unconstrained image features.',
   'Check the complete evaluated hand skins against the thick outer/inner bowl shell and each other. Use stable surface patches, signed distances, exact triangle crossings and contact normal agreement. Do not accept a centroid-only surrogate as the asset gate.',
   'Export a small family of collision-checked grasp poses, their allowed joint/patch-sliding ranges and wrist transforms relative to the same bowl. Validate interpolated transitions, not only endpoint static poses.',
   'Retain actual hand anatomy first; any global proportion change must be explicit, source-supported and reused throughout the character. No per-frame finger scaling or contour edits.'
 ],
 'scene_gate':[
   'The shared bowl pose transforms both validated hand poses. World wrists follow this hierarchy; shoulder-arm IK and pole controls are solved jointly with source forearm directions/crop visibility.',
   'Use a continuous quaternion/parallel-transport frame along the arm rather than independently rebuilding roll from a nearly parallel reference vector each frame.',
   'Constrain full head/neck/body/hatch clearance, source observed visible contours and proper occlusion together. Track the actual visible nail/finger surface feature identity; omit unobservable wrist/palm targets.',
   'Keep source-time lighting field, colours, broad band and rim controls separate from changed bowl withdrawal; the existing source_time_lighting.json provides this boundary.',
   'Only after a physically valid grasp family exists should a conditional camera/head/gauge relaxation be tested. Compare named residual groups and retain the fixed hatch/source head evidence; never call a bounded failure a global impossibility proof.'
 ],
 'execution_status':'PROPOSAL_ONLY_AFTER_TWO_TRIALS_NO_THIRD_SOLVE'
}
(ROOT/'diagnosis.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'hypotheses':[{'name':h['hypothesis'],'evals':h['actual_evaluations'],
 'max_twist_step':h['temporal']['maximum_bone_rotation_step_degrees'],
 'max_active_twist_step':h['temporal']['maximum_rotation_step_ending_in_active_grasp_degrees']} for h in receipt['hypotheses']]},indent=2))
