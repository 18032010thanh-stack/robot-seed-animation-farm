void phone(D t){
 if(t<3.5){
  room(1);R(-4,-4,968,548,0,ink,0,ink,.48);
  D u=bell(t,.46,1.54,1.9,3.21);
  P a={474+7*sin(t*2),276-14*u};
  mobile(a,.03*sin(t*2),1.37,t);
  for(int j:{-1}){
   P w=a+P{j*151.,139};
   line(w.x+j*58,562,w.x,w.y,77,ink);line(w.x+j*58,562,w.x,w.y,69,blue);flat(w.x,w.y,-1.2,1.34,.42,j<0);
  }
  P tap={693-143*u,478-122*u};line(770,594,tap.x,tap.y,77,ink);line(770,594,tap.x,tap.y,69,blue);point(tap.x,tap.y,-.24,1.42);
  if(u>.89)e(532,264,26+7*sin(8*t),29,0xf57647,1,red,.33);
 }else{
  D approach=sm(t,4,6.37),move=sm(t,7.52,9.4),lift=sm(t,9.7,12.44);
  P a={381+87*approach+56*move,287-54*approach+23*move-50*lift};
  camera(t<6.5?480:t<10?477:563,t<6.5?270:t<10?213:195,t<6.5?1:t<10?1.27:1.44);
  room(1);ground({322,470});ground({638+28*lift,470});
  for(int j:{-1,1}){
   if(t>=10&&j<0)continue;
   int d=-j;D q=j<0?1-move:sm(t,5.71,7.44);
   Body b={{480+158*j*1.+(j==1?28*lift:0),306},d*(.07+.09*q),d,1,j==1};
   b.legs({b.hip.x+j*42,450},{b.hip.x-j*48,450});b.drawBody(t,.56*sin(3*t),.9,.6-lift*.53,.08*sin(3*t));
   b.reach(-1,b.shoulder(-1)+P{39.*j,116},.33,1.5);
   limb(b.shoulder(1),tween(b.shoulder(1)+P{d*53.,83},a+P{j*23.,21},q),d,1,j==1?wine:blue,.83,d==1?-.3:-2.7,0,5);
  }
  D rot=-.21+.38*move;mobile(a,rot,.298,t);
  tr(a.x,a.y,rot);
  for(int j:{-1,1}){
   D hold=j<0?1-sm(t,7.54,7.93):sm(t,7.01,7.41);
   if(hold>.04){tr(j*29.,20,-.38*j,hold*j,hold);R(-16,-7,32,14,7,wh,2.2);pop();}
  }pop();
  if(t>=10){
    tr(302,193,.032*sin(t*2),1.57);
    tr(0,191,0,1.35);Model::torso(false,0);pop();
    grad(0x3683f5,0x0a54be,44,115);
    R(-73,31,148,114,55,none,3);
    Model::face(110,109);
    curve(-79,94,-32,119,38,122,79,93,14,ink);
    curve(-79,94,-32,119,38,122,79,93,9,blue);
    pop();
  }
 }
}
