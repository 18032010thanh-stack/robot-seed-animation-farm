exec(open('motion.py').read().split('spans={')[0])
sys.path.insert(0,os.getcwd())
from plan import rows
def tint(g,col):
 for i,(n,c,h,r,m,v) in enumerate(parts):
  if h in (g+1,g+2):parts[i]=(n,col if h==g+1 else 8,h,r,m,v)
def rods(j,u):
 global view,offset
 x=sm(u,.1,.88)
 lift=sin(x*pi)
 a={2:65+35*sin(2*pi*u),5:0,10:-12+20*x,11:70-115*sm(u,.56,.8)}[j]
 axis=rz(a)
 view=ry(-32+59*x)@rx(13-22*lift)
 offset=p(482-98*x+38*lift,255+69*lift)
 place(p(),axis)
 w=840 if j==2 else 328
 pill('shaft',p(-w),p(w),20.5,6 if j in (2,5) else 11,65,p(0,1))
 for k in [-1,1]:
  for i in range(3):
   xx=k*(278+14*i)
   pill('stripe',p(xx-3),p(xx+3),21,9 if i!=1 else 8,66,p(0,1))
  if j==5:
   pill('handle',p(k*310),p(k*338,-302),9,0,67)
 if j==5:
  block('pail',p(0,-355),(360,82,78),6,68,17)
  block('rim',p(0,-280),(368,21,86),0,69,9)
 if j==11:
  block('pennant',p(222,-142),(103,126,6),10,55,4)
  block('mark',p(222,-128,7),(103,19,2),12,56,2)
 for i in range(1 if j==11 else 2):
  side=1 if i else -1
  if j==2:c=1-(sm(u,.05+i*.47,.18+i*.47)-sm(u,.26+i*.47,.43+i*.47))
  elif j==11:c=.75+.25*sm(u,0,.3)
  else:c=(1-sm(u,.55,.79)) if i else sm(u,.16,.47)
  q=side*(131+76*(1-c))
  M=axis@rx(178 if j==5 else 14)@Mat.Diagonal(V((1 if i else -1,1,1)))
  place(axis@p(q)-M@p(0,33,59+130*(1-c)),M)
  g=10+i*20;wrap(g,c)
  if i and j!=2:tint(g,10 if j==5 else 14)
  if j==11:tint(g,8)
  extra.append([F,'hold',i,c])
def lens(j,u):
 global view,offset
 v=sm(u,.05,.9);view=ry(-28+49*v)@rx(8+6*sin(6*u))
 offset=p(441+54*v,227+36*sin(u*pi))
 place(p(),rz(-7+13*v),1.35)
 hand(10,False,.025+.03*sin(pi*u))
 if j==1:
  place(p(0,32+324*(1-sm(u,.01,.47))-30*sin(1.4*pi*sm(u,.47,.98)),91),rz(35*(1-v)-8*v),3.8)
  teddy(p(),0,0)
 elif j==13:
  ball('badge',p(-3,4,43),(62,62,8),9,72)
  ball('badge',p(-3,4,50),(53,53,5),10,73)
  for k in range(5):
   a=k*72;ball('ray',p(-3,4,55)+rz(a)@p(0,17),(10,25,3),9,74,rz(a))
  ball('boss',p(-3,4,57),(17,17,4),9,74)
 else:
  if j==0:tint(10,11)
  place(world(p(0,0,6)),R,S)
  block('mobile',p(0,32,48),(74,140,11),8,60,9)
  block('glass',p(0,32,60),(66,130,2),7 if j==8 else 11,61,2)
  block('ear',p(0,152,63),(17,3,1),8,62,1)
  if j==0:
   # Orthographic screen plane for the live inset. Coordinates in output space.
   def screen(x,y):
    pt=view@world(p(x,y,64))+offset
    return (pt.x,540-pt.y)
   with open('cache/%03d.screen'%F,'w') as out:
    print(*screen(-63,147),*screen(63,147),*screen(-63,-95),file=out)
   for i in []:
    x=31*i;y=63+18*i+5*sin(7*u+i)
    ball('coat',p(x,y-43,65),(28,37,4),1 if i<0 else 3,63)
    ball('hair',p(x,y+9,65),(29,30,5),15 if i<0 else 0,64)
    ball('head',p(x,y,68),(25,24,5),5,65)
    if i==1:ball('bun',p(x,y+38,65),(14,13,5),0,66)
    for k in [-1,1]:ball('pupil',p(x+10*k,y+3,73),(3,5,2),8,67)
    ball('mouth',p(x,y-10,73),(6,2+3*v,1),10,68)
   ball('rec',p(0,-65,64),(20,20,2),12,69)
   ball('rec',p(0,-65,67),(16-5*sm(u,.35,.47),)*2+(2,),10,70)
  else:
   for i in range(4):
    if u<.17*i:continue
    y=110-53*i
    block('message',p((-1)**i*10,y,65),(46,20,2),11 if i%2 else 1,66,2)
    for k in [-1,0,1]:ball('dot',p((-1)**i*10+k*11,y,68),(3,3,2),12,67)
def build(f):
 global F,parts,log,extra,view,offset
 F=f;parts=[];log=[];extra=[];view=I;offset=p(480,270)
 j=f//500;n,k,a,b,*_=rows[j];u=(f%500-25*a)/((b-a)*25-1)
 if j in (0,1,8,13):lens(j,u)
 elif j in (2,5,10,11):rods(j,u)
 elif j in (3,12):
  cable(22 if j==3 else 21,u*6.92+(4 if j==12 else 0))
  if j==12:
   # Load is below the lead hand, with a horizontal counter-pull towards the tyre.
   A=rz(-70+5*sin(4*pi*u))@ry(15-28*u)
   ctr=array(p(496,262,0))
   for *_,v in parts:
    v[:,:,:3]=(v[:,:,:3]-array(offset))@array(A).T+ctr+array(p(-61*sin(pi*u),23*sin(4*pi*u)))
    v[:,:,3:]=v[:,:,3:]@array(A).T
 elif j==4:
  passbox(99*u)
  turn=rx(24+28*sin(pi*u))@ry(24-48*u)
  mat=array(turn@view.inverted()).T
  for *_,v in parts:
   v[:,:,:3]=(v[:,:,:3]-array(offset))@mat*1.12+array(p(480,257))
   v[:,:,3:]=v[:,:,3:]@mat
 elif j==6:
  v=sm(u,.06,.91);view=ry(-22+41*v)@rx(-13)
  offset=p(570-177*v,285-50*sin(v*pi))
  place(p(),rz(118*v))
  ball('basketball',p(),(124,124,124),14,65)
  for a in [I,ry(90),rx(90),ry(46)]:
   tube('seams',[(a@p(124*cos(i*pi/48),124*sin(i*pi/48)),2.7,2.7) for i in range(97)],8,66,a@p(0,0,1))
  for i in [0,1]:
   d=1 if i else -1;h=sm(u,.03,.41) if not i else 1-sm(u,.54,.96)
   m=rz(d*39)@ry(-d*90)
   # Closest vertex in the palm frame determines first contact on the sphere.
   first=len(parts)
   place(p(),m,1.05);hand(10+20*i,False,.09*h)
   cloud=np.concatenate([(v[:,:,:3].reshape(-1,3)-array(offset))@array(view) for _,c,_,_,_,v in parts[first:] if c>=16])
   drop=-75-36*(1-h)
   rr=125**2-(cloud[:,1]+drop)**2-cloud[:,2]**2
   edge=max(np.sqrt(rr[rr>0])-d*cloud[rr>0,0])
   step=p(d*(edge+227*(1-h)),drop)
   for *_,v in parts[first:]:v[:,:,:3]+=array(view@step)
   extra.append([F,'sphere',i,227*(1-h)])
   if i:tint(30,14)
 elif j==7:
  view=rx(-16+30*u)@ry(-18+25*u);offset=p(470,275)
  place(p(-164,0),rz(90)@ry(42-46*sm(u,.04,.35)),2.36);hand(10,True,.79)
  tint(10,10);pill('seconds',p(0,-89,52),p(21*sin(u*9),-89+21*cos(u*9),52),.9,10,18)
 elif j==9:
  v=sm(u,.14,.61);h=sm(u,.52,.72)-sm(u,.78,1)
  view=rx(-16+20*v)
  for i in [0,1]:
   d=1 if i else -1
   m=rz(d*(12+78*v))@ry(d*(42-104*v))@Mat.Diagonal(V((-d,1,1)))
   first=len(parts)
   place(p(0,-43+54*v),m,1.02);hand(10+20*i,False,sm(u,.19+i*.12,.52+i*.08))
   limit=max(float((-d*z[:,:,0]+d*offset.x).max()) for _,c,_,_,_,z in parts[first:] if c>=16)
   for *_,z in parts[first:]:z[:,:,0]+=d*(237*(1-h)+(limit+.4)*h)
   if i:tint(30,10)
 for _,grp,name,idx,*pts in log:
  assert abs((V(pts[:3])-V(pts[3:6])).length-pts[-1])<.002
 save('cache/%03d.mesh'%f)
args=sys.argv[sys.argv.index('--')+1:]
for j in map(int,args[1:]):
 a,b=rows[j][2:4]
 for f in (range(a*25,b*25) if args[0]=='all' else [int((a+(b-a)*v)*25) for v in [.15,.5,.84]]):build(500*j+f)
