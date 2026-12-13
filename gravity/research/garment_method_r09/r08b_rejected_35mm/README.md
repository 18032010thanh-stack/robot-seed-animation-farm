# Private R08b garment initialization

**Status: no bake; no render approval.** Main source remains untouched.

The canonical standing/A-pose initialization is mapped to the retained58-bone bind by an exact inverse of the weighted linear skin matrix. The evaluated Armature recovers the canonical vertices to less than0.5micrometres. This fixes the previous frontmost-ray envelope error; it does not prove that the garment pattern fits.

The first gate rejected one inner sleeve port and one adjacent front wall vertex. A single shared construction repair places both sleeve seam stations at18% of upper-arm length, keeps the160mm cuff station and existing hem, and removes the previous35% wall lift. The left-port failure disappears. Two adjacent right-front wall vertices still lie27.15mm and24.37mm inside the retained torso. With the unchanged12mm initial clearance, both exceed the35mm movement budget. The prototype has therefore not started native cloth simulation.

`prebridge_rejected` preserves the earlier source, receipt and native scene. `junction_repair_diagnosis.json` preserves exact evidence and file hashes. `garment_bake.py` contains the retained once-per-shot native bake and embedded absolute-shape-key playback implementation; it has not been exercised on this rejected initialization.

No reference pixels, camera-driven fitting, per-frame garment reconstruction, AI images or local image rendering are used.
