"""Inspect the R06 rig before rendering. Run from the checkout with python3 film/check_motion.py."""
import math
import race as film

def evaluate():
    film.spark=lambda *args, **kwargs: None
    feet_before=None
    shift=[]
    support=[]
    checks=[]
    for frame in range(round(film.cuts[1]*60)):
        t=film.T=frame/60
        hip, shoulder, feet, hands, slant=film.pose6(t)
        if feet_before:
            shift.append((max(abs(a-b) for a,b in zip(feet, feet_before)),t))
        feet_before=feet
        assert max(abs(foot-hip) for foot in feet) < 68.2, frame
        assert max(abs(hand-shoulder) for hand in hands) < 54.05, frame
        if not 17.17<t<20.53:
            support.append((max(f.imag+10*math.sin(a)+3-film.Y for f,a in zip(feet,slant)),t))
        # Sample joints only. Inspect the full rendered silhouette separately.
        for at in (8.01,9.39,14.77,31.37,38.94):
            u=t-at
            if abs(u)>1.25: continue
            if at==31.37:
                angle=-1.02*math.sin((t-24)*math.tau/7.37)
                center=51+397j+film.down(math.degrees(angle),175)
                w,h=40,27
            else:
                gap=190*(1-film.ramp(u,-.19,0)**2)
                if at==8.01:
                    gap=76+113*(1-film.sm(u,-1.15,-.64))-76*film.ramp(u,.53,.75)**2
                center=complex(film.pos(at)-(0 if at==8.01 else 87),film.Y-gap-25)
                angle,w,h=0,37,25
            head=shoulder+film.down(164 if at<30 else 168,19)
            for p,r in [(head,11),(hip,5),(shoulder,5)]+[(k,3) for k in hands+feet]:
                delta=(p-center)*film.vec(angle)
                dist=math.hypot(max(0,abs(delta.real)-w),max(0,abs(delta.imag)-h))-r
                checks.append((dist,at,t))
    print('Largest ankle step:',max(shift))
    print('Deepest toe contact:',max(support))
    for at in sorted(set(c[1] for c in checks)):
        print('Approximate clearance:',min(c for c in checks if c[1]==at))
    assert max(shift)[0]<12 and max(support)[0]<.02 and min(checks)[0]>0

if __name__=='__main__':
    evaluate()
