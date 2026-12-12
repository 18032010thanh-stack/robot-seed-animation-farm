from pathlib import Path
import sys,cv2 as cv,numpy as np
import json
cv.setNumThreads(2)
def quality(a,b):
 a=cv.cvtColor(a,cv.COLOR_BGR2GRAY);b=cv.cvtColor(b,cv.COLOR_BGR2GRAY)
 err=cv.absdiff(a,b);v,w=a.astype('f'),b.astype('f')
 def blur(x):return cv.GaussianBlur(x,(11,11),1.5)
 x,y=blur(v),blur(w);xx,yy,xy=x*x,y*y,x*y
 A=blur(v*v)-xx;B=blur(w*w)-yy;C=blur(v*w)-xy
 sm=((2*xy+6.5025)*(2*C+58.5225))/((xx+yy+6.5025)*(A+B+58.5225))
 return {'mae':round(float(err.mean()),3),'ssim':round(float(sm.mean()),5),'peak_fraction':round(float((err>32).mean()),6),'bad_title':round(float(err[70:93,55:215].mean()),3)}
def boards(pairs,r,cols=2,width=228):
 h=int(width*16/9);ww=width*2;h0=h+40
 for k in range(0,len(pairs),cols*3):
  group=pairs[k:k+cols*3];rows=(len(group)+cols-1)//cols
  page=np.full((rows*h0+10,cols*(ww+18)+10,3),(28,23,21),'uint8')
  for j,(n,ref,out,q) in enumerate(group):
   x=12+j%cols*(ww+18);y=8+(j//cols)*h0
   for i,im in enumerate([ref,out]):
    a=x+i*width
    page[y+28:y+28+h,a:a+width]=cv.resize(im,(width,h),interpolation=cv.INTER_AREA)
    label=f'F{n:03d}   SOURCE' if i==0 else 'BLENDER  /  '+r
    cv.putText(page,label,(a+4,y+19),cv.FONT_HERSHEY_DUPLEX,.48,(214,222,231) if i==0 else (112,223,251),1,cv.LINE_AA)
  cv.imwrite('outputs/'+r+'_'+str(1+k//(cols*3))+'.jpg',page,[cv.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
 a=np.memmap('work/tiny.raw',mode='r',dtype='uint8').reshape(-1,480,270,3)
 r=sys.argv[1];pairs=[]
 import base64
 for path in Path('work').glob(r+'-*.jpg.b64'):
  path.with_suffix('').write_bytes(base64.b64decode(path.read_bytes()))
 for path in sorted(Path('work').glob(r+'-*.jpg')):
  n=int(path.stem.split('-')[1]);im=cv.imread(str(path));ref=np.ascontiguousarray(a[n,:,:,::-1])
  out=cv.resize(im,(270,480),interpolation=cv.INTER_AREA)
  q=quality(ref,out);pairs.append((n,ref,out,q))
 boards(pairs,r)
 stats={n:q for n,_,_,q in pairs}
 Path('work/'+r+'.json').write_text(json.dumps(stats,indent=1))
 print(r,len(pairs),{k:round(float(np.mean([q[k] for q in stats.values()])),5) for k in pairs[0][3]})
 print(sorted([(n,q['ssim'],q['mae']) for n,q in stats.items()],key=lambda t:t[1])[:9])
