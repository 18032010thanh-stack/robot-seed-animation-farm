# Frozen combined R06 handoff

This supersedes the initial hand-only integration status in README.md. The earlier hand evidence and hand_only_manifest.json are preserved as provenance.

Copy only the four code files listed with exact SHA256 values in manifest.json. Preserve the current main cup_fx.py, cup_lighting.py, build_volume.py and all other modules. The private directory began as an R05 dependency snapshot and must not replace the main directory wholesale.

The combined actor now builds the hand port cages, one shared torso-neck cage, and a rest-anchored garment neckline/binder. GravityTorsoSkin and GravityNeck are replaced in all actor object/topology registries by GravityTorsoNeck. The new torso-neck object is excluded from inflated outlines. Existing head/face/pose/camera/stage interfaces are unchanged.

## Receipt integration

`actor['structure_metrics']['surface_revision']` records the four code SHA256 values computed from the files actually executed, neck-cage dimensions/topology, neckline correction magnitude, and explicit visual/contact status. `actor['surface_receipts']` carries the full neck and neckline binding receipts plus source hashes.

## One combined build result

`combined_build_only.json`: Blender4.3.2; build and five poses completed in2.47s. All58 bone names/parents retained; rest matrices/endpoints agree with the serialized actual R05 blend within1.49e-7; no pose-function AST changes. Actor registries are unique and complete. Hand/neck weights sum to1 within4.1e-8. The five poses cup7954/7969/7994 and rise8058/8117 produce constant evaluated topology, finite coordinates and zero zero-area faces for both arms/hands, torso-neck, shirt and neckline binder.

The previous isolated hand contact residuals remain; this integration deliberately did not alter articulation. The neck helper's sampled visibility qualification is in ../r06_neck_candidate/neck_anchor_qualification.json. Its anchoring resolved the sampled front-visible crossings, but includes substantial posed neckline projection changes. Those must be judged by actual source-aligned images, not inferred from structural validity.

## Actual review gate

Ready for root's integrated driver build and GitHub risk keys7954,7969,8058,8117. No local render or saved blend was performed. This is a build contract PASS with actual image quality, source likeness, grasp/contact and continuous-motion approval still open.
