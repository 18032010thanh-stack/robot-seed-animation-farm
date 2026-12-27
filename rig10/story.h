#include "acting.h"
void kidface(D x,D y,D z,int d,D eye,D look,D mood,D lids=1,D angle=0){
 tr(x,y,angle,z*d,z);
 tr(0,196,0,1.44);Model::torso(false,17+int(24*eye));pop();
 R(-69,84,139,53,22,0x137afb,3);curve(-54,106,-36,145,48,142,63,107,4,ink);
 for(int i:{-1,1})line(16*i+19,130,18*i+16,165,4,0xa8e2ff);
 child(T,eye,look,lids,mood,eye*.81);pop();
}
Body stand(D x,D y,D z,int d,int role,D m,D gy,D gaze=.68,D nod=0,D lower=0,D tilt=0){
 ground({x,y+16*z},z);
 Body b={{x,y-(150-lower)*z},tilt,d,z,role==1};
 b.legs({x-d*33*z,y},{x+d*33*z,y});
 if(role<=1)b.drawBody(T,m,gaze,gy,nod);
 else dress(b,role,T,m,gaze,gy,nod);
 return b;
}
void hold(Body b,int role,int i,D dx,D dy,D op=.12,D ang=1.21,int mode=0){
 tr(b.hip.x,b.hip.y,0,b.d*b.z,b.z);
 P q=b.shoulder(i);q={(q.x-b.hip.x)*b.d/b.z,(q.y-b.hip.y)/b.z};
 hinge(q,q+P{dx,dy},kit(role),op,ang,mode,i);
 pop();
}
void idle(Body b,int role){
 hold(b,role,-1,-12,129,.22,1.61);
 hold(b,role,1,11,129,.17,1.3);
}
void applaud(D x,D y,D z,int d,int role,D excitement){
 D cycle=.5+.5*cos(15*T+x),w=excitement;
 Body b=stand(x,y,z,d,role,.35+.55*w,-.09,.63,.05*cycle*w,8*cycle*w);
 for(int i:{-1,1})hold(b,role,i,i*(14-w*(22+19*cycle)),127-122*w,.36+.44*w,1.52-w*2.91);
}
void gloss(D x,D y,D a,D r){
 for(int i=0;i<3;i++){D b=a+.36*(i-1);line(x+cos(b)*r,y+sin(b)*r,x+cos(b)*(r+16+11*(i==1)),y+sin(b)*(r+16+11*(i==1)),4.2,amber);}
}
void cart(D x,D y,D angle,D spin,bool pie){
 tr(x,y,angle);R(-108,-172,216,21,8,0xd5495d,3);R(-107,-169,214,7,4,0xffb74c,1.6);
 for(int i:{-1,1}){
 D u=81*i;R(u-7,-153,14,126,5,0xd38147,2.5);R(u-7,-62,14,18,4,amber,2);
 tr(u,-23,spin);e(0,0,24,24,0x36417a,3);e(0,0,17,17,lav,2);
 for(int i=0;i<3;i++)line(0,0,15*cos(2.094*i),15*sin(2.094*i),4,0x536aa5);
 e(0,0,6,6,amber,2);pop();}
 R(-100,-54,200,12,4,red,2);R(-112,-216,12,59,5,teal,3);R(-153,-218,51,15,6,teal,2);
 if(pie)platter(0,-190,0,1,2);pop();
}
void littleball(D x,D y,D size=1){
 tr(x,y,x*.036,size);e(0,0,28,28,0xe64748,2.6);
 curve(-27,-6,-9,8,10,10,26,-6,8,0xffe9ae);
 oval(-6,-12,9,4,-.3,wh);pop();
}
void cone(D x,D y,D z){
 tr(x,y,0,z);
 e(0,0,39,7,ink,0,ink,.22);R(-32,-13,64,12,4,0xf6702c,2);
 M(-23,-14);L(-6,-74);L(6,-74);L(23,-14);closep();paintPath(0xfa5e1d,2.4);
 M(-16,-38);L(-12,-53);L(12,-53);L(16,-38);closep();paintPath(wh,1.5);pop();
}
void table(D x,D y){
 tr(x,y);for(int i:{-1,1})R(i*87-10,0,20,165,6,coffee,3);
 R(-128,-5,256,23,8,0xbf7145,3);R(-126,-4,252,8,3,0xffcf73);pop();
}
void flame(D x,D y,D z){
 tr(x,y,0,z);for(int i=0;i<4;i++){D a=i*.77+T*4;
 oval(sin(a)*31,i*11,3,8,.3*sin(a),0x7cceff,1.6,teal);}pop();
}
void reaction(D t,D z,D look,D mood){
 draw(load("cache/p.png"),-4,-4,968,548);
 for(int i=0;i<19;i++){D a=i*PI/9.5,r=350+40*cos(t*26+i);line(475+cos(a)*r,264+sin(a)*r,475+680*cos(a),264+680*sin(a),5,wh,.5);}
 kidface(413,275,z,1,.93,look,mood);
}
void morning(int f){
 if(f<42)return;
 if(f<100){
  reaction(T,1.84+.29*sm(T,1.7,2.45),-.61,-.78);
  if(f>57)words(752,125,"Ôi, chiếc bánh!",244,2.32,-1);
  R(0,0,960,540,0,wh,0,ink,sm(T,3.79,4));
 }else if(f<181){
  D x=-73+422*sm(T,4,6.14),w=sm(T,4,4.26)-sm(T,5.83,6.26);
  setpiece('k');
  Body g=stand(708,449,.94,-1,1,.81,.36,.7,-.036);
  idle(g,1);table(572,311);platter(568,290,0,.81,1);
  profile(x,457,.89,1,(x+73)/.89,w,0,0,0,-.09,.68);
  if(f<148){R(29,27,233,48,24,ink,0,ink,.79);textAt("Sáng hôm ấy",145,50,23,wh);}
  if(f>145)words(455,82,"Bê giúp bà nhé!",256,5.84,1);
  R(0,0,960,540,0,wh,0,ink,1-sm(T,4,4.24));
 }else if(f<219){
  draw(load("cache/k.png"),-4,-4,968,548);
  D nod=pulse(T,7.83,.099)+.64*pulse(T,8.17,.113);
  kidface(342,220+20*nod,1.48,1,.85,.18,.97,1,.13*nod);
  words(702,191,"Dễ ợt!",170,7.39,-1);
  platter(705,509,0,2.0,1);
 }else if(f<250){
  D take=sm(T,8.82,9.71);
  camera(506,255,1.31);setpiece('k');
  Body g=stand(679,447,.96,-1,1,.32,.55);
  Body b=stand(326,453,.88,1,0,.78,.46);
  table(541,311);
  hold(b,0,-1,-8,129);
  hold(g,1,-1,-15,128);
  hold(g,1,1,47+14*take,70-22*take,.32,-.22);
  hold(b,0,1,68+21*take,74-31*take,.63,-.39);
  platter(508,291-17*take,0,.79,1);pop();
 }else if(f<410){
  D u=sm(T,12.4,14.48),x=162+439*u;
  D slip=bell(T,14,14.34,14.42,14.96);
  if(f<352){
   D z=f<338?1.:1.72;camera(x+72,437,z);setpiece('k');
   littleball(643,447);profile(x,453,.88,1,(x-162)/.88,1-sm(T,14,14.64),0,0,0,.1,.76,1);pop();
  }else{
   camera(645,269,1.27);setpiece('k');
   littleball(643+162*sm(T,14.08,15.3),448);
   profile(x,451,.9,1,(x-162)/.9,0,0,.101*slip,29*slip,.7,-.8,1,.53*slip,0,6*slip);
   spritz(x+103,212,T-14.19);
   if(f>365){D v=sm(T,14.6,15.37);e(796,472,82*v,10*v,0x8adcf2,1.6,teal,.74);}
   if(f>382){flame(671,155,1);words(407,111,"Ơ…",121,15.36,1);}pop();
  }
 }else if(f<475){
  D a=sm(T,16.63,17.1),b=sm(T,17.49,17.87);
  camera(530,222,1.15);setpiece('k');
  Body g=stand(693,444,.94,-1,1,.1-.4*a,.31-.36*b,.64,-.044*b);
  Body c=stand(331,457,.86,1,0,-.28,.6-.93*b,.67,.05-.08*b);
  idle(c,0);hold(g,1,-1,-11,127);
  hold(g,1,1,32+38*a,117-151*a,.7,-.13,1);
  littleball(490,449);
  pop();words(453,62,"Mắt nhìn đường, cháu ạ.",369,16.55,1);
 }
}
void practice2(int f){
 D t=T;
 if(f<600){
  D x=83+677*sm(t,20.6,24.12),run=(x-83)/.85;
  D hop=max(0.,1-pow((f-555.5)/7.2,2));
  camera(f<542?400:f<571?x+36:555,f<542?270:f<571?400:254,f<542?1:f<571?1.93:1.18);
  setpiece('y');littleball(385,445);
  profile(x,451-77*hop,.85,1,run,1,0,0,15*(pulse(f,547,1.7)+pulse(f,564,1.9)),-.17,.41,1,-.05*hop,0,0,4*hop);pop();
 }else if(f<750){
  D u=sm(t,25.84,30.39),x=37+838*u,dist=(x-37)/.81;
  D depth=sin(u*PI*3);D y=422+26*depth;
  camera(f<702?480:x,265,f<702?1:1.28);setpiece('v');
  Body g=stand(832,398,.78,-1,1,.53,.27);hold(g,1,-1,-12,128);hold(g,1,1,84,26,.16,-.32,1);
  cone(285,406,.79);cone(747,406,.79);
  profile(x,y,.81,1,dist,1,0,0,0,.16,.58,1,.046*sin(t*4));
  cone(493,481,1.04);pop();
 }else if(f<810){
  D v=sm(t,30.03,31.16),x=187+246*v;
  camera(495,310,f<775?1:1.17);setpiece('y');
  profile(x,450,.9,1,(x-187)/.9,1-sm(t,30.83,31.12),0,-.078*pulse(t,31,.17),18*pulse(t,31.11,.21),.66,-.67,1,-.14*pulse(t,31,.21));
  littleball(911-991*sm(t,30,31.55),456);
  kitten(998-389*sm(t,30.3,31.45),480,.95,-1,17*min(t,31.48),1);
  pop();
 }else{
  D u=sm(t,32.5,33.18);
  camera(498,282,1.16);setpiece('y');
  Body b=stand(340,455,.86,1,0,.52,.67,.86,.048);
  idle(b,0);
  table(510,327);platter(510,306,0,.8,1);
  kitten(739-132*u,473,.94,-1,8*min(T,33.18),.4);
  if(t>33.3)words(531,135,"Suýt nữa!",192,33.33,-1);
  pop();R(0,0,960,540,0,0x25204a,0,ink,sm(t,34.68,35));
 }
}
void wheel(int f){
 D t=T;
 if(f<950){
  setpiece('p');
  Body g=stand(716,448,.9,-1,1,.77,.38,.74,.04);
  idle(g,1);Body b=stand(309,451,.84,1,0,.76,.26,.71,.02);idle(b,0);
  cart(508,470,0,0,true);
  Body mom=stand(102,460,.96,1,6,.6,.2);
  hold(mom,6,-1,-8,128);
  D v=sm(t,35.9,37.29);hold(mom,6,1,46,54-92*v,.43,-.45);
  P phone=mom.shoulder(1)+P{50.,(55-92*v)*.96};
  R(phone.x-18,phone.y-51,36,69,6,teal,2);e(phone.x+10,phone.y-40,4,4,ink);
  if(t>35.5)words(481,83,"Mừng sinh nhật bà!",303,35.55,-1);
  R(0,0,960,540,0,0x25204a,0,ink,1-sm(t,35,35.32));
 }else if(f<1050){
  D u=sm(t,40.24,41.31);
  camera(400,409,1.81);setpiece('p');
  D x=516+87*pow(sm(t,41.05,42.38),2);
  cart(x,470,0,(x-516)/23,true);littleball(168+226*u,442-43*sin(u*PI));
  kitten(71+279*u-46*sm(t,41.31,41.82),468-38*sin(u*PI),1,1,17*min(t,41.29),u);
  if(t>41.19&&t<41.62)gloss(414,409,-1.83,26);
 }else if(f<1100){
  D u=sm(t,42,44.9),z=sm(t,42.38,43.04);
  setpiece('p');
  Body g=stand(797,440,.81,-1,1,-.81,.56);hold(g,1,1,45,116-144*z,.97,-.3);hold(g,1,-1,-35,111-133*z,.85,-1.27);
  cart(575+686*u,470,0,686*u/23,true);
  D x=280+599*pow(sm(t,42.52,44.61),1.7);
  profile(x,457,.85,1,(x-280)/.85,z,1,.143*z,14*pulse(t,42.7,.17),.3,-.81);
  kitten(166,468,.86,1,0,z);
  if(f<1082)words(505,79,"Coi chừng!",194,42.21,1);
 }else if(f<1150){
  D v=(t-44)*.5;
  camera(480,282,1.14);setpiece('p');
  dash(392,289,.8,21);
  D x=197+199*v;
  profile(x,450,.82,1,(t-44)*552+315,1,1,.153,0,.11,-.25);
  cart(654+91*v,461,0,17.33*t,true);
  for(int i=0;i<5;i++){D d=fmod(217*i+t*559,1030.);line(951-d,481,981-d,481,3,wh,.62);}
  pop();
 }else if(f<1200){
  D u=sm(t,46,47.33);
  D x=211+238*u;
  D strike=sm(t,47.25,47.45),rise=sm(t,47.29,48.14);
  camera(475,f<1180?415:265,f<1180?2.07:1.25);setpiece('p');
  R(547,428,445,58,5,0xd89d73,3);R(543,423,437,17,4,0xffd19a,3);
  cart(x,470-12*strike,.102*strike,x/23.,false);
  platter(x+57*rise,280-162*rise,.23*rise,1,2);
  if(t>47.24&&t<47.65)gloss(532,432,-1.83,33);
  pop();
 }
}
void climax(int f){
 D t=T;
 if(f<1265){
  reaction(t,1.85+.29*sm(t,49.2,50.44),-.82+.52*sm(t,49.5,50.5),-.21);
  if(t>49.62)gloss(664,129,-.75,31);
 }else if(f<1290){
  D u=sm(t,50.6,51.7);
  camera(478,436,2);setpiece('p');dash(486,464,.71);
  profile(236+398*u,450,.9,1,442*u,1,1,.12,16*u,-.74,-.33);
  for(int i=0;i<8;i++){D a=sm(t,50.75+i*.05,51.74);e(394+72*a-22*i,466-39*a,a*18,a*13,0xffdeba,0,ink,.6*(1-a));}pop();
 }else if(f<1450){
  D u=sm(t,54.6,55.37),standup=sm(t,55.19,55.96);
  camera(f<1405?547:480,f<1405?316:270,f<1405?1.24:1);
  setpiece('p');
  applaud(148,434,.8,1,3,standup);applaud(846,443,.81,-1,6,standup);
  Body g=stand(665,439,.89,-1,1,standup*1.7-.78,.24,.84,.07*standup);
  for(int i:{-1,1})hold(g,1,i,i*12,-27+43*standup,.46,-1.57);
  D x=302+74*u;
  profile(x,458,.88,1,84*u,1-u,0,-.061*(1-standup),38*(1-standup),.52-standup*.86,-.3+standup*1.15,2,.058*sin(PI*u));
  if(t>56.){burst(711,244,t-56.);burst(226,238,t-56.22);}
  pop();
 }else if(f>=1492&&f<1590){
  D wind=sm(t,60,60.58),blow=bell(t,59.9,60.39,60.66,61.18);
  camera(498,259,1.17);setpiece('p');
  Body g=stand(662,449,.94,-1,1,.89-1.57*blow,.59,.66,-.05,.0,-.072*blow);idle(g,1);
  Body b=stand(294,453,.84,1,0,.86,.29);idle(b,0);
  table(490,354);platter(489,331,0,.94,2,1-wind);
  if(t>60.19&&t<60.72)for(int j=0;j<3;j++)line(565,192+12*j,533-43*wind,202+11*j,2.8,wh,.76);
  if(t>60.39&&t<61.41)for(int i=-1;i<=1;i++)glow(481+17*i-21*wind,199-75*(t-60.39),20,36,wh,.55*(1-sm(t,60.62,61.42)));
  if(t>61.08)words(489,89,"Giỏi lắm, cháu!",229,61.09,1);
  pop();
 }else{
  D u=sm(t,63.68,64.3),p=bell(t,64.53,64.86,65.04,65.36);
  camera(493,297,f<1639?1.55:1.03);setpiece('p');
  Body g=stand(712,454,.92,-1,1,f<1644?.72:-.66,.6,.75);idle(g,1);
  Body b=stand(259,450,.82,1,0,f<1644?.73:-.83,.73);idle(b,0);
  table(490,354);
  platter(489,331,0,.94,2);
  kitten(619-25*u,473-128*u-6*p,.85,-1,0,1);
  P q={553-36*p,301-48*p};
  line(582,318,q.x,q.y,17,ink);line(582,318,q.x,q.y,12,0xff9b3c);e(q.x,q.y,10,10,wh,2);
  if(t>64.88){D fall=sm(t,64.88,65.37);berry(517+47*fall,246+47*fall-23*sin(fall*PI),1.16);}
  if(f>=1644){words(484,97,"Còn phải tập cho Mướp nữa!",422,65.79,1);gloss(617,272,-.71,25);}
  R(0,0,960,540,0,ink,0,ink,sm(t,67.64,68));pop();
 }
}
