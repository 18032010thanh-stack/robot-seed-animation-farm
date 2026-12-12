# Executed inside the scene builder namespace. All curves are functions of shot time.
import roof,weather
cfg=json.loads((Path(args.config) if args.config else ROOT/'STORY_SYSTEM/story.json').read_text())
def item(tag,asset,draw,x,y,z,angle=0,sx=1,sy=None,*a):
 part(tag,art(asset,draw,*a));setp(tag,x,y,z,angle,sx,sy)
def garden(grow,px=721,py=475,z=31,s=.87):
 item('GroundShade','ground',roof.shadow,px+4,py,z-1,0,.67,.7)
 item('Pot','pot',roof.planter,px,py,z)
 root=py-85;u=ease(grow/.67)
 ang=mix(-.77,.03,u);l=mix(.67,1,u)*s
 item('Stem','stem',roof.stem,px,root,z+1,ang,s,l)
 def spot(f):return px+sin(ang)*149*l*f,root-cos(ang)*149*l*f
 for k in [-1,1]:
  x,y=spot(.45+.09*k)
  item('Leaf'+str(k),'leaf',roof.leaf,x,y,z+2,mix(1.03*k,-.3*k,u),k*s*.82,s*.85)
 a,b=spot(1)
 for j in range(12):
  scale=ease((grow-.28-.072*(j%4))/.49)
  rot=mix(-2.5,j*(2*pi/12)-pi,scale)
  item('Ray%d'%j,'Petal',roof.petal,a,b,z+3+j*.02,rot,(.15+.61*scale)*s,(.40+.64*scale)*s*(1 if j%2 else .83))
 item('Disk','Pollen',roof.core,a,b,z+4,0,s*mix(.35,1.05,ease(grow)))
 for j in range(12):
  t=sat((grow-.34-j%3*.06)/.56);w=j*2.4
  item('Pollen%d'%j,'flicker',roof.sparkle,a+102*t*cos(w),b+87*t*sin(w)-33*t,z+6,w+t,.68*sin(t*pi))
def episode():
 shot=args.shot;f=F-1;S=.49;ground=475;ix=332
 tt={'still':0,'touch':99,'conduct':180,'wilt':270,'release':375,'bloom':453,'walk':270}[shot]+f
 x=ix;y=ground-S*566
 tilt,look=-.07,23
 mood='calm';eye='open';feet=[(-60,548),(60,548)]
 left=(-72,281);right=(80,281)
 scale=1;dx,dy=450,215;orb=0;coll=0;focus=0;grow=0;head=1;spread=1;hand=True
 pan=0;rim=0
 if shot=='still':
  tilt,look=tween(f,[(0,(.13,12)),(24,(.075,18)),(39,(-.07,25)),(83,(-.14,29))])
  mood='startled' if f>=29 else 'calm';eye='shut' if 24<=f<=28 else ('half' if f<24 else 'open')
  right=tween(f,[(0,(70,281)),(36,(78,281)),(64,(112,242)),(98,(157,180))])
  zoom=ease(f/99);campos=(mix(390,374,zoom),mix(252,209,zoom),mix(836,440,zoom),-.027*zoom)
  scale=ease((f-28)/9)
 elif shot=='touch':
  tilt,look=-.14,29;mood='startled' if f<26 else 'calm'
  right=tween(f,[(0,(157,180)),(28,(189,68)),(43,(193,65)),(59,(184,88)),(80,(180,65))])
  dx,dy=tween(f,[(0,(450,215)),(35,(450,215)),(49,(450,204)),(62,(446,218)),(80,(442,201))])
  eye='shut' if 43<=f<=46 else 'open';focus=(f-33)/36
  campos=(400+13*ease(f/68),222-14*ease(f/60),315-63*ease(f/62),-.014)
 elif shot=='conduct':
  u=ease(f/64);right=tween(f,[(0,(180,65)),(27,(145,14)),(52,(90,-10)),(72,(136,3)),(89,(171,34))])
  left=tween(f,[(0,left),(45,(-204,174)),(89,(-125,230))])
  dx,dy=tween(f,[(0,(442,201)),(27,(418,170)),(52,(380,145)),(72,(413,152)),(89,(444,175))])
  tilt=-.14-.23*sin(u*pi);look=26;orb=ease(f/49);mood='joy' if f>31 else 'startled'
  campos=(mix(379,431,u),mix(221,247,u),mix(475,957,u),.072*sin(pi*u))
 elif shot in ('wilt','walk'):
  step=120;beat=20;count=4
  x,y,feet,v=weather.gait(f-9,ix,S,step,beat,count)
  right=tween(f,[(0,(171,34)),(22,(172,104)),(65,(162,95)),(97,(172,113))])
  left=(-99+29*v,273-11*v);tilt=mix(-.17,.25,ease((f-38)/47));look=30
  dx=x+112;dy=y+right[1]*S-27;orb=1
  mood='joy' if f<27 else 'worry';eye='shut' if 34<=f<=37 else 'open'
  u=ease(f/91);pan=77*u;campos=(mix(451,605,u),mix(277,319,u),mix(904,706,u),0)
  if shot=='walk':
   orb=0;scale=0;campos=(x+45,288,812,0)
   spread=1+.21*ease((f-20)/20);head=1.3-.30*ease((f-20)/20)
 elif shot in ('release','bloom'):
  x=ix+5*96*S;right=(172,113);left=(-113,265);tilt=.25;look=28;mood='worry';orb=1
  if shot=='release':
   right=tween(f,[(0,(172,113)),(38,(174,77)),(54,(177,87)),(77,(179,135))])
   coll=ease((f-7)/42);dx,dy=tween(f,[(0,(679,226)),(36,(679,203)),(58,(674,209))])
   fall=sat((f-58)/23);dy+=fall*fall*137;dx-=14*fall
   focus=(f-40)/27;scale=1+.36*coll
   campos=(634,242+34*fall,482-44*ease(f/73),.034*ease(f/70))
   if 40<=f<=56:eye='shut'
  else:
   coll=1;dx=660;dy=306+f*12;scale=1.36*(1-ease((f-1)/4));grow=ease((f-4)/55)
   right=tween(f,[(0,(179,135)),(33,(137,215)),(66,(78,280))])
   focus=(f-3)/27;tilt=mix(.25,-.05,grow);mood='startled' if f<31 else 'joy'
   eye='shut' if f in range(32,37) or f>=73 else 'open'
   u=ease((f-9)/59);campos=(mix(681,614,u),mix(340,290,u),mix(276,698,u),.028*(1-u))
 use=cfg['actor']
 part('Skyline',art('City',roof.skyline,cfg['seed'],blur=1.6));setp('Skyline',pan*.56+(campos[0]-480)*.14,0,-20)
 part('Terrace',art('Roof',roof.terrace,cfg['seed'],blur=.36));setp('Terrace',0,0,-4)
 item('Base','ground',roof.shadow,x,ground,1,0,.64,.47)
 hero(x,y,S,tilt,look,(mood,eye),[left,right],feet,**use,opened=(True,hand),head=head,spread=spread,footturn=(1,1))
 garden(grow)
 item('Beacon','key',lambda:roof.drop(True),dx,dy,45,0,scale)
 item('Glint','flicker',roof.sparkle,dx+3,dy-5,46,.08*tt,(.44+.18*sin(.14*tt))*scale)
 item('Wave','ripple',roof.hoop,dx,dy,47,.02*tt,sin(pi*sat(focus))*(.2+.6*sat(focus)),sin(pi*sat(focus))*(.17+.32*sat(focus)))
 speed=min(31,tt)-31
 if shot=='walk':speed=f
 for i in range(182):
  ax,ay,m,z=weather.storm(i,tt,speed,orb,dx,dy,coll)
  if z>.78 and abs(ax-x)<66 and abs(ay-y)<66:z=.2
  item('Water_%03d'%i,'drop',roof.drop,ax,ay,(4 if z<.78 else 38)+.002*i,-.11+orb*.33*sin(i+tt*.1),m,m*(1+2.9*(1-ease((tt-22)/9))))
 setcam(*campos)
