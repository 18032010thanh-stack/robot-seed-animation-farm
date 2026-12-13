# CUP R10D construction and causal control evidence

**Preserve for diagnosis. Do not promote to production or render canary.**

The V1 constructor now uses a transported wrist frame, a discrete ordered palm chart, explicit MCP/thenar port correspondence and continuous digit sections. One changed resting-thumb direction removes the previous 96° reversal while retaining all three nominal thumb lengths. No camera, actor-root, bowl-scale, shared head model or source image input was changed.

F7969 has zero raw/subdivided self-crossings, but the animated control path still fails at F7962/F7975 and has inter-object intersections. The frozen candidate uses 10 new native skin/nail objects and 30,420 vertices. The three-key saved native scene replays correctly; replay is not contact or visual approval.

Read **CAUSAL_REPORT.md** first. It records 82 fresh neutral constructions over all 41 source root transforms, one-control and interacting-control ablations, and the independent actual-link audit. The key finding is that the old contact controls independently move the MCP roots and can stretch an individual link to 1.966 times its declared length. The required continuation is a rigid-palm, fixed-link articulated grasp solve with shared contact ordering and temporal regularization.

## Files

| File | Purpose |
|---|---|
| `family.py`, `profile.py`, `sweep.py` | Isolated candidate constructor and rejected contact control path |
| `stages_7969_valid.json` | Zero-self-crossing key, before/after subdivision |
| `check_native.py` | Raw/subdivision/contact/native save-replay checks |
| `experiments/09_risk_snapshot/native_receipt.json` | Failed three-key animated proof; exact saved scene hash |
| `diagnose_controls.py` | Isolated additional-control ablations |
| `causal_receipt.json`, `interaction_receipt.json` | Individual and interacting control results |
| `control_inputs.json`, `interaction_inputs.json` | Reproducible geometry control inputs for the ablations |
| `check_neutral_rebuild.py`, `neutral_fresh_41.json` | 82 fresh fixed-anatomy builds; zero self-crossings |
| `audit_link_lengths.py`, `link_length_audit.json` | Actual posed link lengths and unreachable fixed endpoints |
| `experiments/` | Preserved unsuccessful construction variants and exact family sources |
| `FREEZE_ALLOWLIST.json` | Hash list for preservation, explicitly not runtime authorization |

The earlier 35-file `cup_grasp_r10c` freeze and five-file `cup_contact_reassessment_r10d` diagnosis remain unchanged. All local operations were geometry construction, measurement or save/reload. Actual images and motion must be rendered on GitHub after valid geometry is established.

The next control-model work belongs in a separate candidate directory, leaving this evidence immutable. G1/G2/G3 remain false.
