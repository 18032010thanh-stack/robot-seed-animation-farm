"""Independent endpoint/context checks for private floor observations.

No camera fit. Retains failed raw tracks; a visible thin-outline vertex is
independently anchored at8290 because manual review found long-edge drift.
"""
import argparse,hashlib,importlib.util,json,math
from pathlib import Path
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('floor_tracker',HERE/'track_floor_features.py')
T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source-dir',type=Path,required=True);ap.add_argument('--raw',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    raw=json.loads(a.raw.read_text());images={f:np.asarray(Image.open(a.source_dir/f'F{f:06d}.png').convert('L'),np.float32)/255 for f in range(8266,8316)}
    direct=[]
    for name,track in raw['tracks'].items():
        seed=np.array(track['seed']['pixel'],float)
        for frame in [8290,8292,8296,8315]:
            row=next((r for r in track['points'] if r['frame']==frame and r['valid']),None)
            if not row:continue
            r=T.match(images[8302],images[frame],seed,row['pixel'])
            direct.append(dict(id=name,frame=frame,direct_pixel=None if r is None else r['xy'].tolist(),
                direct_ncc=None if r is None else r['score'],sequential_pixel=row['pixel'],
                endpoint_disagreement_px=None if r is None else float(np.linalg.norm(r['xy']-row['pixel'])),
                direct_ambiguity_axes_px=None if r is None else r['ambiguity'],
                direct_search_boundary_hit=None if r is None else r['boundary_hit']))
    # This point is manually read from the original pixel grid before tracking.
    # Original8302seed was not a clean corner and drifted along the longer edge.
    first=8290;seed=np.array([417.,899.]);manual_checks={8290:[417.,899.],8302:[368.,592.],8315:[366.,589.]}
    T.HALF=10;old_patch=T.patch;T.patch=lambda im,xy,half=10:old_patch(im,xy,half=10)
    records={first:dict(frame=first,pixel=seed.tolist(),valid=True,ncc=1.,cycle_error_px=0.,uncertainty_px=3.,seed=True)};stops=[]
    for direction in [-1,1]:
        xy=seed.copy();previous=first
        for frame in range(first+direction,8265 if direction<0 else 8316,direction):
            r=T.match(images[previous],images[frame],xy,xy)
            if r is None:stops.append(dict(frame=frame,reason='Missing support'));break
            rev=T.match(images[frame],images[previous],r['xy'],xy)
            cycle=float(np.linalg.norm(rev['xy']-xy)) if rev else float('inf');ambiguity=max(r['ambiguity'])
            reasons=[]
            if r['score']<T.NCC_MIN:reasons.append('Low NCC')
            if cycle>T.CYCLE_MAX:reasons.append('Reverse-step mismatch')
            if ambiguity>T.AMBIGUITY_MAX:reasons.append('Aperture ambiguity')
            if r['boundary_hit']:reasons.append('Search/image boundary')
            valid=not reasons;records[frame]=dict(frame=frame,pixel=r['xy'].tolist(),valid=valid,ncc=r['score'],cycle_error_px=cycle,
                ambiguity_axes_px=r['ambiguity'],uncertainty_px=float(math.sqrt(9+cycle*cycle+ambiguity*ambiguity+1)),reason=reasons)
            if not valid:stops.append(dict(frame=frame,reason=reasons));break
            xy=r['xy'];previous=frame
    checks=[]
    for frame,pixel in manual_checks.items():
        row=records.get(frame)
        checks.append(dict(frame=frame,manual_pixel=pixel,manual_tolerance_px=3.,tracked_pixel=None if row is None else row['pixel'],valid=None if row is None else row['valid'],
            disagreement_px=None if row is None else float(np.linalg.norm(np.array(row['pixel'])-pixel))))
    report=dict(schema='gravity-floor-track-identity-validation/1',raw_tracks_sha256=hashlib.sha256(a.raw.read_bytes()).hexdigest(),
        source_pixels_used_for_analysis_only=True,camera_fitted=False,geometry_constructed=False,
        independent_direct_reference_checks=direct,
        manual_identity_findings=[
            dict(id='ink_outline_left_corner',status='REJECT_RAW_TRACK_AS_CONTINUOUS_IDENTITY',reason='At8290 the raw tracker sits on the adjacent long dark edge, approximately50px left of the actual thin-outline vertex. A reversible local patch match is insufficient to establish identity.'),
            dict(id='tray_back_left_corner',status='REJECT_RAW_TRACK_AS_TRAY_GEOMETRY',reason='Patch is dominated by bright wall wear above the tray. The early tracked location follows wall pigment instead of the tray corner; it cannot constrain a rigid floor.'),
            dict(id='ink_outline_right_turn',status='KEEP_AS_LOCAL_MARK_FEATURE_WITH_UNCERTAINTY',reason='Same distinct dark outline/reflective-mark intersection is visible at8290/8296/8302/8315; no rectangular metric shape assumed.'),
            dict(id='dark_cracks',status='KEY_IDENTITY_VISUALLY_CHECKED',reason='The five rear/middle crack kinks remain on the same visible features at8290/8296/8302/8315. Nearer tracks have separate crop/FX stop reasons.'),
            dict(id='depression_detail',status='SEPARATE_SUBSET_NOT_FORCED_COPLANAR',reason='Physical relief and changing late contact effects may alter local appearance; stops are retained.'),
            dict(id='pale_floor_mark',status='INSUFFICIENT_CONTINUOUS_IDENTITY',reason='Peak aperture and late effects prevent reliable long-baseline comparison; no metric-layer conclusion from this failed tracker.')],
        recovered_outline_vertex=dict(id='outline_left_vertex_independent',group='thin_floor_outline',seed_frame=first,seed_pixel=seed.tolist(),
            method='Independent manually anchored21x21patch track; same reverse checks, not a correction to old raw coordinates.',
            points=[records[f] for f in sorted(records)],stop_events=stops,manual_endpoint_checks=checks),
        all_source_previously_seen=True,local_render_calls=0,G1=False,G2=False,G3=False)
    a.out.write_text(json.dumps(report,indent=2)+'\n')
    print('DIRECT MAX BY ID')
    for name in raw['tracks']:
        values=[r['endpoint_disagreement_px'] for r in direct if r['id']==name and r['endpoint_disagreement_px'] is not None]
        if values:print(name,round(max(values),3))
    print('RECOVERED CORNER',checks,stops)


if __name__=='__main__':main()
