# Native chamber chalk F3900–4199 — candidate HOLD

Three native units cover the exact300frames at30fps. Shot47 continues across4200; this folder owns through4199 only. Every production component is Blender geometry, curves, native shader math or native keyed motion. No source image/video is loaded, rasterized or used as a texture.

## Entry contract

`entry.py --frames CSV --out ABS --width 1920 --height 1080 --samples 16 --save-native --no-denoise`

Output is `F%06d.png`, per-unit native scenes and `CHALK_EXECUTION.json` with actual backend and complete source hashes. A single inclusive `a:b` range is also supported. Split production requests naturally into3900–4021 (122frames) and4022–4199 (178frames).

## Shared floor actor and room APIs

Load `art.py` asK. It provides K.H, K.E, K.A and K.D, importing the immutable training actor/room closure. All design coordinates are960×540, converted2× into native geometry.

`K.floor_child(first,last,poses={frame:pose},placement=[(f,x,y,scale,degrees)],name=...)` returns `root`, `objects`, `head`, `ground_contacts` and `pivot=(300,490)`. Poses are `plank`, `prone`, `all_fours` and `all_fours_low`. These use separately authored supported limbs; the final pose lowers the shoulders/head without sliding the grounded hands/knees. The source’s4078 prone→4079 all-fours change is a discrete cut under the dip.

`K.E.room(first,last,lighting_keys=[(f,.83)],toy=True)` returns the native room root/gauge/floor/toy. Place the room root with `K.A.pose`; room pivot is(480,270). Base gauge is(525,184). The room is a fixed authored perspective on camera-facing native geometry; it is not suitable for an arbitrary reverse camera without reauthoring. Its procedural paint islands remain unlike the source’s painterly wall.

`K.gauge_pointer(env['gauge'],[(frame,angle),...])` rotates only the needle and counterweight. Design angles are−139° for5,−98° for9,−5° for46. The native gauge helper itself remains unchanged and defaults to5. The chair unit holds5 and the jet unit holds9. After the all-fours cut, source4079–4081 still holds9; the needle rotates through−56°,−28°,−15°,−8° on4082–4085 and reaches46 at4086 as the light returns. The pose cut and gauge change are separate events.

## F4199 continuation

Room pose is `(394,255,1.2,0)`, warm strength `.83`. Child uses `all_fours_low` at `(274,500,1.06,0)`. The resulting design head center is approximately(199.8,350.5); hands stay around(221–255,500), knees around(264–306,500). Gauge points46. Toy center in this native view is approximately(450,487), about7pixels lower than the source; likeness remains HOLD.

The `K.SLED` dictionary is the final reclined/foreshortened schematic pose. `K.sled(4079,4199)` leaves the main diagram at design root `(480,270,1,0)` at4199; its keyed values then hold. Track remains fixed, aroundY446–470; the main body is a closed native path. Initial upright rider geometry is separately defined in `K.SLED_EARLY`; motion shifts mainly after4170, with explicit fading offset copies for trails. Do not stretch one static pose to fake the change in view.

For new-frame actors, call `floor_child` with the new first/last range so crease visibility remains active. Its details intentionally hide after the supplied lastframe. Add source-specific motion in a new scoped module; do not mutate this helper after its freeze manifest appears.

## Quality state

The candidate preserves global cuts, holds, contacts, diagram order and gauge changes. Human/child anatomy, cloth shading, toy likeness, painterly surface treatment, precise camera perspective and chalk shape/timing remain visual HOLD. A successful render is not visual approval. Exact reviewed frames and final source pins are recorded in the QA and freeze manifests after canaries and continuous preview are examined.

## Reviewed preview and correction

All300 R03 preview frames were examined in15 chronological contact sheets. R04 changes only the gauge timing at4079–4085; those7frames were rerendered and examined, with an additionalHD4082 canary. The final local review index explicitly retains each frame’s render-source hash:293R03frames plus7R04frames. This is bounded preview evidence, not a claim of fullHD approval.
