# Source-derived scene families and remaining production scope

## What is established

The source is a 1920×1080, 30 fps animated film with **26,754 video frames / 891.800 seconds**. All frame numbers in this analysis are zero-based. An interval `[a, b)` includes frame `a` and excludes `b`.

The independent analysis decoded every source frame for change metrics and visually inspected all **692 initial change peaks** using before/at/+5-frame triplets. It produced:

- **540 visually verified hard-cut boundaries**, plus the verified transition to black at frame **26,565**.
- **568 reviewed timeline segments** covering `[0, 26754)` without gaps or overlaps. These are timeline segments, not a certified final shot count: the opening includes explicit short transitions, and later effect candidates remain separate.
- **668 candidate spans**, preserving rejected motion peaks and continuous camera moves for audit.
- **18 later transitions whose precise onset/end remains unresolved:** 16 graphic-flash events and 2 dust/glare-concealed changes.
- A final black tail of **189 frames / 6.300 seconds**, beginning at **885.500 seconds**.

The detector threshold can miss low-contrast edits and closely spaced changes inside a local peak neighborhood. The map is a substantially reviewed source conform with explicit remaining uncertainty. It does not establish that any reconstruction is complete. Audio, dialogue, music and sound-effect timing have not been analyzed.

Source SHA-256: `5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04`.

## Files to use

| File | Purpose |
|---|---|
| `full_film_reviewed_edl.json` / `.csv` | Main contiguous timeline with per-segment environment, actors/props, visual description and verification status. Rejected motion is attached as intra-segment events. |
| `full_film_candidate_edl.json` / `.csv` | Audit partition retaining all later original candidate boundaries and their accepted/rejected classifications. |
| `opening_180s_verified_edl.json` / `.csv` | More detailed opening study: 122 segments, 113 hard-cut boundaries and separately described transition edges. |
| `verified_cut_boundaries.json` | The exact first frame after each visually verified cut, including the black-tail cut. |
| `unresolved_transition_candidates.json` | The 18 remaining graphic or concealed transition events requiring consecutive-frame edge review. |
| `edl_integrity_audit.json` | Sequential metric rows, positive durations, gap/overlap checks, evidence-file availability and black-tail checks. |
| `remaining_candidate_review.json` | All 546 later candidate decisions and their contact-sheet evidence. |

The source JPEGs and contact sheets are analysis evidence. They are not production image replacements.

## Chronological scene scope

The following are editorial grouping boundaries chosen at source edit locations. They organize production scope and do not replace the finer EDL.

| Source frames `[in, out)` | Seconds | Narrative and visual work |
|---|---:|---|
| 0–2449 | 0.000–81.633 | Stadium introduction, barbell and cuff demonstrations, rain-wet track, exercise tests, ranking board and competitor introductions. |
| 2449–3326 | 81.633–110.867 | Academy gateway confrontation, pushing and punch attempt, crowds filming, departure through the gate. |
| 3326–3450 | 110.867–115.000 | Weighted feet climbing an irregular bamboo staircase; transition into the cottage landscape. |
| 3450–6984 | 115.000–232.800 | Intact cottage and elder, physical comedy, hand/finger demonstrations, monolith, glowing arcs and skeletal diagrams, dog introduction and deepening dusk. |
| 6984–10723 | 232.800–357.433 | Moonlit bamboo approach, cottage ignition and fire, bedroom-window insert, elder/athlete confrontations, dog rescue, handgun and extreme-eye inserts, retreat down the steps. |
| 10723–12842 | 357.433–428.067 | Grey dawn return with gift, burned compound, elder/dog discovery, tear and hand inserts, gold-band clues and flashbacks, resolve at the monolith. |
| 12842–13919 | 428.067–463.967 | Training begins beside ruins; countdown, changing time of day, injured palms, anatomical diagrams, exhausted figure and dog. |
| 13919–14625 | 463.967–487.500 | Intact locker corridor, athlete/student reactions, locker labels and emblem, school facade and 9-day finals sign. |
| 14625–16683 | 487.500–556.100 | Five-day-to-today training montage, dog and finger lesson recall, progressive monolith damage, final break and sunset departure. |
| 16683–17712 | 556.100–590.400 | Finals establishment, banner, sports recap, freight-train pulling setup, bodybuilder result and podium. |
| 17712–19164 | 590.400–638.800 | Round figure pulls the train, counts rise to 12, crowd and official reactions, scoreboard/award relief, podium clue and school-entry inserts. |
| 19164–19909 | 638.800–663.633 | Security guards approach and are displaced; reaction close-ups; confrontation resumes near the podium. |
| 19909–21496 | 663.633–716.533 | Bodybuilder and round figure, repeated barbell/cuff motifs, pointed-bar manipulation, wall impact, crowd reactions and damaged field. |
| 21496–22951 | 716.533–765.033 | Tall athlete's grapple and clock vignette, throw, cuff release and stadium shockwave, slowed movement and blond runner's escape. |
| 22951–24183 | 765.033–806.100 | Javelin catch, ankle-cuff release, charging athlete caught and spun, 98-meter field graphic, running/weighted-foot montage and suspended debris. |
| 24183–24759 | 806.100–825.300 | Long ground trench reaches the school, startled runner, overhead field, yellow scoreboard and school facade collapse. |
| 24759–26565 | 825.300–885.500 | Ruined locker corridor, crawling and broken glass, gun retrieval, caught projectiles, memory insert, pleading reactions and final punch into camera. |
| 26565–26754 | 885.500–891.800 | Full black tail. |

## Reusable environment families

These totals are the reviewed EDL's dominant-environment labels, including transition segments and flashbacks. They measure source scope, not completed production coverage.

| Family | Reviewed segments | Source time assigned |
|---|---:|---:|
| Stadium and field events | 236 | 324.767 s |
| Cottage compound, fire, ruins and training | 201 | 353.133 s |
| School facade, scoreboard, gate and road | 41 | 57.400 s |
| Bamboo paths and forest | 31 | 50.633 s |
| Locker corridor and ruins | 51 | 79.533 s |
| Bedroom and window | 3 | 10.767 s |
| Separate diagram/graphic space | 4 | 9.267 s |
| Black tail | 1 | 6.300 s |

### 1. Stadium complex

A shared stadium should support the field, oval red track, densely occupied blue/grey stands, colored event banners, beige perimeter wall, blue digital boards, school backdrop and varied equipment. The source repeatedly changes the camera from very high overview to turf-level wide, long-lens character portrait, and extreme prop insert. The opening's rain-grey, reflective setting and the finals' bright blue sky require distinct lighting and surface states.

Reusable sub-scenes include the bowed exercise bar and blue supports, javelin/measuring-pole area, barbell rack, podium, start-line/reaction timer, field-distance text, and freight-train pulling track. The train sequence adds tall dark wagons, ladders, wheels, undercarriages, couplings, heavy chains, an emblem panel, yellow-front locomotive, finish markings and checkered flags. Their scale relative to the small figure is central to the composition.

Stadium damage is a progressive state: cracked digital board, scattered bar fragments, broken turf rings, a long trench, suspended debris and impact marks on the beige wall. Several source shots revisit a previous visual motif with different character positions and later damage. These should be scheduled by their actual source frames, not by assuming the earlier shot's timing repeats.

### 2. School facade, ranking board and gateway

The school facade is a substantial red-brick building with repeated pale window surrounds, roof dormers, a central pediment, green entry doors, broad steps and a small cupola. The yellow ranking board has specific row text and sporting pictograms; its content changes repeatedly. Close and reflected views make its spacing, letter style and perspective important.

The gateway is a different setting: red-brick piers with pale caps, a curved CALDER ACADEMY sign, iron fencing, trees, wet cobblestones, puddles and a close line of students with umbrellas and phones. It is the location of the pushing and failed punch sequence.

The late collapse requires the school in damaged and partially destroyed states, including yellow board tiles, detached blue/green doors, red bricks, floor slabs, roof pieces, exposed interior rooms and dust. The figure walks through the collapsing entry while the geometry is moving around him.

### 3. Bamboo paths and forest

The climb uses irregular mauve-grey stone steps, mossy embankments and dense vertical bamboo, with strong converging perspective. Weighted boots and a carried beige bag are often the dominant foreground objects. The same broader family appears at sunset, in dark moonlight, and in grey dawn. Night compositions use deep blue shadows, wet ground and isolated pale light on the path.

### 4. Cottage compound

This is the other major reusable set. Required elements include a timber-and-plaster cottage, low mossy roof, warm lattice/sliding doors, raised wooden porch, lanterns, containers, bedding, food tray and scroll. The yard includes raked earth, bamboo, a pink blossom tree, roofed stone well with bucket, crater, distant hills and a very large upright stone monolith.

The compound has several major visual states: intact sunset; intact dusk/night; actively burning; charred ruins in grey dawn; ruins under changing training light; monolith progressively cracked; monolith shattered into large blocks. The tree also changes from flowering to blackened and bare. These states occupy hundreds of seconds and must remain recognizable from many angles.

Fire needs animated flames, dark curling smoke, sparks, orange light on faces and moving silhouettes through the lattice doors. The ruined state changes the entire background silhouette and ground dressing. Training adds countdown plaques, repeated impact marks, water-barrel hand inserts and anatomical overlays.

### 5. Bedroom and window

A small blue-toned room contains an open window or shutter, pale curtain, wooden floor and simple boards/easel-like shapes. The window frames layered rooftops and a dark mountain with a small orange glow. Although brief, this family establishes a distinct location and cannot be replaced by a cottage view.

### 6. Locker corridor

The intact version has long rows of grey vented lockers, labels such as YOU and SPRINTER, an emblem door, pale tiled floor, wall stripe, bright windows, corridor depth and a bench of students. The later version retains the lockers while surrounding masonry, roof and floor have been destroyed. Warm haze, hard window-grid shadows, broken picture glass, bricks and scattered metal/projectiles dominate the final confrontation.

### 7. Graphic and insert spaces

The film repeatedly uses nearly abstract visuals: black/cream impact polarity frames, radial speed lines, a red circular clock vignette, white chalk diagrams, skeletal/X-ray limb diagrams, giant eye reflections, bright flashes and suspended projectiles. These require their own timing and camera treatment. Some are only one to three source frames long. The current unresolved-transition file records the later effects whose precise edge frames still need checking.

## Character and pose scope

| Character family | Stable design features and required pose range |
|---|---|
| Round weighted figure | Oversized pale round head with a single curled hair stroke, dark outline, large expressive eyes, yellow tank, navy trousers, heavy dark cuffs and later red waist sash. Needs walking under weight, stairs, bending to buckles, fatigue, tears, many eye/mouth/brow variants, tiny finger gestures, kneeling, training punches, chain hauling, catches, grapples, spins, projectile handling and extreme fist foreshortening. Close hands and cuffs recur throughout. |
| Red-haired bodybuilder | Very broad tan body, red/brown hair and beard, blue athletic outfit, dark belt, white shoes and broad gold wrist band; dark outer clothing in the night sequence. Needs barbell swings/lifts, broken-bar reactions, failed pushes, failed punch, kneeling injury, train pull, podium gestures and frightened face inserts. |
| Blond runner | Tall swept blond hair, pale freckled face, light blue eyes, red-and-white sports top, dark trousers and gold-trimmed shoes. Needs high-speed running and foot inserts, locker reactions, handgun poses, crawling, pleading, close eye reflections and costume/condition changes during the night and final scenes. |
| Very tall dark-haired athlete | Long slender limbs, black hair falling across the face, mint/teal tank and dark shorts, plus night outerwear. Needs one-arm bar reach, standing scale comparisons, rear grapple, being carried/thrown and prone ground poses. |
| Dark-skinned athlete | Close-cropped head, asymmetrical pale/green athletic top, green trousers and light shoes; night outerwear. Needs javelin preparation/follow-through, charging, horizontal spinning and airborne poses. |
| Elder | Short tan elderly man, small topknot, oversized white brows, layered blue robes with pink patches, sash and pale inner/apron garment. Needs seated conversation, expressive close face, tiny hand/finger demonstrations, grapples/throws, carrying the dog, running, and the later ground-level aftermath inserts. |
| Dog | Scruffy brown-and-black coat, alert ears and distinctive mottled silhouette. Needs sitting, lying over an arm, walking, jumping, standing over the round figure, holding the small sign and subtle head reactions. |
| Officials and guards | Several caps/uniforms, clipboard and stopwatch poses, starter pistol, measuring reel and ropes; two black-uniformed guards need grabbing/staggering/airborne reactions. |
| Audience and students | Repeated identifiable front-row students plus large-scale audience variety; umbrella holding, phones, pointing chains, cheers, open mouths and startled reactions. Wide crowds and close reaction groups need different levels of detail. |

## Material and visual-language requirements

High similarity depends on the specific drawing shapes and crop in each source shot. The source combines heavy dark outlines, pale lavender character shadows, limited cel-like value regions, painterly environmental texture, worn metal, atmospheric haze and selectively blurred backgrounds. It is not uniformly flat vector color: the metal cuffs, plate surfaces, red track, wet reflections and building facade contain irregular texture and wear.

The main recurring prop families are the embossed 1000 LB wrist/ankle cuffs and latches; large plated barbells and bent/broken shafts; the gold segmented wrist band and small fragment; beige emblem bag; javelin; measuring reel; scoreboards and signs; train chain/harness; gift box; scroll; buckets; handgun and small brass-colored projectiles. Close inserts make their proportions, text placement, edge shading and hand contact important.

Camera/action work includes abrupt cuts, hard reframes, fast pans, rapid zooms, focus shifts, low foreshortened views, extreme eyes, overhead fields, subjective inserts and match cuts between time periods. Single-frame resemblance does not verify any of those motions. Frame-accurate timing is also needed for the impact flashes, dropped weights, bar deformation, character contact and progressive set damage.

## What the present analysis cannot mark complete

The EDL is now useful for planning and conforming the whole film. The production work still has to establish shot geometry, character drawings/rigs, poses, props, light, textures, effects and animation for the reviewed timeline, then render and compare representative frames and motion within each source shot. Three reviewed PNGs provide evidence about three instants only. They do not establish coverage of the remaining timeline, consistency across cuts, dialogue synchronization, final resolution of all output, or a finished full-film render.

The necessary next analysis cleanup is bounded: resolve the 18 listed later transition edges with consecutive-frame inspection, and perform a lower-contrast/missed-cut pass before calling the EDL a final conform. Production QA must remain separate from this source-analysis audit.
