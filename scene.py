"""Below the Wall timeline and contact poses. Positive Y is down."""
from math import pi, sin, cos
from wings import P, s, f, mix, pulse, unit, key, airborne

FPS=60
DURATION=38
FRAMES=FPS*DURATION
SAMPLES=(.62,1.56,2.7,3.35,5.8,7.48,8.78,10.8,12.85,14.52,16.3,18.8,20.76,22.88,24.26,25.9,27.24,30.25,33.56,36.9)
PIN=24.25

def hold(t,a,b,c,d):
 return s(t,a,b)*(1-s(t,c,d))

def hoist(t):
 return key(t,0,18,1.64,58,2.1,56,2.65,0,2.75,4,2.92,0,5.08,0,7.38,81,7.91,78,8.45,0,8.57,4,8.7,0,11.3,0,12.15,71,15.91,71,16.8,0,17.65,0,19.8,51,21.9,107,23.77,148,24.25,148,38,148)

def draw_end(t):
 # After locking, the rope is released. A free end sags but the shutter stays up.
 return P(-102-hoist(t)+29*s(t,25.94,27.33),-66+40*s(t,25.94,27.33))

def rod(a,b,length,direction):
 v=b-a
 return (a+b)/2+1j*direction*v/max(.001,abs(v))*max(0,length*length-(abs(v)/2)**2)**.5

def standing(x,y,t,face=1,walk=0,distance=0,crouch=0,lean=0,reach=0,wrist=None,back=None,look=0,scale=1):
 hip=P(x,y-62+31*crouch+1.7*walk*sin(pi*distance/29))
 sh=hip+P(face*(5+24*lean),-37+9*crouch)
 p=dict(hip=hip,shoulder=sh,head=sh+P(face*(3+look),-20+max(0,look*.24)))
 for n,b in enumerate(('front_','back_')):
  u=(distance/31+n)%2
  travel=17-u*31 if u<1 else -14-(u-1)*31+62*s(u,1,2)
  lift=0 if u<1 else 11*sin(pi*(u-1))**2
  ankle=P(x+face*mix(14-30*n,travel,walk),y-3-lift*walk)
  arm=sh+P(face*(7-16*n+19*walk*cos(pi*u)),49-5*walk)
  target=(wrist if n==0 else back)
  if target is not None:
   v=target-sh
   arm=mix(arm,sh+v*min(1,53.7/max(.001,abs(v))),reach)
  p[b+'knee']=rod(hip,ankle,34,-face)
  p[b+'ankle']=ankle;p[b+'toe']=ankle+face*10
  p[b+'elbow']=rod(sh,arm,27,face);p[b+'wrist']=arm
 if scale!=1:p={k:P(x,y)+(v-P(x,y))*scale for k,v in p.items()}
 return p

def workers(t):
 end=draw_end(t)
 grip=max(hold(t,0,.52,2.29,2.67),hold(t,4.59,5.25,8.09,8.49),hold(t,16.82,17.53,25.73,26.16))
 l=hoist(t)
 lead_x=key(t,0,-136,1.64,-194,2.2,-190,2.66,-152,3.49,-154,4.7,-142,
          5.12,-137,7.65,-209,8.45,-148,9.05,-166,10.25,-156,11.6,-105,12.49,-77,15.68,-81,
          17.35,-139,19.8,-188,21.9,-246,23.77,-286,26.53,-286,27.05,-276,31.53,67,36.9,378,38,413)
 peer_x=key(t,0,-192,1.64,-249,2.66,-196,4.38,-204,7.66,-234,8.54,-188,11.4,-183,14.6,-190,17.65,-184,19.8,-234,21.9,-289,23.77,-331,26.94,-331,28.62,-300,33.04,51,37.8,405)
 last_x=key(t,0,-29,1.75,-27,2.16,-17,2.68,-43,4.2,-100,8.9,-236,15.6,-246,
           17.51,-248,19.8,-279,21.9,-332,23.77,-381,27.23,-381,29.34,-301,34.08,38,38,397)
 ready=hold(t,16.95,17.67,25.8,26.19)
 fall=hold(t,8.18,8.87,10.1,11.56)
 notice=hold(t,11.63,12.45,15.45,16.2)
 push=max(hold(t,0,.9,2.32,2.71),hold(t,5.08,5.66,8.22,8.56),ready)
 signal=hold(t,13,13.64,15.22,15.82)
 release=hold(t,25.68,25.95,26.28,26.7)
 walk=hold(t,26.78,27.44,36.87,37.8)
 lead=standing(lead_x,0,t,walk=max(walk,hold(t,10.38,10.75,12.1,12.45),hold(t,15.81,16.18,17.04,17.47),.66*push),
         distance=lead_x+136,crouch=max(.95*fall,1.19*notice,.65*push),lean=-.78*push+1.04*fall,
         reach=max(grip,fall,signal,release),wrist=P(-166,-7) if fall>.4 else (P(-28,-32) if notice>.2 else end),
         back=P(-131,-4) if fall>.4 else (P(-46,-40) if notice>.2 else end-10+5j),look=8*notice)
 peer=standing(peer_x,-6,t,walk=max(.64*push,hold(t,28.6,29.2,37.6,38)),distance=peer_x+203,
         crouch=.47*push,lean=-.61*push,wrist=end-43-4j,back=end-50+1j,reach=max(grip*.7,ready,hold(t,11.42,12.14,15.94,16.78)))
 last=standing(last_x,3,t,walk=max(.66*ready,hold(t,29.29,29.84,37.6,38),hold(t,2.3,3.13,9.1,10)),distance=last_x+60,
         crouch=.63*pulse(t,1.36,2.83)+.55*ready,lean=-.56*ready,reach=ready,wrist=end-101+7j,back=end-113+12j)
 return lead,peer,last

def flyer(t):
 # Map the established leg and wing rhythm into this descent.
 if t<3.66:
  x=key(t,0,-148,1.33,31,2.48,171,3.66,201)
  y=key(t,0,-492,1.33,-476,2.48,-343,3.66,-191)
 elif t<15.4:
  x=key(t,3.66,201,6.67,175,8.2,154,10.95,126,13.57,109,15.4,101)
  y=key(t,3.66,-191,6.67,-111,8.2,-87,10.95,-34,13.57,-20,15.4,0)
 else:x,y=key(t,15.4,101,17.87,79,24.82,79,27,91,30.4,136,34,319,38,529),0
 phase=cos(t*3.06+.66)
 g=standing(x,y,t,face=mix(-1,1,s(t,27.28,28.72)),
       crouch=.51*pulse(t,14.97,16.19)+.22*hold(t,19.1,20.3,24.48,25.78),
       lean=.2,walk=hold(t,29.6,30.43,37.6,38),
       distance=x-82,reach=max(.75*hold(t,17.2,18.25,22.77,23.66),hold(t,22.92,23.61,25.34,26.02)),
       wrist=P(45,-131),back=P(46,-108),look=4)
 # The original flight angles are used relative to this episode's center.
 a=airborne(19.28+min(t,15)*.8,2)
 origin=a['hip']
 target=P(x,y-63)
 airborne_pose={k:target+(v-origin)*(.88 if t>11 else 1.0) for k,v in a.items()}
 q=1-s(t,11.74,15.4)
 pose={k:mix(g[k],v,q) for k,v in airborne_pose.items()}
 spread=.87*(1-s(t,12.87,16.73))+.08*pulse(t,17.03,20.1)
 return pose,spread,phase

def camera(t):
 if t<1.66:return key(t,0,20,1.66,1),key(t,0,-326,1.66,-180),key(t,0,.8,1.66,.9)
 if t<4.67:return -50,-130,1.11
 if t<10.75:return -116,-102,1.18
 if t<16.95:return key(t,10.75,-94,13.31,-3,16.65,1),-139,1.21
 if t<28.79:return key(t,16.95,-13,21.82,-101,26.75,-116),-125,1.01
 return key(t,28.79,-26,33.38,131,37.98,364),-123,1.03
