"""Observed service-window push, native reflection and reusable TV portraits.

The TV consists of evaluated editable meshes from the frozen four-portrait
helper. It is projected into an authored quadrilateral; no raster plate exists.
"""
import importlib.util,math,random
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
E=module('window_reflection_native_draw',ROOT/'origin_home_r01/environment.py')
V=module('window_reflection_frozen_four_portraits',ROOT/'chamber_tv_4886_r01/art.py')
INK='#25243e'
TV={
7632:[(449,254),(518,237),(519,291),(450,302)],
7636:[(449,254),(518,237),(519,291),(450,302)],
7640:[(446,251),(521,233),(522,293),(447,305)],
7644:[(440,248),(531,223),(533,298),(441,314)],
7648:[(431,242),(550,210),(552,305),(431,327)],
7652:[(415,235),(566,194),(569,315),(415,344)],
7656:[(399,229),(580,177),(583,323),(399,361)],
7660:[(379,217),(590,158),(592,330),(380,369)],
7666:[(365,207),(602,144),(605,339),(366,383)],
7672:[(355,201),(609,132),(613,344),(357,394)],
7680:[(350,196),(616,125),(621,350),(350,398)],
7691:[(348,195),(622,123),(628,352),(346,400)]}
HEAD={7632:(439,254,33),7636:(439,254,33),7644:(428,247,43),7652:(405,229,64),7660:(363,211,96),7672:(337,198,118),7691:(328,192,128)}

def keyed(keys,f):
    fs=sorted(keys)
    if f<=fs[0]:return keys[fs[0]]
    for a,b in zip(fs,fs[1:]):
        if f<=b:
            t=(f-a)/(b-a)
            def mix(x,y):return [mix(xx,yy) for xx,yy in zip(x,y)] if isinstance(x,(list,tuple)) else x*(1-t)+y*t
            return mix(keys[a],keys[b])
    return keys[fs[-1]]

def near(frame,x,y):
    q=keyed(TV,frame);width=q[1][0]-q[0][0];scale=1+((width/69)-1)*1.63
    return 475+(x-475)*scale,274+(y-274)*scale

def quad_map(q,u,v):
    return tuple(q[0][k]*(1-u)*(1-v)+q[1][k]*u*(1-v)+q[2][k]*u*v+q[3][k]*(1-u)*v for k in range(2))

def homography(q):
    a=[];b=[]
    for (u,v),(x,y) in zip([(0,0),(1,0),(1,1),(0,1)],q):
        a.extend([[u,v,1,0,0,0,-x*u,-x*v],[0,0,0,u,v,1,-y*u,-y*v]]);b.extend([x,y])
    h=np.linalg.solve(np.asarray(a,dtype=float),np.asarray(b,dtype=float));return np.r_[h,1].reshape(3,3)

def project_points(h,xy):
    xy=np.asarray(xy,dtype=float);v=np.c_[xy,np.ones(len(xy))]@h.T;return v[:,:2]/v[:,2,None]

class WallDraw:
    def __init__(self,p,frame):self.p=p;self.frame=frame
    def pts(self,path):return [near(self.frame,x,y) for x,y in (E.lib.path(path) if isinstance(path,str) else path)]
    def poly(self,path,color,z,alpha=1):self.p.poly(self.pts(path),color,z,alpha=alpha)
    def line(self,path,color,width,z,alpha=1,closed=False):self.p.stroke(self.pts(path),color,width,z,alpha=alpha,closed=closed)
    def shape(self,path,color,z,stroke=INK,width=1.2):
        self.poly(path,color,z)
        if stroke:self.line(path,stroke,width,z+.01,closed=True)
    def ellipse(self,x,y,rx,ry,color,z,stroke=None,width=1,n=80,alpha=1):
        pts=[(x+rx*math.cos(i*math.tau/n),y+ry*math.sin(i*math.tau/n)) for i in range(n)];self.poly(pts,color,z,alpha)
        if stroke:self.line(pts,stroke,width,z+.01,closed=True,alpha=alpha)

def wall(frame):
    p=E.Draw('WINDOW_TV_NATIVE_METAL_WALL');d=WallDraw(p,frame);rng=random.Random(7632)
    d.poly([(-1200,-800),(1900,-800),(1900,1400),(-1200,1400)],'#3d3c55',-100)
    for row in range(-4,7):
        for col in range(-4,7):
            x=col*166;y=row*172-.26*x
            d.shape([(x,y),(x+166,y-43),(x+175,y+129),(x+7,y+172)],rng.choice(['#3f3d55','#38384f','#444058','#3c3b53']),-99.8,INK,1.3)
            for j in range(12):
                xx=x+rng.uniform(9,157);yy=y+rng.uniform(3,160)-.26*(xx-x);r=rng.uniform(3,16)
                pts=[(xx+math.cos(i*math.tau/9)*r*rng.uniform(.4,1.3),yy+math.sin(i*math.tau/9)*r*.7*rng.uniform(.5,1.4)) for i in range(9)]
                d.poly(pts,rng.choice(['#272b43','#565269','#656170','#454259']),-99.6,alpha=.50)
            for j in range(10):
                xx=x+rng.uniform(1,164);yy=y-.26*(xx-x)
                d.poly([(xx,yy-1),(xx+4,yy-4),(xx+9,yy-2),(xx+12,yy+4),(xx+6,yy+8),(xx+2,yy+4)],rng.choice(['#a29596','#827b88','#635d71']),-99.4,alpha=.7)
            for j in range(3):
                xx=x+rng.uniform(15,155);yy=y+rng.uniform(5,40)
                d.poly([(xx,yy),(xx+2,yy-2),(xx+4,yy+65),(xx+1,yy+74)],'#5c3640',-99.3,alpha=.55)
    for x in [309,633]:
        d.line([(x,-400),(x+10,900)],'#262942',5,-99)
        for y in range(-100,800,41):
            d.ellipse(x+8,y,3.7,4.6,'#66768a',-98.8,'#333a52',.7,n=20)
    # Vault details occupy the left edge in the establishing view only.
    def oval(rx,ry):
        pts=[]
        for i in range(150):
            a=i*math.tau/150;y=373+ry*math.sin(a);x=-28+rx*math.cos(a)-.38*(y-373);pts.append((x,y))
        return pts
    for layer,(rx,ry,col) in enumerate([(145,253,'#20263c'),(135,245,'#a17a1f'),(123,231,'#3c405a'),(106,210,'#51506b'),(91,191,'#34374f')]):d.shape(oval(rx,ry),col,-97+layer*.08,INK,1.1)
    for i in range(26):
        if i%2:continue
        pts=[]
        for rx,ry,k in [(135,245,i),(135,245,i+1),(123,231,i+1),(123,231,i)]:
            a=k*math.tau/26;y=373+ry*math.sin(a);pts.append((-28+rx*math.cos(a)-.38*(y-373),y))
        d.poly(pts,'#27283f',-96.58)
    for y in [233,325,421]:d.line([(-160,y+45),(83,y-35)],'#24283e',2,-96.5)
    d.shape('M-20 200 L28 186 L38 225 L-10 239 Z','#43465e',-96.2,INK,1.4)
    d.shape('M35 308 L67 299 L74 328 L41 337 Z','#4f4e64',-96.2,INK,1.2)
    # Tally chalk and the yellow sun are independent native marks.
    for row in range(12):
        for col in range(15):
            x=133+col*6.7;y=385+row*14-.23*(x-133)
            for j in range(4):d.line([(x+j,y),(x+j-.6,y+7)],'#b0a8b6',.55,-95.8,alpha=.7)
            d.line([(x-.3,y+5),(x+4,y+1)],'#b0a8b6',.55,-95.8,alpha=.7)
    circle=[(806+48*math.cos(i*math.tau/100),331+48*math.sin(i*math.tau/100)) for i in range(100)]
    d.line(circle,'#9a781e',3.5,-95.6,closed=True)
    for i in range(11):
        a=i*math.tau/11;d.line([(806+60*math.cos(a),331+60*math.sin(a)),(806+78*math.cos(a),331+78*math.sin(a))],'#a58322',4,-95.5)
    # Blue light pooling beneath the window is native translucent geometry.
    for i in range(12,0,-1):d.ellipse(420,456,85+i*10,48+i*5,'#638caf',-95.3+(12-i)*.001,alpha=.014,n=80)
    p.flush();E.material_grain(p,['#3f3d55','#38384f','#444058','#3c3b53'],75,.06)
    return p.objects

def aperture(frame):
    p=E.Draw('WINDOW_TV_NATIVE_FRAME');d=WallDraw(p,frame)
    q=[(295,151),(553,28),(561,364),(275,389)]
    # Shadow lip, steel surround and the visible deep blue recess.
    d.shape([(273,134),(604,-38),(611,420),(250,426)],'#5f7083',-80,'#2f304a',2)
    d.shape([(284,147),(574,9),(579,378),(270,402)],'#837f91',-79,'#36344d',1)
    d.shape(q,'#33374f',-78,'#26253f',2)
    d.poly([(295,151),(416,185),(553,139),(553,28)],'#2e2e48',-77)
    d.poly([(295,151),(416,185),(409,376),(275,389)],'#39485d',-76.8)
    d.poly([(416,185),(553,139),(561,364),(409,376)],'#655662',-76.5)
    d.line([(416,185),(409,376)],'#252a47',1.8,-76.4)
    d.line([(415,212),(555,166)],'#3a304b',1.3,-76.3)
    d.line([(450,174),(448,374)],'#74616a',.8,-76.2)
    d.shape([(478,211),(491,208),(497,211),(496,250),(478,252)],'#35334c',-75.8,INK,.8)
    d.poly([(484,212),(491,210),(495,212),(494,249),(484,251)],'#454059',-75.6)
    for x,y,rx,ry in [(276,179,4.7,6.3),(275,358,4.1,5.6),(568,47,7.1,8.7),(575,313,7.4,9.0)]:
        d.ellipse(x,y,rx,ry,'#292a4d',-69,n=36);d.ellipse(x+1,y+1,rx*.60,ry*.64,'#495574',-68.9,n=36)
    d.line([(567,405),(593,406),(593,420)],'#414761',1,-68.5)
    p.flush();return [near(frame,x,y) for x,y in q]

def clip_e(objects,q,name):
    space=V.C.clip_materials(objects,V.A.p2(q),name);space.location=(960,540,0);return space

def reflection(frame,q):
    p=E.Draw('WINDOW_CHILD_NATIVE_REFLECTION');cx,cy,r=keyed(HEAD,frame)
    def tr(path):return [(cx+x*r,cy+y*r) for x,y in (E.lib.path(path) if isinstance(path,str) else path)]
    def shape(path,col,z,alpha=.18):p.poly(tr(path),col,z,alpha=alpha)
    def line(path,col,w,z,alpha=.25):p.stroke(tr(path),col,w*r,z,alpha=alpha)
    # Hands rest on the waist; the mirror image remains behind the TV bezel.
    shape('M-.65 .9 L-.71 1.2 L-1.05 1.39 L-1.28 1.95 L-1.21 2.8 L-.92 3.05 L-.72 2.8 L-.98 2.55 L-.91 1.89 L-.57 1.63 L.57 1.62 L.92 1.9 L.98 2.55 L.72 2.8 L.92 3.05 L1.23 2.8 L1.28 1.95 L1.04 1.39 L.68 1.2 L.61 .9 Z','#c3b3b0',1,.15)
    shape('M-.70 1.19 Q0 1.46 .69 1.2 L.95 1.65 L.68 2.86 L.54 3.45 L-.54 3.45 L-.68 2.86 L-.96 1.64 Z','#a79b9f',2,.16)
    line('M-.68 1.2 Q0 1.6 .68 1.2','#5e5666',.018,2.1,.16)
    shape('M-.95 1.57 L-.73 1.85 L-.6 2.58 L-.70 2.96 L-.98 2.62 L-1.06 2.2 Z','#ddd0c9',2.2,.15)
    shape('M.95 1.57 L.73 1.85 L.6 2.58 L.70 2.96 L.98 2.62 L1.06 2.2 Z','#ddd0c9',2.2,.15)
    p.ellipse(cx,cy,r,r*1.02,'#d9c6ba',3,n=120,alpha=.19)
    p.ring(cx,cy,r,r*1.02,'#b0a6af',r*.025,3.1,n=120,alpha=.18)
    for x in [-.4,.3]:
        line([(x-.15,-.40),(x+.15,-.38)],'#4d4559',.035,4,.27)
        if frame in [7667,7668]:line([(x-.12,-.15),(x+.1,-.11)],'#4d4559',.035,4.1,.27)
        else:shape([(x-.12,-.20),(x+.11,-.15),(x+.04,.02),(x-.04,.04)],'#4d4559',4.1,.24)
    line('M-.16 .28 L.18 .29','#54475c',.035,4.2,.26)
    glyphs={'1':'M0 0 L.04 -.03 L.04 .18','0':'M0 0 L.08 0 L.08 .18 L0 .18 Z','G':'M.09 .02 L.02 0 L0 .17 L.09 .18 L.09 .10 L.05 .10'}
    for i,ch in enumerate('100G'):
        pts=[(x-.40+i*.20,y+1.94) for x,y in E.lib.path(glyphs[ch])];line(pts,'#6c6270',.022,4.3,.22)
    p.flush();clip_e(p.objects,q,'native_reflection_aperture');return p.objects

def bezel_and_glass(frame,q):
    p=E.Draw('TV_NATIVE_BEZEL_AND_GLASS');v=keyed(TV,frame)
    cx=sum(x for x,y in v)/4;cy=sum(y for x,y in v)/4
    def expanded(s,dx=0,dy=0):return [(cx+(x-cx)*s+dx,cy+(y-cy)*s+dy) for x,y in v]
    p.poly(expanded(1.10,7,4),'#34304d',12)
    p.poly(expanded(1.065),'#262439',13);p.stroke(expanded(1.065),'#48405b',1.2,13.1,closed=True)
    p.poly(expanded(1.026),'#171b2b',14);p.stroke(expanded(1.026),'#737784',.7,14.1,closed=True)
    # Glass strokes belong to the near pane, with independent parallax.
    d=WallDraw(p,frame)
    d.poly([(350,184),(353,198),(480,375),(470,376)],'#c4d5da',40,alpha=.45)
    d.poly([(349,215),(348,265),(410,374),(440,375)],'#c1d1d7',40.1,alpha=.40)
    p.flush();return p.objects

def native_tv(frame):
    # Evaluate one fully lit frozen plate. No whole-sequence projection shape
    # keys are generated, avoiding a copy of every vertex for every frame.
    before=set(bpy.data.objects);V.D.MATS={};V.D.BATCH={};V.D.Z=0
    V.four_portraits(7632,7691,lowerthird=True,progress=False,logo=True);V.D.flush_batches()
    original=set(bpy.data.objects)-before;bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    h=homography(keyed(TV,frame));baked=[]
    for ob in sorted(original,key=lambda x:x.name):
        if ob.type not in ('MESH','CURVE','FONT') or ob.hide_render:continue
        evaluated=ob.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=True,depsgraph=dg)
        if not len(mesh.vertices):bpy.data.meshes.remove(mesh);continue
        world=np.asarray([evaluated.matrix_world@v.co for v in mesh.vertices],dtype=float)
        xy=np.c_[(world[:,0]+960)/1920,(540-world[:,1])/1080]
        mapped=project_points(h,xy)
        for vert,(x,y),z in zip(mesh.vertices,mapped,world[:,2]):vert.co=(2*x,1080-2*y,20+z*.025)
        mesh.update();new=bpy.data.objects.new('PROJECTED_'+ob.name,mesh);bpy.context.collection.objects.link(new);baked.append(new)
    for ob in original:bpy.data.objects.remove(ob,do_unlink=True)
    clip_e(baked,keyed(TV,frame),'native_tv_screen_clip')
    return baked

def build(frame):
    wall(frame);q=aperture(frame);reflection(frame,q);bezel_and_glass(frame,q);native_tv(frame)
