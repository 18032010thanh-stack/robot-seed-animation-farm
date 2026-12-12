#!/usr/bin/env python3
"""Local integration and measured reuse benchmark; no paid/remote renders."""
import copy, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(HERE)); import renderctl as rc

def test():
    results={}; checks=[]
    def check(ok,name): assert ok,name; checks.append(name)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d); shutil.copytree(HERE/'examples',p/'examples'); m=p/'render-project.json'; spec=rc.read(p/'examples/render-project.example.json')
        try: rc.write(m,spec); rc.freeze(m); raise AssertionError('unauthorized passed')
        except ValueError: checks.append('reject unauthorized request')
        spec['authorized']=True; spec['runtime']['identity']='local-test '+sys.version.split()[0]; spec['limits'].update(batch_seconds=8,runner_setup_seconds=1,runners=2); spec['shots'][0]['seconds_per_frame']=.2; spec['shots'][1]['seconds_per_frame']=.1
        # real PCM audio to verify exact mux duration, independent from frame identity
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','2','-c:a','pcm_s16le',str(p/'test.wav')],check=True)
        spec['audio']='test.wav'; rc.write(m,spec); lock=rc.freeze(m)
        t=time.perf_counter(); plan=rc.make_plan(lock); check(plan['missing_frames']==60,'cold coverage'); rc.validate_plan(lock,plan)
        for b in plan['batches']: check(rc.run_batch(m,lock,plan,b['id'],p/'cold'/b['id']),'cold batch '+b['id'])
        results['cold_render_and_plan_seconds']=round(time.perf_counter()-t,4); results['cold_frames']=60; results['cold_render_invocations']=sum(len(b['chunks']) for b in plan['batches'])
        check(rc.assemble(m,lock,[p/'cold'],p/'delivery'),'60-frame actual encode/decode and audio mux'); check(rc.read(p/'delivery/delivery.json')['frames']==60,'exact media count')
        t=time.perf_counter(); warm=rc.make_plan(lock,[p/'cold']); results['all_reused_plan_seconds']=round(time.perf_counter()-t,4); check(warm['reused_frames']==60 and not warm['batches'],'unchanged inputs skip every render')
        (p/'examples/palette_b.txt').write_text('changed palette\n'); new=rc.freeze(m); t=time.perf_counter(); partial=rc.make_plan(new,[p/'cold']); check(partial['reused_frames']==30 and partial['missing_frames']==30,'local dependency invalidates only one shot'); rc.validate_plan(new,partial)
        for b in partial['batches']: check(rc.run_batch(m,new,partial,b['id'],p/'partial'/b['id']),'partial batch '+b['id'])
        results['partial_render_and_plan_seconds']=round(time.perf_counter()-t,4); results['partial_frames']=30; results['partial_render_invocations']=sum(len(b['chunks']) for b in partial['batches']); check(rc.assemble(m,new,[p/'cold',p/'partial'],p/'delivery2'),'cross-run exact reuse and MP4 mux')
        # Verify corruption detection, missing-frame recovery, and no false complete artifact
        idx,_=rc.cache_index([p/'cold',p/'partial'],new); k=next(k for s,f,k in rc.expected(new) if s['id']=='a' and f==10); idx[k][1].write_bytes(b'corrupt'); rec=rc.make_plan(new,[p/'cold',p/'partial']); check(rec['missing_frames']==1,'detect exactly one corrupted frame'); check(not rc.assemble(m,new,[p/'cold',p/'partial'],p/'incomplete'),'incomplete coverage refuses MP4'); check(not (p/'incomplete/proof.mp4').exists(),'no false final'); check(rc.run_batch(m,new,rec,rec['batches'][0]['id'],p/'repair'),'rerender only missing frame'); check(rc.assemble(m,new,[p/'cold',p/'partial',p/'repair'],p/'delivery3'),'repair restores exact output')
        # Stateful shots invalidate entire range; global script edits invalidate all.
        whole=copy.deepcopy(spec); whole['shots'][0]['range_mode']='whole'; rc.write(m,whole); w=rc.freeze(m); check(rc.make_plan(w,[p/'cold',p/'partial',p/'repair'])['missing_frames']==30,'whole-range mode safe invalidation');
        rc.write(m,spec); (p/'examples/render_fixture.py').write_text((p/'examples/render_fixture.py').read_text()+'\n# revision\n'); global_lock=rc.freeze(m); check(rc.make_plan(global_lock,[p/'cold',p/'partial',p/'repair'])['missing_frames']==60,'shared dependency invalidates all')
        try: rc.validate_lock(m,new); raise AssertionError('stale lock accepted')
        except ValueError: checks.append('reject stale dependency lock')
        bad=copy.deepcopy(spec); bad['stage']='final'; rc.write(m,bad)
        try: rc.freeze(m); raise AssertionError('final without gate accepted')
        except ValueError: checks.append('reject final without visual evidence')
    results['tests']=checks; results['status']='PASS'; results['scope']='Local CPU fixture; not Blender render-time or credit evidence'; results['python']=sys.version.split()[0]; import PIL; results['pillow']=PIL.__version__; results['ffmpeg']=subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0]
    return results
if __name__=='__main__':
    results=test(); print(json.dumps(results,indent=2));
    if len(sys.argv)>1: rc.write(Path(sys.argv[1]),results)
