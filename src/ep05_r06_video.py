"""R06: continuous contact-constrained boxing and deterministic damped impact response.
2.5D stylized physics, not a full continuum solver. Every shard reconstructs the
same 3000-frame timeline from frame zero (seconds, 1080-design-space pixels)."""
from src import ep05_r05_video as old
from src.recovery_motion import *
from functools import lru_cache
import math
_original=old.boxing
FINAL=old.FINAL
CAPTIONS=old.CAPTIONS+[(6.8,8.2,'obsession','KEEP HITTING!'),(13.8,15.3,'obsession','AGAIN!'),(20.0,21.35,'obsession','BREAK IT!'),(32,33.05,'obsession','MORE POWER!'),(44.1,45,'obsession','FASTER!')]
def boxing(name,day,t):
    # Time warp increases mean speed smoothly after 1.5s, never zero derivative.
    if name=='obsession':
        gain={1:.72,30:.88,100:.95,365:1.05}[day]
        t=t+gain*(t-1.5+1.5*math.exp(-t/1.5))
    elif name=='discipline':t*=1.16
    return _original(name,day,t)
old.boxing=boxing
old_fighter=old.fighter
def fighter(name,day,t):
    if day!=365 or t<48.4:return boxing(name,day,t-old.STARTS[DAYS.index(day)])
    if t<48.85:
        p=pose_blend(boxing(name,day,48.4-35.5)['world'],old.charge(name),smooth((t-48.4)/.45))
        return record(name,'CHARGE',p,gloves=True)
    return old_fighter(name,day,t)
old.fighter=fighter
# left-edge, center-y, width, height, material; based on the actual locked rig reach.
SPECS={
1:{'motivation':(262,1080,66,220,'bag'),'discipline':(600,1080,66,220,'bag'),'obsession':(943,1080,74,224,'bag')},
30:{'discipline':(575,1080,76,248,'bag'),'obsession':(900,1080,100,250,'metal')},
100:{'motivation':(260,1080,66,220,'bag'),'discipline':(560,1195,105,304,'concrete'),'obsession':(890,1195,110,304,'concrete')},
365:{'discipline':(536,1135,120,424,'concrete'),'obsession':(840,1135,122,424,'concrete')}}
def prop_state(day,t):return 'normal'
def width_at(p,y):
    return p['left']+p['swing']*((y-p['top'])/p['h'])+p['dent']*math.exp(-((y-p['hit_y'])/40)**2)
def fresh(spec):
    l,y,w,h,k=spec
    return dict(left=l,y=y,w=w,h=h,kind=k,top=y-h/2,swing=0.,v=0.,dent=0.,permanent=0.,damage=0.,hit_y=y,last=-1000,hit_x=l,energy=0.,pieces=[],broken=False,hit=False)
def constrain(a,k,x):
    # Solve locked-length arm in world coordinates, then project back.
    p=a['world'];shift=old.offset(a['name'],CURRENT_DAY)
    target=((x-CENTRES[a['name']]-shift)/.76,p['wrist_'+k][1])
    aim(p,k,target,-1)
    for j in ('elbow_'+k,'wrist_'+k):
        xx,yy=p[j];a['points'][j]=(CENTRES[a['name']]+shift+.76*xx,yy)
CURRENT_DAY=1
@lru_cache(maxsize=1)
def timeline():
    global CURRENT_DAY
    result=[];props={};prev_day=None;previous={}
    for n in range(3000):
        f=old.state(n);day=f['day'];CURRENT_DAY=day;t=f['t']
        if day!=prev_day:
            props={name:fresh(spec) for name,spec in SPECS[day].items()};previous={};prev_day=day
        events=[]
        for p in props.values():
            p['hit']=False
            # semi-implicit damped pendulum approximation; metal/concrete almost fixed
            k,c=(25,5) if p['kind']=='bag' else (160,18)
            p['v']+=(-k*p['swing']-c*p['v'])/60;p['swing']+=p['v']/60
            p['dent']=p['permanent']+(p['dent']-p['permanent'])*.72
        for a in f['actors']:
            name=a['name'];p=props.get(name)
            if not p or not a.get('gloves') or a['state'] in ('RETURN','PHONE','TURN','LEAVE'):continue
            k=max(SIDES,key=lambda k:a['points']['wrist_'+k][0])
            x,y=a['points']['wrist_'+k];y-=224;tip=x+13
            surface=width_at(p,y)
            key=(name,k);v=(tip-previous.get(key,tip))*60;previous[key]=tip
            overlap=tip-surface
            contact=overlap>=-4 and p['top']+8<y<p['top']+p['h']-8 and not p['broken']
            # Trigger sound/VFX once on contact. No arbitrary cycle hit if glove misses.
            if contact and v>15 and n-p['last']>=7:
                strength=min(1.7,max(.45,v/850))*(1+.28*(day>=100)+.35*(day==365))
                p['last']=n;p['hit']=True;p['hit_y']=y;p['hit_x']=surface;p['energy']=strength
                p['v']+=strength*(175 if p['kind']=='bag' else 20)
                p['dent']=max(p['dent'],min(32,overlap+9+8*strength))
                p['damage']+=strength*(.8 if name=='obsession' else .3)
                if p['kind']!='bag':p['permanent']=min(24,p['damage']*.82)
                events.append(dict(name=name,kind=p['kind'],strength=strength,frame=n,x=surface,y=y,breakage=False))
                if p['kind']!='bag' and name=='obsession' and day!=365 and p['damage']>8:
                    p['pieces'].append((n,p['hit_x'],y,min(1.8,strength)))
                    p['pieces']=p['pieces'][-18:]
            if contact:
                # keep glove outside deformed surface, not penetrating the material
                p['dent']=max(p['dent'],min(33,max(0,overlap)+p['permanent']))
                limit=width_at(p,y)-13
                if x>limit:constrain(a,k,limit)
            a['impact']=p['hit']
        if day==365 and n==round(FINAL*60):
            for name in ('discipline','obsession'):
                p=props[name];p['broken']=True;p['last']=n;p['hit_y']=1107;p['hit_x']=p['left'];p['energy']=2.2;p['pieces'].append((n,p['left'],1107,3.3))
                events.append(dict(name=name,kind='concrete',strength=2.2,frame=n,x=p['left'],y=1107,breakage=True))
        f['events']=events
        f['props']={name:{**p,'pieces':list(p['pieces'])} for name,p in props.items()}
        result.append(f)
    return result
def state(n):return timeline()[n]
