const C wine=0x7f2c4b,coffee=0x66372e,plum=0x331575,blue=0x0860ef,rose=0xffb6bd,hair=0x98807d;
D eyeBeat=0,eyeStrain=0,voiceOpen=0,smirk=0;int speakerRole=0;
void eyes(D t,D x,D y,D gx,D gy,D lid,D sc,bool glasses){
 tr(x,y,0,sc);
 D tm=fmod(t+speakerRole*.683,8.3);
 D shut=1-pulse(tm,1.8,.069)-pulse(tm,4.3,.061)-pulse(tm,7.68,.077);
 D h=clamp(lid*shut*(1+.18*eyeBeat-.25*eyeStrain),0.,1.21);
 if(h<.16)curve(-23,9,-11,21,11,21,24,6,5.4,plum);
 else{
 D Y=29-44*h,X=10*gx;
 save();ep(0,0,35,37);cairo_clip(cr);
 M(-41,Y-1);B(-9,Y-5,12,Y-4,42,Y+2);L(43,48);L(-41,48);closep();cairo_clip(cr);
 grad(0xd5c9ee,0xfffdfb,Y,21);e(0,0,35,39);
 grad(0x200d4c,0x8457af,-8,47);e(X,5+gy*8,22,28,none,2.8,plum);
 e(X+1,4+gy*8,14,18,0x281548);
 curve(X-11,24+gy*8,X-4,31+gy*8,X+3,30+gy*8,X+10,25+gy*8,3.2,0xbe92ec,.8);
 e(X-6,-2+gy*8,5.9,5.9,wh);e(X+8,15+gy*8,2.8,2.8,0x98d7fa);
 pop();
 curve(-28,Y+1,-15,Y-3,12,Y-4,26,Y+1,6.1,plum);
 }
 if(glasses){e(0,0,37,38,0xffdbe3,4.3,0x502447,.05);
 curve(-31,-1,-31,-17,-13,-33,-6,-31,2.7,wh,.9);
 line(18,-24,28,-10,5,wh,.47);line(14,-18,25,-4,2.5,wh,.4);}
 else curve(-13,32,-6,35,5,36,11,32,2.3,0xb27cb4,.49);
 pop();
}
void mouth(D m){
 if(m<-.47||voiceOpen>.3){
 D wide=m<-.47?12:16,dp=10+12*voiceOpen;
 tr(0,-3,0,wide/14,dp/15);
 M(-14,0);B(-12,-4,7,-5,14,-2);B(15,21,-13,22,-14,0);closep();paintPath(0x3a164c,2.7);
 curve(-7,11,-3,7,3,7,7,11,4.8,0xff7990);
 if(voiceOpen>.4)curve(-10,-.7,-5,-.3,5,-1,10,-1.4,3.2,wh);
 pop();
 }else if(m<-.15)curve(-12,5,-8,-1,4,-5,12,0,5.6,plum);
 else if(m>.76){M(-20,-2);B(-6,2,11,2,21,-4);B(15,16,-11,20,-20,-2);closep();paintPath(wh,3.6,plum);}
 else curve(-17,0,-9,5+m*12,6,7+m*10,18,-2-3*smirk,6.1,plum);
}
void gran(D t,D gx,D gy,D lid,D m,D turn=0){
 // Reference features, local coordinates relative to face centre
 tr(-15*turn,-108,-.07);
 line(-62,0,65,0,9,ink);line(-62,0,65,0,5,0xfaa32b);e(64,0,7,7,0xf2708f,2);
 grad(0xc3a993,0x60405b,-34,68);e(0,0,41,36,none,3.2);curve(24,17,38,-29,-23,-36,-25,-6,2.6,0x735d60);curve(-25,-6,-26,29,17,18,11,-1,2.6,0x735d60);curve(11,-1,8,-9,-10,-12,-8,0,2.5,0x735d60);pop();
 Model::face(117,111);
 M(-119,16);B(-127,-40,-78,-119,1,-117);B(66,-117,126,-64,117,23);L(104,37);L(103,-4);L(86,-18);L(70,-20);L(53,-31);L(32,-35);L(10,-34);L(-20,-40);L(-55,-33);L(-70,-27);L(-79,-28);L(-99,-13);L(-111,19);closep();
 grad(0xcfb3a0,0x74556a,-104,126,-62,73);finish(3.3);
 for(int j=-2;j<=2;j++){D x=j*33;curve(x*.48,-107+abs(j)*3,x*.83,-97,x*1.11,-77,x*1.18+8,-47+abs(j)*6,3,j%2?0x685052:0xc5a7a3,.86);}
 for(int j:{-1,1}){
 tr(j*110,3,.01,j,1);
 M(8,-6);L(-5,-7);L(-13,12);L(-5,25);L(-13,44);L(-7,47);L(6,25);L(-2,12);closep();paintPath(hair,2.1);
 e(-3,49,7,7,0xffbf52,2.3);e(-5,47,2.5,2.5,wh);pop();}
 tr(48*turn,gy*5);
 for(int j:{-1,1}){
 D x=j*43,sz=.92-.12*j*turn;glow(x,61,39,16,0xff766f,.37);
 line(j*73,18,j*110-48*turn,5,3.1,coffee);
 eyes(t,x,29,gx,gy,lid,sz,true);
 tr(x,-14-5*lid-eyeBeat*6,.03*j+(m<-.2?j*.18:-.055*j));curve(-26,0,-13,-4,10,-4,27,-1,8,plum);pop();
 curve(j*39,67,j*44,71,j*45,76,j*43,80,1.9,0xd9b6bd);line(j*81,35,j*87,30,2,0xe4bdc8);
 }
 curve(-12,27,-5,19,4,18,12,27,3.5,coffee);
 tr(0,71+.8*gy,0,.83);mouth(m);pop();pop();
}
void child(D t,D gx,D gy,D lid,D mood,D turn,bool mom=false){
 if(mom){grad(0xbe712f,0x803425,-114,205);R(-118,-117,235,224,109,none,3.7);}
 Model::face(110,109);
 if(mom){
 M(-116,18);B(-139,-150,112,-166,117,-13);B(122,19,113,68,75,82);B(98,50,104,13,87,0);B(49,-31,5,-44,-43,-75);L(-90,-52);L(-112,-3);closep();grad(0xc47328,0x8d441d,-102,180);finish(3.5);
 for(int j=0;j<4;j++)line(-4+j*22,-108+j*6,15+j*25,-65+j*12,1.7,0x914328,.89);
 curve(-92,-45,-68,-73,-53,-55,-33,-78,3);curve(-92,-45,-68,-47,-52,-46,-33,-78,3);
 }else{curve(-78,-59,-65,-80,-35,-95,-14,-95,5.2,wh,.93);}
 tr(87*sin(.85*turn),gy*8-4,turn*.042,cos(.72*turn),1);
 for(int i:{-1,1}){
 D x=i*38,sz=.82-.165*turn*i;glow(x+i*10,51,36,16,0xff7183,.32);for(int k=0;k<3;k++)line(x+i*(15+6*k),47,x+i*(12+6*k),51,1.6,0xef7380,.49);
 eyes(t,x,20,gx,gy,lid,sz,false);
 tr(x,-12-6*lid-eyeBeat*7+i*smirk*4,(mood<-.16?-.21:.06)*i+eyeStrain*.21*i);
 curve(-21,0,-8,-2,9,-2,19,0,7.4,plum);pop();
 if(mom)curve(x+20*i,19,x+25*i,19,x+26*i,14,x+28*i,11,4.9,plum);}
 tr(0,58,0,.90);mouth(mood);pop();pop();
}
void coat(D x,D y,D sz,bool granny){
 tr(x,y,0,sz);
 if(granny){
 M(-65,0);L(55,0);B(90,54,84,160,114,204);B(65,216,-65,216,-114,204);B(-83,139,-91,38,-65,0);closep();grad(wine,0x5f203e,0,200);finish(3.6);
 M(-39,0);L(39,0);L(52,207);L(-49,207);closep();grad(0xffedbf,0xeac38f,40,155);finish(2.8);
 for(int i=0;i<4;i++)e(-57,54+36*i,6.7,6.7,0xe08628,2);
 for(int j:{-1,1}){tr(76*j,156,.02*j);R(-20,0,40,35,4,wine,2.6);line(-19,8,19,8,1.6);pop();}
 }else{
 grad(0x2b98ff,0x0046e4,0,186);R(-90,-14,180,182,39,none,3.8);R(-91,149,182,24,8,0x005bdf,3.1);
 grad(0x1583ff,0x0348ce,-36,100);R(-106,-48,212,100,47,none,4);
 for(int j:{-1,1}){line(20*j,49,17*j,95,6,ink);line(20*j,49,17*j,95,3,0x68edff);}
 M(-51,136);L(-42,105);L(44,105);L(53,136);stroke(2.4,0x193fa7);
 }pop();
}
C shade(C a,C b,D k){return Model::lerpC(a,b,sat(k));}
void barrel(D x,D y,D u,D v,D a,D b,C col,bool border){
 D d=hypot(u-x,v-y);tr(x,y,atan2(v-y,u-x));
 D o=border?2.55:0;
 a+=o;b+=o;
 if(border)src(ink);
 else{
   D t=atan2(v-y,u-x);D amount=.77*cos(t)-.5*sin(t);
   auto p=cairo_pattern_create_linear(0,-a,0,a);
   D q=.5+.5*tanh(amount*2.7);
   C dark=shade(col,0x241552,.35),bright=shade(col,0xfffaf4,.21);
   stop(p,0,shade(dark,bright,q));stop(p,.33,col);stop(p,.68,col);
   stop(p,1,shade(bright,dark,q));set(p);
 }
 M(0,-a);L(d,-b);B(d+1.32*b,-b,d+1.32*b,b,d,b);L(0,a);B(-1.32*a,a,-1.32*a,-a,0,-a);closep();paintPath();pop();
}
void sleeve(D x,D y,D X,D Y,D u,D v,C c,D r,bool timer=false){
 D a=atan2(v-Y,u-X);
 for(bool b:{true,false}){
  barrel(x,y,X,Y,1.07*r,.93*r,c,b);
  barrel(X,Y,u,v,.94*r,.84*r,c,b);
 }
 tr(u,v,a,r/22);
 grad(shade(c,wh,.12),shade(c,ink,.26),-21,42);R(-15,-21,25,42,6,none,2.3);
 line(-8,-14,-8,14,1.3,ink,.42);line(-3,-16,-3,16,3.4,wh,.43);curve(-23,-12,-21,-7,-23,-3,-29,3,2,ink,.35);
 pop();
}
void flat(D x,D y,D a,D z,D f=1,bool flip=false){
 tr(x,y,a,z,flip?-z:z);
 M(-23,-13);B(-17,-27,-6,-30,9,-23);L(17,-13);L(16,14);B(7,29,-17,24,-25,12);closep();lilac(-22,49);finish(3.3);
 for(int j=1;j>=-1;j--){
 tr(7,j*13,f*j*.35);D width=19+(j==0?21:16)*f;
 lilac(-6,16);R(-4,-7.4,width,15.8,7.4,none,3);pop();}
 tr(-2,-16,-.58*f+.46*(1-f));lilac(-9,18);R(-15,-9,31+7*f,16,8,none,3.1);pop();pop();
}

