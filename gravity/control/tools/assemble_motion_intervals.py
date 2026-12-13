"""Encode each contiguous motion interval using the existing verified controller.

The combined proof may contain disjoint source intervals. Separate clips make
their source timing reviewable without pretending the cut between them exists
in the reference. No image is generated or modified here.
"""
import argparse
import copy
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import renderctl


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--manifest',type=Path,default=Path('render-project.json'))
    p.add_argument('--cache',action='append',default=[])
    p.add_argument('--out',type=Path,default=Path('delivery/intervals'))
    a=p.parse_args()
    manifest=a.manifest.resolve(); original=renderctl.read(manifest)
    if original.get('stage')!='motion':
        print(json.dumps({'interval_export':'SKIPPED_NON_MOTION_REQUEST'}))
        return
    if original.get('audio'):
        raise RuntimeError('Per-interval audio needs explicit source sample offsets; refusing to reuse combined audio')
    # Validate the complete request before narrowing its shot list.
    renderctl.freeze(manifest)
    a.out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for shot in original['shots']:
        subset=copy.deepcopy(original);subset['shots']=[copy.deepcopy(shot)]
        out=a.out/shot['id'];out.mkdir(parents=True,exist_ok=True)
        temporary=manifest.parent/('render-interval-'+shot['id']+'.json')
        created=False
        try:
            with temporary.open('x') as handle:
                created=True
                json.dump(subset,handle,indent=2);handle.write('\n')
            lock=renderctl.freeze(temporary)
            renderctl.write(out/temporary.name,subset)
            renderctl.write(out/'render-lock.json',lock)
            ok=renderctl.assemble(temporary,lock,a.cache,out)
            if not ok:raise RuntimeError('Missing verified frames for '+shot['id'])
            delivery=renderctl.read(out/'delivery.json')
            rows.append({'shot':shot['id'],'source_frames':shot['frames'],
                         'frames':delivery['frames'],'fps':delivery['fps'],
                         'file':str(Path(shot['id'])/delivery['file']),
                         'sha256':delivery['sha256'],'decode':delivery['decode'],
                         'motion_status':'NOT_REVIEWED','audio':False})
            (out/'REPLAY.txt').write_text(
                'Restore the exact source commit, copy '+temporary.name+' and render-lock.json into the gravity project root, then run the existing controller with --manifest '+temporary.name+'. Keep verified frame caches at their recorded source identities.\n')
        finally:
            if created:temporary.unlink(missing_ok=True)
    renderctl.write(a.out/'intervals.json',{'scope':'separate contiguous source intervals',
                                         'intervals':rows,'combined_cut_is_editorial':True,
                                         'visual_status':'NOT_REVIEWED'})
    print(json.dumps({'interval_export':'ENCODED_AND_DECODE_VERIFIED','intervals':rows}))


if __name__=='__main__':main()
