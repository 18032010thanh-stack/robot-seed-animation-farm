# Blender mesh rig. Local positive Y passes from cuff through long finger. +Z is palmar.
import bpy, os, math, sys, struct, numpy as np
from math import cos,sin,pi,sqrt
from mathutils import Vector as V, Matrix as Mat
bpy.ops.wm.read_factory_settings(use_empty=True)
D=pi/180
I=Mat.Identity(3)
def rx(deg):return Mat.Rotation(deg*D,3,'X')
def ry(deg):return Mat.Rotation(deg*D,3,'Y')
def rz(deg):return Mat.Rotation(deg*D,3,'Z')
def sm(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def lerp(a,b,u):return a+(b-a)*u
def p(x=0,y=0,z=0):return V((x,y,z))
def tup(v):return tuple(v)
def place(pos,mat=I,scale=1):
 global P,R,S
 P=pos;R=mat;S=scale
def world(q):return P+R@q*S
def array(v):return np.array(v,dtype='f')
def emit(label,points,color,group,norm=None,closed=True):
 v=np.asarray(points,dtype='f')
 n=len(v);m=v.shape[1]
 if norm is None:
  dv=np.gradient(v,axis=0)
  du=np.roll(v,-1,axis=1)-np.roll(v,1,axis=1)
  norm=np.cross(dv,du)
  norm/=np.maximum(np.linalg.norm(norm,axis=2,keepdims=True),1e-10)
 t=array(view@R).T
 xyz=v@t*S+array(view@P+offset)
 data=np.concatenate((xyz,norm@t),axis=2).astype('f')
 parts.append((label,color,group,n,m,data))
N=32
theta=2*pi*np.arange(N)/N
C=np.cos(theta)[:,None];U=np.sin(theta)[:,None]
def tube(name,path,clr,grp,right=p(1),power=1):
 # parallel transport on the articulated centre line
 v=[]
 for i,(pt,w,h) in enumerate(path):
  d=(path[min(i+1,len(path)-1)][0]-path[max(i-1,0)][0]).normalized()
  right=(right-d*d.dot(right)).normalized()
  z=right.cross(d)
  v.append(array(pt)+np.sign(C)*abs(C)**power*w*array(right)+np.sign(U)*abs(U)**power*h*array(z))
 emit(name,v,clr,grp)
def pill(name,a,b,w,c,g,r=None):
 d=(b-a).normalized()
 if r is None:r=p(1) if abs(d.x)<.92 else p(0,1)
 q=[]
 for i in range(-5,1):
  t=i*.3139;q.append((a+d*(sin(t)*w),w*cos(t),w*cos(t)))
 for i in range(6):
  t=i*.3139;q.append((b+d*(sin(t)*w),w*cos(t),w*cos(t)))
 tube(name,q,c,g,r)
def ball(name,a,s,c,g,rot=I):
 A=np.arange(-8,9)[:,None]*(pi-.003)/16
 v=np.stack([np.cos(A)*C.T,np.sin(A)*np.ones((1,N)),np.cos(A)*U.T],axis=2)
 emit(name,(v*array(s))@array(rot).T+array(a),c,g)
def band(name,y1,y2,x,z,c,g,r=4):
 rings=[(y1,.1,.1),(y1,x-r,z-r),(y1+r*.3,x-.24*r,z-.24*r),(y1+r,x,z),(y2-r,x,z),(y2-.3*r,x-.24*r,z-.24*r),(y2,x-r,z-r),(y2,.1,.1)]
 tube(name,[(p(0,y),w,h) for y,w,h in rings],c,g)
def digit(name,base,dirs,lens,w,grp,r=p(1),nail=True):
 path=[];q=base.copy();joints=[q.copy()]
 for i in range(5):
  a=(i-5)*.311;path.append((q+dirs[0]*(w*sin(a)),w*cos(a),w*cos(a)))
 for i,(u,l) in enumerate(zip(dirs,lens)):
  for f in (0,.16,.46,.77,.94):
   rad=w*(1-.085*(i+f)/len(dirs)-.019*cos(2*pi*f))
   path.append((q+u*(l*f),rad,rad*.982))
  A=q;q=q+u*l
  log.append((F,grp,name,i,*(world(A)),*(world(q)),l*S))
  joints.append(q.copy())
 for i in range(7):
  a=i*.260;path.append((q+dirs[-1]*(w*.913*sin(a)),w*.913*cos(a),w*.894*cos(a)))
 tube(name,path,17 if name=='thumb' else 16,grp,r)
 if False:
  u=dirs[-1];x=(r-u*u.dot(r)).normalized();z=x.cross(u)
  mat=Mat((x,u,z)).transposed()
  ball('nail',q-u*.18*w-z*(.857*w),(.59*w,.61*w,.085*w),5,grp,mat)
 return joints
def base(b,g):
 q=[(-310,55,29),(-132,52,30),(-88,54,32),(-70,56,34),(-39,75,38),(-7,84,39),(19,86,36),(41,83,31),(50,78,25),(57,66,16),(61,46,8),(62,.1,.1)]
 tube('palm',[(p(0,y),w,h) for y,w,h in q],18,g)
 band('sleeve',-584,-123,89,61,1 if not b else 3,g+1,11)
 band('cuff',-166,-102,76,52,2 if not b else 4,g+2,7)
 if b:
  band('strap',-103,-76,61,39,6,g+3,3)
  ball('watch',p(0,-89,41),(31,30,8),8,g+4)
  ball('dial',p(0,-89,45),(26,25,6),7,g+5)
  for i in range(12):
   a=i*pi/6
   ball('minute',p(20*cos(a),-89+20*sin(a),49),(1.15,1.15,.85),8,g+5)
  for j in (-1,1):pill('hour',p(0,-89,51),p(j*13,-89+8*j*j,51),1.6,8,g+5)
def hand(g=10,b=False,fold=0):
 base(b,g)
 for i in range(3):
  f=sm(fold,i*.13,.59+i*.13);w=[26.7,28.2,27][i]
  angles=[(2,5,8),(1,3,6),(4,6,10)][i]
  lens=[(41,30,21),(50,38,25),(44,33,22)][i]
  spread=[21,3,-13][i]*(1-f)
  d=[rz(spread)@rx(lerp(a,t,f))@p(0,1) for a,t in zip(angles,(72,135,200))]
  digit(['outer','long','index'][i],p((i-1)*55,37+(i==1)*8,11*f),d,lens,w,g)
 f=sm(fold,.49,1)
 a=[-55,-43,-33];q=[3,10,18]
 start=[rz(x)@rx(y)@p(0,1) for x,y in zip(a,q)]
 pivot=[p(.75,.01,.75),p(.39,.04,.91),p(-.08,.27,.96)]
 end=[p(.61,.05,.91),p(.05,.19,.98),p(-.76,.64,.207)]
 dirs=[u.lerp(v.normalized(),sm(f,0,.57)).lerp(w.normalized(),sm(f,.57,1)).normalized() for u,v,w in zip(start,pivot,end)]
 digit('thumb',p(38,-51,8),dirs,[58,56,49],28,g,p(.44,-.82,.08))
def orient(t):
 global view,offset
 a=-24+24*sm(t,0,12)+91*sm(t,16,43)+83*sm(t,43,67)+65*sm(t,69,85)+121*sm(t,85,108)
 tilt=-6+29*sm(t,10,40)-30*sm(t,48,67)-27*sm(t,65,88)+34*sm(t,88,111)
 view=rx(tilt)@ry(a);offset=p(472,235+39*sm(t,111,140))
 place(p(),I,1.28)
 hand(fold=sm(t,109,140))
def block(name,q,dims,c,g,rad=4,pow=.14):
 w,h,d=dims
 tube(name,[(q+p(0,Y),x,z) for Y,x,z in [(-h,.2,.2),(-h,w-rad,d-rad),(-h+rad*.28,w-.25*rad,d-.25*rad),(-h+rad,w,d),(h-rad,w,d),(h-rad*.28,w-.25*rad,d-.25*rad),(h,w-rad,d-rad),(h,.2,.2)]],c,g,p(1),pow)
def star(center,r,side,g=80,face=True):
 pts=[]
 for i in range(10):
  a=pi/2+i*pi/5
  pts.append(p(cos(a),sin(a),0)*r*(.61 if i%2 else 1))
 vals=[]
 for i in range(10):
  a,b,c=pts[i-1],pts[i],pts[(i+1)%10]
  for t in (0.,.25,.5,.75,1.):
   vals.append(array(b+(a-b)*(.32*(1-t)**2)+(c-b)*(.32*t*t)))
 emit('star',[array(center)+array(vals)*w+array(p(0,0,v*side)) for v,w in [(-1,.001),(-.98,.78),(-.75,.97),(-.3,1),(.3,1),(.75,.97),(.98,.78),(1,.001)]],9,g)
 if face:
  for j in [-1,1]:
   ball('eye',center+p(j*r*.22,0,side),(r*.063,r*.086,2),8,g+1)
   ball('pink',center+p(j*r*.35,-r*.13,side),(r*.104,r*.05,1.55),13,g+2)
  for j in [-1,1]:pill('smile',center+p(0,-.17*r,side+1),center+p(j*.11*r,-r*.107,side+1),1.44,8,g+1)
def gift():
 block('box',p(0,-8),(148,21,89),11,50)
 block('lid',p(0,19),(150,10,91),11,51)
 block('silk',p(),(19,30.3,92),10,52,2)
 block('silk',p(),(150.1,30,11),10,52,2)
 for i in [-1,1]:
  ball('bow',p(32*i,49,0),(37,16,22),10,53,rz(20*i))
  ball('bow',p(32*i,52,16),(24,9,7),3,54,rz(20*i))
 ball('knot',p(0,43,0),(20,20,24),10,55)
 star(p(0,0,95),31,7)
def cup(g,adult,release):
 base(adult,g)
 # Support on pads, thumb meets lid from above.
 for i in range(3):
  w=[26.7,28.2,27][i]
  spread=[5,0,-7][i]
  a=[-2,-3,-1]
  dirs=[rz(spread)@rx(x-release*10)@p(0,1) for x in a]
  digit(['outer','long','index'][i],p((i-1)*55,35+(i==1)*10,6.4-w+27),dirs,[(41,30,21),(50,38,25),(44,33,22)][i],w,g)
 dirs=[p(.12,.32,.94),p(-.14,.63,.764),p(-.23,.97,.08)]
 dirs=[rx(release*18)@v.normalized() for v in dirs]
 digit('thumb',p(38,-51,13.25),dirs,[58,56,49],28,g,p(.89,0,-.15))
def passbox(t):
 global view,offset
 approach=sm(t,1,28);take=sm(t,34,46);lift=sm(t,52,69);withdraw=sm(t,69,90);leave=sm(t,83,99)
 view=rx(16+19*sm(t,29,61)-24*sm(t,65,96))@ry(-9+18*sm(t,8,93))
 if F>=450:view=rx(-25)@ry(32)
 boxpos=p(135*(1-approach)-129*leave,23-18*approach-8*take+14*lift+23*leave,0)
 offset=p(480,259)
 place(boxpos);gift()
 for i in range(2):
  s=1 if i else -1;g=20 if i else 10
  a=withdraw if i else (1-approach);release=sm(t,60,70) if i else 1-sm(t,32,41)
  ygap=(52*a if i else 41*a+17*(1-take)) if a>.00001 else 0
  if not i:ygap=41*a+11*(1-sm(t,23,32))
  if i:ygap=39*a+12*sm(t,70,78)
  pos=boxpos+p(s*(201+439*a),-61.42-ygap,0)
  m=Mat(((0,-s,0),(0,0,1),(-s,0,0)))
  place(pos,m)
  cup(g,i,release)
  coords=[]
  for name,_,group,_,_,data in parts:
   if group!=g:continue
   v=(data[:,:,:3].reshape(-1,3)-array(offset))@array(view)-array(boxpos)
   # The ribbon in the centre is a separate volume.
   mask=(abs(v[:,0])<=148)&(abs(v[:,2])<=88)
   if np.any(mask):coords.append((name,v[mask,1]))
  bot=[-29-v.max() for n,v in coords if n not in ('thumb',)]
  top=[v.min()-29 for n,v in coords if n=='thumb']
  extra.append([F,g,round(min(bot,default=999),3),round(min(top,default=999),3)])

def jewel(t):
 global view,offset
 down=sm(t,7,41);release=sm(t,51,67);get=sm(t,62,80);raiseup=sm(t,77,99)
 # Palm and star move as a single parent once the fingers separate.
 view=rx(9+4*sm(t,0,37)-9*sm(t,54,97))@ry(10*sm(t,47,96))
 if F>=550:view=rx(-49)@ry(-14)
 offset=p(479,206+23*raiseup)
 recipient=p(-23*(1-sm(t,0,19)),0,0)
 rot=rz(91-10*raiseup)
 place(recipient,rot,1.89);hand(10)
 H=1.89
 q=recipient+rot@p(0,-7,39)*H
 center=q+p(-47*(1-down),122*(1-down),H*10+153*(1-down))
 place(center,I,H)
 star(p(),43,10)
 pill('stem',p(0,30,0),p(0,48,36),4,14,88)
 ball('bead',p(0,49,36),(10,10,10),10,86)
 grip=center+p(0,49,36)*H
 # thumb and index close on opposite sides of the round red bead
 ind=[rx(11)@p(0,1),rx(27)@p(0,1),rx(35)@p(0,1)]
 end=p(55,37,0)+sum((x*l for x,l in zip(ind,[44,33,22])),p())
 d=[rz(-46)@rx(9)@p(0,1),rz(-29)@rx(15)@p(0,1),rz(0)@rx(14)@p(0,1)]
 thumbbase=end+p(70,0,0)-sum((x*l for x,l in zip(d,[58,56,49])),p())
 A=rx(206)
 pos=grip-p(34.6*H,0,0)-A@end*H+p(-61*get,465*get,113*get)
 place(pos,A,H);base(True,20)
 for i in range(2):
  dirs=[rz(8-3*i)@rx(v+release*5)@p(0,1) for v in (14,28,92)]
  digit(['outer','long'][i],p(-55+55*i,38,0),dirs,[(41,30,21),(50,38,25)][i],26.6,20)
 ij=digit('index',p(55,37),[rz(8*release)@v for v in ind],[44,33,22],27,20)
 ip=world(ij[-1])
 tj=digit('thumb',thumbbase,[rz(-13*release)@v for v in d],[58,56,49],28,20,p(.91,.31,-.1))
 tp=world(tj[-1])
 extra.append([F,80,round((center.z-q.z)/H-10,3),round((ip-grip).length/H-34.6,3),round((tp-grip).length/H-35.4,3)])

def turn(t):
 global offset,view
 # Stationary camera, pronation and return of the forearm in a limited range.
 view=rx(-12);a=6+146*sm(t,4,43)-128*sm(t,53,92)
 offset=p(478,243)
 place(p(),rz(-11+16*sm(t,0,88))@ry(a),1.26)
 hand(b=True,fold=.18*sm(t,8,44)*(1-sm(t,49,87)))

def scene(f):
 global F,view,offset,parts,log,extra
 F=f;parts=[];log=[];extra=[];view=I;offset=p(480,270)
 if f<150:orient(f)
 elif f<250:passbox(f-150)
 elif f<350:jewel(f-250)
 elif f<450:turn(f-350)
 elif f<550:passbox(f-450)
 else:jewel(f-550)
def save(filename):
 with open(filename,'wb') as h:
  for name,c,g,n,m,data in parts:
   h.write(struct.pack('4i',c,g,n,m));h.write(data.tobytes())
def freeze(filename):
 for name,c,g,n,m,data in parts:
  mesh=bpy.data.meshes.new(name);vv=data[:,:,:3].reshape(-1,3)
  faces=[(j*m+k,(j+1)*m+k,(j+1)*m+(k+1)%m,j*m+(k+1)%m) for j in range(n-1) for k in range(m)]
  mesh.from_pydata([((x-480)/100,-z/100,(y-270)/100) for x,y,z in vv],[],faces)
  ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
  ob['group']=g;ob['material_id']=c
  mat=bpy.data.materials.get(str(c)) or bpy.data.materials.new(str(c))
  col=['fcf8ff','1161e9','155acc','8f315a','601842','ffedf6','874725','ffeac4','201050','ffc838','de4262','35c6c6','ffffff','ed8854','b8752a','835744'][c if c<16 else 0]
  mat.diffuse_color=tuple((int(col[j:j+2],16)/255)**2.2 for j in [0,2,4])+(1,)
  mesh.materials.append(mat)
  for poly in mesh.polygons:poly.use_smooth=True
 bpy.ops.object.camera_add(location=(0,-14,0),rotation=(pi/2,0,0))
 sc=bpy.context.scene;sc.camera=bpy.context.object;sc.camera.data.type='ORTHO';sc.camera.data.ortho_scale=9.6
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(filename))
if __name__=='__main__':
 import csv
 a=sys.argv[sys.argv.index('--')+1:]
 os.makedirs('cache',exist_ok=True)
 with open('joints.csv','w') as h,open('contacts.csv','w') as k:
  writer=csv.writer(h);out=csv.writer(k)
  for num in a:
   scene(int(num));writer.writerows(log);out.writerows(extra)
   save('cache/%03d.mesh'%F)
   if os.getenv('FREEZE'):freeze('pose%d.blend'%F)
