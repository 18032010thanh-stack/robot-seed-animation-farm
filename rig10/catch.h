// Toy and hand have separate transforms. A released toy follows its own trajectory.
void plush(P p,D a,D z,bool brown){
 tr(p.x,p.y,a,z);C fur=brown?0xc78049:0xfffaf2,shade=brown?0xffd299:0xffbdb8;
 for(int i:{-1,1}){
   tr(10*i,-24,i*.18);R(-8,-36,16,42,8,fur,2.4);R(-3.6,-30,7.2,25,3.5,shade);pop();
   oval(18*i,7,7,13,-i*.6,fur,2.3);
 }
 e(0,8,18,23,fur,2.6);e(0,12,11,13,0xffe6cc);
 for(int i:{-1,1}){e(12*i,25,9,8,fur,2.2);e(12*i,25,4,3,shade);}
 R(-15,-6,30,10,5,brown?mint:rose,2);e(0,-20,24,20,fur,2.6);
 for(int i:{-1,1})e(8*i,-23,2.7,3.9,ink);
 e(0,-16,7,5,0xffefda);e(0,-18,3,2,coffee);curve(-4,-14,-2,-12,2,-12,4,-14,1.4);
 pop();
}
void gripToy(P w,int i,D c){
 tr(w.x,w.y,-.17*i,.72*i,.72);
 for(int j=0;j<3;j++)R(-3-3*j,-13+j*9,20+2*j,10,5,wh,2.3);
 oval(-8,-8,7,12,.34,wh,2);pop();
}
void practice(int n,D t){
 bool sit=n==6;
 D drop=sm(t,.72,1.40),release=sm(t,1.35,1.61),look=sm(t,1.87,2.40);
 D reach=bell(t,2.21,3.03,3.64,4.36),grab=sm(t,3.39,3.64);
 D give=bell(t,6.45,7.49,8.24,9.12),out=sm(t,7.81,8.24);
 D wave=bell(t,9.7,10.2,11.83,12.4);
 D walk=sm(t,.45,12.3),phase=PI*6*walk,step=sin(phase);
 P root=sit?P{398,370}:P{231+309*walk,310-13*abs(step)};
 D z=sit?.842:.88;
 D bend=sit?.07*drop+.063*reach+.06*give:.1;
 D pan=sit?(t<4.9?1.23:t<9.5?1:1.56):(t<3.8?1.38:t<8.55?1:1.22);
 camera(sit?(t<4.9?447.:420.):root.x,286,pan);room(0);
 if(sit){
  e(460,408,430,116,0xde7047);e(460,406,420,110,0xffc16b);e(460,406,392,100,0xe98858);e(460,406,380,96,0xff9d64);
  for(int i=0;i<22;i++)e(460+349*cos(i*PI/11),406+85*sin(i*PI/11),9,3.6,0xffdb89);
 }
 D back=sm(t,7.84,8.8);
 P hand={596+66*back,249+27*back};
 if(!sit||t>=4.9&&t<9.5){
   Body g={{744,306},-.08,-1,.94,true};ground({744,464});g.legs({790,446},{712,445});
   g.drawBody(t,.54+.20*sin(t*4),.84,.45,.04*sin(3*t));
   g.reach(-1,g.shoulder(-1)+P{20,111},.51,1.36);
   if(sit){g.reach(1,hand,.85,2.83);if(out>.99){plush(hand+P{-15,-5},.13,1,true);gripToy(hand,-1,1);}}
   else g.reach(1,g.shoulder(1)+P{-63,-53+15*sin(3*t)},.96,-1.86+.24*cos(4*t));
 }
 glow(root.x+14,sit?398.:453.,129,23,ink,.42);
 if(!sit){
  auto foot=[&](D j){D u=walk*3+j*.5,base=floor(u),f=sm(u-base,0,.5);
    return P{231+(base+f-.25-j*.5)*103.,434-37*sin(PI*f)};};
  leg(root+P{-17,0},foot(0),.92,1,0);leg(root+P{17,0},foot(1),.92,1,1);
 }
 tr(root.x,root.y,bend,z);
 tr(0,0,0,1.12);Model::torso(false,33);pop();R(-29,-139,56,38,16,blue,2);
 if(sit){
  for(int i:{1,-1}){
   tr(i*40+27,2,-.12,.98);R(-45,-30,99,66,31,0x536999,3);
   e(46,2,27,34,0xf8f5e8,3);e(51,9,16,17,0xffcb9b);for(int j=-1;j<=1;j++)e(52+10*j,-11+2*j*j,4,5,0xffcb9b);pop();
  }
 }
 D gaze=sit?.20+.62*look-.41*drop+.40*reach:.74;
 tr(6,-191,.14*drop-.2*look+.045*sin(t*2.6),sit?1.065:.965);
 e(-7,2,117,116,0x0a55cd,3.6);
 child(t,gaze,sit?.19+.78*drop-1.35*look+.62*grab:.38,1,sit?.62-.90*drop-.32*reach+1.02*grab:.5,.38+.49*gaze);pop();
 auto world=[&](P a){return root+rot2(a*z,bend);};
 P wa=world({-100+9*sin(t*2.7),-117+9*cos(t*3.1)});
 P wb=world({110+10*sin(3*t),-128+8*sin(t*3.1)});
 if(sit){
   wb=tween(wb,{469,341},drop);
   wb=tween(wb,{510,302},look);
   wb=tween(wb,{537,233},reach);
   wb=tween(wb,{496,272},sm(t,3.65,4.39));
   wb=tween(wb,{549,263},give);
   wb=tween(wb,{529+11*sin(t*7),237+7*cos(7*t)},wave);
 }
 pop();
 if(sit&&release>0){
  D a=sat((t-1.35)/.36);
  P fall={477+19*a,333+44*a*a-6*pulse(t,1.79,.064)};
  glow(492,394,40,9,ink,.42);plush(fall,.12+1.16*a,.9,false);
 }
 for(int i:{1,-1}){
   P w=i<0?wa:wb,s=world({i*59.,sit?-54.:-61.});
   D open=i<0||!sit?0:release-grab+out;
   limb(s,w,i,z*1.12,i<0?blue:0x0752d3,open,i<0?-1.1:-.67,3,1);
   flat(w.x,w.y,i<0?-1.23:-.71,.81,.08+.91*open,i<0);
   if(i<0||!sit||t<1.35){
    plush(w+P{i*12.,-8},.15*i+.08*cos(t*2),.89,false);gripToy(w,i,1);
   }
 }
 if(sit&&t>=2.72&&out<1){
   D v=sat((t-2.72)/.72);
   P end=wb+P{12,-8};P dest={581,244};
   P fly=tween({879,185},end,v);fly.y-=65*4*v*(1-v);
   P obj=tween(fly,dest,out);obj.y-=21*4*out*(1-out);
   plush(obj,1.76*(v-1)+.13,.92+.08*out,true);
   if(v>.97&&out<.55)gripToy(wb,1,1);
   if(out>=.55)gripToy({596,249},-1,1);
 }
 pop();
}
