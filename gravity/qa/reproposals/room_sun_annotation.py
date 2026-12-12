"""Source-observed ochre sun doodle on the chamber wall; NOT render-approved.

QA: qa/reproposals/room_sun_annotation_review.json.
Static room geometry in canonical8098world canvas coordinates (960x540,
y-down). The source drawing is present8058–8117 and occluded by the head,
then by white particle/x50 overlays. It is not a timed particle/light effect.

Call draw_room_sun_annotation(p) in the native background room, after wall
surface treatment and before actor/FX. The caller owns the room/camera
transform. No images, source pixels, RNG, imports, or per-frame state.
Colours are an initial material interpretation and require actual room QA.
"""

SUN_OUTLINE=[471.2,201.9,
    (467.1,201.3,465.9,204.8,466.4,208.7),
    (466.7,212.9,469.0,215.0,472.4,214.8),
    (476.2,215.0,478.0,212.2,477.2,208.0),
    (476.5,203.7,474.0,202.0,471.2,201.9)]
# Source-visible short rays. The three right rays are weaker and partly
# occluded in some frames; no hidden extension beyond these ends is claimed.
SUN_RAYS=(
    ([469.4,201.7,(469.2,200.0),(469.1,198.2)],1.0),
    ([467.0,203.0,(465.7,201.8),(464.4,199.9)],.95),
    ([466.3,207.7,(464.4,207.3),(462.4,207.1)],1.0),
    ([467.5,212.5,(465.9,213.7),(464.3,215.0)],.90),
    ([470.0,214.5,(469.5,216.8),(469.2,219.1)],1.0),
    ([473.4,214.8,(473.8,216.8),(474.1,218.7)],.55),
    ([476.3,213.5,(478.0,214.1),(479.6,215.3)],.45),
    ([477.4,208.9,(480.0,209.0)],.40),
    ([475.5,203.4,(476.4,201.7),(477.6,200.2)],.42),
)


def draw_room_sun_annotation(p):
    """Emit only native stroke geometry; returns no approval or timing claim."""
    # Wider translucent pigment suggests worn/softened paint, not emitted
    # light or a glow effect. A thin warmer core keeps the weak gold legible.
    p.path(SUN_OUTLINE,None,(.53,.43,.24,.18),1.55)
    p.path(SUN_OUTLINE,None,(.408,.341,.216,.72),.76)
    for q,strength in SUN_RAYS:
        p.line(q,(.53,.43,.24,.14*strength),1.40)
        p.line(q,(.408,.341,.216,.68*strength),.70)
    # Two irregular worn stretches, not a uniformly bright circle.
    p.line([466.5,207.4,(466.7,210.1),(467.4,211.9)],
           (.42,.35,.21,.18),.46)
    p.line([469.0,214.1,(471.3,214.6),(473.3,214.6)],
           (.42,.35,.21,.15),.44)
