# R04 hero-neck shot — independent visual QA

**Decision: the principal push-in and expression broadly match, but the shot remains an unapproved art/secondary-motion pilot.** No gross grip separation, disappearing head contour or sudden pose break was observed in the 25 reviewed exposures. The most important remaining discrepancies are missing moving debris, neck drawing, and depth/focus treatment.

## Scope

- Native preview: `/tmp/pip_weights_independent/github_r04/hero_neck/preview.mp4`, 1920 × 1080, 30 fps, 25 frames, 0.833333 seconds. Video Tool reference: `sediment://file_00000000989c8206ba666629555ac67f`.
- Authorized raw source: `/workspace/scratch/2d1fcf148e37/independent_weights/input/reference.mp4`. Video Tool reference: `sediment://file_0000000032fc8206a4feff07fe2a6916`.
- Exact range: **source [283, 308)**. Native frame `p` maps to source `283 + p`; source seconds are `frame / 30`, preview seconds `(frame − 283) / 30`.
- Direct, bounded, frames-only Video Tool comparison. **Every native/source exposure 283–307 was visually inspected**, using 360-pixel image height for consecutive windows and 480 for the principal stills. Source 308 was also directly inspected to confirm the following cuff-shot cut.
- No source code, prior reports or external-AI experiment assets were read. No code or scene files were edited. This is visual QA of the authorized current-team render; it does not repeat technical replay tests or approve full-resolution microdetail or any other shot.

## What is working

The round head, stern brows/eyes, closed horizontal mouth, pale face with a warm left rim and gray right shadow, neck, gold collar, left-hand grip and upright shaft are recognizable and broadly aligned. The head grows continuously toward the camera over the range, with no obvious freeze or large timing jump in the inspected sequence. The source's principal head/face action is much closer here than in the separately reviewed R04 wide shot.

The near hand remains visibly wrapped around the shaft. This review found no clear air gap or loss of grip across the sequence at the inspected resolution. The native preview ends at source307; the raw source changes to the cuff close-up at source308 (10.266667 seconds), so the supplied range ends at the observed shot boundary.

## Remaining findings

### H01 — P1: visible flying debris is missing or follows the wrong placement

**Evidence:** all exposures 283–298, especially 283/284–289/290–295; small fragments remain relevant through 307.

The source contains conspicuous white, outlined, rotating pieces above and to the left of the head, including pieces crossing the building/sky and the upper head boundary. The native sequence omits these pieces. The source also has small dark/lavender fragments beside the neck and a farther fragment to the right. The preview omits the close neck fragments, and its isolated right-side fragment has a different position and downward path. Small light motes differ in placement and appearance as well.

These elements are part of the shot's visible motion, so matching the head push-in alone does not reproduce the sequence.

**Repair:** author the observed white pieces with their translation, rotation, changing face exposure and occlusion at the head edge. Match the small near-neck fragments separately. Use direct source samples for each piece rather than duplicating a generic particle path. Do not imply a source material or physical cause beyond what is visible.

### H02 — P1: missing depth blur and local light haze flatten the image

**Evidence:** 283/289/295/307 and all consecutive windows.

The source building, scoreboard, stands and trees are visibly soft behind the character. The close foreground hand and shaft also have a softer focus than the face. The native background and grip are sharply outlined, with crisp, schematic window/crowd detail, so they compete with the face and change the depth relationship. The source has a diffuse pale glow/haze at the left neck/shoulder and around drifting light flecks. The native warm rim is a clean flat shape with much less surrounding glow.

**Repair:** match focus by depth/layer: preserve the important face and neck contours while softening the source-soft foreground/background regions. Recreate the localized light treatment at the left neck/shoulder. A uniform blur of the whole image would not reproduce the source focus relationship.

### H03 — P1: the neck band, channels and shoulder/collar contours are simplified

**Evidence:** 283/289/295 and the lower portion of 299–307.

The source neck contains irregular layered gray marks, thin curved parallel contours, small stippled marks, and an asymmetric transition into the shoulders. The native gray band is a cleaner, repeated jagged stripe; its lower curved contours form a more regular V-like arrangement. The source's narrow channels, highlight edges and irregular throat/neck surface are not reproduced closely. The shoulder slope, collar edge and adjoining shadow shapes also differ while they remain visible early in the push-in.

**Repair:** match the actual visible neck contour and its internal marks at 283/289/295, then verify that these features stay attached and are cropped correctly as the camera moves in. Keep the subtle source asymmetry and irregular edges; do not substitute a uniform decorative band.

### H04 — P2: modest head/feature alignment and shadow-shape differences remain

**Evidence:** 283/289/295/307.

The principal framing is close, but the native starting head is slightly taller/differently rounded, and the eyebrows/eyes/mouth sit modestly lower in the early and final comparisons. The head's warm left highlight and right shadow have different boundary curves and widths. The top tuft/cropping also differs slightly during the early push-in. These are smaller errors than the missing debris and focus treatment, but they remain visible in aligned stills.

**Repair:** compare outer head, eye line, mouth line and shadow boundaries at the first/middle/final exposures. Preserve the already-close overall scale trajectory and expression while refining the contours. This report does not provide calibrated pixel residuals for these small offsets.

### H05 — P2: foreground grip/shaft drawing needs source-specific planes

**Evidence:** 283/289/295/307.

The hand/shaft relationship is coherent, but the native thumb and finger folds use broader, simpler flat planes. The source has different fingertip/knuckle overlap, a more specific large purple shadow, and softer edges. The shaft highlight and dark side-plane widths also differ. Some of the perceived mismatch will reduce with correct focus treatment, but contour and shading differences remain.

**Repair:** refine the hand contour and major shadow planes first, then apply the matching foreground softness. Recheck actual grasp overlap throughout the 25-frame push-in; do not treat a similar endpoint as proof of every contact exposure.

## Suggested gate

Prioritize H01–H03, preserve the generally successful principal head movement, then refine H04/H05. After edits, replay the saved native animation and inspect all 25 aligned exposures again, with higher-resolution checks for the neck and grip. No whole-film approval follows from this bounded review.

Authorship: independent cuff-art agent, reviewing the expressly authorized current-team R04 rendered hero-neck shot directly against the raw source. No code edits.
