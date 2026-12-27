// Rigid planar chain. Same construction space as the character, before the shot camera.
struct Pt {D x,y;};
Pt operator+(Pt a,Pt b){return {a.x+b.x,a.y+b.y};}
Pt operator-(Pt a,Pt b){return {a.x-b.x,a.y-b.y};}
Pt operator*(Pt a,D b){return {a.x*b,a.y*b};}
D length(Pt a){return hypot(a.x,a.y);}
Pt rot2(Pt a,D r){return {a.x*cos(r)-a.y*sin(r),a.x*sin(r)+a.y*cos(r)};}
struct Chain {Pt s,e,w;};
Chain solve(D t,const char* label,Pt s,Pt w,D upper,D fore,int side){
 Pt v=w-s;D d=length(v);
 if(d>upper+fore-.001||d<fabs(upper-fore)+.001){
 fprintf(stderr,"Target out of range %s %.3f, distance %.3f vs %.3f\n",label,t,d,upper+fore);
 exit(3);
 }
 D u=(upper*upper+d*d-fore*fore)/(2*d);
 Pt n=v*(1/d),perp={-n.y,n.x};
 Pt e=s+n*u+perp*(side*sqrt(max(0.,upper*upper-u*u)));
 if(getenv("JOINTS"))fprintf(stderr,"%d,%s,%.7f,%.7f,%.7f,%.7f,%.7f,%.7f,%.7f,%.7f\n",int(round(t*25)),label,s.x,s.y,e.x,e.y,w.x,w.y,length(e-s),length(w-e));
 return {s,e,w};
}
void arm(Chain a,C color,D width){
 Pt s=a.s,e=a.e,w=a.w;
 sleeve(s.x,s.y,e.x,e.y,w.x,w.y,color,width);
 // A shallow fold at the inside of the cloth, oriented by the angle bisector.
 Pt u=(s-e)*(1/length(s-e)),v=(w-e)*(1/length(w-e)),b=u+v;
 D size=length(b);
 if(size>.22){
 tr(e.x,e.y,atan2(b.y,b.x),width/22);
 curve(9,2,16,-2,19,-2,24,0,2.2,ink,min(.50,size*.32));
 curve(10,5,15,2,17,1,20,2,1.7,wh,.18);pop();
 }
}
