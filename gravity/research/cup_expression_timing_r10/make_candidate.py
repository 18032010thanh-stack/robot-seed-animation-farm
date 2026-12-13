from pathlib import Path
import hashlib,json
ROOT=Path('/workspace/scratch/21938aeb3c20')
src=ROOT/'gravity_repo/gravity/volumetric/face.py';out=ROOT/'private_qa/cup_expression_timing'
s=src.read_text()
changes=[
 ('FACE_VERSION = "gravity_v1_r08_metric_calibrated_rise_charts"','FACE_VERSION = "gravity_v1_r10_source_blink_timing_candidate"'),
 ('def _draw_heavy_eyes(pad, blink=0.0):','def _draw_heavy_eyes(pad, blink=0.0, close_from_top=False):'),
 ('        height = 11.6 * (1.0 - blink)\n        pad.path([x - 5.5, -4.6, (x + 5.6, -4.6),\n                  (x + 5.3, -4.6 + height * .73,\n                   x + 2.7, -4.6 + height,\n                   x, -4.6 + height),\n                  (x - 3.1, -4.6 + height,\n                   x - 5.1, -4.6 + height * .66,\n                   x - 5.5, -4.6), "Z"], INK, None)\n        pad.line([x - 7.0, -5.3, (x + 6.8, -5.3)], INK, 2.8)',
  '        height = 11.6 * (1.0 - blink)\n        # A closing upper lid descends; the pupil bottom remains anchored.\n        top = -4.6 + (11.6 * blink if close_from_top else 0.0)\n        pad.path([x - 5.5, top, (x + 5.6, top),\n                  (x + 5.3, top + height * .73,\n                   x + 2.7, top + height,\n                   x, top + height),\n                  (x - 3.1, top + height,\n                   x - 5.1, top + height * .66,\n                   x - 5.5, top), "Z"], INK, None)\n        pad.line([x - 7.0, top - .7, (x + 6.8, top - .7)], INK, 2.8)'),
 ('    elif kind == "cup_half_smile":\n        _draw_heavy_eyes(pad, .58)\n        _draw_brows(pad, "calm")',
  '    elif kind in ("cup_half_smile", "cup_low_lid"):\n        _draw_heavy_eyes(pad, .40 if kind == "cup_half_smile" else .78, close_from_top=True)\n        _draw_brows(pad, "calm")'),
 ('    if kind in ("cup_closed", "cup_half_smile"):', '    if kind in ("cup_closed", "cup_half_smile", "cup_low_lid"):'),
 ('    mood = ("calm" if name in ("cup_closed", "cup_half_smile") else','    mood = ("calm" if name in ("cup_closed", "cup_half_smile", "cup_low_lid") else'),
 ('    for name in ("neutral", "cup_neutral", "cup_worried", "cup_half_smile", "cup_closed",','    for name in ("neutral", "cup_neutral", "cup_worried", "cup_half_smile", "cup_low_lid", "cup_closed",'),
 ('        if frame >= 7992:\n            return "cup_closed", "source_keys_verified_transition_boundaries_candidate"\n        if frame >= 7988:\n            return "cup_half_smile", "source_keys_verified_transition_boundaries_candidate"',
  '        if frame >= 7991:\n            return "cup_closed", "dense_source_boundary_7987_7994_geometry_pending"\n        if frame >= 7990:\n            return "cup_low_lid", "dense_source_boundary_7987_7994_geometry_pending"\n        if frame >= 7989:\n            return "cup_half_smile", "dense_source_boundary_7987_7994_geometry_pending"'),
 ('# (camera-relative head yaw, feature longitude/latitude correction). These',
  'CUP_ARC_SCALES["cup_low_lid"] = dict(CUP_ARC_SCALES["cup_half_smile"])\n\n# (camera-relative head yaw, feature longitude/latitude correction). These')]
for old,new in changes:
    assert s.count(old)==1,(old[:60],s.count(old))
    s=s.replace(old,new)
s=s.replace('Matrices are baked into head-local geometry at build, never recomputed from\nthe current camera. Cup controls and expression chronology are unchanged.',
 'Matrices are baked into head-local geometry at build, never recomputed from\nthe current camera. R10 changes only the cup closing-lid state construction\nand verified source timing; fixed cup pose controls remain unchanged.')
target=out/'face_candidate.py';target.write_text(s)
(out/'candidate_source_identity.json').write_text(json.dumps({'baseline_path':'gravity/volumetric/face.py',
 'baseline_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
 'changes':'Source7989 smile/partial blink,7990 lower lid,7991 curved closure; upper lid descends with fixed pupil bottom. No head/camera/source pixel inputs.',
 'limitations':'Blink amounts .40/.78 are bounded authored pose parameters pending actual native GitHub images; existing glyph alignment and cup staging are unapproved.'},indent=2)+'\n')
print(target)
