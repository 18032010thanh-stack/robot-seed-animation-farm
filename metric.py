"""Paired measurements from decoded frames, not a similarity score."""
import csv,subprocess,sys,numpy as np
from pathlib import Path
nums=[*range(11,35),*range(53,68),*range(366,413)]
def read(path,ref=False):
    spec="select='between(n,11,34)+between(n,53,67)+between(n,366,412)'," if ref else ''
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-vf',spec+'scale=270:480','-fps_mode','passthrough','-an','-pix_fmt','rgb24','-f','rawvideo','-'])
    frames=np.frombuffer(raw,np.uint8).reshape(-1,480,270,3).astype(np.float32)
    assert len(nums)==len(frames)
    return frames
def calc(im,f):
    y,x=np.indices(im.shape[:2])
    r,g,b=im.transpose(2,0,1)
    red=(r>105)&(r>g*2.15)&(r>b*1.97)&(y>100)
    if f>300:red&=x>136
    sel=(r>154)&(r>g*1.13)&(g>b*.95)&(b>76)&(y>135)&(y<286)&((x>168) if f>300 else ((x>79)&(x<187)))
    return [round(v,2) for v in [x[red].mean()*4,y[red].mean()*4,red.mean()*100,x[sel].mean()*4,y[sel].mean()*4]]
def measure(ref,study,path):
    a,b=read(ref,True),read(study)
    with open(path,'w') as fp:
        w=csv.writer(fp)
        w.writerow(['frame','time']+[s+x for s in ['ref_','test_']for x in ('red_x','red_y','red_pct','skin_x','skin_y','delta')])
        for i,f in enumerate(nums):
            line=[f,round(f/24,5)]
            for q in (a,b):
                line+=calc(q[i],f)+[round(float(np.abs(q[i,120:]-q[i-1,120:]).mean()),3) if f not in (11,53,366) else 0]
            w.writerow(line)
if __name__=='__main__':measure(*sys.argv[1:])
