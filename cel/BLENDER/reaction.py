import iris, wave, numpy as np
with wave.open(str(ROOT/'STORY_SYSTEM/voice/04.wav')) as w:
 voice=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
 unit=w.getframerate()//30
def reaction():
 f=F-1
 x,y,a,z=tween(f,[(0,(451,214,.067,.88)),(17,(446,206,.019,.97)),(37,(450,208,0,1)),(59,(455,200,-.018,1.07))])
 part('Corridor',art('Hall',iris.corridor,blur=3))
 part('Coat',art('Coat',iris.bust));setp('Coat',0,2*sin(f*.12),3)
 part('Pose',None);setp('Pose',x,y,10,a,z)
 for n,d,b in [('Iris',iris.head,0),('Fringe',iris.bob,4)]:
  part(n,art(n,d),'Pose');setp(n,-450,-208+(2*sin(f*.14) if b else 0),b)
 state='closed' if 9<=f<=11 else 'glance' if f<18 else 'open'
 flip('Look',art(state,iris.eyes,state),'Pose',-450,-208,1)
 i=f-3;v=voice[max(0,i*unit):max(0,(i+1)*unit)];rms=float(np.sqrt((v*v).mean())) if len(v)>0 else 0
 lip=0 if rms<.025 else 1 if rms<.052 else 3 if rms<.082 else 2
 flip('Lips',art('phon'+str(lip),iris.lips,lip),'Pose',-450,-208,2)
 setcam(480,270,1090-130*ease(f/40),0)
