D T;
void heartmark(D x,D y,D z,C c){
 tr(x,y,0,z);M(0,14);B(-37,-10,-9,-24,0,-9);B(10,-24,37,-10,0,14);closep();paintPath(c);pop();
}
void berry(D x,D y,D z){
 tr(x,y,0,z);grad(0xff7270,0xc21b42,-11,23);e(0,0,10,12,none,1.6);oval(-3.3,-2,2.2,3,-.55,wh);oval(-4,-10,6,2,.49,teal,1);oval(4,-10,6,2,-.49,teal,1);pop();
}
void platter(D x,D y,D tilt,D sz,int what,D fire=0){
 tr(x,y,tilt,sz);
 R(-94,-10,188,28,7,0x1cb4b6,3);R(-94,-16,188,15,5,0xffc046,2.4);line(-88,-12,86,-12,2,0xffeb9b);
 if(what==1){
 e(0,-17,43,7,0x774b3c,0,ink,.39);e(34,-48,20,19,ink,3);e(34,-48,19,18,0xffdea2);e(34,-48,11,11,coffee,2);
 R(-36,-79,72,64,9,0xffe3b0,2.4);R(-36,-31,72,8,2,0xff9734,1.5);e(0,-79,36,8,0xfff2cc,2);e(0,-78,31,5,coffee);
 heartmark(0,-51,.97,crim);
 }else if(what==2){
 R(-67,-84,134,69,13,0xffd78d,3);for(int k:{-1,1})R(-66,-50+13*k,132,7,2,0xe64360,1.7);
 R(-70,-89,140,21,9,wh,2.7);
 for(int i=0;i<9;i++){e(-59+i*14.8,-71,8.1,6+6.*(i%3),wh,1.6);e(-59+i*14.8,-74,7.6,7,wh);}
 e(0,-88,68,12,wh,2);
 for(int i:{-1,0,1}){
 D u=i*18;R(u-4,-124,8,36,2,i?0xff8295:mint,1.5);
 for(int k=0;k<3;k++)line(u-3,k*9-116,u+3,k*9-119,2,wh);
 line(u,-125,u,-129,2);
 if(fire>.02){glow(u,-136,37,38,amber,.51*fire);oval(u-8*(1-fire),-131-5*fire,5*fire,10*fire,.1*sin(T*12+i)-(1-fire),0xff9a09,1.2,coffee);e(u,-134,2*fire,5*fire,0xfff995);}
 }
 for(int i:{-2,-1,0,1,2})if(!(T>64.88&&i==1))berry(26*i,-86-1.5*i*i,.77);
 }pop();
}
void kitten(D x,D y,D z,int d,D phase,D surprise=0){
 tr(x,y,0,z*d,z);glow(0,-1,84,12,ink,.26);
 C fur=0xff9b3c;
 D step=sin(phase),h=abs(step)*6;
 for(int k:{0,1})curve(-37,-23-h,-105,-38,-66,-92+14*step,-91,-89+6*step,k?13:18,k?fur:ink);
 for(int j:{-1,1})for(int i:{-1,1}){
 D p=i*j*step*15;
 line(27*i,-23,27*i+p,-6-max(0.,p)*.6,16,ink);line(27*i,-23,27*i+p,-6-max(0.,p)*.6,12,j==1?wh:amber);}
 e(0,-27-h,48,23,fur,2.8);for(int i=-1;i<=1;i++)oval(i*13-9,-42-h,3,7,-.17,coffee);
 tr(33,-52-h-surprise*7,-.1*surprise);
 for(int j:{-1,1}){M(j*8,-18);L(j*26,-41);L(j*32,-11);closep();paintPath(fur,2.3);}
 e(0,0,34,27,fur,2.4);e(3,8,21,13,wh);
 for(int i:{-1,1}){e(5+i*15,-2,4,5+surprise*4,ink);e(i*15+6,-4,1.3,1.5,wh);}
 e(6,5,4,3,crim);curve(1,10,4,13,8,13,10,10,1.7);pop();pop();
}
void words(D x,D y,const char*msg,D w,D t0,int sign=1){
 D v=sm(T,t0,t0+.13);if(v<.02)return;
 tr(x,y,0,v);R(-w/2, -28,w,65,24,ink,0,ink,.17);
 R(-w/2,-33,w,65,24,wh,3);
 M(sign*w*.25,28);L(sign*w*.39,50);L(sign*w*.36,28);paintPath(wh);
 M(sign*w*.25,31);L(sign*w*.39,50);L(sign*w*.36,31);stroke(3);
 textAt(msg,0,-1,24);pop();
}
void setpiece(char k){
 if(F>=1100&&F<1150){
 D pan=(T-44)*(552*.82-99.5);
 for(int i=0;i<2;i++){tr(i*960-pan+(i?960:0),0,0,i?-1:1,1);draw(load("bg/p.png"),-3,-3,966,546);pop();}
 }else draw(load((string("bg/")+k+".png").c_str()),-4,-4,968,548);
 if(k=='k'){
  grad(0xc18b6c,0xffdeb2,400,140);R(-5,399,970,154,0);
  for(int i=-8;i<=8;i++)line(480+i*83,400,480+i*159,549,1.5,0x895237,.32);
  for(int y:{403,420,450,496})line(0,y,960,y,1.3,0x946448,.41);
  line(0,399,960,399,8,0x825435);line(0,405,960,405,2,0xffd598);
 }
 if(k=='p'){
 R(-4,-4,968,548,0,0x301157,0,ink,.10);
 for(int j=0;j<2;j++){
  P a={-40.,0};
  for(int i=0;i<=32;i++){
   D x=(i-1)*32.,y=6+(j?25:53)*sin(x*PI/960)+22*cos(.009*x+3*j);
   line(a.x,a.y,x,y,3,0x612946);a={x,y};
   C c=i%3==0?rose:i%3==1?0xffda76:0xfffbe1;line(x,y,x,y+9,2,ink);e(x,y+13,5,7,c,1);glow(x,y+13,24,24,c,.83);
  }
 }
 }
}
void spritz(D x,D y,D t,D spread=1){
 for(int i=0;i<22;i++){
 D u=t-i*.014;if(u<0||u>1.)continue;
 D a=x+(56+152*cos(34*i))*u*spread,b=y+556*u*u-(130+112*sin(i*4))*u;
 if(b>480)continue;
 oval(a,b,3+2*sin(i),8-3*u,-.6+3*u,0x73d8ee,1.2,teal);
 }
}
void dash(D x,D y,D v,int n=15){
 for(int i=0;i<n;i++){D a=x-fmod(T*874+121*i,327.),b=y-180+fmod(i*87.,315);line(a,b,a+32+23*sin(i*5),b,1.7,wh,.64*v);}
}
void burst(D x,D y,D u){
 for(int i=0;i<60;i++){
 D v=u-.012*(i%8);if(v<=0)continue;
 D a=i*2.39,d=118+sin(i*4)*146,p=x+v*(d+372)*cos(a),q=y+v*(d+234)*sin(a)+v*v*254;
 if(q>490)continue;
 tr(p,q,4*v+a);C c[]={red,amber,mint,wh,rose};R(-4,-8,8,16,1,c[i%5],1);pop();
 }
}
// A stride in the sagittal plane. During stance the ankle's screen displacement cancels the pelvis travel.
struct Stride{D x,z,dist,run;};
P ankle(int i,D dist,D run,D amount){
 D cycle=run?244:196,stance=run?.335:.515;
 D p=fmod(dist/cycle+(i>0?0:.5)+.22,1.);
 D h=cycle*stance/2,x=h-p*cycle,y=0;
 if(p>stance){
  D u=(p-stance)/(1-stance);
  x=mix(-h,h,ease(u))-(run?39:11)*sin(PI*2*u);y=-(run?62:22)*pow(sin(PI*u),1.17)*(1.06+.41*cos(PI*u));
 }
 return {mix(i*23.,x,amount),y*amount};
}
void leg2(P hip,P foot,int i,D ang,D z=1,bool elder=false){
 // Solve fixed lengths in the plane of travel.
 auto g=solve(T,"ankle",hip,foot,78*z,76*z,-1);
 C c=elder?(i>0?0x613965:0x422857):(i>0?0x223c83:0x172661);
 for(int j=0;j<2;j++){
 barrel(g.s.x,g.s.y,g.e.x,g.e.y,20*z,16*z,c,!j);barrel(g.e.x,g.e.y,g.w.x,g.w.y,16*z,14*z,c,!j);}
 shoe(foot,1,ang,z,elder);
}
void hinge(P from,P to,C c,D op,D angle,int mode=0,int pole=1){
 auto chain=solve(T,"sleeve",from,to,70,65,pole);
 arm(chain,c,16.2);
 if(mode==1)point(to.x,to.y,angle,.72);
 else if(mode==0)flat(to.x,to.y,angle,.72,op);
}
void profile(D x,D groundY,D z,int d,D travel,D moving,int running,D lean,D squat,D gaze,D mood,int loadItem=0,D tilt=0,D extend=0,D reachY=0,D lift=0,D nod=0){
 ground({x,groundY+17*z},z);
 tr(x,groundY,0,d*z,z);
 D speed=running?244:196;
 D ph=(travel/speed+.22)*PI*2;
 D hip=-145+squat+moving*(running?18+6*sin(2*ph):4+3*cos(2*ph));
 P feet[2]={ankle(-1,travel,running,moving),ankle(1,travel,running,moving)};
 for(int j=0;j<2;j++)hip=max(hip,feet[j].y-sqrt(152.5*152.5-pow(feet[j].x-(j?1:-1)*mix(16.,4.,moving),2)));
 P top={sin(lean)*92,hip-cos(lean)*92};
 P tray={top.x+101+extend*9,hip-60+reachY-lift-4*moving*sin(ph*2)};
 for(int i:{-1,1}){
  P foot=feet[(i+1)/2];P root={i*mix(16.,4.,moving),hip};leg2(root,foot,i,foot.y<0?.31*(-foot.y/60.):0);
 }
 auto hand=[&](int i){
  C c=i>0?blue:0x1046bb;
  P s=top+P{-i*mix(33.,10.,max(moving,loadItem?.72:extend)),i*4.};
  if(loadItem||extend>.01){
   P dst=tray+rot2({i==1?-29.:5.,10.},tilt);
   if(!loadItem)dst=dst+P{-21*(1-extend),30*(1-extend)};
   hinge(s,dst,c,loadItem?.17:.95,tilt,0,1);
  }else{
   D k=-i*cos(ph-.82);
   D a=mix(-i*.28,(running?1.04:.47)*k-(running?.56:.13),moving);
   D b=a+mix(.58,running?1.56:.48,moving);
   P el=s+P{70*sin(a),70*cos(a)},w=el+P{65*sin(b),65*cos(b)};
   arm({s,el,w},c,16.3);flat(w.x,w.y,PI/2-b,.72,running?.03:.21);
  }
 };
 hand(-1);
 tr(0,hip,lean);
 D yaw=mix(38.,74.,max(moving,loadItem?.71:extend));
 Model::torso(false,yaw);
 D seam=37*sin(yaw*.01745);
 curve(seam-22,-92,seam-17,-79,seam-9,-69,seam-12,-57,3,0x92ddff);
 curve(seam-27,-32,seam-15,-40,seam-6,-37,seam+3,-21,2,0x113c98);
 R(-15,-138,34,34,13,lav,2.2);
 R(-46,-128,92,27,13,0x237cf9,3);line(-27,-121,22,-121,2,0x80d8ff);
 tr(7,-193, -.72*lean+nod,.788);child(T,.81,gaze,1,mood,.75+.39*moving);pop();pop();
 if(loadItem)platter(tray.x,tray.y,tilt,.77,loadItem,0);
 hand(1);pop();
}
