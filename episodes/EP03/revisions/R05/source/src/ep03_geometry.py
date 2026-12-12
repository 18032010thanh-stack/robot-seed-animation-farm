"""Planar shapes, depth-sorted in Blender. Core identity uses the approved EP01 joints."""
from math import sin,cos,pi,hypot
WHITE=(242,242,242);ROPE=(143,149,154);ROPE_BACK=(105,110,116);RED=(153,22,38)
def shapes(frame):
    result=[]
    def poly(pts,c,z):result.append((pts,c,z))
    def disc(x,y,r,c,z,n=40):
        poly([(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n)],c,z)
    def segment(a,b,width,c,z,cap=True):
        dx=b[0]-a[0];dy=b[1]-a[1];l=hypot(dx,dy);r=width/2
        if l<1e-7:return disc(a[0],a[1],r,c,z,16)
        xx=-dy/l*r;yy=dx/l*r
        poly([(a[0]+xx,a[1]+yy),(b[0]+xx,b[1]+yy),(b[0]-xx,b[1]-yy),(a[0]-xx,a[1]-yy)],c,z)
        if cap:disc(*a[:2],r,c,z+.00001,16);disc(*b[:2],r,c,z+.00001,16)
    def path(pts,width,c,z):
        for a,b in zip(pts,pts[1:]):segment(a,b,width,c,z,False)
        for p in pts:disc(*p[:2],width/2,c,z+.00001,16)
    # Floor shadow is kept in the original Skia background; these are the
    # actual planar animated meshes rendered by Blender.
    for mark in frame.get("blood_marks",[]):
        x,y,rad=mark["x"],mark["y"],mark["radius"]
        poly([(x+rad*cos(2*pi*i/20)*1.7,y+rad*sin(2*pi*i/20)*.48) for i in range(20)],(132,23,38),.07)
    for a in frame["actors"]:
        p=a["points"];rope=a["rope"];pts=rope["points"]
        for k,trail in enumerate(rope.get("trails",[])):
            reduced=trail[::2]
            color=(72,74,79) if k==0 else (44,46,51)
            for u,v in zip(reduced,reduced[1:]):
                segment(u,v,2.7 if k==0 else 1.6,color,.36 if (u[2]+v[2])*.5>=0 else .085,False)
        for i,(u,v) in enumerate(zip(pts,pts[1:])):
            front=(u[2]+v[2])*.5>=0 and rope["held"]
            z=.42 if front else .10
            segment(u,v,4.4,ROPE if front else ROPE_BACK,z,False)
            disc(*u[:2],2.2,ROPE if front else ROPE_BACK,z+.00001,12)
        disc(*pts[-1][:2],2.2,ROPE,.42,12)
        # Approved stroke and head shape. Joint round caps reproduce Skia's
        # round path ends; no new anatomical rig or realistic material.
        for chain in a["chains"]:path([p[k] for k in chain],a["line_width"],WHITE,.28)
        disc(*p["head"],a["head_radius"],WHITE,.30,72)
        # Small low-contrast physical handles remain connected to rope ends.
        handles=rope["handles"]
        if rope["held"]:
            wl=p["wrist_r"] if rope["mode"]=="one_arm" else p["wrist_l"]
            for h,w in zip(handles,(wl,p["wrist_r"])):
                segment((w[0],w[1]-7),h,7.5,(175,178,181),.51,True)
        else:
            for h in handles:segment((h[0]-5,h[1]-1),(h[0]+7,h[1]+1),7,(110,114,117),.18)
        if a.get("strain",0.)>.01 and a["name"]=="obsession":
            for side in ("l","r"):
                if "arm_"+side in a["hidden_limbs"]:continue
                w=p["wrist_"+side];el=p["elbow_"+side]
                # Flat symbolic red grip mark, no realistic wound details.
                strain=a["strain"]
                shoulder=p["shoulder_"+side]
                chain=[w,el,shoulder] if frame["day"]==365 else [w,el]
                path(chain,5.0+3.0*strain,(int(242-79*strain),int(242-212*strain),int(242-198*strain)),.56)
                disc(w[0],w[1],4.5+3*strain,(161,26,42),.57,24)
            if "arm_l" in a["hidden_limbs"]:
                disc(*p["shoulder_l"],7.5,(177,28,43),.56)
    for d in frame.get("blood_drops",[]):
        x,y,rad=d["x"],d["y"],d["radius"]
        segment((x,y-d["length"]),(x,y),rad*1.65,(170,24,41),.62,True)
        disc(x,y,rad,(194,34,48),.63,16)
    for arm in frame["detached_arms"]:
        path(arm["points"],arm["line_width"],WHITE,.59)
        disc(*arm["cut_point"],7.5,(177,28,43),.60)
    return result
