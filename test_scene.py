import math
import sys
from draw import EPISODES, FPS, SCENES, actor, band, key, hinge

def check(ep):
    data=EPISODES[ep]
    assert len(data['samples'])==12 and data['samples']==sorted(data['samples'])
    assert all(0<t<data['duration'] for t in [*data['samples'],*data['impact'],data['cover']])
    assert data['duration'] in range(28,32) and 0 < data['offset'] < 145
    # Floor support and reach helpers. This suite creates no rendered image.
    for n in range(data['duration']*FPS):
        t=n/FPS
        assert 0<=band(t,1,2,5,6)<=1
        for L, span in ((27,51),(34,63)):
            direction=math.cos(t)+math.sin(t)*1j
            a=t-39j
            b=a+span*direction
            p=hinge(a,b,L,1)
            assert abs(abs(p-a)-L)<1e-9 and abs(abs(p-b)-L)<1e-9
    print(f"Episode {ep}: timeline, review samples and joint solver checked")

if __name__=='__main__':
    check(int(sys.argv[1]))
