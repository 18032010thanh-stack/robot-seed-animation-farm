# CITY native optics R02

The actual GitHub ending frame34014 shows an oversized opaque six-petal white light. The source has a round core, a broad faint halo and thin long rays. See `qa/phase2_city_plaza_v1_actual_review.json`.

R02 keeps the frozen native plaza, tree, crater, aircraft geometry, protagonist, camera and all121 pose states. It changes only the spotlight emission profile and native compositor routing. A tiny high-radiance local lamp glint feeds the thin streak response; the round lamp remains a lower-radiance core. Halo and streak nodes both receive the raw render, preventing the broad halo from being streaked again. No reference image is used.

The author-selected radiance and filter weights remain a visual hypothesis. This does not repair the simpler native tree, crater, facades, early camera residual or actor foot contact.

One Blender4.3.2 build/save/reopen took 2.802s, with zero local picture renders and zero image inputs. All121 saved native actor/environment states replayed exactly. The optical material and compositor graphs also survived save/reopen exactly. Those are construction results; G1/G2/G3 remain false.

Source SHA256: `ca853d587740a3df55ad76f1a4130ae709d9cc8b17702c4ba9c6f84ae145e203`.

First exact GitHub diagnostic:34014. Do not promote or render the whole shot from this proof.
