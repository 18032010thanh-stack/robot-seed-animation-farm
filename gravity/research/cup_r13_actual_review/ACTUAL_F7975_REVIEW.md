# CUP R13 actual F7975 — hand component remains rejected

The verified GitHub image shows two local gains and a clear new failure. It is not an approved hand upgrade, and it must not be merged automatically with the separate bowl or support candidates.

## Direct source / R12 / R13 comparison

| Feature | Exact source | R12 actual | R13 actual and decision |
|---|---|---|---|
| Near/far hand identity | Different finger heights, tilt and palm silhouettes | Two similar, broad mitten drawings | More distinct top silhouettes; retain the design intent only |
| Finger-separator length | Lines terminate around the finger-to-palm region; bloom adds uncertainty | Shorter lines, closer to the source termination height at this key | Lines extend roughly40–50px farther into the palms; reject this proportion change |
| Screen-left wrist | Skin, thumb-side fold and oblique forearm are one visible junction | Closed outline reads as a separate mitten cuff | Closing line removed, but an exposed triangular fill corner replaces it; reject the junction |
| Screen-right wrist | Skin continues coherently toward the real sleeve/forearm boundary | Closed lower contour creates a separate mitten | Open side lines end over an exposed flat skin cutoff; reject the junction |
| Hand light/palette | Strong bowl spill, rim glow and blended contact values | Flat, weakly integrated hand fill | Retained mismatch; the new chart alone has not repaired lighting |
| Head, bowl and room | Existing source differences remain substantial | Existing baseline | Geometry/appearance outside the changed hand region is retained; no new approval |

The manual40–50px separator observation is approximate and is not a recovered anatomical MCP measurement. The source is partially softened by bowl glow. The material fill cutoffs are plainly visible in the native image and do not require hidden-anatomy inference.

## Verified provenance and scope

R13 source`e992e108297c5997820d2a554e88d76bfa7746bb09306e1440e0b85936a366b7`; GitHub run49237047838; commit`8da4175a18efa79fa912720bf4b4ac64819158a6`. PNG SHA`8b6e55e64de56c8e4d6fd1a28c7dc11e3a75ed41504bfbc07c7974e68a91ac4a`. Artifact16730169951 SHA`0c625e5b615fea0261f6908a00659098f8b63a0c24bec5ecf9a7db194296c7c0`.

The restored source frame SHA is`affb76ad6b9a8a05002b3e0c741abab4eec095267591a7becb3093c5eb33586d`; original video SHA`b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`.

Exact R12→R13 image differencing finds29,930 changed pixels, confined to x894–1115 / y661–895 inclusive. All pixels outside that rectangle are byte-identical. This is a scope diagnostic, not a likeness score. Changed hand coverage inside the rectangle can occlude previously visible head/bowl pixels, so it does not assert per-object image equality.

Full images and a labelled unscaled hand crop were viewed privately. No source pixels or reference crop are stored in git.

## Shared cause and bounded correction

`hands.py::deform_uv` only fits cap observations and fades their correction to zero at canonical row66. Meanwhile `draw_hand` independently places finger separator endpoints at rows59–69 and closes skin fills with separate lower polygons. `outline` opens the ink paths without defining a common skin/sleeve surface boundary. The actual long fingers and exposed lower cutoffs are therefore consistent with the code's underconstrained canonical hand chart; a good cap-control score cannot certify the palm/wrist drawing.

The next candidate should define the visible finger-crease termination, palm proportions, wrist side endpoints and skin-under-sleeve overlap together in one shared hand chart. The sleeve must physically own the visible boundary where skin terminates. It should retain the existing rigid palm, fixed bone lengths, contact construction, bowl/head/camera and nonplanar support, and it must not add unreported depth pushes or per-frame alpha masks. Exact source observations must distinguish visible crease endpoints from inferred hidden anatomy.

The existing R13 F7969 report contains99 inter-hand crossings,97 opaque/opaque, around x1100–1104 / y755–780. A clean F7975 silhouette would not erase that failure. The new candidate must inspect this region and all five risk states before its two canaries7975 and7969 are considered useful.

G1, G2 and G3 remain false. No local rendering, new build or additional render dispatch was performed for this review.
