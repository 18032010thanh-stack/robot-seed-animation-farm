"""Summarize preserved native evidence without running or changing a trial."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
trial=json.loads((ROOT/'front_hold_receipt.json').read_text())
diagnosis=json.loads((ROOT/'corrected_candidate_diagnosis.json').read_text())
direct=json.loads((ROOT/'direct_native_rest_check.json').read_text())
repair_root=ROOT.parent/'thumb_port_r06'
repair=json.loads((repair_root/'rest_geometry_receipt.json').read_text())

out={'schema':'gravity-bowl-local-grasp-method-decision/1',
 'status':'GRASP_REJECTED_SHARED_THUMB_REST_REPAIR_PASSES_REST_ONLY',
 'production_edits':False,'local_render':False,'new_global_H0_H1_trials':0,
 'front_hold_hypothesis_count':1,'invalid_implementation_run_count':1,'causally_corrected_run_count':1,
 'budgets':{'invalid_sign_run':{'objective_evaluations':351,'initial_final_detail_evaluations':2,
      'posthoc_geometry_evaluations':2,'elapsed_optimizer_seconds':35.110204479999084},
   'corrected_parity_sign_run':{'objective_evaluations':trial['actual_unique_native_evaluations'],
      'initial_final_detail_evaluations':trial['actual_detail_native_evaluations'],
      'elapsed_optimizer_seconds':trial['elapsed_seconds'],'selected_evaluation':trial['selected_evaluation'],
      'declared_budget':trial['budget'],'optimizer':trial['optimizer']},
   'corrected_pose_rest_bind_diagnosis_geometry_evaluations':3,
   'independent_native_REST_check':'Both hands, pre-SUBSURF and limit-SUBSURF, no FK matrices.',
   'thumb_repair_construction_candidates':1,'thumb_repair_optimization_trials':0},
 'failure_taxonomy':{
   'invalid_objective_sign':{'evidence':'invalid_sign_trial/trial_classification.json',
      'cause':'The sign of one nearest face normal is not a global inside test at a nonconvex closed-shell edge.',
      'known_false_negative_m':-.42711323499679565,'corrected_method':'Closed-shell 3-ray majority; bounding box outside proof; nearest surface distance is magnitude only.'},
   'private_forearm_roll_sign':{'evidence':'invalid_sign_trial/candidate_diagnosis.json',
      'cause':'atan2(target dot Z,target dot X) requires negative right-hand rotation around Y.',
      'old_target_axis_errors_degrees':[173.72190316710936,157.23712989490642]},
   'private_bind_frame_offset':{'evidence':'bind_frame_algebra_check.json',
      'cause':'Native rest bone-X differs by about179.158 degrees from hand anatomical-X. A new anatomical frame must preserve the old bind frame.',
      'deterministic_correction':'new_frame @ old_frame.T @ native_rest_rotation',
      'correction_changes_no_wrist_or_finger_or_thumb_parameter':True,
      'correction_was_not_followed_by_another_optimization':True},
   'native_rest_thumb_construction':{'evidence':'direct_native_rest_check.json',
      'cause':'Irregular side port was connected to uniform rings using one average phase; first ring station was independent of the port, and each segment reset its frame.',
      'native_rest_base_self_crossings':{s:r['base_self_crossings']['proper_crossings_up_to_limit'] for s,r in direct['sides'].items()},
      'native_rest_limit_self_crossings':{s:r['limit_subdivision_self_crossings']['proper_crossings_up_to_limit'] for s,r in direct['sides'].items()},
      'max_native_REST_pre_subsurf_error_m':max(r['pre_subdivision_vs_base_max_coordinate_error_m'] for r in direct['sides'].values())},
   'corrected_grasp_still_fails':{'evidence':'front_hold_receipt.json',
      'actual_skin_inside_bowl_regions':{s:r['inside_closed_bowl_regions'] for s,r in trial['native_check']['sides'].items()},
      'minimum_true_bowl_gaps_m':{s:r['minimum_signed_bowl_gap_m'] for s,r in trial['native_check']['sides'].items()},
      'hard_failures':trial['hard_failures'],
      'interpretation':'Required distal sample contacts never grant progress while the complete thumb/palm/cage intersects. Self-collision is a final gate, not yet an optimization constraint.'}},
 'shared_thumb_repair':{'receipt':'../thumb_port_r06/rest_geometry_receipt.json','status':repair['status'],
   'retained_58bones_exact':repair['retained_58bones_exact'],
   'changed_vertices_per_hand':{s:len(r['construction']['changed_thumb_vertices']) for s,r in repair['sides'].items()},
   'max_changed_vertex_displacement_m':{s:r['construction']['max_thumb_displacement_m'] for s,r in repair['sides'].items()},
   'non_thumb_and_port_displacement_m':0,'faces_weights_topology_retained':True,
   'rest_crossings_before_after':{s:{'before_base':direct['sides'][s]['base_self_crossings']['proper_crossings_up_to_limit'],
       'before_limit':direct['sides'][s]['limit_subdivision_self_crossings']['proper_crossings_up_to_limit'],
       'after_base':r['gates']['base_self_crossings']['proper_crossings_up_to_limit'],
       'after_limit':r['gates']['limit_subdivision_self_crossings']['proper_crossings_up_to_limit']} for s,r in repair['sides'].items()}},
 'method_decision':['Keep the corrected closed-shell sign and explicit rest-bind frame mapping as prerequisites.',
   'Use the one shared thumb port/transport loft repair as a REST candidate; the source silhouette, posed deformation, nails and surface contacts remain unapproved.',
   'Before any next grasp optimization, validate the repaired native skin at bounded thumb articulations and use actual self-surface constraints. Do not infer feasibility from pad centroids or six close vertices.',
   'Only a feasible native front-hold asset can be transported along a shared source trajectory. Early over-lip mode and global scene solve have not started.',
   'Preserve source-time lighting states from cup_light_timeline independently of changed bowl position.',
   'No result proves that the fixed camera, head sphere, limb lengths or source pose is impossible.'],
 'source_native_sha256':trial['native_runtime']['native_sha256']}
(ROOT/'method_decision.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'status':out['status'],'summary':'method_decision.json'},indent=2))
