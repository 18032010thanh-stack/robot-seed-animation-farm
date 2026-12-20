import math
import sys
import draw
from draw import EPISODES, FPS, SCENES, band, hinge

class DataOnly:
    def __getattr__(self,name):
        return lambda *args: None

def check(ep):
    data=EPISODES[ep]
    assert len(data['samples'])==12 and data['samples']==sorted(data['samples'])
    assert all(0<t<data['duration'] for t in [*data['samples'],*data['impact'],data['cover']])
    # Execute every scene with the drawing calls replaced by no-ops.
    draw.c=DataOnly()
    def noop(*args,**kwargs): pass
    for name in 'rect line dot poly text glow grad backdrop ring'.split():
        setattr(draw,name,noop)
    previous={}
    def measure(x,y,t,col,**kw):
        head,wrist=draw.person(x,y,t,col,**kw)
        assert all(math.isfinite(abs(v)) for v in [head,*wrist])
        if col in previous:
            a=previous[col]
            assert abs(a-head)<32, (ep,t,col,a,head)
        previous[col]=head
    draw.actor=measure
    for n in range(data['duration']*FPS):
        t=n/FPS
        SCENES[ep-1](t)
        assert 0<=band(t,1,2,5,6)<=1
        for L, span in ((27,51),(34,63)):
            direction=math.cos(t)+math.sin(t)*1j
            a=t-39j
            b=a+span*direction
            p=hinge(a,b,L,1)
            assert abs(abs(p-a)-L)<1e-9 and abs(abs(p-b)-L)<1e-9
    print(f"Episode {ep}: all {data['duration']*FPS} poses, timeline and joint solver checked")

if __name__=='__main__':
    check(int(sys.argv[1]))
