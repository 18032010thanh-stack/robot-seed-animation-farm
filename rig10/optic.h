// Light is reflected in broken bands, with wave width growing toward camera.
void glitter(D x,D y,D a,C tone,D span=1){
 if(a<.005)return;
 for(int j=0;j<92;j++){
  D d=fmod(j*.61803399+.031*T,1.);
  D ax=x+span*(13+88*d)*sin(j*15.13+1.43*T);
  D ay=y+d*(545-y),w=span*(1+22*d)*(.74+.43*cos(T*3+j));
  line(ax-w,ay,ax+w,ay,.92+2*d,tone,a*(.48+.32*cos(T*4+j*7)));
 }
}
void spark(D x,D y,D a,D z=1){
 if(a<=.002)return;
 glow(x,y,184*z,137*z,0xffc750,.85*a);
 glow(x,y,267*z,8*z,0xffb64d,.54*a);
 glow(x,y,62*z,61*z,0xffeeb5,a);
 star(x,y,48*z*a,a,0xfff3be);e(x,y,z*8,z*8,wh,0,ink,a);
 for(int j=1;j<=4;j++){
  D r=(4+(j%3)*6)*z;
  e(x+(480-x)*.58*j,y+(256-y)*j*.58,r,r,j%2?0xff9557:0x8bffdf,0,ink,.09*a);
 }
}
void marks(D a){
 // Locate the 3D engraving through the visibility buffer, following the real wrist.
 int n=0;D sx=0,sy=0;
 for(int y=1;y<Close::H*2/3;y+=2)for(int x=Close::W/4;x<Close::W*3/4;x+=2)
 if(Close::px[y*Close::W+x].g==75){sx+=x;sy+=y;n++;}
 if(n>1)spark(sx/n/Close::K,sy/n/Close::K,a,.51);
}
void nightHarbour(){
 // Warm pin lights across the far side of the bay.
 glow(612,293,566,135,0xe26483,.23);
 for(int j=0;j<64;j++){
  D x=j*16+6,y=310-(5+pow(.5+.5*sin(j*6.04),2)*22+6*cos(j*421.));
  R(x-9,y,18,312-y,1,0x18274a);
  M(x-11,y);L(x,y-6);L(x+11,y);closep();paintPath(0x251e43);
  if(ch!=0&&(j%4!=0)){
   D b=.52+.15*cos(1.6*T+.47*j);
   C c=j%3?0xffbb64:0x84e6fc;
   R(x-5,y+3,3,4,0,c,0,ink,b);glow(x-4,y+4,16,16,c,b*.5);
   for(int k=0;k<6;k++){
    D xp=x+4*sin(5*T+k+j);line(xp-4,313+k*k,xp+2,313+k*k,1.5,c,b*(.51-.068*k));}
  }
 }
 glitter(802,313,.42,0xffdfaa);
}
void gulls(){
 for(int j=0;j<5;j++){
  D x=1015-376*u-j*77,y=106+27*sin(j*3.8+u*2)+j*8,w=12+2.4*j,h=3+9*sin(T*6+j);
  for(int i:{-1,1})curve(x,y,x+i*w*.27,y-8,x+i*w*.76,y-h-6,x+i*w,y-h,2.4,0x342244,.85);
 }
}
void portal(){
 // The viewer sees what the child sees through the brass telescope.
 R(-6,-6,977,557,0,0x0f112c);
 for(int i=0;i<3;i++)e(480,254,264-i*9,264-i*9,i==0?0x382b50:i==1?0xb37142:0xf6c773,4);
 save();ep(480,254,236,236);cairo_clip(cr);
 D z=2.28+.96*fade(.06,.58);
 tr(480,254,0,z);cairo_translate(cr,-635-16*sin(T),-297+25*(1-v));
 seascape(true,0);pop();
 D a=signal(u);
 spark(480+z*(-26+3.4*sin(2.31*T)),254+z*(-47+4*sin(2.8*T)+25*(1-v)),a,1.06);
 glow(331,134,147,172,0x71f8ff,.17);
 for(int i:{-1,1})for(int j=-3;j<=3;j++){
  D x=480+i*(229-1.1*abs(j));line(x,254+j*12,x-i*(j?9:18),254+j*12,1.6,0xf2e5cd,.7);
 }
 pop();
 for(int i=0;i<16;i++){
  D a=i*PI/8;e(480+252*cos(a),254+252*sin(a),3,3,0xffda7a,1);
 }
}
void quay(){
 camera(516,288,1.12+.13*v);seascape(true,.55);pop();
 for(int i=0;i<3;i++){
  D x=i==2?891:26+i*162,y=i==2?348:330-i*53;
  R(x-25,y,50,546-y,5,0x131b36);e(x,y,25,11,0x423254,2);
  for(int k=0;k<3;k++)line(x-29,y+22+10*k,x+25,y+17+10*k,9,0x543d58);
 }
 curve(-8,357,21,451,131,456,188,305,10,0x181931);
 for(int i=0;i<10;i++){
  D x=29+101*i,y=13+68*sin(PI*x/960);
  line(x-51,13+68*sin(PI*(x-51)/960),x+51,13+68*sin(PI*(x+51)/960),4,0x29213b);
  line(x,y,x,y+17,3,ink);
  glow(x,y+34,69,69,0xff9444,.58);
  R(x-12,y+17,24,34,8,i%2?0xff9154:0xffd491,2);R(x-10,y+14,20,6,2,coffee);
  fish(x,y+34,.42,0xc2384a);
 }
}
