"""Action sequence. Exposure numbers are zero-based, stage units 960x540.
All marks are mathematical paths. Held cels, repeated 2/3 exposures and smears are deliberate.
"""
from math import *
from random import Random
from ink import *
I='211728'; W='f8f3ed'; S='a4a1be'; G='d79b39'; D='695132'; B='ead9cc'; H='ebbc98'; U='996d6b'; C='f3de98'
def tr(c,x=0,y=0,k=1,a=0,v=None):
 c.save(); c.translate(x,y); c.rotate(radians(a)); c.scale(k,v if v!=None else k)
def shape(c,arr,col,edge=I,w=3):
 poly(c,[arr[i:i+2] for i in range(0,len(arr),2)],col,edge,w)
def key(f,*rows):
 if f<=rows[0][0]:return rows[0][1:]
 for l,r in zip(rows,rows[1:]):
  if f<=r[0]:return tuple(a+(b-a)*(f-l[0])/(r[0]-l[0]) for a,b in zip(l[1:],r[1:]))
 return rows[-1][1:]
def sat(a):return max(0,min(1,a))
def capsule(c,x,y,u,v,w,col,edge=I,n=2):
 if edge:line(c,[(x,y),(u,v)],edge,w+n*2)
 line(c,[(x,y),(u,v)],col,w)
def hoop(c,x,y,r,h,angle=0,col='f5f4ff',k=1):
 tr(c,x,y,1,angle)
 for wide,a in [(40,8),(32,10),(22,15),(16,19),(10,23),(6,25),(3,47),(1.4,74)]:
  ell(c,0,0,r,h,None,col+'%02x'%int(a*k),wide*min(1,r/200))
 c.restore()
def streak(c,x,y,x2,y2,w=5,col='fff4d8',op=.5):
 p=lin(x,y,x2,y2,col+'00',col+'%02x'%round(104*op),col+'%02x'%round(255*op))
 line(c,[(x,y),(x2,y2)],p,w)
def rush(c,f,x,y,count=55):
 z=Random(f)
 for i in range(count):
  a=z.uniform(0,tau); dx=cos(a); dy=sin(a); d=z.uniform(140,680); v=z.uniform(40,320)
  streak(c,x+dx*d,y+dy*d,x+dx*(d+v),y+dy*(d+v),z.uniform(.5,2.6),'e4efff',z.random()*.55)
def debris(c,f,x,y,rx,ry,n=70,glass=False):
 z=Random(893)
 for i in range(n):
  a=z.random()*tau; l=z.random()**.56; r=1+z.random()**2*19
  u=x+rx*l*cos(a); v=y+ry*l*sin(a)+f*f*.022+r*sin(f*.14+i)
  tr(c,u,v,r,a*57+f*(i%5-2)*2.2)
  if glass:
   shape(c,[0,-.65,1,-.4,.4,.86,-.68,1,-.73,-.3],'b2c8ef30','15162985',.05)
   line(c,[(-.68,1),(-.73,-.3),(0,-.65)],'fff5dbbf',.13)
  else:
   shape(c,[-.8,-.58,.65,-1,1,-.2,.72,.69,-.49,.8,-.9,.51],z.choice(['484153','3d394b','696579','625563']),I,.071)
   shape(c,[-.8,-.58,.65,-1,.41,.01,-.59,.16],'d0b0974f',None)
   line(c,[(.41,.01),(.72,.69)],I,.05)
  c.restore()
def news(c):
 for x,y,a,b in [(35,31,1,1),(925,31,-1,1),(35,509,1,-1),(925,509,-1,-1)]:
  line(c,[(x+37*a,y),(x,y),(x,y+36*b)],'e6edf5ee',1.7)
 rect(c,56,46,86,31,'0f13269b'); ell(c,74,61,7,7,'e62122');glow(c,74,61,24,'ff2314')
 c.save();c.select_font_face('DejaVu Sans',0,1); c.set_font_size(17);color(c,'ff3539');c.move_to(86,67);c.show_text('LIVE')
 ell(c,799,62,15,15,'273041','f8f4f0',1.5);ell(c,799,67,13,7,'287281');ell(c,800,57,4,2,'fcedde')
 color(c,'ffffff');c.set_font_size(16);c.move_to(821,69);c.show_text('PANORA');c.restore()
def burst(c,x,y,seed,neg=False,h=1):
 z=Random(seed); fg,bg=('36374e','ded0b4') if neg else ('f5e9d0','1b1e2e')
 rect(c,0,0,960,540,bg)
 tr(c,x,y,1,0,h if seed not in (60,545,759) else .34 if seed==60 else .47)
 for i in range(103):
  a=z.random()*tau; co=cos(a); si=sin(a); l=z.uniform(60,613); w=z.random()**6*34+1; m=z.uniform(.28,.68)
  if seed!=313 and i<23:si=-z.uniform(.6,1.1);co=z.uniform(-1,1);w=z.uniform(1,5)
  def q(t,u):return co*l*t-si*u,si*l*t+co*u
  poly(c,[q(.02,0),q(m*.6,-w*.46),q(m,-w*.19),q(1,0),q(m-.1,w*.55),q(m-.15,w*.22),q(.08,w*.17)],fg)
  if i%5==0:
   u,v=q(.53,0);r=z.uniform(5,18)
   poly(c,[(u,v-r),(u+r*.8,v),(u-r*.4,v+r),(u-r,v-r*.2)],fg)
 c.restore()
 if seed==60:
  ell(c,x+29,y-108,62,62,fg,bg,2.6)
  line(c,[(x+22,y-170),(x+15,y-202,x+4,y-189,x+11,y-184)],fg,5)
  shape(c,[x+2,y-56,x+38,y-59,x+61,y-12,x+55,y+82,x+72,y+308,x+22,y+308,x+11,y+123],fg,bg,2.5)
  shape(c,[-8,-20,95,-22,x-152,y-142,x-92,y-116,x-37,y-62,x+4,y+4,x-75,y-23,x-130,y-30,x-207,y-76,x-357,y-85,-10,159],'0a0d18' if not neg else fg,fg,2)
  for w,col in ((22,'ffe6bd19'),(12,'ffe6bd45'),(3,'e1ce9f')):ell(c,x-115,y-149,36,39,None,col,w)
 if seed==313:
  ell(c,x-39,y-7,32,33,fg,bg,2);shape(c,[x-54,y+22,x-30,y+22,x-8,y+54,x-13,y+157,x-43,y+152,x-49,y+84,x-61,y+31],fg,bg,2)
 if seed in (60,545,759):
  for i in range(17):
   u,v=x+z.uniform(-282,257),y-z.uniform(24,202);r=z.uniform(3,11)
   poly(c,[(u-r,v),(u,v+r),(u+r,v-2),(u+r*.36,v-r)],fg)
  for d in (-1,1):
   line(c,[(x,y),(x+d*126,y-16),(x+d*140,y-37),(x+d*262,y-86),(x+d*276,y-86),(x+d*249,y-78),(x+d*285,y-59)],fg,2)
  if seed==545:
   for i in range(14):
    a=i*3.7;line(c,[(x,y),(x+cos(a)*32,y+sin(a)*18),(x+cos(a+.2)*49,y+sin(a+.2)*24)],'141424',4)
 if seed==759:
  tr(c,x-4,y,.63,-21)
  dark='303348' if neg else '090e19';edge='ebdbbd' if not neg else dark
  for i in (-1,1,0):
   tr(c,i*66,-362+abs(i)*61,.89 if i else 1,10*i)
   for j in (-1,1):
    capsule(c,23*j,126,35*j,345,33,dark,edge,2)
    capsule(c,36*j,48,j*63,168,23,dark,edge,2)
   poly(c,[(-22,6),(-49,33),(-31,160),(37,160),(52,27),(19,9)],dark,edge,2)
   ell(c,0,-12,30,39,dark,edge,2)
   c.restore()
  c.restore()
 if seed in (313,60):
  poly(c,[(x+cos(i*pi/8)*(12 if i%2 else 39),y+sin(i*pi/8)*(12 if i%2 else 39)) for i in range(16)],fg,bg,6)
def approach(c,f):
 if f<12:
  x,y,s,a=key(f,(0,270,392,1,0),(5,290,353,.94,14),(8,335,294,.92,30),(9,342,270,.92,46),(10,378,196,1,76),(11,416,234,1.21,154))
  tr(c,x,y,s,a)
  poly(c,[(-6,9),(66,27,159,-20,180,69),(64,146),(17,120)],D,I,4)
  ell(c,4,8,33,23,'d4af76',I,3)
  poly(c,[(11,28),(15,-23,58,-77,124,-58),(157,24),(97,60),(22,91)],lin(30,-29,73,68,'f8dc9a',W,S),I,3)
  line(c,[(25,15),(49,-3,39,-37,80,-54)],G,4)
  capsule(c,42,66,93,81,50,W,I,4);ell(c,91,81,11,21,G,I,3)
  capsule(c,102,83,132,78,16,H)
  for i in range(4): capsule(c,126,74+i*4,157+i*5,55+i*5,5,H,I,1.2)
  for j in (0,1):
   tr(c,j*26,j*65,1,j*4)
   poly(c,[(106,-24),(124,-85,161,-96,218,-73),(285,-56),(318,-97),(369,-79),(382,-45),(313,26,306,15,199,5),(148,1,122,-2,106,-24)],lin(198,-63,193,4,W,'e3e0dd',S),I,3.4)
   line(c,[(107,-30),(133,-7,144,7,172,8)],D,9)
   poly(c,[(283,-53),(287,-33,306,-18,328,-19),(332,-26),(300,-29,298,-39,292,-66)],D)
   shape(c,[290,-110,300,-118,364,-136,395,-107,391,-82,368,-79,357,-88,298,-81,284,-87],'e0dbed',I,3)
   shape(c,[285,-96,344,-108,353,-123,359,-96,384,-84,364,-86,350,-92,297,-83],S,None)
   c.restore()
  glow(c,22,14,123,'ffde75',.76);hoop(c,4,-5,65,6,48,'ffdc76',2)
  c.restore()
 else:
  x,y,s=key(f,(12,496,209,.45),(14,494,240,.64),(17,604,324,.93),(23,610,328,1),(30,580,324,.94),(36,533,257,.68),(40,500,235,.59),(47,472,241,.58),(48,253,87,.55))
  tr(c,x,y,s)
  m=22*sin(f*.36)
  poly(c,[(-227,-215),(-206,-8,-329,73,-230+m,217),(-197+m,280),(-119+m,249),(-93+m,300),(-54+m,318),(-79,154,-46,-3,-61,-161)],lin(-280,50,-60,61,'945322','d5993c','462d1a','312015'),I,7)
  line(c,[(-221,-107),(-196,17,-262,60,-213+m,216)],G,4)
  glow(c,25,-140,139,'ffdd79',.55);hoop(c,7,-101,93,41,-35,'ffdb70',1.8)
  poly(c,[(-740,-596),(-374,-441),(-235,-568),(-161,-313),(-57,-231,4,-245,31,-137),(38,-76,-18,-21,-85,11),(-209,0,-291,-10,-357,-96),(-401,-157,-414,-239,-427,-292),(-575,-332,-652,-427,-740,-596)],lin(-329,-34,-25,-304,S,'b9b4c8',W,W,'fff3d8'),I,6)
  poly(c,[(-424,-292),(-276,-102,-262,-10,-107,-4),(-220,4,-314,-30,-356,-96)],S)
  line(c,[(-381,-365),(-286,-193,-259,-98,-222,-55)],G,9)
  line(c,[(-171,-325),(-124,-242,-48,-212,-7,-160)],G,8)
  for i in range(8):
   a=i*pi/4;line(c,[(-273,-66),(-273+cos(a)*38,-66+sin(a+.42)*27)],D,5.7)
  ell(c,-273,-66,10,8,G,D,3)
  poly(c,[(-480,-361),(-429,-303,-338,-331,-240,-391),(-176,-319),(-255,-307,-379,-259,-435,-298)],lin(-401,-306,-203,-338,D,G,'ffdb77'),I,5)
  if f<16:
   for j in (0,1):
    tr(c,-293+j*170,-327,1,-32-9*j)
    poly(c,[(-72,31),(-87,-76,-96,-288,-102,-503),(98,-498),(56,-229,71,-121,63,13),(-21,51)],lin(-81,0,32,0,S,W),I,7)
    line(c,[(-89,-258),(-34,-215,7,-198,80,-235)],G,12);c.restore()
  def arm():
   poly(c,[(-97,-131),(-15,-192,65,-151,126,-65),(182,8,248,83,197,173),(189,178,184,254,167,282),(72,260),(91,191,65,157,90,92),(-11,51,-89,-51,-97,-131)],lin(44,76,155,-62,S,W,W,'ffefd8'),I,6)
   poly(c,[(90,92),(55,78,14,60,-57,-33),(33,47,96,30,143,133),(111,160,165,230,118,263),(75,259),(96,171,62,154,90,92)],S)
   line(c,[(96,110),(134,150,194,149,208,126)],'514452',1.6)
   poly(c,[(78,251),(100,277,149,284,171,264),(163,303),(93,306),(72,292)],G,I,6)
   shape(c,[89,301,158,304,166,346,107,362,66,356,57,337],H,I,7)
   for j in range(4):capsule(c,89+j*20,331,75+j*21,350,17,H,I,2)
  if f<24 or 36<=f<42 or f==48:arm()
  tr(c,-4,3,1,5*sin(f*.45))
  poly(c,[(-112,-48),(-54,1,-86,74,-33,75),(10,81),(30,58),(50,52),(81,46,91,-46,54,-66),(19,-87,-51,-62,-69,-34)],lin(-47,0,46,11,'654551',H,'ffe3bd'),I,5)
  poly(c,[(-62,-39),(-15,-108,71,-111,86,-31),(92,19,78,49,57,57),(61,48),(51,46),(56,36),(39,21,44,9,16,-11),(-13,-45,-21,-43,-62,-39)],lin(-20,-46,70,14,'514743','eee5c1','b9ad96'),I,4)
  ell(c,33,-23,13,8,H,I,3);line(c,[(47,16),(42,29),(28,31)],I,4)
  shape(c,[-10,26,13,36,2,75,-11,77,-16,64],H,'623c40',3)
  ell(c,-37,50,12,11,'e8b292')
  line(c,[(-57,59),(-41,67),(-24,63)],I,4);c.restore()
  if not(f<24 or 36<=f<42 or f==48):arm()
  c.restore()
 if f==2:rect(c,0,0,960,540,'c9ddff42')
def punch(c,f):
 x=19*(70-f)
 tr(c,x*.54)
 poly(c,[(499,-51),(501,13),(405,37,344,232,393,420),(370,471,364,520,367,601),(844,620),(569,-103)],'f8e6cf',I,5)
 shape(c,[384,288,399,312,402,422,390,429,376,500,393,427],S,None)
 shape(c,[604,490,676,399,605,22,843,338,763,444],S,None)
 poly(c,[(562,-43),(535,142,613,24,709,592),(839,562),(877,452,743,120,786,-56)],'f8e6cf',I,5)
 shape(c,[741,-10,800,-37,784,70,786,91,740,43],S,None)
 shape(c,[557,41,614,62,635,174,620,147],S,None)
 poly(c,[(-260,50),(77,104,39,185,172,167),(142,303),(8,346,-94,336,-242,314)],lin(0,97,-7,330,'ffecca','fff0cc','8685a4'),I,5)
 poly(c,[(125,187),(348,180),(359,339),(358,371,318,384,297,362),(238,351,213,346,141,300)],H,I,4)
 shape(c,[162,299,200,206,230,295,260,329,348,352,318,367,269,356,226,347],U,None)
 poly(c,[(98,155),(225,156,204,345,67,312),(134,257,118,181,98,155)],lin(100,186,168,255,'ffce68',G,D),I,4)
 for j in reversed(range(4)):
  u=263+j*4;v=178+j*40
  poly(c,[(u,v+12),(u+17,v-12,u+61,v-19,u+78,v-2),(u+158,v+87,u-1,v+66,u,v+39)],lin(u,v,u+10,v+60,'ffe0b8',H,U),I,4)
  ell(c,u+7,v+16,4,6,'efceba','825962')
 ell(c,319,335,23,41,lin(301,307,331,352,H,'f4d7bd',U),I,3);ell(c,328,330,8,16,'c18e87','825962')
 for j in range(4):
  u=349+j*17;v=203 if j%2 else 357;capsule(c,u,v,u+5*(j-2),v+(1 if j%2==0 else -1)*46,4,'e5dbb9','625360',1)
 if f<66:glow(c,365,272,115,'fff9dc',.82)
 hoop(c,372,271,(f-61)*8,86+19*(f-61),0,'f1f1ff',1.45)
 c.restore()
def grip(c,f):
 from kid import kid
 release=f>=495; m=sat((f-505)/5) if release else 0; q=1-sat((f-197)/5) if not release else 0
 if release:
  u,v,a=key(f,(495,476,-254,0),(499,476,-254,0),(505,481,-221,1),(507,515,-187,-4),(508,561,-104,-9),(509,792,-83,-43),(510,1110,201,-83))
  kid(c,u,v,680,pose='grip',turn=0,angle=a,light='cool')
  if f>501:rush(c,f,481,302,31)
  tr(c,5*m,28*m,1.07,7*m)
 else:
  kid(c,470,48,480,pose='grip',turn=1,light='warm')
  tr(c,-52*q,-4+sin(f)*3,1)
 base='e8be9f' if release else 'edb679';sh='966960' if release else '85636b'
 if release:
  poly(c,[(-81,-242),(74,-156),(314,123,318,172,345,166),(250,327),(100,267,1,214,-142,108)],lin(97,206,200,44,'9493b9','edeafa','eeeef4'),I,5)
  for i in range(3): line(c,[(-65+i*57,-42+i*83),(108+i*52,127+i*60)],'49405897',3.2)
  poly(c,[(179,254),(180,224,239,148,309,148),(287,189,275,288,220,314),(187,309,178,286,179,254)],lin(241,157,203,304,'fff7be','efc148',D),I,4)
 else:
  poly(c,[(-160,217),(95,213,13,201,217,240),(211,380),(46,479,-86,427,-155,444)],lin(31,238,41,441,'fff2d2','f5d9ad','878baa'),I,5)
  line(c,[(-80,330),(208,301)],G,3)
  poly(c,[(163,232),(182,211,277,215,290,259),(276,390),(249,412,197,408,172,405),(138,367,145,250,163,232)],lin(243,245,172,354,D,'eaa739',D),I,4)
 x=409 if release else 346;y=185 if release else 234
 if m>.03:
  capsule(c,354,223,458,157-m*43,61,base,I,3)
  capsule(c,458,157-m*43,455+m*79,156-m*114,58,base,I,3)
  if m>.3:ell(c,446+m*80,173-m*133,14,9,'fcdccd',sh,1.4)
 poly(c,[(257,232) if not release else (291,152),(338,150 if release else 222),(408,128) if release else (389,265),(489,305),(492,402),(386,394,352,385,312,386),(260,354,248,385,237,326) if release else (267,385,245,361,257,232)],base if release else sh,I,4)
 if release: shape(c,[239,309,288,337,358,354,406,383,291,349,258,332],sh,None)
 for i in (3,2,1,0):
  fy=y+i*(56 if release else 48)
  tx=x+(218 if release else 226)-(42 if i==3 else 0)+m*(51-i*11)
  ty=fy+(11 if release else 19)+m*(i*47+2)+q*(i*25-30)
  r=(40 if release else 32)-i*3
  poly(c,[(x,fy+2),(x+31,fy-20,x+53,fy-5,x+77,fy-1),(tx-78,ty-r+6,tx-49,ty-r+1,tx-22,ty-r),(tx+25,ty-r+4,tx+20,ty+r+9,tx-26,ty+r),(tx-55,ty+r+6,tx-61,ty+r-3,tx-83,ty+r),(x+80,fy+r*1.7,x+41,fy+r*1.75,x+14,fy+r*1.25),(x-19,fy+r*.73,x-1,fy+12,x,fy+2)],base,I,3.6)
  poly(c,[(x,fy+5),(x+6,fy+r*.8,x+40,fy+r*1.3,x+58,fy+r*1.2),(tx-86,ty+r-13),(tx-60,ty+r+3,tx-38,ty+r-8,tx-11,ty+r-2),(tx-96,ty+r-2),(x+67,fy+r*1.6,x+32,fy+r*1.7,x+7,fy+r*1.11),(x-13,fy+r*.6,x-5,fy+9,x,fy+5)],sh)
  if not release or m>.2 or i==3:
   tr(c,tx-8-32*m,ty,.77,m*40)
   poly(c,[(-16,-16),(12,-24,19,-11,11,15),(-14,16),(-17,4,-17,-3,-16,-16)],'ffe1d183','775055',1.3);c.restore()
  line(c,[(284,289),(x-17,fy+6)],'ffffe939' if not release else '9358465f',1.05)
 c.restore()
 if 206<=f<=211:
  for i in range(8):
   x=356+i*21;y=227+6*sin(i)
   capsule(c,x,y,x+4*(i-4),y-17-8*cos(i*3+f*1.5),2.6,'f9e6c6',I,.6)
 if m:hoop(c,465,391,316*m,277*m,-20,'fff8d9',.19)
def helicopter(c,f):
 m=sat((f-79)/7)
 tr(c,25*sin(f*.5),4*sin(f))
 shape(c,[-110,-120,398,-25,599,42,638,111,712,156,944,219,952,250,685,294,492,463,-68,610],'514562',I)
 shape(c,[799,278,797,142,822,148,848,285],S,I)
 shape(c,[80,-28,568,98,619,160,626,410,563,463,61,558],'10132b',I)
 shape(c,[97,171,398,205,534,185,557,344,103,458],'06091d','2b263d')
 line(c,[(424,80),(414,216),(328,210),(334,35)],'262444',13)
 shape(c,[6,-58,585,78,604,114,64,24],'141329',I)
 shape(c,[-63,-36,69,-6,88,120,101,314,66,585,-61,577],'675d77',I)
 c.save();c.select_font_face('DejaVu Sans',0,1);c.set_font_size(21);c.move_to(742,231);color(c,'28233d');c.show_text('LIVE');c.restore()
 tr(c,345+20*m,503-40*m)
 for j in (-1,1):
  capsule(c,j*21,-59,j*36,50,37,'51473c',I,5)
  capsule(c,j*36,50,j*55-29,58,34,'2b2528',I,4)
 poly(c,[(-63,-58),(-38,-169,-88,-188,-45,-213),(27,-205),(74,-158,18,-101,39,-71)],lin(-60,-121,19,-132,'243044','515966'),I,4)
 ell(c,-4,-51,63,32,'4e4334',I,4)
 ell(c,-2,-218,32,36,'9e6748',I,3)
 shape(c,[-37,-224,-29,-248,-10,-262,14,-257,30,-236,-19,-241,-17,-216],'17121c',I)
 tr(c,8,-192-65*m,1,-26*m)
 rect(c,-74,-20,109,42,'1a1822',I,3);ell(c,37,1,14,30,'202738',I,3)
 rect(c,-21,-34,27,17,I);ell(c,0,-7,6,6,'ff4617');glow(c,0,-7,30,'ff291c',.9)
 c.restore()
 for j in (-1,1):
  u=j*(55+19*m);v=-136-m*38
  capsule(c,j*40,-169,u,v,31,'4e5869',I,4)
  capsule(c,u,v,14+j*25,-184-m*71,28,'525b69',I,4)
  for k in range(4):capsule(c,11+j*24+k*5,-185-m*71,15+j*24+k*5,-198-m*71,5,'cf8b69',I,.9)
 c.restore();c.restore()
def cloudring(c,f,x,y,rx,ry,scale,side=0):
 z=Random(36)
 for i in range(80):
  a=i/80*tau if side==0 else i/80*pi-pi*.51
  v=z.uniform(.88,1.07)
  tr(c,x+rx*v*cos(a),y+ry*v*sin(a),scale,-13)
  r=z.uniform(10,47)*(1+.08*sin(i+f*.35))
  ell(c,1,2,r*1.15,r*.55,'37334c99')
  poly(c,[(-r,0),(-r*.4,-r*.67,r*.01,-r*.76,r*.17,-r*.4),(r*.39,-r*.65,r*.95,-r*.14,r,.23*r),(r*.3,.57*r,-r*.49,.27*r,-r,0)],'736e86')
  poly(c,[(-r*.9,-r*.05),(-r*.37,-r*.8,r*.01,-r*.75,.19*r,-r*.44),(.43*r,-.67*r,.83*r,-r*.27,r*.86,0),(.35*r,-r*.32,.21*r,.25*r,-r*.9,-r*.05)],'eee9f6db')
  c.restore()
def trail(c,f,x,y,X,Y,k=1):
 u=(X-x);v=(Y-y)
 for j in (-1,1):
  a=x-j*v*.1;b=y+j*u*.1
  p=lin(x,y,X,Y,'f3edffdd','d7e2ff72','ffefd000')
  line(c,[(x,y),(a,b,x+.43*u-j*v*.16,y+.43*v+j*u*.16,X,Y)],p,8*k); line(c,[(x,y),(a,b,x+.43*u-j*v*.16,y+.43*v+j*u*.16,X,Y)],p,1)
 for width,alpha in [(55,49),(34,101),(10,218),(3,231)]:
  p=lin(x,y,X,Y,'ffd985%02x'%alpha,'ffdc8b%02x'%int(alpha*.65),'ffd16300')
  line(c,[(x,y),(x+.36*u,y+.25*v,x+.47*u,y+.87*v,X,Y)],p,width*k)
 glow(c,x,y,96*k,'ffcb74',.65)
def lens(c,f):
 from sun import sun
 rect(c,0,0,960,540,'10101c');shape(c,[0,0,97,0,61,610,-55,610],'0b0b19',None)
 shape(c,[158,21,752,45,673,554,141,490],'201d2d',I)
 ell(c,251,122,22,22,'171521',I,4);ell(c,251,122,7,7,'fb3520');glow(c,251,122,44,'ff3c32',.68)
 tr(c,503,282)
 for j in range(6):ell(c,0,0,232-j*4,232-j*4,'141321','37374f' if j%2 else '09091b',3)
 for j in range(96):
  c.rotate(tau/96);line(c,[(0,214),(0,220)],'606282',1)
 ell(c,0,0,200,200,rad(-60,-43,222,'293774','141e49','0d1030'),'827c92',3)
 for j in range(4):glow(c,83*cos(j*1.7+1)*1.8,83*sin(j*1.7+1)*1.85,38,'ffdf8b' if j!=1 else 'bfd8fe',.37)
 sun(c,5,-22,14,'wave','laugh',-.24,t=f/30,wave=1)
 poly(c,[(-165,-128),(-47,-174),(-103,-117),(151,78),(145,89)],'fffcec1a')
 line(c,[(-151,-36),(-121,-121,-72,-146,-22,-150)],'d0ddff61',8)
 line(c,[(128,28),(119,76,128,85,83,112)],'d0ddff61',3)
 r=key(f,(472,202),(475,49),(476,35),(479,202))[0]
 for i in range(8):
  c.rotate(pi/4)
  shape(c,[r,-.42*r,r,.42*r,0,200,153,127,199,36,197,-35,160,-122],'090910',I,1) if r<170 else None
 c.restore()
from sun import sun
from kid import kid
def pair(c,f,x,y,h,u,v,k,a=0,b=0,p='grab',m='flat',turn=1,g='smile',**kw):
 kid(c,x,y,h,'hang' if f>247 else 'stand',m,-turn*.88,a,t=f/30)
 sun(c,u,v,k,p,g,turn,b,f/30,target=(x-h*.035*turn-h*.55*sin(radians(a)),y+h*.55*cos(radians(a))),**kw)
def action(c,f,layer):
 t=f/30
 if layer=='front':
  if 89<=f<113 or 526<=f<581:news(c)
  if f<13 or 49<=f<60 or 250<=f<290 or 413<=f<420 or 511<=f<526:rush(c,f,463,235,24)
  if 355<=f<429:debris(c,(f-355)%18,635,229,360,390,63,True)
  if 429<=f<468:
   debris(c,f-429,560,25,512,400,64,True)
   for j in range(22):
    v=(j*133+f*13)%719-80
    streak(c,233+(j*87)%776,v-41,207+(j*87)%776,v,1.9,'faf4ff',.45)
  if 486<=f<495:debris(c,f-486,365,225,296,331,19,True)
  if 71<=f<79:debris(c,f-71,519,315,214,165,39)
  if 113<=f<150:
   glow(c,384,267,113,'ffe7cd',.22)
  if 231<=f<250:
   for i in range(10):ell(c,312-i*25-(f-231)*6,391-i*6,22+i*6,12+i*3,'e7eafa21')
   if f in (232,233,234,235):line(c,[(194,-5),(169,29),(179,54),(169,55),(224,132)],'eeeaff',3)
  if f>=526:late(c,f,layer)
  return
 if layer=='back':
  if 71<=f<79:cloudring(c,f,516,344,165+(f-70)*42,83+(f-70)*15,1.5,1)
  if 89<=f<113:cloudring(c,f,542,300,338+2*(f-89),161+(f-89),1,1)
  if 250<=f<269:
   x,y=key(f,(250,462,443),(253,442,282),(260,486,143),(268,601,83))
   trail(c,f,x,y,1111,870,1.4)
  if 269<=f<286:trail(c,f,371+5*(f-269),215,-270,340,max(.1,(284-f)/8))
  if 355<=f<429:
   x,y=key(f,(355,445,335),(382,365,336),(383,397,271),(396,463,110),(413,350,210))
   trail(c,f,x,y,x+112,-340,1.5 if f<383 else 3.2)
   debris(c,(f-355)%14,521,192,129,351,115,True)
   for j in range(12):ell(c,439+46*cos(j+f*.11),y-j*27,57+j*3,29+j,'aaa7bf30')
  if f>=526:late(c,f,layer)
  return
 if f<49:approach(c,f)
 elif f<60:
  z=sat((f-49)/6); x=876-390*z;y=147+68*z
  kid(c,x,y,11+21*z,'stand','flat',-.95,t=t)
  if f>=57:
   glow(c,x-30,y+31,165,'ffbd43',.69);trail(c,f,x-40,y,-251,-190,1.65)
   sun(c,x-44,y-33,20,'dive','grim',1,125,t,target=(x,y+32))
 elif f<63:burst(c,466,316,60,f==62)
 elif f<71:punch(c,f)
 elif f<79:
  q=f-74;pair(c,f,521+q*6,261,55,436+q*6,258,26,b=23,p='carry',g='grim')
 elif f<89:helicopter(c,f)
 elif f<113:
  pair(c,f,539+4*sin(t*11),247,38,464,231+4*sin(t*9),22,b=8,p='carry')
 elif f<155:
  z=sat((f-144)/10)
  x=536-123*sat((f-113)/28);y=331+z*z*812
  ell(c,x+121,y,253,39,'12102693')
  kid(c,x,y,445-68*z,'feet','flat',-1,t=t)
 elif f<179:
  x,y,h,u,v,k=key(f,(155,474,-137,399,91,-218,183),(160,447,204,404,88,28,185),(178,499,212,382,106,51,172))
  pair(c,f,x,y,h,u,v,k,m='smile',turn=1 if f<162 else .96)
 elif f<197:
  q=f-179;pair(c,f,567+q*1.2,246-1.6*q,80+q*.64,450-q*.75,201-q*1.44,45+q*.51,m='smile',turn=.97,stretch=.91,width=1.11)
 elif f<212:grip(c,f)
 elif f<231:
  q=f-212;pair(c,f,603+q*2,269,138+q*2,394-q*2,192+q*.4,81+q*.7,m='smile',turn=.81,tilt=-13+q*.54)
 elif f<250:
  q=f-231;z=1+.02*q;pair(c,f,486+q,284-q*.9,76*z,411-q*1.25,224-q*1.8,45*z,turn=.87)
 elif f<269:
  x,y,h=key(f,(250,510,313,66),(254,476,172,39),(262,528,82,21),(268,632,51,26))
  pair(c,f,x,y,h,x-28,y+42,h*.49,b=20,p='carry')
 elif f<309:
  x,y,h,a,u,v,k,b=key(f,(269,528,173,118,23,384,128,61,26),(276,530,201,116,20,421,123,56,14),(286,524,227,102,8,459,93,54,1),(299,357,229,62,0,311,162,37,-1),(304,343,233,41,2,319,184,28,-6),(308,301,257,26,6,282,223,19,0))
  kid(c,x,y,h,'hang','flat',-.13,a,t,light='cool')
  xx=x-h*.54*sin(radians(a)); yy=y+h*.54*cos(radians(a))
  capsule(c,u+.35*k,v+1.22*k,xx,yy,.51*k,W,I,1.5)
  ell(c,xx-7,yy,.36*k,.21*k,H,I,1.1)
  sun(c,u+.38*k,v,k,'back','grim',0,b,t)
  if 291<=f<=306:
   hoop(c,x,y,15+(f-290)*44,12+(f-290)*25,19,'eee8ff',1.14)
   hoop(c,x-51,y+45,21+(f-290)*39,21+(f-290)*19,43,'eee8ff',.48)
   if f<298:trail(c,f,x,y-47,-174,341,.87)
 elif f<313:pass
 elif f<316:burst(c,434,178+(f==315)*84,313,f==315)
 elif f<355:
  r=f-316 if f<324 else f-324 if f<338 else f-338; x=473 if f<324 else 301 if f<338 else 420;y=22+64*r
  if r<=10:
   for j in range(12):
    a=j*2.4;line(c,[(x,222),(x+71*cos(a),197+73*sin(a)),(x+107*cos(a+.19),221+121*sin(a+.19)),(x+148*cos(a),226+183*sin(a))],'fff5c7',1.5)
   pair(c,f,x,y,35,x+25,y-23,17,b=-18,p='carry',turn=-1)
   debris(c,r,x,252,129,256,71,True);glow(c,x,242,218,'fff4b7',.48)
 elif f<429:
  x,y,h,u,v,k=key(f,(355,435,336,47,483,302,26),(382,390,279,61,436,261,36),(383,365,176,131,477,104,71),(395,423,198,176,613,93,93),(396,429,68,57,490,72,29),(412,330,75,48,381,51,24),(413,423,183,209,649,153,137),(428,397,179,231,672,171,137))
  pair(c,f,x,y,h,u,v,k,a=-8,b=-8 if f<413 else 0,p='carry',turn=-.93 if f<413 else -.94,m='closed' if f>=421 else 'flat',g='smile' if f>=413 else 'grim')
 elif f<468:
  q=(f-429)/39
  kid(c,417-59*q,366+101*q,149,'hang','flat',.77,t=t)
  sun(c,526-94*q,96+96*q,76+18*q,'wave','laugh' if f>443 else 'smile',-max(.1,.91-q),-6,t,wave=sat((f-436)/8),wink=.87 if f>=443 else 0)
 elif f<486:lens(c,f)
 elif f<495:pair(c,f,569+3*(f-486),115-3*(f-486),84,461,116,42,p='carry',turn=.85)
 elif f<511:grip(c,f)
 elif f<526:
  x,y,h,a=key(f,(511,405,202,63,-47),(518,341,165,119,-40),(525,296,121,178,-38))
  kid(c,x,y,h,'hang','closed' if f>515 else 'flat',-.15,a,t,light='cool')
 else:late(c,f,layer)
def rubble(c,f,x,y,s=1,glowing=False,inside=False):
 r=Random(580);tr(c,x,y,s)
 ell(c,0,0,242,186,'56424b' if glowing else '282235')
 for i in range(35):
  a=i*tau/35;q=204+r.random()*73;L=95+r.random()*110
  line(c,[(q*cos(a),q*.77*sin(a)),((q+L*.4)*cos(a+.045),(q+L*.4)*.77*sin(a+.045)),((q+L)*cos(a),(q+L)*.77*sin(a))],'2c2138',2)
 for i in range(139):
  a=i*2.4;L=22+217*(i/138)**.5;rr=r.uniform(10,41)
  X=L*cos(a);Y=L*.75*sin(a); pts=[(X+rr*cos(j*1.2+i)*r.uniform(.6,1.32),Y+rr*.83*sin(j*1.2+i)*r.uniform(.6,1.26)) for j in range(5)]
  poly(c,[(u,v+12) for u,v in pts],r.choice(['46313a','20162b','271834']),I,1)
  poly(c,pts,r.choice(['524054','68606b','474252','645868','6a5862','45364a']),'ffdf86' if glowing else '261d32',1.85 if glowing else 1)
  line(c,pts[:3],'f9c89673',1.4)
 if glowing:glow(c,0,0,315,'ffac43',.38)
 c.restore()
def statue(c,x,y,k,a,mono=False):
 tr(c,x,y,k,a)
 for i in (-1,1,0):
  tr(c,i*71,25*abs(i),.86 if i else 1,8*i)
  def metal(u,v,X,Y,w):
   capsule(c,u,v,X,Y,w,'804728','301728',3);line(c,[(u-w*.19,v),(X-w*.19,Y)],'d08c44',w*.37)
  for j in [-1,1]:
   metal(j*18,132,j*29,271,31);metal(j*29,271,j*39,354,24)
   metal(j*42,36,j*58,112,21);metal(j*58,112,j*67,161,17)
  poly(c,[(-16,9),(-53,30),(-40,85),(-32,160),(38,160),(39,80),(55,31),(19,11)],lin(-41,0,40,0,'774022','d29249','925323','422332'),I,3)
  ell(c,0,-10,30,39,lin(-26,0,28,0,'75421e','dda048','734222'),I,2)
  for j in [-1,1]:
   poly(c,[(j*26,-23),(j*5,-14),(j*10,-8),(j*17,-10),(j*22,-4),(j*21,-11),(j*27,-15)],'4d241c')
   line(c,[(j*19,-9),(j*10,-6)],'d49356',1.6)
   line(c,[(j*22,-3),(j*15,12),(j*6,20)],'6f3019',2)
   line(c,[(j*6,35),(j*36,48),(j*32,73),(j*8,76)],'70402a',3)
   line(c,[(j*20,6),(j*24,20),(j*31,8)],'462329',2)
  poly(c,[(-3,-12),(-7,1),(6,2),(3,-10)],'723318')
  poly(c,[(-31,-16),(-37,-26),(-23,-49),(10,-54),(32,-39),(32,-17),(16,-35),(-8,-28),(-18,-31)],'633019',I,2)
  line(c,[(-12,7),(11,7)],'492229',4);line(c,[(-17,23),(17,23)],'75411e',7)
  c.restore()
 rect(c,-132,347,260,38,'734220',I,3);rect(c,-131,347,260,7,'c48141')
 c.restore()
def smoke(c,f,x,y,s):
 r=Random(28)
 for i in range(48):
  a=r.uniform(-3.6,.22);q=r.uniform(.08,1);b=r.uniform(52,96)*s
  X=x+s*(cos(a)*189*q+17*sin(i+f*.075));Y=y+s*(sin(a)*135*q-15*sin(i*.68+f*.061))
  ell(c,X,Y,b,b*.91,lin(X,Y-b,X,Y+b,'4d455f53','84687865','c6866f5e'))
  ell(c,X+.16*b,Y+.09*b,b*.79,b*.77,rad(X+.28*b,Y+.28*b,b,'ffda997b','cc94744a','64537017'))
  if i%3==1:line(c,[(X-.8*b,Y-.34*b),(X-.58*b,Y-b,X+.01*b,Y-b,X+.5*b,Y-.58*b)],'3b345138',b*.08)
def late(c,f,layer):
 t=f/30;bg=layer=='back';fg=layer=='front';ac=layer=='actors'
 if f<545:
  if ac:
   m=sat((f-526)/19);streak(c,361+99*m,-160,453+31*m,138+m*137,3,'ffe3a2',.88)
   ell(c,452+m*31,137+m*137,3.2,4,'efe2cb')
   hoop(c,483,267,400-313*m,317-245*m,0,'c9daff',.39)
 elif f<548:
  if ac:burst(c,477,280,545,f==547)
 elif f<581:
  q=f-547;z=min(1,.31+q*.1)
  if bg:rubble(c,f,483,261,.84*z)
  if ac:
   cloudring(c,f,483,261,225*z,157*z,.59)
   debris(c,q,483,210-q*1.8,176+q*4,138+q*2,93)
   glow(c,481,271,200*z,'ffb870',.47)
   hoop(c,483,261,q*13,q*10,-21,'fff4d5',.7)
 elif f<600:
  if bg:
   tr(c,480,308,1+(f-581)*.031);rubble(c,f,0,54,3.1)
   poly(c,[(-315,32),(-164,-40),(68,-53),(278,31),(199,94),(-204,66)],lin(0,-69,0,100,'262135','5d5263'),I,3);c.restore()
  if ac:
   h=70+(f-581)*2.6
   tr(c,495,293,.01*h)
   ell(c,-40,40,168,20,'1d1028a9')
   capsule(c,-146,40,-53,23,31,'ead8b5',I,2)
   ell(c,-52,18,58,25,'f8e0bc',I,3)
   for i in [-1,1]:capsule(c,-32,16,91*i,35,19,'f8e0bc',I,2.6)
   kid(c,0,0,100,'hang','closed',.19,112,t,light='warm',stretch=.001)
   c.restore()
 elif f<627:
  if ac:
   q=f-600;sun(c,498-q*1.6,153-2*q,132+1.2*q,'hover','laugh' if q<8 else 'grim',-.16,9-q*.28,t,tilt=5-q*.31,light='base')
  if fg:debris(c,f-600,511,250,508,384,10,True)
 elif f<670:
  q=f-627
  if ac:
   x,y,h,b=key(f,(627,478,167,41,19),(637,495,190,47,7),(655,487,204,53,-12),(665,492,201,56,-5),(669,541,227,57,20))
   sun(c,x,y,h,'strike' if f<664 else 'carry','angry',.88,b,t,target=(603,326),cape=-.51)
  if fg and 638<f<666:
   v=sat((f-638)/12);z=sat((f-657)/7);x=454-33*z;y=126+79*z
   for w,col in [(27,'ffca5740'),(14,'ffe7958e'),(5,'fffcdc')]:
    line(c,[(x,y),(x+v*83,y-(1-z)*106*v-16)],col,w)
  if fg and f>=657:
   m=sat((f-657)/10);glow(c,427,100+m*152,300*m+1,'fffef4',m)
   if 667<=f<=668:
    for w,col in [(176,'f2edff34'),(104,'fff4fe7a'),(51,'fffefc')]:line(c,[(411,252),(1102,558+(668-f)*69)],col,w)
 elif f<679:
  if bg:rubble(c,f,506,279,1.05,f>=673)
  if ac:sun(c,105-(f-670)*6,201,76,'back','flat',0,-17,t)
  if fg and f>=673:
   glow(c,503,260,274,'fffce1',max(.35,1-(f-673)*.14));debris(c,f-670,496,271,160,119,81)
   for j in range(25):
    a=j*2.4;L=115+50*sin(4*j);streak(c,491+L*cos(a),271+L*sin(a),502,261,6,'fffced',.89)
 elif f<699:
  if bg:
   rect(c,0,0,960,540,lin(0,0,0,355,'121734','363a6e','6e6091','ffd28f'))
   rect(c,0,353,960,209,lin(0,352,0,552,'333659','090d21'));glow(c,461,353,334,'fff4c0',.14)
   for i in range(50):line(c,[(i*19,362+i%7*9),(i*19+42,362+i%7*9)],'8ca6cf22',1)
  if ac:
   q=max(0,f-684);l=q*q*.51
   for j in [-1,1]:
    tr(c,438+j*q*.6,355+l*.64,1,-min(28,l*.36)*j)
    c.scale(j,1)
    shape(c,[0,0,0,-50,70,-67,129,-71,165,-55,337,-85,324,-6,298,0],'222344','16182d',2)
    rect(c,25,-115,112,64,'21233f');rect(c,67,-162,39,73,'252640')
    if j==1:line(c,[(88,-118),(89,-215)],'101227',6);line(c,[(55,-181),(111,-181)],'141728',6)
    c.restore()
   if f<=686:
    for w in (31,14,6):line(c,[(438,0),(438,455)],'f7eaff54' if w>10 else 'fffefd',w)
   else:
    smoke(c,f,460,343,.33)
    for j in range(7):ell(c,474+sin(j*2)*24,311-q*9-j*17,12+2*j,20+2*j,'414262ce','1a1a32',2)
 elif f<711:
  if bg:tr(c,0,180,1,0,.49);rubble(c,f,638,318,1.37,True);c.restore()
  if ac:statue(c,301,95,.45,-2);smoke(c,f,639,331,.55+.021*(f-699))
 elif f<729:
  m=sat((f-711)/17)
  if ac:
   statue(c,518,127-242*m,.87+1.29*m,-4*m)
   sun(c,509,75-m*179,22,'lift','angry',.1,0,t)
   poly(c,[(-10,471),(969,324),(982,581),(-21,568)],lin(0,356,0,525,'93888c','3d3644'),I,3)
   debris(c,f-711,514,396,110*m,115*m,27)
 elif f<745:
  if ac:
   tr(c,466,182-(f-733)*7,2.15,180)
   statue(c,0,0,1.05,0);c.restore()
   sun(c,478,293-(f-733)*5,51,'lift','open',0,1,t)
  if fg:rush(c,f,498,265,31)
 elif f<755:
  if ac:
   x,y,a=key(f,(745,553,242,-20),(751,338,212,52),(754,612,335,93))
   statue(c,x,y,.68,a+144);sun(c,x-65,y+104,17,'lift','angry',.1,a,t)
   if f>750:trail(c,f,x,y,490,-210,.38)
 elif f<759:
  if bg:rubble(c,f,485,326,1.76,True)
  if ac:
   statue(c,680-(f-755)*52,-52+(f-755)*97,1.21,-39);debris(c,f-755,465,284,481,254,125)
 elif f==762:
  if bg:rubble(c,f,486,271,1.25,True)
  if ac:smoke(c,f,484,314,.54);debris(c,1,482,225,96,73,32)
 elif f<762:
  if ac:burst(c,501,405,759,f==761)
 else:
  q=f-763;m=sat(q/20)
  if bg:
   rubble(c,f,489,388,.86)
   if q>=19:
    y=270-max(0,q-34)*15;poly(c,[(-50,-15),(1005,-15),(1000,y),(597,y-43),(559,y+42),(412,y+58),(356,y-49),(-90,y+23)],'765f70e3')
  if ac:
   smoke(c,f,487,412,.72+m*.5+.007*q)
   if q<26:debris(c,q,490,315,160+6*q,118+q*5,33)
   if q>21:sun(c,569+46*sin(q*.04),208-1.75*q,10,'hover','flat',-.75,-9,t)
