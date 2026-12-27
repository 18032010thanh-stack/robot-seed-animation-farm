exec(open('hero.py').read().split('def render_shot(f,a,b):')[0])
import json
def disk(q,r,c,g,h=9):
 ball('disc',q,(r,r,h),c,g)
def ring3(q,r,w,c,g,arc=2*pi):
 tube('rim',[(q+p(r*cos(i*arc/60),r*sin(i*arc/60)),w,w) for i in range(61)],c,g,p(0,0,1))
def fish(q,r,c,g):
 ball('body',q,(r,r*.61,r*.17),c,g)
 for i in [-1,1]:ball('fin',q+p(-r,.19*i*r),(r*.47,r*.23,r*.17),c,g,rz(-i*30))
 ball('eye',q+p(.49*r,.07*r,r*.17),(r*.11,)*3,8,g+1)
def mark(q):
 for i in [-1,0,1]:block('mark',q+p(i*12,0),(3,13 if i==1 else 6,2),8,75,1)
def medal(q):
 disk(q,57,9,65);ring3(q+p(0,0,5),50,3,6,66);fish(q+p(0,10,12),31,11,67);mark(q+p(0,-26,13))
def brass(q):
 ring3(q+p(0,49),28,7,9,72)
 pill('key',q+p(0,22),q+p(0,-67),8,9,72)
 for i in [0,1]:block('tooth',q+p(12,-62+17*i),(13,5,6),9,72,2)
 fish(q+p(0,49),17,9,72);mark(q+p(0,46,6))
def glass(q):
 disk(q,59,11,66,19);ring3(q,59,7,9,69);ring3(q+p(0,0,13),42,1.6,1,69)
 ring3(q+p(0,0,19),37,3,12,71,pi*.69)
 ball('shine',q+p(-33,19,17),(6,7,3),12,72)
def clock3(q,u):
 disk(q,62,14,60);disk(q+p(0,0,7),55,7,61)
 for i in range(12):
  D=i*pi/6
  pill('hour',q+p(45*sin(D),45*cos(D),14),q+p(50*sin(D),50*cos(D),14),2.2,8,66)
 hands=[2*pi*(.482+.001*u),pi*.746,2*pi*u]
 if reel_no==14:hands=[2*pi*(.5+1.5*sm(u,.1,.75)),2*pi*(.708+.125*sm(u,.1,.75)),2*pi*u]
 if reel_no==9:hands=[pi/3,pi*1.196,2*pi*u]
 for i,d in enumerate(hands):
  pill('hand',q+p(0,0,18+i*2),q+p(sin(d),cos(d))*(39 if i!=1 else 29)+p(0,0,18+i*2),2 if i==2 else 3.5,10 if i==2 else 8,69+i)
 for i in [-1,1]:ball('cap',q+p(i*47,48,-5),(27,17,16),10,74,rz(-i*43))
def gear3(q,r,c,g,turn,missing=False):
 disk(q,r,c,g,r*.165);ring3(q+p(0,0,r*.14),.65*r,.045*r,6,g+1)
 for i in range(12):
  if i==9 and missing:continue
  a=i*30+turn;m=rz(a)
  mid=q+m@p(0,r*1.025)
  pill('cog',mid-m@p(0,.12*r),mid+m@p(0,.08*r),r*.127,c,g)
 disk(q+p(0,0,r*.18),.24*r,8,g+2,r*.055)
 for i in range(4):
  v=rz(i*90+turn)@p(.454*r,0,.16*r)
  disk(q+v,.128*r,6,g+3,2)
def bird(q,u):
 ball('body',q,(62,41,36),6,55)
 ball('head',q+p(44,32),(32,33,32),14,55)
 ball('eye',q+p(55,39,30),(6,6,4),8,56)
 ball('beak',q+p(77,30),(19,7,9),9,57)
 for i in [-1,1]:
  m=rz(-31-33*sin(u*14))
  ball('wing',q+m@p(-46,0,33*i),(64,21,8),11,59,m)
 gear3(q+p(0,-2,45),22,9,62,-u*270)
def lamp3(q):
 cyl('body',q.x,q.y-54,q.z,45,98,7,54)
 for i in [-1,1]:
  cyl('cap',q.x,q.y+i*46,q.z,51,11,10,55)
  pill('rail',q+p(39*i,46,21),q+p(39*i,-43,21),3,6,58)
 ring3(q+p(0,50),30,3,9,60,pi)
 fish(q+p(3,3,46),24,10,64)
def board():
 block('tray',p(),(150,29,104),11,50,9);block('rim',p(0,25),(152,5,105),9,51,3)
def box3(q):
 block('case',q,(97,51,64),6,50,11)
 block('lid',q+p(0,43),(100,13,67),14,51,5)
 for i in [-1,1]:block('brass',q+p(67*i),(8,56,66),9,53,4)
 fish(q+p(0,1,66),26,9,58)
def object3(o,q,u):
 if o=='key':brass(q)
 elif o=='badge':medal(q)
 elif o=='clock':clock3(q,u)
 elif o=='lens':glass(q)
 elif o=='bird':bird(q,u)
 elif o=='lantern':lamp3(q)
 elif o=='box':box3(q)
def mechanism(o,ch,u):
 global view,offset
 v=sm(u,.01,.94)
 offset=p(480,266);view=rx(15+7*sin(5*u))@ry(-26+44*v if ch%2 else 28-44*v)
 if o in ['gear','broken','fit','small']:
  speed=-18+20*sm(u,0,.41)-2*sm(u,.44,.65) if ch in (0,11) else 122*v
  if o=='broken':speed=0;view=ry(22-24*v)@rx(12)
  if o=='fit' and ch==12:speed=77*sm(u,.64,1);view=ry(39-39*v)@rx(14)
  if o=='small':
   for i in range(3):
    place(p((i-1)*242,(i-1)*19),I,1.37);gear3(p(),[41,57,71][i],9 if i!=1 else 14,61+i*5,39*v)
  else:
   place(p(),I,1.91 if o!='broken' else 2.14)
   block('machine',p(0,0,-41),(297,176,11),8,50,14)
   gear3(p(-86,0,0),79,9,55,speed,o=='broken' or ch in (0,11))
   gear3(p(86,0,98*(1-sm(u,.04,.61)) if o=='fit' and ch==12 else 0),79,14,64,15-speed)
   if o=='broken':pill('chip',p(-12,-92*v,27),p(4,-92*v,27),11,9,73)
 elif o=='lock':
  place(p(),I,1.98);block('case',p(0,0,-42),(237,155,26),6,51,9);ring3(p(),72,5,9,52);disk(p(),64,8,53)
  for j in [-1,1]:disk(p(97*j,0,-10),12,9,65)
  place(p(0,0,71-31*v),rz(-106*v)@rx(53),1.76);brass(p(0,33))
 elif o=='bell':
  place(p(),rz(22*sin(5*pi*u)*(1-.54*u)),1.92)
  tube('bell',[(p(0,y),r,r) for y,r in [(-59,.1),(-59,79),(-51,79),(-42,65),(-10,46),(29,41),(50,20),(53,.1)]],9,60)
  cyl('handle',0,47,0,12,74,6,63);ball('tongue',p(18*sin(u*17),-63),(15,19,16),6,62)
  fish(p(0,-18,55),22,10,64)
 elif o in ['tray','cup','basket']:
  offset=p(480,218);view=rx(22+15*v)@ry(-30+50*v)
  place(p(),rz(7*sin(u*6) if ch in (1,6) else 0),1.89)
  if o=='cup':
   tea()
   if ch==1 and shot_no==8:ball('drop',p(52+37*v,134-189*v*v,25),(6,10,5),11,67)
  else:
   board()
   for i in [-1,0,1]:
    q=p(i*85,68)
    if o=='tray' and i<0:cyl('cup',q.x,30,0,31,80,7,56)
    elif o=='tray' and i==0:
     for h in range(5):ring3(p(0,63,h*9-18),27,6,7,60)
    else:
     for k in range(7):ball('pumpkin',q+ry(360*k/7)@p(18),(23,34,23),14,63)
     pill('stem',q+p(0,28),q+p(6,47),5,11,64)
 elif o=='photo':
  place(p(),rz(4-7*v),2.1);block('frame',p(),(152,98,6),7,52)
  block('portrait',p(0,6,7),(141,80,2),11,54)
  for i in [-1,1]:
   ball('jacket',p(i*53,-54,13),(46,34,3),3 if i<0 else 10,57)
   ball('head',p(i*53,10,16),(45,47,5),5,59)
   for j in [-1,1]:
    disk(p(i*53+j*16,10,23),7,8,60,3)
    if i<0:ring3(p(i*53+j*16,10,26),15,2,6,62)
   ball('smile',p(i*53,-13,23),(9,4,3),8,61)
   if i<0:ball('bun',p(i*53,60,19),(21,16,4),6,62)
   ball('hair',p(i*53,44,17),(44,13,5),6 if i<0 else 9,63)
   fish(p(i*53+12,-53,21),13,9,64)
 else:
  place(p(),rz((v-.5)*17),2.56 if o not in ['box','bird'] else 2.01)
  object3(o,p(),u)
exec(open('contact.py').read())
def generate(f,row):
 global F,parts,log,extra,view,offset,gift,slip,shot_no,reel_no
 a,b,ch,i,k,act,roles,o,words=row
 shot_no=i;reel_no=ch
 F=f;parts=[];log=[];extra=[];view=I;offset=p(480,244)
 u=(f-a)/(b-a-1);v=sm(u,0,1)
 if ch==4 and act=='macro' and o=='lens':lenshold(u)
 elif ch==7 and act=='inspect' and o=='badge':pinning(u)
 elif o=='lock':turning(u,'socket' if ch==11 else False)
 elif o=='turn':turning(u,True)
 elif o=='fit' and ch==12:gearfit(u)
 elif act=='coil' and ch==7:freeLoop(u)
 elif act=='macro':mechanism(o,ch,u)
 elif act=='inspect':
  view=rx(7+13*sin(pi*u))@ry((-1 if i%2 else 1)*(42-74*v))
  offset=p(439+20*v,231+24*sin(pi*u))
  place(p(),rz(8*sin(u*5)),1.41)
  hand(10,roles[0]=='1',.045+.08*sin(pi*u))
  if roles[0] in '623':tint(10,{'2':10,'3':14,'6':11}[roles[0]])
  place(world(p(-2,9,52)),R@rz(14),1.33)
  object3(o,p(),u)
 elif act=='phone':lens(0,u)
 elif act=='swap':
  def top():
   if o=='cup':tea()
   else:
    board();object3(o,p(0,87),u)
  gift=top;passbox(u*99)
  if roles[1]!='1':
   tint(20,11 if roles[1]=='6' else 14)
   parts[:]=[r for r in parts if not 23<=r[2]<=25]
  A=rx(21+16*sin(u*pi))@ry(-26+44*v)
  mat=array(A@view.inverted()).T
  for *_,q in parts:
   q[:,:,:3]=(q[:,:,:3]-array(offset))@mat*1.27+array(p(480,212))
   q[:,:,3:]=q[:,:,3:]@mat
 elif act=='coil':
  slip=(ch==5 and i==6) or ch==12
  cable(21,4+5.9*u)
  if ch==13:tint(30,14)
  if slip:
   delta=array(view@rz(57)@p(226*sm(u,.27,.79)))
   for _,_,g,_,_,xyz in parts:
    if g>60:xyz[:,:,:3]+=delta
  if ch!=13 and roles[0] in '13':
   for h in [10,30]:tint(h,3 if roles[0]=='1' else 14)
  A=rz(-48 if ch==7 else -17 if ch==12 else 8 if ch==5 and i==6 else -18 if ch==5 else -30)@ry(-16+31*v)
  for *_,q in parts:
   q[:,:,:3]=(q[:,:,:3]-array(offset))@array(A).T*(.76 if ch==13 else .9)+array(p(487,220+19*sin(7*u)))
   q[:,:,3:]=q[:,:,3:]@array(A).T
 for _,g,name,j,*pts in log:assert abs((V(pts[:3])-V(pts[3:6])).length-pts[-1])<.002
 save('cache/%03d.mesh'%f)
args=sys.argv[sys.argv.index('--')+1:]
for row in json.load(open('cuts.json')):
 a,b,ch,i,k,act,roles,o,words=row
 if act not in ['phone','coil','swap','inspect','macro']:continue
 if args[0]=='proof':generate((a+b)//2,row)
 elif args[0]=='focus':
  if (ch,i) in [(4,5),(7,2),(7,11),(11,3),(12,8),(13,1),(5,6),(5,11),(3,4)]:
   for v in [.17,.52,.84]:generate(a+int((b-a)*v),row)
 elif ch==int(args[0]):
  for f in range(a,b):generate(f,row)
