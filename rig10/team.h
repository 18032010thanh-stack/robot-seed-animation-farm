// Roles 0 child, 1 grandmother, 2 captain, 3 rival, 4 referee, 5 brigade, 6 mother
C kit(int r){C k[]={blue,wine,red,0xff9922,ink,0x184694,0x1aab98};return k[r];}
void hat(int r){
 if(r==2){
 M(-87,-57);B(-81,-102,-12,-133,67,-102);L(95,-76);L(73,-56);closep();grad(wh,0xbeb4e3,-108,53);finish(3);
 R(-80,-73,160,25,7,0x252255,3);M(-19,-57);B(12,-47,64,-61,107,-51);B(115,-35,39,-34,-19,-57);closep();paintPath(0x282553,3);
 e(24,-76,15,15,amber,2);star(24,-76,11,1,wh);
 }
 if(r==3){
 M(-108,0);B(-119,-65,-70,-124,-12,-109);L(17,-131);L(10,-108);
 B(53,-126,86,-93,103,-70);L(124,-65);B(109,-52,105,-31,69,-44);L(85,-29);B(51,-31,32,-46,19,-56);
 B(7,-39,-20,-31,-47,-33);L(-31,-50);B(-77,-54,-83,-20,-108,0);closep();
 grad(0xb56b40,0x522447,-114,83,-34,68);finish(3.4);
 curve(-70,-70,-43,-104,-1,-97,12,-85,5.2,0xffb770,.53);
 curve(22,-88,49,-97,64,-75,75,-66,3.4,0xf5aa6f,.7);
 }
 if(r==5||r==4){
 C c=r==5?red:ink;
 R(-73,-91,146,61,29,c,3);R(-83,-51,177,17,8,c,3);
 if(r==5){R(-17,-82,34,41,6,amber,2);star(0,-62,16,1,red);}
 else line(-50,-52,52,-52,5,wh);
 }}
void dress(Body b,int r,D t,D mood,D gx,D gy,D tilt){
 if(r<=1){b.drawBody(t,mood,gx,gy,tilt);return;}
 tr(b.hip.x,b.hip.y,b.a,b.z*b.d,b.z);
 D w=r==2?78:55;
 M(-49,1);B(-50,-55,-w-18,-102,-w+11,-111);B(-28,-129,39,-124,w-6,-112);B(w+14,-95,51,-31,48,1);closep();
 grad(kit(r),r==2?0x981348:r==3?0xf75c22:r==6?0x03656f:0x202065,-85,98);finish(3);
 R(-47,-17,94,17,6,kit(r),2.6);line(-42,-12,43,-12,4,r==5?amber:wh);
 if(r==4){for(int i=-2;i<=2;i++)line(i*19,-103,i*17,-24,9,wh);}
 if(r==2||r==4){curve(-32,-111,-11,-59,25,-56,36,-110,4,ink);e(7,-69,10,12,amber,3);line(7,-69,17,-64,5,wh);}
 if(r==3){
 M(-44,-106);L(-27,-68);L(-41,-43);L(-47,-96);closep();paintPath(0xe65a21);
 line(-36,-95,7,-78,6,wh);line(7,-78,39,-99,6,wh);
 tr(5,-44,0,b.d,1);textAt("07",0,0,34,wh);pop();}
 if(r==2)for(int j=0;j<3;j++)line(-41,-26-10*j,43,-26-10*j,3,0xffdab4,.94);
 if(r==6){M(-32,-103);L(-11,-69);L(4,-94);L(24,-70);L(41,-103);closep();paintPath(0xffdbb0,1.8);for(int j=0;j<3;j++)e(6,-65+16*j,3,3,wh);}
 
 if(r==5){for(int i:{-1,1})line(28*i,-104,26*i,-23,11,amber);}
 R(-15,-137,36,31,10,lav,2.8);
 tr(6+8*gx,-188+3*gy,tilt,.79);
 child(t,gx,gy,1,mood,.26+.59*gx,r==6);hat(r);pop();pop();
}
Body actor(D x,D foot,D z,int d,int r,D t,D lean=0,D low=0,D happy=.52,D gaze=.4,D nod=0){
 Body b={{x,foot-z*(143-low)},lean,d,z,r==1};
 ground({x,foot+12*z},z);b.legs({x-43*d*z,foot},{x+45*d*z,foot});
 dress(b,r,t,happy,.78,gaze,nod);return b;
}
void gesture(Body b,int r,int i,D x,D y,D angle=0,D op=.37,int mode=0){
 P w=b.shoulder(i)+P{x*b.z*b.d,y*b.z};limb(b.shoulder(i),w,i*b.d,b.z,kit(r),op,b.d<0?PI-angle:angle,mode,i==-1?1:5);
}
void grip(Body b,int r,int i,P target,D alpha,D op,D ang=0,int mode=0){
 P s=b.shoulder(i),w=tween(s+P{b.d*32.*b.z,106*b.z},target,alpha);
 limb(s,w,i*b.d,b.z,kit(r),op,b.d>0?ang:PI-ang,mode,5);
}
void watch(D x,D foot,D z,int r,int d,D t,D applause){
 D a=.5+.5*sin(9*t+x),jump=applause*pow(a,2);
 Body b=actor(x,foot,z,d,r,t,d*.056,jump*14,.28+.7*applause,-.26,.09*sin(3*t+x));
 for(int i:{-1,1})gesture(b,r,i,i*(28-55*applause*a),98-147*applause-38*jump,-.94,.27+.68*applause);
}
void stands(D t,D cheer){
 R(-10,196,980,184,5,0xc86546,3);
 for(int r=0;r<2;r++){
 D y=225+r*83;
 for(int i=0;i<14;i++){
 D x=i*75-17+r*34,a=sin(t*6+i*9+r),q=.5+.5*a;
 C c[]={0x107898,0xe9962d,0xb64551,0x314fab,0x8256c9,0x36b595};
 tr(x,y-cheer*9*q,.04*a,.37);
 R(-55,-21,110,99,21,c[(i*5+r)%6],5);
 for(int d:{-1,1}){
 D h=35-cheer*(110+53*q);
 line(d*46,19,d*(69+24*q),h,28,ink);line(d*46,19,d*(69+24*q),h,20,c[(i*5+r)%6]);e(d*(69+24*q),h,15,17,wh,4);}
 e(0,-60,73,59,wh,4);
 for(int d:{-1,1})e(d*23,-57,9,10+5*q,ink);
 e(0,-26,12,3+cheer*9*q,ink);
 if((i+r)%3==0)R(-72,-102,144,26,9,c[(i*5+r+1)%6],4);
 else for(int p=-2;p<=2;p++)e(p*23,-103+5*p*p,20,20,(i+r)%3==1?coffee:0xeaa253,3);
 pop();
 }
 R(-10,y+14,980,63,2,r?teal:0x59378d,3);line(0,y+20,960,y+20,7,wh);
 }
 for(int i=0;i<12;i++){D x=i*84;M(x,329);L(x+65,329);L(x+32,359);closep();paintPath(i%2?amber:wh);}
}
void relay(int j,D t,D after){
 int role=j==4?1:j==5||j==9?2:j==13?5:3;
 D t0=cuts[j][0],t1=cuts[j][1],u=sm(t,t0-.6,t1+.4),w=sm(t,t1+.08,13.58);
 D call=sm(t,.46,t0-.42),x=480+64*(1-u)-64*u;
 if(j==9)x=480;
 bool meal=j==4,ballgame=j==6,brace=j==9;
 if(j==6||j==9||j==10)stands(t,.15+.81*w);
 if(meal){
 for(int i=0;i<4;i++)watch(i<2?86+133*i:740+(i-2)*134,372,.57,i==0?6:i==1?3:i==2?2:0,i<2?1:-1,t+i,.15+.77*w);
 }
 if(j==13)for(int i=0;i<3;i++)watch(660+112*i,364,.56,5,-1,t+i,.12+.7*w);
 if(j==5)watch(116,436,.82,1,1,t,.5*w);
 if(ballgame||j==10)watch(835,440,.8,4,-1,t,.24+.65*w);
 D jump=j==10?sm(t,11,13.7):0;
 D lx=309-131*jump-19*(1-call),rx=651+16*w;
 D rock=sin(4*t),hold=call*(1-w),bounce=ballgame?sin(PI*sm(t,10,11.28)):0;
 D rise=j==5?59:j==13?16:0;
 D y=245+rise+13*sin(u*PI)+7*rock*(1-u)+167*bounce;
 D rsize=role==2?1.102:1.;
 D bend=.075+.066*hold;
 Body l=actor(lx,455,.99,1,0,t,bend+.027*rock,12*hold+17*bounce,.19+.74*w,.39+.4*bounce,-.09*call+.16*w);
 Body r=actor(rx,455,rsize,-1,role,t,-bend-.037*rock,14*hold,.88-.67*hold,.35,-.1*rock);
 D diff=meal?83:j==5?47:j==10?49:ballgame?43:j==13?12:0;
 x-=131*jump;
 P a={x,y};
 if(brace){
 D v=call*(1-w);
 for(int k:{-1,1}){
 Body b=k<0?l:r;int who=k<0?0:role;
 gesture(b,who,-1,-27,97,-.45,.29);
 gesture(b,who,1,43+61*v,63-81*v,-.84+.78*v,.92*(1-call));}
 }else{
 gesture(l,0,-1,-24+51*hold,98-48*hold,-.2,.58);
 gesture(r,role,-1,-26,99-43*w,-.5,.27+.59*w);
 D off=meal?14:ballgame?13:0;
 P lt={x-diff,y+off-139*bounce},rt={x+diff,y+off};
 if(ballgame&&after)lt={x-41+20*bounce,y+off-164*bounce};
 if(j==5||j==10){lt.y-=3;rt.y-=3;}
 if(ballgame)ball(a,2*u+4*bounce,.90);
 if(meal)pies(a,.67);
 if(j==5)pail(a,1.08,.085*sin(t*3));
 if(j==5||j==10){
 line(x-67,y,x+67,y,16,ink);line(x-67,y,x+67,y,11,j==5?coffee:mint);
 for(int i:{-1,1})line(x+61*i,y-5,x+61*i,y+5,5,amber);}
 D v=call*(1-u);
 grip(l,0,1,lt,after?1:.57*call,after?(ballgame?.78:.06):.85,-.15);
 grip(r,role,1,rt,after?.38*(1-w):1,after?.86:.14,-.16);
 if(j==13){
 e(x,y-13,22,22,amber,3);e(x,y-13,17,17,crim,1.7);star(x,y-13,15);}
 }
 if(meal){
 R(-14,353,990,129,16,0xae4b3b,3);R(-14,337,990,104,17,0xffdeb1,4);
 for(int i=0;i<7;i++){
 D q=56+141*i;e(q,395,59,17,teal,2);e(q,390,56,14,wh,2);if(i!=2)pies({q,384},.32);}
 for(int i=0;i<20;i++)R(i*53,438,22,47,7,0xff9b71,1);
 }
}
void home(int j,D t,bool after){
 D a=sm(t,.6,3.5),v=sm(t,10.25,13.2);
 if(j==0){
 Body l=actor(346,429,.75,1,0,t,.06+.08*a,9*sin(t*4)+11,.85,.02,.1*sin(3*t));
 Body r=actor(551,429,.84,-1,1,t,-.08,0,.73,.44,-.13*a);
 for(int i:{-1,1}){
 gesture(l,0,i,i*16,88-126*a-27*sin(5*t+i),-1.16,.94);
 gesture(r,1,i,i<0?-16:75,82-61*a+16*sin(3*t),-.67,.55);}
 Body m=actor(822,485,1.08,-1,6,t,-.06,0,.73,.24,.09*sin(t*3));
 P pos=m.shoulder(1)+P{-78,-32*a+29*v};
 gesture(m,6,-1,-23,101,1.3);
 grip(m,6,1,pos,1,.4);R(pos.x-23,pos.y-65,46,77,7,teal,3);e(pos.x-11,pos.y-53,6,6,ink,1);
 if(after)star(pos.x-11,pos.y-53,38*pulse(t,10.53,.106));
 }else if(j==1){
 D u=sm(t,4.23,5.38),b=pulse(t,3.62,.43),h=after?sin(t*5)*.6:0;
 Body r=actor(696,451,1,-1,1,t,-.09-.11*b,18*b,.78,.45,-.1*b);
 Body l=actor(264,460,.85,1,0,t,.12+.086*a,16*a,.31+.55*v,.41-.76*u+.78*v,.06*h);
 D x=544-169*u,y=253+56*b-97*sin(u*PI)-12*v+14*h;
 P center={x,y};
 gesture(r,1,-1,-25,98,-.4,.7);
 grip(r,1,1,{558,253+56*b-38*u},1-u,u,.06);
 gesture(l,0,-1,55,67-48*a,-.54,.7);
 grip(l,0,1,{383,after?y+20:268-51*a},after?1:.91*a,.95-.58*v,-.34);
 tr(x,y,.21*h-.35*sin(u*PI),1);
 for(int i:{-1,1}){e(i*26,-36,13,13,coffee,3);oval(30*i,13,11,19,i*.55,amber,2);e(i*19,39,12,11,coffee,3);}
 e(0,16,26,31,amber,3);e(0,-15,34,29,amber,3);e(0,-7,17,11,wh,2);e(0,-11,7,4,ink);
 for(int i:{-1,1})e(i*13,-21,4,5,ink);
 R(-15,11,30,9,4,red,2);pop();
 }else{
 for(int i:{-1,1}){
 Body b=actor(476+211*i,425,.86,-i,i<0?3:6,t,-i*(.09+.13*a),8,.21+.7*v,.65,.12*sin(3*t+i));
 gesture(b,i<0?3:6,1,57+31*a,72-33*a,-.7,.66,i==1?1:0);
 gesture(b,i<0?3:6,-1,-17,97,1.63,.26);}
 Body l=actor(471,487,.88,1,0,t,.02,5,.3+.52*v,.66,.08*sin(3*t));
 D x=498+16*sin(2*t),y=314-39*a+22*v;
 grip(l,0,-1,{x-22,y+16},1,.29);
 grip(l,0,1,{x+19,y+17},1,.35,-1.38);
 R(x-21,y-52,42,76,6,ink,2);R(x-17,y-46,34,65,5,teal,1);e(x-10,y-38,5,5,ink);
 }
}
void chores(int j,D t,bool after){
 D a=sin(t*3.3),b=.5+.5*a;
 if(j==2){
 watch(755,442,.95,1,-1,t,.09+.78*sm(t,10.2,13.6));
 D tilt=.06+.23*b;
 Body l=actor(321,447,1,1,0,t,tilt,10+13*b,.53,.82,.17);
 P q={417+20*b,227};D ang=-.06+.41*b;
 P d={sin(ang),cos(ang)},tip=q+d*218;
 for(int i=0;i<30;i++){
 D x=422+i*7+58*sm(t,8,12)*sin(i*.16),y=448+23*sin(i*23)-31*b*pulse(x,tip.x,35);
 oval(x,y,12,5,1.5*sin(i+x*.01),i%2?amber:0xe87032,1.3);}
 tr(q.x,q.y,-ang);R(-6,-55,12,264,6,coffee,2);M(-13,176);L(14,176);L(41,230);L(-42,230);closep();paintPath(amber,3);for(int i=-4;i<5;i++)line(3*i,182,9*i,224,2,coffee);R(-20,183,40,11,3,red,2);pop();
 grip(l,0,-1,q-d*2,1,.09,-.56);
 grip(l,0,1,q+d*66,1,.04,-.56);
 }else{
 D pull=sm(t,.6,2.8)+sm(t,3.23,5)+sm(t,8.6,11.86)+sm(t,12,13.8);
 D p=fmod(t,2.45),k=sm(p,.06,1.59)-sm(p,1.59,2.45);
 if(j==3){
 watch(108,447,.79,1,1,t,.1+.68*sm(t,11.3,13.8));
 R(607,67,23,369,4,coffee,3);R(851,67,23,369,4,coffee,3);R(553,65,346,38,5,0xc25b34,3);
 e(737,360,160,36,coffee,4);e(737,357,137,24,ink);P a={728,356-55*pull};twist({728,85},a);pail(a,.78,.09*sin(t*4));
 R(576,360,322,102,12,0xc46a49,3);
 for(int i=0;i<3;i++){line(580,368+30*i,896,368+30*i,5,0xffd89a);for(int j=0;j<4;j++)line(591+j*79+33*(i%2),369+30*i,591+j*79+33*(i%2),396+30*i,4,0xffd89a);}
 }else{
 stands(t,.46+.47*k);
 watch(857,418,.65,4,-1,t,.46+.39*k);
 D x=772-52*pull;tr(x,383,-.64*pull);
 e(0,0,86,86,0x323357,4);for(int i=0;i<18;i++){tr(0,0,i*PI/9);R(-9,-87,18,14,3,0x524e7c,2);pop();}
 e(0,0,52,52,lav,4);e(0,0,42,42,teal,4);e(0,0,21,21,amber,3);pop();
 }
 D X=j==3?352:273;
 Body l=actor(X-26*k,451,1,1,0,t,.075-.23*k,17+12*k,.56-.86*k,j==3?-.71:.21,.11*k);
 P anchor=j==3?P{575,87}:P{772-52*pull,383};
 P hand={X+49-40*k,239+31*k};
 P d=(anchor-hand)*(1./length(anchor-hand));
 twist(anchor,hand-d*126);
 for(int i:{-1,1})grip(l,0,i,hand+d*(i*39.),1,.035,-.45);
 tr(hand.x+76*d.x,hand.y+76*d.y,0,.86);R(-10,-17,20,34,6,red,2);pop();
 }
}
void sports(int j,D t,bool after){
 D a=sm(t,.57,2.67),v=sm(t,8.3,13.76);
 stands(t,.13+.75*v);
 if(j==7){
 Body r=actor(694,450,1.04,-1,2,t,-.08,0,.6-.85*a+.91*v,.62,.13*a);
 gesture(r,2,1,72,87-140*a,-1,.11);gesture(r,2,-1,-22,111,1,.18);
 P w=r.shoulder(1)+P{-52,(87-140*a)*r.z};
 e(w.x,w.y,16,16,amber,3);e(w.x,w.y,12,12,wh,2);line(w.x,w.y,w.x+7*cos(6*t),w.y+8*sin(6*t),2);
 watch(155,402,.69,3,1,t,.18+.5*v);
 watch(310,399,.64,4,1,t,.34*v);
 tr(-79,66,0,.89);
 {
 t=after?(t-10)*1.84+3.1:t*1.46;D p=0;
 for(int j=0;j<4;j++)p+=bell(t,.31+j*3.04,1.74+j*3.04,1.91+j*3.04,2.51+j*3.04);
 D angle=.530-.350*p;
 P toe={244,447};P axis{cos(angle),-sin(angle)};
 P hip=toe+axis*150;D a=PI/2-angle;
 P neck=hip+axis*96;
 glow(441,469,316,26,0x151745,.42);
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

 }
 pop();
 }else{
 Body r=actor(802,416,.83,-1,4,t,-.05,0,.49,.14,.07*a);
 gesture(r,4,-1,-21,95,1.3);
 gesture(r,4,1,69,50-117*a+91*after,-.6,.07);
 P base=r.shoulder(1)+P{-69*.83,(50-117*a+91*after)*.83};
 tr(base.x,base.y,after?-1.91:-.24);R(-5,-113,10,135,5,teal,2);R(-87,-112,84,56,3,red,3);line(-86,-85,-4,-85,10,wh);pop();
 D run=sm(t,8.19,13.8),x=146+660*run,hop=max(0.,1-pow((x-474)/163,2)),phase=run*PI*9;
 D y=459-124*hop,z=.83,bend=18*sm(t,.35,2.2)*(1-sm(t,8,9));
 Body l={{x,y-z*(112-bend)},.15+.1*a-.17*hop,1,z,false};
 ground({x,470},.84-.27*hop);
 D stride=sin(phase)*(1-hop)*54+68*hop;
 l.legs({x-stride,y-54*hop-39*max(0.,sin(phase))},{x+stride,y-38*hop-39*max(0.,-sin(phase))});
 dress(l,0,t,.46-.71*hop,.92,.09,.11*hop);
 for(int i:{-1,1})gesture(l,0,i,-i*stride,75-58*hop,-.39,.39);
 R(x-13,l.hip.y-53,47,33,4,wh,1.8);textAt("41",x+10,l.hip.y-29,21);
 for(int i:{-1,1}){R(473+45*i,354,12,110,4,teal,3);R(454+45*i,455,52,11,4,ink,2);}
 R(413,344,138,21,4,wh,3);for(int i=0;i<4;i++)R(417+34*i,346,17,17,2,red);
 }
}
void wide(int j,D t,string k){
 bool after=t>=cuts[j][1];
 D z=1,x=480,y=270;
 if(!after&&t>cuts[j][0]-1.5){z=j==11?1.28:1.19;x=j==11?716:j==0?622:j==2?394:476;y=243;}
 if(after&&t>12.6&&j!=11&&j!=10){z=1.29;x=j==0?612:j==7?637:j==3?489:371;y=233;}
 camera(x,y,z);draw(load(("bg/"+k+".png").c_str()),-3,-3,966,546);
 if(j==0||j==1||j==8)home(j,t,after);
 else if(j==2||j==3||j==12)chores(j,t,after);
 else if(j==7||j==11)sports(j,t,after);
 else relay(j,t,after);
 pop();
}


// Fit a second live shot to the glass plane of the phone.
struct GlassMatrix { double xx,yx,xy,yy,x0,y0; };
extern "C" void cairo_transform(S,const GlassMatrix*);
void liveview(int f,D t){
 char name[70];sprintf(name,"cache/%03d.screen",f);auto file=fopen(name,"r");if(!file)abort();
 double x,y,x1,y1,x2,y2;int m=fscanf(file,"%lf %lf %lf %lf %lf %lf",&x,&y,&x1,&y1,&x2,&y2);fclose(file);if(m!=6)abort();
 GlassMatrix mat{(x1-x)/270,(y1-y)/270,(x2-x)/520,(y2-y)/520,x,y};
 save();cairo_transform(cr,&mat);M(0,0);L(270,0);L(270,520);L(0,520);closep();cairo_clip(cr);
 draw(load("bg/w.png"),-324,0,938,528);
 D q=sm(t,4.25,5.49),k=sin(5*t);
 Body b=actor(72,369,.53,1,0,t,.075,8+6*k,.77,-.27,.11*k);
 Body r=actor(197,373,.72,-1,1,t,-.07,0,.75,.4,-.08*sin(3*t));
 for(int i:{-1,1}){
 gesture(b,0,i,i*23,45-89*q-14*sin(6*t+i),-1.18,.88);
 gesture(r,1,i,i<0?-18:43,64-43*q+16*k,-.58,.53);}
 for(int i:{-1,1})for(int v:{-1,1}){D u=135+i*113,w=249+v*139;line(u,w,u-28*i,w,4,wh);line(u,w,u,w-29*v,4,wh);}
 R(10,15,91,34,10,ink,0,ink,.7);e(29,32,8,8,red);textAt("REC",65,40,20,wh);
 e(135,460,34,34,wh,3);R(117,442,36,36,7,red);
 pop();
}
