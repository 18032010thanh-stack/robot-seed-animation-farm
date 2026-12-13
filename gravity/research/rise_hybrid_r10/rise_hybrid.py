"""Research entry point to the checked isolated native hybrid candidate.

Importing this shim does not activate the candidate in any scene.
Runtime selection remains the root driver's responsibility.
"""
from volumetric.illustration import (
    VERSION, build_frame, bake_illustration, verify_native_animation,
    hide_support_from_camera, visibility_keys, source_identity, _project,
)
