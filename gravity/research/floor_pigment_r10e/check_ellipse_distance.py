"""Check the shader's nearest-point math, never a Blender render."""
from pathlib import Path
import numpy as np,json
from scipy.optimize import minimize_scalar

def estimate(a,b,x,y,kind):
    cast=np.float32 if kind=='float32' else float
    add=lambda x,y:cast(cast(x)+cast(y))
    sub=lambda x,y:cast(cast(x)-cast(y))
    mul=lambda x,y:cast(cast(x)*cast(y))
    div=lambda x,y:cast(cast(x)/cast(y))
    a,b,x,y=map(cast,(a,b,x,y));difference=sub(mul(b,b),mul(a,a))
    theta=cast(np.arctan2(mul(y,a),mul(x,b)))
    for _ in range(4):
        sn,cs=cast(np.sin(theta)),cast(np.cos(theta))
        first=add(mul(mul(sn,cs),difference),sub(mul(mul(x,sn),a),mul(mul(y,cs),b)))
        second=add(mul(sub(mul(cs,cs),mul(sn,sn)),difference),add(mul(mul(x,cs),a),mul(mul(y,sn),b)))
        theta=cast(np.clip(sub(theta,div(first,max(second,cast(1e-7)))),0,np.pi/2))
    rx=sub(x,mul(cast(np.cos(theta)),a));ry=sub(y,mul(cast(np.sin(theta)),b))
    return float(cast(np.sqrt(add(mul(rx,rx),mul(ry,ry)))))

rows=[]
for a,b,w in [(286.,37.,3.),(107.,17.,1.85)]:
    worst={k:0. for k in ('float64','float32')};details={}
    for theta in np.linspace(0,np.pi/2,101):
        p=np.array([a*np.cos(theta),b*np.sin(theta)]);normal=np.array([np.cos(theta)/a,np.sin(theta)/b]);normal/=np.linalg.norm(normal)
        for offset in np.linspace(-w,w,31):
            x,y=np.abs(p+normal*offset)
            opt=minimize_scalar(lambda q:(x-a*np.cos(q))**2+(y-b*np.sin(q))**2,bounds=(0,np.pi/2),method='bounded',options={'xatol':1e-13})
            expected=np.sqrt(min(opt.fun,(x-a)**2+y*y,x*x+(y-b)**2))
            for kind in worst:
                distance=estimate(a,b,x,y,kind);err=abs(distance-expected)
                if err>worst[kind]:worst[kind]=err;details[kind]={'theta':float(theta),'offset':float(offset),'distance':distance,'reference':float(expected)}
    rows.append({'a':a,'b':b,'ribbon_half_width':w,'max_error_design_px':worst,'worst':details,'samples':3131})
assert max(max(r['max_error_design_px'].values()) for r in rows)<.001
out={'method':'4 Newton steps nearest point against bounded scalar minimizer including endpoints; every Math operation cast tofloat32 in float32 check','rows':rows,'image_inputs':0,'renders':0}
(Path(__file__).resolve().parent/'ellipse_distance_check.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
