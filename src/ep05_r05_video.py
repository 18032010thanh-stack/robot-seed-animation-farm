"""Continuous timeline for approved R05 (60fps). Independent of renderer."""
from src.recovery_motion import *
from src.ep05_direction import *
from src.ep05 import boxing, phase
STARTS=(0.,15.5,24.5,35.5)
FINAL=49.25
DAYS=(1,30,100,365)
# The repetition functions use variable cadence continuously, never burst/idle loops.
def chapter(t):return DAYS[max(i for i,x in enumerate(STARTS) if t>=x)]
def offset(name,day):
 return ({'motivation':-45,'discipline':-45,'obsession':-65} if day==1 else {'motivation':-40,'discipline':-120 if day==365 else -80,'obsession':-165 if day==365 else -105})[name]
def finish(a,name,day):
 for k in ('head_yaw','torso_yaw','pelvis_yaw','foot_yaw','velocity'):a.setdefault(k,0.)
 a.setdefault('turned',False)
 d=offset(name,day)
 a['points']={k:(x+d,y) for k,(x,y) in a['points'].items()}
 if a['phone']['visible']:
  x,y=a['phone']['center'];a['phone']['center']=(x+d,y)
 return a
def guard():
 p=torso((0,SOLE-150),.08)
 for k,dx in [('l',-33),('r',30)]:leg(p,k,(dx,SOLE))
 for k in SIDES:aim(p,k,add(p['shoulder_'+k],(47,-20)),-1)
 return p
def charge(name):
 p=torso((-7,SOLE-140),-.15)
 for k,dx in [('l',-58),('r',30)]:leg(p,k,(dx,SOLE))
 aim(p,'r',add(p['shoulder_r'],(-78,22)),1);aim(p,'l',add(p['shoulder_l'],(64,20)),-1)
 return p
def regret():
 p=torso((-25,SOLE-145),.30)
 for k,dx in [('l',-42),('r',6)]:leg(p,k,(dx,SOLE))
 for k,dx in [('l',-30),('r',30)]:aim(p,k,add(p['head'],(dx,3)),1 if k=='l' else -1)
 return p
def motivation(day,t):
 n='motivation'
 if day==30:return None
 if day==1:
  if t<4.65:return boxing(n,1,t)
  if t<5.2:
   p=pose_blend(boxing(n,1,4.65)['world'],phone_right(),smooth((t-4.65)/.55))
   return record(n,'PHONE',p,phone=t>=4.85,gloves=t<4.85)
  if t<7.15:
   p,h=depart(t-5.2);return record(n,'TURN' if t<5.92 else 'LEAVE',p,phone=True,**h)
  return None
 if day==100:
  if t<25.55:
   local=t-24.5;p,h=entry(local)
   # walk from outside screen and blend to guard once reaching lane
   p={k:(x-55,y) for k,(x,y) in p.items()}
   if local>.8:p=pose_blend(p,guard(),smooth((local-.8)/.25))
   return record(n,'RETURN',p,gloves=local>.8,**h)
  if t<27.9:return boxing(n,1,t-25.55)
  if t<28.7:
   p=pose_blend(boxing(n,1,2.35)['world'],phone_right(),smooth((t-27.9)/.8))
   return record(n,'PHONE',p,phone=t>=28.15,gloves=t<28.15)
  if t<30.65:
   p,h=depart(t-28.7);return record(n,'TURN' if t<29.42 else 'LEAVE',p,phone=True,**h)
  return None
 # return for the ending, then witness both final strikes and react.
 if t<36.6:
  p,h=entry(t-35.5);p={k:(x-60,y) for k,(x,y) in p.items()}
  if t>36.3:p=pose_blend(p,idle_right(),smooth((t-36.3)/.3))
  return record(n,'RETURN',p,**h)
 p=idle_right()
 for k in SIDES:aim(p,k,add(p['head'],(35 if k=='r' else 17,64)),1)
 if t>=FINAL:p=pose_blend(p,regret(),smooth((t-FINAL)/.30))
 return record(n,'REGRET' if t>=FINAL+.12 else 'WATCH',p)
def fighter(name,day,t):
 local=t-STARTS[DAYS.index(day)]
 if day!=365:return boxing(name,day,local)
 if t<47.65:return boxing(name,day,local)
 if t<48.85:
  a=boxing(name,day,47.65-35.5)['world']
  p=pose_blend(a,charge(name),smooth((t-47.65)/.75))
  return record(name,'CHARGE',p,gloves=True)
 if t<FINAL:
  p=pose_blend(charge(name),final_pose(name),smooth((t-48.85)/(FINAL-48.85)))
  return record(name,'STRIKE',p,gloves=True,impact=t>=49.18)
 p=pose_blend(final_pose(name),final_pose(name,False),smooth((t-FINAL)/.42))
 return record(name,'RECOVERY',p,gloves=True,impact=t<49.34)
def state(n):
 t=n/60;day=chapter(t);local=t-STARTS[DAYS.index(day)]
 actors=[finish(a,name,day) for name in NAMES if (a:=motivation(day,t) if name=='motivation' else fighter(name,day,t))]
 base={1:(0,0,0),30:(5,1450,5310),100:(5,4932,18239),365:(8,17130,65249)}[day]
 counters={}
 for i,name in enumerate(NAMES):
  if i==0:counters[name]=min(5,int(t*1.2)) if day==1 else min(8,5+max(0,int((min(t,27.9)-25.55)*1.3))) if day==100 else base[i]
  else:
   dt=min(local,47.65-35.5) if day==365 else local
   q=boxing(name,day,dt)['phase'];counters[name]=base[i]+int(q)+(1 if day==365 and t>=FINAL else 0)
 return dict(n=n,t=t,day=day,local=local,actors=actors,counters=counters)
CAPTIONS=[(.5,2.0,'motivation','LET’S GO!'),(2.6,4.3,'obsession','HARDER!'),(4.9,5.7,'motivation','I’M TIRED.'),(8.8,10.4,'obsession','MORE!'),(11.9,13.8,'obsession','NOT ENOUGH!'),(16,17.6,'discipline','KEEP GOING.'),(18.3,20,'obsession','HARDER!'),(21.4,23.5,'obsession','NOT ENOUGH!'),(24.8,25.6,'motivation','I’M BACK.'),(25.8,27.3,'motivation','ONE MORE TRY.'),(28.0,28.9,'motivation','MAYBE TOMORROW.'),(30.7,32,'obsession','BREAK THE LIMIT!'),(33.1,35,'obsession','IS THAT ALL?!'),(36,37.4,'motivation','WHAT...?'),(38.2,39.7,'discipline','NO EXCUSES.'),(40.4,41.8,'obsession','NOT ENOUGH!'),(42.6,44.1,'obsession','MORE!'),(45,46.7,'obsession','NO LIMITS!'),(47.7,49.18,'obsession','ONE LAST STRIKE!'),(49.25,50,'motivation','WHAT HAVE I DONE?')]
def prop_state(day,t):
 return ('torn' if t>=12.2 else 'normal') if day==1 else ('broken' if t>=22 else 'dent' if t>=19 else 'normal') if day==30 else ('broken' if t>=33.4 else 'normal') if day==100 else ('broken' if t>=FINAL else 'normal')
