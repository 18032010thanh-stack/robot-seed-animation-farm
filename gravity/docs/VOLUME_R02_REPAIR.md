# R02 grouped foundation corrections

Status: native build succeeds; awaiting actual GitHub pixels. No graphics or motion approval.

R01 actual review: `qa/volume_r01_actual_review.json`. Exact source frame8058 was rendered by GitHub49066849418 in31.44s, build15.83s. Render success did not satisfy likeness.

- **Anatomy and pose:** fixed-length perspective joint fitting; planted stance; narrower limbs and torso; real U-neck and two garment armholes. Small fingers/toes use proportionate ink thickness.
- **Form and rim:** continuous normal-based colour field, corrected world key direction, directional warm grazing rim. No ShaderToRGB or image textures.
- **Face:** semantic longitude/latitude anchors with tangent charts shared across expressions. This replaces singular planar XY/sqrt mapping near the silhouette.
- **Room:** original V1 pigment remains authored geometry. When moving flat polygons onto room surfaces, uncorrected UV interpolation warped broad fields. UV*w and interpolated w now reconstruct the design projection rationally, including nested shader groups. The coordinates stay on the room when viewed from elsewhere.
- **Contact:** Cycles AO on the opaque floor uses live actor geometry. This is contact darkening, not a directionally correct cast-shadow pass. The retained earth lip is a shallow raised surface; it is not yet a closed volumetric crater.
- **FX:** retained V1 chalk, labels and particle identities become explicitly foreground explanatory graphics in a fixed room plane. Frame visibility is keyed CONSTANT. Character geometry remains one rig; only the intentionally topology-changing graphics use frame states.

## Evidence and scope

- Integrated Blender4.3.2 structural build at8098: `qa/volume_r02_structure.json`.
- Fixed-length numerical body checks: `qa/volume_r02_character_math.json`.
- Ten exact risk keys:8058,8066,8074,8083,8087,8093,8098,8103,8110,8117. They are not a continuous motion test.
- Each saved Blender file records full actor animation8058–8117 but only its requested FX range; filenames include this range. Do not claim that a one-key file contains all sixty FX states.
- All reference image inputs remain prohibited and are checked before render.
- Chamber wall depths and hidden architecture remain inferred/incomplete. Camera changes beyond the first view require real source comparisons.

## Technical references

Blender4.3 Ambient Occlusion node: https://docs.blender.org/manual/en/4.3/render/shader_nodes/input/ao.html
Blender4.3 Attribute node: https://docs.blender.org/manual/en/4.3/render/shader_nodes/input/attribute.html
Blender4.3 Geometry node: https://docs.blender.org/manual/en/4.3/render/shader_nodes/input/geometry.html

An actual render, followed by source comparison, is required to determine whether these changes improve the result. Two rounds without meaningful progress require reassessing the method.
