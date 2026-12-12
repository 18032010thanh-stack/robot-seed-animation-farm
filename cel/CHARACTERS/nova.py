from ink import *
def skull(theme='ember',tuft='curl'):
 p=Pad((-100,-134,200,236),5)
 fill,shadow,rim={'ember':(['e0cece','bab8ca','b3b5c5'],'928ead','ffb564'),'steel':(['eccdb4','949eab','939cab'],'656b86','ffb557'),'lilac':(['fff4d9','d7d6ef','b5b4d6'],'8786b5','ffd380'),'night':(['c6eeff','9aaecd','8893bd'],'666492','84ecff')}[theme]
 p.el(0,0,90,89,p.grad((-75,-55,60,59),[shadow,'9b94b2' if theme=='ember' else shadow]))
 # Intersect two circles analytically in paint space
 c=p.c;c.save();c.scale(1,.989);c.arc(0,0,89,0,2*pi);c.clip();c.scale(1,1/.989)
 p.el(-17,-18,89,91,p.grad((-46,-48,39,53),fill))
 p.glow(-44,-46,93,89,'ffdfc12d');p.glow(-59,8,50,76,'ffc28033')
 p.line([-64,62,(-107,16,-91,-91,6,-87),(29,-87,42,-78,56,-69)],rim+'98',8)
 p.line([-72,51,(-113,-18,-64,-94,9,-86),(31,-85,38,-79,45,-77)],rim,3.7)
 c.restore();p.el(0,0,90,89,None,'100c1c',5.5);p.el(0,0,89.4,88.6,None,'21192e',3.1)
 if tuft=='curl':
  q=[0,-87,(-5,-121,26,-128,31,-108),(33,-96,17,-94,13,-102)]
  p.line(q,'140e21',9.3);p.line(q,'291d31',6.6)
 elif tuft=='leaf':
  p.path([0,-87,(-1,-107,6,-120,30,-119),(25,-102,17,-95,0,-87)],'6ce0d4',ink,4)
  p.line([1,-88,(-10,-109,-23,-100,-22,-110)],ink,5)
 p.el(1,-85,2,2,'946144aa')
 return p
def face(mood='calm',eyes='open',yaw=0):
 p=Pad((-84,-58,168,129),5)
 for i in (-1,1):
  x=i*30+yaw;y=-3
  a={'stern':-i*.17,'startled':i*.16,'worry':i*.27,'grit':-i*.31}.get(mood,0)
  c=p.c;c.save();c.translate(x,y);c.rotate(a)
  p.line([-14,-23,(-6,-24,7,-24,15,-22)],ink,5.3)
  if eyes=='shut':p.line([-13,3,(-5,8,3,8,11,3)],ink,4.6)
  elif eyes=='half':
   p.el(-1,4,8,10,ink);p.line([-11,-2,(10,-2)],ink,5)
   p.path([-13,-11,(12,-11),(12,-4),(-13,-4)],None,None)
  elif eyes=='tight':p.line([-9*i,-8,(8*i,0),(-9*i,7)],ink,4)
  else:
   p.el(0,2,9.4,13.5,ink);p.el(2,-3,2.3,3.1,'ffeede')
  c.restore()
 c=p.c;c.save();c.translate(yaw,0)
 if mood in ('smile','joy'):p.line([-14,34,(-4,41,5,40,14,34)],ink,4.1)
 elif mood=='startled' or mood=='speak':
  p.el(0,33,8,10,'3e1834',ink,3.2);p.el(0,38,5,2,'dc8581')
 elif mood=='grit':
  p.box(-12,28,24,10,'f5f5ff',ink,3);p.line([-11,33,(10,33)],ink,1.1)
  for j in [-6,0,6]:p.line([j,29,(j,37)],ink,1)
 elif mood=='worry':p.line([-9,36,(0,29,7,31,11,35)],ink,4)
 else:p.line([-9,34,(9,34)],ink,4.4)
 c.restore();return p
def torso(theme='ember',suit=False):
 p=Pad((-94,58,188,232),4)
 a,b,d={'ember':('ddc8bf','ada8bd','78768e'),'steel':('e3c4ad','969fab','60647a'),'lilac':('fff2d1','e0dff2','9595b7'),'night':('bbe7f4','95acd1','555c85')}[theme]
 q=[-30,63,(-27,98,-26,101,-55,106),(-102,111,-68,144,-63,177),(-56,209,-58,243,-65,267),(-21,275,23,275,57,273),(53,207,61,183,72,141),(77,110,63,117,37,102),(26,98,29,83,30,65),'Z']
 p.path(q,p.grad((-69,105,34,161),[a,b,b]),ink,4.7)
 p.path([54,114,(81,123),(50,186,42,232,45,271),(56,271),(53,204,64,180,73,140),(75,122,64,119,54,114)],d+'c9',None)
 p.path([-28,72,(26,71),(28,102),(-29,96)],d+'a1',None)
 p.line([-74,118,(-64,102,-21,112,-28,86)],'ffb556bd',2.1)
 p.line([-51,117,(-34,117,-31,119,-24,121)],d,2.1);p.line([0,125,(9,120,17,120,28,120)],d,2)
 for i in [-1,1]:
  p.line([i*8,175,(i*25,183,i*43,177,i*50,168)],d+'b4',1.9)
  p.line([i*28,231,(i*35,254,i*36,262,i*36,270)],d+'86',1.6)
  for j in [0,10]:p.line([i*30,193+j,(i*44,198+j)],d+'73',1.2)
 p.line([-1,149,(-3,179)],d+'88',1.6);p.line([-4,243,(0,248),(3,244)],d,2)
 if suit:
  p.path([-30,97,(0,111,13,107,31,99),(71,117),(70,147),(-71,141),(-77,116),'Z'],'222740',ink,3)
  p.path([-4,115,(8,119),(1,125),(-1,135),(-8,124),'Z'],'ffba5e',None)
 return p
