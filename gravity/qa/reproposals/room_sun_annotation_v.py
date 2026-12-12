"""V: worn static sun annotation after actualU8098 review; not render-approved.

Keep the wall placement/timing confirmed across source8058–8117. Source
unoccluded right-arc warm contrast is much weaker than U, while U's left arc
sits0.5–1design unit too far left. This is primarily uneven pigment/softness,
not head occlusion or a reason to scale the complete room or drawing.

Call draw_room_sun_annotation(p) in the native room before actor/FX. Only
p.path/line emissions; no images, random numbers, time state or imports.
"""

# Four continuous authored arcs allow source-observed pigment wear. The
# right side is faint, not removed; hidden complete geometry is not inferred.
SUN_ARCS=(
    ([471.2,202.0,(468.2,201.6,466.7,203.8,466.9,207.2)],.80),
    ([466.9,207.2,(467.1,210.8,468.8,213.7,471.6,214.1)],1.0),
    ([471.6,214.1,(474.5,214.4,476.7,212.6,476.5,208.7)],.30),
    ([476.5,208.7,(476.3,205.0,474.9,202.4,471.2,202.0)],.14),
)
SUN_RAYS=(
    ([469.4,201.9,(469.2,200.0),(469.1,198.2)],1.0),
    ([467.4,203.0,(465.7,201.8),(464.4,199.9)],.95),
    ([467.0,207.5,(464.4,207.3),(462.4,207.1)],1.0),
    ([468.0,212.4,(465.9,213.7),(464.3,215.0)],.80),
    ([470.0,213.8,(469.5,216.8),(469.2,219.1)],.90),
    ([473.4,214.0,(473.8,216.8),(474.1,218.7)],.40),
    ([476.0,212.9,(478.0,214.1),(479.6,215.3)],.26),
    ([476.5,208.9,(480.0,209.0)],.19),
    ([475.1,203.4,(476.4,201.7),(477.6,200.2)],.26),
)


def draw_room_sun_annotation(p):
    """Emit softly layered worn pigment, with no lighting/glow effect."""
    for q,strength in SUN_ARCS:
        p.path(q,None,(.48,.38,.22,.030*strength),2.00)
        p.path(q,None,(.48,.38,.22,.110*strength),1.30)
        p.path(q,None,(.392,.314,.176,.560*strength),.62)
    for q,strength in SUN_RAYS:
        p.line(q,(.48,.38,.22,.025*strength),1.80)
        p.line(q,(.48,.38,.22,.090*strength),1.15)
        p.line(q,(.392,.314,.176,.500*strength),.58)
