"""Stage plans for a tracked, camera-projected set. All design units are metres.
Coordinates of the plans use the 270x480 viewfinder. F000 = frame 1 in Blender.
"""
import numpy as np
from math import sin,cos,radians
import cv2 as cv
W,H=1080,1920
S=8; nx=W//S; ny=H//S
gx,gy=np.meshgrid(np.arange(nx+1,dtype='f')*8,np.arange(ny+1,dtype='f')*8)
X,Y=gx/4,gy/4
x,y=X[:-1,:-1]+1,Y[:-1,:-1]+1
GRID=np.arange((nx+1)*(ny+1),dtype=np.int32).reshape(ny+1,nx+1)
faces=np.stack((GRID[1:,:-1],GRID[1:,1:],GRID[:-1,1:],GRID[:-1,:-1]),axis=2)
def cam(n):
 # Lens / position / Euler (world Z up). Piecewise solves, no tween across an edit.
 a,b,f0,f1,p,q,u,v=next(v for v in [
 (0,11,29,29,(0,-10,1.64),(0,-9.95,1.64),(90,0,0),(90,0,0)),
 (11,35,47,49,(0,-2.8,1.57),(0,-2.7,1.56),(91,0,0),(91,0,0)),
 (35,53,31,26,(-.2,-10,1.65),(1,-12.2,1.9),(90,0,-2),(94,0,-4)),
 (53,68,44,45,(0,-2.9,1.55),(.03,-2.9,1.55),(90,0,0),(90,0,0)),
 (68,85,27,27,(1,-11.4,1.8),(-1.8,-11.3,1.77),(91,0,-3),(91,0,46)),
 (85,117,40,42,(-.1,-3.2,1.5),(-.14,-3.14,1.49),(92,0,1),(92,0,1)),
 (117,161,20,24,(6,-12,2),(5,-10,2),(96,0,32),(96,0,30)),
 (161,184,35,36,(0,-3,1.48),(0,-2.95,1.47),(91,0,0),(91,0,0)),
 (184,199,29,38,(0,-6,1.6),(0,1,1.48),(92,0,0),(95,0,0)),
 (199,248,21,23,(-.5,-4,1.7),(.11,-2.66,1.63),(91,-1,1),(94,-2,3)),
 (248,262,24,29,(1,-3,3),(.7,-2.3,2.8),(59,4,24),(59,3,19)),
 (262,366,19,21,(0,-4,2),(0,-3.1,2.2),(92,0,0),(94,0,0)),
 (366,413,24,26,(5,-3,1.62),(4.88,-2.9,1.67),(87,0,52),(87,0,51)),
 (413,432,19,19,(-2,2,4),(-2,2,4),(40,0,209),(40,0,209)),
 (432,445,33,33,(1,-2,1.51),(1,-2,1.51),(86,0,24),(86,0,24)),
 (445,475,27,29,(-3,-9,1.65),(-2.42,-8.1,1.62),(87,0,-8),(89,0,-5)),
 (475,505,20,20,(2,-2,1.61),(1.26,-1.63,1.68),(94,0,22),(95,0,18)),
 (505,531,19,20,(0,7,1.44),(0,6.75,1.44),(89,0,180),(89,0,180)),
 (531,548,24,24,(-3,1,1.53),(-2.6,1.27,1.5),(87,0,-43),(87,0,-40)),
 (548,564,24,24,(2,5,1.62),(1.85,5.18,1.62),(79,0,24),(79,0,24)),
 (564,581,24,24,(3,3,1.55),(3.4,3.3,1.54),(80,0,54),(80,0,49)),
 (581,599,22,22,(-4,6,1.56),(-3.9,5.75,1.55),(87,0,225),(87,0,225))] if v[0]<=n<v[1])
 t=(n-a)/max(b-a-1,1)
 if a==35:t=min(1,max(0,(n-37)/5))
 if a==68:t=min(1,max(0,(n-69)/9))
 if a==184:t=min(1,(n-184)/9)
 return f0+t*(f1-f0),np.array(p)*(1-t)+np.array(q)*t,np.radians(np.array(u)*(1-t)+np.array(v)*t)
def scene(n,ids,pix):
 t=np.zeros((ny,nx),'int16');d=np.zeros_like(t,'f');names=['']
 # Each chart is a separate object. d is depth along the optical axis, sampled at face centers.
 def put(name,cond,z):
  names.append(name);t[cond]=len(names)-1
  d[cond]=np.broadcast_to(np.asarray(z,dtype='f'),d.shape)[cond]
 def box(name,l,h,r,b,z):
  put(name,(x>=l)&(x<r)&(y>=h)&(y<b),z)
 def poly(name,p,z):
  m=np.zeros_like(t,dtype='uint8')
  cv.fillPoly(m,[np.int32(np.array(p)/2)],1)
  put(name,m>0,z)
 def arch(name,l,h,r,b,z,bulge=.4):
  m=((x-(l+r)*.5)/((r-l)*.5))**2+((y-(h+b)*.5)/((b-h)*.5))**2
  put(name,m<1,z-bulge*np.sqrt(np.clip(1-m,0,1)))
 def floor(name,h,eye=2,limit=22):
  put(name,y>h,np.minimum(limit,eye*190/np.maximum(y-h+9,1)))
 def room(left=55,right=214,top=142,bot=268,apex=211,far=12):
  put('Concrete • back',x>0,far)
  put('Soffit • roof',y<top,far*(apex-top)/np.maximum(apex-y,1))
  put('Slab • screed',y>bot,far*(bot-apex)/np.maximum(y-apex,1))
  xl=135-(135-left)*np.maximum(1,np.maximum((y-apex)/(bot-apex),(apex-y)/(apex-top)))
  xr=135+(right-135)*np.maximum(1,np.maximum((y-apex)/(bot-apex),(apex-y)/(apex-top)))
  put('Wall • left',x<xl,far*(135-left)/np.maximum(135-x,1))
  put('Wall • right',x>xr,far*(right-135)/np.maximum(x-135,1))
 def vehicle(name,l,h,r,b,z,sgn=1):
  axis=(x-l)/(r-l);D=z+sgn*1.3*(axis-.5)
  poly(name+' • shell',[(l,h+(b-h)*.4),(l+(r-l)*.14,h+(b-h)*.19),(l+(r-l)*.31,h),(r-(r-l)*.24,h),(r,h+(b-h)*.49),(r-3,b-10),(l+8,b)],D-.28*np.sin(np.pi*axis))
  poly(name+' • glass',[(l+.18*(r-l),h+.27*(b-h)),(l+.33*(r-l),h+2),(r-.3*(r-l),h+1),(r-.14*(r-l),h+.27*(b-h))],D+.13*(y-h)/(b-h))
  arch(name+' • tyre',r-.22*(r-l),b-.44*(b-h),r-.04*(r-l),b,D,.12)
 if n<11 or 35<=n<53 or 68<=n<85:
  put('Sky • horizon',x>0,62)
  put('Trees and neighbours',y>182,33-.035*abs(x-135))
  floor('Street • asphalt',253,2.1,18)
  box('Pavement',0,270,270,298,14-(y-270)*.15)
  if n<41:
   if n>=2:
    cx=149 if n!=2 else 161; w=75 if n!=2 else 58
    poly('Cottage • gables',[(cx-w,271),(cx-w,221),(cx-44,183),(cx-31,199),(cx+2,154),(cx+w,218),(cx+w,275)],17+.018*(x-cx))
    box('Cottage • porch',cx-14,221,cx+w,270,16+.021*(x-cx))
    arch('Cottage • arched sash',cx-64,222,cx-39,259,16.3,.1)
   if n in [39,40]:
    dy=13 if n==39 else 134
    poly('Villa • falling plinth',[(0,0),(270,0),(270,dy-22),(90,dy),(0,dy-58)],15-.014*y)
  elif n<=74:
   dx=max(0,n-69)**2*6
   box('Mansion • stone',dx+8,151,252+dx,268,16+.013*x)
   poly('Mansion • cornice',[(dx,156),(dx+32,124),(dx+238,129),(dx+256,155)],16+.009*x)
   for j in range(5):arch('Balcony '+str(j),dx+75+22*j,190,dx+93+22*j,238,15.7+.01*x,.13)
   if n<53:box('Lamp • cast iron',239,43,253,381,5.4)
  else:
   dx=min(n-78,0)*43
   box('Modern • timber',dx+32,214,dx+236,283,17+.012*x)
   box('Modern • cantilever',dx+20,160,dx+166,228,16+.008*x)
   box('Modern • curtain wall',dx+75,177,dx+151,262,16.4+.008*x)
 elif n<117 or 157<=n<199:
  put('Park • canopy',x>0,26)
  floor('Lawn and path',256,1.74,24)
  box('Tree • trunk',199,0,222,270,12)
  if n>=188:
   h=[45,170,148,122,110,99,97,96,94,94,94][n-188]
   put('Inside • moving lintel',y<h-.18*x,2.15+.001*x)
   box('Inside • post',0,0,29,408,2.1)
 elif n<157:
  put('Sky • orchid',x>0,60);floor('Road • double yellow',288,2.5,18)
  a=(n-117)/40
  top=153-16*a;corner=157-12*a
  poly('Workshop • ribbed west facade',[(27,top+23),(corner,top),(corner,289),(27,274)],12+.033*(corner-x))
  poly('Workshop • steel sash',[(corner,top),(269,top+48),(269,249),(corner,289)],12+.052*(x-corner))
  box('Roller • slats',43,191,107,278,12.1+.033*(corner-x)+.019*np.sin(y*1.68))
  box('Service door',112,224,134,281,12.06+.033*(corner-x))
  box('Utility pole',237,117,248,301,8.8)
 elif n<366:
  room(60,193,152,248,200,15)
  if n<338:
   put('Moss • damaged roof',y<143,np.minimum(d,4.0+.045*y+.1*np.sin(x*.25)))
   box('Roof • breach',96,90,169,140,9)
  if n<282:
   put('Debris • rust and rubble',y>251,np.maximum(1.7,d-.2-1.1*pix))
  if n<299:
   vehicle('Wreck A',-50,212,129,360,5.3,1)
  if 299<=n<307:vehicle('Wreck B',-7-(n-299)*9,211,153-(n-299)*16,317,6)
  if n<321:box('Motor block',173,231,234,291,6+.012*x-.009*y+.22*pix)
  if 248<=n<262:vehicle('Wreck • close',113,126,292,260,4.8)
  if n>=338:
   for j in range(3):box('Roof joist '+str(j),0,48+42*j,265,54+42*j,4+j*2)
  if n>=351:box('Pendant • linear',95,142,169,146,8)
 elif n<445:
  put('Outside • foliage',x>0,25)
  floor('Sidewalk',220,1.6,15)
  if n<413:
   put('Shutter • tracks',x>91-.08*y,5.8-.014*x+.012*np.sin(y*.85))
   box('Door • jamb',156,0,205,373,3)
   box('Door • smoke',205,0,270,480,2.45)
  elif n<432:
   put('Street',y<55+.49*x,11-.021*y)
   put('Door • reverse',x<.32*y-26,1.6)
  else:
   put('Shutter • remote',y<297+.34*x,3.6-.004*x+.013*np.sin(y*.53))
   box('Pier',167,0,240,366,2.8)
 elif n<475:
  f=(n-445)/29
  put('Bay • reveals',x>0,11)
  floor('Apron • concrete',226,2.1,9)
  vehicle('White • coupe',-34,205,92,274,9)
  vehicle('Graphite • rear',85,204,194,269,9)
  xl=1+8*f;xr=218+30*f
  h=269-77*f+(.073*f-.032)*x
  put('Animated shutter • lower rail',(y<h)&(x>=xl)&(x<=xr),7.4-f-.003*x+.009*np.sin((y-h)*.8))
  box('Right pier',xr,0,xr+14,280,6.68-f)
  box('Left pier',0,0,xl,289,7.35-f)
 elif n<505:
  room(91,234,157,259,215,11)
  o=(n-475)*.74
  vehicle('Graphite • three quarter',-67+o,227,169+o,444,3.35)
  poly('Airfoil',[(0,246),(106+o,251),(100+o,270),(0,261)],2.2+.005*x)
  for j in range(4):arch('Alloy '+str(j),12+16*j,223,28+16*j,239,6.1,.2)
  box('Rack',140,209,177,263,8.2)
  box('Table',194,234,269,254,6.8)
  arch('Task chair',196,220,228,272,6.2)
 elif n<531:
  room(24,240,136,247,198,11.9)
  box('Back shutter',68,164,215,245,11.5)
  vehicle('Graphite • nose',-113,220,115,407,3.1)
  vehicle('White • nose',148,225,344,393,3.05,-1)
  for j in (0,1):box('Strip '+str(j),34+109*j,150,99+109*j,155,7.2)
 elif n<548:
  room(90,241,106,269,194,8)
  poly('Rubber • lifting mat',[(0,293),(188,247),(270,303),(117,346)],5.5-.021*(y-270))
  for j in (0,1):
   box('Cage uprights '+str(j),148+j*61,148,155+j*61,286,4.9)
   for i in (0,1,2):arch('Olympic plate',138+60*j,175+29*i,162+60*j,197+29*i,4.8,.14)
  for j in range(4):
   for i in range(3):arch('Dumbbell',46+j*14,230+i*19,61+j*14,245+i*19,5.9,.17)
  vehicle('Nose',-112,344,77,490,2.5)
  box('Seat',239,224,270,349,3)
 elif n<564:
  room(80,239,72,218,147,7)
  poly('Bed • base',[(34,215),(155,197),(275,255),(274,320),(145,359),(48,283)],5.8-.019*(y-205))
  poly('Duvet • pearl',[(66,242),(185,214),(274,248),(274,299),(148,338),(62,282)],5.51-.018*(y-205)-.16*pix)
  for j in range(2):arch('Pillow',51+j*54,204-j*6,103+j*54,235-j*6,5.52,.15)
  box('Bed • headboard',42,187,164,203,6.2)
 elif n<581:
  room(49,147,73,280,154,7)
  for j in range(4):box('Glazing',127+37*j,0,154+37*j,213-9*j,6.3-.014*x)
  poly('Desk • top',[(16,241),(149,218),(218,244),(69,276)],4.95-.022*(y-218))
  box('Monitor • ultrawide',69,165,146,225,4.5-.002*x)
  for i in [0,1]:box('Monitor speaker',34+121*i,196,54+121*i,238,4.49)
  arch('Chair • back',188,175,239,274,3.21,.33)
  arch('Chair • seat',146,248,226,286,3.02,.14)
  box('Leg',60,274,69,367,3.58)
 else:
  room(102,230,144,264,210,12)
  box('Window wall',0,95,139,227,4.5+.033*x)
  vehicle('Graphite • hero',123,206,260,297,6.82)
  box('Desk • final',0,205,77,280,5.3)
  poly('Bench',[(0,351),(123,307),(143,336),(0,398)],2.3-.01*(y-305))
  for i in (0,1):arch('Free weights',48+i*73,410,83+i*73,479,1.42,.09)
 for tag,name in enumerate(['Jacket • head','Jacket • arms and torso','Jacket • legs','Partner • head','Partner • polo','Partner • legs','Dialogue'],1):
  z0=2.36 if tag<=3 else 2.48
  if 262<=n<366 or 445<=n<475 or 505<=n<531:z0=6.0
  if 581<=n:z0=3.65
  if tag==7:z0=.62
  put(name,ids==tag,z0-.053*(tag%3)-.036*pix)
 # clamp the floor at macro angles 
 return t,np.clip(d,.51,80),names
