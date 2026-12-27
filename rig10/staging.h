// Persistent stage marks. Lateral blocking is shared across wide shots and inserts.
void breakfast(){
 D lift= id==1 ? fade(.08,.59):0;
 D reach= id==1 ? fade(.01,.23)-fade(.69,.95):0;
 camera(483,267,id==0?1.04:1.19);
 room2();
 Body kid=stand(311,445,.84,1,0,.39-.69*reach,.61,.76,-.054*reach,2+6*reach,.025*reach);
 hold(kid,0,1,55,97-52*reach,.57,-.17);hold(kid,0,-1,-21,124,.43,1.42);
 D lean=fade(.07,.43)-fade(.69,.93);
 voiceOpen=id==0?speak(0):0;
 Body b=stand(639,445,.9,-1,1,id==0&&voiceOpen>.3?-.64:.63,.68,.69,.086*lean,6+10*lean,-.046*lean);
 voiceOpen=0;
 hold(b,1,-1,-22,119,.46,1.45);
 table(480,319);
 R(405,298,150,16,6,teal,2.4);R(405,295,150,9,4,amber,2.1);
 line(412,298,546,298,1.7,0xfff0ac);
 D px=546-66*lift,py=271-25*sin(lift*PI)+22*lift;
 P s=b.shoulder(1);
 P w={px+28+45*fade(.68,.95),py-18+33*fade(.67,.99)};
 limb(s,w,-1,.90,wine,.1,.04,3,1);
 tr(px,py,0,.77);
 e(37,-27,17,16,0xffd493,2.6);e(37,-27,9,8,coffee,1.8);
 R(-31,-58,62,58,8,0xffdea7,2.3);R(-30,-11,60,6,2,0xf9a04b);
 e(0,-57,31,8,0xffecd8,2);e(0,-56,27,5,coffee);heartmark(0,-29,.94,crim);
 pop();
 flat(w.x,w.y,PI+.25,.66,.13+.71*fade(.62,.82),true);
 if(id==1&&u>.58&&u<.77)gloss(440,279,-2.45,15);
 pop();
}
void carryPast(){
 // A single travel coordinate through approach, hazard and stop.
 bool game=ch==6;
 int shot=game?id-7:id-5;
 D route=shot==0?203*ease(u):shot==1?203+78*u:281+129*sm(u,0,.53);
 D x=46+route;
 D brace=shot==2?ping(.53,.094):0;
 D amount=shot==2?1-fade(.38,.62):.94;
 D d=shot==1?1.11+.07*v:1;
 camera(shot==1?478:480,shot==1?305:270,d);room2();
 if(game){cone(230,413,.72);cone(743,409,.74);}
 gaitRole=0;gaitObject="cup";
 profile(x,442,.85,1,route/.85,amount,0,.016-.064*brace,14*brace,
  shot==0?.22:.5+.36*fade(.1,.34),shot==0?.54:-.43,1,.086*brace);
 if(shot==1||shot==2){
  if(!game){
   D k=shot==1?fade(.01,.84):1;
   D px=911-253*k;
   kitten(px,456,.99,1,shot==1?min(.85,u)*12:10.2,.88*brace);
   if(shot==2&&u>.38&&u<.74)gloss(553,330,-1.1,14);
  }else littleball(836-120*ease(u),437-23*abs(sin(PI*2*u))*(1-u));
 }
 pop();
}
void handoff(){
 bool cat=peer==7;
 bool right=A==1;int d=right?-1:1;
 D take=fade(.22,.58),put=fade(.61,.9),ready=fade(.05,.35);
 D x=480-147*d,y=480+147*d;
 D z=A==1?.91:.85,rz=peer==1?.94:.85;
 camera(480,233,1.19+.06*ready);
 room2();
 Body giver=stand(x,451,z,d,A,.53,.57,.74,.05*ready,6*ready,.047*d*ready);
 hold(giver,A,-1,-19,122,.36,1.22);
 D height=257-23*ready+19*put;
 D px=480+d*(-34*(1-ready)+27*put);
 P at={px,height};
 auto reach=[&](Body b,int role,int side,D a){
  P s=b.shoulder(1);
  P w=tween(s+P{33.*side*b.z,101*b.z},at+P{-15.*side,-2},a);
  P v=w-s;if(length(v)>129*b.z)w=s+v*(129*b.z/length(v));
  limb(s,w,side,b.z,kit(role),.37,0,3,5);return w;
 };
 P w=reach(giver,A,d,1-put*.92),other={};
 if(!cat){
  Body receiver=stand(y,452,rz,-d,peer,.45,.64,.8,-.057*take,8*take,-.05*d*take);
  hold(receiver,peer,-1,-17,119,.43,1.44);
  other=reach(receiver,peer,-d,take);
 }else{kitten(596-40*ready,453,1.16,-1,7*ready,take);item("bird",622,448,1.05);}
 item(obj,px,height,.96,-.09*d*(1-ready));
 flat(w.x,w.y,d>0?-.18:3.32,.62,.18+.65*put,d<0);
 if(!cat)flat(other.x,other.y,d<0?-.18:3.32,.61,.74-.61*take,d>0);
 pop();
}
void shout(){
 D yell=beat(.075,.16,.58,.78),flinch=beat(.17,.27,.73,.93);
 camera(556,226,1.22+.035*flinch);room2();
 eyeBeat=.84*yell;
 Body boy=stand(256,447,.83,1,0,.83,.04,.74,-.08*flinch,7*flinch,-.05*flinch);
 hold(boy,0,1,44,83-114*flinch,.59,-.81);hold(boy,0,-1,-18,118,.42,1.32);
 voiceOpen=yell;
 Body kid=stand(492,444-13*yell,.87,1,3,yell>.32?-.86:.52,-.31,.65,-.14*yell,8*(1-yell),.037*yell);
 voiceOpen=0;
 hold(kid,3,-1,-28-24*yell,119-31*yell,.21,1.71);
 P s=kid.shoulder(1),palm=tween(s+P{21,92},s+P{37,-42},yell);
 limb(s,palm,1,.87,kit(3),.89,-1.72,0,1);
 eyeStrain=1.5*flinch;
 Body b=stand(747,454,.93,-1,1,-.4,.15,.64,.11*flinch,18*flinch,.07*flinch);
 for(int j:{-1,1})hold(b,1,j,j*(21+27*flinch+38*ping(.231,.065)),114-202*flinch,.28+.26*flinch,-1.41);
 if(yell>.08)for(int i=-1;i<=1;i++){
  D dx=8*fmod(t*4,1.);
  line(563+dx*2,165+15*i,602+dx,164+34*i,5,amber,yell);
 }
 pop();
}
void sight(){
 D a=fade(.06,.43),b=fade(.51,.77),aim=ch==13?b:a;
 bool bad=ch==4&&id==3,finale=ch==4&&id==14;
 room2();
 int who=A;
 if(ch==4&&id>=11){
  D k=finale?.53*sm(u,.1,.65):sin(6*u)*.95;
  D X=805-33*k;
  Body mate=stand(X,448,.79,-1,3,.14+.67*b,-.25,.91,-.043*k,7*abs(k));
  hold(mate,3,-1,-18,125,.52,1.43);
  P w=mate.shoulder(1)+P{-94,29};
  hold(mate,3,1,119,36,.18,-.18);
  line(w.x,w.y,w.x-26,w.y-78,8,coffee);
  item("disk",w.x-26,w.y-33,1.85,k*.48);
 }
 Body person1=stand(239,447,.89,1,who,bad?-.25:.13+.64*b,.18-.6*a,.8,.051*aim,11*(1-aim),.015+.043*bad*aim);
 hold(person1,who,-1,-14,125);
 D lift=bad?56-110*a:2-33*aim;
 P w=person1.shoulder(1)+P{79,lift*.89};
 hold(person1,who,1,89,lift,.28,-.15);
 P source=w+P{11,-22};
 item("lens",w.x+11,w.y,1.05,0);
 P dst={740,bad?332-274*a:49+167*aim};
 if(ch==4&&id<11){
  R(737,242,11,207,4,coffee,2.6);item("disk",743,262,2.3);
 }else if(ch==4){
  dst={finale?631.:643+24*sin(7*u),finale?195.:182+36*cos(5*u)};
 }else dst={886,44+98*aim};
 ray(source,dst,12,.61);twinkle(dst.x,dst.y,1.19+.16*sin(3*t));
 if(finale&&u>.68)glint(dst.x,dst.y,fade(.68,.9));
}
void corner(){
 D j=fade(.07,.44),h=ping(.46,.12);
 room2();
 R(657,260,43,196,5,coffee,2);R(655,254,47,16,5,amber,3);
 for(int k=0;k<3;k++)R(652,295+k*11,54,9,4,0xffc977,2);
 Body b=stand(469-73*j,440,.87,1,3,-.59,.43,.86,-.04*h,17*h,-.04*h);
 P w=b.shoulder(1)+P{85,44};
 twist(w,{664,310});
 hold(b,3,1,97,51,.12,-.26);hold(b,3,-1,-31,123,.28,1.24);
 if(h>.2)gloss(628,279,-2,16);
}
bool specialScene(){
 if(ch==1&&id<2){breakfast();return true;}
 if((ch==1&&id>=5&&id<=7)||(ch==6&&id>=7&&id<=8)){carryPast();return true;}
 if(act=="offer"&&A!=peer&&peer!=7){handoff();return true;}
 if(act=="aim"){sight();return true;}
 if(ch==6&&act=="wind"){corner();return true;}
 if(ch==13&&id==13){shout();return true;}
 return false;
}
