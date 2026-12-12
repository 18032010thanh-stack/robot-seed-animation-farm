# Source timing audit: frames 8058–8117

Status: observed source timing, **not a render or motion PASS**. Frame IDs are
zero-based at 30 fps; timestamp is `frame / 30`. Source:
`sediment://file_00000000930881f5a09d639e9b853288`.

Method: Video Tool overview every 6 frames in 268.6–270.6s, followed by adjacent
30 fps source frames 8065–8075,8083–8097 and8113–8117. Critical frames were read
again at native 1920×1080. No source image is used by the renderer. This is
frame-sequence inspection; no audio or normal-speed comparison pass was done.

## Face

| Event | Observed source frames | Consequence |
|---|---|---|
| Pained pant, raised inner brows, open mouth, cheeks and two sweat drops |8058–8067|Early head state remains active.|
| Eye transition precedes mouth switch |8068–8069|Pupils/lids change toward the angry shape while the open mouth and pained brows persist. A whole-face instant switch misses this small lead.|
| First clenched-teeth mouth and angry brows |8070 exactly;8069 still open mouth|`pant <=8069` is correct for the mouth.|
| Vein begins as a small red spot |8070–8071; absent8069|A vein onset at 8077 would be late.|
| Fully formed four-lobed red vein |8072 onward, including8117|Do not remove the vein when the late pant returns.|
| Cheeks and reduced temple sweat still visible during early grit |8070–8071|These marks do not disappear on the8070 mouth switch. The large drop has shrunk and the smaller drop is no longer prominent.|
| Early cheeks/sweat no longer visibly present |8072 exactly, compared with8071|Do not retain the full sweat pair through 8081.|
| Relaxation before late pant |By8112–8115|Lids are more horizontal/half-lidded; brows relax somewhat, but teeth remain visible. Exact onset of this eyelid transition is only bounded after 8106 and by 8112.|
| First late open-mouth pant, flat brows and tiny residual sweat |8116 exactly;8115 still teeth|`pant >=8108` is 8 frames early. The late open mouth starts 270.533333s.|

The tiny late drop near design coordinate (498,194) is visible in 8116–8117.
This corrects `rise_keyposes.json`, whose initial 8117 sweat list was empty.
Its presence does not justify drawing the early large pair at these frames.

## Chalk reveal

The effect consists of moving white particles that collect into drawn
contours. Uniform opacity applied to already-complete bones misses both the
particle phase and the uneven contour formation.

| Phase | Source frame evidence |
|---|---|
| No recognizable white chalk overlay |8070. Tiny background/cloth marks should not be mistaken for complete contours.|
| First sparse particle onset |Bound8071–8072. A few faint flecks are visible8071; the small cloud is clear8072.|
| Particle cloud increases across the seat, near arm and torso |8073–8084. By8082–8084 it also rises into the gap between the window and head.|
| First recognizable bone segments |8085;8084 remains predominantly separate particles. Small curved pieces and the right end of the long bone appear first.|
| Bone contours accumulate |8086–8091. The long shaft extends toward screen-left; the short bone, joint circle and long-bone left end fill in amidst particles. These appear concurrently, not as a single sequential whole-bone fade.|
| Bones are essentially connected |By8092; confirmed at native resolution. Preserve porous chalk edges, rather than treating their small holes as incomplete drawing.|
| First label stroke |8090 exactly: one diagonal of the x.8089 has the particle cloud but no clear solid glyph.|
| x completes |By8092.|
| 5 draws |8093–8095: top/upper segments first, lower bowl follows.|
| 0 draws |Begins about8095; nearly complete8097, complete by8098. Completion bound8097–8098 because the last tiny upper-right gap is close to the chalk texture.|
| Arrow shafts |Dotted vertical trails8090–8092; continuous upper shafts8093, elongating downward through8095.|
| Arrowheads |Appear after the shafts, becoming complete8097–8098. Both arrows are present.|
| Completed overlay remains |8098–8117, with the character settling beneath it.|

The full label and both complete arrows must therefore not pop on at 8090.
The existing bones fade 8083–8091 also starts before recognizable contours
and omits the earlier particle buildup.

## Additional observed movement

Thin pale vertical pressure/vibration ticks briefly appear alongside the
loaded feet. They are absent in 8100, visible in 8106 and still faintly visible
in 8112–8113; absent by 8115. Onset is bounded 8101–8106 and disappearance
8114–8115. These bounds are sufficient to reject omitting the effect, but do
not establish an exact individual tick lifetime.

This audit covers only 8058–8117. It does not establish 8118 as a camera cut or
claim anything about the remainder of the reference sequence.
