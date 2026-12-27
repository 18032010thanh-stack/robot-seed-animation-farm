#include "props.h"
extern "C" void cairo_surface_mark_dirty(S);
namespace Model{
struct V{float x,y,z,a,b,c;};
struct P{float z=-1500,a=0,b=0,c=0;int m=-1,g=-1;float y=0,r=0;};
int W,H;float K;vector<P> px;
void raster(V A,V B,V C,int m,int g,int row,int col,bool f){
 float x=B.x-A.x,y=B.y-A.y,X=C.x-A.x,Y=C.y-A.y,d=x*Y-X*y;if(fabs(d)<.000001)return;
 int x0=max(0,(int)min({A.x,B.x,C.x})),x1=min(W-1,(int)max({A.x,B.x,C.x}));
 int y0=max(0,(int)min({A.y,B.y,C.y})),y1=min(H-1,(int)max({A.y,B.y,C.y}));
 x/=d;y/=d;X/=d;Y/=d;
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
 float u=(i+.5-A.x)*Y-(j+.5-A.y)*X,v=(j+.5-A.y)*x-(i+.5-A.x)*y,w=1-u-v;
 if(min({u,v,w})<-.00002)continue;P&q=px[j*W+i];float z=A.z*w+B.z*u+C.z*v;
 float blend=(q.g==g&&g%10==0&&(m>=16)&&(q.m>=16)&&q.m!=m)?sat(1.-fabs(q.z-z)/18)*.5:0;P old=q; if(z>q.z)q={z,A.a*w+B.a*u+C.a*v,A.b*w+B.b*u+C.b*v,A.c*w+B.c*u+C.c*v,m,g,row+(f?u:u+v),col+(f?u+v:v)};if(blend>0){q.a+=blend*((z>old.z?old.a:A.a*w+B.a*u+C.a*v)-q.a);q.b+=blend*((z>old.z?old.b:A.b*w+B.b*u+C.b*v)-q.b);q.c+=blend*((z>old.z?old.c:A.c*w+B.c*u+C.c*v)-q.c);}
 }}
C lerpC(C a,C b,float f){float q=1-f;int r=(a>>16)*q+(b>>16)*f,g=((a>>8)&255)*q+((b>>8)&255)*f,l=(a&255)*q+(b&255)*f;return (r<<16)+(g<<8)+l;}
const C palette[][3]={
 {0xb09cd8,0xe0dafa,0xffffff},{0x002599,0x075bf0,0x43a5ff},{0x0730b3,0x0951d6,0x268afc},
 {0x451536,0x822e4b,0xbd5573},{0x3d0a27,0x6a2449,0x9f3961},{0xd5c6e8,0xffeff6,0xfffcff},
 {0x57211a,0x995026,0xde9653},{0xf4ae4c,0xffe2b6,0xfffcea},{0x1c0a47,0x25105a,0x412375},
 {0xbe610a,0xffbb2d,0xffff8e},{0x9b1644,0xed3658,0xff7474},{0x00607f,0x10b4bc,0x87fff2},{0xedeaff,0xfffffb,0xffffff},{0xb74b3d,0xff8b77,0xffb58b},{0xa5421c,0xf78b15,0xffdc51},{0x441641,0x873f27,0xbd7364}};
void picture(int f,int width){
 W=width;H=W*9/16;K=W/960.;px.assign(W*H,P{});char path[128];sprintf(path,"cache/%03d.mesh",f);FILE*file=fopen(path,"rb");if(!file){fprintf(stderr,"missing %s\n",path);exit(4);}
 int v[4];while(fread(v,4,4,file)==4){int n=v[2],m=v[3];vector<V>vs(n*m);if(fread(vs.data(),sizeof(V),n*m,file)!=n*m)abort();
 for(auto&q:vs){q.x=q.x*K;q.y=(540-q.y)*K;}
 for(int i=1;i<n;i++)for(int j=0;j<m;j++){int a=i*m+j,b=i*m+(j+1)%m;
 raster(vs[a-m],vs[a],vs[b],v[0],v[1],i-1,j,false);raster(vs[a-m],vs[b],vs[b-m],v[0],v[1],i-1,j,true);}}
 fclose(file);
 S im=cairo_image_surface_create(0,W,H);auto data=(unsigned*)cairo_image_surface_get_data(im);
 int del=max(1,int(round(K*1.7)));
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
 int idx=j*W+i;auto&q=px[idx];if(q.m<0){data[idx]=0;continue;}
 float n2=max(.000001f,q.a*q.a+q.b*q.b+q.c*q.c);float norm=(q.c<0?-1:1)/sqrt(n2);
 float light=(-.41*q.a+.65*q.b+.63*q.c)*norm;float l=sat(.31+.68*light);if(q.m>=16&&q.g==20&&f>=250)l=sat(l+.17);
 auto p=palette[q.m>=16?0:q.m];C c=l<.51?lerpC(p[0],p[1],l/.51):lerpC(p[1],p[2],min(1.,(l-.51)/.43));
 float oc=0;bool edge=false;float fine=0;
 for(int a:{-1,1})for(int k:{1,W}){
 int m=idx+a*k*del;if(m<0||m>=W*H||(k==1&&abs(m%W-i)>del))continue;auto&t=px[m];
 if(t.g!=q.g||t.z<q.z-23){edge=true;}
 if((t.m==5)!=(q.m==5))fine=1;
 for(int d:{4,10,19}){
 int pos=idx+a*k*int(K*d);if(pos<0||pos>=W*H||(k==1&&abs(pos%W-i)>K*d+1))continue;
 auto&o=px[pos];float h=o.z-q.z;if(h>5&&h<130)oc+=sat((h-5)/14.)*(1-h/140);
 }}
 c=lerpC(c,0x60418a,min(.40f,oc*.054f));
 if(fine)c=lerpC(c,0x937eae,.41);
 float h=q.y,r=q.r;
 auto mark=[&](float d,float w,float power){float b=sat((w+0.023-fabs(d))/.05);c=lerpC(c,0x8165ad,b*power);};
 if(q.m==18){
   float a=(r-8)*.19635;
   if(fabs(a)<.68&&h>2&&h<7){
    float x=sin(a);
    if(h>3.86&&h<5.97)mark(x-.05+.14*(h-4.85)*(h-4.85),.004,.46);
    mark(h-5.45+.21*x-.39*x*x,.018,.64);
    if(fabs(x)<.57){mark(h-2.53-.28*x*x,.034,.66);mark(h-2.93-.35*x*x,.029,.53);}
   }
   if(fabs(r-24)<3.1&&h>4.2&&h<5.84){
    for(int i=-1;i<=1;i++)mark(r-24-i*(1.51+.63*(h-4.2)),.027,.35);
   }
 }
 if(q.m==16||q.m==17){
   float a=(r-8)/4,b=(r-24)/3;
   if(fabs(a)<1.09){for(float k:{9.85f,14.94f})mark(h-k-.31*a*a,.095,.57);
    if(q.m==16)mark(h-6.95-.27*a*a,.039,.4);}
   float t=fabs((h-18.97)/2.99);
   float d=pow(abs(b),2.6)+pow(t,2.8);
   if(d<1.05){c=lerpC(c,0xffedf1,.46);mark(d-1,.097,.79);}
   if(fabs(b)<1.04){mark(h-11.3-.24*b*b,.083,.45);mark(h-15.6-.25*b*b,.08,.47);}
 }
 if(q.m==2&&fabs(h-3.85)<.043)c=lerpC(c,0xd9f6ff,.7);
 if(edge&&q.g!=81&&q.g!=82)c=0x261354;
 data[idx]=0xff000000|c;
 }
 cairo_surface_mark_dirty(im);draw(im,0,0,960,540);cairo_surface_destroy(im);
}
}
