"""Sun hero. Procedural cel rig with head, eye, jaw, clavicle, elbow, wrist,
hip, knee, ankle and cloth controls. Unit 100 = crown to chin.
The paths are authored in the local coordinates of each separate bone.
"""
from ink import lin,rad,poly,line,ell,glow
from functools import lru_cache
from math import cos,sin,tau,radians,atan2,hypot,pi
@lru_cache(2048)
def _pts(s):return tuple(tuple(map(float,p.split())) for p in s.split(','))
K='190f20'; D='502c31'
def P(c,s,col,k=None,w=1):poly(c,_pts(s) if isinstance(s,str) else s,col,k,w)
def L(c,s,col=K,w=1):line(c,_pts(s) if isinstance(s,str) else s,col,w)
def _halo(c,rx,ry,ang,level):
 c.save();c.rotate(radians(ang))
 glow(c,0,0,115,'ffcd56',.31*level)
 for w,a in [(70,6),(56,10),(40,14),(28,24),(17,32),(10,46),(6,95),(3.6,245),(1.55,255)]:
  ell(c,0,0,rx,ry,None,('fff5b6' if w<2 else 'ffcc56')+('%02x'%int(a*level)),w)
 c.restore()
def _eye(c,side,mood,wink,pupil):
 c.save();c.scale(side,1)
 angry=mood in ('grim','angry','stern')
 big=mood in ('shock','grin','surprise','afraid')
 a=7 if angry else -5 if big else -2
 c.rotate(radians(-a))
 P(c,'-8 -4,-7 -10 6 -10 9 -5,5 -6 -5 -6 -8 -4','a86048')
 P(c,'-8 -3,-5 -7 6 -6 8 -1,9 2 3 4 -5 2, -8 2 -9 -1 -8 -3','ae7767')
 c.save();c.translate(0,-1 if big else 1)
 c.scale(1,max(.02,(1.15 if big else .68)*(1-wink)))
 P(c,'-7 1,-4 -7 4 -6 7 0,6 2 1 4 -7 1','fff3da')
 ell(c,pupil,0,2.6,2.95,'536475',K,.53)
 ell(c,pupil,.4,1.62,2.2,K)
 ell(c,pupil+.95,-.8,.88,.88,'fffbf5')
 P(c,'-8 2,-6 -7 4 -8 8 0,4 -4 -4 -5 -8 2',K,K,.55)
 c.restore()
 if wink>.8:L(c,'-7 1,-4 3 4 2 7 1',K,1.25)
 L(c,'-7 1,-4 4 5 4 7 0',D,.4)
 P(c,'-5 7,0 9 7 5 9 5,5 7 2 10 -5 7','784335')
 P(c,'6 13,8 10 10 7 11 4,10 10 7 11 6 13','713d35')
 c.translate(0,-1.8 if big else 1)
 P(c,'-8 -7,-8 -12 6 -10 9 -5,4 -6 0 -8 -6 -5,-8 -5 -8 -5 -8 -7','895b31','4c3023',.48)
 L(c,'3 -8,6 -7','d6ad69',.44)
 c.restore()
def _mouth(c,mood,amount,s):
 laugh=mood in ('laugh','talk','open')
 grim=mood in ('angry','grim','stern','shock','surprise','afraid')
 amt=amount
 c.save();c.translate(0,27)
 if grim:
  c.scale(.74,1)
  P(c,[(-16,2),(-9,-1,10,-2,16,1),(13,1+amt*10,-10,1+amt*9,-16,2)],'340f1a',K,.65)
  if amt>.3:P(c,'-14 2,-10 0 11 0 14 1,9 3 -9 3 -14 2','f7e0d2')
  L(c,'-7 3,1 4 5 3 10 3',D,.6)
 else:
  z=amt*12
  P(c,[(-19,-2),(-11,1,12,1,19,-2),(17,8+z,-14,10+z,-19,-2)],'431117',K,1)
  if amt>.12 or mood in ('laugh','grin','talk','open'):
   P(c,'-18 -1,-10 2 10 2 18 -1,15 4 5 4 1 4,-6 4 -15 3 -18 -1','fff6ec','482528',.45)
   for i in [-14,-12,-10,-7,-4,0,4,7,10,12,14]:
    y=.011*i*i; L(c,[(i,1.5-y),(i,4-y)],'b78676',.27)
   if amt>.55:P(c,[(-11,3+z*.55),(-7,1+z*.5,4,2+z*.7,7,5+z*.58),(1,7+z*.6,-7,5+z*.7,-11,3+z*.55)],'803836')
  else:
   P(c,[(-19,-2),(-12,2,11,1,19,-2),(14,6,-11,7,-19,-2)],s)
   L(c,'-14 4,-2 7 10 5 14 3','9a5e52',.45)
  P(c,[(-19,-2),(-18,10+z,-6,9+z,4,9+z),(-7,9+z,-15,7+z,-19,-2)],'7c4940')
  for i in (-19,19):ell(c,i,-1,.8,1.3,D)
 P(c,'0 14,-1 15 -1 18 0 19,0 17 1 15 0 14',D)
 c.restore()
def _head(c,p,mood,q,a,t,b,light,w):
 warm=light=='warm';cold=light=='cool';day=light=='day'
 s='fbc58b' if warm else 'f0cfb2'; sh='ad796a' if warm else ('5b4153' if cold else 'a37a72')
 hair='d6a459' if warm else ('c6b68a' if not day else 'e6e0c7')
 hi='ffe39c' if warm else 'fff4d0'
 c.save()
 if not b and p>=.76:
  # Side silhouette with projecting nose and square jaw.
  P(c,'-32 7,-40 -28 -19 -46 6 -45,34 -45 38 -29 34 -12,34 -4 37 -2 40 4,43 9 40 13 35 12,34 19 42 21 38 24,36 25,38 36 38 43 31 47,12 54 -11 44 -23 34,-28 24 -33 17 -32 7',s,K,w)
  P(c,'-29 5,-16 43 24 27 34 44,28 51 -10 49 -23 34,-29 23',sh)
  P(c,'-32 8,-51 -24 -28 -46 -9 -48,15 -52 49 -50 38 -25,37 -21,33 -17,32 -20,28 -15,26 -19,19 -14,20 -20,12 -16,10 -21,1 -18,-9 -10,-22 -8,-28 7','e6e1c7',K,w*.78)
  P(c,'-31 7,-37 -25 -25 -44 -5 -34,4 -29 7 -22 9 -21,-4 -11,-22 -8,-28 7','958775')
  L(c,'-30 -12,-35 -30 -20 -43 -12 -44','f4e6d7',2)
  for dx in [5,16,23,30]:
   P(c,[(dx,-19),(dx+6,-32,dx-7,-31,dx-9,-43),(dx-6,-31,dx+11,-31,dx,-19)],'7e694d')
  P(c,'-13 -4,-31 -18 -26 13 -17 13,-13 13 -13 4 -13 -4',s,K,1.3)
  P(c,'-16 -3,-21 -10 -26 0 -20 8,-20 4 -18 1 -16 -3',sh,D,.75)
  c.save();c.translate(22,-3);c.scale(.83,1);_eye(c,-1,mood,q,-2.35);c.restore()
  P(c,'11 10,21 12 31 8 31 5,30 10 27 13 39 11,29 19 25 9 11 10',sh)
  L(c,'26 7,30 15 39 12 40 10',D,1)
  if mood in ('grim','angry','shock'):L(c,'22 25,26 21 33 21 36 23',K,1.2)
  else:
   P(c,[(12,13),(22,18,27,18,36,17),(36,22+a*10),(28,25+a*8,19,20+a*4,12,13)],'472331',K,.7)
   if a>.05 or mood in ('grin','smile'):P(c,'16 15,21 17 27 19 36 18,36 21,27 22 20 18 16 15','fffaf1')
   L(c,'21 16,22 22 25 28 34 29',D,.5)
  L(c,'18 29,21 33 23 37 20 42',D,.45)
  c.restore();return
 P(c,'-31 4,-37 -27 -27 -49 0 -49,30 -49 37 -27 31 6,28 31 31 49 9 49,-14 50 -26 50 -28 30,-31 4',s,K,w)
 if not b:
  P(c,'-31 4,-32 -13,-15 -26,-13 11,-17 27 -16 43 -8 48,-29 47 -26 39 -31 4',sh)
  if cold or day:
   P(c,'9 -26,30 -26,31 3,28 34 30 48 3 48,12 39 9 27 6 21,3 13 8 0 9 -26',sh)
  # ear
  for i in [-1,1]:
   if i>0 and p>.3:continue
   c.save();c.scale(i,1);P(c,'28 -2,35 -8 35 8 29 17,28 6',sh if i<0 else s,K,.82)
   L(c,'30 6,30 1 34 1 31 10',D,.7);c.restore()
  c.save();c.translate(p*14,-5 if mood in ('shock','afraid') else (4 if mood=='angry' else 0))
  c.scale(1-p*.27,1)
  for i in [-1,1]:
   c.save();c.translate(i*13,-1);_eye(c,i,mood,q,i*p*1.7);c.restore()
  for i in [-1,1]:
   c.save();c.scale(i,1)
   P(c,'7 14,12 16 18 22 18 26,14 22 9 19 7 14','77423b')
   L(c,'9 16,14 20 20 22 19 28',D,.38)
   c.restore()
  P(c,'-3 -9,-3 4,-8 14,-5 19,1 19,-1 16,-.5 5,-.5 -9',sh)
  P(c,'-7 14,-5 21 0 14 7 18,8 14,10 18 5 21 0 19,-4 20 -10 18 -7 14',D)
  L(c,'4 0,5 5 4 8 4 9','723c34',.53)
  _mouth(c,mood,a,s)
  c.restore()
  L(c,'15 45,21 42 23 39 25 35','78483e',.42)
  L(c,'-25 33,-22 42 -18 43 -15 44','78483e',.42)
 # hair mass, gold cut strands
 if b:
  P(c,'-31 8,-38 -31 -21 -49 0 -49,28 -49 39 -31 31 8,26 15,24 31,-20 31,-29 22',hair,K,w)
  P(c,'-30 7,-35 -23 -23 -44 -8 -45,-17 -22 -15 -3 -3 30,-19 30,-28 17','94795c')
  L(c,'-23 28,-13 25 13 24 23 30',D,.7)
 else:
  P(c,'-31 -2,-35 -29 -27 -49 -2 -49,22 -49 36 -41 31 -4,25 -14,24 -9,19 -16,19 -11,13 -18,11 -20,10 -14,6 -20,4 -22,-1 -17,-3 -15,-6 -22,-10 -16,-10 -20,-17 -14,-18 -21,-24 -11,-25 -15',hair,'4b3737',.88)
  P(c,'-31 -2,-34 -28 -25 -48 -3 -48,-10 -41 -10 -32 -16 -26,-23 -13,-24 -16','88765f')
  if cold:P(c,'5 -48,29 -45 33 -33 31 -6,25 -14,24 -11,17 -17,12 -19,8 -32','5b4a4b')
  for i in range(-24,30,8):
   x=i+1;y=-45+.016*i*i
   z=-18+3*cos(i)
   P(c,[(x,y),(x+3,y+8,x-6,z-4,x,z),(x-3,z-6,x+6,y+8,x,y)],'825d40')
   P(c,[(x+4,y+4),(x+6,y+6,x+4,z-8,x+5,z-3),(x+8,z-9,x+6,y+6,x+4,y+4)],hi+'9b')
  L(c,'-31 2,-36 -30 -27 -48 -3 -49,20 -50 36 -43 31 1',K,w)
  L(c,'-29 -9,-30 -33 -20 -45 -5 -46','cce4f59a',1.7)
 c.restore()
def _hand(c,f,mode,w):
 # local y down. f flips the thumb, opposite to lateral side
 c.save();c.scale(f,1)
 s='f5c7a0'; sh='a97974'
 if mode=='fist':
  P(c,'-11 -5,-11 9,-21 24,-20 36 -15 39 -11 37,-10 42 -4 44 1 41,8 43 12 39 11 35,21 32 18 27 17 20,11 9,11 -5',s,K,w)
  P(c,'-11 -3,-11 9,-20 24,-20 37 -14 39 -11 36,-10 28,-1 20,-4 -3',sh)
  L(c,'-9 39,-9 30,-3 20,11 15',D,1.6)
  L(c,'0 40,-2 32,4 24,15 22',D,1.3)
  L(c,'9 36,7 30,12 27,16 26',D,1.45)
  L(c,'-15 25,-12 17 1 14 8 14',K,1.1)
 else:
  spread=mode=='open'; reach=mode=='reach'
  P(c,'-10 -5,-9 5 -13 13 -15 20,-16 28,-15 34 -1 40 11 36,16 31,18 18,11 7,11 -5',s,K,w)
  P(c,'-10 -4,-9 5 -13 13 -15 20,-16 28,-15 34 -9 35 -5 37,-10 17 4 9 2 -3',sh)
  for i in range(4):
   c.save();c.translate(12-8*i,31-(1 if i in (0,3) else 0))
   tilt=((1.5-i)*.21 if spread else (.1-.048*i if not reach else -.28))
   c.rotate(tilt)
   h=[21,29,32,26][i]
   P(c,[(-4.8,-3),(-5,h*.44,-6,h*.7,-4,h-1),(-2,h+4,4.5,h+2,4,h-1),(5,h*.6,4,h*.4,4,-3)],s,K,w*.63)
   P(c,[(-4,-1),(-4,h-1),(-.5,h),(0,h*.65),(-2,h*.5),(-3,2)],sh)
   L(c,'-3 11,0 10 2 11 3 12','704a42',.55)
   if not spread:ell(c,.4,h-4,2.7,3,'f7cfbc','9a6463',.42)
   c.restore()
  P(c,'-9 12,-14 15 -18 18 -20 24,-25 31,-26 36 -20 38 -16 33,-9 27',s)
  L(c,'-13 14,-17 19 -17 19 -20 24,-25 31,-26 36 -19 38 -16 33,-10 27',K,w*.9)
  L(c,'-9 15,-5 19 -4 24 -6 29,0 22 3 22 10 20','865953',.7)
  P(c,'-14 30,15 30,15 27,-14 27',s)
 c.restore()
def _joint(c,A,B,C,W,V,R,kind,col,sh,gold,w,grip='relax',side=1,roll=0):
 # Soft contour through shoulder, elbow and cuff, with backlit rim.
 u=atan2(B[1]-A[1],B[0]-A[0]);v=atan2(C[1]-B[1],C[0]-B[0])
 m=atan2(sin(u)+sin(v),cos(u)+cos(v))
 def off(a,d,theta,ds=0):return (a[0]-sin(theta)*d+cos(theta)*ds,a[1]+cos(theta)*d+sin(theta)*ds)
 def mix(x,y,f):return tuple(a+(b-a)*f for a,b in zip(x,y))
 def sidecurve(s,end=1):
  p=off(A,s*W,u); q=off(B,s*V,m);r=off(C,s*R,v)
  # tapered bicep and forearm
  a=off(mix(A,B,.24),s*W*1.08,u); b=off(mix(A,B,.63),s*(W*.75+V*.32),u)
  e=off(mix(B,C,.28),s*(V*.71+R*.57),v);f=off(mix(B,C,.7),s*(V*.22+R*.89),v)
  return [p,(*a,*b,*q),(*e,*f,*r)] if end else [r,(*f,*e,*q),(*b,*a,*p)]
 r=sidecurve(1);l=sidecurve(-1,0)
 path=r+[(*off(C,R,v,5),*off(C,-R,v,5),*l[0])]+l[1:]+[(*off(A,-W,u,-1.38*W),*off(A,W,u,-1.38*W),*r[0])]
 P(c,path,col,K,w)
 s=1 if side<0 else -1
 a=sidecurve(s);b=sidecurve(s*.37,0)
 P(c,a+[b[0]]+b[1:],sh)
 L(c,sidecurve(-s*.88),'ffe29b' if kind=='arm' else gold,1.85)
 L(c,path,K,w)
 L(c,[off(B,-V*.83,m), (*off(B,-V*.55,m,2),*off(B,-V*.23,m,3),*off(B,V*.33,m,2))],'604d66',.61)
 if kind=='leg':
  pos=mix(B,C,.38)
  c.save();c.translate(*pos);c.rotate(v-pi/2)
  P(c,'-23 -3,-12 -5 15 -4 23 -3,23 4,12 3 -15 3 -23 4',gold);c.restore()
  c.save();c.translate(*C);c.scale(side,1);c.rotate(radians(roll))
  P(c,'-18 -9,-22 5,-23 17 -20 19 -17 20,37 20,42 14 40 10 34 8,20 4 18 -2 15 -12',col,K,w)
  P(c,'-19 -5,-23 13,-17 16,32 16,17 14 3 10 0 6,-6 -7',sh)
  L(c,'-22 14,36 14',K,1.1)
  L(c,'9 1,11 5 15 5 18 6',K,.65)
  c.restore()
 else:
  c.save();c.translate(*C);c.rotate(v-pi/2)
  P(c,'-16 -8,-9 -12 10 -12 16 -8,15 1,11 6 -12 6 -15 1',gold,K,w*.84)
  ell(c,0,.5,15,4.7,'684d50',K,w*.65)
  c.rotate(radians(roll));_hand(c,side,grip,w)
  c.restore()
def _cloak(c,dx,dy,t,w):
 c.save();c.translate(0,78);c.rotate(atan2(-dx,dy));c.scale(1,hypot(dx,dy)/270)
 f=14*sin(t*4.7)
 P(c,[(-57,-1),(-59,57,-43,91,-48,135),(-54,199,-32+f,232,-37+f,271),(-7+f,268,13+f,286,38+f,266),(35,206,58,169,45,106),(37,57,58,8,42,0)],'ca8d32',K,w)
 P(c,[(-56,0),(-57,59,-40,91,-47,135),(-53,199,-31+f,232,-36+f,269),(-24+f,266,0+f,271,14+f,272),(-38,181,-12,157,-3,132),(-20,128,-49,63,-36,1)],'724118')
 L(c,[(35,5),(48,89,12,181,23+f,245)],'835019',1)
 L(c,[(39,6),(40,53,57,161,36+f,254)],'fad57d',2)
 c.restore()
def _core(c,p,back,col,sh,gold,w,light):
 # waist around y=237, scaled along spine
 P(c,'-33 25,-31 54 -47 62 -74 72,-123 88 -77 164 -56 215,-51 227 -52 242 -55 260,-66 272 -64 298 -55 312,59 312,67 281 57 272 54 260,50 241 50 226 58 212,81 148 113 87 71 71,43 60 31 51 29 28','e1b597',K,w)
 P(c,'-31 28,-3 69 18 52 23 41,25 63 16 78 0 84,-28 59','966766')
 P(c,'-74 72,-57 55 -22 66 0 79,13 63 52 57 71 71,113 87 81 148 58 212,50 226 50 241 54 260,57 272 67 281 59 312,-55 312,-64 298 -66 272 -55 260,-52 242 -51 227 -56 215,-77 164 -123 88 -74 72',col,K,w)
 P(c,'-74 72,-47 60 -57 82 -26 91,-58 143 -46 212 -30 239,-53 235,-55 194 -122 104 -74 72',sh)
 if light in ('day','cool'):
  P(c,'72 73,110 87 80 148 57 212,50 226 50 239 53 260,28 260,50 181 18 121 28 90,46 62',sh)
 if light=='cool':P(c,'26 72,69 79,58 182,44 240,3 240,-13 175 7 159 -3 134,-13 111 32 105 26 72',sh)
 c.save();c.translate((40 if not back else -12)*p,0);c.scale(1-p*.52,1)
 for d in [-1,1]:
  c.save();c.scale(d,1)
  L(c,'61 73,41 86 23 102 25 118,28 138 39 191 30 234',gold,3.75)
  if not back:L(c,'10 154,20 158 26 159 43 150','66576a',.6)
  else:L(c,'25 161,38 143 47 132 47 110','66576a',.55)
  c.restore()
 if not back:
  star=[]
  for i in range(16):
   z=(24 if i%4==0 else 22) if i%2==0 else 7
   star.append((cos(i*pi/8)*z,133+sin(i*pi/8)*z))
  P(c,star,gold,'79501f',2.4)
  P(c,star,gold)
  ell(c,0,133,5.5,5.5,'ffeb9e')
 c.restore()
 # collar and belt
 for d in [-1,1]:
  c.save();c.scale(d,1)
  P(c,'2 54,20 52 32 42 35 43,44 62 69 60 69 79,67 90 29 88 2 87',col if d==1 and light!='cool' or d==-1 and light=='cool' else sh,K,1.25)
  P(c,'4 55,18 55 24 51 30 53,20 57 11 59 4 57',gold)
  c.restore()
 P(c,'-55 231,-42 225 39 231 54 230,55 246,41 252 -45 250 -54 249',gold,K,w*.86)
 P(c,'-54 232,-45 231,-43 242 -38 244 -38 249,-54 248','916123')
 if not back:ell(c,34*p,240,8.8-2*p,8.7,'f3bd59','74491c',1.12)
 L(c,'-47 270,-34 282 -28 280 -23 283','716074',.55)
 L(c,'43 269,35 280 28 282 26 282','716074',.55)
def mix(a,b,f):
 return tuple(x+(y-x)*f for x,y in zip(a,b))
def sun(c,x,y,h,pose='hover',face='smile',turn=0,angle=0,t=0,**kw):
 if h<.2:return
 c.save()
 c.set_line_cap(1);c.set_line_join(1)
 c.translate(x,y);c.rotate(radians(angle))
 flip=-1 if turn<0 else 1
 unit=h*.01
 c.scale(unit*flip,unit)
 turn=min(abs(turn),1)
 back=pose in ('back','rear')
 side=pose in ('carry','wave','strike','grab','dive')
 p=1 if side else 0
 light=kw.get('light','warm' if 27.5<t<31.2 or 45<t<46.6 else 'cool' if 39<t<44 or 55<t<57 else 'day' if t>52 else 'base')
 cold=light=='cool'
 warm=light=='warm'
 col='f4ead7' if warm else 'dddfe5' if cold else 'f0eee9' if light=='day' else 'faf6f1'
 sh='aba8c9' if cold else 'b8b4d0' if not warm else 'c4bfd6'
 gold='ecac48' if warm else 'd8a543'
 if pose=='lift':col,sh,gold='abaac6','9592ab','8d6627'
 w=max(1.8,min(5.2,1.25+76/h))
 sx=kw.get('width',1)*(.80 if side else .94 if back else 1)
 sy=kw.get('stretch',1)*(.82 if pose=='back' else 1)
 if kw.get('halo',True):
  c.save()
  c.translate(-36 if side else -8*turn,-8)
  _halo(c,14 if pose=='back' else 51 if side else 61,70,16 if pose=='back' else 8 if side else 0, .9+.08*sin(t*6))
  c.restore()
 aim=kw.get('target')
 if aim:
  ax=aim[0]-x;ay=aim[1]-y
  a=radians(angle)
  aim=((ax*cos(a)+ay*sin(a))*flip/(sx*unit),(ay*cos(a)-ax*sin(a))/(sy*unit))
 c.save();c.scale(sx,sy)
 wind=kw.get('cape',None)
 if wind is None:wind=-1.25 if pose=='grab' else -.61 if side else .51*flip if pose!='back' else 0
 else:wind*=flip
 dx=wind*166+7*sin(4*t);dy=240+22*sin(5.6*t)
 if pose=='grab':dy=205+27*sin(7*t)
 if pose=='dive':dx=101;dy=-160
 if not back:_cloak(c,dx,dy,t,w)
 def limb(A,B,C,W,V,R,kind,*args):
  _joint(c,A,B,C,W,V,R,kind,col,sh,gold,w,*args)
 # Lower body; knee break and toe drag
 for d in [1,-1]:
  A=(30*d,286)
  if side:
   B=(101+d*30,415+d*13+10*sin(9*t));C=(11+d*34,532+d*22+16*sin(t*7+d));roll=-39
   if pose=='dive':B=(18+d*24,403);C=(-73+d*42,558);roll=-45
  elif back:
   B=(54*d,420);C=(55*d,565);roll=8
  elif pose=='hover' or pose=='fly':
   B=(49*d,405+d*10);C=(56*d+8,550+d*4);roll=24
  else:
   B=(55*d,436);C=(71*d,611);roll=2
  limb(A,B,C,34,25,20,'leg','',d if not side else 1,roll)
 def arm(d):
  r=d*flip
  A=(d*78,99);B=(d*150,209);C=(d*150,289)
  mode='relax';roll=1
  if side:
   A=(d*41,93)
  if pose in ('grab','carry','dive'):
   if d==1:
    H=aim if aim is not None else ((-40,-153) if pose=='dive' else (289,208) if pose=='grab' else (240,64))
    if pose=='carry':A=(-14,90)
    if pose=='dive':A=(36,60)
    a=atan2(H[1]-A[1],H[0]-A[0])
    dist=hypot(H[0]-A[0],H[1]-A[1]);bend=4 if pose=='dive' else 41 if pose=='grab' else 14
    if pose=='dive' and aim is None:H=(85,-164)
    if pose=='dive':
     B=(max(A[0],H[0])+50,(A[1]+H[1])*.5)
    else:
     B=(A[0]+(H[0]-A[0])*.52-sin(a)*bend,A[1]+(H[1]-A[1])*.52+cos(a)*bend)
    v=atan2(H[1]-B[1],H[0]-B[0])
    length=min(41 if pose!='dive' else 29,dist*.28)
    C=(H[0]-cos(v)*length,H[1]-sin(v)*length)
    mode='fist' if pose=='dive' else 'relax'
   else:
    B=(-101,183);C=(-57,246);mode='fist'
    if pose=='dive':B=(-78,204);C=(-45,286)
    if pose=='carry':B=(-137,157);C=(-107,229)
  elif pose=='wave':
   if d==-1:
    v=kw.get('wave',1)
    B=mix((-97,174),(-124,19),v)
    C=mix((-35,241),(-138+12*sin(t*13),-57),v)
    mode='open' if v>.41 else 'relax';roll=12*sin(13*t)*v
   else:
    B=(56,198);C=(36,277)
  elif pose=='salute':
   if r==1:
    v=kw.get('wave',1)
    B=mix(B,(d*164,88),v);C=mix(C,(d*205,19),v)
    mode='relax'
  elif pose=='strike':
   if d==-1:
    B=(-134,-43);C=(-55,-132);roll=0
    windup=max(0,min(1,(t*30-628)/14));snap=max(0,min(1,(t*30-659)/6))
    B=mix(mix((-119,114),B,windup),(-129,54),snap)
    C=mix(mix((-91,207),C,windup),(-42,17),snap)
  elif pose=='lift':
   A=(d*78,99);B=(d*125,-20);C=(d*144,-123);mode='fist'
  elif pose=='heart' and r==-1:
   f=kw.get('heart',kw.get('wave',1))
   if 'heart' not in kw:
    B=mix((d*156,192),(d*114,246),f)
    C=mix((d*154,243),(d*25,192),f)
    roll=-19*flip*f
   else:
    B=mix((d*156,192),(d*114,216),f)
    C=mix((d*154,243),(d*17,172),f)
    roll=-24*flip*f;mode='open' if f>.67 else 'relax'
  elif pose=='reach':
   f=kw.get('reach',1)
   B=mix(B,(d*157,160),f);C=mix(C,(d*178,162+sin(t*8)*4),f)
   roll=-d*26*f;mode='fist' if f>.72 else 'reach'
  elif pose=='fly':
   A=(d*71,100);B=(d*124,118);C=(d*166,123);mode='open';roll=-83*d
  elif back:
   B=(d*99,189);C=(d*70,256);mode='fist'
  limb(A,B,C,34 if not side else 37,23,16,'arm',mode,d,roll)
 if side:
  arm(-1 if pose!='wave' else 1)
 elif pose not in ('heart','reach'):
  arm(-1);arm(1)
 else:
  if pose=='heart':arm(flip)
 _core(c,p,back or pose=='grab',col,sh,gold,w,light)
 if pose=='grab' or pose=='carry' or pose=='wave':
  arm(-1 if pose=='wave' else 1)
 if 'heart' in kw:
  P(c,'-54 294,54 294,56 322,9 320,0 306,-9 320,-54 319',col)
  L(c,'-45 274,-28 288 -17 286 -1 300,16 287 23 290 43 280',sh,2.4)
  L(c,'-8 322,-1 303,9 324',K,1.5)
 if pose=='heart':arm(-flip)
 if pose=='reach':arm(-1);arm(1)
 if back:_cloak(c,dx,dy,t,w)
 c.restore()
 # facial rig
 c.save()
 c.rotate(radians(kw.get('tilt',0)*flip))
 q=kw.get('wink',1 if face in ('blink','laugh') else 0)
 m=kw.get('mouth',.78 if face in ('open','laugh') else .24 if face=='shock' else .38+.28*sin(22*t)+.12*sin(31*t) if face=='talk' else 0)
 _head(c,turn,face,q,min(max(0,m),1),t,back,light,w)
 c.restore()
 if pose=='dive':
  c.save();c.scale(sx,sy);arm(1);c.restore()
 c.restore()
