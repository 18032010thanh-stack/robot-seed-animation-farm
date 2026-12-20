from math import *
from kit import r
import kit as k
from film.race import P,vec,xy,ler,sm,sat,arc,keys,ramp,grad,glow,rect,dot,line,curve,plate,beam,poly,wire,hub,spark,shadow,down,flex,swing,joint,blendpose
W=0xf4f8ff;A=0xffaf38;B=0x54dffe;R=0xff233c;D=0x0b1121
def view(cx,cy,zoom):
 r.c.translate(270,480);r.c.scale(zoom,zoom);r.c.translate(-cx,-cy)
def floor(l,u,y,h=65,col=B):
 rect(l,y,u-l,h,grad(0,y,0,y+h,0x41495b,0x191f31,0x080d19))
 rect(l,y-4,u-l,12,0x434858)
 line(P(l,y+9),P(u,y+9),1.3,0x949bad)
 for i in range(int(l),int(u),56):
  line(P(i,y-4),P(i+1,y+8),1,0x202337)
  dot(P(i+14,y+20),1.6,0x535b6e)
  if col:line(P(i+18,y+15),P(min(i+38,u),y+15),2,col,.58)
def mirror(p,x):
 h,s,f,a,l=p
 def m(z):return P(2*x-z.real,z.imag)
 return m(h),m(s),list(map(m,f)),list(map(m,a)),[pi-i for i in l]
def rest(x,y,t,lean=0):
 h=P(x,y-68+sin(t*4)*.8);s=h+down(179-lean,37)
 return h,s,[P(x-14,y-3),P(x+12,y-3)],[s+swing(-20,8),s+swing(1,26)],[0,0]
def person(p,col=W,band=None,collar=None,face=1,tilt=0,scarf=False,dim=False):
 h,s,f,a,l=p
 head=s+P(face*(3+tilt),-19+.45*abs(tilt))
 if scarf:
  for j in range(2):
   v=head-face*9
   curve(v,v-face*21+12j*sin(r.T*10+j),v-face*33-10j*sin(r.T*10+j),v-face*48+P(0,j*6+5*sin(r.T*12+j)),3-j*.54,band or B)
 def limb(u,v,w,c):
  if not dim:line(u,v,w+1.85,0x060b18,.95)
  line(u,v,w,c)
 for i in [1,0]:
  tone=(0xaabbd5 if col==W else 0x394357) if i else col
  knee=joint(h,f[i],34,-face)
  elbow=joint(s,a[i],27,face)
  limb(h,knee,6.3,tone);limb(knee,f[i],5.7,tone);limb(f[i],f[i]+10*vec(l[i]),5,tone)
  if not i:
   limb(s,head,4,col);limb(h,s,8,col)
   if not dim:glow(head,34,0xb2d9ff,.28)
   dot(head,11.7,D);dot(head,10.45,col)
   if band:
    curve(head-10-1j,head-3+1j,head+2+1j,head+10-2j,4,band)
   if collar:
    v=ler(s,head,.28)
    line(v-7,v+7,7,0x190c1a);line(v-7,v+7,4,collar)
    if not dim:glow(v,21,collar,.78)
  limb(s,elbow,5.7,tone);limb(elbow,a[i],5.3,tone);dot(a[i],3.38,tone)
def ambience(t,cx,cy=0,shade=.5):
 r.CX=cx;r.CY=cy;r.background()
 rect(0,0,540,960,0x040812,shade)
def dust(t,offset,col):
 for j in range(35):
  a=P((j*371.68-offset*.3-t*(8+j%9))%556-8,(j*71.28-t*(6+j%12))%970)
  dot(a,.4+j%3*.4,col,.3+.18*sin(j+t*2))
def flash(t,at,col,amt=.19):
 if abs(t-at)<.16:rect(0,0,540,960,col,amt*(1-abs(t-at)/.16))
def pullarm(p,target,i=0):
 h,s,f,a,l=p
 a=a.copy()
 a[i]=s+(target-s)*min(1,53.9/max(.01,abs(target-s)))
 return h,s,f,a,l
