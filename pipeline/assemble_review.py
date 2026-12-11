"""Assemble an explicitly bounded review from verified native render receipts.

This tool cannot label a partial interval as a final film. It validates the
source identity, exact contiguous coverage, decoded frame counts and stored
lossless hashes before writing a review MP4 with source soundtrack stream-copy.
"""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path

SOURCE_SHA='5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def probe(path):
    p=subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries',
      'stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,start_time,sample_rate:format=duration',
      '-of','json',str(path)],capture_output=True,check=True)
    return json.loads(p.stdout)

def assemble(manifest_path,output):
    manifest=json.loads(Path(manifest_path).read_text());start,end=manifest['source_range']
    assert 0<=start<end<=26754
    assert manifest['source_sha256']==SOURCE_SHA
    assert manifest['purpose']=='UNAPPROVED_REVIEW'
    assert 'FINAL' not in output.stem.upper() or 'NOT_FINAL' in output.stem.upper(), 'Review cannot use a final label'
    cursor=start;clips=[];evidence=[]
    for record in manifest['segments']:
        folder=Path(record['directory']).resolve();receipt_path=folder/'receipt.json';r=json.loads(receipt_path.read_text())
        assert r['source_sha256']==SOURCE_SHA and r['technical_pass'] is True
        assert r['fps']==30 and r['resolution']==[1920,1080]
        interval=r['sequence']['source_range_exclusive'];assert interval==record['source_range']
        a,b=interval;assert a==cursor and b>a;cursor=b
        assert r['sequence']['native_scene_only'] and r['sequence']['lossless_rgb_exact']
        assert all(x['native_rgb_exact'] for x in r['native_rebuild_audit'])
        clip=folder/'native_lossless.mkv';assert sha(clip)==r['sequence']['lossless']['sha256']
        v=next(s for s in probe(clip)['streams'] if s['codec_type']=='video')
        assert int(v['nb_read_frames'])==b-a and v['r_frame_rate']=='30/1'
        assert (v['width'],v['height'])==(1920,1080)
        clips.append(clip)
        evidence.append({'source_range':interval,'run_id':r['run_id'],'commit':r['git_commit'],
          'native_video_sha256':r['sequence']['lossless']['sha256'],'receipt_sha256':sha(receipt_path)})
    assert cursor==end, 'Missing or overlapping source frames'
    audio=Path(manifest['audio']).resolve();assert sha(audio)==manifest['audio_sha256']
    output.parent.mkdir(parents=True,exist_ok=True)
    # Fixed, exact frame counts are used when rebuilding timestamps, so MKV
    # millisecond rounding cannot accumulate into a conform drift.
    inputs=[]
    for clip in clips:inputs+=['-i',str(clip)]
    audio_index=len(clips);inputs+=['-ss',f'{start/30:.9f}','-i',str(audio)]
    filters=[f'[{i}:v]settb=expr=1/30,setpts=N,setsar=1[v{i}]' for i in range(len(clips))]
    filters.append(''.join(f'[v{i}]' for i in range(len(clips)))+f'concat=n={len(clips)}:v=1:a=0,fps=30[outv]')
    command=['ffmpeg','-v','error','-threads','2',*inputs,'-filter_complex',';'.join(filters),
      '-map','[outv]','-map',f'{audio_index}:a:0','-frames:v',str(end-start),'-t',f'{(end-start)/30:.9f}',
      '-c:v','libx264','-crf','12','-preset','slow','-pix_fmt','yuv420p','-threads','2','-c:a','copy',
      '-movflags','+faststart','-y',str(output)]
    subprocess.run(command,check=True)
    result=probe(output);video=next(s for s in result['streams'] if s['codec_type']=='video')
    assert int(video['nb_read_frames'])==end-start and video['r_frame_rate']=='30/1'
    assert (video['width'],video['height'])==(1920,1080)
    assert any(s['codec_type']=='audio' for s in result['streams'])
    subprocess.run(['ffmpeg','-v','error','-threads','1','-i',str(output),'-f','null','-'],check=True)
    receipt={'purpose':'UNAPPROVED_REVIEW','source_sha256':SOURCE_SHA,'source_range':[start,end],
      'frames':end-start,'fps':30,'resolution':[1920,1080],'audio_method':'source AAC stream-copy',
      'source_audio_sha256':manifest['audio_sha256'],'segments':evidence,'output_sha256':sha(output),
      'probe':result,'visual_approved':False,'full_film_complete':False,'complete_film_qa_rounds':0}
    output.with_suffix('.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'output':str(output),'frames':end-start,'sha256':receipt['output_sha256'],'purpose':receipt['purpose']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--manifest',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();assemble(a.manifest,a.output.resolve())
