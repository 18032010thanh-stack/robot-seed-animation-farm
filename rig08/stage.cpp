#include "props.h"
#include "volume.h"
#include "tools.h"
#include "chart.h"
#include <cassert>
using P=Pt;
#include "rig.h"
P tween(P a,P b,D u){return a+(b-a)*u;}
D ease(D x){return sm(x,0,1);}
D bell(D t,D a,D b,D c,D d){return sm(t,a,b)-sm(t,c,d);}
void camera(D x,D y,D z){
  // Keep the entire projected gate within the fixed room plate.
  x=clamp(x,480/z,960-480/z);y=clamp(y,270/z,540-270/z);
  tr(480,270,0,z);cairo_translate(cr,-x,-y);}
void room(int i){draw(load(i==1?"bg/k.png":i==2?"bg/y.png":"bg/w.png"),-4,-4,968,548);}
void ground(P a,D z=1){glow(a.x,a.y,111*z,18*z,0x390f40,.44);}
void point(D x,D y,D a,D z){
 tr(x,y,a,z);e(0,0,28,25,wh,3.3);
 R(-9,-68,20,61,10,wh,3.3);R(-30,-25,19,30,9,wh,3.3);R(-44,-16,17,26,8,wh,3.3);
 oval(13,1,12,22,-.76,wh,3.1);pop();
}
void bear(P p,D z){
 tr(p.x,p.y,0,z);for(int j:{-1,1}){e(j*15,-25,7,7,coffee,2);oval(j*17,9,6,13,-j*.8,0xffda98,2);}
 e(0,11,15,19,0xffdc9b,2);e(0,-13,19,16,0xffdd9d,2);
 for(int j:{-1,1}){e(j*9,25,7,7,0xffe5ae,2);e(j*7,-17,2,2.5,ink);}
 e(0,-10,8,5,wh);e(0,-12,3,2,ink);e(0,2,8,3,red,1);line(0,-29,0,-39,3);e(0,-41,4,4,red,1);pop();
}
void shoe(P a,int side,D tilt=0,D z=1,bool g=false){
 tr(a.x,a.y,tilt,z*side,z);
 M(-21,16);L(-21,-12);B(-9,-21,-5,-4,8,-14);L(21,-3);B(38,0,40,6,39,14);closep();grad(g?0xe35667:0x61aeff,g?wine:blue,-14,30);finish(2.6);
 R(-22,11,62,10,4,wh,2.7);line(-18,16,34,16,1.4,g?wine:blue);
 for(int i=0;i<3;i++)line(6+5*i,-8+3*i,2+i*5,-2+3*i,2.8,wh);
 pop();
}
void leg(P s,P foot,D z,int dir,int near,D tilt=0,bool g=false){
 auto q=solve(F*.04,"leg",s,foot,78*z,76*z,-dir);
 C c=g?0x665070:near?0x233b78:0x162457;
 for(int i=0;i<2;i++){barrel(s.x,s.y,q.e.x,q.e.y,20*z,17*z,c,!i);barrel(q.e.x,q.e.y,foot.x,foot.y,17*z,15*z,c,!i);}
 line(q.e.x+dir*5*z,q.e.y-8*z,q.e.x+dir*11*z,q.e.y-10*z,2,wh,.24);
 shoe(foot,dir,tilt,z,g);
}
void limb(P s,P w,int d,D z,C col,D open=0,D angle=0,int mode=0,int guide=0){
 auto q=pose(s,w,d,z,guide);
 arm(q,col,z*17.25);
 if(mode==1)point(w.x,w.y,angle,.68*z);
 else if(mode==2)bear(w,.67*z);
 else if(mode==3){}
 else flat(w.x,w.y,angle,.72*z,open,d<0);
}
struct Body{
 P hip; D a; int d; D z;bool g;
 P at(D x,D y)const{return hip+rot2({d*x*z,y*z},a);}
 P shoulder(int i)const{return at(47*i,-91);}
 void legs(P back,P front,D r=0,D s=0)const{leg(at(-19,0),back,z,d,0,r,g);leg(at(19,0),front,z,d,1,s,g);}
 void drawBody(D t,D m,D gx,D gy,D tilt=0,D lid=1,int special=0)const{
  tr(hip.x,hip.y,a,d*z,z);
  D yaw=13+17*gx+4*sin(1.8*t),off=40*sin(yaw*.01745);
  tr(0,0,0,1,1);
  Model::torso(g,yaw,special==1);
  if(g){
    for(int k=0;k<4;k++){D x=off-35,y=-75+25*k;e(x,y,4.6,4.6,amber,1.7);e(x-1,y-1,1.4,1.4,wh);}
    curve(-56,-18,-52,-13,-45,-13,-32,-14,2.3,0x582040);
    curve(-55,-20,-50,-15,-45,-15,-32,-16,1.4,0xf0988d);
  }else{
    for(int j:{-1,1}){
      D x=off+15*j;
      curve(x,-85,x+2,-75,x-j*4,-69,x-j*3,-55,3.8,ink);
      curve(x,-85,x+2,-75,x-j*4,-69,x-j*3,-55,1.9,0x9ee0ff);
      R(x-j*3-2,-58,4,8,1.9,0xffda84,1.3);
    }
    tr(off,-26,0,.9,1);
    M(-37,12);L(-26,-11);L(26,-11);L(37,12);stroke(2.7,0x113988);
    curve(-36,13,-9,17,9,17,36,13,2,0x50a4fb);
    pop();
  }
  pop();
  D lean=5+4*gx;
  grad(0xb5a5d8,0xfff4e8,-138,33);R(lean-20,-146,40,38,17,none,2.4);
  glow(lean,-115,53,16,0x21134a,.39);
  M(lean-39,-121);B(lean-17,-115,lean+15,-109,lean+37,-120);
  B(lean+35,-105,lean+13,-95,lean+3,-94);
  B(lean-8,-95,lean-34,-109,lean-39,-121);
  grad(g?0xffd999:special?0xffce58:0x59beff,g?0xd57a51:special?0xef7828:0x1558c6,-121,31);finish(2.3);
  curve(lean-26,-115,lean-8,-104,lean+13,-109,lean+24,-114,1.6,0x31245b,.52);
  tr(lean,-198+4*gy,tilt,g?.693:.726);
  if(g)gran(t,gx,gy,lid,m,.38+.25*gx);
  else child(t,gx,gy,lid,m,.42+.26*gx,special==2);
  if(special==1){ for(int k=0;k<9;k++)e(-86+k*21,-65-32*sin(k*.39),24,23,coffee,2.7); }
  pop();pop();
 }
 void reach(int i,P w,D open=0,D angle=0,int mode=0,C color=none)const{
  limb(shoulder(i),w,i*d,z,color==none?(g?wine:blue):color,open,angle,mode, i==1 && (F/325==12||F/325==18||F/325==16||F/325==23)?5:0);
 }
};
void couple(D t,D u,bool baby=true){
 D a=.1*sin(t*2.8);
 tr(470,172,a*.3,1.06);tr(0,297,0,1.58);Model::torso(1,-14);pop();grad(0xb29abe,wh,92,32);R(-25,82,50,31,14,none,3);
 tr(0,0,-.1+.085*sin(t*2.4),1.01);gran(t,-.35,.82,1,.27+.22*sin(6*t),-.36);pop();
 if(baby){
 limb({-72,134},{-49,272},-1,1.14,wine,0,0,3,1);
 tr(-67,201,.35+a,.76);
 grad(0x76cfff,blue,-74,160);R(-123,-86,344,168,82,none,5);
 for(int i=0;i<4;i++)curve(45+i*35,-69,96+30*i,-22,96+30*i,32,66+30*i,73,2.5,0x2873e4);
 e(-46,-18,109,110,blue,4);
 tr(-45,-16,.16+a,.817);child(t,1,-.29,.48+.3*sin(t*2),.14, .5);pop();pop();
 P w={41+11*sin(t*2.6),162+13*sin(t*2)};
 limb({-18,193},w,1,.66,blue,1-u,-1.34);
 P b=w+P{48+36*(1-u),-5-15*(1-u)};
 limb({43,146},b,1,1.09,wine,0,-1.54,1,5);
 flat(-43,274,-.3,.98,.6);
 }
 pop();
}
void recorder(D t,D u){
 tr(480,278,.033*sin(t*1.8),.942+.022*sin(t*2));
 R(-174,-280,348,560,29,0x110d30,5);R(-163,-269,326,538,21,wh,2);
 save();box(-155,-258,310,516,16);cairo_clip(cr);
 tr(-462,-267);room(0);couple(t,u);pop();pop();
 e(-125,-220,9,9,red,2,wh,.69+.3*sin(8*t));textAt("REC",-83,-220,19,wh);
 R(-52,237,104,5,2,wh);R(-46,-260,92,14,7,bl);
 for(int i:{-1,1}){line(255*i,366,181*i,150,60,0xffa2be);flat(i*169,143,-1.5,.97,.27,i<0);}
 pop();
}
void nursery(int n,D t){
 D u=n==1?sm(t,4,8):n==5?1-sm(t,9.8,12):n==4?.6+.3*sin(3*t):.45+.5*sin(t*2);
 room(0);
 if(n==3||n==2||n==5&&t>10.2){
  if(n==3&&t>4.1&&t<9.15){
   D lift=sm(t,4.1,6.8)-.7*sm(t,7.72,9);
   tr(483,194,.05*sin(t*3),1.04);
   grad(0xffbdd4,0xb54676,85,268,-52,86);R(-112,97,224,300,49,none,4);R(-24,94,48,38,13,lav,3);tr(1,0,.06-.18*lift,1.055);child(t,-.4,.8,1,.52,-.34,true);pop();
   P w={-58+31*lift,189-68*lift};
   for(int j:{-1,1})limb({83.*j,131},w+P{j*38.,43},j,1,0xf394b0,.3,-1.4,0,1);
   R(w.x-36,w.y-66,72,128,12,0xf7e4fc,4);e(w.x-17,w.y-47,9,9,ink);e(w.x-17,w.y-47,4,4,0x94cbe4);pop();
  }else if(n==3&&t>=9.15)couple(t,u);
  else recorder(t,u);
 }else{camera(468,269,n==4?1.32:1.04);couple(t,u);pop();}
}
void rabbit(P w,D a,D s,D curl){
 tr(w.x,w.y,a,s);
 for(int i:{-1,1}){tr(10*i,-15,i*.18*(1-curl));R(-9,-46+35*curl,18,55-35*curl,9,wh,3);if(curl<.8)R(-4,-39+31*curl,8,34-31*curl,4,rose);pop();}
 e(0,0,27,25,wh,3);e(-8,-2,3,4,ink);e(8,-2,3,4,ink);e(0,5,4,3,red);
 curve(0,7,-2,13,-7,13,-9,10,2);curve(0,7,2,13,7,13,9,10,2);pop();
}
void practice(int n,D t){
 bool sit=n==6;
 D lift=sm(t,.28,3.15),c=sin(t*3.2),walk=sm(t,1,11);
 D x=sit?455:289+340*walk;
 D reach=bell(t,.68,2.38,3.24,4.6)+bell(t,5,6.1,6.47,7.33)+bell(t,8.1,9.45,10.23,11.53);
 D phase=walk*4;
 auto foot=[&](int i){
  D f=(phase+(i<0?1:0))*.5;D j=floor(f);
  D h=sm(f-j,0,.5);D y=sin(h*PI);
  return P{289+(2*j+2*h-(i<0?1:0)-.5)*85,450-43*y};
 };
 P l=foot(-1),r=foot(1);
 D y=sit?423:308+6*cos(phase*2*PI);
 Body b={{x,y},sit?.035+.193*reach:.08*sin(phase*PI),1,1,false};
 camera(t<4?x:t<8?480:x,sit?(t<4?319.:t<8?270.:316.):t>8?253:270,t<4?(sit?1.36:1.10):t<8?1:1.24);
 room(0);
 if(sit){
  glow(x+2,464,129,21,0x332243,.44);
  tr(x-5,441,0,1);
  R(-89,-17,182,38,18,0xac4255,3);
  oval(2,-12,90,16,0,0xfe9774,2.6);
  curve(-83,-4,-38,9,33,9,87,-4,2,0xffc47f);
  glow(0,-13,69,14,0x5b1847,.52);
  pop();
 }else ground({x,470},1.23);
 if(!sit&&t>4&&t<8){
  Body g={{795,309},-.05,-1,.96,true};
  ground({795,467});
  g.legs({831,446},{753,445});
  g.drawBody(t,.54+.22*sin(t*4),.78,.26,.067*sin(3*t));
  for(int i:{-1,1}){
   P w=g.shoulder(i)+P{-i*(56.+5*sin(5*t)),-79+12*sin(3*t)};
   g.reach(i,w,1,-1.57-.27*i*cos(5*t));
  }
 }
 if(!sit)b.legs(l,r);
 b.drawBody(t,reach>.65?.7:-.21,.45+.48*reach,-.07+.23*c,-.12*c);
 if(sit)for(int i:{-1,1}){P w={x+76+i*39.,446.+i*8};leg(b.at(i*21,0),w,1,1,i>0,-.65);}
 for(int i:{-1,1}){
  P w=b.shoulder(i)+P{i*56.,-60+12*c};
  if(sit&&i==1)w=w+P{80,46}*reach;
  if(!sit)w=w+P{i*21.*sin(phase*PI),-17+23*cos(t*3+i)};
  b.reach(i,w,0,0,3);rabbit(w,i*.22+c*.21+reach*.45,.97,.85*pulse(fmod(t,2.24),1.61,.19));
 }pop();
}
void pail(P a,D z,D angle){
 tr(a.x,a.y,angle,z);
 curve(-48,54,-43,-20,43,-20,48,54,7,ink);curve(-48,54,-43,-20,43,-20,48,54,3.8,0xaccaeb);
 M(-51,51);L(-42,133);B(-32,147,33,147,42,133);L(51,51);closep();grad(0xf9aa53,0xaa522e,52,83);finish(3);
 for(int j=-3;j<4;j++)line(j*14,54,j*11.4,136,2,0x92452a);
 for(int k=0;k<2;k++){D y=68+k*52;curve(-47+k*4,y,-25,y+8,25,y+8,47-k*4,y,10,ink);curve(-47+k*4,y,-25,y+8,25,y+8,47-k*4,y,6,0xb2cede);}
 e(0,49,52,11,0xf3bc6d,3);e(0,48,45,7,teal,1.5);line(-22,48,5,47,2.4,wh);
 R(-16,-4,32,9,4,coffee,2);pop();
}
void twist(P a,P b,D w=10){
 line(a.x,a.y,b.x,b.y,w+3,ink);line(a.x,a.y,b.x,b.y,w,0xffd595);
 D d=length(b-a);tr(a.x,a.y,atan2(b.y-a.y,b.x-a.x));
 for(D x=4;x<d;x+=w*.81)line(x,-.37*w,x+3,.37*w,1.5,0xab6232);pop();
}
void well(D t){
 D v=0;for(int j=0;j<4;j++)v+=sm(t,j*3+.38,j*3+2.08);
 D p=fmod(t,3),pull=sm(p,.38,2.08)-sm(p,2.08,3);
 D x=293-32*pull;
 P top{583,62},lead{390-27*pull,175+90*pull},load{707,334-v*66};
 camera(t<4?480:t<7.4?372:t<10?662:480,t<4?270:t<7.4?218:t<10?202:270,t<4?1:t<7.4?1.95:t<10?1.36:1);
 room(2);
 ground({696,464},1.81);
 for(int j:{-1,1})R(699+j*117,48,26,375,4,coffee,3);
 R(562,24,278,42,6,0xb06032,3);e(702,349,169,36,0x754532,3);e(702,347,142,22,0x302443);
 twist({707,59},load);pail(load,.77,.036*sin(4*t));
 for(int i=0;i<3;i++)for(int j=0;j<6;j++)R(540+j*54,350+i*38,54,40,9,((i+j)%2)?0xdda479:0xf0c694,2,coffee);
 R(522,337,360,28,9,0xffdea2,3);for(int k:{588,707}){e(k,59,25,25,amber,3);e(k,59,12,12,coffee,2);}
 twist({588,37},{707,37});
 P u=(lead-top)*(1/length(lead-top));
 P tail=top+u*(322+66*pull);
 twist(top,tail);curve(tail.x,tail.y,tail.x-42-8*v,tail.y+43,329+16*v,481,471+32*v,468,11,coffee);
 curve(tail.x,tail.y,tail.x-42-8*v,tail.y+43,329+16*v,481,471+32*v,468,7,0xfcc985);
 ground({x,470});
 Body b={{x,330+22*pull},.19-.43*pull,1,1,false};
 b.legs({202,450},{335,450});b.drawBody(t,pull>.46?-.31:.11,.86,-.84,.06+.16*pull);
 twist(top,tail);
 for(int j:{-1,1}){
  D r=j==1?sm(p,2.08,2.52):sm(p,2.54,2.99);
  D shift=sin(PI*r);
  D d=224.+(j==1?0:62)+66*(sm(p,.38,2.08)-r);
  P w=top+u*d+P{u.y,-u.x}*(j*15.*shift);
  limb(b.shoulder(j),w,1,1,blue,.89*shift,-1.32+.3*shift);
 }pop();
}
void pies(P a,D z){
 tr(a.x,a.y,0,z);
 R(-141,-18,282,33,8,0xeb8840,3);R(-144,-19,288,21,5,0xffd576,3);
 for(int i=0;i<4;i++){
  D x=-105+70*i;
  e(x,-26,32,19,0xb74e17,2.7);grad(0xffed76,0xee830e,-47,29);e(x,-31,32,16,none,2.4);e(x,-34,17,7,0xffdc6b,1.2,coffee);
  for(int j=-1;j<2;j++)oval(x+7*j,-34+j*j,3.7,1.6,j*.69,wh);
 }pop();
}
void cloth(D x,D y){
 R(x,y,720,230,4,0xfff8d4,3);
 for(int i=0;i<16;i++)for(int k=0;k<5;k++)if((i+k)%2==0)R(x+45*i,y+46*k,45,46,0,0xf15c59);
 R(x,y+29,720,200,0,0x851b53,0,ink,.21);line(x,y+29,x+719,y+29,3);
}
void carry(int n,D t){
 D u=n==10?sm(t,.3,12.33):0;
 D phase=u*6;
 D x=n==10?191+486*u:n==9?315:312;
 D h=308-18*sm(x,380,607)+5*cos(phase*2*PI)+((n==9)?10*sm(t,.13,3):n==11?27*sm(t,6,8.6):0);
 D down=n==11?sm(t,6.18,8.8):0;
 D retire=n==11?sm(t,9.14,11.56):0;
 D y=n==10?266+3*sin(phase*2*PI):n==9?279-10*sm(t,0,2.7):300+11*down;
 P tray={x+(n==11?137.:101.)+23*down,y};
 D zoom=1,fx=480,fy=270;
 if(n==10&&t>3.81&&t<7.64){fx=x;fy=382;zoom=1.76;}
 if(n==10&&t>=7.64){fx=626;fy=273;zoom=1.27;}
 if(n==9&&t>10){fx=395;fy=220;zoom=1.29;}
 if(n==11&&t<9.26){fx=463;fy=257;zoom=1.57;}
 camera(fx,fy,zoom);room(2);
 if(n==11){
  for(int i=0;i<3;i++)portrait(t,i,600+153*i,213+9*sin(4*t+i),.87);
  cloth(428,326);
 }
 if(n==10){
  for(int j=0;j<3;j++)R(360+j*81,462-j*9,96,110,3,0xd59250,2,coffee);
  R(605,444,600,120,4,0xf0c38a,2,coffee);
 }
 if(n==9&&t<3){
  Body g={{648,305},-.13,-1,1.06,true};
  g.legs({691,450},{598,450});g.drawBody(t,.5,.77,.8,.14);
  g.reach(1,{tray.x+100,y+19},.67,-2.8);g.reach(-1,{709,355},.25,1.47);
 }
 auto step=[&](int i){
  D f=(phase+(i<0?1:0))*.5;D j=floor(f);
  D m=sm(f-j,0,.5);D hh=sin(m*PI);
  D a=191+(2*j+2*m-(i<0?1:0)-.5)*81;
  return P{a,450-46*hh-9*(sm(a,321,376)+sm(a,402,457)+sm(a,483,538))};
 };
 Body b={{x-42*retire,h-30*retire},.08+.17*down-.3*retire,1,1,false};
 P l=step(-1),r=step(1);
 if(n!=10){l={x-42,450};r={x+29,450};}
 ground({x,n==10?470-27*sm(x,334,570):470});
 b.legs(l,r);b.drawBody(t,.3*sin(2*t),.81,.69,.05*sin(2*t));
 for(int j:{-1,1}){
  P w=tray+P{j<0?-90.:8.,19};
  D q=n==9?1-sm(t,.44,2.43):retire;
  w=tween(w,b.shoulder(j)+P{19.+j*24.,102},q);
  limb(b.shoulder(j),w,1,1,blue,.87-.63*q,.16+1.33*q,0,5);
 }
 pies(tray,.92);pop();
}
void bucket(D t){
 D bend=bell(t,.32,2.21,3.5,5.61)+bell(t,8,9.3,10.47,12.6);
 D lift=bell(t,3.43,5.76,8.38,10.24),swing=.18*sin(3.9*t)*lift;
 Body b={{365,309+75*bend},.114+.51*bend-.22*lift,1,1,false};
 P a={505-22*lift+15*sin(3.82*t)*lift,343-137*lift};
 camera(t<3||t>9.77?480:t<6?483:403,t<3||t>9.77?270:t<6?342:220,t<3||t>9.77?1:t<6?1.73:1.24);
 room(2);ground({365,470});ground({505,470},.82-.35*lift);
 Body g={{730,305},-.04,-1,1,true};g.legs({763,450},{686,450});g.drawBody(t,.47,.7,.68,.1*sin(t*2));
 g.reach(1,{590,222+29*sin(3*t)},.9,-2.9);g.reach(-1,{791,348},.45,1.54);
 b.legs({301,450},{414,450});b.drawBody(t,.39-.91*lift,.89,.91-lift,.14*sin(t*2));
 b.reach(-1,b.shoulder(-1)+P{-68-21*lift,86-70*lift},.8,2.7);
 pail(a,.884,swing);P w=tween({463,305},a,bell(t,.31,2.22,10.43,12.38));
 b.reach(1,w,1-bell(t,2.16,2.88,10.46,11.68),1.22);pop();
}
void token(int n,D t){
 D q=n==12?sm(t,0,3.88):sm(t,10.95,12.9);
 camera(n==12?418:t>11?343:622,260,n==12?1.08+.38*q:1.4);room(n==12?2:1);if(n==18){ground({342,470});ground({679,470});}
 Body b={{342,302},.09,1,1,false};b.legs({302,450},{379,450});
 b.drawBody(t,.41-.8*q,.84,.62,.13*sin(3*t));
 P w={460+21*q,319-114*q};
 b.reach(-1,{238,318+9*sin(t*4)},.4,1.8);b.reach(1,w,.3+.69*q,-.18);
 if(n==12){
  tr(w.x+10,w.y-23,-.29,.67);R(-15,-21,30,43,2,wh,2);for(int i=0;i<4;i++)line(-10,-13+i*7,10,-13+i*7,2);
  oval(2,9,14,8,.2,amber,2);oval(2,9,10,4,.2,wh,2);pop();
  for(int j=0;j<2;j++){R(607,108+j*109,327,93,5,0x77b8c3,3);for(int i=0;i<7;i++){R(619+i*45,122+j*109,31,68,3,i%2?red:amber,2);R(622+i*45,149+j*109,25,17,2,wh);}}
 }else{
  Body g={{679,309},-.12,-1,1,true};g.legs({704,450},{618,450});g.drawBody(t,.36,.7,.7);
  g.reach(1,{542+23*sin(2*t),206+15*sin(t*3)},.48,-1.3);g.reach(-1,{746,338},.24,1.3);
  if(t<2){bear({533+22*sin(2*t),237+15*sin(t*3)},.9);}
  else bear(w+P{10,-36},.82);
 }
 pop();
}
void ball(P pos,D angle,D z=1){
 tr(pos.x,pos.y,angle,z);
 grad(0xffb446,0xef4925,-54,108);e(0,0,54,54,none,3.6);
 line(-54,0,54,0,3);line(0,-53,0,53,3);
 for(int i:{-1,1})curve(i*36,-40,i*13,-25,i*13,25,i*36,40,3);
 oval(-27,-26,15,7,-.67,0xffdb96);pop();
}
void court(){
 room(2);
 M(0,365);L(960,365);L(960,540);L(0,540);paintPath(0x3a9b8f);
 e(480,443,206,55,wh);e(480,443,198,50,0x3a9b8f);line(480,366,480,540,5,wh);
 line(0,371,960,371,4,wh);
 for(int x:{86,867}){
  R(x-6,114,12,245,5,coffee,2);R(x-73,75,146,95,5,wh,2);R(x-32,114,64,47,1,lav,2,red);
  for(int j=-3;j<4;j++)line(x+12*j,157,x+9*j,198,2.4,wh);
  e(x,154,43,7,red,2);e(x,154,36,2.7,wh);line(x-27,198,x+27,198,3,wh);
 }
}
void basket(D t){
 // first a handover, then a bounce pass
 D in=sm(t,.22,2.46),take=sm(t,3.04,4.7),s=sm(t,5.3,6.79);
 D drop=sm(t,7,7.46),back=sm(t,8.31,8.94);
 D x=575-95*in-87*take+52*s+110*sat((t-7.46)/.85)+32*back;
 D u=sat((t-7.46)/.85),v=abs(u*2-1);
 D y=282-32*in+17*take-42*s+59*drop+134*(1-v)*(1-v)-32*back+18*bell(t,10,10.62,11,12.7);
 P a{x,y};
 camera(t<2.3?480:t<5?483:t<8.93?480:570,t<2.3?259:t<5?207:t<8.93?270:255,t<2.3?1:t<5?1.36:t<8.93?1:1.29);court();
 for(int j:{-1,1}){
  int d=-j;
  D move=j<0?bell(t,.65,2.38,4.6,5.84):in-take;
  Body b={{480+j*(166-31*move),307+30*bell(t,6.7,7.42,8.53,9.78)},d*(.07+.16*move),d,1,false};
  ground({b.hip.x,470});b.legs(b.hip+P{j*52.,450-b.hip.y},b.hip+P{-43.*j,450-b.hip.y});
  b.drawBody(t,.42*sin(2.7*t),.8,.37+.59*(1-v),.07*sin(3*t),1,j>0);
  D grab=j<0?bell(t,.64,2.08,7.44,7.87):1-bell(t,2.89,4.26,7.91,8.31);
  for(int i:{-1,1}){
   P w=a+P{j*(i<0?52.:30.),i<0?-9.:38.};
   P home=b.shoulder(i)+P{d*(i>0?48.:76.),(i>0?77.:37.)+10*sin(3*t+i)};
   w=tween(home,w,grab);limb(b.shoulder(i),w,d,1,j>0?0xdf8622:blue,.74, j>0?-2.84:-.3,0,5);
  }
 }
 ball(a,3.1*in+take+4.7*u+.24*sin(2*t),.95);
 // Draw the near fingers in front of the ball while weight is supported.
 for(int j:{-1,1}){
  D hold=j<0?bell(t,1.97,2.11,7.43,7.55):1-bell(t,2.89,3.03,8.16,8.31);
  if(hold>.01){
   tr(a.x+j*32,a.y+38,.09*j,-j*hold,hold);
   oval(0,0,14,10,-.22,wh,2.3);
   for(int k=0;k<3;k++)oval(3+5*k,-8+k*6,11-k*.72,4.3,.42-.11*k,wh,1.87);
   oval(-10,-7,5,10,-.42,wh,2);pop();
  }
 }
 pop();
}
void press(D t){
 D p=0;
 for(int j=0;j<4;j++)p+=bell(t,.31+j*3.04,1.74+j*3.04,1.91+j*3.04,2.51+j*3.04);
 D angle=.530-.350*p;
 P toe={244,447};P axis{cos(angle),-sin(angle)};
 P hip=toe+axis*150;D a=PI/2-angle;
 P neck=hip+axis*96;
 camera(t<3.7?455:t<7.3?525:t<10?452:493,t<3.7?323:t<7.3?382:t<10?270:339,t<3.7?1.24:t<7.3?1.65:t<10?1:1.31);
 court();glow(441,469,316,26,0x151745,.47);
 for(int j:{-1,1}){
  P q=toe+P{j*13.,j*6.},h=hip+P{j*13.,j*6.};leg(h,q,1,1,j>0,-.41);
 }
 tr(hip.x,hip.y,a,.94);Model::torso(0,35);pop();
 P head=neck+axis*91+P{4,-24};
 tr(head.x,head.y,.41+.21*p,.694);child(t,.89,.73,1-.68*p,-.34-.3*p,.8);pop();
 for(int j:{-1,1}){
  P anchor={486+j*32.,450.+7*j};
  P from=neck+P{j*27.,j*7.};
  limb(from,anchor,1,1,blue,.9,.15,0,3);
  e(anchor.x+10,anchor.y+18,33,4,ink,0,ink,.16);
 }
 if(t>6)for(int k=0;k<3;k++){
  D u=fmod(t*1.21+k*.33,1.);e(head.x+62+u*23,head.y+13+65*u,4,6,0x44ccfc,1.4,ink,1-u);
 }
 pop();
}
void mobile(P a,D angle,D z,D t){
 tr(a.x,a.y,angle,z);
 R(-102,-182,204,364,19,0x1d1740,3);
 R(-94,-173,188,345,14,0xfff6ed,2);R(-29,-176,58,12,5,ink);
 textAt("BÀ",0,-130,20);
 for(int j=0;j<3;j++){
  D y=-69+j*82;
  R(-78,y-33,156,66,11,lav,1.6);e(-44,y,21,21,j==0?mint:j==1?amber:rose,2);
  if(j==0){M(-51,y-10);L(-36,y);L(-51,y+10);paintPath(wh);}
  if(j==1){line(-52,y,-36,y,6,ink);line(-44,y-8,-44,y+8,6,ink);}
  if(j==2){for(int k=-1;k<=1;k++)e(-44+8*k,y,2.6,3,ink);}
  for(int k=0;k<2;k++)R(-10,y-9+k*13,k?49:67,5,2,k?0x9e99bc:ink);
 }
 R(-38,149,76,5,2,ink);pop();
}
void phone(D t){
 if(t<3.5){
  room(1);R(-4,-4,968,548,0,ink,0,ink,.48);
  D u=bell(t,.46,1.54,1.9,3.21);
  P a={474+7*sin(t*2),276-14*u};
  mobile(a,.03*sin(t*2),1.37,t);
  for(int j:{-1}){
   P w=a+P{j*151.,139};
   line(w.x+j*58,562,w.x,w.y,77,ink);line(w.x+j*58,562,w.x,w.y,69,blue);flat(w.x,w.y,-1.2,1.34,.42,j<0);
  }
  P tap={693-143*u,478-122*u};line(770,594,tap.x,tap.y,77,ink);line(770,594,tap.x,tap.y,69,blue);point(tap.x,tap.y,-.24,1.42);
  if(u>.89)e(532,264,26+7*sin(8*t),29,0xf57647,1,red,.33);
 }else{
  D approach=sm(t,4,6.37),move=sm(t,7.52,9.4),lift=sm(t,9.7,12.44);
  P a={381+87*approach+64*move,287-54*approach+23*move-68*lift};
  camera(t<6.5?480:t<10?477:584,t<6.5?270:t<10?213:193,t<6.5?1:t<10?1.27:1.44);
  room(1);ground({322,470});ground({638+28*lift,470});
  for(int j:{-1,1}){
   int d=-j;D q=j<0?1-move:sm(t,5.71,7.44);
   Body b={{480+158*j*1.+(j==1?28*lift:0),306},d*(.07+.09*q),d,1,j==1};
   b.legs({b.hip.x+j*42,450},{b.hip.x-j*48,450});b.drawBody(t,.56*sin(3*t),.9,.6-lift*.53,.08*sin(3*t));
   b.reach(-1,b.shoulder(-1)+P{39.*j,116},.33,1.5);
   limb(b.shoulder(1),tween(b.shoulder(1)+P{d*53.,83},a+P{j*23.,21},q),d,1,j==1?wine:blue,.83,d==1?-.3:-2.7,0,5);
  }
  D rot=-.21+.38*move;mobile(a,rot,.298,t);
  tr(a.x,a.y,rot);
  for(int j:{-1,1}){
   D hold=j<0?1-sm(t,7.54,7.93):sm(t,7.01,7.41);
   if(hold>.04){tr(j*29.,20,-.38*j,hold*j,hold);R(-16,-7,32,14,7,wh,2.2);pop();}
  }pop();
 }
}
void react(int n,D t){
 bool end=n==24;D q=sm(t,6,9.38),m=sm(t,9.3,11.5);
 P grip={475+9*sin(2*t),310-59*m+12*sin(t*2.1)};
 if(end&&t<8.6)camera(480,293,2.21);
 else camera(480,226,t<10.6?1.11:1.16);
 room(2);
 for(int j:{-1,1}){
  int d=-j;
  Body b={{480+153.*j,308.-(j>0?3:0)},d*(.17-.11*q),d,1,end&&j>0};
  b.legs({b.hip.x+j*44,450},{b.hip.x-j*31,450});
  b.drawBody(t,.76*m-.23,.95,.8-.83*m,.1*sin(t*2)*d,1,!end&&j>0);
  C dye=(!end&&j>0)?0xdf8622:none; b.reach(-1,b.shoulder(-1)+P{33.*j,109},.52,1.56,0,dye);
  P w=end?grip+P{j*13.,0}:b.shoulder(1)+P{d*(66+18*sin(t*2)),11+49*cos(t*1.68)};
  b.reach(1,w,end?.22:.51+.48*sin(3*t),d>0?-.13:3.12,0,dye);
 }
 if(end){
  tr(grip.x,grip.y,0,.97);
  R(-29,-7,48,13,6.5,wh,2.2);for(int k=0;k<3;k++)R(-28+10*k,-13,10,19,5,wh,2.15);
  oval(-12,9,12,6,-.5,wh,2.2);pop();
  tr(grip.x,grip.y,0,.5);R(62,-21,18,44,5,coffee,2);clockface(69,0,.85,t);pop();}
 pop();
}
void balance(int n,D t){
 bool cane=n==19;
 D u=sm(t,.38,12.54);D k=6*u;
 D x=208+6*85*u;
 auto step=[&](int i){
  D f=(k+(i<0?1:0))*.5;D j=floor(f);
  D m=sm(f-j,0,.5);D h=sin(m*PI);
  D a=208+(2*j+2*m-(i<0?1:0)-.5)*85;
  return P{a,449-(cane?34:55)*h};
 };
 P l=step(-1),r=step(1);
 D squat=6+8*cos(k*2*PI)+14*bell(t,5.55,6.17,6.79,7.3);
 Body b={{x,305+squat},.09+.08*sin(PI*k),1,1,false};
 if(t<3.4)camera(480,270,1);
 else if(t<6.91)camera(x,397,1.87);
 else if(t<10.35)camera(x,277,1.29);
 else camera(480,270,1);
 room(2);
 if(!cane){
  for(int j=0;j<3;j++){D xx=293+170*j;twist({xx-24,427},{xx+20,490},8);}
 }else {for(int j=0;j<4;j++)e(202+j*172,473,39,8,0xfff2bf,2,coffee);}
 ground({x,472});b.legs(l,r);b.drawBody(t,.39*sin(2*t),.86,.66,.14*sin(PI*k));
 for(int j:{-1,1}){
  if(cane&&j==1){
   D f=(k+.22)*.5,j=floor(f),m=sm(f-j,0,.5);
   P end={208+(2*j+2*m-.5)*85+115,469-29*sin(m*PI)},w=end+P{1-5*sin(k*PI),-180};
   line(w.x,w.y-59,end.x,end.y,13,ink);line(w.x,w.y-59,end.x,end.y,9,coffee);
   e(w.x,w.y-59,12,12,amber,3);R(end.x-9,end.y-14,18,15,5,ink);
   limb(b.shoulder(1),w,1,1,blue,.13,-.39,0,5);
  }else{
   P w=b.shoulder(j)+P{j*78.+18*sin(k*PI),cane?65*cos(k*PI):-28+47*sin(k*PI+j)};
   b.reach(j,w,.94,j<0?3.3:.26);
  }
 }
 pop();
}
void pull(int n,D t){
 D a=t-(n==21?0:8),u=n==21?bell(a,.27,1.37,1.51,2.03)+sm(a,2.11,3.92):1-sm(a,.06,1.25)+bell(a,1.52,2.23,2.36,2.94)+sm(a,3.14,4.88);
 D x=423-50*u;D match=n==21?sm(t,2.5,4):1-sm(t,8,9.5);
 P knot={578-63*u+11*match,277-32*u-39*match};
 camera(466-21*match,260,n==21?(a<2?1:1.26+.50*match):(a<2.4?1.62:1.11));room(2);
 Body b={{x,345+17*u},-.17-.28*u,1,1,false};
 b.legs({301,450},{448,450});b.drawBody(t,-.53+.28*u,1,-.09,-.12+.31*u);
 D ang=n==21?.18+.79*sm(t,1.25,4):.67-.49*sm(t,8,11.1);
 P reel={cos(ang),-sin(ang)};twist(knot,knot+reel*700,12);twist(knot,knot-reel*198,12);
 for(int j:{-1,1}){
  oval(knot.x,knot.y+j*14,14,7,j*.87,0xfa912f,2);line(knot.x,knot.y,knot.x-20,knot.y+j*24,6,0xec5d23);
  P w=knot-reel*(j<0?162.+18*match:75.);limb(b.shoulder(j),w,1,1,blue,.31-.28*u,-.27);
 }
 pop();
}
void album(D t){
 if(t<3){
  room(0);R(386,59,494,303,3,coffee,3);
  tr(393,64,0,.5);photo(t);pop();
  tr(269,240,.12*sin(t*2),1.18);tr(1,288,0,1.49);Model::torso(0,35);pop();R(-18,98,46,27,5,lav,2);child(t,.8,-.43,1,.44,.94);pop();
  D u=sm(t,.75,2.99);
  limb({329,368},{416+52*u,398-108*u},1,1.1,blue,.6,1.26*u,1);
 }else{
  camera(477,230,1.3+.52*sm(t,10,13));photo(t);
  D r=sm(t,10,11.8);
  for(int j=0;j<3;j++)e(481,252,61+12*j+7*sin(5*t),86+10*j+7*sin(5*t),0xffca28,2.6,0xffc02b,.014*r);
  pop();
 }
}
void scene(D a){
 joint_id=0;F=round(a*25);int n=F/325+1;D t=F%325*.04;
 if(n<=5)nursery(n,t);
 else if(n<=7)practice(n,t);
 else if(n==8)well(t);else if(n==9||n==10||n==11)carry(n,t);else if(n==12||n==18)token(n,t);else if(n==13)bucket(t);
 else if(n==14)basket(t);else if(n==15)press(t);else if(n==16)phone(t);else if(n==17||n==24)react(n,t);else if(n==19||n==20)balance(n,t);else if(n==21||n==22)pull(n,t);else if(n==23)album(t);
}
#include "main.h"
