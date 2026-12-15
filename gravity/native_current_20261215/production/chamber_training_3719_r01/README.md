# Native training F3719–3899 — candidate HOLD

The source is immutable after SOURCE_FREEZE.json. Native Blender curves, meshes, shader math and keyed transforms only. Reference frames are private QA material and are not loaded by this renderer.

## Rendering

Use entry.py with --frames CSV or a single inclusive a:b range, --out ABS, --width 1920 --height 1080 --samples 16 --save-native --no-denoise. Output F%06d.png and native scenes per unit. The receipt reports the actual backend and hashes the complete13-file closure. Frame3719–3899 scope is181frames at30fps.

## Shared APIs

Load art.py asH and environment.py asE, then E.attach(H). Design960×540 becomes native1920×1080. H.child(first,last,poses={frame:pose},placement=[(f,x,y,scale,degrees)],alpha_keys=None,quarter=False,name=...) supports stand,hips,kneel,bend and returns root,objects,head,feet_anchor=(480,478). H.head returns a native round head. H.pose expects design coordinates for a top-level group; after parenting, explicitly convert targets to that parent space. Child head keys after outer grouping must subtract208 from the designY passed to H.pose, because the feet pivot is(480,478).

E.room(first,last,lighting_keys=[(f,.78)],toy=True) returns root,gauge,floor,toy and landmarks. Place the room root using H.pose: its design pivot is(480,270). Base gauge is(525,184), floor rings(445,471), sun toy(527,463). E.gauge defaults to needle5, angle−139°. Later chalk shots change the pointer in a scoped helper without modifying these immutable files.

H.sun_toy returns root and objects; its flattened floor silhouette needs scaleY=.37×scale if retiming H.pose. The blue-cuff crop does not establish the person’s identity. Native stencil glyphs preserve1,5,9,46,100 andG without loading fonts or image labels.

## Actual QA

All181frames were rendered640×360 and directly viewed in10 chronological sheets. Seven selected finalHD frames were directly inspected; the two affected head-shadow frames3719 and3880 were rerendered after the clip correction. SOURCE_FREEZE references TRAINING181_ACTUAL_QA.json. The source’s explicit kneel/stand overlap was preserved, without substituting squats. Room paint, character anatomy/shading, human cuff perspective and precise camera motion remain HOLD. Full181HD delivery and review remain pending. No workflow success is a visual approval.
