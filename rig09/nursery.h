// Shared contact in camera space. The palm is behind the finger and the thumb passes in front.
void fingerHold(P p,D z,D contact,D close,D t){
 tr(p.x,p.y,0,z);
 tr(-15,3);
 R(-19,-14,38,41,13,0xf2edff,2.4);
 for(int i=-1;i<=1;i++){
   D c=sm(close,(i+1)*.10,.77+.09*i);
   tr(i*12.,-5,i*.22*(1-c));
   lilac(-35,40);R(-6.4,-33+c*19,12.8,38-c*19,6,none,2);pop();
 }pop();
 tr(44*(1-contact),-3);
 R(7,-19,48,37,13,0xfdfbff,2.35);
 for(int i=0;i<2;i++)R(2+i*2,-22+i*10,25,12,6,wh,2);
 M(30,-4);L(-31,-4);B(-41,-4,-41,9,-31,9);L(8,9);B(18,19,33,18,41,14);L(49,13);L(49,-10);L(32,-10);closep();lilac(-14,30);finish(2.15);
 R(-35,-2,10,6,3,0xffeff4,.85,0xd9aed4);
 R(44,-19,12,36,4,coffee,1.9);clockface(49,-5,.49,t);pop();
 if(close>.16)for(int i=-1;i<=1;i++){
   D c=sm(close,.21+.06*i,.69+.07*i);if(c>.03)R(-21.1+i*12,-14,12.2,8+9*c,5.4,wh,1.9);
 }
 D q=sm(close,.22,1);
 tr(-7,17,.22-1.26*q);
 lilac(-6,14);R(-8,-6,30-4*q,13,6.5,none,2.2);pop();pop();
}
// Three views of a single crib. All moving parts are anchored to its mattress.
void couple(D t,D u){
 D c=sm(u,.30,.98),q=.026*sin(t*2.1);
 P grip={515+8*sin(t*1.3),286+6*cos(t*2.4)};
 tr(530,166,0,1.44);tr(0,142,0,1.5);Model::torso(true,-17);pop();tr(0,-4,q,.88);gran(t,-.48,.91,1,.51,-.52);pop();pop();
 limb({432,275},{381,338},-1,1.04,wine,0,0,3,1);
 R(208,379,556,123,14,0xd29961,3);R(226,428,517,74,4,0x8a5847,2);
 for(int i=0;i<3;i++)R(258,475-i*17,153,15,3,i==1?0x76cadc:0xffe9ad,2);
 M(253,336);L(708,336);L(774,400);L(191,400);closep();grad(0xffeedc,0xf1b683,335,69);finish(3);
 R(192,399,581,24,7,0xffe4be,2.8);R(240,342,484,52,24,wh,2);
 glow(471,382,226,22,ink,.48);
 tr(509,339,.081);grad(0x65b5ff,0x064ece,-57,114);R(-91,-55,236,105,52,none,3.3);
 for(int i=0;i<3;i++)curve(18+i*32,-53,56+i*32,-29,63+i*32,34,37+i*32,48,2.1,0x174bb1);pop();
 tr(379,312,.31,.725);e(-3,1,119,118,blue,3.5);child(t,.59,-.47,.35+.53*c,.51,.59);pop();
 limb({466,343},grip+P{-18,28},1,.59,blue,0,0,3,1);
 limb({609,267},grip+P{49+44*(1-u),-5},1,1.04,wine,0,0,3,1);
 fingerHold(grip,1,u,c,t);
 for(int j:{-1,1}){D x=480+j*251;R(x-8,278,16,122,7,0xb0bdca,2);e(x,276,12,12,amber,2);}
 line(229,380,731,380,7,0xa2aabd);line(229,378,731,378,2,wh);
}
void recorder(D t,D u){
 tr(480,274,.009*sin(t*1.4),.925);
 R(-174,-280,348,560,29,0x110d30,5);R(-163,-269,326,538,21,wh,2);
 save();box(-155,-258,310,516,16);cairo_clip(cr);
 tr(-497,-260);room(0);couple(t,u);pop();pop();
 e(-125,-220,9,9,red,2,wh,.69+.3*sin(8*t));textAt("REC",-83,-220,19,wh);
 R(-52,237,104,5,2,wh);R(-46,-260,92,14,7,bl);
 for(int i:{-1,1}){line(255*i,366,181*i,150,60,0xffa2be);flat(i*169,143,-1.5,.97,.27,i<0);}
 pop();
}
void nursery(int n,D t){
 D u=n==1?sm(t,4,8):n==5?1-sm(t,9.8,12):n==4?.6+.3*sin(3*t):.57+.43*sin(t*1.55);
 if(n==3&&t>4.1&&t<9.15){
  room(0);D lift=sm(t,4.1,5.32)-.52*sm(t,7.96,8.94);
  tr(688,201,-.08);
  R(-113,94,216,271,47,0xffadb8,3);tr(0,0,-.03-.12*lift,1.06);child(t,-.8,.56,1,.52,-1.09,true);pop();
  P w={-155+19*lift,162-66*lift};
  for(int j:{-1,1})limb({42.*j-21,127},w+P{j*31.,43},-1,1.19,0xf394b0,.24,-1.47,0,1);
  R(w.x-36,w.y-66,72,128,12,0xf7e4fc,4);e(w.x-17,w.y-47,9,9,ink);e(w.x-17,w.y-47,4,4,0x94cbe4);pop();
  tr(63,300,.08,1.75);tr(0,220,0,1.93);Model::torso(1,0);pop();e(0,0,119,118,hair,3);e(0,-111,46,36,hair,3);pop();
 }else if((n==3&&t<=4.1)||n==2||(n==5&&t>10.2)){room(0);recorder(t,u);}
 else {D zoom=n==4?1.48:n==1&&t<6.11?1.79:1.04;camera(483,zoom>1.5?267.:270.,zoom);room(0);couple(t,u);pop();}
}
