void screen(D t){
 char name[70];sprintf(name,"cache/%03d.screen",F);auto file=fopen(name,"r");if(!file)abort();
 double x,y,x1,y1,x2,y2;int m=fscanf(file,"%lf %lf %lf %lf %lf %lf",&x,&y,&x1,&y1,&x2,&y2);fclose(file);if(m!=6)abort();
 GlassMatrix mat{(x1-x)/270,(y1-y)/270,(x2-x)/520,(y2-y)/520,x,y};
 save();cairo_transform(cr,&mat);M(0,0);L(270,0);L(270,520);L(0,520);closep();cairo_clip(cr);
 draw(load("bg/p.png"),-324,0,938,528);
 Body g=stand(151,396,.75,-1,1,.92,.15,.55,.03);
 hold(g,1,-1,-15,128);hold(g,1,1,43,24+42*sin(9*t),.83,-1.23);
 cart(34,473,0,0,true);
 for(int i:{-1,1})for(int v:{-1,1}){D u=135+i*113,w=249+v*139;line(u,w,u-28*i,w,4,wh);line(u,w,u,w-29*v,4,wh);}
 R(10,15,91,34,10,ink,0,ink,.7);e(29,32,8,8,red);textAt("REC",65,40,20,wh);
 e(135,460,34,34,wh,3);R(117,442,36,36,7,red);pop();
}
