"""Second act. Analytically drawn multiplane cels and reusable live broadcast."""
from ink import *
from math import sin,cos,pi,radians
from random import Random
D='1c152b'
def mix(a,b,t):return a+(b-a)*t
def u(f,a,b):return min(1,max(0,(f-a)/(b-a)))
def ease(f,a,b):
 v=u(f,a,b);return v*v*(3-2*v)
def key(f,*pts):
 for (i,x),(j,y) in zip(pts,pts[1:]):
  if f<=j:return mix(x,y,ease(f,i,j))
 return pts[-1][1]
def tr(c,x,y,s=1,a=0,sy=None):
 c.save();c.translate(x,y);c.rotate(radians(a));c.scale(s,s if sy is None else sy)
def push(c,s,x=480,y=270):
 tr(c,x,y,s);c.translate(-x,-y)
def box(c,x,y,w,h):
 c.save();c.rectangle(x,y,w,h);c.clip()
def bg(c,col):
 color(c,col);c.paint()
def label(c,x,y,w,h,txt,col):
 c.save();c.select_font_face("DejaVu Sans",0,1);c.set_font_size(40)
 a,b,q,v,*_=c.text_extents(txt)
 c.translate(x,y);c.scale(w/max(q,.01),h/max(v,.01));c.move_to(-a,-b)
 color(c,col);c.show_text(txt);c.restore()
def cloud(c,x,y,rx,ry,col):
 tr(c,x,y,rx,0,ry);rect(c,-1,-1,2,2,rad(0,0,1,col,col,col[:6]+'00'));c.restore()
def soft(c,draw,k=5):
 s=cairo.ImageSurface(cairo.FORMAT_RGB24,math.ceil(960/k),math.ceil(540/k));q=cairo.Context(s)
 q.scale(1/k,1/k);q.set_line_cap(1);q.set_line_join(1);draw(q)
 tr(c,0,0,k);c.set_source_surface(s,0,0);c.get_source().set_extend(cairo.EXTEND_PAD);c.paint();c.restore()
def dust(c,f,amount=60,seed=4,weight=1):
 r=Random(seed)
 for i in range(amount):
  s=r.uniform(.4,2.4)*weight;x=(r.uniform(0,1020)+s*f*.21)%1020-30;y=(r.uniform(0,600)+s*f*.33)%600-30
  ell(c,x,y,s,s*.71,'ffe6c4'+r.choice(('67','14','56','26')))
def grain(c,x,y,w,h,n,seed=0):
 r=Random(seed)
 for i in range(n):
  a=r.uniform(x,x+w);b=r.uniform(y,y+h);s=r.uniform(.5,6)
  poly(c,[(a,b),(a+s,b-s*.45),(a+s*1.6,b+.7*s),(a+.6*s,b+s)],r.choice(('ffe4c71d','03001a1f','651b141e')))
def streak(c,f,amount=50):
 r=Random(f//2)
 for i in range(amount):
  tr(c,480,270,1,r.uniform(0,360));x=r.randint(125,500)
  poly(c,[(x,0),(610,-2),(610,2)],r.choice(('ebf5ff50','d3e8ff30','fffefa26')));c.restore()
def shine(c,x,y,s):
 if s<=0:return
 glow(c,x,y,s*3,'ffd8a3',.8)
 for a in (27,117):
  tr(c,x,y,s,a);poly(c,[(1,0),(0,.06),(-1,0),(0,-.06)],'fff9ea');c.restore()
def foliage(c,x,y,s=1):
 tr(c,x,y,s);r=Random(20)
 for dest in [(-67,-186),(46,-209),(8,-192)]:
  line(c,[(0,0),(-4,-90),dest],D,15)
 for i in range(100):
  X=r.gauss(0,41);Y=r.gauss(-180,27)
  if (X/100)**2+((Y+180)/60)**2<1:ell(c,X,Y,22,16,r.choice(('1d1e38','222840','1b333e','29374b','162034')),D,.7)
 c.restore()
def glass(c,x,y,w,h,n,m,dark='17182e',bright='ffe2ad',ratio=.1,seed=11):
 rect(c,x,y,w,h,dark);sx=w/n;sy=h/m;r=Random(seed)
 for i in range(n):
  for j in range(m):
   X=x+i*sx;Y=y+j*sy
   if r.random()<ratio:rect(c,X,Y,sx*.9,sy*.73,bright)
   else:rect(c,X,Y,sx*.9,sy*.7,r.choice(('8977aa10','81b6ff12','13052435')))
  line(c,[(X,y),(X,y+h)],'45344c',max(.65,sx*.038))
def skyline(c,mode=0):
 bg(c,lin(0,0,0,470,'101328','212439','42333b'))
 glass(c,-60,-90,548,490,16,9,'14162b','dbb789',.04)
 glass(c,600,-330,380,790,23,25,'1a1830','bd9876',.03)
 glass(c,177,-150,498,551,19,22,'202136','42697e',.02)
 for i in range(4):foliage(c,110+i*260,410,1.2)
 if mode==1:
  tr(c,287,122,1,-4)
  poly(c,[(-240,-140),(-142,-25),(-59,-69),(0,-14),(19,-59),(107,-46),(155,-208),(240,-127),(170,270),(-230,270)],lin(15,-112,10,224,'564347','241a2b'))
  for i in range(12):
   x=i*31-180;poly(c,[(x,-68+i*7%52),(x+26,105),(x+6,220)],'2117287f')
  c.restore()
 if mode in (0,1,2):
  r=Random(8)
  for i in range(80):
   x=r.uniform(-120,960);y=r.uniform(298,488)-mode*69;s=r.uniform(18,87)
   poly(c,[(x,y),(x+s,y-s*.64),(x+s*1.6,y+s*.46),(x+s,y+s),(x,y+s*.48)],r.choice(('352838','392c34','2c222e','46343b','473637')),'514036',2)
  poly(c,[(-40,510-mode*47),(255,405-mode*47),(444,470-mode*47),(742,345-mode*47),(994,448-mode*47),(1010,560),(-10,560)],lin(460,250,490,490,'312837','191728'))
 else:
  rect(c,-10,300,1010,124,lin(0,305,0,408,'d59971','7d6260'),'60292c',8)
  for i in range(17):rect(c,i*62,298,6,126,D)
  rect(c,-10,414,1030,130,'1d1c32')
  for i in range(24):line(c,[(-10,446+i*4),(970,427+i*4)],'8eb0df28',1)
  foliage(c,752,443,1.21);line(c,[(49,520),(47,112),(67,88),(122,94)],D,16)
  line(c,[(884,575),(822,-30)],'201825',26)
 bg(c,'19112457');glow(c,717,133,178,'acc8f1',.18)
def bokeh(c,phone=False):
 if phone:bg(c,rad(610,195,690,'22263b','131321','070811'))
 else:soft(c,lambda q:skyline(q,3),14);bg(c,'0e10229d')
 for x,y,s,k in [(186,92,68,'d6986160'),(747,151,132,'a5e0f242'),(108,299,96,'5475ab24'),(668,242,67,'d0f4ff2c'),(843,272,52,'8fc1e638'),(744,365,31,'aed7fd4e'),(318,453,117,'763e451b')]:
  cloud(c,x,y,s,s,k)
def beetle(c,f):
 push(c,1+.031*u(f,820,853))
 bg(c,rad(385,220,600,'56473d','312729','231d28'))
 r=Random(32)
 for i in range(16):
  x=r.uniform(-240,960);y=r.uniform(-32,600)
  line(c,[(x,y),(x+91,y+133),(x+189,y+180)],'140e1b28',7)
 dust(c,f,27)
 for side in [1,-1]:
  tr(c,0 if side>0 else 960,0,side,0,1)
  poly(c,[(-40,44),(103,74),(145,148),(179,270),(265,347),(412,558),(157,564),(91,443),(-40,282)],lin(113,32,32,574,'271617','533020','ca7337') if side>0 else lin(119,32,32,574,'28181a','4a2819','97502b'),'ad7760',1.3)
  for x,y in [(151,264),(231,382)]:
   tr(c,x,y,1,-54 if side>0 else -46);ell(c,0,0,30,9,'24141c','c2815d',1.2);c.restore()
  c.restore()
 poly(c,[(-25,-40),(993,-48),(992,53),(843,71),(731,58),(640,79),(552,63),(470,86),(382,65),(301,79),(208,60),(108,76),(-35,59)],lin(0,-9,0,103,'190e1a','3f251e','d48a4e'),'ab7158',1.1)
 r=Random(8)
 if f>=841:
  for i in range(83):
   t=(f-841-r.random()*4);x=r.gauss(474,45)
   if t>0:ell(c,x,75+t*t*r.random()*.45,r.uniform(.3,2),1.2,'e5bf8d99')
 c.restore()
def warning(c,x,y,w,h):
 box(c,x,y,w,h);rect(c,x,y,w,h,'191526')
 for i in range(-2,int(w/h)+1):poly(c,[(x+i*h,y+h),(x+(i+.8)*h,y),(x+(i+1.4)*h,y),(x+(i+.55)*h,y+h)],'8b5418')
 c.restore()
def instrument(c,f):
 bg(c,lin(36,75,808,347,'3e272d','1a1725','12162d'))
 tr(c,0,117,1,-7);warning(c,-95,-14,348,86);warning(c,755,-14,272,86)
 for y in (-45,90,191,412):line(c,[(-20,y),(1040,y)],'151328',8);grain(c,0,y-18,1010,29,145,y)
 c.restore()
 rect(c,232,-6,536,556,lin(154,45,600,490,'382126','211c2c','17182c'),D,6)
 push(c,key(f,(1034,.87),(1041,1.042),(1047,1)))
 tr(c,480,270)
 ell(c,4,2,240,240,'1211269d');ell(c,4,2,234,234,lin(-130,-180,124,205,'fec54d','e7a638','995e21'),D,5)
 ell(c,2,1,195,196,rad(-63,-145,352,'fcf0dc','e6d8d2','ccc3c5'),'412433',5)
 for i in range(37):
  if i%6 and not (6<=i<=12 or i>=31):continue
  tr(c,0,0,1,135+7.5*i);line(c,[(153 if i%12==0 else 172,0),(191,0)],'382539',3.5 if i%12==0 else 1.9);c.restore()
 c.new_path();c.arc(0,0,165,.065,.792);finish(c,None,'7487af',7)
 label(c,72,14,79,45,'100','291e41');label(c,-10,101,19,29,'G','43324a')
 for x in (86,109,137):line(c,[(x,11),(x,61)],'d8cbca',1.8)
 ell(c,107,129,5,5,'c99037',D,1.7)
 tr(c,0,0,1,key(f,(1035,135),(1041,405)))
 poly(c,[(-38,-5),(14,-6),(191,0),(22,5),(-38,5)],'29224d',D,2);c.restore()
 ell(c,0,0,24,24,rad(-5,-8,32,'fff29e','eeb649','af6125'),D,3)
 ell(c,0,0,6,6,'894b14',D,1);line(c,[(-5,1),(5,-1)],D,1)
 r=Random(0)
 for i in range(14):
  tr(c,0,0,1,r.randint(0,360));ell(c,213,0,r.uniform(3,8),r.uniform(6,17),r.choice(('ffe99c52','77431835')));c.restore()
 c.restore();c.restore();dust(c,f,33)
 if f<1047:streak(c,f)
def droplet(c,x,y,s,t,fall=False):
 tr(c,x,y,s);h=1+t*.65
 glow(c,0,12*h,84,'ffdbb4',.33)
 poly(c,[(0,0),(3,14*h,22,14*h,22,34*h),(22,60*h,-22,60*h,-22,34*h),(-22,16*h,-4,14*h,0,0)],lin(-5,0,4,58,'d6b999','fff8e7'),'806250',1.25)
 ell(c,-8,31*h,5,7,'fff');c.restore()
def dripper(c,f):
 t=u(f,1054,1069);fall=u(f,1112,1119)**2
 bg(c,rad(445,206,719,'825947','533339','24192b'))
 r=Random(76)
 for X,Y in [(-40,129),(970,-171),(916,615)]:
  line(c,[(464,36),(X,Y)],'3b2028',19);line(c,[(472,32),(X+7,Y-2)],'bb7b5760',5)
  for i in range(97):
   t0=r.random();x=mix(465,X,t0)+r.gauss(0,33);y=mix(36,Y,t0)+r.gauss(0,33)
   s=r.uniform(2,16);poly(c,[(x,y),(x+s,y-6),(x+s*1.68,y),(x+4,y+s*.6)],r.choice(('bd795c','4a282d','784437','9e5a40')))
 for i in range(45):
  x=r.uniform(-54,916);y=r.uniform(0,540);line(c,[(x,y),(x+127,y-14)],'efbe9620',1.6)
 steel=lin(425,0,555,0,'50303a','624147','422634')
 rect(c,425,-16,134,126,steel,D,2);ell(c,492,111,67,24,steel,D,2)
 poly(c,[(446,112),(446,91,535,91,535,112),(511,258),(472,258)],steel,D,2)
 ell(c,491,258,20,10,'402533',D,2)
 droplet(c,491,235+344*fall,.58+t*.35+fall*.63,u(f,1111,1117))
 if f<1060:bg(c,'ffcc8839')
def lantern(c,f):
 push(c,1+.2*ease(f,1078,1086),496,216)
 bg(c,'10162a')
 glass(c,-42,-208,1060,823,40,13,'202847','475777',.09)
 rect(c,94,-10,30,580,'1e2035');rect(c,760,-10,48,580,'16192e')
 poly(c,[(421,-3),(538,4),(624,139),(541,236),(705,565),(384,565)],'91a4c02a')
 for i in range(11):line(c,[(421+i*31,0),(426+i*31,575)],'151831',6)
 foliage(c,888,582,1.45);glow(c,925,382,169,'ffc696',.21)
 poly(c,[(389,162),(455,167),(418,560),(345,560)],lin(355,410,426,412,'271d2a','644635','352732'),D,5)
 for x in [357,389]:line(c,[(x,544),(x+31,172)],'292233',4)
 poly(c,[(246,-30),(595,-17),(586,218),(490,235),(222,210)],'564234',D,5)
 poly(c,[(262,-28),(482,-17),(473,203),(241,184)],lin(230,-30,277,180,'b07c49','d99c56'),'413139',5)
 poly(c,[(503,1),(582,15),(567,193),(496,205)],'dca35c','362832',5)
 for x in [358,529]:line(c,[(x+13,-9),(x,192)],'48313a',11)
 glow(c,301,87,306,'ffd590',.15)
 droplet(c,491,224,.37+.10*u(f,1070,1088),u(f,1083,1091))
 c.restore()
def chamber(c,f):
 push(c,1+.036*u(f,1120,1140))
 bg(c,lin(0,0,0,420,'211d33','3f364b','332c43'))
 for x in range(0,990,119):
  for y in range(-132,420,142):
   X=x;Y=y-x*.062*(1-y/440)
   poly(c,[(X,Y),(X+119,Y-7),(X+119,Y+142),(X,Y+146)],'9c776612','21172c',2)
   grain(c,x,Y,119,8,36,x+y)
  grain(c,x,0,122,430,295,x)
  for i in range(9):
   j=x+i*11;line(c,[(j,282),(j-2,292+j%63)],'7336202d',3)
 poly(c,[(-24,94),(153,169),(136,447),(-18,474)],'56393586','211729',2)
 rect(c,-15,222,88,98,'201926','775043',7);rect(c,-12,238,31,68,'43394b')
 for x in [182,257,729,832]:line(c,[(x-13,0),(x,430)],'130e204b',14)
 rect(c,0,405,960,47,'211a31')
 poly(c,[(-20,448),(225,422),(774,427),(993,458),(991,552),(-20,550)],rad(429,433,533,'b6927e','71565a','272036'),'1e1429',4)
 for i in range(6):ell(c,306,479,104+i*105,12+14*i,None,'f9dbc245',2)
 grain(c,0,442,955,98,470)
 ell(c,163,489,77,12,'25172a4a','241628',1.75)
 for i in range(6):
  a=pi*i/3;line(c,[(163+65*cos(a),489+10*sin(a)),(163+92*cos(a),481+36*sin(a)),(163+124*cos(a),491+49*sin(a))],D,1.1)
 line(c,[(0,439),(186,424)],'b34714',7)
 line(c,[(176,331),(847,317)],D,14);line(c,[(176,330),(847,316)],'353746',8)
 for x in (293,524,703):ell(c,x,328-(x-175)*.02,6,10,'262036',D,1)
 ell(c,702,320,15,15,None,D,4)
 poly(c,[(377,322),(417,320),(419,371),(406,378),(379,373)],'e57209',D,1.4)
 for x in range(381,418,6):line(c,[(x,322),(x,373)],'a8410d',1)
 line(c,[(228,387),(348,387)],D,9);line(c,[(228,384),(352,384)],'886665',5)
 for x in (241,341):line(c,[(x-13,386),(x,404),(x,422)],D,5)
 rect(c,314,368,12,11,'4297ac',D,1)
 rect(c,727,356,40,38,'211a2f','4b4253',4)
 ell(c,776,249,11,11,'968991',D,3);line(c,[(776,249),(770,251)],D,2)
 warning(c,598,249,106,13);label(c,611,223,86,18,'MikoIf','82718194')
 poly(c,[(-46,91),(365,197),(688,529),(-41,535)],lin(0,95,201,492,'e47c391f','ffa34a4c','ffe2ca25'))
 tr(c,369,91,1,-3.5)
 rect(c,-6,-6,228,147,'251e35',D,2)
 box(c,5,5,204,125);rect(c,5,5,204,125,lin(0,0,0,121,'0070a4','75cede'))
 for x,y in [(56,36),(151,27)]:
  for i in range(3):ell(c,x+11*i,y-4*(i%2),11,10,'e8ece7')
 for i in range(12):
  tr(c,35,31,1,i*30+f);line(c,[(18,0),(25,0)],'f8bd14',2.5);c.restore()
 for x,y in [(58,132),(192,126)]:ell(c,x,y,94,40,'148539')
 for x,y,col in [(35,31,'e7be0c'),(104+sin(f*.24)*12,81-abs(sin(f*.34))*15,'e68e00')]:
  ell(c,x,y,16,15,col)
  for i in (-5,5):ell(c,x+i,y-2,2,3,D)
  line(c,[(x-5,y+3),(x-2,y+7,x+4,y+6,x+5,y+3)],D,1.4)
 poly(c,[(0,17),(108,135),(78,135),(0,50)],'fff3');c.restore();c.restore()
 dust(c,f,48)
 if f<1124:bg(c,'ffe7bc43')
from kid import kid
from sun import sun
def emergent(c,f):
 from city import face,cyl,flag,sky,skyline,grit
 sky(c,814);skyline(c,244);cyl(c,762,22,107,460)
 face(c,(-80,-52,239,58,300,379,-80,391),18,14,.015,4)
 face(c,(644,214,1022,125,990,391,685,364),22,11,.42,1)
 flag(c,726,131,145,f)
 poly(c,[(134,-34),(206,-80),(256,21),(309,-30),(354,50),(417,-82),(531,4),(584,-77),(668,100),(693,305),(228,341)],lin(250,0,340,370,'98797a','503845','1a1426'),D,3)
 r=Random(56)
 for i in range(49):
  x=r.randint(214,620);y=r.randint(-117,203);w=r.randint(2,21)
  poly(c,[(x,y),(x+w,y+13),(x+w*.54,y+r.randint(22,138))],r.choice(['27183285','2921369c','c495831d']))
 poly(c,[(-60,302),(155,263),(248,300),(371,247),(553,291),(705,233),(992,298),(980,629),(-60,590)],lin(50,218,116,540,'796267','392c40','262135'),D,2)
 for i in range(13):
  x=i*86-45;y=r.randint(295,486)
  poly(c,[(x-47,y-48),(x,y-70),(x+109,y-54),(x+157,y),(x+71,y+28),(x+26,y+21)],'483c4b','2b2034',1.7)
  line(c,[(x-47,y-48),(x,y-70),(x+109,y-54)],'b0948772',1.5)
 tr(c,198,348,1,18);rect(c,-14,-534,28,520,'4b4250',D,3);poly(c,[(-22,-99),(22,-99),(42,0),(-37,0)],'4a3940',D,3);c.restore()
 grit(c,-40,275,1068,278);cloud(c,483,340,544,120,'d1a8853f')
def broadcast(c,f,x,y,w,h,mode):
 tr(c,x,y,w/960,0,h/540);box(c,0,0,960,540)
 bg(c,rad(541,287,640,'404f6b','22283c','15182b'))
 poly(c,[(34,15),(101,16),(661,374),(226,540)],lin(16,11,550,500,'c2d7ed53','cedeff0a'))
 big=mode==2 or mode==0 and f>=1213
 sun(c,486 if mode!=1 else 487,183 if big else 113,161 if big else 93 if mode==1 else 63,'salute' if mode else 'heart','shock' if f>=1400 else 'laugh' if f>=1388 else 'talk',.2 if f<1388 else -.27,0,f/30,wave=ease(f,1227,1236) if mode else .97,light='cool',tilt=8*sin(f*.21))
 if mode==1 and f>=1241:
  a=ease(f,1241,1249)
  rect(c,39,301,492*a,98,'159b9ede')
  rect(c,38,301,7,98,'f9ffff')
  if a>.16:label(c,67,321,251*a,57,'HERO','f4fff9')
 ell(c,46,46,16,15,'278e99','fbffff',2);label(c,69,38,90,14,'PANORA','faf9ff');label(c,825,38,76,13,'● LIVE','ec464c')
 if mode==0:
  for i in range(9):rect(c,i*120,0,7,540,'11152c8a')
  for i in range(5):rect(c,0,i*111,960,7,'19152698')
 c.restore();c.restore()
def person(c,x,y,k,arms=False,col='0b0917'):
 tr(c,x,y,k);ell(c,0,-69,9,12,col)
 line(c,[(0,-56),(0,-29)],col,20)
 for s in (-1,1):
  line(c,[(s*4,-31),(s*7,-1)],col,8)
  line(c,[(s*7,-58),(s*17,-72 if arms else -44),(s*21,-92 if arms else -28)],col,5)
 c.restore()
def giant(c,f):
 r=Random(33);z=1+ease(f,1172,1226)*.4;push(c,z,506,233)
 from city import face
 bg(c,lin(0,0,0,540,'15172c','2b263b','746875'))
 face(c,(147,-280,826,-310,1215,466,-220,466),21,21,.21,4)
 rect(c,192,94,605,278,'161324')
 broadcast(c,f,197,100,595,265,0)
 for i in range(7):line(c,[(187+i*98,29),(147+i*114,435)],'443644',4)
 rect(c,-40,419,1060,70,'282439');rect(c,-40,480,1060,117,lin(0,459,0,545,'4e4d61','242944'))
 for x in [94,681,887]:
  glow(c,x,424,138,'ffdd89',.53);line(c,[(x,484),(x-2,407)],D,5);rect(c,x-8,395,13,16,'fff2cf',D,2)
 for i in range(8):person(c,r.randint(40,892),481,r.uniform(.23,.55),i%3==0)
 glow(c,492,282,378,'c4dbff',.11);cloud(c,574-f%29,77,81,35,'fff8ee48')
 for x in [114,731,835]:line(c,[(x,576),(x+8,453)],'0c0c1c',24)
 c.restore()
def bar(c,f):
 bg(c,lin(0,0,0,540,'291c2a','63443c','191322'))
 for i in [0,768]:
  glass(c,i,0,189,314,6,5,'17182c','89726b',.19);rect(c,i,143,189,8,D);rect(c,i+85,0,8,297,D)
 rect(c,0,336,960,220,'231826')
 for i in range(23):rect(c,i*45,338,1.6,300,'56404a')
 for i in range(13):
  x=285+i*35;rect(c,x,268,19,73,['435e63','3f3529','6b5b4c'][i%3],D,3);rect(c,x+4,314,3,17,'a3b797')
 rect(c,236,335,532,12,'745350',D,3);rect(c,220,29,566,297,'0f0f1d',D,6)
 broadcast(c,f,227,36,551,282,1)
 ell(c,157,241,43,58,'100c17','796271',3)
 poly(c,[(137,266),(179,266),(203,308),(259,329),(269,550),(63,559),(70,329),(119,306)],'110d20','655669',3)
 line(c,[(112,302),(172,321),(215,312)],'a8978e',5)
 tr(c,852,455,1,4*sin(f*.27))
 rect(c,-63,-49,126,207,'38655a',D,4);ell(c,0,-92,39,49,'976856',D,3)
 poly(c,[(-43,-70),(-55,-128),(-26,-146),(16,-143),(42,-122),(35,-56),(12,-124),(-3,-121)],'aaccbe',D,3)
 for a in [-1,1]:
  line(c,[(a*7,-100),(a*21,-105)],D,3)
  line(c,[(a*4,-96),(a*12,-96)],D,2)
 line(c,[(-9,-76),(4,-71),(16,-78)],D,3)
 line(c,[(-39,-52),(-6,-35),(22,-44)],'2c3c33',3)
 line(c,[(-46,-11),(-81,-97),(-115,-195)],D,38);line(c,[(-46,-11),(-81,-97),(-115,-195)],'417064',31)
 ell(c,-116,-204,13,21,'a58067',D,2);c.restore()
def phone(c,f):
 z=1+.18*ease(f,1294,1308);tr(c,496,277,z,-4+1*sin(f*.13))
 poly(c,[(55,57),(151,-24),(207,51),(247,288),(-41,317),(-70,129)],lin(-32,67,201,248,'865551','4f302c','201620'),D,5)
 rect(c,-131,-248,266,481,'141726','080915',9)
 box(c,-121,-231,244,447);bg(c,'191e30')
 y=-240+350*(1-ease(f,1263,1268))+139*ease(f,1299,1306)
 rect(c,-121,y,243,310,lin(-12,y,85,y+261,'e4dcd0','8f8b8e'))
 kid(c,0,y+104,196,'mug','flat',.04,t=f/30,light='mono')
 rect(c,-82,y+232,174,59,'25232c',D,3);label(c,-67,y+238,142,42,'100 G','f1f0ee')
 if y>-231:broadcast(c,f,-121,y-219,248,222,2)
 if f>1276:
  rect(c,-110,y+17,206,43,'101529')
  label(c,-98,y+22,184,30,'VILLAIN','f0f6ff')
 if f>1300:
  rect(c,-113,y-36,226,40,'19969c');label(c,-102,y-31,134,29,'HERO','fff')
 rect(c,-124,70,251,160,'1c2030eb')
 for i in range(4):
  ell(c,-99,91+i*36,10,10,['384254','754449','436269','907459'][i])
  rect(c,-80,85+i*36,138+32*sin(i*4),6,'3d4159');rect(c,-80,97+i*36,67,3,'46475b')
 rect(c,-121,-231,245,30,'151c32')
 ell(c,-105,-214,5,5,'258a89');label(c,-97,-220,42,9,'PANORA','fff');label(c,62,-221,38,10,'● LIVE','e24343')
 c.restore()
 for j in range(4):ell(c,-123,69+j*19,18,11,'966d60',D,2)
 poly(c,[(143,105),(116,14),(112,-36,134,-35,141,-9),(166,36),(170,122)],'8d6356',D,3)
 c.restore()
 if f>=1301:streak(c,f,29)
def pole(c,f):
 tr(c,322,223,1,3)
 rect(c,-71,-366,140,830,lin(-72,0,74,0,'bd8862','807773','535467','26324b','15172a'),D,3)
 rect(c,-51,-370,4,883,'d1c5bb82');rect(c,19,-370,2,888,'b5d0d02b')
 rect(c,-72,-32,143,8,'17152580')
 if f>=1337:
  for i in range(14):
   a=i*5;d=9+i%6*6+abs(sin(f*.26+i))*17
   rect(c,65+d*cos(a),97+d*sin(a),6,8,'e6d5bc9e',D,1)
 c.restore()
def crush(c,f):
 z=1+.18*ease(f,1410,1434)+.13*ease(f,1436,1451)
 tr(c,349,276,z,(-2 if f<1456 else 25))
 metal=lin(-171,0,179,0,'826957','d8b792','e2cba7','384a5a','31445b')
 v=9+32*ease(f,1410,1420)+31*ease(f,1436,1449)
 for sign in [-1,1]:
  tr(c,0,0,1,0,sign)
  poly(c,[(-177,490),(-177,147),(-189,113,-168,103,-154,102),(-159+v,64),(-179+v,-4),(167-v,-16),(163-v,89),(165,101),(190,110,181,136,182,148),(182,510)],metal,D,3)
  line(c,[(-176,140),(-161,94,-97,144,-12,114),(65,95,110,136,175,111)],D,3)
  for i in range(6):
   x=-140+49*i;line(c,[(x,111),(x+9,149),(x+5,184),(x+15,193)],'24172388',1)
  c.restore()
 def hand(x,y,k):
  tr(c,x,y,k,0)
  poly(c,[(817,120),(509,25),(360,-17,295,-47,239,-49),(176,-61),(109,-98),(36,-83),(-11,64),(61,106),(162,87),(236,57,268,93,395,148),(768,284)],lin(0,-100,-22,105,'ffe3c9','f9deb9','9c99b8','8286a5'),D,3)
  poly(c,[(87,-84),(116,-63),(152,-78),(223,10),(317,14),(388,100),(484,40),(565,115),(666,108),(684,242),(226,81),(96,103)],'9294b5')
  for i in range(4):
   y=-85+i*42;a=-145+v*.77+abs(1-i)*12
   poly(c,[(122,y),(55,y-14,4,y-10,-32,y-15),(a+24,y-16),(a-8,y-14,a-12,y+19,a+8,y+20),(a+47,y+19),(-23,y+29),(52,y+21),(105,y+30)],'9595b2',D,2.7)
   poly(c,[(a+1,y+12),(a-5,y-12,a+7,y-14,a+24,y-13),(-60,y-11),(-17,y-14),(0,y-8),(70,y-9),(106,y+8),(36,y+5),(10,y+1),(-22,y+9),(-61,y+4)],'f8dabf')
   ell(c,a+16,y+4,14,10,'e1bda8','56404e',1.7)
   line(c,[(16,y-11),(31,y-5),(27,y+3)],'614f61',1.1)
  poly(c,[(203,49),(123,75),(53,139),(19,146,-6,128,24,103),(63,68),(69,50)],'9194b1',D,2.6)
  c.restore()
 if f<1456:hand(0,0,1)
 else:hand(0,-178,.8);hand(0,91,.85)
 c.restore();dust(c,f,27)
def story(c,f,layer):
 ac=layer=='actors';back=layer=='back';front=layer=='front';t=f/30
 if front:
  if 820<=f<916 or 946<=f<1034 or 1141<=f<1259 or 1324<=f<1410:
   dust(c,f,46);glow(c,419+193*sin(t),100,318,'ffd8a6',.082)
  if 946<=f<970:
   q=1-ease(f,946,970);cloud(c,487,314,663,154,'bf9b86%02x'%int(155*q))
  return
 if f<854:
  if back:beetle(c,f)
  else:kid(c,484,231,174+3*sin(t),'stand','closed' if f in range(838,844) else 'flat',.02,t=t,tilt=3.2*sin(f*.2))
 elif f<916:
  if back:
   r=Random(62)
   for i in range(15):
    x=r.randint(0,950);y=r.randint(306,517);z=r.randint(48,178)
    poly(c,[(x-z,584),(x-z*.7,y-26),(x,y-z),(x+z*.5,y),(x+z,596)],'25212caa')
  if ac:
   x=491+7*sin(t*4);h=key(f,(854,67),(882,81),(883,99),(915,113));y=key(f,(854,166),(881,143),(883,119),(914,108))
   m=abs(sin(f*.52))*.62+.06 if 868<=f<888 or 897<=f<916 else .03
   sun(c,x,y,h,'heart','talk' if m>.06 else 'smile',-.1,2*sin(t*3),t,heart=ease(f,898,907),wink=.96 if 886<f<893 else 0,tilt=key(f,(854,-6),(874,11),(885,10),(901,8),(914,-2)),mouth=m)
 elif f<946:
  if ac:
   from action import smoke
   smoke(c,f,669,343,.29);glow(c,520,186,145,'fff4c6',.35)
 elif f<985:
  if back:emergent(c,f)
  if ac:
   q=ease(f,946,963);H=57+9*q+11*ease(f,965,984);Y=210-58*q+15*ease(f,965,984)+4*sin(t*11)
   ell(c,476,Y+H*3.01,49,17,'17132292')
   c.save();c.rectangle(0,0,960,284+q*208);c.clip()
   kid(c,476,Y,H,'walk' if f<966 else 'stand','flat' if f<971 else 'smirk',0,t=t,step=(f-946)/16);c.restore()
 elif f<1034:
  if back:soft(c,lambda q:skyline(q,0),9)
  elif f<1007:
   q=ease(f,996,1003);sun(c,480+128*q,176+64*q,274+4*q,'hover','grin',q,14*q,t,tilt=q*18,wink=.3*q)
  else:
   q=ease(f,1010,1027);kid(c,467+q*34,281+q*24,313+30*q,'stand','smile',.05+.39*q,t=t,blink=1 if 1028<=f<1030 else 0)
 elif f<1141:
  if back:
   if f<1054:instrument(c,f)
   elif f<1070 or 1110<=f<1120:dripper(c,f)
   elif f<1094:lantern(c,f)
   elif f<1110:soft(c,lambda q:skyline(q,1),7)
   else:chamber(c,f)
  if ac and 1094<=f<1110:kid(c,489,185,302,'stand','smile',.44,t=t)
 elif f<1172:
  if back:soft(c,lambda q:skyline(q,1),5)
  if ac:kid(c,449-(f-1141)*1.1,244,211,'brush' if f<1162 else 'stand','smile' if f<1158 else 'smirk',-.46+.39*ease(f,1141,1167),t=t,brush=u(f,1141,1162))
 elif f<1227:
  if back:giant(c,f)
 elif f<1259:
  if back:bar(c,f)
 elif f<1324:
  if back:
   if f<1317:bokeh(c,True)
   else:soft(c,lambda q:skyline(q,3),5)
  if ac:phone(c,f)
 elif f<1388:
  if back:soft(c,lambda q:skyline(q,3),5)
  q=ease(f,1328,1339)
  if f<1364:
   if back:pole(c,f)
   if ac:kid(c,486,205,156+f%3*.2,'reach','flat' if q<.3 else 'smirk',-.11,t=t,extend=q,target=(385,328),tilt=17*q,light='night',mouth=.59*abs(sin(f*.66)) if 1332<=f<1350 else 0)
  else:
   if back:tr(c,-515,-160,1.64);pole(c,f);c.restore()
   if ac:kid(c,482,265,427+1.38*(f-1364),'stand','angry' if f>=1379 else 'flat',-.11,t=t,tilt=11*(1-ease(f,1364,1380)),light='night',mouth=.58*abs(sin(f*.63)) if 1370<=f<1386 else 0)
 elif f<1410:
  if back:
   bokeh(c);bg(c,'30435b91');poly(c,[(9,0),(129,0),(664,393),(379,470)],'e2f3ff22')
  if ac:sun(c,484,188+8*sin(t*9),133,'hover','laugh' if f<1400 else 'shock',-.16,2,t,light='cool')
 elif f<1465:
  if back:bokeh(c,True)
  if ac:crush(c,f)
 else:
  from ending import swing
  swing(c,f,layer)
