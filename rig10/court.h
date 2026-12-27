// Single ball, distinct gaze and follow-through. The nearest hand remains visible on its surface.
void playerHead(D t,D up,D mood,bool curls){
 Model::face(110,109);
 if(curls){
  M(-111,8);B(-128,-95,-34,-151,66,-88);B(28,-92,-22,25,-111,8);closep();paintPath(0x87492f,3);
  for(int i=0;i<10;i++){D a=i*.628; e(-24+44*cos(a),-102+24*sin(a),20,19,0x663127,2.6);}
  e(-26,-104,37,22,0x663127);
 }
 curve(18,-13,41,-26,67,-25,79,-18,8,plum);
 eyes(t+(curls?.36:.0),54,12,.92,up,.9,.94,0);
 tr(78,51,.04,.73);mouth(mood);pop();
}
void basket(D t){
 D offer=sm(t,1.73,3.12),take=sm(t,3.76,4.68),dip=bell(t,5.9,6.61,7.29,8.45);
 D throwU=sm(t,6.6,7.33),flight=sat((t-7.33)/1.14),u=2*flight;
 D caught=sm(t,8.47,8.87),rest=sm(t,9.6,10.76);
 P a=tween({594,267},{485,245},offer);
 a=tween(a,{370,272},take);
 a=tween(a,{420,294},throwU);
 a.x+=175*flight-20*caught+12*rest;
 a.y+=u<1?128*u*u:128-226*(u-1)+58*(u-1)*(u-1);
 a.y+=21*caught-27*rest;
 camera(t<1.64?504:480,t<1.64?188:260,t<1.64?1.38:t<4.45?1.14:t<9.6?1:1.22);
 court();
 P nearW[2];D fingers[2];
 for(int j:{-1,1}){
  int d=-j,k=j>0;C col=k?blue:0xe98422;
  D lean=k?bell(t,1.65,3.09,3.82,4.85)+.4*bell(t,7.41,8.22,8.59,9.34):bell(t,2.33,3.09,3.89,4.62)+.44*dip;
  D hold=k?1-bell(t,3.45,4.09,7.95,8.47):bell(t,2.47,3.1,7.33,7.8);
  D crouch=k?bell(t,7.38,8.4,8.8,9.42):dip;
  P h={480+j*(163-20*lean),310+23*crouch};Body b={h,d*(.03+lean*.08),d,1,false};
  ground({h.x,470});b.legs({480+j*193.,451},{480+j*116.,449});
  P far=b.at(18,-89),near=b.at(-16,-86);
  P f=tween(far+P{d*86.,70+19*sin(2*t)},a+P{j*29.,-27},hold);
  limb(far,f,d,1,col,.75,d<0?3.11:-.13,0,1);
  tr(h.x,h.y,b.a,d,1);
  Model::torso(0,62,!k);
  R(-28,-142,63,41,18,col,2);
  curve(-37,-119,-22,-95,12,-88,47,-113,16,ink);
  curve(-37,-119,-22,-95,12,-88,47,-113,11,shade(col,wh,.16));
  tr(7,-193,.05*sin(2.1*t+.91*j)+.13*crouch,.82);playerHead(t,.21+.68*dip,k?.43+.21*sin(t*3):-.19+.84*take,!k);pop();pop();
  D cue=k?bell(t,4,4.9,6.7,7.66):bell(t,.35,1.01,2.44,3.04);
  P ready=near+P{d*(54.+24*cue),101-82*cue};
  P w=tween(ready,a+P{j*34.,28},hold);
  limb(near,w,d,1,col,0,0,3,1);
  nearW[k]=w;fingers[k]=hold;
 }
 ball(a,.39*offer+1.35*take+4.69*flight,.88);
 for(int k:{0,1}){
  int d=k?-1:1;P w=nearW[k];D h=fingers[k];
  tr(w.x,w.y,0,d,1);flat(0,0,-.36*h+1.05*(1-h),.79,.8-.37*h);pop();
 }
 pop();
}
