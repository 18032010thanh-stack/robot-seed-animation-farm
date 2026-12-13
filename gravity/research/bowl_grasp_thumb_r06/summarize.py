"""Freeze the repaired-cage trial and causal limits without another solve."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
r=json.loads((ROOT/'front_hold_receipt.json').read_text())
d=json.loads((ROOT/'selected_region_diagnosis.json').read_text())
summary={'schema':'gravity-repaired-thumb-front-hold-decision/1',
 'status':'REJECTED_POSED_CONTACT_AND_SELF_COLLISION_GATES',
 'repaired_cage_rest_status':'PASS_REST_ONLY_GRASP_AND_VISUAL_UNAPPROVED',
 'mode':'front_hold','candidates_in_this_directory':1,'random_restarts':0,
 'over_lip_started':False,'full_trajectory_started':False,'global_scene_trials_added':0,
 'production_edited':False,'local_render':False,
 'causal_fixes_active_before_optimization':['Frozen native thumb-port transport loft with zero native rest triangle crossings.',
    'Full native anatomical old-frame to new-frame bind mapping; fixed58bones and phalanx lengths.',
    'Global signed shell distance from closed-shell parity; nearest surface distance is magnitude only.'],
 'budget':r['budget'],'actual_objective_evaluations':r['actual_unique_native_evaluations'],
 'actual_initial_final_detail_evaluations':r['actual_detail_native_evaluations'],
 'posthoc_selected_native_geometry_evaluations':1,
 'elapsed_optimizer_seconds':r['elapsed_seconds'],'selected_evaluation':r['selected_evaluation'],
 'optimizer':r['optimizer'],'native_pose_max_matrix_error':d['native_pose_max_matrix_error'],
 'sides':{s:{'inside_bowl_count':a['inside_count'],'inside_bowl_regions':a['inside_regions'],
       'minimum_true_bowl_gap_m':a['minimum_true_shell_gap_m'],
       'other_hand_clearance_m':r['native_check']['sides'][s]['minimum_signed_other_hand_gap_m'],
       'self_triangle_crossings':a['self_crossings']['proper_crossings_up_to_limit'],
       'self_triangle_crossing_regions':a['self_crossings']['region_pairs']} for s,a in d['sides'].items()},
 'hard_failures':r['hard_failures'],
 'parameters_near_bounds':d['parameters_within_one_percent_of_bounds'],
 'supported_findings':['The repaired native REST skin is clean but the selected posed thumb again crosses the bowl and the palm/adjacent finger. Rest validity is necessary, not sufficient.',
   'Both thumb IP parameters reach the declared1.4rad upper bound. This is a measured local construction result, not justification to extend an anatomical bound.',
   'The complete actual skin rejects the result even when a few selected distal contacts have small gaps.',
   'Self-collision is measured as a hard post-gate but is not yet an optimizer constraint. Therefore this least-squares setup is not a complete constrained contact solver.',
   'The nearest palm-or-thumb support union has an inferred, changing contact identity. Source images do not require a particular hidden thumb pad to touch.',
   'Virtual arm support shoulders/poles and a canonical viewing direction do not recover source camera, elbow crop entry or whole-scene posture.'],
 'next_method_requirements_not_executed':['Keep the zero-crossing thumb construction as a reusable native rest asset.',
   'Qualify a bounded articulated thumb/wrist range with native surfaces; where deformation folds the skin, use a joint-driven volume/corrective model with fixed bones rather than per-frame patches.',
   'Use explicitly assigned actual contact patches and full-surface/self-collision inequalities; distinguish source-observed contact evidence from optional hidden-thumb support.',
   'Only after a feasible front-hold asset exists, solve one shared source trajectory with bowl/head occlusion, surface grasp, forearm crop-entry and arm-pole continuity.',
   'Use source-time lighting states independently of any revised bowl depth or withdrawal distance.'],
 'claims_not_supported':['No feasible grasp, no source visual pass, no motion pass, no full video completion.',
   'No proof of impossibility for the source camera, head sphere, limb lengths, source staging or all possible FK poses.',
   'No approval to substitute a generic similar hold for the source pose.'],
 'provenance':{'native_sha256':r['native_runtime']['native_sha256'],
    'thumb_freeze_manifest_sha256':hashlib.sha256((ROOT.parent/'thumb_port_r06/freeze_manifest.json').read_bytes()).hexdigest(),
    'pose_sha256':hashlib.sha256((ROOT/'front_hold_pose.json').read_bytes()).hexdigest(),
    'receipt_sha256':hashlib.sha256((ROOT/'front_hold_receipt.json').read_bytes()).hexdigest(),
    'source_lighting':'../cup_light_timeline/cup_light_timeline.py'}}
(ROOT/'method_decision.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'status':summary['status'],'objective_evaluations':summary['actual_objective_evaluations'],
    'sides':summary['sides']},indent=2))
