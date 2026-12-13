# R10E broad floor-light diagnosis — rejected gain adjustment

This supplements the approved V1 execution plan; it does not replace the
specification. The six actual R10D images retain the earlier floor light
field. The apparent remaining floor mismatch was separated into broad tone,
line structure and contact before another parameter change was allowed.

`probe_floor_uv.py` reads the actual saved R10D floor and its projective
design UVs. `measure_and_fit.py` compares 3,974 clean median patches across
8058, 8087 and8117. The actor, basin, contact footprint, scrape bank and
strong cracks are excluded. Reference pixels remain private measurements;
none is an output, texture, mask or shader input.

The actual median absolute RGB error is2/255 in all three keys. A nine-gain
test on the existing base/warm/cool components predicts a small median
improvement, but worsens the left-back RMSE from5.19 to5.51 and does not
address the visible line structure. **The gain change is rejected.** Current
lighting and the verified R10D contact field remain unchanged.

8117 is withheld from this fit but was viewed in earlier work; it is not a
new blind validation scene. The multiplicative estimate also cannot exactly
predict alpha layers, antialiasing or geometric AO. No local Blender render
was invoked. The separate floor-pigment study investigates low-opacity
stroke composition, not a new global illumination fit.
