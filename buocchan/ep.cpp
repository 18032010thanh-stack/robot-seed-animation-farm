#include "props.h"
#include "hands.h"
#include "cast.h"
#include "arm.h"
int F;
void plate(bool night,D z=1,D px=480,D py=270){
 draw(load(night?"bg/n.png":"bg/w.png"),px*(1-z)-1,py*(1-z)-1,z*960+2,z*540+2);
 if(night){R(0,0,960,540,0,0x251963,0,ink,.33);glow(424*z+px*(1-z),256*z+py*(1-z),197,180,0xffcc78,.39);}
}
void hit(const char* msg,D x,D y,D a,D sz,D p,C c=0xffd336){
 if(p<.002)return;
 tr(x,y,a,sz*p);for(int j=0;j<10;j++)textAt(msg,5*cos(j*.628),5*sin(j*.628),68,ink);textAt(msg,0,0,68,c);pop();
}
void say(const char* txt,D x,D y,D w,D p,bool left=1){
 if(p<.01)return;tr(x,y,0,p);D k=left?-1:1;
 R(-w*.5,-45,w,90,43,0xfffdf5,4);M(k*w*.29,41);L(k*w*.465,66);L(k*w*.38,34);paintPath(0xfffdf5);M(k*w*.29,45);L(k*w*.465,66);L(k*w*.386,40);stroke(4);
 textAt(txt,0,0,32);pop();
}
D bounce(D t,D x,D n=.23){D p=sat((t-x)/n);return sm(p,0,.68)+.093*pulse(p,.68,.141);}
void bell(D a,D t,bool macro){
 tr(12,-15,a);
 line(0,0,0,13,4.4,ink);line(0,0,0,13,2.7,red);
 e(0,12,4,4,amber,1.4);e(0,12,1.58,1.58,ink);
 e(0,25,13.1,13.1,ink,macro?1:2);
 draw(load("bg/gold.png"),-13.35,11.65,26.7,26.7);
 e(-5,19,1.58,1.4,wh);
 if(macro)star(-6.5,17,4.8*pulse(t,1.85,.13)+.01);
 pop();
}
void sneaker(D t,D a,bool gold,bool macro=false,bool granny=false){
 C upper=granny?wine:blue;
 D l=macro?.73:2.8;
 M(-32,23);L(-31,-16);B(-30,-25,-24,-23,-20,-21);B(-11,-16,2,-15,6,-25);L(12,-26);L(35,-2);B(52,-1,59,9,58,23);closep();
 grad(granny?0xca5971:0x43baff,granny?0x692042:0x0635bc,-23,48);finish(l);
 if(!granny){
 M(-30,-9);L(-25,-9);L(-20,15);L(-11,13);L(-7,24);L(-31,24);closep();paintPath(upper,l*.65);
 M(24,22);B(24,11,30,4,41,0);B(53,3,59,10,58,22);closep();lilac(0,22);finish(l*.76);
 for(int i=0;i<3;i++){D x=9+i*7,y=-12+i*7;e(x,y,3.7,3.7,0x243593,l*.55);line(x,y,x+9,y-5,5.7,ink);line(x,y,x+9,y-5,3.7,wh);}
 for(int j:{-1,1}){tr(12,-15,j*.35);oval(j*9,-4,9,4.4,-.3*j,red,l);oval(j*10,-4,4.8,1.37,-.3*j,0x821131);pop();}
 e(12,-15,5,4,red,l);
 }else{e(23,-9,9,6,amber,2);e(23,-9,4,3,wine);}
 grad(wh,granny?0xcc9c83:0xc3c8eb,20,17);R(-33,21,92,15,6,none,l);
 line(-31,29,56,29,1.6,granny?wine:0x5270d9);
 if(macro)for(int j=0;j<15;j++)line(-28+j*5.8,32,-28+j*5.8,35,.6,crease);
 if(gold)bell(a,t,macro);
}
void pinch(D t){
 // thumb hides the knot until release, index rises before the wrist withdraws
 D out=sm(t,.87,1.57),u=sm(t,.55,.96),q=sm(t,.05,.52);
 tr(413+638*out-27*(1-q),198-227*out-9*(1-q),-.29-.16*out,1.12);
 tr(351,0);lilac(-56,111);R(-125,-56,220,118,38,none,2.8);
 grad(0xb74869,0x501736,-93,186);R(15,-97,490,202,33,none,4);R(-25,-91,71,190,21,wine,3);
 for(int j=-3;j<4;j++)line(-14,22*j,31,22*j,1.9,0xac506b);
 R(-96,-65,48,134,10,0x724022,2);clockface(-72,0,1.69,.4+t*5);pop();
 for(int j=1;j<=2;j++){tr(164,j*22,.3*j+u*.28);lilac(-24,48);R(-81,-24,118,48,23,none,2.6);pop();}
 M(254,-44);B(208,-51,162,-98,97,-74);B(51,-60,11,-40-35*u,-4,-20-43*u);B(-28,15-43*u,16,26-43*u,38,7-33*u);L(91,-16);B(94,66,138,80,183,70);L(254,53);lilac(-78,156);finish(2.6);
 curve(75,-47,87,-43,93,-31,92,-25,2,crease);
 tr(138,42,-.28-.46*u);
 M(51,-6);B(20,-49,-24,-54,-74,-62);B(-112,-71,-119,-85,-140,-75);B(-167,-65,-164,-32,-130,-20);B(-64,10,-19,43,27,24);lilac(-74,110);finish(2.65);
 oval(-126,-55,20,13,.36,0xffebef,1.6,crease);
 curve(-85,-47,-90,-46,-96,-35,-95,-28,1.6,crease);
 curve(-80,-45,-86,-38,-87,-34,-87,-28,1.5,crease);pop();pop();
}
void intro(D t){
 plate(false,1.44);R(0,0,960,540,0,0xffca82,0,ink,.2);
 e(406,479,350,23,ink,0,ink,.18);
 tr(350,281,0,5.35);R(-23,-98,40,91,7,0x263281,1.2);R(-26,-42,46,11,2,0x334398,1.1);R(-18,-31,32,21,4,wh,1);
 D u=max(0.,t-.65);sneaker(t,-.65*exp(-2*u)*cos(12*u),1,1);pop();
 pinch(t);glint(418,302,sm(t,1.48,1.96),wh);hit("TING!",745,152,-.13,.89,bounce(t,1.42));
}
void paddle(D x,D y,D r,D s){
 tr(x,y,r,s);
 e(-5,2,31,27,wh,3.2);R(-9,-128,18,181,9,0xfdb246,3.6);
 e(0,-127,68,68,red,4);e(0,-127,59,59,red,3,0xffbca4);
 for(int i:{-1,1})line(-26,-127-i*26,26,-127+i*26,17,wh);
 for(int i=0;i<3;i++){lilac(-22+i*15,16);R(-14,-23+i*15,42-i*3,18,9,none,2.8);}
 oval(-18,-6,11,23,.78,wh,3);pop();
}
void droplet(D x,D y,D p){
 if(p<.01)return;tr(x,y,0,p);M(0,-25);B(2,-16,16,-1,16,8);B(16,29,-16,29,-16,8);B(-16,0,-4,-15,0,-25);closep();paintPath(0x53d6ff,2);e(-6,6,3,6,wh);pop();
}
// Duck deforms around the ground line, top is exactly -100 in rest space.
void duck(D x,D y,D s,D h,D t){
 tr(x,y,0,s*(1+.33*(1-h)),s*h);
 M(-37,-1.7);B(-61,-3,-78,-35,-71,-61);B(-42,-36,-19,-65,15,-60);B(57,-58,66,-16,35,-2);closep();
 grad(0xffec4c,0xff9a0f,-64,65);finish(3.4);
 grad(0xffff81,0xfeb123,-100,69);e(22,-66,33,32.3,none,3.4);
 e(33,-73,5.6,7.4,ink);e(35,-76,1.9,2,wh);
 e(14,-60,7,4,0xff9753);
 M(50,-62);L(70,-63);B(80,-62,68,-44,54,-47);L(47,-53);closep();paintPath(0xff6819,3);
 curve(52,-56,57,-55,64,-56,69,-57,1.9,0xc4401c);
 M(-48,-40);B(-18,-26,-1,-56,9,-30);B(13,-12,-31,-7,-48,-40);closep();paintPath(0xffdb28,2.8,0xd67718);
 curve(-30,-30,-25,-30,-19,-32,-15,-32,3,0xfff999);pop();
}
void walk(D t,D x,D bottom,D sc,D steps,D stride,bool loud=false){
 int k=int(floor(steps));D u=steps-k,a=sm(u,.04,.96),p=pow(sin(PI*u),2),shift=((k+sm(u,0,1))*stride);
 if(F>=324&&F<378)a=sm(u,.123,.877);
 D body=shift+10,ankle=-32,cy=ankle-289-10*p+17*pulse(t,3.27,.086);
 D gaze=sm(t,3.53,3.82)*(loud?1:0);
 tr(x,bottom,0,sc);
 glow(body+17,0,181,18,ink,.24);
 for(int i=0;i<2;i++){
 bool swing=i==1-k%2;
 D X=(k+(swing?2*a-.5:.5))*stride,Y=ankle-(swing?pow(p,.69)*(loud?96:91):0)-(i?0:6);
 Pt hip={body+(i?-1:1)*24*cos(PI*steps),cy+145};
 Chain leg=solve(t,i?"legNear":"legFar",hip,{X,Y},85,86,-1);
 if(getenv("PLANT"))fprintf(stdout,"%d,%d,%d,%.4f,%.4f,%.4f\n",F,i,int(swing),X,Y,sc);
 glow(X+8,(i?0:-6),59,6,ink,.48*(swing?1-p:1));
 for(int j=0;j<=1;j++){M(hip.x,hip.y);L(leg.e.x,leg.e.y);L(X,Y);stroke(j?42:49,j?(i?0x323986:0x242257):ink);}
 D swingA=swing?.19*sin(2*PI*u)*p:0;
 D delay=max(0.,t-3.22),theta=loud?(-.72*sin(21*delay)*exp(-2.4*delay)-.52*p):-.077*sin(6.28*steps);
 tr(X,Y,swingA,.87);sneaker(t,theta,i);pop();
 }
 tr(body,cy);
 D yaw=cos(steps*PI),tense=sm(t,3.19,3.32)*(1-sm(t,3.57,3.71));
 for(int i=0;i<2;i++){
 D dir=i?-1:1;
 Pt base={71*dir,47},end={base.x+dir*(32+38*yaw),base.y+117-24*abs(yaw)-37*tense};
 auto l=solve(t,i?"armNear":"armFar",base,end,71,73,i?1:-1);
 arm(l,blue,24);flat(end.x+6,end.y+10,1.24-.7*dir*yaw,.96,.24+tense*.84,!i);
 if(!i)coat(0,0,1,false);
 }
 tr(17,-71,.115-.21*gaze-.14*tense);
 child(t,.74-1.75*gaze,.58-1.1*gaze,loud?.87+.55*tense:.58,tense>.4||gaze>.2?-.7:(loud?.48:-.3),.68-1.47*gaze);pop();
 if(gaze>.1)droplet(94,-93,.91*gaze);
 pop();pop();
}
void closeJudge(D t){
 plate(0,1.39,570,220);
 D p=sm(t,4.31,4.63),w=pulse(t,4.67,.107);
 tr(678,358,0,1.4);coat(0,0,1,1);
 arm(solve(t,"armB",{63,43},{115,158},84,78,-1),wine,26);flat(119,170,1.84,1,.3);
 tr(-8,-73,.065-.12*p+.068*w);gran(t,-.79,.11,.72,-.26,-.43);pop();
 Pt wrist={-137-34*p,173-176*p-12*w};
 arm(solve(t,"judge",{-64,46},wrist,86,81,-1),wine,24);
 paddle(wrist.x-8,wrist.y,-.71+.61*p+.12*w,1.09);
 pop();say("Lại từ đầu!",151,73,257,bounce(t,4.79),false);
}
void resolve(D t){
 D u=sm(t,6.32,6.59),v=sm(t,6.94,7.19);
 plate(0,1.63,240);
 if(u>.001){
 R(0,0,960,540,0,0x250f51,0,ink,u*.89);
 for(int j=0;j<62;j++){D a=j*2.4,r=240+fmod(77*j+t*640,410.);
 line(480+r*cos(a),270+r*sin(a),480+(r+140)*cos(a),270+(r+140)*sin(a),j%5+1,j%4?0xffc461:wh,u*.52);}
 }
 tr(480,293-23*u,0,1.69+.2*u);
 coat(0,100,1,false);
 tr(0,0,-.097+.136*u);child(t,-.97+1.62*u,-.4+.47*u,1.17-.64*u,u<.4?-.73:-.31,-.38+.44*u);
 if(u>.01){
 save();ep(0,0,110,109);cairo_clip(cr);
 M(-115,-87+u*36);B(-44,-69+u*37,29,-66+u*37,120,-87+u*37);L(116,-47+u*35);B(20,-29+u*36,-20,-29+u*36,-115,-47+u*35);closep();paintPath(red,2);pop();
 e(0,-63+u*37,11,11,amber,2);star(0,-63+u*37,9,1,ink);
 for(int j:{-1,1})line(18*j,12,56*j,-1,8,plum);
 }pop();pop();
 if(v>.001)hit("NINJA!",480,474,-.027,1.04,bounce(t,6.94));
 if(u<.6)hit("?!",737,102,.18,1.2,1-u);
}
void calendar(int d){
 tr(d==5?837:114,94,-.07);R(-85,-56,170,115,15,0xfff4d9,4);R(-85,-56,170,41,12,red,4);
 for(int i:{-1,1})R(i*45-7,-66,14,25,6,wh,3);
 textAt("NGÀY",0,-35,21,wh);textAt(to_string(d).c_str(),0,19,53,ink);pop();
}
void practice(D t){
 if(F<246){
 plate(0);D p=sat((t-8.16)/1.52);
 for(int i=0;i<4;i++)e(169+128*i,486,37,7,0xef8842,2,0xfff0ba);
 walk(t,214,480,.78,3*p,164);calendar(2);
 }else if(F<286){
 plate(0,1.45,70,470);
 D p=sm(t,9.60,10.74),u=sm(t,10.59,11.15),a=.2*(1-u),X=mix(110,593,p),Y=mix(245,448,p);
 e(480,450,226,14,ink,0,ink,.11+.23*p);
 tr(X,Y,a,4.37);tr(-51,-36);
 R(-23,-115,41,105,8,0x26317b,1.3);R(-24,-40,44,10,3,0x454698,1);R(-17,-30,31,16,3,wh,1);
 sneaker(t,-a+.13*(1-u)*sin(t*10),true,true);pop();pop();
 calendar(5);if(u>.02)glint(498,437,u,wh);
 }else{
 plate(0);D p=sat((t-11.44)/1.26);
 walk(t,245,480,.79,2*p,160);
 calendar(7);D q=bounce(t,12.35);
 if(q>.01){tr(760,154,-.13,q);e(0,0,73,73,0x25bb88,5);e(0,0,62,62,0x25bb88,3,wh);M(-33,1);L(-8,26);L(34,-26);stroke(17,wh);pop();}
 }
}
void nightWalk(D t){
 plate(1);
 duck(373,485,.355,1,t);
 walk(t,220,485,.85,2*sat((t-13.04)/1.88),172);
}
void crib(D t,bool awake){
 plate(1,1.93,920,373);D p=awake?sm(t,21.86,21.98):0;
 for(int j=0;j<12;j++){D x=j*92-38;R(x,0,18,540,9,0xc07f6d,3,0x472350);}
 grad(0xd2a183,0x8d4955,19,43);R(-40,15,1070,52,9,none,4);
 for(int i=0;i<4;i++){D x=114+i*227,y=128+23*cos(i*6.9)+9*sin(t*2+i);
 line(x,51,x,y,2,0xf1d8aa);tr(x,y,.15*sin(t*2+i));
 for(int j=0;j<10;j++){D a=PI*j/5-PI/2,r=j%2?16:32;if(!j)M(0,-r);else L(cos(a)*r,sin(a)*r);}closep();paintPath(i%2?amber:mint,3);pop();}
 R(-65,336,1070,230,53,0xdad5ff,5);oval(309,347,271,130,-.11,0xffdeb7,4);
 D breath=sin(t*4.4);tr(345,305+breath*2-24*p,-.12+.17*p,1.28);
 e(0,0,115,106,wh,3.8);curve(-21,-97,23,-149,55,-80,8,-82,5,plum);
 for(int i:{-1,1}){
 tr(i*46,6);
 e(i*16,28,21,9,0xffc4c8);
 if(p<.07){curve(-21,0,-13,14,11,15,22,0,6,plum);line(i*16,5,i*26,6,4,plum);}
 else{e(0,0,26,32*p,ink,3);e(6,-11*p,7,8*p,wh);e(-5,15*p,3,3*p,wh);}
 curve(-15,-25-20*p,-4,-32-20*p,7,-32-20*p,15,-27-20*p,4);
 pop();}
 tr(0,53+3*breath,0,.97+.04*breath);
 e(0,0,34,24,0x5ecfc6,3);e(0,5,19,16,0xff967a,3);e(0,19,12,12,0xffc679,4);e(0,19,6,6,0xb95057);pop();pop();
 tr(497,396-5*breath-18*p,-.05);
 M(-37,89);B(-19,-147,103,-187,246,-146);B(366,-133,439,-63,496,25);L(525,223);L(-55,228);closep();grad(0x94e1df,0x3c78a8,-161,199);finish(4.5);
 curve(19,-37,24,-76,73,-142,136,-150,20,0xffdf9e);
 for(int j=0;j<7;j++)star(93+j*51,-42-(j%3)*23,14,1,0xfff1c9);
 pop();
 grad(0xd8956a,0x92495c,442,84);R(-41,452,1070,61,14,none,5);line(0,461,960,461,6,0xffdfac,.59);
 for(int x=12;x<990;x+=129)R(x,508,23,61,4,0xa96452,4);
 if(!awake){for(int i=0;i<3;i++){
 D z=fmod(t*.7+i/3.,1.);
 tr(519+84*z,240-168*z,-.14+.35*z,.54+z*.58);textAt("Z",0,0,39,wh);pop();}}
 else hit("!!",600,164,.12,1.5,p,red);
}
void hush(D t){
 plate(1,1.33,743,377);
 D p=sm(t,17.17,17.66),q=sm(t,17.42,17.74);
 tr(396,369,0,1.49);coat(0,0,1,false);
 tr(0,-71,.06-.11*p);child(t,.93-1.81*p,.63-.87*p,.9-.24*p,p>.61?-.32:.83,.58-.99*p);pop();
 Pt w={63-86*q,159-121*q};
 arm(solve(t,"hush",{72,58},w,81,81,-1),blue,26);
 tr(w.x,w.y,.11,.98);e(0,0,28,25,wh,3.3);
 R(-9,-65,20,61,10,wh,3.3);R(-29,-25,19,30,9,wh,3.3);R(-43,-16,17,26,8,wh,3.3);
 oval(13,1,12,22,-.76,wh,3.1);pop();pop();
 say("Suỵt…",702,154,199,bounce(t,17.68),true);
}
void follower(D t){
 plate(1,1.15);
 D look=sm(t,19,19.49),p=sm(t,19.36,19.93);
 tr(388+128*p,355-18*p,0,1.29);
 coat(0,0,1,1);tr(0,-70,-.1+.14*look);gran(t,.9,-.18+.27*look,.63,.89,.42+.27*look);pop();
 Pt w={160+41*look,109-70*look};
 arm(solve(t,"grannyWalk",{66,56},w,78,81,1),wine,24);flat(w.x+14,w.y,.22,1,.87);pop();
}
void squeak(D t){
 plate(1,1.8,377,507);D q=sm(t,19.91,21.09);
 D x=542,h=1-.67*sm(t,21.09,21.25)+.065*pulse(t,21.42,.062);
 D y=466-219*h;
 e(x,464,234,18,ink,0,ink,.31);
 duck(x,466,2.19,h,t);
 tr(x-79-(1-q)*627,y-106-(1-q)*111,-.26*(1-q),2.94);
 R(-20,-130,40,117,4,0x3b2e57,2);
 R(-23,-44,46,32,6,0xebcdaa,1.6);sneaker(t,0,false,false,true);pop();
 if(t>21.2){hit("CHÍT!",763,187,-.16,1.21,bounce(t,21.2,.13),0xffff68);glint(544,410,sm(t,21.2,21.57),wh);}
}
void endShot(D t){
 D p=sm(t,23.16,23.62),u=sm(t,23.65,23.99),v=sm(t,24,24.27);
 plate(1,1.39-.35*p);
 tr(435-223*p,380-61*p,0,1.76-.57*p);coat(0,0,1,1);
 tr(0,-71,.14*sm(t,22.83,23.14)-.24*u);
 gran(t,.37+.46*p,.89-.92*p,1.37-.96*v,v<.48?-.7:-.26,.27+.11*p);pop();
 droplet(-85,-57+80*v,.78*bounce(t,23.15));
 for(int i:{-1,1}){
 Pt w={i*(93.-58*v),151-49*v};
 arm(solve(t,i>0?"oopsL":"oopsR",{i*67.,53},w,75,74,-i),wine,23);
 flat(w.x,w.y-4,1.42+(i>0?1.96:-1.72)*v,1,.2);}
 pop();
 tr(1435-675*p,381,0,1.18);coat(0,0,1,0);
 tr(0,-75,-.05-.12*u);child(t,-.92,-.56,.66,u>.6?.77:-.27,-.44);pop();
 Pt w={-116-31*u,158-180*u-7*pulse(t,24,.08)};
 arm(solve(t,"returnX",{-66,51},w,77,79,-1),blue,23);
 paddle(w.x-12,w.y,-1.02+.96*u+.1*pulse(t,24.02,.12),1.03);
 pop();
 say("Đến lượt bà!",762,83,322,bounce(t,24.19),false);
}
void scene(D t){
 F=round(t*25);
 if(F<58)intro(t);
 else if(F<108){plate(0);walk(t,340,488,.87,sm(t,2.38,3.23),138,1);if(t>3.18)hit("LENG KENG!",769,351,-.12,.66,bounce(t,3.19));}
 else if(F<150)closeJudge(t);
 else if(F<203)resolve(t);
 else if(F<324)practice(t);
 else if(F<378)nightWalk(t);
 else if(F<423)crib(t,false);
 else if(F<468)hush(t);
 else if(F<498)follower(t);
 else if(F<546)squeak(t);
 else if(F<571)crib(t,true);
 else endShot(t);
}
#include "main.h"
