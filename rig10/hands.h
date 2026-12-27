const C crease=0x9589bd,lightSkin=0xfffeff,edgeSkin=0xb3a5e0;
void finish(D w=1.6){paintPath(none,w,0x180747);}
void lilac(D y,D h){
 auto p=cairo_pattern_create_linear(0,y,0,y+h);stop(p,0,0xfaf7ff);stop(p,.27,wh);stop(p,.61,0xf1edff);stop(p,.88,0xd6cdf1);stop(p,1,0xb8acdc);set(p);}
void skinBall(D x,D y,D size){auto p=cairo_pattern_create_radial(x-size*.16,y-size*.54,1,x,y-size*.3,size*1.38);stop(p,0,0xffffff);stop(p,.47,0xf7f4ff);stop(p,.78,0xe5dffa);stop(p,1,0xbdb2e2);set(p);}
void clockface(D x,D y,D sz,D second){
 tr(x,y,0,sz);
 R(-28,-4,5,10,1,0x786794,1.3);
 e(0,0,26,26,0x201353,1.25);e(0,0,22.5,22.5,0xfff2d9,1.2);
 for(int i=0;i<60;i++){tr(0,0,i*PI/30);line(0,-21,0,i%5?-19.9:-17,i%5?.38:1.15);pop();}
 line(0,0,-11,7,1.15);line(0,0,11,12,1.15);line(0,0,sin(second)*19,cos(second)*19,.91,0xe74328);e(0,0,2.05,2.05,0x260c58);e(0,0,1,1,amber);
 pop();}
