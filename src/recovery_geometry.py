"""Native Blender mesh primitives. Base from EP04 geometry; new glove/tuck overlays."""
from src.ep04_geometry import clip,TOP,H,W,WHITE,BACK,RED
from math import sin,cos,pi,hypot

def shapes(frame):
    result=[]
    def poly(pts,c,z):
        pts=clip(pts)
        if len(pts)>=3:result.append((pts,c,z))
    def disc(x,y,r,c,z,n=32):
        poly([(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n)],c,z)
    def path(points,w,c,z):
        for a,b in zip(points,points[1:]):
            dx=b[0]-a[0];dy=b[1]-a[1];d=hypot(dx,dy)
            if d>1e-8:
                xx=-dy/d*w/2;yy=dx/d*w/2
                poly([(a[0]+xx,a[1]+yy),(b[0]+xx,b[1]+yy),(b[0]-xx,b[1]-yy),(a[0]-xx,a[1]-yy)],c,z)
        for p in points:disc(*p,w/2,c,z+.0001,24)
    for a in frame['actors']:
        p=a['points'];lw=a['line_width']
        # Exact original chain layout and stroke/head radii.
        for j in [2,4]:path([p[k] for k in a['chains'][j]],lw,BACK,.15)
        for j in [0,1,3,5]:path([p[k] for k in a['chains'][j]],lw,WHITE,.25)
        disc(*p['head'],a['head_radius'],WHITE,.33,72)
        for k in ['l','r']:
            ax,ay=p['ankle_'+k]
            # Draw sole over ankle: never below floor if planted.
            facing=-1 if a.get('turned') else 1
            path([(ax,ay+1),(ax+facing*17,ay+1)],12,WHITE if k=='r' else BACK,.29)
            if a.get('gloves'):
                x,y=p['wrist_'+k];c=(169,30,45) if a['name']=='obsession' and frame['day']>=100 else WHITE if k=='r' else BACK
                disc(x,y,13,c,.36,32)
    return result
