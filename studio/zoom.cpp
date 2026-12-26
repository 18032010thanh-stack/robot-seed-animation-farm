#include "render.h"
#include "tools.h"
#include "chart.h"
void scene(D a){
 int f=round(a*25),n=f/325+1;D t=f%325*.04;
 draw(load((n==9||n==11||n==12||n==17||n==21||n==22||n==24)?"bg/soft.png":"bg/b.png"),-2,-2,964,544);
 if(n==23)photo(t);
 if(n==11){
 R(-5,433,970,109,1,0xfff9ea);for(int j=0;j<2;j++)for(int i=-1;i<13;i++)if((i+j)%2==0)R(80*i,433+j*56,80,56,0,0xea695c);
 glow(398,448,347,29,0x582247,.55*sm(t,1,6));
 }
 Model::picture(f,atoi(getenv("SIZE")?getenv("SIZE"):"960"));
}
#include "main.h"
