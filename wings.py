"""The Price of Fitting In. All choreography in final playback seconds."""
from math import sin,cos,pi,tau,exp
import run
P=complex
DURATION=38
FPS=60
FRAMES=FPS*DURATION
STILLS=[19.12,19.28,19.43,19.65,19.87,20.14,20.48,20.8,21.08,21.4,21.79,22.1,22.57,23.23,24,24.8,25.8,26.9,27.7,29.2,31.54,31.94,32.61,35.5]
RED=0xff1d37
WHITE=0xf2f5fa
INK=0x07080a
CUT=[.88,5.75,20,32.9]
def mix(a,b,q):return a+(b-a)*q
def f(t,a=0,b=1):return max(0,min(1,(t-a)/(b-a)))
def s(t,a=0,b=1):
 q=f(t,a,b);return q*q*(3-2*q)
def pulse(t,a,b):return sin(pi*f(t,a,b))
def key(t,*pairs):
 for j in range(2,len(pairs),2):
  if t<=pairs[j]:return mix(pairs[j-1],pairs[j+1],s(t,pairs[j-2],pairs[j]))
 return pairs[-1]
def unit(a):return P(cos(a),sin(a))
def belt(t):
 return 250*s(t,1.54,4.91)+66*s(t,16.81,19.17)+434*s(t,20.96,27.62)+250*s(t,33.46,36.93)
LIFT=19.28
def glide(t):
 a=t-LIFT
 # Continue the last stride's horizontal velocity and bank clear of the wall.
 x=21.2+34.8*(1-exp(-240*a/34.8))-108*s(a,0,3.21)
 x+=max(0,a-4)**2*20
 if a>8:x=268+160*(a-8)
 y=-110*a-104*(1-exp(-5*a)*(1+4*a))-14*sin(3.06*a)
 y=mix(y,-814-13*(a-6.5)-5*sin(2.35*a),s(a,5.64,7.83))
 return P(x,y)
def center(t,i):
 if i==2:
  if t>=LIFT:return glide(t)
  q=max(0,t-18.35)
  return P(belt(t)-500+240*(q*q/.3 if q<.15 else q-.075),0)
 if i>=3:
  delay=(i-3)*.64
  v=t-delay
  return P(belt(min(t,31.54+delay))-250*i+45*s(v,31.54,33.16)+360*s(v,36.52,39.91),-762*s(v,31.54,37.28)-12*sin((v-31.54)*3.06)*s(v,31.54,32.48))
 return P(belt(t)-250*i,0)
def bird(t):
 if t<11:
  return P(key(t,8.06,-490,9.59,-202,11,-202),key(t,8.06,-230,8.84,-152,9.59,-103,11,-103))
 if t<15.6:return P(key(t,11,-202,12.56,-71,14.12,86,15.6,284),key(t,11,-103,12.57,-414,14.47,-791,15.6,-832))
 return P(key(t,15.6,284,24,160,26,211,30,752,38,1820),-870+18*sin(t*2.3))
def camera(t):
 if t<1.92:return -11,-94,2.22
 if t<6.51:return key(t,1.92,22,4.34,48,6.5,-79),-110,1.18
 if t<11.33:return -231,-113,key(t,6.51,1.68,9.39,2.24)
 if t<15.22:
  p=bird(t);return min(p.real+33,150),p.imag-27,key(t,11.33,1.5,14.1,1.07)
 if t<18.31:return -255+55*s(t,16.81,18.31),-120,key(t,15.22,2.12,18.31,1.53)
 if t<20.93:
  p=center(t,2)
  return mix(key(t,18.31,-147,19.61,-27),p.real+25,s(t,19.46,20.93)),mix(-118,p.imag-98,s(t,19.22,20.93)),1.23+.09*s(t,19.46,20.93)
 if t<26.93:
  p=glide(t);return p.real+25,p.imag-98+9*sin((t-20.93)*3.06),1.32-.39*s(t,24.56,26.93)
 if t<30.18:
  p=glide(t);return p.real+25+14*s(t,26.93,27.88),p.imag-102,.93
 if t<33.21:return -11,-94-130*s(t,31.8,33.21),2.22-1.1*s(t,31.1,33.21)
 return key(t,33.21,-198,36.99,-521),key(t,33.21,-298,37.64,-382),key(t,33.21,.71,36.98,.394)
def flight_age(t,i):
 return t-(LIFT if i==2 else 31.54+.64*(i-3))

def airborne(t,i):
 # One power stroke per 2.05 s. Joint angles are measured from straight down.
 a=flight_age(t,i)
 cruise=s(a,4.88,7.93)
 phase=3.06*a+.66
 pump=sin(phase-.12)
 pitch=mix(24-7*pump+6*s(a,3.5,5),68+3*sin(phase),cruise)
 p=center(t,i)
 hip=p-1j*(66+1.5*pump)
 sh=hip+37*unit((pitch-90)*pi/180)
 head=sh+21*unit((pitch*.67-82)*pi/180)
 out=dict(hip=hip,shoulder=sh,head=head)
 def link(joint,theta,length):return joint+length*unit((90-theta)*pi/180)
 for n,b in enumerate(('front_','back_')):
  # A leading knee folds at the root of the stroke. Shins and feet trail.
  k=phase-.55*n
  lift=.5+.5*cos(k-.48)
  lag=.5+.5*cos(k-1.08)
  if n==1:
   thigh=16+37*lift
   shin=-51+26*lag
   thigh=mix(68,thigh,s(a,.09,.77))
   shin=mix(-12,shin,s(a,.035,.57))
  else:
   thigh=-24+28*lift
   shin=-69+30*lag
   thigh=mix(-19,thigh,s(a,.11,.89))
   shin=mix(-32,shin,s(a,.04,.83))
  thigh=mix(thigh,-61+21*n+6*sin(k),cruise)
  shin=mix(shin,-76+8*n+7*sin(k-.66),cruise)
  foot=shin+21+6*sin(k-1.32)-10*cruise
  knee=link(hip,thigh,34)
  ankle=link(knee,shin,34)
  out[b+'knee']=knee;out[b+'ankle']=ankle;out[b+'toe']=link(ankle,foot,10)
  if not n:
   shoulder=mix(-42-13*pump,-76+4*pump,cruise)
   forearm=mix(8-23*sin(k-.55),-56+7*sin(k-.55),cruise)
  else:
   shoulder=mix(3+16*pump,68+5*pump,cruise)
   forearm=mix(65+22*sin(k-.55),96+5*sin(k-.55),cruise)
  elbow=link(sh,shoulder,27)
  out[b+'elbow']=elbow;out[b+'wrist']=link(elbow,forearm,27)
 return out

def body(t,i):
 if i<2 or flight_age(t,i)<0:return grounded(t,i)
 a=flight_age(t,i)
 target=airborne(t,i)
 if a>=.32:return target
 # Hold the last support pose relative to the moving body, not a running cycle.
 takeoff=t-a
 last=grounded(takeoff,i)
 d=center(t,i)-center(takeoff,i)
 return {k:mix(last[k]+d,v,s(a,0,.32)) for k,v in target.items()}

def grounded(t,i):
 p=center(t,i);x=p.real
 start=19.1 if i==2 else 31.54+.64*(i-3)
 awaken=(s(t,6.88,8.1) if i==2 else s(t,18.5+i*.29,19.5+i*.29))
 bow=1-awaken
 reach=(s(t,6.92,8.55)*(1-s(t,11.3,12.6))) if i==2 else 0
 crane=s(t,10.92,11.62)*(1-s(t,16.75,17.54)) if i==2 else .6*awaken
 bend=(pulse(t,17.92,18.54) if i==2 else pulse(t,start-.59,start+.08) if i>=3 else pulse(t,CUT[i]-.2,CUT[i]+.57))
 # First recoil, buckle at the knees, then protect the injured shoulder.
 q=t-CUT[i] if i<2 else -1
 recoil=pulse(q,0,.29)
 pain=key(q,0,0,.15,.15,.49,1,.86,.89,1.9,.5,3.9,.16,5,.0)
 brace=s(q,.03,.33)*(1-s(q,1.55,3.7))
 hip=p+P(-6*pain+4*recoil,-67+23*pain+12*bend+sin(3*t+i)*1.1)
 tilt=.13*bow+.35*bend-.12*crane+.78*pain-.53*recoil+.041*sin(29*q)*pain
 sh=hip+37*unit(tilt-pi/2)
 j={'hip':hip,'shoulder':sh,'head':sh+P(3+6*bow-5*crane+6*pain-11*recoil,-20+6*bow+9*pain-6*recoil)}
 for n,b in enumerate(('front_','back_')):
  side=1-2*n
  foot=p+P(13*side,-3)
  ankle=foot
  toe=ankle+10
  hand=sh+P(side*6-7*bow,50)
  if not n:hand=mix(hand,P(-202,-103-24*crane),reach)
  else:hand+=P(-10,1)*reach
  if i<2:
   hand=mix(hand,sh+P(side*39,17),recoil)
   hand=mix(hand,sh+(P(-10,13) if not n else P(20,30)),brace)
  j[b+'ankle']=ankle;j[b+'toe']=toe;j[b+'wrist']=hand
  for base,end,L,d,label in ((hip,ankle,34,-1,'knee'),(sh,hand,27,1,'elbow')):
   v=end-base;j[b+label]=(base+end)/2+d*1j*v/max(abs(v),.01)*max(0,L**2-abs(v)**2/4)**.5
 if i==2 and 18.35<t<=LIFT+.00001:
  q=s(t,18.35,18.54)
  running=run.pose(x+189,p.imag,-189)
  j={k:mix(v,running[k],q) for k,v in j.items()}
 return j
