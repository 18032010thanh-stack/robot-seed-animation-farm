void portrait(D t,int i,D x,D y,D z,bool held=false){
 tr(x,y,.06*sin(2*t+i),z);
 C c= i==3?red:i==1?wine:i==2?0x209575:blue;
 R(-68,39,136,126,32,c,4);R(-55,106,110,17,4,wh,2);
 tr(0,0,0,.72);
 if(i==1)gran(t,.1,.2,1,.5);
 else child(t,.34*sin(t),.32,1,.5,0,i==2);
 pop();
 if(i==3){R(-79,-54,158,35,12,red,3);R(-15,-52,30,29,2,wh,2);line(-8,-37,8,-37,6,red);line(0,-45,0,-29,6,red);}
 if(held)R(-73,67,146,36,5,0xffde7b,3);
 pop();
}
void photo(D t){
 R(-2,-2,970,550,0,0x713c2b);
 for(int i=0;i<12;i++)R(0,i*48,960,47,3,0xb8774c,1,coffee);
 tr(480,270,-.04);
 R(-422,-219,844,444,9,0xffebc8,4);box(-400,-199,800,383,1);cairo_clip(cr);
 grad(0x81cad8,0xfff5c5,-205,380);R(-400,-199,800,390,0);
 for(int j=0;j<8;j++){D x=-408+j*118;M(x-130,90);L(x,-150+40*sin(j));L(x+120,90);paintPath(j%2?0x6694a2:0x7ab5b9);}
 for(int j=0;j<5;j++)portrait(.5,j==2?3:j%3,-312+156*j,-20,.92,true);
 R(-400,-199,800,389,0,0xad6631,0,ink,.18);pop();
}
