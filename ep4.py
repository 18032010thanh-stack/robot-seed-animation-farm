from actors import *
duration=15
samples=[.1,.24,.46,1.2,3.5,4.65,5.2,5.31,5.45,5.56,6,7.22,8.94,9.13,9.4,9.68,9.84,10.1,11.96,12.22,12.48,12.72,12.85,14]
def draw(t):
 c=r.c
 rect(0,0,540,960,grad(0,0,0,960,0x050b17,0x193551,0x080d18))
 glow(P(245,420),350,B,.13)
 a=sat(t-4);w=sm(a)
 x=72*t+168*(a**3-.5*a**4+max(0,t-5))
 y=610
 u=ramp(t,9 if t<11 else 12,9.8 if t<11 else 12.8)
 h=4*u*(1-u)*81
 load=10*sum(arc(t,j-.16,j+.02)+arc(t,j+.79,j+1.02) for j in (9,12))
 p=blendpose(k.walk(x,y,x),r.gait(x,y,80,origin=364),w)
 hip,sh,f,b,l=p
 q=sin(pi*u)**2
 hip+=1j*(load-h);sh+=1j*(load-h)
 f=[ler(v-h*1j,hip+P(30,32) if i==0 else hip+P(-36,26),q) for i,v in enumerate(f)]
 b=[ler(v-h*1j+load*1j,sh+P(-39,23) if i==0 else sh+P(37,-21),q) for i,v in enumerate(b)]
 c.save();view(x+16,525,2.57)
 for i in range(int(x/50)-4,int(x/50)+5):
  line(P(i*50,360),P(i*50,y),.45,0xa3cdee,.15)
  line(P(i*50,y-6),P(i*50,y),1,B,.55)
 floor(-300,3800,y,112)
 for j in (9,12):
  v=240*j-756+96
  plate(v-11,y-34,22,34,0x9f4223)
  line(P(v-10,y-34),P(v+10,y-34),3,A)
  for i in range(3):line(P(v-9,y-26+9*i),P(v+8,y-31+9*i),2,A)
 shadow(P(x,y),29,.65-h*.006)
 person((hip,sh,f,b,l),band=B,scarf=True)
 c.restore()
 r.txt('WALK' if t<4 else 'RUN' if t<8 else 'JUMP',270,185,.95,24,5)
 for i in range(3):rect(195+i*51,219,46,3,B if i==(0 if t<4 else 1 if t<8 else 2) else 0x3a495b)
