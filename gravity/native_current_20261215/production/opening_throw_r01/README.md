# Opening throw and wave — native candidate R05

Scope: global frames 429–510, 1920×1080, 30 fps. Four native shots cover the wave beside fractured glass, a camera-lens reflection, the airborne pair, and release of the receiver. `entry.py` reads no reference media or image textures. The frozen rooftop and necklift modules supply native geometry constructors and semantic figure parts.

The continuous 82-frame 960 preview was viewed, followed by all corrected lift keys 450–454 at 1080 and all corrected frames 486–510 at 960. Full-resolution canaries cover all four shots. Repairs keep the hand joined through 451–453, maintain shoulder contact through 494, and remove a departing-body wedge at 509–510.

The source is a candidate with G1/G2/G3 HOLD. Likeness, cloth/muscle detail, hand anatomy, glass and city perspective, lens optics and exact source timing remain unapproved. A successful render is not visual approval. Private source comparisons and actual QA stay outside the repository.

CLI: `blender -b -t 2 --python gravity/production/opening_throw_r01/entry.py -- --frames 429:510 --out ABS --width 1920 --height 1080 --samples 16 --save-native --no-denoise`. Outputs use `F%06d.png`, editable per-shot native blends, and a receipt with actual backend and source hashes.

Do not mutate this source or its frozen dependencies during the GitHub batch. Exact closure is in `SOURCE_FREEZE.json`.
