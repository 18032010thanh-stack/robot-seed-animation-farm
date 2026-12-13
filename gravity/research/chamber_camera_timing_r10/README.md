# Retained chamber camera: bounded timing diagnosis

This carries out the next causal test explicitly left open in the preserved
`chamber_downward_path_candidate` research. It does not restart the approved
specification or enable a new production route. Scope remains F8266–F8315.

The former actor trial preserved planted ankles but missed source room points
by roughly 73–85 px during the transition. Changing leg length or sliding feet
would compensate for a shared projection error. This probe keeps all three
camera spatial states, the 28 mm lens, sensor, world landmarks, room, stance,
rig and actor controls unchanged and fits only three monotone timing controls.
It retains the existing early hold, middle spatial key and settled-camera hold.
No Blender scene or image is built or rendered.

Run `python3 gravity/research/chamber_camera_timing_r10/probe_timing.py`.
The checked inputs are hashed in the result. The fit uses existing static-room
tracking coordinates with correlation at least 0.70. Odd frames, F8292 and the
whole shelf-left landmark track are excluded from the timing fit. These points
were present in earlier research; their independence is numerical, not an
assertion that the source images had never been seen.

The bounded solver converged in 12 evaluations. Fit RMS changed from 29.14 to
11.05 px; numerical-holdout RMS changed from 32.44 to 11.50 px. Holdout maximum
remains 43.27 px. This is a clear causal improvement, but the camera is not
solved and no visual/motion gate has passed.

The separate `spatial_path_lower_bound.json` then minimizes distance along the
same spatial camera path independently at each frame. This diagnostic uses
all available observations, including held-out points; it does not create
runtime camera keys or refit the frozen three-control result. Even that less
restricted search leaves up to 40.90 px at F8289 under the existing tracker
observations. Thus adding more timing keys alone cannot explain every current
residual. The retained bound-hitting spatial path, track reliability near the
image boundary, or both still require direct source assessment.

Do not combine this camera timing with the previous fitted actor path and
declare it correct: some old actor controls compensate for the old camera.
The next causal investigation should inspect the largest static-room residuals
and their tracks before changing spatial camera parameters, then re-evaluate
actor depth-branch continuity under a selected camera. This research does not
alter the active RISE motion render, CUP, OFFICE or any production gate.
