#include "library.h"
#include "close.h"
#include "plan.h"
#include "team.h"
#include "performance.h"
#include "cuts.h"
Cut r;
int ch,id,A,peer,H;
D u,v,t,dt;
string obj,act,dialog;
bool night,isReply,spoken;
D fade(D a,D b){return sm(u,a,b);}
D beat(D a,D b,D c,D d){return bell(u,a,b,c,d);}
D ping(D a,D w=.06){return pulse(u,a,w);}
D stripe(D x,D y){return sm(u,x,y);}
void fish(D x,D y,D z,C c){
 tr(x,y,0,z);M(-12,-2);L(-25,-12);L(-25,11);L(-12,2);paintPath(c,1.5);
 e(0,0,17,10,c,1.75);e(8,-2,2.3,2.3,ink);pop();}
void wheel2(D x,D y,D z,D a,bool chip=false){
 tr(x,y,a,z);
 for(int i=0;i<12;i++){if(i==0&&chip)continue;tr(0,0,i*PI/6);R(29,-6,19,12,2,amber,2);pop();}
 e(0,0,37,37,amber,2.6);e(0,0,31,31,0xe78a39,1.5);
 for(int i=0;i<4;i++)e(cos(i*PI/2)*20,sin(i*PI/2)*20,6,6,coffee,1);
 e(0,0,10,10,ink);e(0,0,5,5,wh);pop();
}
void twinkle(D x,D y,D a){if(a<.02)return;glow(x,y,108*a,101*a,0xffe770,.78);star(x,y,22*a);}
void item(string k,D x,D y,D z=1,D a=0){
 if(k=="none")return;
 tr(x,y,a,z);
 if(k=="key"){
  tr(0,-14,.46);R(-5,-19,10,44,4,amber,2);for(int j:{0,1})R(0,6+j*12,14,7,2,amber,1.7);
  e(0,-23,16,16,amber,2);e(0,-23,11,11,coffee,1.4);fish(1,-23,.39,amber);pop();}
 else if(k=="tray"&&ch==7&&act=="carry"){
 platter(-29,0,0,.61,1);e(31,-21,24,21,0xff9c32,2);line(31,-42,33,-49,4,teal);R(-84,-9,153,15,5,teal,2);
 }
 else if(k=="cup"||k=="tray")platter(0,0,0,.78,1);
 else if(k=="roll"){
  e(0,-8,47,13,wh,3);oval(0,-17,36,15,-.08,0xffad51,2.6);for(int j=-1;j<=1;j++)oval(16*j,-24,2,6,-.48,0xffed9d,1);}
 else if(k=="flag"){R(-3,-96,7,121,3,coffee,1.8);M(0,-94);B(35,-110,42,-82,82,-93);L(82,-44);B(51,-39,25,-58,0,-46);closep();paintPath(red,2);star(36,-70,17);}
 else if(k=="clock"){e(0,-19,29,29,amber,3);e(0,-19,24,24,wh,1.5);line(0,-19,14,-14,2.8);line(0,-19,16*sin(4*T),-19-16*cos(4*T),2.1,crim);}
 else if(k=="badge"||k=="disk"){e(0,-21,33,33,amber,2.6);e(0,-21,29,29,0xffdf85,2);fish(3,-24,.94,teal);for(int i=-1;i<=1;i++)line(i*6,-9,i*6,-6+(i==1?4:0),2.7,ink);}
 else if(k=="gear"||k=="fit"||k=="broken")wheel2(0,-21,.79,T,k=="broken");
 else if(k=="bird"){
  e(0,-23,39,23,coffee,3);e(27,-47,20,20,0xf7a032,2);e(33,-52,4,4,ink);oval(47,-45,10,4,0,amber,2);
  oval(-22,-32,32,12,.55+.33*sin(8*T),mint,2.5);wheel2(1,-18,.32,-2*T);}
 else if(k=="box"){R(-64,-65,128,71,9,0xbd6334,3);R(-65,-73,130,24,8,0xee9336,3);for(int j:{-1,1})R(45*j-5,-72,11,75,4,amber,1.7);fish(2,-28,1,amber);}
 else if(k=="photo"){R(-53,-70,106,81,2,0xffedcb,2.7);R(-48,-66,96,64,1,teal);for(int j:{-1,1}){e(21*j,-35,20,22,wh,2);e(21*j-6,-33,2.7,3,ink);e(21*j+6,-33,2.7,3,ink);e(21*j,-51,18,8,coffee,1.7);}}
 else if(k=="bell"){R(-5,-48,10,34,3,coffee,2);e(0,-1,7,7,coffee,2);M(-32,-4);B(-16,-7,-27,-36,0,-36);B(26,-36,16,-10,32,-4);closep();paintPath(amber,3);fish(2,-16,.66,red);}
 else if(k=="basket"||k=="weight"){
  curve(-54,-48,-45,-111,45,-111,54,-48,6,coffee);R(-57,-52,114,64,8,k=="basket"?0xb96a2e:0x445474,3);
  for(int i=-2;i<=2;i++)line(i*19,-50,i*18,7,3,0x80442b);R(-61,-56,122,14,4,amber,2);if(k=="basket")for(int i=-1;i<=1;i++){e(i*36,-59,19,15,0xff8925,2);line(i*36,-69,i*36+4,-80,4,teal);}
 }
 else if(k=="rope"){for(int j=0;j<4;j++){e(0,-21-j*3,41-j*5,28-j*3,none,10,ink);e(0,-21-j*3,41-j*5,28-j*3,none,6,0xffc779);}R(-7,-64,15,28,3,red,2);}
 else if(k=="phone"){R(-21,-63,42,80,6,ink,3);R(-17,-58,34,68,3,teal,1.2);e(-11,-51,4,4,ink);e(11,-51,2,2,wh);}
 else if(k=="lens"){e(0,-23,35,35,amber,3);e(0,-23,29,29,mint,2);e(0,-23,24,24,0x60c9e8,1.4);oval(-11,-33,12,4,-.72,wh);}
 else if(k=="light"||k=="beam"||k=="lantern"){
  glow(0,-33,105,104,0xffbe3c,.6);e(0,-73,19,19,none,4,coffee);
  R(-32,-67,64,67,12,0xffed9c,3);for(int j:{-1,1})line(26*j,-65,26*j,-1,4,coffee);
  for(int j:{-1,0})R(-36,65*j-5,72,12,5,red,2);fish(2,-34,.99,crim);}
 pop();
}
void ray(P a,P b,D w,D opacity){
 D l=length(b-a);tr(a.x,a.y,atan2(b.y-a.y,b.x-a.x));
 M(0,-4);L(l,-w);L(l,w);L(0,4);closep();paintPath(0xffefac,0,ink,opacity);pop();glow(a.x,a.y,67,63,0xfffcab,.95);
}
D signal(D d){return bell(d,.04,.068,.132,.17)+bell(d,.25,.278,.345,.382)+bell(d,.505,.543,.87,.92);}
void party(){
 for(int i=0;i<19;i++){
  D x=53*i,y=18+42*sin(x*PI/960);
  line(x,y,x+53,18+42*sin((x+53)*PI/960),2,coffee);
  C c[]={0xff5772,0xffca42,0x32d4c4};
  if(r.k=="h"){
   e(x,y+12,11,13,c[i%3],1.8);glow(x,y+12,35,35,amber,.51);
  }else {M(x,y);L(x+42,y+4);L(x+19,y+39);closep();paintPath(c[i%3],1.1);}
 }
}
void room2(){
 setpiece(r.k[0]);
 if(r.k=="f"||r.k=="h"||r.k=="v")party();
 if(r.k=="d"||r.k=="s"){R(0,0,960,540,0,0x322444,0,ink,night?.21:.03);}
 if(r.k=="r"||r.k=="c"){
  R(0,0,960,540,0,ink,0,ink,r.k=="r"?.05:.21);
  for(int i:{-1,1}){D x=480+i*386;R(x-32,14,64,376,6,0x233953,2.8);for(int j=0;j<5;j++)R(x-33,44+73*j,66,9,2,0xca7844,2);wheel2(x,153,.94,ch>=13?T:0);wheel2(x,246,1.16,ch>=13?-T*.8:0);}
 }
 if(night){glow(535,195,550,388,0xffc367,.145);}
}
void fog(D power){
 for(int j=0;j<10;j++){D p=fmod(241*j+T*(j%2?28:48),1510.)-270;
 glow(p,134+42*(j%7),403,69+11*(j%3),0xc2e3ff,power*(.55+.38*sin(j*3)));}}
void seascape(bool,D);
#include "optic.h"
void seascape(bool boat,D pulse){
 bool dark=night||r.k=="h";
 C sea=dark?0x145275:0x31aabd;
 grad(dark?0x17214e:0x64bdeb,dark?0x457aaa:0xffdfa6,0,335);R(-4,-4,968,550,0);
 D sun=ch==9?144:802;
 if(dark)for(int i=0;i<49;i++)e(fmod(i*127.5,960),fmod(64*i,224),1.3,1.2,wh,0,ink,.63);
 glow(sun,84,150,138,0xffe5a5,.42);e(sun,84,36,36,0xffe6b9);
 for(int j=0;j<2;j++){
  M(-5,334);for(int i=-1;i<=16;i++)L(65*i,257+36*sin(4*i+j)+26*cos(5*i+j*1.8)+j*37);
  L(990,350);L(-5,350);closep();paintPath(j?(dark?0x172f50:0x32677b):(dark?0x2c4c75:0x698e97));}
 grad(sea,dark?0x101e49:0x096a92,310,230);R(-3,310,966,234,0);
 for(int i=0;i<108;i++){
  D x=fmod(65.73*i+25*T*(1+(i%5)*.1),1090.)-60,y=315+fmod(19*i,220);
  line(x,y,x+8+i%35,y,1.7,wh,.13+.12*sin(i+3*t));}
 if(ch==2){glitter(802,310,.67,0xfff4b5);gulls();}
 if(dark&&(ch==0||ch==13||ch==14))nightHarbour();
 D X=boat?142:ch==9?720:252;
 tr(X,314,0,boat?.58:1.04);
 e(0,-1,142,16,0x263759);for(int j=-1;j<=1;j++)e(j*56,-13,56,27,0x425075);
 R(-39,-218,78,205,4,dark?0x7e95a8:wh,3);
 for(int j=0;j<3;j++)R(-38,-63-61*j,76,25,2,dark?0x9c3656:crim);
 R(-53,-231,106,15,3,teal,3);R(-31,-270,62,42,5,pulse>.28?0xffea97:0x32618a,3);
 M(-48,-269);L(0,-306);L(48,-269);closep();paintPath(crim,3);
 R(-14,-56,28,35,10,ink,2);
 if(pulse>0)ray({0,-248},{X>480?-718.:763.,170+88*sin(5*u)},68,.40*pulse);
 pop();
 if(ch==13||ch==14){
  glitter(X,335,pulse,0xffc454);
  if(!boat)spark(X,56,pulse,1.06);
 }
 if(boat||ch==0||ch==9){
  bool big=boat&&ch!=13;
  D x=ch==14?729-276*v:ch==2?358+386*v:647+16*sin(T),z=big?1.06:.37;
  D y=big?416:338;
  tr(x,y+4*sin(2.8*T),.038*sin(2.31*T),z);
  line(-86,-7,-86,-248,8,coffee);
  M(-77,-235);L(-77,-85);L(42,-85);closep();paintPath(0xe7464a,3);
  for(int i=0;i<2;i++)line(-70,-136+17*i,-9+13*i,-136+i*17,6,wh);
  if(big){
   tr(48,-136,0,.53);R(-49,27,98,143,24,red,3);child(T,-.53,.22,1,ch==10?-.3:.59,-.38);hat(2);pop();
   flat(94,-90-26*sin(7*u),-1.06,.53,.92);}
  M(-218,-60);L(197,-60);L(146,17);L(-139,17);closep();paintPath(red,4);
  line(-187,-40,170,-40,13,wh);fish(0,-19,1.16,amber);
  for(int j:{-1,1}){e(j*113,-14,18,18,wh,3);e(j*113,-14,9,9,ink,2);}
  D f=obj=="reply"?signal(u):ch==8?.8*signal(u):0;
  if(ch==14){
   for(int j=0;j<26;j++){
    D k=fmod(j*.642+T*.67,1.);D xx=132+218*k,yy=15+14*sin(k*PI);
    line(xx,yy,xx+14,yy,2.5,0xcaf5ff,.7*(1-k));e(xx,yy-27*sin(k*PI),2,2,wh,0,ink,(1-k)*.76);
   }
  }
  if(f>.01&&ch!=13){glow(-103,-238,152,150,0xffcf4d,f);star(-103,-238,73*f);}
  pop();
 }
 if(dark&&ch!=14)fog(ch==0||ch==10?.69:.38);
}
D mood(int who){
 D p=(ch>=10&&ch<=13&&!(ch==13&&id>=11))||ch==0&&id<6?-.31:.43;
 if((act=="stop"||act=="wind"||act=="blackout")&&u>.39)p=-.77;
 if(dialog.find("!")!=string::npos&&ch<10)p=.94;
 if(dialog.find("?")!=string::npos)p=-.17;
 if(ch==14&&id>=4)p=.79;
 return p;
}
D motion(int i){
 D delay=i?.091:0;
 D a=.19+.048*((ch+id)%4);
 return bell(u,.035+delay,a+delay,a+.14+delay,a+.32+delay)+((id%3==0)?.29:.56)*bell(u,.57+delay,.67+delay,.72+delay,.88+delay);
}
D speak(D f){
 D k=sin(14.8*t+.91*sin(12*t)+ch)+.55*sin(23*t+f*3);
 return sm(k,-.5,.93)*beat(.012,.078,.78,.92);
}
void propHand(Body b,int role,string k,D lift,D dx,D tilt){
 D height=105-151*lift;
 D x=dx*lift+15*(1-lift);
 P q=b.shoulder(1)+P{x*b.d*b.z,height*b.z};
 hold(b,role,1,x,height,.26,1.45-1.6*lift,3);
 item(k,q.x,q.y,.73*b.z,tilt);
 flat(q.x-7*b.d*b.z,q.y+4,b.d==1?-.17:3.28,.58*b.z,.15,b.d<0);
}
void person(int who,D x,D y,D z,int d,bool saying,bool partner,string k="none",D feeling=3,int style=0){
 if(who==7){kitten(x,y,z,d,t*6,.42);return;}
 D q=motion(partner),j=(style+id+who)%5;
 D pivot=fade(.06,.21)-.63*fade(.65,.81);
 D g=saying?.66+.22*pivot:.57+.26*fade(.13,.27);
 D looking=k=="none"?(who==0?-.29:.22): .70-.84*fade(.26,.38)+.5*fade(.76,.89);
 D emo=feeling==3?mood(who):feeling;
 D nod=(saying?-.084:.054)*q+.065*ping(.52,.064);
 eyeBeat=(saying?.47:.79)*q;voiceOpen=saying?speak(1):0;
 D talk=voiceOpen>.38?-.59:emo;
 D bend=saying?.055*beat(.07,.27,.39,.73):-.027*ping(.35,.1);
 Body b=stand(x,y,z,d,who,talk,looking,g,nod,1.3+1.2*sin(3*t+who)+4*q,d*bend);
 voiceOpen=0;eyeBeat=0;
 if(ch>=8&&who==0)item("badge",x+11*d*z,b.hip.y-45*z,.31*z);
 if(saying&&j==3)hold(b,who,-1,-18-24*q,111-107*q,.52,-.61);
 else hold(b,who,-1,-12,128,.21,1.48);
 if(k!="none"){
  D lift=(.37+.39*fade(.07,.43)+.067*q-.12*fade(.83,.97));
  propHand(b,who,k,lift,83,.13*sin(3*t)*q);
 }else if(saying){
  D a=.34+.57*q;
  if(j==0)hold(b,who,1,25+55*a,102-143*a,.51,-.23,1);
  if(j==1)hold(b,who,1,46+39*q,51-52*q,.81,-.24);
  if(j==2)hold(b,who,1,9-63*a,93-119*a,.27,-1.9);
  if(j==3)hold(b,who,1,39+27*a,93-112*q,.73,-.45);
  if(j==4)hold(b,who,1,39+30*q,66-100*q,.45,-1.44);
 }else if(emo<-.15)hold(b,who,1,22+15*q,107-76*fade(.1,.55),.22,-1.04);
 else hold(b,who,1,13,128,.19,1.41);
}
void talkscene(){
 bool reply=isReply;
 int framing=(ch*2+id)%4;
 D lz=A==1?.94:A==0?.85:.89,rz=peer==1?.94:peer==0?.85:.89;
 D z=framing==1?1.21:framing==3?1.13:1.055;
 D x=framing==1?(reply?585:375):480;
 if(framing==2)z+=.085*fade(.04,.56);
 camera(x,246,z);room2();
 string l=reply?"none":obj,h=reply?obj:"none";
 if(obj=="tray"||obj=="cup"||obj=="box"){
  l=h="none";table(480,310);item(obj,480,287,.83);
 }
 person(A,framing==1?313:295,446,lz,1,!reply,false,l);
 person(peer,framing==1?656:666,446,rz,-1,reply,true,h);
 if(act=="memory"){
  R(0,0,960,540,0,0xfab75d,0,ink,.15);R(0,0,960,540,0,none,28,0xfce8b4);}
 pop();
}
void face(){
 string k=obj;
 int who=A;
 bool alarm=ch==0&&id<6||ch>=10&&ch<=13;
 D p=motion(0);
 int framing=(id+2*ch)%4;
 D x=(framing==0?581:framing==1?376:framing==2?489:405);
 int d=x>480?-1:1;
 D focus=fade(.08,.36),resolve=fade(.47,.71),shock=ping(.21,.09);
 D z=(framing==2?1.63:framing==1?1.40:1.31)+.064*focus;
 D y=framing==2?206:202;if(who==3||who==2)y+=12;
 if(who==1){y+=30;z*=.85;}
 if(ch==6&&id==15)d=1;
 D mood1=mood(who);
 bool ask=dialog.find("?")!=string::npos;
 bool loud=dialog.find("!")!=string::npos;
 D look=obj=="none"?-.13+.18*resolve:.87-1.07*fade(.24,.35)+.35*resolve;
 D eye=.16+.62*fade(.12,.2)-.24*fade(.68,.77);
 if(ch==6&&id==15)eye=.88-1.88*fade(.45,.57);
 D turn=.08+.64*focus-.17*resolve;
 if(ch==6&&id==15)turn=.78-1.56*fade(.5,.78);
 D tilt=(ask?-.097:.056)*focus-.047*resolve+.052*shock;
 if(ch==0&&id==8||ch==5&&id==2)tilt=.14-.17*resolve;
 speakerRole=who;smirk=ask?.93:.17;eyeBeat=shock+(loud?.39:.07);
 eyeStrain=alarm?.92*resolve:0;
 D blink=1-.99*pulse(u,.42+.04*(id%5),.021);
 if(ch==0&&id==8||ch==5&&id==2)blink*=.49+.34*resolve;
 voiceOpen=spoken?speak(2):0;
 D m=voiceOpen>.35?-.66:(ask&&u<.35?-.42:mood1);
 draw(load(("cache/"+r.k+".png").c_str()),-3,-3,966,546);
 glow(x-92,179,385,329,night?0x4474ff:0xffda89,.31);
 tr(x,y,0,z*d,z);
 tr(0,205,0,1.38);
 if(who<=1)Model::torso(who==1,20+22*turn);
 else{
 grad(shade(kit(who),wh,.24),shade(kit(who),ink,.32),-108,116);
 R(-57,-112,117,141,28,none,2.5);
 if(who==3){tr(8,-39,0,d,1);textAt("07",0,0,38,wh);pop();line(-41,-92,11,-70,6,wh);line(11,-70,42,-91,6,wh);}
 if(who==2)for(int i=0;i<3;i++)line(-54,-40+i*14,55,-40+i*14,4,wh);
 if(who==4)for(int j=-2;j<3;j++)line(19*j,-91,19*j,0,8,wh);
 }
 pop();
 glow(2,99,93,35,ink,.42);
 M(-74,91);B(-58,117,55,132,75,89);L(80,117);B(32,150,-67,148,-79,110);closep();
 grad(shade(kit(who),wh,.32),kit(who),94,40);finish(2.8);
 curve(-69,108,-43,126,37,142,72,111,2,wh,.6);
 if(who==0)for(int i:{-1,1}){
  D a=i*18+turn*19;
  e(a,132,5,5,ink);
  for(int k:{0,1})curve(a,132,a-5,150,a+9,165,a+3,182+8*i,k?3:6,k?wh:ink);
  R(a,180+8*i,7,11,2,amber,1.6);
 }
 if(who==1)for(int i=0;i<3;i++)e(-17,144+i*28,6,6,amber,2);
 if(ch>=8&&who==0)item("badge",-36,174,.58);
 if(obj!="none"||alarm||mood1<-.15){
  D a=fade(.06,.32)-.39*fade(.74,.9);
  P w=obj!="none"?P{142+11*a,207-115*a}:P{101-34*a,176-97*a};
  P shoulder={60,130};auto arm2=solve(T,"portrait",shoulder,w,89,81,-1);
  arm(arm2,kit(who),23);
  if(obj!="none")item(k,w.x+10,w.y,1.05,.08*sin(4*u));
  flat(w.x-6,w.y,obj=="none"?-1.86:-.04,.93,obj=="none"?.47:.27);
 }
 tr(5*turn+4*p,-2-6*shock+4*p,tilt);
 if(who==1)gran(T,eye,look,blink,m,turn*.88);
 else{child(T,eye,look,blink,m,turn,who==6);hat(who);}
 if(alarm&&shock>.13)gloss(112,-49,-.55,17+11*shock);
 if((alarm||ask)&&u>.24&&u<.9){
  D a=beat(.24,.39,.72,.90);tr(-89,1+26*fade(.24,.86),.16,max(.01,a));M(0,-13);B(20,14,-19,14,0,-13);closep();paintPath(0x80dcfe,1.7);e(2,1,2,2,wh);pop();
 }
 pop();pop();
 if(ch==14&&id>=12)kitten(716,431,1.55,-1,2,1);
}

void crossing(){
 bool run=act=="race"||act=="jump",stop=act=="stop";int role=A;
 bool reverse=ch==7&&act=="race";int d=reverse?-1:1;
 D length=act=="jump"?600:run?919:stop?394:648;
 D q=stop?sm(u,.015,.55):run?.59*u+.41*sm(u,0,.98):mix(u,ease(u),.31);
 D distance=length*q; if(ch==7&&act=="carry")distance*=.78;
 D x=d==1?(act=="jump"?327:stop?92:run?12:142)+distance:936-distance;
 D z=act=="jump"?.789:role==1?.9:.85;
 D amount=run?1:stop?1-sm(u,.43,.62):.88+.12*beat(0,.15,.79,1);
 D y=448;
 D hop=act=="jump"?max(0.,1-pow((u-.496)/.153,2)):0;
 D settle=stop?ping(.54,.09):0;
 D zoom=act=="jump"?1.0:run&&ch==10?1+.24*(1-fade(.12,.55)):1.0;
 camera(x+d*45,act=="jump"?264:288,zoom);room2();
 if(act=="jump")littleball(716-175*u,439-5*sin(u*PI));
 if(ch==6||ch==7){cone(274,401,.69);cone(718,399,.69);}
 if(stop){
  if(ch==1)kitten(819-96*fade(.1,.74),452,1.06,-1,13*min(u,.82),settle);
  else if(ch==4){R(737,243,12,207,4,coffee,2.6);item("disk",743,264,2.38);}else{R(666,115,10,345,4,teal,2);item("flag",673,212,.89);}}
 if(run&&d>0)dash(x-20,y-117,.42);
 if((act=="walk"&&A!=peer&&peer!=7)||(ch==10&&run)){
  gaitRole=peer;gaitObject="none";profile(x-d*170,y-28,.75,d,distance/.75,amount,run,run?.096:.012,0,.11,.5);}
 if(act=="carry"&&ch==7){
  gaitRole=3;gaitObject="rope";profile(x+185,414,.71,1,distance/.71,amount,0,.025,0,.33,.39,1);}
 gaitRole=role;gaitObject=obj;
 bool held=act=="carry"||act=="jump"||stop&&(obj=="cup"||obj=="lens")||act=="walk"&&obj!="none"||obj=="box"||obj=="lantern"||ch==6&&run&&A==3;
 profile(x,y-hop*72,z,d,(distance+(act=="jump"?281:0))/z,amount,run,run?.096:(.007-.066*settle),22*settle+.9,.53-.71*fade(.11,.32),stop?-.52:ch>=10&&ch<14?-.24:.66,held,.073*settle-.03*hop);
 if(ch==6&&act=="carry")cone(514,502,1.05);
 pop();
}
void props(){
 bool hunt=act=="hunt",place=act=="place",offer=act=="offer";
 bool cat=peer==7;
 D move=fade(.07,.54),low=beat(.17,.43,.6,.9);
 D x=337;
 camera(463,255,1.09+.07*fade(.13,.72));
 room2();
 if(peer!=A&&!cat&&ch!=9)person(peer,709,450,.84,-1,false,true,"none");
 if(cat)kitten(664-73*move,468,1.05,-1,11*min(u,.6),move);
 Body b=stand(x,451,.9,1,A,.36-.68*low,.55,.86,.077*low,25*low,.047*low);
 hold(b,A,-1,-18+35*low,117-30*low,.48,1.27);
 P wrist=b.shoulder(1)+P{(61+36*move)*.9,(45+38*low)*.9};
 D handY=wrist.y;
 D baseY=obj=="cup"||obj=="tray"?305:obj=="box"?308:314;
 D target=place?fade(.04,.52):hunt?1-fade(.52,.88):0;
 if(!offer){table(509,318);if(hunt&&obj!="box"&&ch!=9)item("box",565,308,.68);}
 D dx=hunt?464-11*fade(.51,.92):422+57*move;
 D dy=place?mix(246.,baseY,target):hunt?mix(266.,baseY,target):237+36*cos(u*5);
 if(ch==3&&hunt){dx=453-36*beat(.21,.41,.61,.92);dy=367-80*fade(.32,.76);}
 D wx=dx-16,wy=dy+3;if(ch==3&&place){wx=458-26*fade(.46,.84);wy=269-37*fade(.46,.84);}
 if(place&&ch!=3){wx-=53*fade(.61,.94);wy+=24*fade(.61,.94);}
 if(hunt){wx-=45*(1-move);wy+=9*(1-move);}
 P s=b.shoulder(1),delta=P{wx,wy}-s;
 D L=length(delta);if(L>115)delta=delta*(115/L);
 P dst=s+delta;
 limb(s,dst,1,.9,kit(A),.17,.12,3,5);
 if(ch==9){
  if(place){
    D w=beat(.09,.39,.63,.87);
    Body bp=stand(620,451,.84,-1,3,.53,.72,.79,.08*w,13*w,-.06*w);
    hold(bp,3,-1,-21,124,.19,1.38);
    P right=bp.shoulder(1);
    P hit=tween(right+P{-24,96},P{dx+24,dy-15},w);
    limb(right,hit,-1,.84,kit(3),.27,3.2,0,5);
  }else person(3,709,450,.84,-1,false,true,"none");
 }
 if(ch==3&&place){
   D a=fade(.54,.88);
   R(430,267,104,46,5,0xb75d32,2.4);fish(483,290,.96,amber);
   R(467,267,32,9,2,0x431e43,2);
   tr(533,265,1.11*a);
   R(-104,-15,106,16,4,0xffab40,2.2);line(-101,-9,-4,-9,2,0xffed97);
   pop();
   if(a>.26){e(482,269-8*a,24,7,teal,2);glow(482,252,73,49,0xa7ffff,.58*a);}
 }else if(ch==11&&hunt){
   for(int j=0;j<3;j++)wheel2(510+47*j,292,.39+.026*j,.14*j);
   item("gear",dx,dy,.6);
 }else if(obj!="none")item(obj,dx,dy,.79,.099*(1-move));
 flat(dst.x,dst.y,-.16,.69,place?.18+.64*fade(.5,.83):.47-.34*move);
 if(offer&&!cat&&peer!=A){
  if(u>.46)twinkle(dx,dy-26,.78*ping(.68));}
 if(ch==3&&hunt)gloss(541,227,-.63,29);
 pop();
}
void catAct(){
 D move=sm(u,.15,.73),nod=ping(.74);
 room2();
 D x=ch==14&&act=="code"?526:(ch==14?683:765)-207*move;
 if(r.k=="w"){
  R(65,277,499,133,33,0xc0624d,3);R(66,256,490,94,31,wh,3);R(116,231,190,73,24,0xffe3c4,2);
  tr(237,217,1.38,.72);child(t,0,.25,fade(.55,.76),-.22,.2);pop();
  R(289,188,249,139,42,blue,3);for(int i=0;i<4;i++)line(347+43*i,206,347+43*i,306,2,0x429df5);
  if(obj=="clock")item(obj,698,420,1.29);
  if(ch==14&&id>=12)R(0,0,960,540,0,ink,0,ink,.38);
 }else{
  if(A!=7)person(A,226,450,.86,1,spoken,0,"none",.69-.83*move);
  if(ch==9){table(668,317);for(int j=-1;j<=1;j++)fish(667+j*56,302,1.23,0x97c5ce);}
  if(ch==12)item("bird",493,446,1.03);
 }
 if(obj=="ball")littleball(687-398*sm(u,.04,.61),452);
 if(obj=="roll"&&ch!=9&&r.k!="w")item("roll",484,452,.76);
 D height=ch==9?312:465;
 kitten(x,height-52*ping(.43,.103),1.11,(ch==14&&act=="code")?1:-1,17*min(u,.74),nod);
 if(u>.75)gloss(x+14,height-69,-.56,19);
}
void group(){
 bool upset=act=="blackout"||ch==9&&id>10;
 room2();D cheer=sm(u,.18,.42)-.77*sm(u,.74,.93);
 if(ch==6||ch==7||ch==9){for(int i=0;i<6;i++)applaud(93+i*149,368,.45,i<3?1:-1,i%2?3:4,cheer*.56);}
 int roles[3]={A,peer,H};
 for(int i=0;i<3;i++){
  int who=roles[i];int d=i==2?-1:1;
  D x=195+282*i,z=i==1?.93:.8;
  if(i==1)person(who,x,453,z,d,spoken,false,obj,upset?-.72:.84);
  else if(upset)person(who,x,448,z,d,false,true,"none",-.62);
  else applaud(x,446,z,d,who,cheer);
 }
 if(ch==1||ch==14){R(-10,341,990,89,12,0xffca88,3);for(int i=0;i<6;i++){item("roll",74+159*i,384,.88);e(74+159*i,403,43,7,wh,1.6);}}
 if(ch==13||ch==14)burst(804,158,t*.74);
}
void focus(){
 D q=fade(.12,.8),p=motion(0);
 int who=A;
 room2();
 if(act=="wind"||act=="flag"){
  D sway=act=="flag"?1.64*fade(.36,.49):.46*sin(11*t);
  Body b=stand(456,452,.95,1,who,-.22,.2,.43,.036*sin(t*4));
  hold(b,who,-1,-17,125);
  P s=b.shoulder(1);D x=58,y=act=="flag"?-77+117*fade(.36,.49):14+18*p;
  hold(b,who,1,x,y,.4,-.39,3);
  P w=s+P{x*.95,y*.95};
  item(obj,w.x,w.y,1.41,sway);flat(w.x,w.y,-.44,.72,.09);
  if(ch==6&&act=="wind"){R(670,206,27,236,7,coffee,3);twist(w,{684,310});}
  if(act=="wind")for(int j=0;j<26;j++){D x=fmod(j*89+t*468,1150.)-100,y=fmod(j*77.,396.)+43;line(x,y,x+48,y-4,2,wh,.34);oval(x+18,y,7,3,4*t,amber);}
  return;
 }
 bool inside=r.k=="c";
 Body b=stand(248,448,.91,1,who,.42,.15,.8,-.041*p,14*(1-q));
 hold(b,who,-1,-17,125);
 D y=31-54*q;hold(b,who,1,85,y,.2,-.36);
 P w=b.shoulder(1)+P{85*.91,y*.91};item("lens",w.x+14,w.y,1.07,-.32+.54*q);
 P start=w+P{16,-24};
 P goal={743,214};
 bool miss=ch==4&&id==3;
 if(!inside){
  R(737,243,12,207,4,coffee,2.6);item("disk",743,264,2.38);}
 D drift=ch==4&&id==14?51*sin(2*PI*u)*(1-q):0;
 P endPt={743+drift,(miss?355-316*q:51+163*q)+7*sin(14*t)*(1-q)};
 ray(start,endPt,14,.57);
 twinkle(endPt.x,endPt.y,1.36);if(!miss&&u>.75)glint(743,214,fade(.75,1));
}
void rigging(){
 bool two=act=="team"||ch==12&&id==10,hoist=act=="winch",pumpkin=ch==5;
 D cycle=ch==0?1.35:hoist?1.99:2.7;
 D phase=u*cycle,step=fmod(phase,1.),tug=sm(step,.055,.57)-sm(step,.68,.99);
 D progress=(floor(phase)+sm(step,.055,.57))/cycle;
 bool stalled=ch==0||ch==11||(ch==12&&id>9);
 D up=(ch==5&&id<9?beat(.04,.44,.46,.8):stalled?.24*ping(.4,.24):sat(progress));
 if(ch==5){
  if(id==5)up=.79*fade(.08,.65);
  if(id==7)up=.78*(1-fade(.11,.45))+.09*ping(.51,.065);
  if(id==12)up=.84*sat(progress);
  if(id==13)up=.84;
 }
 if(ch==11)up=0;
 D baseY=ch==13&&id>2?253:378;
 D weightY=baseY-(ch==13&&id>2?112:180)*up;
 if(ch==13){ D level=id==0?0.:id==2?.34:.69;weightY=364-218*(level+.31*sat(progress)); }
 if(ch==12)weightY=378-26*(id>=10?1.:sat(progress));
 D lead=two?471:302;
 camera(hoist?653:469,251,hoist?1.29:1);
 room2();
 if(two){
  glow(463,436,155,23,0x171229,.68);
  for(int x:{369,526}){
   R(x,333,23,108,3,0x73413b,3);R(x-4,414,31,22,3,teal,2);
  }
  line(380,417,536,345,18,ink);line(380,417,536,345,13,0x96563b);
  line(380,345,536,417,18,ink);line(380,345,536,417,13,0xb96c39);
  e(459,381,7,7,amber,2);
  R(352,331,214,22,4,0xad5534,3);R(349,328,219,11,3,0xffb95d,2);
  for(int x:{370,545})e(x,345,4,4,amber,1.5);
  e(471-19*tug,334,66,7,ink,0,ink,.43);
 }
 P pulley={647,85},end={794,weightY-64};
 for(int i:{-1,1})R(724+166*i,59,22,382,5,coffee,2.5);
 R(550,30,363,37,5,0x924441,3);
 twist(pulley,{794,85});twist({794,85},end);
 item(pumpkin?"basket":"weight",end.x,weightY,1,.055*sin(8*t));
 for(int j=0;j<2;j++){D x=j?794:647;wheel2(x,85,1.04,-up*6);}
 D angle=-.475,drop=sin(angle),rise=cos(angle);
 P lineDir={rise,drop};P tail=pulley-lineDir*(two?692:546);twist(pulley,tail,11);
 for(int i=0;i<1+two;i++){
  int role=i?peer:A;D x=lead-223*i;
  D q=ch==5&&id==13?.16*(1-fade(.02,.32)):tug;
  D fy=two?321+113*i:438;
  Body b=stand(x-19*q,fy,two?.73:.91,1,role,.37-.79*q,-.63,.68,.09*q,18*q,.055-.146*q);
  for(int j:{-1,1}){
   D along=(647-x-33)/rise-j*34+36*q;
   P w=pulley-lineDir*along;
   P s=b.shoulder(j);
   D gap=length(w-s)/b.z;
   if(gap>134){P wp=s+(w-s)*(130*b.z/length(w-s));w=wp;}
   limb(s,w,j,b.z,kit(role),.05+.48*ping(.72+.068*j,.063),-.56,0,5);
  }
 }
 D x=(two?114:521)-25*tug;R(x,86+(647-x)*.514-14,17,30,4,red,2.2);
 pop();
}
void embrace(){
 room2();
 D x=184+230*fade(.04,.46);
 if(u<.47){
  gaitRole=0;profile(x,449,.81,1,(x-184)/.81,1.,1,.091,0,-.6,.99);
  Body d=stand(557,449,1,-1,2,.96,.55);for(int i:{-1,1})hold(d,2,i,i==1?72:44,63-75*v,.81,-.19);
 }else{
  D a=fade(.47,.65);
  Body d=stand(552,449,1,-1,2,.86,.55,.67,.053,28*a,-.05*a);
  Body b=stand(412+24*a,448-21*a,.81,1,0,.95,-.39,.75,.05,0,.09);
  hold(b,0,-1,63,38,.39,-.17);hold(b,0,1,94,-24,.69,-.32);
  hold(d,2,1,83+11*a,18+31*a,.32,.26);hold(d,2,-1,-26,111);
  heartmark(487,97-41*a,1.5*a,red);
 }
}
void phoneShot(){
 char name[70];sprintf(name,"cache/%03d.screen",F);auto file=fopen(name,"r");if(!file)abort();
 double x,y,x1,y1,x2,y2;if(fscanf(file,"%lf %lf %lf %lf %lf %lf",&x,&y,&x1,&y1,&x2,&y2)!=6)abort();fclose(file);
 GlassMatrix mat{(x1-x)/270,(y1-y)/270,(x2-x)/520,(y2-y)/520,x,y};
 save();cairo_transform(cr,&mat);M(0,0);L(270,0);L(270,520);L(0,520);closep();cairo_clip(cr);
 draw(load(("bg/"+r.k+".png").c_str()),-324,0,938,528);
 if(ch==10){
  R(0,0,270,520,0,0x121d4c,0,ink,.83);
  tr(135,181,0,.76);child(t,.13,.23,1,.41,.13);hat(2);pop();textAt("BỐ",135,316,42,wh);
  for(int i:{-1,1}){e(135+59*i,425,33,33,i<0?red:mint);curve(135+59*i-17,432,135+59*i-15,411,135+59*i+15,411,135+59*i+17,432,7,wh);}
  for(int j=0;j<3;j++)e(135,181,100+fmod(61*t+j*17,53.),100+fmod(61*t+j*17,53.),none,2,mint,.6);
 }else{
  if(ch==0)person(0,135,401,.81,1,true,false,"roll");
  else {person(0,72,391,.62,1,false,false,ch==9?"lantern":"none");person(ch==7?3:1,197,385,.69,-1,true,true,"none");}
  R(10,15,91,34,10,ink,0,ink,.7);e(29,32,8,8,red);textAt("REC",65,40,20,wh);
  e(135,460,34,34,wh,3);R(117,442,36,36,7,red);
 }
 pop();
}
void subtitle(){
 string txt=dialog;
 if(txt.empty())return;
 if(spoken)txt.erase(0,1);
 D width=spoken?720:846,sz=spoken?24:23;
 cairo_select_font_face(cr,"DejaVu Sans",0,1);cairo_set_font_size(cr,sz);
 auto measure=[](string a){D ext[6];cairo_text_extents(cr,a.c_str(),ext);return ext[2];};
 vector<string> lines;string z;istringstream stream(txt);string word;
 while(stream>>word){string test=z.empty()?word:z+" "+word;if(measure(test)>width){lines.push_back(z);z=word;}else z=test;}
 lines.push_back(z);
 D w=0;for(auto&line:lines)w=max(w,measure(line));w+=44;
 D h=24+31*lines.size(),cy=521-h/2,x=480;
 C c=spoken?0xfff9ec:0x15112f;
 R(x-w/2,cy-h/2+3,w,h,18,ink,0,ink,.23);
 R(x-w/2,cy-h/2,w,h,18,c,spoken?2.6:0,ink,spoken?.99:.91);
 if(spoken){D a=x+(isReply?1:-1)*w*.27;M(a-14,cy-h/2+3);L(a+(isReply?17:-17),cy-h/2-12);L(a+14,cy-h/2+3);paintPath(c);}
 for(int i=0;i<lines.size();i++)textAt(lines[i].c_str(),x,cy+31*(i-(lines.size()-1)*.5),sz,spoken?ink:wh);
}
bool has3(string k){return k=="inspect"||k=="macro"||k=="swap"||k=="coil"||k=="phone";}
#include "staging.h"
void scene(D a){
 eyeBeat=eyeStrain=voiceOpen=smirk=0;speakerRole=0;T=a;F=round(25*a);joint_id=0;
 auto it=lower_bound(film.begin(),film.end(),F,[](const Cut &row,int f){return row.b<=f;});r=*it;
 ch=r.ch;id=r.i;act=r.act;obj=r.obj;A=r.roles[0]-'0';peer=r.roles[1]-'0';H=r.roles.size()>2?r.roles[2]-'0':1;
 night=string("ndhcl").find(r.k)!=string::npos;
 u=(F-r.a)*1./(r.b-r.a-1);v=ease(u);t=(F-r.a)*.04;dt=(r.b-r.a)*.04;
 dialog=r.words;auto pos=dialog.find('|');if(pos!=string::npos)dialog=u<.5?dialog.substr(0,pos):dialog.substr(pos+1);
 isReply=dialog[0]=='>';spoken=isReply||dialog[0]=='<';
 if(specialScene()){}else if(has3(act)){
  if(getenv("SCAN"))return;
  draw(load(("cache/"+r.k+".png").c_str()),-3,-3,966,546);
  Close::picture(F,atoi(getenv("SIZE")?getenv("SIZE"):"384"));
  if(act=="phone")phoneShot();
  if((ch==0||ch==2)&&act=="inspect"&&obj=="key")marks(.94*signal(u));
  if(ch==13&&obj=="lens"){
   D f=fade(.67,.97);spark(489,215,f,2.1);R(-1,-1,962,542,0,0xfffbd4,0,ink,.75*f);}
  if(ch==14&&obj=="bird")for(int i:{-1,1})twinkle(480+i*(182+38*v),243-91*v,.8*ping(i==1?.74:.62,.08));
 
  if(act=="macro"&&obj=="lens")twinkle(455-49*v,178+12*sin(6*u),.42+.7*ping(.53,.13));
  if(act=="macro"&&obj=="box"&&ch==10){
   R(376,294,208,58,6,wh,2);textAt("DỰ PHÒNG",480,324,25,crim);}
 }else if(act=="talk"||act=="memory")talkscene();
 else if(act=="walk"||act=="race"||act=="carry"||act=="jump"||act=="stop")crossing();
 else if(act=="close")face();
 else if(act=="crowd")group();
 else if(act=="hunt"||act=="offer"||act=="place")props();
 else if(act=="pull"||act=="winch"||act=="team")rigging();
 else if(act=="cat")catAct();
 else if(act=="ship"||act=="sea"||(act=="code"&&r.k!="w"&&r.k!="c")){
  D brightness=act=="code"?signal(u):obj=="beam"||ch==8&&act=="sea"?1:0;
  if(ch==9)brightness=1-fade(.12,.41);
  if(ch==13&&act=="ship")portal();
  else if(ch==14&&act=="ship")quay();
  else if(ch==13&&act=="sea"&&obj=="none"){
   camera(563,282,1.43+.24*v);seascape(false,0);pop();
   for(int i:{-1,1}){
    tr(480+i*368,386,0,i<0?.97:-.89,.96);
    e(0,8,142,152,0x101734);R(-109,115,241,132,47,0x101734);
    if(i>0){R(-104,-132,221,36,18,0x101734);R(-110,-113,289,23,9,0x101734);}
    curve(5,-143,74,-142,123,-81,139,-36,4,0xa6dafa,.69);pop();
   }
   R(210,402,540,17,3,0x302344);
  }
  else seascape(act=="ship",brightness);
 }
 else if(act=="wind"||act=="aim"||act=="flag")focus();
 else if(act=="hug"){
  camera(481,234,1+.37*fade(.37,.79));embrace();pop();
  glow(468,75,471,302,0xffac69,.2*fade(.47,.68));
  for(int i=0;i<24;i++){D x=fmod(173*i+T*24,968.),y=fmod(1048-156*u+i*191,533.);if(abs(x-480)>201)
    glow(x,y,11+i%7,11+i%7,0xffda83,(.41+.25*cos(i+T*3))*fade(.41,.62));}
 }
 else if(act=="room"){camera(470+105*(v-.5),221,1+.16*v);room2();person(A,270,446,.85,1,false,false,obj);
  person(peer,680,446,.88,-1,true,true,id%2?"none":"lantern");if(obj=="gear")wheel2(493,276,2.19,.12);pop();}
 else if(act=="blackout"){
  if(ch==14)catAct();else group();
  R(0,0,960,540,0,0x080a26,0,ink,.88*(fade(.16,.31)-.65*ping(.39)-.59*ping(.59)));
 }
 else if(act=="code"){
  if(ch==14){
  catAct();D flash=signal(u);
  R(0,0,960,540,0,ink,0,ink,.65-.28*flash);
  D x=624;R(x-58,412,116,36,12,coffee,3);R(x-21,397+9*flash,42,14,6,red,2);
  item("light",774,436,1.45);spark(774,387,flash,1.4);
  glow(665,388,313,198,0xffce54,.48*flash);
  P p={x,374+28*flash};line(546,438,p.x,p.y,20,ink);line(546,438,p.x,p.y,15,0xff9633);e(p.x,p.y,16,12,wh,2);
 }
  else{room2();person(0,330,441,.86,1,true,false,"light");ray({427,206},{981,150},68,signal(u)*.64);twinkle(427,206,signal(u)*1.4);}
 }
 else abort();
 if(ch==8&&id<6)R(0,0,960,540,0,0xd79449,0,ink,.115);
 if(ch==0&&id<6)R(0,0,960,540,0,0x222655,0,ink,.13);
 if(false){R(27,25,206,45,18,ink,0,ink,.9);textAt("Ba tuần trước",130,47,21,wh);}
 if(ch==13&&id==6)R(0,0,960,540,0,0xfffbd4,0,ink,.75*(1-fade(0,.18)));
 if(!(ch==13&&obj=="reply"&&u<.42)&&!(ch==14&&act=="code"&&u<.42))subtitle();
 if(F>22481)R(0,0,960,540,0,0x170d36,0,ink,sm(F,22481,22499));
}
