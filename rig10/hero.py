exec(open('act.py').read().split('def build(f):')[0])
def cyl(name,x,y,z,r,h,c,g):
 tube(name,[(p(x,y+i,z),r*k,r*k) for i,k in [(0,.005),(0,.96),(2,1),(h-2,1),(h,.96),(h,.005)]],c,g)
def pie(phase,fire=False):
 block('platter',p(),(150,29,107),11,51,10)
 block('lip',p(0,24),(151,6,108),9,52,4)
 cyl('cake',0,30,0,99,97,7,53)
 for y in [49,84]:cyl('jam',0,y,0,100,10,10,54)
 cyl('frosting',0,111,0,102,21,12,55)
 for i in range(18):
  a=i*pi/9
  ball('drip',p(94*cos(a),111,94*sin(a)),(10,11+9*(i%3),10),12,55)
  ball('cream',p(83*cos(a),134,83*sin(a)),(15,12,15),12,55)
 for i in range(6):
  a=pi*i/3+.32
  q=p(65*cos(a),147,65*sin(a))
  ball('berry',q,(15,18,15),10,56)
  ball('leaf',q+p(-4,15),(11,4,7),11,57,rz(-17))
 for i in [-1,0,1]:
  x=29*i
  cyl('candle',x,134,0,6,52,11 if i==0 else 13,60)
  for y in [144,158,172]:cyl('stripe',x,y,0,6.4,5,12,61)
  pill('wick',p(x,186),p(x,191),1.45,8,62)
  if fire:
   ball('fire',p(x,201,0),(7,13+2*sin(phase*6+i),6),9,63,rz(12*sin(phase*9+i)))
def tea():
 block('platter',p(),(150,29,107),11,51,10)
 block('lip',p(0,24),(151,6,108),9,52,4)
 cyl('mug',0,30,0,60,107,7,53)
 cyl('band',0,44,0,61,11,14,54)
 cyl('tea',0,135,0,55,4,6,55)
 tube('handle',[(p(53+39*sin(i*pi/32),86+36*cos(i*pi/32),0),9,9) for i in range(33)],7,56,p(0,0,1))
 ball('heart',p(-8,91,59),(10,18,3),10,57,rz(34));ball('heart',p(8,91,59),(10,18,3),10,57,rz(-34))
def render_shot(f,a,b):
 global F,parts,log,extra,view,offset,gift
 F=f;parts=[];log=[];extra=[];view=I;offset=p(480,244)
 u=(f-a)/(b-a-1);v=sm(u,.03,.92)
 if a in (0,1200):
  offset=p(450+93*u,169+25*sin(pi*u) if a==0 else 222-108*u)
  view=rz(-15+36*u)@rx(18+14*v)@ry(34-51*v) if a==0 else rz(16-9*v)@rx(11+8*v)@ry(-37+26*u);place(p(),I,1.38-.085*u);pie(u)
 if a==250:
  gift=tea;passbox(u*99)
  A=rx(23+14*sin(pi*u))@ry(-27+41*v)
  mat=array(A@view.inverted()).T
  for *_,q in parts:
   q[:,:,:3]=(q[:,:,:3]-array(offset))@mat*1.31+array(p(480,222))
   q[:,:,3:]=q[:,:,3:]@mat
 if a==475:
  offset=p(353+68*v,273)
  place(p(),rz(90)@ry(58-65*sm(u,0,.48)),3.18);hand(10,True,.83)
  pill('second',p(0,-89,52),p(21*sin(6*u),-89+21*cos(6*u),52),.88,10,18)
 if a in (600,1290,1450):
  caught=a==1290
  sink=sm(u,.35,.48)-sm(u,.49,.86) if caught else 0
  view=rz((1-v)*16 if caught else (8*sin(u*pi*2)*(1-v) if a==600 else 0))@rx(24-12*v if a!=600 else 26+27*v)@ry(-20+40*v)
  offset=p(480,202-47*sink)
  fall=315*(1-sm(u,.02,.395)) if caught else 0
  place(p(0,fall));tea() if a==600 else pie(u,a==1450)
  for i in range(2):
   side=1 if i else -1
   r=1-sm(u,.36,.53) if caught else 0
   m=Mat(((0,-side,0),(0,0,1),(-side,0,0)))
   place(p(side*(201+112*(1-sm(u,0,.35)) if caught else 201),-61.42-41*(1-sm(u,.02,.38)) if caught else -61.42,0),m)
   cup(10+20*i,False,r)
  zoom=1.25+.25*v if a!=1450 else 1.31+.09*v
  for *_,q in parts:
   q[:,:,:3]=(q[:,:,:3]-array(offset))*zoom+array(offset)
 if a==950:lens(0,u)
 for _,grp,name,idx,*pts in log:
  assert abs((V(pts[:3])-V(pts[3:6])).length-pts[-1])<.002
 save('cache/%03d.mesh'%f)
ranges=[(0,42),(250,310),(475,515),(600,646),(950,1005),(1200,1230),(1290,1365),(1450,1492)]
args=sys.argv[sys.argv.index('--')+1:]
for a,b in ranges:
 if args[0]=='test':
  for k in [.18,.49,.86]:render_shot(int(lerp(a,b,k)),a,b)
 else:
  for f in range(max(int(args[0]),a),min(int(args[1]),b)):render_shot(f,a,b)
