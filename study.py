from edit import *
def draw(f):
    begin()
    if f<35:
        t=f-11
        m='doubt' if t<3 else 'shut'
        actor(308+8*sin(f*.23),442+key(t,(0,-7),(7,0),(14,-17),(22,-3)),1.12,f,'cross',m,mouth(t) if 3<=t<=16 else 0,turn=-.28,tilt=.08+.055*sin(t*.26),brow=2)
        sub='Nah' if f<25 else 'too small'
    elif f<68:
        t=f-53
        actor(274,438+5*sin(t*.5),1.18,f,'offer','squint' if t<10 else 'doubt',mouth(t) if t<9 else 0,turn=-.33,tilt=.07+sin(t*.48)*.05,gesture=key(t,(0,-.8),(4,1.05),(10,.54),(14,.83)))
        sub='too big'
    else:
        t=f-366;z=key(t,(3,0),(15,.42),(25,1),(37,.86),(46,.66))
        actor(419+sin(t*.16)*4,477,.644,f,'lean','smug',turn=-.81,tilt=-.085,blink=1 if t in(25,26) else 0,lean=.045)
        # arm behind, near hand gesturing away from chest
        a=[((-138,301),(-102+177*z,398-166*z),'hang' if t<10 else 'palm',.04 if t<10 else 1.1),
           ((127,262),(145+103*z,363-181*z),'hang' if t<9 else 'palm',0 if t<9 else .76)]
        actor(122+z*12,475+8*sin(.28*t),.665,f,'ask','squint' if t>20 else 'doubt',mouth(t),turn=.89,tilt=.12-.13*z,lean=.05*(1-z),g=True,arms=a)
        if t>=10:
            push(122+z*12,475+8*sin(.28*t),0,.665)
            arm((-90,157),*a[0][:2],-1,True,'palm',1.09)
            pop()
        sub='BRO!' if f<377 else ('you said' if f<391 else 'you got a new house!')
    bg=pan(park,1.042+.016*sin(f*.16),5*sin(f*.18)) if f<68 else pan(door,1.028+.017*sin(f*.087))
    return titlecard(comp(bg),"GUY'S DREAM HOUSE:",sub)
if __name__=='__main__':
    os.makedirs('export',exist_ok=True)
    park=Image.open('plates/park.png').convert('RGB').filter(ImageFilter.GaussianBlur(11))
    door=Image.open('plates/shutter.png').convert('RGB')
    film=Film('export/motion-study.mp4')
    for f in [*range(11,35),*range(53,68),*range(366,413)]:
        im=draw(f)
        if f in (12,16,24,27,31,53,55,59,64,67,369,385,396,405,411):im.save('export/f%03d.jpg'%f,quality=96)
        film.write(im)
    film.close()
