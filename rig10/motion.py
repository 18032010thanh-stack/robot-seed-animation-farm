exec(open('mesh.py').read().split("if __name__==")[0])
import csv
# local space, y points from wrist toward knuckles. x crosses the palm
def wrap(grp,c,rope=False):
 base(False,grp)
 for i in range(3):
  u=sm(c,i*.116,.67+i*.116)
  # The phalanges are tangent to the cylinder. Each joint retains its length.
  ls=[(41,30,21),(50,38,25),(44,33,22)][i];w=[26.7,28.2,27][i]
  angles=[(26,67.4,101.5),(28,79.3,119.9),(26,70.2,109.6)][i]
  dirs=[rz((1-u)*[20,1,-14][i])@rx(lerp(2+j*4,angles[j],sm(u,.06*j,1)))@p(0,1) for j in range(3)]
  digit(['outer','long','index'][i],p((i-1)*55,33,3),dirs,ls,w,grp)
 f=sm(c,.45,1)
 d=[rz(x)@rx(y)@p(0,1) for x,y in zip([-77,-73,-70],[1,5,9])]
 aim=[p(.25,.06,.97),p(-.42,.40,.83),p(-.50,.86,-.134)]
 pivot=[p(.69,-.12,.72),p(.54,-.04,.83),p(.11,.05,.99)]
 dirs=[a.lerp(m,sm(f,0,.44)).lerp(b,sm(f,.44,1)).normalized() for a,m,b in zip(d,pivot,aim)]
 digit('thumb',p(38,-58,6),dirs,[58,56,49],28,grp,p(.38,-.89,0))
def give(grp=20):
 base(True,grp)
 for name,_,g,_,_,data in parts:
  if grp+4<=g<=grp+5:
   a=array(view@R).T
   pivot=array(view@P+offset)
   vec=(data[:,:,:3]-pivot)@a.T;vec[:,:,2]*=-1
   data[:,:,:3]=vec@a+pivot
   vec=data[:,:,3:]@a.T;vec[:,:,2]*=-1;data[:,:,3:]=vec@a
 for i in [0,1]:
  digit(['outer','long'][i],p((i-1)*55,37+8*i,6),[rx(v)@p(0,1) for v in (71,139,204)],[(41,30,21),(50,38,25)][i],27,grp)
 digit('index',p(55,37),[p(0,1)]*3,[64,55,41],17,grp)
 digit('thumb',p(38,-51,9),[v.normalized() for v in [p(.28,.4,.86),p(-.4,.61,.68),p(-.76,.59,.1)]],[58,56,49],28,grp,p(.4,-.84,0))
def pair(n,t):
 global view,offset
 if n==1:
  u=t if t<4 else t-5.8
  enter=sm(u,.2,3.64);c=.12*sm(u,2,3.7)+.15*sm(u,4,6.95)
  yaw=lerp(-13,11,sm(u,0,4)) if t<4 else 32-35*sm(u,2,7.2)
  z=1.41 if t<4 else 1.64
 elif n==2:
  enter=1;c=sm(t,.32,3.92)-sm(t,5.03,6.84)+sm(t,6.91,8.9)
  yaw=-13+30*sm(t,.22,3.8) if t<4 else -47+52*sm(t,4,8.9);z=1.46 if t<4 else 1.68
 elif n==5:
  enter=sm(t,0,1.95);c=sm(t,1.98,4.16)-sm(t,4.66,6.08)+sm(t,6.16,7.94)
  yaw=28-31*sm(t,0,4.4) if t<4.5 else -32+25*sm(t,4.5,8);z=1.49 if t<4.5 else 1.93
 else:
  enter=sm(t,0,1.55);c=sm(t,1.57,4.12)
  yaw=-23+26*sm(t,0,4);z=1.5+.23*sm(t,2,6)
 view=rx(-5+8*sin(.93*t))@ry(yaw)
 offset=p(309+19*sin(t*.81),219+17*sin(t*1.67)+36*sm(t,4,6) if n==24 else 218+20*sin(t*1.58))
 place(p(),I,z);wrap(10,c)
 target=p(0,33+14*(1-enter),59+44*(1-enter))
 mat=rz(90)@ry(169)
 size=1.26
 place((target-mat@p(55,197)*size+p(260*(1-enter)-51,0))*z,mat,z*size)
 give()
 extra.append([F,'pair',round(enter,5),round(c,5)])
def cable(n,t):
 global view,offset
 u=t-4 if n==21 else t
 axis=rz(57 if n==21 else 68-30*sm(u,.23,5.7));pull=sm(u,1.8,3.2)-.62*sm(u,3.4,4.3)+.76*sm(u,5,6.4)
 view=ry(-22+42*sm(u,0,5.9))@rx(6-15*sm(u,3,5.9))
 offset=p(496-36*pull,286-49*pull)
 place(p(),axis)
 pill('rope',p(-800),p(800),20.4,7,69,p(0,1))
 for j in range(-33,34):
  tube('twine',[(p(j*22+i*1.8,18*cos(i*.52),18*sin(i*.52)),3.4,3.4) for i in range(13)],14,68,p(1))
 for j in [-1,1]:
  ball('tie',p(245,j*18,20),(13,23,9),14,64,rz(34*j))
  pill('ends',p(246,0,24),p(216,j*29,22),5,14,66)
 ball('knot',p(246,0,19),(13,13,10),14,67)
 for j in range(2):
  q=1 if j else -1
  # one anchoring hand during each change of grip
  if n==21:c=1-sm(u,2.34+j*2.9,3.24+j*2.9)+sm(u,3.61+j*2.9,4.9+j*2.9)
  else:c=1-sm(u,.45+j*3.91,1.7+j*3.91)+sm(u,2.08+j*3.91,3.65+j*3.91)
  if n==21:
   f=u/5.9
   if slip:c=1-sm(f,.13+.11*j,.31+.11*j)+sm(f,.79-.09*j,.95-.09*j)
   elif reel_no==13:c=sm(f,.04,.28) if j else 1-sm(f,.36,.7)
   else:c=1-sm(f,.1+.47*j,.25+.47*j)+sm(f,.29+.47*j,.49+.47*j)
  a=q*116+35*(1-c)
  M=axis@rx(177)@Mat.Diagonal(V((1 if j else -1,1,1)))
  place(axis@p(a)-M@p(0,33,59+90*(1-c)),M)
  wrap(10+j*20,c,True)
  extra.append([F,'rope',j,round(c,5)])
def tray():
 block('board',p(),(150,29,91),7,50,6)
 block('rim',p(0,25),(151,5,92),14,51,3)
 for j in range(4):
  for k in [-1,1]:
   mid=p(-109+72*j,39,42*k)
   ball('bun',mid,(34,22,33),14,55+j)
   ball('cream',mid+p(0,16),(19,7,20),9,60+j)
   for h in (-1,0,1):ball('seed',mid+p(h*7,23,3*h*h),(1.86,1.5,3),12,65+j,ry(20*h))
def teddy(center,r,side,*args):
 # grip loop is attached to the top of the bear
 ball('body',center+p(0,-11),(15,19,10),7,80)
 for j in (-1,1):
  ball('ear',center+p(14*j,23),(6,6,5),6,85)
  ball('arm',center+p(j*16,-7,1),(6,11,5),7,84,rz(35*j))
  ball('foot',center+p(j*9,-26,2),(7,7,6),7,85)
 ball('head',center+p(0,14),(18,16,10),7,80)
 ball('snout',center+p(0,10,10),(8,5,2),12,84)
 ball('nose',center+p(0,12,12),(3,1.9,1),8,83)
 for j in (-1,1):ball('eye',center+p(j*7,17,10),(1.8,2,1.2),8,81)
 ball('bow',center+p(0,-1,9),(9,3.6,2),10,83)
gift=tray;star=teddy
def ring(t):
 global offset,view
 u=t-4
 view=rx(-7+22*sm(u,1,4))@ry(-52+81*sm(u,.16,4.7)-55*sm(u,5,8.9))
 offset=p(458+30*sin(.68*u),219+22*sin(1.69*u))
 place(p(),rz(6*sin(1.28*u)),1.41+.14*sm(u,2.1,5))
 hand(fold=.24*sm(u,4,7)-.18*sm(u,7,9))
 block('ticket',p(-12,0,42),(29,51,3),12,80,1)
 for i in range(5):block('print',p(-13,34-11*i,45),(18-7*(i%2),1.55,1),8,81,.4)
 A=rz(-23)@rx(20)
 tube('bangle',[(p(7,-21,56)+A@p(30*cos(a*.10472),20*sin(a*.10472),0),4,4) for a in range(61)],14,87,p(0,0,1))
 ball('gem',p(-13,-5,65),(6,6,5),11,88)
def action(f):
 global F,view,offset,parts,log,extra
 F=f;parts=[];log=[];extra=[];view=I;offset=p(480,270)
 n=1+f//325;t=(f%325)*.04
 if n in [1,2,5,24]:pair(n,t)
 if n==4:
  u=t%5
  a=141*sm(u,.14,2.31)-131*sm(u,2.7,4.98) if t<5 else -15+35*sm(u,.1,2.6)-28*sm(u,2.7,5)
  view=rz(-6*sin(t))@rx(-12)
  offset=p(449 if t<5 else 165,254+19*sin(2*t));place(p(),rz(90)@ry(a),1.35 if t<5 else 3.15);hand(b=True,fold=.64+.23*sin(t))
  pill('second',p(0,-89,52),p(21*sin(t),-89+21*cos(t),52),.79,10,18)
  if t>=5:
   # Place the other index at the outside edge of the dial
   z=sm(t,5.4,7.34)-sm(t,8.35,9.98)
   mark=world(p(-16,-85,51))
   m=rz(36-9*z)@ry(183)
   place(mark+p(130*(1-z)+15,-118*(1-z)-26,151)-m@p(55,197)*1.56,m,1.56)
   give(30)
   parts[:]=[a for a in parts if a[2] not in (33,34,35)]
 if n in [9,11]:
  u=(t-3)/7 if n==9 else .48+.49*sm(t,0,5.98)
  passbox(99*u)
  # change angle about the centre of the carried tray
  turn=rx(62-36*u)@ry(-32+39*u) if n==9 else rx(-21+39*sm(t,0,5.97))@ry(-15-12*u)
  mat=array(turn@view.inverted()).T
  for *_,v in parts:
   v[:,:,:3]=(v[:,:,:3]-array(offset))@mat*(1.14 if n==9 else 1.38)+array(p(480,218+48*u if n==9 else 348-186*sm(t,0,5.85)))
   v[:,:,3:]=v[:,:,3:]@mat
 if n==12:ring(t)
 if n==17:
  for j in (-1,1):
   u=t/8
   a=sm(t,.19+.44*j,2.64+.44*j)-sm(t,3.81+.26*j,5.4+.26*j)+.6*sm(t,6,8)
   place(p(218*j+24*sin(1.12*t+j),-55+64*a+14*sin(t*2+j)),rz(12*j*sin(t))@ry(j*(46-53*a+33*sin(4*u)))@Mat.Diagonal(V((j,1,1))),1.10)
   hand(10 if j==1 else 30,False,1-a)
 if n==18:
  u=(t-2)/9;jewel(99*(u+.056*sin(u*2*pi)))
  A=rx(37+21*sin(u*pi))@ry(28-45*u) if t<7 else rx(13+21*sm(t,7,11))@ry(-12)
  for *_,v in parts:
   v[:,:,:3]=(v[:,:,:3]-array(offset))@array(A).T+array(p(479,210+28*u))
   v[:,:,3:]=v[:,:,3:]@array(A).T
 if n in [21,22]:cable(n,t)
 if n==23:
  u=t-3;x=189+183*sm(u,0,2.5)-89*sm(u,3,4.6)+193*sm(u,5,7)
  offset=p(x,240-13*sin(u*2));view=rx(7)
  m=rz(12+7*sin(u))@ry(180)
  place(-(m@p(55,197)),m);give()
  for *_,v in parts:v[:,:,:3]+=array(p(0,-10,-24))
spans={1:[(0,4),(8,13)],2:[(0,9)],4:[(0,10)],5:[(0,8)],9:[(3,10)],11:[(0,6)],12:[(4,13)],17:[(0,8)],18:[(2,11)],21:[(4,13)],22:[(0,8)],23:[(3,10)],24:[(0,6)]}
def is3(f):return any(a*25<=f%325<b*25 for a,b in spans.get(1+f//325,[]))
args=sys.argv[sys.argv.index('--')+1:]
frames=range(int(args[1]),int(args[2])) if args[0]=='range' else list(map(int,args))
with open('joints'+args[1]+'.csv','w') as h,open('contacts'+args[1]+'.csv','w') as k:
 writer=csv.writer(h);out=csv.writer(k)
 for f in frames:
  if not is3(f):continue
  if os.getenv("DIAL07") and f//325!=3: continue
  if os.getenv("PATCH07") and 1+f//325 not in [1,2,5,21,22,24]:continue
  action(f);writer.writerows(log);out.writerows(extra);save('cache/%03d.mesh'%F)

