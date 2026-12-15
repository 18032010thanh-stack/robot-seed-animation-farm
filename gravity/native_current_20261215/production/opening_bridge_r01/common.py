"""Small geometry helpers for the observed bridge shots; no raster inputs."""
import math, random, re
from native import path_points, mix, rgba
from drawing import Actor, INK

def clamp(x,a=0,b=1): return max(a,min(b,x))
def lerp(a,b,t): return a+(b-a)*t
def ease(t): t=clamp(t);return t*t*(3-2*t)
def keyed(f,keys):
    if f<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:return lerp(x,y,(f-a)/(b-a))
    return keys[-1][1]
def pose(c,cx,cy,scale=1,angle=0,pivot=(0,0),sy=None):
    sy=scale if sy is None else sy;a=math.cos(angle);b=math.sin(angle)
    return Actor(c,(a*scale,-b*sy,b*scale,a*sy,cx-a*scale*pivot[0]+b*sy*pivot[1],cy-b*scale*pivot[0]-a*sy*pivot[1]))

class ArtAdapter:
    """Preserves the copied asset's shape API and splits separate stroke moves."""
    def __init__(self,d):self.d=d
    def shape(self,p,fill,z=0,stroke=INK,width=1):self.d.path(p,fill,stroke,width)
    def poly(self,p,fill,z=0):self.d.path(p,fill,None)
    def stroke(self,p,color,width,z=0):
        chunks=re.findall(r'[Mm][^Mm]*',p) if isinstance(p,str) else [p]
        for q in chunks:self.d.line(q,color,width)
    def ellipse(self,x,y,rx,ry,fill,z=0,**kwargs):self.d.ellipse(x,y,rx,ry,fill,None,**kwargs)

def bilinear(q,u,v):
    a,b,c,d=q
    return (lerp(lerp(a[0],b[0],u),lerp(d[0],c[0],u),v),lerp(lerp(a[1],b[1],u),lerp(d[1],c[1],u),v))
def subquad(q,u0,v0,u1,v1):return [bilinear(q,u0,v0),bilinear(q,u1,v0),bilinear(q,u1,v1),bilinear(q,u0,v1)]
def arc(d,x,y,rx,ry,a,b,color,width=1,steps=56):
    d.line([(x+rx*math.cos(lerp(a,b,i/steps)),y+ry*math.sin(lerp(a,b,i/steps))) for i in range(steps+1)],color,width)

def radial(d,x,y,r,inner,outer,n=32,aspect=1):
    # Native nested surfaces make a local pool of light, not a raster gradient.
    for i in range(n,0,-1):
        t=i/n;d.ellipse(x,y,r*t,r*t*aspect,mix(inner,outer,t*t),None,n=64)

def gradient(d,top,bottom,bounds=(-200,-200,1160,740),steps=56):
    x0,y0,x1,y1=bounds
    for i in range(steps):
        y=lerp(y0,y1,i/steps);yy=lerp(y0,y1,(i+1)/steps)
        d.path([(x0,y),(x1,y),(x1,yy+.1),(x0,yy+.1)],mix(top,bottom,i/(steps-1)),None)

def chip(d,x,y,r,color,rng,stretch=1,stroke=None):
    n=rng.randrange(6,11);pts=[]
    for i in range(n):
        a=math.tau*i/n;rr=r*rng.uniform(.4,1)
        pts.append((x+math.cos(a)*rr*stretch,y+math.sin(a)*rr))
    d.path(pts,color,stroke,.5)

def drifting_dust(d,f,seed=741,count=22,brightness=1):
    rng=random.Random(seed)
    for i in range(count):
        x=(rng.uniform(-30,990)+(f-854)*rng.uniform(-.8,.7))%1020-30
        y=(rng.uniform(-20,560)+(f-854)*rng.uniform(.2,1.6))%580-20
        r=rng.uniform(.55,3.1)
        d.ellipse(x,y,r,r*rng.uniform(.3,1.1),mix('6E6665','D3C3A0',brightness*rng.uniform(.1,.65)),None,angle=rng.uniform(-2,2),n=14)

def resample(p,n=88,closed=True):
    pts=path_points(p,14)
    if closed:pts=pts+[pts[0]]
    lengths=[0]
    for a,b in zip(pts,pts[1:]):lengths.append(lengths[-1]+math.dist(a,b))
    out=[];j=0
    for i in range(n):
        t=lengths[-1]*i/(n if closed else n-1)
        while j<len(lengths)-2 and lengths[j+1]<t:j+=1
        w=(t-lengths[j])/(lengths[j+1]-lengths[j] or 1)
        out.append((lerp(pts[j][0],pts[j+1][0],w),lerp(pts[j][1],pts[j+1][1],w)))
    return out

def morph(d,a,b,t,fill=None,stroke=INK,width=1,closed=True):
    aa=resample(a,closed=closed);bb=resample(b,closed=closed)
    d.path([(lerp(x,u,t),lerp(y,v,t)) for (x,y),(u,v) in zip(aa,bb)],fill,stroke,width,closed=closed)

