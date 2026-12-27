#include "library.h"
#include "close.h"
#include "plan.h"
#include "team.h"
void scene(D a){
 F=round(25*a);joint_id=0;int j=F/500;D t=(F%500)*.04;
 string k(1,venues[j]);
 if(t>=cuts[j][0]&&t<cuts[j][1]){
 draw(load(("cache/"+k+".png").c_str()),-3,-3,966,546);
 Close::picture(F,atoi(getenv("SIZE")?getenv("SIZE"):"448"));if(j==0)liveview(F,t);return;} wide(j,t,k);
}
#include "main.h"
