const C wine=0x7f2c4b,coffee=0x66372e,plum=0x331575,blue=0x0860ef,rose=0xffb6bd,hair=0x98807d;
void eyes(D t,D x,D y,D gx,D gy,D lid,D sc,bool glasses){
 tr(x,y,0,sc);D blink=1;for(D q:{1.98,3.09,4.72,6.08,8.04,9.29,11.14,15.14,15.97,17.16,18.93,20.03,24.78,25.56,27.6,29.17,36.7,39.1,41.58,43.62,47.04,47.36,54.48,58.51,63.15,65.74,67.27})blink*=1-pulse(t,q,.061);
 D h=lid*blink;
 if(h<.13)curve(-25,8,-17,22,13,23,25,6,6.3,plum);
 else {
 D Y=23-42*h;
 ep(0,0,36,37);save();cairo_clip(cr);
 M(-39,Y-4);L(38,Y+2);L(38,44);L(-39,44);closep();cairo_clip(cr);
 D X=gx*9;grad(0x260854,0x643289,-4,38);e(X,5+gy*8,22,26);
 e(X+2,18+gy*9,4.3,4.6,0xffefeb,0,ink,.85);
 if(glasses){line(-17,9,-7,32,5,0xff997f,.36);line(-23,14,-16,30,2,0xffb791,.56);}
 pop();
 line(-27,Y-2,25,Y+1,7.7,plum);
 }
 if(glasses)e(0,0,34,36,0xffdbe3,3.8,coffee,.045);
 else curve(-17,29,-10,35,4,36,14,31,3.4,0xffbdcb,.47);
 pop();}
void mouth(D m){
 if(m<-.47){M(-11,-2);L(11,-2);B(10,15,-10,17,-11,-2);closep();paintPath(plum,2);curve(-4,7,-1,5,2,5,5,7,2,0xff849b);}
 else if(m<-.15)line(-10,2,11,2,6.6,plum);
 else curve(-18,0,-9,5+m*11,6,7+m*10,18,0,7.5,plum);
}
void gran(D t,D gx,D gy,D lid,D m,D turn=0){
 // Reference features, local coordinates relative to face centre
 tr(-15*turn,-108,-.07);
 line(-62,0,65,0,9,ink);line(-62,0,65,0,5,0xfaa32b);e(64,0,7,7,0xf2708f,2);
 e(0,0,41,36,hair,3.2);curve(24,17,38,-29,-23,-36,-25,-6,2.6,0x735d60);curve(-25,-6,-26,29,17,18,11,-1,2.6,0x735d60);curve(11,-1,8,-9,-10,-12,-8,0,2.5,0x735d60);pop();
 grad(0xfffaff,0xfffcff,-20,111);e(0,0,117,111,none,3.8);
 M(-119,16);B(-127,-40,-78,-119,1,-117);B(66,-117,126,-64,117,23);L(104,37);L(103,-4);L(86,-18);L(70,-20);L(53,-31);L(32,-35);L(10,-34);L(-20,-40);L(-55,-33);L(-70,-27);L(-79,-28);L(-99,-13);L(-111,19);closep();
 grad(0x8b7575,0xa78e88,-103,132);finish(3.3);
 for(int j=-2;j<=2;j++){D x=j*33;curve(x*.48,-107+abs(j)*3,x*.83,-97,x*1.11,-77,x*1.18+8,-47+abs(j)*6,3,j%2?0x685052:0xc5a7a3,.86);}
 for(int j:{-1,1}){
 tr(j*110,3,.01,j,1);
 M(8,-6);L(-5,-7);L(-13,12);L(-5,25);L(-13,44);L(-7,47);L(6,25);L(-2,12);closep();paintPath(hair,2.1);
 e(-3,49,5.6,5.6,wh,2.3);pop();}
 tr(27*turn,gy*4);
 for(int j:{-1,1}){
 D x=j*46,sz=1-.135*j*turn;
 line(j*75,18,j*110-28*turn,5,3.1,coffee);
 eyes(t,x,29,gx,gy,lid,sz,true);
 tr(x,-14-5*lid,.03*j+(m<-.2?j*.18:-.055*j));curve(-26,0,-13,-4,10,-4,27,-1,8,plum);pop();
 curve(j*39,67,j*44,71,j*45,76,j*43,80,1.9,0xd9b6bd);line(j*81,35,j*87,30,2,0xe4bdc8);
 }
 curve(-12,27,-5,19,4,18,12,27,3.5,coffee);
 tr(0,66+.8*gy);mouth(m);pop();pop();
}
void child(D t,D gx,D gy,D lid,D mood,D turn,bool mom=false){
 if(mom){grad(0xbe712f,0x803425,-114,205);R(-118,-117,235,224,109,none,3.7);}
 grad(0xfffaff,0xfffdff,-82,177);e(0,0,110,109,none,3.95);
 if(mom){
 M(-116,18);B(-139,-150,112,-166,117,-13);B(122,19,113,68,75,82);B(98,50,104,13,87,0);B(49,-31,5,-44,-43,-75);L(-90,-52);L(-112,-3);closep();grad(0xc47328,0x8d441d,-102,180);finish(3.5);
 for(int j=0;j<4;j++)line(-4+j*22,-108+j*6,15+j*25,-65+j*12,1.7,0x914328,.89);
 curve(-92,-45,-68,-73,-53,-55,-33,-78,3);curve(-92,-45,-68,-47,-52,-46,-33,-78,3);
 }else{curve(-81,-61,-62,-85,-32,-100,0,-100,5,0xffe1ea,.55);}
 tr(turn*46,gy*9,turn*.05,1-.12*abs(turn),1);
 for(int i:{-1,1}){
 D x=i*40,sz=.84-.19*turn*i;
 eyes(t,x,20,gx,gy,lid,sz,false);
 tr(x,-3-5*lid,(mood<-.16?-.15:.05)*i);
 curve(-21,0,-8,-2,9,-2,19,0,7.4,plum);pop();
 if(mom)curve(x+20*i,19,x+25*i,19,x+26*i,14,x+28*i,11,4.9,plum);}
 tr(0,58,0,.73);mouth(mood);pop();pop();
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
void sleeve(D x,D y,D X,D Y,D u,D v,C c,D r,bool timer=false){
 D a=atan2(v-Y,u-X);
 for(int j=0;j<3;j++){
 D off=j==2?-r*.36:0;
 M(x,y+off);L(X,Y+off);L(u,v+off);stroke(j==0?2*r+6:j==1?2*r:r*.25,j==0?ink:j==1?c:wh,j==2?.115:1);}
 if(c==wine)oval(X,Y+r*.48,r*.61,r*.44,.28,0xc76e24,2.2);
 tr(u,v,a,r/24);R(-12,-24,21,48,4,c,2.6);for(int i=-2;i<=2;i++)line(-9,i*8,6,i*8,.86,ink,.51);
 if(timer){R(9,-20,21,40,4,wh,2.4);R(11,-21,12,42,2,0x844221,1);clockface(16,0,.72,.81);}
 pop();
}
void flat(D x,D y,D a,D z,D f=1,bool flip=false){
 tr(x,y,a,z,flip?-z:z);
 M(-23,-13);B(-17,-27,-6,-30,9,-23);L(17,-13);L(16,14);B(7,29,-17,24,-25,12);closep();paintPath(wh,3.4);
 for(int j=1;j>=-1;j--){
 tr(7,j*13,f*j*.35);D width=19+(j==0?21:16)*f;
 R(-4,-7.4,width,15.8,7.4,wh,3.3);pop();}
 tr(-2,-16,-.58*f+.46*(1-f));R(-15,-9,31+7*f,16,8,wh,3.4);pop();pop();
}
