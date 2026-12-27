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
struct Form {int m,g,n,k;vector<V> vs;};
vector<Form> geometry;
map<int,S> atlas;
S project(int id,int turn){
 if(geometry.empty()){
  FILE*f=fopen("form.bin","rb");if(!f)abort();int m,g,n,k;
  while(fread(&m,4,1,f)){if(!fread(&g,4,1,f)||!fread(&n,4,1,f)||!fread(&k,4,1,f))abort();
   Form o{m,g,n,k,vector<V>(n*k)};if(fread(o.vs.data(),sizeof(V),n*k,f)!=n*k)abort();geometry.push_back(o);
  }fclose(f);
 }
 int idx=id*256+turn;
 if(atlas.count(idx))return atlas[idx];
 W=H=id==3?768:512;float scale=id==3?3.24:2.64;K=scale;
 px.assign(W*W,P{});
 float co=cos(turn*.0174533),si=sin(turn*.0174533);
 for(const Form &o:geometry){
  if(o.g/10!=(id==4?1:id))continue;
  auto vs=o.vs;
  for(auto&v:vs){
   auto p=v;
   v.x=(p.x*co+p.z*si)*K+W/2;v.y=(p.y+(id==3?0:55))*K+H/2;v.z=p.z*co-p.x*si;
   v.a=p.a*co+p.c*si;v.c=p.c*co-p.a*si;
  }
  int k=o.k;
  for(int i=1;i<o.n;i++)for(int j=0;j<k;j++){int a=i*k+j,b=i*k+(j+1)%k;
   raster(vs[a-k],vs[a],vs[b],o.m,o.g,i-1,j,false);raster(vs[a-k],vs[b],vs[b-k],o.m,o.g,i-1,j,true);}
 }
 S im=cairo_image_surface_create(0,W,H);auto data=(unsigned*)cairo_image_surface_get_data(im);
 const C tones[][3]={{0xa39ad6,0xf5eef9,0xfffbf1},{0x111e79,0x0b67dc,0x59bdff},{0x142376,0x0e4cb3,0x228dfe},{0x192e8e,0x1767ea,0x62c9ff},{0x501739,0x9a3757,0xc65c69},{0x932c50,0xe16865,0xf7aa80},{0x98351c,0xef8821,0xffcc4d}};
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int ii=y*W+x;auto &q=px[ii];if(q.g<0)continue;
  float nx=q.a,ny=q.b,nz=q.c;if(nz<0){nx=-nx;ny=-ny;nz=-nz;}
  float light= -.44*nx-.66*ny+.60*nz;
  float L=sat(.38+.55*light);
  if(id==3)L=sat(.51+.56*light-.24*sm(ny,.29,.83));
  else L*=.71+.29*sm(y,57,202);
  auto color=tones[id==4?6:q.m];C c=L>.49?lerpC(color[1],color[2],(L-.49)/.51):lerpC(color[0],color[1],L/.49);
  if(id==2&&q.g==20){float a=(q.r>32?q.r-64:q.r);
   if(abs(a)<5.5){c=lerpC(0xcd8455,0xffe5ae,.2+.8*L);if(abs(a)>5.16)c=0x4c123f;}
  }
  if(id==3&&nx>.64&&ny<.6)c=lerpC(c,0xffd796,.40*sm(nx,.64,.97));
  if(nz<.36)c=lerpC(c,id==3?0xffe5db:0xffd990,.43*sm(nz,.36,.0));
  bool edge=false;int delta=id==3?11:7;
  for(int sign:{1,-1})for(int off:{delta,delta*W}){
    int a=ii+off*sign;if(a<0||a>=W*H||px[a].g!=q.g&&px[a].z<q.z)edge=true;
  }
  if(edge)c=0x211642;
  data[ii]=0xff000000|c;
 }
 cairo_surface_mark_dirty(im);return atlas[idx]=im;
}
void face(D w,D h){
 D r=768./(2*3.24);
 draw(project(3,0),-r*w/110,-r*h/109,2*r*w/110,2*r*h/109);
}
void torso(bool g,D yaw,bool gold=false){
 D r=512./(2*2.64);draw(project(gold?4:g?2:1,int(round(yaw))),-r,-55-r,2*r,2*r);
}
}

