"""Correct seven native blink frames against all27 exact source eyes.

The immutable bridge actor, proportions, shading and camera remain in their
original modules. This scoped adapter corrects eyelid timing only.
"""
import argparse,hashlib,importlib.util,json,math,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'opening_bridge_r01'/'entry.py'
sp=importlib.util.spec_from_file_location('frozen_bridge_for_blink_r02',BASE)
M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
ACT=M.draw_actors.__globals__
ORIGINAL_HEAD=ACT['receiver_head']
CLOSED={1022:0,1023:0,1024:0,1025:.16,1026:.50,1027:.84,1028:1}
CURRENT=None

def corrected_head(d,closed=0,turn=0):
    if CURRENT not in CLOSED:raise RuntimeError('Blink correction called outside exact scope')
    c=CLOSED[CURRENT]
    class EyeFilter:
        def __getattr__(self,name):return getattr(d,name)
        def ellipse(self,x,y,*args,**kwargs):
            for ex,ey in [(610+turn*55,307),(689+turn*55,302)]:
                if (abs(x-ex)<.001 and abs(y-ey)<.001) or (abs(x-ex-3)<.001 and abs(y-ey+7)<.001):return
            return d.ellipse(x,y,*args,**kwargs)
    # Preserve the immutable head construction, omitting only its two pupils.
    ORIGINAL_HEAD(EyeFilter(),closed=0,turn=turn)
    ink=ORIGINAL_HEAD.__globals__['INK']
    def clipped_ellipse(cx,cy,rx,ry,cut):
        poly=[(cx+rx*math.cos(i*math.tau/64),cy+ry*math.sin(i*math.tau/64)) for i in range(64)];out=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            aa=a[1]>=cut;bb=b[1]>=cut
            if aa:out.append(a)
            if aa!=bb:
                t=(cut-a[1])/(b[1]-a[1]);out.append((a[0]+t*(b[0]-a[0]),cut))
        return out
    for left in (True,False):
        x=(610 if left else 689)+turn*55;y=307 if left else 302;rx=12.2*(1-turn*.28 if not left else 1)
        if c==0:
            d.ellipse(x,y,rx,18.2,ink,None,n=56);d.ellipse(x+3,y-7,3.9,4,'EEE9EC',None,n=28)
        else:
            cut=y-18.2+28.4*c
            pupil=clipped_ellipse(x,y-8*c,rx,18.2,cut)
            if c<1 and len(pupil)>2:d.path(pupil,ink,None)
            glint=clipped_ellipse(x+3,y-7-8*c,3.9,4,cut)
            if c<1 and len(glint)>2:d.path(glint,'EEE9EC',None)
            d.line([(x-17,cut),(x+17,cut)],ink,3.8)
            d.ellipse(x-17,cut,1.9,1.9,ink,None,n=18);d.ellipse(x+17,cut,1.9,1.9,ink,None,n=18)

def build(f,args):
    global CURRENT
    CURRENT=f;ACT['receiver_head']=corrected_head
    try:scene,stats=M.build(f,args.width,args.height,args.samples,args.threads)
    finally:ACT['receiver_head']=ORIGINAL_HEAD
    scene['correction']='Source eyes open through1024; closure1025..1028. Only seven frames replaced.'
    stats['corrected_eyelid_closed']=CLOSED[f]
    return scene,stats

def source_hashes():
    root=HERE.parents[1];paths=sorted((HERE.parent/'opening_bridge_r01').glob('*.py'))+[HERE.parent/'opening_r01/native.py',HERE/'entry.py']
    return sorted([{'path':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths],key=lambda q:q['path'])

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if not set(frames).issubset(CLOSED):raise ValueError('Exact correction scope1022..1028 only')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    receipt={'schema':'gravity-child-blink-r02/1','status':'CANDIDATE_NOT_FINAL','backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'source_files':source_hashes(),'frames':[]}
    for f in frames:
        ts=time.perf_counter();s,stats=build(f,a);s.frame_set(f);p=out/f'F{f:06d}.png';s.render.filepath=str(p)
        if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'CHILD_BLINK_R02_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True);stats.update(frame=f,path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=[a.width,a.height],samples=a.samples,build_render_seconds=time.perf_counter()-ts,visual_final=False);receipt['frames'].append(stats);(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'frames':frames,'visual_final':False}))
if __name__=='__main__':main()
