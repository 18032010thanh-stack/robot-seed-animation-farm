#include "paint.h"
const C red=0xf64743,crim=0xb82252,amber=0xffbc43,mint=0x41c6bc,teal=0x207889,lav=0xeee4ff;
D pulse(D t,D ct,D w){return exp(-pow((t-ct)/w,2));}
void star(D x,D y,D s,D a=1,C c=0xfff9b4){
 tr(x,y,0,s);M(0,-1);B(.12,-.24,.18,-.14,.81,0);B(.24,.11,.13,.19,0,1);B(-.1,.23,-.17,.11,-.8,0);B(-.21,-.13,-.15,-.26,0,-1);paintPath(c,0,ink,a);pop();}
void bg(int id,D x,D zoom,bool soft=false){
 char n[64];sprintf(n,soft?"bg/blur%d.png":"bg/room%d.png",id);
 draw(load(n),480-480*zoom+x,270-270*zoom,960*zoom,540*zoom);
 glow(832,8,554,490,0xffecb4,.26);
}
void air(D t){
 for(int i=0;i<47;i++){D x=fmod(i*253.13+27*sin(i*15.6+.44*t)+100,1010)-22,y=fmod(999+i*17.458-t*(3+i%5),575)-16,w=1+i%3;glow(x,y,w*1.6,w*1.6,0xffffdf,.25+.2*sin(2.5*t+i));}
}
extern "C" {
void cairo_select_font_face(S,const char*,int,int);
void cairo_set_font_size(S,D);
void cairo_text_extents(S,const char*,D*);
void cairo_show_text(S,const char*);
}
void textAt(const char*s,D x,D y,D sz,C col=ink){
 cairo_select_font_face(cr,"DejaVu Sans",0,1);cairo_set_font_size(cr,sz);D ext[6];cairo_text_extents(cr,s,ext);
 M(x-ext[0]-ext[2]*.5,y-ext[1]-ext[3]*.5);src(col);cairo_show_text(cr,s);cairo_new_path(cr);}
void glint(D x,D y,D d,C c=amber){
 if(d<=.02)return;
 for(int j=0;j<8;j++){D a=j*PI/4+.28;line(x+cos(a)*(27+26*d),y+sin(a)*(27+26*d),x+cos(a)*(28+53*d),y+sin(a)*(28+53*d),4,c,1-d*d);}
}
