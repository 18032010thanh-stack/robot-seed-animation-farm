"""Compare actual saved control chains against the declared V1 anatomy."""
from pathlib import Path
import hashlib
import json
import math

HERE=Path(__file__).resolve().parent
NATIVE_LENGTHS=((.071,.048,.033),(.080,.054,.036),(.074,.051,.034),(.060,.042,.029))
COMPACT_FACTOR=.92
APPROVED_CANDIDATE_LENGTH_FACTOR=1.75


def main():
    path=HERE/'control_inputs.json';inputs=json.loads(path.read_text());rows=[]
    for sample in inputs:
        if sample['mode'] not in ('additional_contact_off','all_controls_baseline'):continue
        digits=[]
        for index,(names,points,radius) in enumerate(sample['specs'][:4]):
            template=3-index if sample['side']=='l' else index
            nominal=[n*COMPACT_FACTOR*APPROVED_CANDIDATE_LENGTH_FACTOR for n in NATIVE_LENGTHS[template]]
            actual=[math.dist(a,b) for a,b in zip(points,points[1:])]
            reach=math.dist(points[0],points[-1])
            digits.append({'digit':index+1,'nominal_lengths_m':nominal,'actual_lengths_m':actual,
                'link_ratios':[a/b for a,b in zip(actual,nominal)],
                'root_to_tip_distance_m':reach,'nominal_total_length_m':sum(nominal),
                'root_tip_to_total_ratio':reach/sum(nominal),
                'fixed_root_tip_feasible_without_stretch':reach<=sum(nominal)+1.e-6})
        rows.append({'mode':sample['mode'],'frame':sample['frame'],'side':sample['side'],'digits':digits})
    full=[v for r in rows if r['mode']=='all_controls_baseline' for d in r['digits'] for v in d['link_ratios']]
    reach=[d['root_tip_to_total_ratio'] for r in rows if r['mode']=='all_controls_baseline' for d in r['digits']]
    result={'status':'CONTACT_CONTROLS_VIOLATE_NOMINAL_LINK_LENGTHS',
        'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'nominal_source':'volumetric.character._hand_bones finger_lengths, .92 compact factor; frozen grasp family 1.75 length factor and far-hand mirrored length order',
        'rows':rows,'full_contact_link_ratio_min':min(full),'full_contact_link_ratio_max':max(full),
        'full_contact_root_tip_total_ratio_max':max(reach),
        'note':'Native rest-bone lengths being unchanged does not mean the posed links keep their length. The former family explicitly scales each bone to its independently displaced endpoints.',
        'G1':False,'G2':False,'local_render_calls':0}
    (HERE/'link_length_audit.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
