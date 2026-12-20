from actors import *
duration=43
samples=[.2,.92,3,6.8,10,12.3,14,16.7,18.5,20.12,21.1,22.65,24.6,26.7,28.8,30.8,33,35.4,37.4,38.8,39.6,42.3]
y=618
def machine(t,x,level,stopped=False):
 c=B if stopped else R
 for dx in (-82,82):
  rect(x+dx-11,level-535,22,535,0x151c29)
  line(P(x+dx,level-470),P(x+dx,level-5),2,0x46516a)
  for j in range(8):dot(P(x+dx,level-20-j*61),2.8,c)
 for j in (-37,37):
  rect(x+j-8,level-520,16,249,grad(x+j-8,0,x+j+8,0,0x0c1420,0x657289,0x1b2436))
 plate(x-68,level-448,136,85,0x232d41,7)
 for j in range(3):
  v=P(x,level-420+15*j)
  line(v-13-7j,v,4,c);line(v,v+13-7j,4,c)
 glow(P(x,level-390),105,c,.34)
def jaw(x,b,c):
 plate(x-67,b-157,134,156,grad(x-65,b,x+65,b,0x354055,0x171e32,0x3c4457),7)
 for d in [-55,55]:line(P(x+d,b-138),P(x+d,b-31),3,0x556075)
 plate(x-73,b-43,146,43,0x10141e)
 for j in range(8):
  v=P(x-66+j*16,b-14)
  poly([v,v+8,v+18-19j,v+10-19j],c)
 beam(P(x-68,b-5),P(x+68,b-5),c,3);glow(P(x,b),99,c,.34,.18)
def marcher(x,y,t,seed=0,free=False,dim=True):
 p=k.walk(x,y,x+seed*9)
 person(p,W if free else 0x67738c,None,None if free else R,tilt=5,dim=dim)
def rows(t,cx,n,pace=65):
 # Offset the rear ranks in depth. The fronts meet the same factory gate.
 for j in range(n,0,-1):
  depth=1/(1+.091*j);Y=475+(y-475)*depth-j*3
  for i in range(-6,7):
   X=cx+(i*77+(t*pace+j*63)%77)*depth
   if X>cx+420 or X<cx-420:continue
   r.c.save();r.c.translate(X,Y);r.c.scale(depth,depth)
   tone=0x343f56 if j>3 else 0x515c72
   p=k.walk(0,0,t*pace+9*j+3*i)
   person(p,tone,collar=R,dim=True,tilt=6);r.c.restore()
  if j==3:rect(cx-530,190,1060,445,0x101321,.33)
def hall(t,cx):
 for i in range(round(cx/245)-2,round(cx/245)+3):
  x=i*245
  rect(x-6,85,12,515,0x1b2331)
  poly([P(x-9,217),P(x+9,217),P(x+107,612),P(x-107,612)],0x819bbe,.045)
  line(P(x-12,217),P(x+12,217),4,0xd1e6ff)
  glow(P(x,217),62,0x87b3ff,.38)
  dot(P(x,349),3,R);glow(P(x,349),26,R,.48)
def panorama(t,last=False):
 rect(0,0,540,960,grad(0,0,0,960,0x060814,0x292639,0x070c14))
 a=sm(t,39.38,42.84) if last else sm(t,8.35,12)
 top=ler(332,167,a)
 for j in range(42,-1,-1):
  d=1/(1+j*.094)
  yy=top+(782-top)*d
  spacing=33*d
  for i in range(-int(280/spacing)-1,int(280/spacing)+2):
   x=270+i*spacing+(0 if last else (t*46%33)*d)
   u=(t-39.48)*16-sqrt((i*.95)**2+(j*.94)**2)
   on=last and u>0
   p=P(x,yy-8*d*sin(t*3+i+j)*.12)
   tone=0xbfeaff if on else 0x475369
   line(p,p-22j*d,max(1,5*d),tone)
   dot(p-25j*d,max(1,5*d),tone)
   line(p-4*d-18j*d,p+4*d-18j*d,max(1.25,3*d),0xb0faff if on else R)
   if on and 0<u<1.45:glow(p-22j*d,30*d,B,.7)
   if j<12:
    for sign in [-1,1]:
     v=sign*(3 if last else 8*sin(t*6+i))*d
     line(p,p+v+14j*d,2.6*d,tone)
     line(p-13j*d,p-v+sign*6*d-1j*d,2.3*d,tone)
 if not last:
  rect(0,796,540,160,D);beam(0+800j,540+800j,R,3)
 else:glow(270+406j,400,B,.25*a)
def draw(t):
 ambience(t,t*49)
 if 8.35<=t<12.6 or t>=39.38:
  panorama(t,t>=39.38);dust(t,0,B);return
 c=r.c;c.save()
 if t<2.4:
  x=35
  view(-32,525,1.51)
  hall(t,-80);machine(t,x,y);floor(-500,380,y,113,R)
  for j in range(4):
   X=-38+83*min(t,.94)-j*96
   if j or t<.89:marcher(X,y,t,j,False,False)
  b=y-210*(1-ramp(t,.58,.93)**2)-187*sm(t,1.63,2.35)
  jaw(x,b,R);r.crash(P(x,y),t-.93,1)
  for i in range(7):
   u=t-.93
   if 0<u<.92:line(P(x-48-u*109,y-180*u+i*13*u+219*u*u),P(x-38-u*109,y-180*u+i*13*u+219*u*u),2,R,1-u)
 elif t<29:
  s=t-2.4
  x=65*s if t<15 else 819+92*sm(t,15,18.5)
  if t>=21:x-=273*sm(t,21,23.59)+205*sm(t,23.68,24.59)
  if t>=26:x+=76*sm(t,26,28.65)
  close=sm(t,15,18.6)*(1-sm(t,20.48,21.74))
  cx=x+32-85*sm(t,20.45,21.8)+65*sm(t,26,28)
  view(cx,514+23*close,1.12+.66*close)
  hall(t,cx)
  rows(t,cx,5)
  floor(cx-440,cx+440,y,115,R)
  # The moving queue pushes the hero towards the press.
  for j in range(-5,6):
   X=x+92*j
   if not j or abs(X-cx)>330:continue
   if t>=23.5 and j<0:continue
   if t>=16 and j>0:X+=65*(t-16)
   if 12.6<=t<21 and X>1068:continue
   if abs(X-cx)>340:continue
   marcher(X,y,t,j)
  p=k.walk(x,y,x)
  hold=sm(t,14.95,16.12)
  p=blendpose(p,rest(x,y,t,-10),hold)
  for a in [13.36,15.72,16.65]:
   q=arc(t,a,a+.48);h,sh,f,ha,l=p
   p=h+q*(8+11j),sh+q*(17+14j),f,[w+q*(17-14j) for w in ha],l
  if 17<t<21:
   h,sh,f,ha,l=p
   grip=sm(t,17.07,18.3)*(1-sm(t,20.3,21))
   hands=[ler(ha[i],sh-4j+(1-i*2)*(7+37*sm(t,19.8,20.2)),grip) for i in range(2)]
   p=h,sh,f,hands,l
  if t>=21:
   p=blendpose(p,mirror(k.sprint(x,y),x),sm(t,21,21.45))
  if 23.58<t<26.15:
   q=sm(t,23.58,24.32)*(1-sm(t,25.05,26.15))
   hip=P(x,y-15);sh=hip+33-17j
   p=blendpose(p,(hip,sh,[hip-64+11j,hip-59+4j],[sh+35+29j,sh-42-11j],[pi,pi]),q)
  if t>=25.5:p=blendpose(p,rest(x,y,t),sm(t,25.5,26.22))
  if t>=23.5:
   other=475+87*sm(t,23.5,26.62)+34*sm(t,27.42,29)
   buddy=blendpose(k.walk(other,y,other),rest(other,y,t),sm(t,25.83,26.56))
   buddy=pullarm(buddy,buddy[1]+6-5j) if 27.55<t<28.31 else buddy
   person(buddy,0x778498 if t<28.18 else W,collar=R if t<28.18 else None)
   if t>=26.2:
    target=buddy[1]+4-6j
    p=blendpose(p,pullarm(p,target),arc(t,26.2,28.77))
    spark(target,t-28.18,18,5,B)
  shadow(P(x,y))
  person(p,collar=R if t<20 else None,face=-1 if 21.07<t<26.4 else 1,tilt=5)
  if 19.97<=t<21.2:
   u=t-19.97
   for sign in [-1,1]:
    v=p[1]+sign*(8+97*u)+1j*(-8-109*u+285*u*u)
    line(v,v+vec(sign*u*8)*12,4,R,sat(1.2-u))
   spark(p[1],u,36,12,B,183)
  spark(P(x+11,y-4),t-24.32,19)
  if 12.6<=t<21:
   machine(t,1112,y);jaw(1112,y-185+180*arc(t,13.03,13.81)**5,R)
 else:
  u=t-29;v=sm(t,35.38,38.79);win=t>=38.79
  view(0,505,.99)
  hall(t,0);machine(t,181,y);floor(-460,460,y,130,B if win else R)
  for j in range(4):marcher(106-83*j+min(75,u*8.8),y,t,j,win)
  gap=270-128*sm(t,36.15,39.15)+88*sm(t,38.81,39.38)
  jaw(181,y-gap,B if win else R)
  pivot=P(-44,657);handle=pivot+down(137+61*v,78)
  plate(-87,647,84,76,0x141d31);wire(pivot,handle,11);hub(pivot,18)
  beam(handle-10,handle+10,B if win else R,7)
  for j in [2,1,0]:
   X=-352-j*94+(312-j*3)*sm(t,29+j*.6,31.07+j*.9)-103*v
   end=handle-j*78
   X=ler(X,end.real-33,sm(t,30.63+j*.65,31.65+j*.86))
   p=k.sprint(X,727)
   target=end
   h=P(X-5*v,664+30*v);sh=h+down(166-53*v,37)
   fe=[P(X-28,724),P(X+17,724)]
   reach=handle if not j else P(X+55,635+47*v)
   arm=[sh+(reach-sh)*min(1,53.7/max(1,abs(reach-sh))),sh+43+21j]
   p=blendpose(p,(h,sh,fe,arm,[0,0]),sm(t,30.5+j*.76,31.35+j*.89))
   shadow(P(X,726));person(p,W,tilt=4)
  spark(handle,t-38.79,27,9,B)
 c.restore();dust(t,80*t,0xffccc1)
 for at in [.94,20,24.32,28.18,38.79]:flash(t,at,B if at>19 else R,.31)
