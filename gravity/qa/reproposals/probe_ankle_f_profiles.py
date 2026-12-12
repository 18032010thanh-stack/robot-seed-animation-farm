"""Reproduce bounded diagnostic profiles; numbers do not establish visual PASS."""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image

base=Path(__file__).resolve().parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=base/'qa/near_ankle_r10ed_material_probes.json'
e=json.loads(old.read_text())
manifest=base/'outputs/compare-r10-ankle-f-contact-d/manifest.json'
m=json.loads(manifest.read_text())
actual={r['frame']:r for r in m['frames']}
frames=[]
for frame in e['frames']:
    f=frame['frame']
    image=base/f'outputs/local-r10-ankle-f-contact-d/frame_{f:06}.png'
    assert sha(image)==actual[f]['native_F_png_sha256']
    pixels=np.array(Image.open(image).convert('RGB')).astype(int)
    rows=[]
    for r in frame['rows']:
        y=r['screen_y'];line=pixels[y*2,836:856]
        index=int(((line[:,0]-line[:,2])*line[:,0]).argmax())
        support=np.nonzero((line[:,0]>130)&((line[:,0]-line[:,2])>20))[0]
        row={'screen_y':y}
        for key in ['source','E']:
            v=r[key]
            row[key]={'peak_x':v['warm_peak_x'],'peak_RGB':v['peak_RGB'],
                'threshold_width_designpx':v['threshold_support']['width_designpx'] if v['threshold_support'] else 0.}
        row['F']={'peak_x':418+index/2,'peak_RGB':line[index].tolist(),
            'threshold_width_designpx':len(support)/2}
        rows.append(row)
    frames.append({'frame':f,'source_png_sha256':frame['source_png_sha256'],
        'E_png_sha256':frame['native_png_sha256'],'F_png_sha256':sha(image),'rows':rows})
report={'status':'NUMERIC_DIAGNOSTIC_NOT_VISUAL_PASS',
    'method':e['method'],'coordinate_system':e['coordinate_system'],
    'source_E_profile_record':str(old.relative_to(base)),'source_E_profile_sha256':sha(old),
    'native_F_source_sha256':m['source_sha256'],
    'comparison_manifest_sha256':sha(manifest),'frames':frames,
    'limits':'Source compression/blur and subpixel sampling differ. Threshold widths and warm-score peaks are not precise anatomical/material boundaries or a quality approval.'}
out=base/'qa/near_ankle_r10fd_material_probes.json'
data=json.dumps(report,indent=2)+'\n'
if out.exists(): assert out.read_text()==data,'Frozen F profile differs.'
else: out.write_text(data)
print(sha(out))
