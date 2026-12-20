"""The Price of Fitting In. All choreography in final playback seconds."""
from math import sin,cos,pi,tau,exp
import run
P=complex
DURATION=38
FPS=60
FRAMES=FPS*DURATION
STILLS=[.15,.9,1.42,3.95,5.79,7.5,9.9,11.78,13.18,14.8,15.7,17.9,18.75,19.95,21.4,23,25.5,26.8,28.91,30.42,31.95,33.25,34.5,36.96]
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
def glide(t):
 # Takeoff at the end of the planted stride. Move away from the wall on the upstroke.
 a=max(0,t-19.1)
 x=key(t,19.1,-22.17075108701476,19.72,27,22.7,-62,24.5,-42,26.8,111,30,631,38,1750)
 y=key(t,19.1,0,20.35,-225,21.24,-231,22.81,-467,23.4,-482,24.97,-708,26.9,-816,30,-840,38,-923)
 return P(x+50*a*exp(-a*8),y+11*sin(a*4.9)*s(a,0,1))
def center(t,i):
 if i==2:
  if t>=19.1:return glide(t)
  q=max(0,t-18.35)
  return P(belt(t)-500+240*(q*q/.3 if q<.15 else q-.075),0)
 if i>=3:
  delay=(i-3)*.64
  v=t-delay
  return P(belt(min(t,31.54+delay))-250*i+45*s(v,31.54,33.16)+360*s(v,36.52,39.91),-735*s(v,31.54,36.99)-27*sin((v-31.54)*4.3)*s(v,31.54,32.48))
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
 if t<20.93:return key(t,18.31,-147,19.61,-27),key(t,18.31,-117,19.15,-118,20.93,-249),1.23
 if t<26.93:
  p=glide(t);return p.real+25,p.imag-120,1.32-.31*s(t,24.56,26.93)
 if t<30.18:
  p=glide(t);return p.real+39,p.imag-106,.93
 if t<33.21:return -11,-94-130*s(t,31.8,33.21),2.22-1.1*s(t,31.1,33.21)
 return key(t,33.21,-198,36.99,-521),key(t,33.21,-298,37.64,-382),key(t,33.21,.71,36.98,.394)
def body(t,i):
 p=center(t,i);x=p.real
 start=19.1 if i==2 else 31.54+.64*(i-3)
 air=s(t,start-.01,start+.49) if i>=2 else 0
 awaken=(s(t,6.88,8.1) if i==2 else s(t,18.5+i*.29,19.5+i*.29))
 bow=1-awaken
 reach=(s(t,6.92,8.55)*(1-s(t,11.3,12.6))) if i==2 else 0
 crane=s(t,10.92,11.62)*(1-s(t,16.75,17.54)) if i==2 else .6*awaken
 bend=(pulse(t,17.92,18.54) if i==2 else pulse(t,start-.59,start+.08) if i>=3 else pulse(t,CUT[i]-.2,CUT[i]+.57))
 hip=p+P(0,-67+12*bend+sin(3*t+i)*1.1)
 tilt=.13*bow+.35*bend-.12*crane+.66*air
 sh=hip+37*unit(tilt-pi/2)
 j={'hip':hip,'shoulder':sh,'head':sh+P(3+6*bow-5*crane+9*air,-20+6*bow)}
 for n,b in enumerate(('front_','back_')):
  side=1-2*n
  foot=p+P(13*side,-3)
  ankle=mix(foot,hip+P(-32+17*side-10*cos(4*t+n),42+8*side+6*sin(4*t+n)),air)
  toe=ankle+10*unit(air*1.02)
  hand=sh+P(side*6-7*bow,50)
  hand=mix(hand,sh+P(-43,24+side*10),air)
  if not n:hand=mix(hand,P(-202,-103-24*crane),reach)
  else:hand+=P(-10,1)*reach
  j[b+'ankle']=ankle;j[b+'toe']=toe;j[b+'wrist']=hand
  for base,end,L,d,label in ((hip,ankle,34,-1,'knee'),(sh,hand,27,1,'elbow')):
   v=end-base;j[b+label]=(base+end)/2+d*1j*v/max(abs(v),.01)*max(0,L**2-abs(v)**2/4)**.5
 if i==2 and 18.35<t<19.67:
  q=s(t,18.35,18.54)*(1-s(t,19.11,19.67))
  running=run.pose(x+189,p.imag,-189)
  j={k:mix(v,running[k],q) for k,v in j.items()}
 return j
