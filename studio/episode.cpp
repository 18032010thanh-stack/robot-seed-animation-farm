#include "render.h"
#include "tools.h"
void insert(int f){
 Model::picture(f,atoi(getenv("SIZE")?getenv("SIZE"):"1440"));
}
void interior(int i=0,D z=1,D x=480,D y=270){
 draw(load(i==1?"bg/k.png":i==2?"bg/n.png":i==3?"bg/b.png":"bg/w.png"),x*(1-z)-2,y*(1-z)-2,960*z+4,540*z+4);
 if(i==2)R(0,0,960,540,0,0x241860,0,ink,.25);
}
void coin(D x,D y,D size,D a=0){
 tr(x,y,a,size);for(int i=0;i<10;i++){
 D r=i%2?25:43,theta=PI*.2*i-PI*.5;
 if(i==0)M(0,-r);else L(cos(theta)*r,sin(theta)*r);}
 closep();grad(0xffff84,0xff961b,-30,58);finish(3);
 for(int j:{-1,1}){e(j*9,-2,3,4,ink);e(j*14,5,4,2,rose);}
 curve(-5,5,0,10,1,10,5,5,2);line(0,-43,0,-51,4);e(0,-55,8,8,red,2);pop();
}
void desk(){
 grad(0xfbc77e,0xd68155,400,117);M(-50,408);L(1010,408);L(1080,549);L(-110,549);closep();finish(5);
 for(int i=0;i<7;i++)line(81+i*139,411,6+i*163,545,2,coffee,.29);
 e(485,471,298,54,0x8c3e45);e(486,468,286,51,0xa04460,3,0xffd897);
}
void marker(const char*s,D x=480,D y=478,int w=446,int fs=29){
 R(x-w*.5+2,y-29,w,64,29,0x110b30,0,ink,.25);R(x-w*.5,y-32,w,64,28,ink,3,0xf7d698);textAt(s,x,y,fs,wh);
}
void point(D x,D y,D a,D z){
 tr(x,y,a,z);e(0,0,28,25,wh,3.3);
 R(-9,-68,20,61,10,wh,3.3);R(-30,-25,19,30,9,wh,3.3);R(-44,-16,17,26,8,wh,3.3);
 oval(13,1,12,22,-.76,wh,3.1);pop();
}
void sweat(D x,D y,D u){
 if(u<.02)return;tr(x,y,0,u);M(0,-25);B(4,-12,26,12,8,18);B(-12,27,-22,8,0,-25);paintPath(0x54cdfc,2);e(-4,3,3,5,wh);pop();
}
void closeup(D t,bool granny,D mood,D gaze,D lift,D tilt,D lid,D x=480,D z=1.66){
 tr(x,240,0,z);coat(0,84,1,granny);
 tr(0,4*sin(3*t),tilt);
 if(granny)gran(t,gaze,lift,lid,mood,gaze*.52);
 else child(t,gaze,lift,lid,mood,gaze*.36);pop();pop();
}
void wide(D t,D challenge,bool prize=false){
 interior(t>30?2:0);
 for(int i=0;i<2;i++){
 bool b=i;D d=b?-1:1,z=b?1.01:.94,who=b?726:233;
 D v=sm(challenge,.08,.85);
 tr(who,b?259:285,0,z);
 coat(0,0,1,b);
 arm(solve(t,b?"grandOuter":"kidOuter",{-d*68,42},{-d*119,164},85,84,int(d)),b?wine:blue,24);
 flat(-d*114,173,1.4,1,.44);
 tr(10*d,-72+.8*sin(t*4),.065*d*(1+.61*sin(2*t)));
 if(b)gran(t,-.8,.17,.76,.74,-.43);
 else child(t,.87,.15,1.12-.42*v,v>.6?.63:-.72,.6);pop();
 Pt w={d*(109+88*v),107-56*v-21*sin(t*3)};
 arm(solve(t,b?"grandOffer":"kidTake",{d*65,57},w,85,86,int(d)),b?wine:blue,23);
 if(!b||!prize)flat(w.x+16*d,w.y-7,b?3.5:-.36,1,.86,b);
 if(b&&!prize){
 D dx=t>10&&t<13?-47*(1-sm(t,11.03,11.57)):0;
 coin(w.x-27+dx,w.y-37-dx*.82-6*pulse(t,11.27,.18),.68,.17);}
 if(b&&prize){
  flat(w.x-15,w.y,3.42,1,.6,true);
  tr(w.x-27,w.y-54,-.03);R(-65,-23,130,52,9,mint,3);R(-69,-26,138,21,4,0x61ece5,3);R(-9,-25,18,52,2,red,2);coin(0,0,.35);pop();}
 pop();}
 desk();
}
void glass(D x,D y,D r,C c){
 e(x,y,r,r,c,2.2,0xe3fcff,.49);e(x-r*.34,y-r*.42,r*.23,r*.13,wh);
}
void dish(D x,D y,D w,int j){
 tr(x,y,0,w/170);M(-89,0);L(89,0);B(75,18,66,21,52,21);L(-47,21);B(-67,20,-77,16,-89,0);closep();
 grad(wh,0xc5c0e9,1,19);finish(3);
 e(0,0,89,10,0xfff7db,3);e(0,0,66,6,0xeddac0,1.6);
 curve(-81,7,-57,13,40,14,81,7,2,j%2?teal:0xdd5b52);
 pop();
}
void wash(D t,D tm,int piles,bool sad){
 interior(1);
 D L=sin(8*tm),B=sin(3.6*tm),Y=223+6*B;
 tr(474,Y,0,1.02);coat(0,0,1,false);R(-68,73,136,116,22,0xff734a,3);
 tr(0,-80,.07*B);child(t,.46*B,.95,sad?.55:.9,-.31,.18*B);sweat(-76,20+18*B,.95);pop();
 Pt w1={-84+8*L,133+4*B},w2={50+29*L,118+11*B};
 arm(solve(t,"washL",{-63,46},w1,81,76,1),blue,25);
 arm(solve(t,"washR",{63,46},w2,81,76,-1),blue,25);
 tr(-19,132+4*B,.14*L);e(0,0,88,86,wh,4);e(0,0,71,70,0xfff3dd,4,teal);e(0,0,48,48,0xece4e1,1.5,crease);
 for(int i=0;i<5;i++)e(-27+16*i,11*sin(i*4),4+i,4,0xcd7437,0,ink,.6);pop();
 flat(w1.x-5,w1.y,.35,1.05,.36);
 tr(w2.x-35,w2.y-9,-.37*L);R(-42,-17,88,49,12,amber,3);R(-43,-20,90,16,4,teal,2);flat(22,0,3.4,.99,.46,true);pop();pop();
 for(int i=0;i<19;i++){D q=fmod(tm*.68+i*.15,1.);
 glass(449+106*sin(i*1.52)+15*sin(i+tm*4),413-q*(58+i%4*21),6+(i%5)*3,0x8beafa);}
 R(-10,416,990,146,0,0xb47d5f,3);R(-10,424,990,28,9,0xeab573,4);
 grad(0x7ab5c2,0x447a9b,433,110);R(245,425,469,151,29,none,5);
 R(217,412,517,31,13,0xcbeced,4);line(231,419,704,419,4,wh);
 curve(680,408,679,203,584,211,582,326,32,ink);curve(680,408,679,203,584,211,582,326,24,0x89b1d3);curve(674,390,677,242,586,233,584,317,5,wh,.7);
 R(564,306,37,27,6,0xa8d3eb,3);line(582,334,582,410,16,0xb8faff,.9);
 for(int i=0;i<4;i++){D y=339+fmod(i*20+tm*160,67.);line(579,y,579,y+7,3,wh);}
 for(int j:{-1,1}){
 int num=min(15,piles+(j==1?-2:0));
 for(int i=0;i<num;i++)dish(480+354*j+7*sin(i*1.98),415-i*20,188,i);
 }
}
void pairhands(D t,D w){
 interior(t>30?2:3);insert(700+int(min(99.,max(0.,w))));
}
void phone(D t,D u){
 interior(2,1.35);
 tr(480,260,-.034+.034*sm(u,0,.21),.86);
 R(-483,-251,966,502,53,0x140932,5,0xa398dc);R(-471,-239,942,478,48,0x412157,3,0x604379);
 save();box(-453,-223,906,446,36);cairo_clip(cr);
 tr(-480,-270);interior(3);insert(800+int(min(99.,max(0.,u*99))));pop();pop();
 e(-424,-182,10,10,red);textAt("0,25×",-357,-183,26,wh);
 line(-394,191,400,191,7,wh,.7);line(-394,191,-394+794*u,191,7,red);e(-394+794*u,191,12,12,red);
 for(int j:{-1,1}){
 tr(j*473,137,0,-j,1);
 tr(-12,19,2.10);R(-14,-43,360,88,24,blue,4);R(0,-41,32,82,6,blue,4);pop();
 e(0,0,42,60,wh,4);
 for(int n=0;n<3;n++)R(-36,-33+21*n,50,22,10,wh,3);
 oval(23,-26,39,15,-.81,wh,3);pop();}
 pop();
}
void clockShot(D t){
 interior(2,1.6);tr(480,230,0,1);
 R(-309,-130,618,284,43,0xde5f44,6);R(-276,-92,552,205,27,0x221743,5,0x863053);
 for(int i:{-1,1})R(i*197-32,154,64,26,8,ink);
 bool past=t>=62;
 textAt(past?"00   00":"23   59",0,6,144,past?0xff6079:0x69f7c7);
 if(fmod(t,1)<.66)for(int i:{-1,1})e(0,7+i*25,10,10,past?red:mint);
 if(past)glint(238,-102,sm(t,62,62.5));
 pop();
}
void card(D t){
 D r=sm(t,54.3,55.1);
 tr(480,680-426*r,-.1+.13*r,.72+.28*r);
 R(-330,-187,660,374,33,0xffefcc,6);R(-314,-170,628,340,24,0xfff6d8,3,0xe5a843);
 line(-246,-112,246,-112,3,0xedac4c);
 textAt("PHẦN THƯỞNG",0,-139,24,0x963551);
 textAt("MIỄN RỬA BÁT",0,-45,60);
 for(int i:{-1,1})coin(i*236,50,.79,i*.19);
 D q=sm(t,56.45,56.72);
 if(q>.01){tr(0,51,-.05,q+.12*pulse(t,56.65,.066));R(-174,-40,348,80,11,crim);textAt("HÔM NAY",0,0,46,wh);pop();}
 textAt("Ký tên • Bà ngoại",0,133,25,0x884758);
 flat(-303,115,-.59,1.87,.4);flat(309,112,3.74,1.87,.4,true);pop();
}
void choose(D t,bool right,D s){
 interior(t>=40?2:0,1.36);D u=sm(s,0,.41);
 tr(right?257:685,349,0,right?1.43:-1.43,1.43);coat(0,0,1,false);
 tr(0,-71,-.04+.17*u);child(t,1,-.31,.63,.72,.64);pop();
 Pt w={112+92*u,95-84*u};arm(solve(t,"choice",{65,37},w,88,86,1),blue,25);
 point(w.x+21,w.y-8,1.36,1.06);pop();
}
void scene(D t){
 F=round(t*25);
 if(F<50){pairhands(t,F*.64);hit("TAY NÀO?",480,102,-.025,1.14,bounce(t,0,.3));}
 else if(F<113){wide(t,sm(t,2.2,3.8));marker("Đoán đúng, khỏi rửa bát!",480,470,557);}
 else if(F<175){wash(t,t-4.52,4+int(11*sm(t,4.62,6.35)),true);marker("Cả đống này á?!",480,475,360);}
 else if(F<275){interior(3);insert(F+75);}
 else if(F<325){wide(t,1-sm(t,11.6,12.58));marker("Bà giấu đi ạ!",480,472,310);}
 else if(F<400){
  D v=sm(t,13,15.6),a=v*PI*4;
  interior(3);tr(480,330,0,1.35);coat(0,0,1,true);tr(0,-66,.04*sin(a));gran(t,sin(a),.6,.49,.76);pop();
  for(int i:{-1,1}){
   Pt w={i*(81.+51*cos(a)),107+i*36*sin(a)};
   arm(solve(t,"shuffle",{i*61.,43},w,70,71,-i),wine,23);
   flat(w.x,w.y-21,-PI/2+.27*i,1.4,.02,i==1);
   if(i==1)clockface(w.x,w.y+5,.63,a);}
  pop();
 }
 else if(F<445){choose(t,true,t-16);say("Bên phải!",687,150,266,bounce(t,16.31));}
 else if(F<500){pairhands(t,38+60*sm(t,17.86,19.5));if(t>19.1)hit("Ơ?!",481,374,-.13,1.2,bounce(t,19.1),red);}
 else if(F<575){wash(t,t-20,9,true);marker("Lần thứ nhất",480,475,330);}
 else if(F<675){
  int j=(F-575)/50;D r=(F-575-j*50)/25.;
  if(r<.83){choose(t,j==1,r);hit(j?"PHẢI!":"TRÁI!",j?696:245,184,-.09,1.1,bounce(r,.11));}
  else{wash(t,t-23,12+j*3,true);marker(j?"Lần thứ ba":"Lần thứ hai",480,475,330);}
 }
 else if(F<750){
  D u=sm(t,27.64,27.93),v=sm(t,28,28.57);interior(1,1.37);
  closeup(t,false,-.31,.75-1.72*u,.81-.76*u,-.16*v,.52+.61*u,553);
  tr(-114+312*v,618-340*v,-.21);tr(-43,114,2.24);R(-28,-31,273,72,21,blue,4);pop();R(-72,-129,144,258,17,0x321a5d,5);R(-63,-112,126,219,5,0x63b4ff);
  e(0,0,44,44,wh);M(-12,-20);L(25,0);L(-12,20);closep();paintPath(red);flat(-44,87,-.69,1.48,.22);pop();
  marker("Mẹ có quay lại mà!",480,488,424);
 }
 else if(F<900){
  D u=.09+.79*sm(t,30,32.5)-.55*sm(t,32.78,33.61)+.43*sm(t,33.8,35.4);
  phone(t,u);
  if(t>35){D q=sm(t,35,35.32);e(585,306,72,73,0xffcf54,6,amber,.13*q);}
 }
 else if(F<960){
  D a=sm(t,36,36.53),b=sm(t,36.88,37.31);
  interior(2,1.42);
  closeup(t,false,b>.3?.7:-.68,.8,-.26+.26*b,-.13+.16*a,1.34-.77*b,473,1.73);
  glint(651,121,sm(t,36.38,36.91));marker("Khoan… dây đồng hồ!",480,477,468);
 }
 else if(F<1020){interior(2,1.13);closeup(t,true,.77,-.8,.48,.08*sin(t*3),.59,629,1.44);say("Thử lại nhé?",238,187,313,bounce(t,38.65),false);}
 else if(F<1080){pairhands(t,3+26*sm(t,40.85,42.8));marker("Lần cuối",480,477,246);}
 else if(F<1125){choose(t,true,t-43.2);say("Cả hai đều trống!",688,152,392,bounce(t,43.47));}
 else if(F<1180){interior(3);insert(800+int(78*sm(t,45,46.88)));if(t>46.43)glint(606,346,sm(t,46.43,47.15));}
 else if(F<1225){interior(2,1.3);D v=sm(t,47.35,47.95);closeup(t,true,v>.55?.65:-.72,-.81,.38,.062+.06*v,1.39-.8*v,600,1.38);say("Bị bắt bài rồi!",219,177,330,bounce(t,47.62),false);}
 else if(F<1325){interior(3);insert(F-1075);}
 else if(F<1375){
  interior(2,1.24);e(482,419,362,51,ink,0,ink,.2);
  insert(900+F-1325);if(t>54.3)card(t);}
 else if(F<1450){interior(2,1.52);card(t);}
 else if(F<1500){D q=sm(t,59.36,59.73);interior(2,1.19);closeup(t,false,q>.49?-.74:.95,.26-q*1.25,-q*.72,.15-.28*q,.72+.48*q,495);
  if(t<59.56)hit("THẮNG RỒI!",479,467,-.04,.93,bounce(t,58.1));}
 else if(F<1585){clockShot(t);if(t>=62)marker("Sang ngày mới",480,477,372);}
 else{wash(t,t-63.4,15,true);if(t>64.7)marker("Mai cháu chơi từ sáng!",480,479,515);}
}
#include "main.h"
