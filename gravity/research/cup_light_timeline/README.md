# Frozen authored cup lighting timeline — research candidate

This helper preserves every native R06 lighting field state for source frames 7954–7994, independently of a later hand/bowl staging solve. All 41 integer states were checked numerically against the current authored R06 configuration with zero difference. This does not certify source lighting fidelity.

The active production `cup_lighting.py` is unchanged. Integrate only with a reviewed staging change: consume `state_at(frame, CONFIG)` in the existing native shader socket setter, keep `emitter_positions` for explicit geometry diagnostics, and label the stored withdrawal value as a nominal old reference trajectory rather than the current physical prop/head clearance.

The timeline contains numerical candidate coordinates/colors only; no reference pixels, images, audio or private URLs. Fractional interpolation matches the LINEAR native shader socket key interpolation. Source/config identities are checked in the module and receipt.
