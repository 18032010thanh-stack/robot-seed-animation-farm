from ink import *
from math import hypot,atan2,sqrt,exp
from contextlib import contextmanager
K='171226'
def clip(t):return max(0,min(1,t))
def ease(t):t=clip(t);return t*t*(3-2*t)
def ler(a,b,t):return a+t*(b-a)
def V(a,b,t):return tuple(ler(i,j,t) for i,j in zip(a,b))
def at(f,*ks):
 for (a,*u),(b,*v) in zip(ks,ks[1:]):
  if f<=b:return V(u,v,ease((f-a)/(b-a)))
 return ks[-1][1:]
@contextmanager
def tx(p,x=0,y=0,s=1,r=0,sy=None):
 c=p.c;c.save();c.translate(x,y);c.rotate(r);c.scale(s,s if sy==None else sy)
 try:yield
 finally:c.restore()
def poly(p,pts,c,k=K,w=2):
 p.path([*pts[0],*pts[1:],'Z'],c,k,w)
def joint(p,A,B,C,radii,col,dark,rim,w=3,crease=False):
 # One contour for both segments. Shape the bulges in a continuous tangent frame.
 path=[]
 for j,(a,b) in enumerate(((A,B),(B,C))):
  for t in (0,.23,.48,.72,.88):
   r=ler(radii[j],radii[j+1],t)*(1+sin(pi*t)*(.13 if j==0 else .21));path.append((*V(a,b,t),r))
 path.append((*C,radii[2]))
 u=[];v=[]
 for j,(x,y,r) in enumerate(path):
  xx,yy,_=path[max(0,j-1)];dx,dy,_=path[min(len(path)-1,j+1)];dx-=xx;dy-=yy;d=max(.01,hypot(dx,dy));u.append((x-dy*r/d,y+dx*r/d));v.append((x+dy*r/d,y-dx*r/d))
 def roundcap(centre,a,b,other):
  d=atan2(centre[1]-other[1],centre[0]-other[0]);r=hypot(a[0]-centre[0],a[1]-centre[1]);x,y=cos(d)*r*1.3,sin(d)*r*1.3;return (a[0]+x,a[1]+y,b[0]+x,b[1]+y,*b)
 def run(arr):
  return [(*a,*a,*V(a,b,.5)) for a,b in zip(arr,arr[1:])]+[arr[-1]]
 q=[*u[0],*run(u),roundcap(C,u[-1],v[-1],B),*run(v[::-1]),roundcap(A,v[0],u[0],B)]
 p.path(q,col,None)
 light,dull=(u,v) if u[4][0]<v[4][0] else (v,u)
 p.c.save()
 p.c.move_to(*q[:2])
 for el in q[2:]:
  if len(el)==6:p.c.curve_to(*el)
  else:p.c.line_to(*el)
 p.c.clip()
 shadow=[V(b,a,.21+.07*sin(i*1.7)) for i,(a,b) in enumerate(zip(light,dull))]
 poly(p,dull+shadow[::-1],dark,None)
 if rim:p.line([*light[0],*light[1:]],rim,max(3,w*2.2))
 if crease:p.line([*V(light[4],dull[4],.36),V(light[5],dull[5],.32),V(light[6],dull[6],.34)],dark,1.4)
 p.c.restore();p.path(q,None,K,w)
def halo(p,x,y,r,col='ffce63'):
 p.glow(x,y,2*r,2*r,col+'74')
 for w,a in [(r*.36,'11'),(r*.16,'28'),(r*.08,'6a'),(r*.038,'ff')]:p.el(x,y,r,r,None,('fff1a4' if a=='ff' else col)+a,w)
def ring(p,x,y,r):
 for w,a in [(17,'0a'),(8,'0d'),(2,'8e')]:p.el(x,y,r,r*.86,None,'f9f2ff'+a,w,ang=.47)
def burst(p,x,y,t,n=32,color='fff5dd',rad=237):
 r=random.Random(597)
 for i in range(n):
  a=r.uniform(0,pi*2);d=rad*r.uniform(.7,1.4)
  with tx(p,x,y,1,a):
   poly(p,[(t*d,0),(t*d+d*.09,r.uniform(.3,3)),(t*d+d*.55,0)],color+r.choice(['9e','45','22']),None)
def lettering(p,x,y,text,size,col='fff9d6',stroke='342b42',bold=False):
 c=p.c;c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL);c.set_font_size(size)
 c.move_to(x,y);c.text_path(text);p.end(col,stroke,size*.025)
def wind(p,t,amount=120):
 r=random.Random(823)
 for i in range(amount):
  x=r.uniform(-120,1030);y=(r.uniform(-100,650)+t*r.uniform(12,38))%760-140
  p.line([x,y,(x-4,y+r.uniform(17,92))],r.choice(['b3e7ff28','f4e4ff4f','ffffff15']),r.uniform(.45,1.3))
def head(p,x,y,r,look=-.35,expression='calm',angle=0,light='left',tone='day',sweat=False):
 with tx(p,x,y,r/90,angle):
  day=tone=='day';kid=tone=='kid';blue=tone=='blue';lit=tone=='light'
  col,base,rim={'day':(['f9e4cd','dccfce','bdbbd0'],'908eaf','ffc765'),'kid':(['ffedda','e4d9dc','cecadc'],'a3a0bb','ffac4b'),'blue':(['d3d6ea','b7b4ce','8886aa'],'676491','a09ed4'),'night':(['dec7ae','49455b','383447'],'292434','f5cc8a'),'light':(['ffffff','e8e9f9','e0dbe9'],'bab2d1','ffe6b1')}[tone]
  c=p.c;q=1 if light=='left' else -1
  c.save();c.scale(q,1);p.el(0,0,90,89,base)
  c.arc(0,0,89,0,2*pi);c.clip()
  p.el(-16,-17,90,91,p.grad((-26,-75,25,42),col))
  if tone=='night':p.glow(1,-83,110,72,'fff1d976')
  if lit:p.glow(0,75,117,68,'ffffeaea')
  p.line([-69,59,(-116,-15,-56,-101,24,-85)],rim+'a5',6)
  p.line([-70,56,(-112,-19,-55,-104,37,-80)],rim,2.5)
  c.restore();p.el(0,0,90,89,None,'120f23',5.4);p.el(0,0,89,88,None,'241a31',2.3)
  dx=look*7;tu=[0,-89,(0,-117,21,-125,30,-110),(38,-94,17,-92,15,-102)]
  with tx(p,dx,0,-1 if look<0 else 1,0,1):
   p.line(tu,'110e21',10);p.line(tu,'281c30',5)
  for i in [-1,1]:
   a=look*1.25+i*.368
   if abs(a)>1.53:continue
   xx=78*sin(a);y0=-5+(1-cos(a))*4
   with tx(p,xx,y0,max(.37,cos(a)),0,1):
    e={'grit':-.37,'stern':-.27,'hurt':.48,'pant':.29,'fear':.41}.get(expression,0)*i
    with tx(p,r=e):p.line([-14,-22,(-8,-23,5,-24,14,-22)],K,5.3)
    if expression in ('smile','alert','fear','blank','amazed'):
     p.el(0,0,9,13.7,K);p.el(-1.1,-4,2.4,3.2,'ffecd5')
    elif expression in ('blink','relief'):p.line([-11,0,(0,7,6,4,12,0)],K,4.4)
    elif expression in ('pain','grit'):p.line([-10*i,-9,(8*i,1),(-10*i,8)],K,4.9)
    else:
     p.el(0,4,8,9.5,K)
     with tx(p,r=e*.6):p.line([-11,-3,(12,-3)],K,4.8)
    if kid and expression!='calm':p.el(3,20,14,6,'d3607f4f')
  with tx(p,71*sin(look*1.26),33,max(.54,cos(look*1.23)),0,1):
   if expression in ('smile','relief'):p.line([-14,0,(-5,8,4,8,14,0)],K,4.2)
   elif expression in ('pant','pain','fear','amazed'):p.el(0,0,7,10,'301527',K,3);p.el(0,5,4.5,2.9,'de697f')
   elif expression in ('grit','hurt'):
    p.box(-12,-4,24,10,'f1dcdc',K,3);p.line([-12,1,(12,1)],K,1.6)
    for j in [-6,0,6]:p.line([j,-4,(j,6)],K,1.25)
   else:p.line([-8,0,(9,1)],K,4.4)
  if sweat:
   with tx(p,(-1 if look>0 else 1)*69,-43):
    p.path([0,-9,(-15,15,12,12,0,-9)],'b8ceeb',K,2);p.el(-2,1,1.3,2,'ffffff')
