"""Collect only actual reference-shot fissure E evidence; no rendering."""
import argparse,hashlib,importlib.util,json,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('frame',type=int);ap.add_argument('--variant',choices=('e','f'),default='e');ap.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[2]);a=ap.parse_args();r=a.project_root.resolve();f=a.frame
    if f not in (8058,8078,8098,8117):raise ValueError('Only observed real fissure keys')
    variant=a.variant;stem='r11-fissure-e' if variant=='e' else 'r12-fissure-f'
    proposal='contact_r11_fissure_e.py' if variant=='e' else 'contact_r12f.py'
    snap=r/f'outputs/source-snapshots/wide-{stem}';freeze=json.loads((snap/'SOURCE_FREEZE.json').read_text());sid=freeze['source_sha256']
    for n,h in freeze['files'].items():assert sha(snap/n)==h
    receipt=snap/f'outputs/native-{sid[:16]}/F{f:06d}.json';rec=json.loads(receipt.read_text());native=r/f'outputs/local-{stem}/frame_{f:06d}.png';source=r/f'private_reference/qa/r08_motion/SOURCE_F{f:06d}.png';base=r/f'outputs/local-r11-integrated/frame_{f:06d}.png';baseline_label='R11 D'
    assert rec['source_sha256']==sid and rec['png_sha256']==sha(native) and rec['external_reference_images']==0
    assert rec['native_cache_identity']==freeze['cache_identity'] and rec['native_cache_sha256']==freeze['cache_sha256']
    if variant=='f' and f in (8098,8117):
        base=r/f'outputs/local-r11-fissure-e/frame_{f:06d}.png';baseline_label='FISSURE E'
        old_receipt=r/f'outputs/source-snapshots/wide-r11-fissure-e/outputs/native-22b1ac04cc1ba8d4/F{f:06d}.json'
        assert json.loads(old_receipt.read_text())['png_sha256']==sha(base)
    elif f==8078:
        base=r/f'outputs/github-r11/frames/frame_{f:06d}.png';baseline_label='R11 CLOUD / D'
    else:
        old=json.loads((r/f'outputs/compare-r11-integrated/COMPARE_F{f:06d}.json').read_text());assert old['native_sha256']==sha(base) and old['reference_frame_sha256']==sha(source)
    out=r/f'outputs/compare-{stem}';out.mkdir(parents=True,exist_ok=True);mp=out/'ARTIFACT_MANIFEST.json';m=json.loads(mp.read_text()) if mp.exists() else {'source_sha256':sid,'candidate_sha256':sha(r/'qa/reproposals'/proposal),'cache_identity':freeze['cache_identity'],'frames':[],'limits':'Exact source/global frame, no registration or temporal shift; QA pixels are not native scene inputs. Frame8078 uses the old R11 cloud baseline and cannot establish local outside-ROI identity.'}
    assert m['source_sha256']==sid and not any(z['frame']==f for z in m['frames'])
    shutil.copyfile(source,out/f'REFERENCE_F{f:06d}.png')
    spec=importlib.util.spec_from_file_location('compare',r/'tools/compare.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.still(Path('source_already_extracted'),native,f,out)
    images=[Image.open(p).convert('RGB') for p in (source,base,native)];made=[]
    cases=[('CONTACT',(760,650,1080,790),2),('FISSURE',(832,694,910,790),5)]
    if f==8117:cases.append(('FISSURE_COMPLETE',(820,690,925,815),4))
    for name,box,scale in cases:
        w=(box[2]-box[0])*scale;h=(box[3]-box[1])*scale;board=Image.new('RGB',(3*w,h+30),'#111624');d=ImageDraw.Draw(board)
        for j,(im,label) in enumerate(zip(images,['SOURCE',baseline_label,'FISSURE '+variant.upper()+' / NOT FINAL'])):
            d.text((j*w+5,8),f'{label} F{f:06d}',fill='white');board.paste(im.crop(box).resize((w,h),Image.Resampling.NEAREST),(j*w,30))
        p=out/f'{name}_F{f:06d}.png';board.save(p);made.append({'path':str(p.relative_to(r)),'sha256':sha(p),'crop_native_xyxy':box,'scale':scale})
    before=np.asarray(Image.open(base).convert('RGBA')).astype(np.int16);after=np.asarray(Image.open(native).convert('RGBA')).astype(np.int16);delta=np.abs(after-before);changed=delta[:,:,:3].max(axis=2)>0;ys,xs=np.where(changed);mask=np.ones(changed.shape,bool);mask[690:800,820:925]=False
    scope={'changed_rgb_pixels':int(changed.sum()),'changed_bbox':None if not len(xs) else [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],'max_rgba_delta':delta.max(axis=(0,1)).tolist(),'excluded_native_roi':[820,690,925,800],'outside_changed_rgb_pixels':int(changed[mask].sum()),'outside_max_rgba_delta':delta[mask].max(axis=0).tolist(),'outside_mean_abs_rgb':float(delta[mask,:3].mean())}
    entry={'frame':f,'source_png_sha256':sha(source),'baseline_label':baseline_label,'baseline_native_png_sha256':sha(base),'native_png':str(native.relative_to(r)),'native_png_sha256':sha(native),'receipt':str(receipt.relative_to(r)),'receipt_sha256':sha(receipt),'blend_sha256':sha(receipt.with_suffix('.blend')),'build_seconds':rec['build_seconds'],'render_seconds':rec['render_seconds'],'mesh_objects':rec['mesh_objects'],'external_reference_images':rec['external_reference_images'],'comparisons':made,'pixel_scope':scope,'viewed':False}
    m['frames'].append(entry);mp.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(entry))

if __name__=='__main__':main()
