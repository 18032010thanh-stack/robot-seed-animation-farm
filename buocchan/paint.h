#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cstring>
#include <string>
#include <map>
#include <vector>
using namespace std;
using S=void*; using C=unsigned;using D=double;
extern "C" {
S cairo_image_surface_create(int,int,int);S cairo_image_surface_create_from_png(const char*);S cairo_create(S);void cairo_destroy(S);void cairo_surface_destroy(S);void cairo_surface_flush(S);unsigned char*cairo_image_surface_get_data(S);int cairo_image_surface_get_width(S);int cairo_image_surface_get_height(S);int cairo_surface_write_to_png(S,const char*);
void cairo_save(S);void cairo_restore(S);void cairo_translate(S,D,D);void cairo_rotate(S,D);void cairo_scale(S,D,D);void cairo_set_line_join(S,int);void cairo_set_line_cap(S,int);void cairo_set_line_width(S,D);void cairo_move_to(S,D,D);void cairo_line_to(S,D,D);void cairo_curve_to(S,D,D,D,D,D,D);void cairo_new_path(S);void cairo_close_path(S);void cairo_arc(S,D,D,D,D,D);void cairo_fill(S);void cairo_stroke(S);void cairo_fill_preserve(S);void cairo_paint(S);void cairo_paint_with_alpha(S,D);void cairo_set_source_rgba(S,D,D,D,D);void cairo_set_source_surface(S,S,D,D);void cairo_mask_surface(S,S,D,D);void cairo_clip(S);
S cairo_pattern_create_linear(D,D,D,D);S cairo_pattern_create_radial(D,D,D,D,D,D);void cairo_pattern_add_color_stop_rgba(S,D,D,D,D,D);void cairo_set_source(S,S);void cairo_pattern_destroy(S);
}
S cr; const D PI=M_PI;const C ink=0x250b65,wh=0xfffaff,bl=0x14044a,none=0x1000000;
D sat(D a){return min(1.,max(0.,a));}D sm(D t,D a,D b){D u=sat((t-a)/(b-a));return u*u*(3-2*u);}
D mix(D x,D y,D u){return x+(y-x)*u;}
void src(C c,D a=1){cairo_set_source_rgba(cr,(c>>16)/255.,((c>>8)&255)/255.,(c&255)/255.,sat(a));}
void stop(S p,D t,C c,D a=1){cairo_pattern_add_color_stop_rgba(p,t,(c>>16)/255.,((c>>8)&255)/255.,(c&255)/255.,sat(a));}
void set(S p){cairo_set_source(cr,p);cairo_pattern_destroy(p);}
void grad(C c,C d,D y,D h,D x=0,D w=0){auto p=cairo_pattern_create_linear(x,y,x+w,y+h);stop(p,0,c);stop(p,1,d);set(p);}
void save(){cairo_save(cr);}void pop(){cairo_restore(cr);}void tr(D x,D y,D a=0,D sc=1,D sy=0){save();cairo_translate(cr,x,y);cairo_rotate(cr,a);cairo_scale(cr,sc,sy==0?sc:sy);}
void L(D x,D y){cairo_line_to(cr,x,y);}void M(D x,D y){cairo_move_to(cr,x,y);}void B(D a,D b,D c,D d,D e,D f){cairo_curve_to(cr,a,b,c,d,e,f);}void closep(){cairo_close_path(cr);}
void stroke(D w=4,C c=ink,D a=1){src(c,a);cairo_set_line_width(cr,w);cairo_stroke(cr);}
void paintPath(C c=none,D w=0,C k=ink,D a=1){if(c!=none)src(c,a);if(w){cairo_fill_preserve(cr);stroke(w,k);}else cairo_fill(cr);}
void ep(D x,D y,D a,D b){tr(x,y,0,a,b);cairo_arc(cr,0,0,1,0,2*PI);pop();closep();}
void e(D x,D y,D a,D b,C c=none,D w=0,C k=ink,D alpha=1){ep(x,y,a,b);paintPath(c,w,k,alpha);}
void box(D x,D y,D w,D h,D r){r=min(r,.5*min(w,h));cairo_arc(cr,x+w-r,y+r,r,-PI/2,0);cairo_arc(cr,x+w-r,y+h-r,r,0,PI/2);cairo_arc(cr,x+r,y+h-r,r,PI/2,PI);cairo_arc(cr,x+r,y+r,r,PI,PI*1.5);closep();}
void R(D x,D y,D w,D h,D r,C c=none,D l=0,C k=ink,D a=1){box(x,y,w,h,r);paintPath(c,l,k,a);}
void glow(D x,D y,D w,D h,C c,D a){tr(x,y,0,w,h);auto p=cairo_pattern_create_radial(0,0,0,0,0,1);stop(p,0,c,a);stop(p,.54,c,a*.37);stop(p,1,c,0);set(p);e(0,0,1,1);pop();}
void line(D x,D y,D u,D v,D w,C c=ink,D a=1){M(x,y);L(u,v);stroke(w,c,a);}
void curve(D a,D b,D c,D d,D f,D g,D h,D i,D w,C col=ink,D alpha=1){M(a,b);B(c,d,f,g,h,i);stroke(w,col,alpha);}
void oval(D x,D y,D a,D b,D t,C c,D w=0,C k=ink){tr(x,y,t);e(0,0,a,b,c,w,k);pop();}
map<string,S>cache;
S load(const char *s){if(!cache.count(s)){auto a=cairo_image_surface_create_from_png(s);if(!cairo_image_surface_get_width(a)){fprintf(stderr,"missing %s\n",s);exit(1);}cache[s]=a;}return cache[s];}
void draw(S img,D x,D y,D w,D h,D alpha=1,bool mask=false){tr(x,y,0,w/cairo_image_surface_get_width(img),h/cairo_image_surface_get_height(img));if(mask)cairo_mask_surface(cr,img,0,0);else{cairo_set_source_surface(cr,img,0,0);cairo_paint_with_alpha(cr,alpha);}pop();}
void init(S surf,D ratio=2){cr=cairo_create(surf);cairo_set_line_join(cr,1);cairo_set_line_cap(cr,1);cairo_scale(cr,ratio,ratio);}
