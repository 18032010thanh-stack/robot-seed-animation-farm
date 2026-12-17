"""EP05 R05 storyboard: original procedural Blender scene, not a video animation.
36 selected full-portrait frames. All environment, figures, typography, VFX are native Blender."""
import bpy, sys, math, random, os, json, argparse, time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from src.recovery_motion import *
from src.ep05 import boxing
from src.ep05_direction import depart,entry,phone_right,idle_right,final_pose,TURN_DURATION
from src.ep05_r05_geometry import shapes
from math import sin,cos,pi
P=argparse.ArgumentParser();P.add_argument('--out',type=Path,required=True);P.add_argument('--day',type=int,default=0);P.add_argument('--shots',default='');P.add_argument('--samples',type=int,default=8)
args=P.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out.mkdir(parents=True,exist_ok=True)
# Times are storyboard intent anchors. Full continuous animation is a later deliverable.
SHOTS=[
(1,0.6,'START','LET’S GO!'),(1,2.0,'JAB','ONE MORE.'),(1,3.5,'HIT','HARDER!'),(1,5.0,'PHONE','I’M TIRED.'),(1,5.6,'TURN',''),(1,6.5,'LEAVE',''),(1,9.0,'HIT','MORE!'),(1,12.2,'TEAR','NOT ENOUGH!'),(1,14.7,'SPILL',''),
(30,15.7,'UPGRADE','KEEP GOING.'),(30,17.5,'METAL','MORE!'),(30,19.0,'DENT','HARDER!'),(30,21.2,'CHAIN','BREAK IT!'),(30,22.0,'METALBREAK','NOT ENOUGH!'),(30,23.0,'GUARD','NO EXCUSES.'),(30,24.1,'METALBREAK','I WANT MORE!'),
(100,24.8,'RETURN','I’M BACK.'),(100,26.1,'TRY','ONE MORE TRY.'),(100,27.7,'CONCRETE','PUSH HARDER!'),(100,28.5,'PHONE','MAYBE TOMORROW.'),(100,29.1,'TURN',''),(100,30.0,'LEAVE',''),(100,31.5,'WALL','BREAK THE LIMIT!'),(100,33.4,'WALLBREAK','IS THAT ALL?!'),(100,35.0,'SHOCK','MORE!'),
(365,35.8,'ARRIVE','WHAT...?'),(365,37.3,'PILLAR','NO EXCUSES.'),(365,38.7,'PILLAR','MORE!'),(365,40.2,'CHARGE','NOT ENOUGH!'),(365,41.5,'WIND','NO LIMITS!'),(365,42.5,'WIND','BREAK THE LIMIT!'),(365,43.3,'CHARGE','NO LIMITS!'),(365,44.5,'WIND','MORE!'),(365,48.4,'CHARGE','ONE LAST STRIKE!'),(365,49.25,'RIFTWIDE','NO LIMITS!'),(365,49.7,'END','WHAT HAVE I DONE?')]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=args.samples;s.cycles.max_bounces=0;s.cycles.use_denoising=False
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.threads_mode='FIXED';s.render.threads=4
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.world=bpy.data.worlds.new('World')
bpy.ops.object.camera_add(location=(0,0,50));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=19.2;s.camera=cam
mats={}; font=bpy.data.fonts.load('assets/fonts/Oswald_700Bold.ttf')
def lin(v):
 v=max(0,min(255,v))/255;return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
def mat(c):
 c=tuple(int(max(0,min(255,v))) for v in c)
 if c not in mats:
  m=bpy.data.materials.new(str(c));m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*map(lin,c),1);o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);mats[c]=m
 return mats[c]
def mix(a,b,u):return tuple(int(x+(y-x)*u) for x,y in zip(a,b))
def pt(x,y,z):return ((x-540)*.01,(960-y)*.01,z)
def poly(q,c,z): 
 if len(q)<3:return
 V.append([pt(x,y,z) for x,y in q]);# Grade only scenery and equipment; retain white actors and isolated red accents.
 if z < -.15:
  l=.2126*c[0]+.7152*c[1]+.0722*c[2]
  scale=.64 if z<-1.5 else .84
  c=tuple(round((l*.87+v*.13)*scale) for v in c)
 C.append(tuple(c))
def rect(x,y,w,h,c,z):poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,z)
def ellipse(x,y,rx,ry,c,z,n=48):poly([(x+rx*cos(2*pi*i/n),y+ry*sin(2*pi*i/n)) for i in range(n)],c,z)
def line(a,b,w,c,z):
 x,y=a;X,Y=b;d=math.hypot(X-x,Y-y)
 if d<.001:return
 u=-(Y-y)*w/(2*d);v=(X-x)*w/(2*d);poly([(x+u,y+v),(X+u,Y+v),(X-u,Y-v),(x-u,y-v)],c,z)
def path(q,w,c,z):
 for a,b in zip(q,q[1:]):line(a,b,w,c,z)
def text(st,x,y,size,c,maxw=1000,z=4,exact=False):
 if not st:return
 cu=bpy.data.curves.new(st,'FONT');cu.body=st;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size*.01;cu.space_character=1.12
 ob=bpy.data.objects.new(st,cu);s.collection.objects.link(ob);ob.location=pt(x,y,z);cu.materials.append(mat(c));bpy.context.view_layer.update()
 # Match the original renderer's visible glyph height, not Blender's em-size.
 if ob.dimensions.y>0:
  k=(size*.01)/ob.dimensions.y;ob.scale.x=k;ob.scale.y=k
 bpy.context.view_layer.update()
 if (exact or ob.dimensions.x>maxw*.01) and ob.dimensions.x>0:ob.scale.x*=maxw*.01/ob.dimensions.x
def jagged(r,x,y,w,h,c,z):
 q=[(x+r.uniform(-w,w),y+r.uniform(-h,h)) for _ in range(7)];q.sort(key=lambda p:math.atan2(p[1]-y,p[0]-x));poly(q,c,z)
def gradient(top,mid,bottom):
 for i in range(160):
  y=i*12;u=y/1920
  c=mix(top,mid,u/.67) if u<.67 else mix(mid,bottom,(u-.67)/.33)
  rect(0,y,1080,12.1,c,-4)
def environment(day,r,mode):
 colors={1:((3,3,4),(35,36,39),(3,4,5)),30:((3,3,4),(34,35,37),(4,4,5)),100:((3,4,5),(35,38,41),(4,5,6)),365:((3,3,5),(38,39,44),(3,3,5))}
 gradient(*colors[day])
 # horizon fills screen, upper third intentionally quiet for counters
 ground=1347
 if day==1:
  # indoor boxing gym; steel truss, lit skylights, rear window wall and ring ropes
  for x in range(-40,1140,150):
   rect(x,600,118,400,(24,36,47),-3.8)
   rect(x+4,610,110,360,(40,58,73),-3.7)
   for y in range(630,970,42):rect(x+6,y,106,2,(51,72,83),-3.6)
   rect(x+54,610,4,360,(20,29,39),-3.5)
   rect(x+121,510,18,800,(24,30,39),-3.4)
  for y in (700,920):
   line((0,y),(1080,y),12,(27,32,40),-3.2)
  for x in (60,540,1020):
   line((x,600),(540,880),9,(23,29,38),-3.2)
   rect(x-34,735,68,10,(202,170,116),-3.1)
   for j in range(12):
    u=j/12;w=165*(1-u)+20;poly([(x-30*(1-u),745),(x+30*(1-u),745),(x+w,1330),(x-w,1330)],mix((25,28,32),(60,58,52),u),-3.15+j*.001)
  for y in (1160,1210,1260):line((0,y),(1080,y),5,(93,86,79),-2.9)
 elif day==30:
  # foundry: corrugated irregular walls, gantry crane, pipework, warning stripes
  for x in range(0,1080,24):rect(x,540,3,800,(56,47,43),-3.7)
  for x in (30,360,720,1040):
   rect(x,570,23,775,(30,31,36),-3.3);rect(x+4,570,5,775,(83,69,53),-3.2)
  for y in (720,930):
   rect(0,y,1080,30,(36,37,43),-3.3)
   for x in range(0,1080,108):line((x,y+30),(x+80,y+95),10,(36,37,43),-3.2)
  for x in (115,485,855):
   rect(x,785,110,300,(24,27,33),-3.5)
   for k in range(9):rect(x+7,800+k*29,96,12,(68+k*2,46+k,34),-3.4)
   rect(x+20,1085,70,10,(195,115,55),-3.1)
 elif day==100:
  for layer in range(3):
   for x in range(-50,1100,95-layer*18):
    h=r.randrange(70,220)+layer*35;y=1280-h
    c=[(34,48,56),(26,37,45),(19,26,33)][layer]
    rect(x,y,80-layer*8,h,c,-3.6+layer*.2)
    if layer==1:
     for j in range(3):rect(x+9+j*18,y+20,8,15,(65,79,78),-3.25)
  for x in (80,1030):
   line((x,1320),(x,780),11,(35,45,52),-2.9);line((x,790),(x+(-1 if x>500 else 1)*105,790),9,(35,45,52),-2.9)
  for i in range(230):
   x=r.randrange(1080);y=r.randrange(580,1340);line((x,y),(x-11,y+27),1.6,(90,116,126),-2.5)
  if mode in ('WALLBREAK','SHOCK'):
   path([(815,535),(750,641),(790,665),(660,810)],4,(177,204,216),-2.4)
 else:
  # red storm sky / rock quarry, split cloud corridor after punch
  for layer in range(3):
   q=[(-30,1346)]+[(x,1080+layer*55+r.randrange(-130,65)) for x in range(-30,1140,80)]+[(1110,1346)]
   poly(q,[(61,42,53),(43,33,44),(29,25,34)][layer],-3.5+layer*.2)
  # turbulent layered cloud silhouettes, not flat floating discs
  for i in range(17):
   x=r.randrange(-200,1150);y=r.randrange(630,1050);w=r.randrange(150,340);h=r.randrange(30,70)
   q=[(x-w,y)]+[(x-w+2*w*j/20,y-h*sin(pi*j/20)*(0.6+r.random()*.4)) for j in range(21)]+[(x+w,y+8)]
   poly(q,mix((70,40,50),(41,27,40),i/20),-3.35+i*.001)
  if mode in ('RIFT','RIFTWIDE','BLAST','END'):
   skytear=[(1030,550),(1002,625),(1040,672),(984,742),(1011,798),(963,875)]
   for k in range(12,0,-1):path(skytear,k*6,mix((68,39,49),(116,58,59),(12-k)/12),-2.8+(12-k)*.001)
   path(skytear,2,(180,102,91),-2.77)

 # floor band with perspective lines, texture and debris
 for i in range(50):rect(0,ground+i*12,1080,12.1,mix((59,58,62) if day==1 else (53,46,48),(7,9,13),i/49),-2.1)
 for x in range(-1000,2200,350):line((540+(x-540)*.17,ground),(x,1920),1.3,(47,43,47),-2)
 for y in (1372,1410,1465,1555,1710):line((0,y),(1080,y),1.5,(45,42,46),-1.99)
 for i in range(300):
  x=r.randrange(1080);y=r.randrange(1350,1810);line((x,y),(x+r.randrange(2,20),y),1,(56,50,52),-1.98)
 line((0,1347),(1080,1347),3,(93,88,87),-1.9)
 # quiet top vignette via dark bands already in gradient
def pose(name,day,t,mode):
 # Reuse rig and exact chain dimensions; stage positions independent of UI.
 impact=mode in ('HIT','TEAR','DENT','CHAIN','METALBREAK','CONCRETE','WALL','WALLBREAK','SHOCK','PILLAR','PILLARBREAK','RIFT','RIFTWIDE','BLAST','WIND')
 if name=='motivation':
  if day==30:return None
  if day==1 and t>7:return None
  if day==100 and mode not in ('RETURN','TRY','CONCRETE','PHONE','TURN','LEAVE'):return None
  if day==365:
   if mode not in ('ARRIVE','PILLAR','PILLARBREAK','CHARGE','WIND','RIFT','RIFTWIDE','BLAST','AFTERMATH','REGRET','END'):return None
   p=rest_pose(t)
   if mode in ('REGRET','END'):
    p=torso((-25,SOLE-145),.30)
    for k,dx in [('l',-42),('r',6)]:leg(p,k,(dx,SOLE))
    for k,dx in [('l',-30),('r',30)]:aim(p,k,add(p['head'],(dx,3)),1 if k=='l' else -1)
   else:
    for k in SIDES:aim(p,k,add(p['head'],(34 if k=='r' else 17,62)),1)
   a=record(name,'REGRET',p,gloves=False)
  elif mode in ('PHONE','TURN','LEAVE'):
   if mode=='PHONE':
    a=record(name,'PHONE',phone_right(),phone=True,head_yaw=0.,torso_yaw=0.,pelvis_yaw=0.,foot_yaw=0.,velocity=0.,turned=False)
   else:
    local=.40 if mode=='TURN' else 1.10
    p,heading=depart(local)
    a=record(name,mode,p,phone=True,**heading)
  elif mode=='RETURN':
   p,heading=entry(.35)
   a=record(name,'RETURN',p,gloves=False,**heading)
  else:
   tt=min((j/100 for j in range(1,300)),key=lambda q:abs((boxing(name,1,q)['phase']%1)-(.30 if mode in ('TRY','HIT','TEAR') else .07)))
   a=boxing(name,1,tt)
 else:
  # Direct exact key pose at each storyboard anchor, not a sampled final timeline.
  if mode in ('START','UPGRADE','ARRIVE','AFTERMATH','REGRET','END'):
   p=torso((0,SOLE-157),.025)
   for k,dx in [('l',-29),('r',27)]:leg(p,k,(dx,SOLE))
   for k in SIDES:aim(p,k,add(p['shoulder_'+k],(35,112)),1)
   if mode in ('START','UPGRADE','ARRIVE'):
    for k in SIDES:aim(p,k,add(p['shoulder_'+k],(43,-21 if k=='r' else -12)),-1)
   a=record(name,'READY',p,gloves=True)
  else:
   # search exact contact phase from recovered motion evaluator
   phase_time=min((j/100 for j in range(1,300)),key=lambda q:abs((boxing(name,day,q)['phase']%1)-(.30 if impact else .07)))
   a=boxing(name,day,phase_time)
 if name in ('obsession','discipline') and day==365 and ((name=='obsession' and mode in ('RIFT','RIFTWIDE','BLAST','END')) or (name=='discipline' and mode in ('PILLARBREAK','RIFTWIDE','END'))):
  p=final_pose(name,mode!='END')
  a=record(name,'FINAL STRIKE' if mode!='END' else 'RECOVERED GUARD',p,gloves=True,impact=mode!='END')
 if name in ('obsession','discipline') and day==365 and mode in ('CHARGE','WIND'):
  p=torso((-7,SOLE-140),-.15)
  for k,dx in [('l',-58),('r',30)]:leg(p,k,(dx,SOLE))
  aim(p,'r',add(p['shoulder_r'],(-78,22)),1);aim(p,'l',add(p['shoulder_l'],(64,20)),-1)
  a=record(name,'CHARGE',p,gloves=True)
 for key in ('head_yaw','torso_yaw','pelvis_yaw','foot_yaw','velocity'):
  a.setdefault(key,0.)
 a.setdefault('turned',False)
 # actor positions leave a clear strike lane on right
 dx={'motivation':-40,'discipline':-80,'obsession':-105}[name]
 if day==365 and name=='obsession':dx=-165
 if day==365 and name=='discipline':dx=-120
 if day==1:dx={'motivation':-45,'discipline':-45,'obsession':-65}[name]
 for k,(x,y) in a['points'].items():a['points'][k]=(x+dx,y)
 if a['phone']['visible']:
  x,y=a['phone']['center'];a['phone']['center']=(x+dx,y)
 return a
def bag(x,y,kind,broken,r,hit,settled=False):
 # bags are actual mesh pieces with rim, stitching, shading, chains
 w,h={'bag':(66,200),'heavy':(86,248),'metal':(92,248),'concrete':(112,280),'pillar':(132,430)}[kind]
 col={'bag':(114,56,48),'heavy':(98,69,52),'metal':(82,98,108),'concrete':(100,105,104),'pillar':(92,88,96)}[kind]
 top=y-h/2;left=x-w/2;z=-.8
 if kind in ('bag','heavy','metal'):
  for j in range(12):
   yy=top-18-j*14;xx=x+(0 if not broken else j*2);ellipse(xx,yy,6,10,(133,130,127),z,16);ellipse(xx,yy,3,6,(35,37,42),z+.01,16)
 else:
  top=y-h/2
 if broken and kind in ('concrete','pillar','metal'):
  for i in range(22):
   xx=x+r.uniform(-32,160);yy=(1332-r.uniform(0,45) if settled else y+r.uniform(-h*.5,h*.48));jagged(r,xx,yy,r.uniform(8,26),r.uniform(8,30),mix(col,(185,170,154),r.random()*.35),z+.1)
  poly([(left,top+h*.65),(left+w*.25,top+h*.51),(left+w*.55,top+h*.73),(left+w,top+h*.59),(left+w,top+h),(left,top+h)],col,z)
 else:
  for i in range(15):
   xx=left+i*w/15;shade=.6+.4*sin(pi*(i+.5)/15)
   rect(xx,top,w/15+.4,h,mix((19,22,25),col,shade),z+i*.0001)
  if kind in ('bag','heavy','metal'):
   ellipse(x,top,w/2,12,mix(col,(180,170,155),.3),z+.03);ellipse(x,top+h,w/2,10,mix(col,(30,30,35),.4),z+.03)
  else:
   poly([(left,top),(left+19,top-18),(left+w+19,top-18),(left+w,top)],mix(col,(195,190,179),.25),z+.03)
   poly([(left+w,top),(left+w+19,top-18),(left+w+19,top+h-18),(left+w,top+h)],mix(col,(20,24,29),.45),z+.03)
   for yy in range(int(top+30),int(top+h),44):line((left,yy),(left+w,yy),2,(72,75,79),z+.04)
  for yy in (top+18,top+h-20):line((left+4,yy),(left+w-4,yy),3,mix(col,(205,179,152),.4),z+.04)
  if hit or broken:
   q=[(left,y-30),(x-8,y-8),(x-27,y+13),(x+9,y+31),(x+1,y+62)];path(q,6,(25,22,25),z+.06);path(q,2,(190,127,82),z+.07)
  if broken:
   for i in range(65):
    xx=x+r.uniform(-15,110);yy=y+r.uniform(-30,155);ellipse(xx,yy,r.uniform(1,5),r.uniform(1,4),(179,143,98),z+.1,8)
def fx(x,y,r,level):
 if level==1:
  for i in range(16):
   a=r.uniform(-1.4,1.4);d=r.uniform(20,95);line((x+cos(a)*d,y+sin(a)*d),(x+cos(a)*(d+20),y+sin(a)*(d+20)),2,(218,198,175),1.2)
 elif level>=2:
  col=(191,200,207) if level==2 else (237,226,221)
  for i in range(3):
   dx=i*45;rx=16+i*20;ry=54+i*50
   q=[(x+dx+rx*cos(a*pi/40),y+ry*sin(a*pi/40)) for a in range(-19,20)]
   path(q,7-i*.8,mix((53,55,66),col,1-i*.12),-.15+i*.001)
  for i in range(33):
   a=r.uniform(-1.25,1.25);d=r.uniform(12,190)
   line((x+cos(a)*d,y+sin(a)*d),(x+cos(a)*(d+r.uniform(6,35)),y+sin(a)*(d+22)),r.uniform(1,3),mix(col,(255,235,215),r.random()),1.3)
def rift(r,wide,blast):
 cx=925;cy=1055;h=620 if wide else 420
 q=[(cx+r.uniform(-42,42),cy-h/2+i*h/12) for i in range(13)]
 # graded luminous corona; dark tear core and hot jagged rim
 for k in range(15,0,-1):path(q,2+k*4,mix((51,44,46),(235,150,145),(15-k)/15),1.0+(15-k)*.0001)
 path(q,14,(16,14,19),1.04)
 for offset in (-8,8):path([(x+offset,y) for x,y in q],4,(255,188,133),1.05)
 path(q,3,(255,243,220),1.08)
 for i in range(1,12,2):
  X,Y=q[i];q2=[(X,Y),(X+r.choice([-1,1])*r.uniform(25,85),Y-25),(X+r.uniform(-170,90),Y-r.uniform(50,110))];path(q2,3,(245,145,129),1.06)
 for i in range(120 if blast else 52):
  x=r.uniform(650,1100);y=r.uniform(750,1460);jagged(r,x,y,r.uniform(2,12),r.uniform(2,12),(r.randrange(75,144),68,72),1.1)
def draw(index,day,t,mode,caption):
 global V,C
 V=[];C=[]
 for ob in list(s.objects):
  if ob!=cam:bpy.data.objects.remove(ob,do_unlink=True)
 r=random.Random(730+day);environment(day,r,mode);r=random.Random(7000+index)
 actors=[a for name in NAMES if (a:=pose(name,day,t,mode))]
 for a in actors:
  p=a['points'];x=(p['ankle_l'][0]+p['ankle_r'][0])/2
  ellipse(x,1348,45,8,(15,17,23),-.9)
 # gear is in front of actors' fists; based on actual wrist during a punch
 # fixed freestanding steel rig; top support connects every chain to ground.
 for bx,top in [(315,818)]+([(640,795),(995,818)] if day==1 else [(605,775),(965,775)] if day==30 else []):
  xx=bx+47 if bx<980 else bx-48
  rect(xx-6,top-28,12,1347-(top-28),(67,68,72),-1.45)
  line((xx,top-23),(bx,top-23),10,(77,78,80),-1.44)
  line((bx,top-23),(bx,top+2),6,(90,91,94),-1.44)
  rect(xx-28,1339,56,8,(75,76,79),-1.43)
 bag(315,1088,'bag',False,random.Random(501),False)
 for a in actors:
  name=a['name'];p=a['points'];x=p['pelvis'][0];y=1088
  if name=='motivation':continue
  if name=='obsession' and day==365:continue
  if name=='motivation' and day==100 and mode!='TRY' and mode!='CONCRETE':continue
  kind='bag' if day==1 else ('heavy' if name=='discipline' else 'metal') if day==30 else 'concrete' if day==100 else 'pillar'
  broken=(name=='obsession' and ((day==1 and t>=12.2) or (day==30 and t>=22) or (day==100 and t>=33.4))) or (name=='discipline' and day==365 and t>=49.25)
  active=max(['wrist_l','wrist_r'],key=lambda k:p[k][0]);wx,wy=p[active];impact=a.get('impact',False)
  bx=({1:640,30:605,100:608,365:604}[day] if name=='discipline' else {1:995,30:965,100:955}[day])
  bag(bx,1132 if kind=='pillar' else 1207 if kind=='concrete' else y,kind,broken,random.Random(592+day+(0 if name=='discipline' else 1)),(name=='obsession' and mode in ('DENT','CHAIN','TEAR','WALLBREAK','SHOCK')),settled=mode in ('AFTERMATH','REGRET','END','CHARGE','WIND'))
  if impact and name=='obsession':fx(wx+12,wy-224,r,2 if day==100 else 1)
 for pts,c,z in shapes(dict(actors=actors,day=day)):poly([(x,y-224) for x,y in pts],c,z)
 for a in actors:
  p=a['points'];f=cos(a['foot_yaw']);hx,hy=p['head'];hy-=224
  # tiny profile notch on a spherical head; not eyes or a new face design.
  if abs(cos(a['head_yaw']))>.18:
   ellipse(hx+cos(a['head_yaw'])*32,hy+4,7,5,(242,242,242),.345,16)


 for a in actors:
  if a['phone']['visible']:
   x,y=a['points']['wrist_r'];x+=cos(a['torso_yaw'])*7;y-=234;rect(x-12,y-22,26,44,(28,35,44),.42);rect(x-9,y-18,20,32,(93,157,178),.43)
 if day==365:
  a=next(a for a in actors if a['name']=='obsession');p=a['points'];w=max([p['wrist_l'],p['wrist_r']],key=lambda q:q[0])
  if mode in ('WIND','RIFT','RIFTWIDE','BLAST'):fx(w[0],w[1]-224,r,3)
  if mode in ('RIFT','RIFTWIDE','BLAST','END'):
   rift(random.Random(1773),mode not in ('RIFT','END'),mode=='BLAST')
   if mode in ('RIFTWIDE','BLAST'):
    for j in range(3):
     yy=1050;cx=920;rx=70+j*40;ry=95+j*48
     q=[(cx+rx*cos(a*pi/40),yy+ry*sin(a*pi/40)) for a in range(22,59)]
     path(q,3,mix((88,83,84),(218,213,210),1-j/3),-.12+j*.001)
    for j in range(22):
     x=r.uniform(860,1040);y=r.uniform(690,1380);jagged(r,x,y,r.uniform(5,22),r.uniform(5,25),(107,77,76),.92)
  if mode in ('PILLARBREAK','RIFT','RIFTWIDE','BLAST','AFTERMATH','REGRET','END'):
   cr=random.Random(151)
   for j in range(9):
    x=760+j*26;y=1350;q=[(x,y),(x+cr.randrange(-60,60),1400),(x+cr.randrange(-100,100),1500+cr.randrange(5,180))];path(q,3,(126,69,67),-.7);path(q,1,(36,24,31),-.69)
 # screen UI keeps counter and skill separated.
 text('W I L L F O R G E',540,125,24,(185,185,187),258,exact=True)
 text('DAY '+str(day),540,252,96,(244,242,238),{1:310,30:400,100:475,365:478}[day],exact=True)
 for i,name in enumerate(NAMES):
  x=180+i*360;col=(224,79,89) if i==2 else (208,210,216)
  text(name.upper(),x,404,33,col,[243,231,226][i],exact=True)
  base={1:[0,0,0],30:[5,1450,5310],100:[5,4932,18239],365:[8,17130,65249]}[day][i]
  start={1:0,30:15.5,100:24.5,365:35.5}[day];active_t=min(t,49.25) if day==365 and i in (1,2) else t;count=base+round((active_t-start)*([1.2,1.5,2.5][i])) if i else (min(5,int(t*1.2)) if day==1 else min(8,5+int(max(0,min(t,28)-25))) if day==100 else base)
  text(f'{count:,}',x,482,60,(255,215,216) if i==2 else (241,241,239),295)
  label= ('QUIT' if day==30 or mode in ('LEAVE','TURN') else ('REGRET' if mode in ('REGRET','END') else 'RETURNED') if day==365 else 'BOXING') if i==0 else ('HEAVY BAG' if day==30 else 'CONCRETE' if day==100 else 'PILLAR' if day==365 else 'JAB / CROSS') if i==1 else ('FAST COMBO' if day==1 else 'STEEL' if day==30 else 'SHOCKWAVE' if day==100 else 'BEYOND LIMIT')
  text(label,x,553,25,col,300)
 if caption:
  who='motivation' if mode in ('START','PHONE','RETURN','TRY','ARRIVE','REGRET','END') else 'discipline' if caption in ('ONE MORE.','KEEP GOING.','NO EXCUSES.') else 'obsession'
  a=next((a for a in actors if a['name']==who),None);x=a['points']['head'][0] if a else 540;x=max(180,min(900,x));y=840
  text(caption,x,y,42 if who=='obsession' else 36,(255,142,128) if who=='obsession' else (240,239,233),335)
 
 # single mesh per panel
 verts=[];faces=[]
 for p in V:
  n=len(verts);verts.extend(p);faces.append(tuple(range(n,n+len(p))))
 mesh=bpy.data.meshes.new('Original environment and rig meshes');mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new('EP05 scene',mesh);s.collection.objects.link(ob)
 cs=list(dict.fromkeys(C));lookup={c:i for i,c in enumerate(cs)}
 for c in cs:mesh.materials.append(mat(c))
 for f,c in zip(mesh.polygons,C):f.material_index=lookup[c]
 s['shot']=index;s['storyboard_seconds']=t;s['day']=day;s['action']=mode
 f=args.out/f'{index:02d}_DAY{day:03d}_{t:05.1f}_{mode}.png';s.render.filepath=str(f.resolve());bpy.ops.render.render(write_still=True)
 print('STORYBOARD_RENDER',index,day,t,mode,flush=True)
 return dict(index=index,day=day,time=t,action=mode,caption=caption,file=f.name,actors=[{k:a[k] for k in ('name','state','head_yaw','torso_yaw','pelvis_yaw','foot_yaw','velocity')} for a in actors])
shotids={int(x) for x in args.shots.split(',') if x}
rows=[]
for i,(d,t,mode,caption) in enumerate(SHOTS,1):
 if (args.day and d!=args.day) or (shotids and i not in shotids):continue
 rows.append(draw(i,d,t,mode,caption))
(args.out/'manifest.json').write_text(json.dumps(dict(engine='Blender Cycles',version=bpy.app.version_string,width=540,height=960,shots=rows),indent=2))
