# Frontal window — actual F8397 review

**Not promoted; wait for F8376 before a revision.** The exact source/native
board shows the intended frontal scene and late open-mouth event, but
character contour ownership and source styling still need substantive work.
The frozen candidate remains unchanged.

Evidence: run 49237047838, commit
`8da4175a18efa79fa912720bf4b4ac64819158a6`, artifact 16730468638, ZIP SHA
`4ddb781fe6aabf7352ab8680bc0fc35feb5b7ce1b5b1fd72be9bfbd9b288d86f`.
Actual PNG SHA:
`a6ec4f33e25592dce7f429c50962cfaece32dd068ea3e95ab5760309a8243676`.
Root verified the archive/source/native bindings. The source ID is
`489c7d1c0ab089e94f00ecd38a409f4bcabfaeb42249b130e71b2eedbf64ac24`.

## Direct visual findings

The true frontal child/window crop, round head, tired eyes, open mouth,
clavicles, 100G shirt, glass reflections and partial mop foreground are
present. There is no earlier window actual baseline, so this is content
coverage rather than a claimed quality gain over an earlier render.

**P0 — shoulder/neck/collar and sleeve shape.** The native near shoulder has
a long flat cap and hard step into the neck; the far collar/shoulder has a
pinched dark junction. The source has a continuous curved shoulder return
and more shaped sleeves. Native arms remain broad strips with strong white
edge streaks. The separate closed neck, shirt and sleeve contours overlap
at slightly different anchors in `art.py`. The next repair should unify
their visible boundaries and author the actual frontal profiles; exposure
or outline opacity is not the cause to target.

**P1 — expression.** The native brows arch more than the source's flatter
late brows. Its bright eye highlights are complete circles; the source
highlights are small crescents partly hidden by the upper lids. The code
draws those highlight ellipses after the lids without a lid clip, consistent
with the observed difference. The tired/open-mouth event is present, but
its facial reading is not yet the same.

**P1 — clothing and stage detail.** The native 100G stencil is thin and faint
against the heavier source stems. Glass streaks are harder and brighter,
with a different lower sweep. The source frame/glass tint, wall wear, pipe
detail and floor cracks are more irregular. The native mop cap is a rounded
purple glossy dome where the source shows a flatter worn top.

Preserve the existing head/camera/mop anchors while examining these shared
causes across both endpoint actuals. No window correction was made during
this review. **G1/G2/G3 remain false; approved frames: 0.**
