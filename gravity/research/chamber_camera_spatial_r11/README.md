# Downward chamber: one bounded spatial-camera continuation

The retained timing-only solve still had a 43.27px maximum residual on held-out
static room observations. Exact source frames8266,8280,8285,8289,8305 were
inspected privately. The major wall/bolt/shelf tracks remain on the same visible
details; the right panel's weak texture and frame-edge tracks remain uncertain.

This candidate keeps the room landmarks,28mm lens,zero filmback,rig,stance and
actor fixed. It changes five spatial camera keys after the unchanged first
state, with a weak bounded physical prior and continuous zero-end-velocity
interpolation. The same numerical holdout split is retained.

The single100-evaluation attempt lowered held-out RMS11.50→6.61px and maximum
43.27→23.08px. It reached its evaluation budget without converging. The camera
also develops a late lateral excursion where only four background landmarks
remain visible. It is **not accepted for scene construction or production**.
Adding more camera keys or iterations without new constraints is not the next
step. The poorly constrained panel/edge correspondences and late camera gauge
need independent evidence from native floor directions/basin and body contact.
The old actor fit must not be combined with this candidate automatically.

`fit_spatial_path.py` reproduces the bounded test; `spatial_path_receipt.json`
contains all input hashes, residuals and controls. No renderer consumes source
pixels. No Blender scene or image was rendered and no G1/G2/G3 gate passed.
