"""Correct the source-visible sleeve surface identified by H2 actual probes."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    base = ROOT / 'qa/reproposals/character_r11_sleeve_h2.py'
    original = base.read_text()
    assert hashlib.sha256(base.read_bytes()).hexdigest() == 'ec2a63d89673a749498ecd8a9723029c22d553466dfe3b01308cd99ca59dab38'
    candidate = original
    replacements = [
        ("""    far_outline=[547,273,(549,268.0,556,268.5,562,275.5),
          (571,282,580,291,585,298),(589,303,589,308,584,311.5),
          (575,312.5,562,306.2,553,300.5),(548,297,544,292,542,288.5)]
    far_early=[535,250,(539,245,547,243,556,247),
          (566,252,578,261.7,587.8,270),(594.1,275,596.4,283.6,590.2,287.8),
          (581.1,291,565.9,288.8,553.8,284.6),(546.9,282,541.1,278.8,540,273)]""",
         """    # H3: sparse source ink/bright-ridge landmarks show that the
    # inherited upper silhouette itself lies too low. These are authored
    # cubic contours, not image-backed geometry or a per-pixel fitting mesh.
    far_outline=[547,273,(549,268.0,556,268.5,562,272.5),
          (571,275.0,581,286.0,587,293.5),(591,298,592,304,585,309.5),
          (575,312.5,562,306.2,553,302.8),(548,300,544,293.6,542,288.5)]
    far_early=[535,250,(539,241,548,239,556,245),
          (566,247.5,578,257.5,587.8,267.2),(594.1,270.7,597.8,278.2,590.2,286),
          (581.1,293.2,565.9,291.2,553.8,287.5),(546.9,289,542.1,280.5,540,273)]"""),
        ("""    path(far_closed,
         grad((546,282,582,297),['7b798d','c9bec4','b8a7af'],early=(539,264,580,266)),None,warp=True,
         early=far_closed_early)""",
         """    def sleeve_tone(late,early):
        # Only scalar material stops interpolate with the observed pose phase.
        return ''.join(f'{round(int(late[i:i+2],16)*(1-early_weight)+int(early[i:i+2],16)*early_weight):02x}'
                       for i in range(0,len(late),2))
    sleeve_base=[sleeve_tone(a,b) for a,b in
                 [('5a596e','7b798d'),('ada6ae','c8bfc2'),('c0b6b9','cdc2be')]]
    path(far_closed,
         grad((546,282,582,297),sleeve_base,early=(539,264,580,266)),None,warp=True,
         early=far_closed_early)"""),
        ("""              [(0,'625f7600'),(.15,'625f7612'),(.45,'6b627965'),
               (.8,'71637baa'),(1,'71637bb8')],early=(541,271,538.5,284.3))""",
         """              [(0,'625f7600'),(.15,'625f7612'),
               (.45,sleeve_tone('6b627965','62597078')),
               (.8,sleeve_tone('6d637baa','5b526bc8')),
               (1,sleeve_tone('6d637bbd','5b526bd0'))],early=(541,271,538.5,284.3))"""),
        ("""    sleeve_rim=[550,273.4,(557,273.2,563,278,569,284.4),
                (577.5,293,585.3,300.5,584.5,305.4)]
    sleeve_rim_early=[540,249.8,(547,247.2,554.7,249.3,561.5,253.8),
                      (578.3,264.5,592.1,275.6,590.8,283.5)]
    _surface_reflection(p,far_surface,posed(sleeve_rim,sleeve_rim_early),
                        3.7,'f1d8b2',strength=.98,surface_profile=False,start_gain=True)
    line(far_outline,INK,2.6,True,early=far_early)""",
         """    sleeve_rim=[552,273.5,(557,274,562,274.6,567,278.2),
                (576,284.8,588.5,297.5,586.8,304.2)]
    sleeve_rim_early=[539,248,(546,243.8,555,246.0,562,250.8),
                      (578,261.5,592.8,271,593,278.5)]
    _surface_reflection(p,far_surface,posed(sleeve_rim,sleeve_rim_early),
                        3.7,sleeve_tone('f9dcb5','f8d79e'),strength=1.,
                        surface_profile=False,start_gain=True)
    line(far_outline,INK,3.1,True,early=far_early)"""),
    ]
    for before, after in replacements:
        assert candidate.count(before) == 1, before[:100]
        candidate = candidate.replace(before, after)
    begin, end = '    # Far sleeve H:', '    # Loaded near hand / forearm'
    assert original.split(begin)[0] == candidate.split(begin)[0]
    assert original.split(end)[1] == candidate.split(end)[1]
    aa = {n.name: ast.dump(n,include_attributes=False) for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)}
    bb = {n.name: ast.dump(n,include_attributes=False) for n in ast.parse(candidate).body if isinstance(n,ast.FunctionDef)}
    assert [k for k in aa if aa[k] != bb[k]] == ['draw_character']
    assert aa['_surface_reflection'] == bb['_surface_reflection']
    out = ROOT / 'qa/reproposals/character_r11_sleeve_h3.py'
    assert not out.exists(), 'Frozen candidates cannot be overwritten'
    out.write_text(candidate)
    report = {
        'status':'FROZEN_FOR_ACTUAL8058_GATE',
        'candidate':str(out.relative_to(ROOT)),
        'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
        'base_candidate_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),
        'reason':'H2 direct review and sparse ink/ridge columns show a low upper silhouette plus narrow lower-left surface; moving the highlight alone cannot match it.',
        'observed_evidence':['qa/far_sleeve_r11h2_actual_review.json','qa/far_sleeve_r11h2_outline_probes.json','qa/far_sleeve_r11h2_rim_probes.json'],
        'scope':'Far sleeve closed outline, inner rim support, local outline width and phase-specific scalar material stops only. Two H2 nonoverlapping fold fields preserved; no other actor,pose,camera,contact or FX mutation.',
        'inference':'Native cubics and material transitions are a reconstruction of visible surfaces, not a claim about original software or hidden anatomy.',
        'field_guard_preserved':True,'image_inputs':0,'quality_pass':False,
        'gate':'Actual8058 first; inspect edge alignment/rim and shade, then later source poses if gain with no new defects.',
    }
    (out.parent/'character_r11_sleeve_h3_review.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'candidate_sha256':report['candidate_sha256']}))


if __name__ == '__main__':
    main()
