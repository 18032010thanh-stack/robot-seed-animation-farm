import roof,lab
def compression():
 f=F-1;q=math.exp(-max(0,f-16)*.28)*sin((f-16)*1.8) if f>16 else 0
 x,y,r=tween(f,[(0,(372,136,-.02)),(12,(386,146,-.01)),(17,(423,213,-.23)),(29,(420,198,-.18)),(45,(413,188,-.07)),(68,(401,171,.01)),(89,(412,178,-.04))])
 phase='grit' if f<25 else 'still' if f<38 or f>76 else 'breath'
 part('Lab',art('Test hall',lab.chamber,3,blur=.7));part('HUD',art('Drawing',lab.diagram))
 flip('Meter',art('Level'+str(min(100,10+10*(f//2))),lab.loadmark,min(100,10+10*(f//2))),None,270,48+39*(1-ease(f/26)),5,0,.81)
 part('Tee',art('Tee',lab.suit));a=atan2(309-y,599-x)-atan2(121,186)
 setp('Tee',x,y,14,a,hypot(599-x,309-y)/222,1)
 part('HeadPivot',None);setp('HeadPivot',x,y,19,r,.80)
 part('Halo',art('white',nova.skull,'amber','curl'),'HeadPivot')
 flip('Angle',art(phase,lab.profile,phase),'HeadPivot',0,0,1)
 part('Sweat',art('Sweat',roof.drop),'HeadPivot')
 setp('Sweat',69,-58+.33*f,3,0,.42)
 for i in range(2):
  shoulder=(x+(86 if i else 58),y+75);wrist=(476 if i else 465,397 if i else 392)
  joint=solve(shoulder,wrist,76,-1);joint=(joint[0]*.18+(wrist[0]+shoulder[0])*.41,joint[1])
  for k,(u,v) in enumerate([(shoulder,joint),(joint,wrist)]):
   b='arm%d%d'%(i,k);part(b,art('lit'+str(k),nova.arm,'lilac',k));rot,mag=segment(u,v,75)
   setp(b,*u,9+7*i+k*.2,rot,.91,mag)
  b='Cuff'+str(i);part(b,art('Cuff',lab.sleeve));setp(b,*shoulder,10+7*i,segment(shoulder,joint,75)[0],1,1)
  b='Grip'+str(i);part(b,art('Grip',lab.palm));setp(b,*wrist,11+7*i)
 for i,(u,v) in enumerate([((590,313),(540,406)),((540,406),(634,402))]):
  b='trouser'+str(i);part(b,art(b,nova.leg,i));rot,mag=segment(u,v,133);setp(b,*u,12+i,rot,1,mag)
 part('Foot',art('Foot',nova.shoe));setp('Foot',635,396,11,.066,1.11,.84)
 for j in range(16):
  t=sat((f-15)/28);a=j*2.4
  b='Dust%02d'%j;part(b,art('fleck',city.shard,2))
  setp(b,530+cos(a)*155*t,408+30*t*sin(a)-104*(j%4+1)*t*(1-t),21,j+t*5,.36*sin(t*pi))
 u=ease((f-12)/66);w,h=tween(f,[(0,(743,243)),(12,(787,240)),(45,(960,270)),(89,(1310,248))])
 setcam(480+9*q,h+11*q,w,.013*q)
