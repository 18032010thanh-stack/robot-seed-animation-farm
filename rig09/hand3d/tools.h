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
