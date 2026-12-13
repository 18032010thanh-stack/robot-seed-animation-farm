"""Second pass. Track the fob and switch using color ROIs on the compressed master."""
import csv,subprocess,sys,json
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
def read(path):
    cmd=['ffmpeg','-loglevel','error','-i',str(path)]
    data=subprocess.check_output(cmd+['-an','-vf',"select='between(n,348,373)+between(n,554,580)',scale=540:960",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'])
    im=np.frombuffer(data,np.uint8).reshape(-1,960,540,3)
    assert len(im)==53
    return im
def measure(path,out):
    data=read(path)
    results=[]
    for t,img in enumerate(data[:26]):
        r,g,b=img.astype(float).transpose(2,0,1)
        y,x=np.indices(r.shape)
        # Salmon cel skin, independent of cool metal and yellow button
        finger=(r>165)&(g>93)&(g<205)&(b>117)&(r-g>22)&(g-b<40)&(r-b>32)&(y>562)&(x<400)&(x>145)
        mask=nd.binary_opening(finger,iterations=3)
        if not mask.any():continue
        tip=np.argwhere(mask);y0=tip[:,0].min();x0=tip[tip[:,0]<=y0+3,1].mean()
        delta=np.hypot(y0-683,x0-252)
        results.append((t+348,'tip',round(x0,1),y0,round(delta,1)))
    for t,img in enumerate(data[26:]):
        r,g,b=img.astype(float).transpose(2,0,1)
        y,x=np.indices(r.shape)
        # Non-reflecting black housing, large enough to reject edge noise
        dark=(np.maximum(np.maximum(r,g),b)<54)&(y>238)&(y<753)
        lab,n=nd.label(nd.binary_opening(dark,iterations=3))
        if n:
            a=np.argmax(np.bincount(lab.ravel())[1:])+1
            p=np.argwhere(lab==a);cy,cx=p.mean(0)
            results.append((t+554,'fob',round(cx,1),round(cy,1),''))
    with open(out,'w') as fp:
        w=csv.writer(fp);w.writerow(['frame','type','x_540','y_960','distance_to_button_540']);w.writerows(results)
if __name__=='__main__':measure(*sys.argv[1:])
