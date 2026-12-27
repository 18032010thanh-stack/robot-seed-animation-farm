#include "library.h"
#include "close.h"
#include "plan.h"
#include "team.h"
#include "story.h"
#include "screen.h"
bool insertShot(int f){
 for(auto r:vector<pair<int,int>>{{0,42},{250,310},{475,515},{600,646},{950,1005},{1200,1230},{1290,1365},{1450,1492}})if(f>=r.first&&f<r.second)return true;
 return false;
}
void scene(D a){
 T=a;F=round(a*25);joint_id=0;
 if(insertShot(F)){
 char bg=F<42||F>900?'p':F<400?'k':'y';
 draw(load((string("cache/")+bg+".png").c_str()),-3,-3,966,546);
 Close::picture(F,atoi(getenv("SIZE")?getenv("SIZE"):"384"));if(F>=950&&F<1005)screen(T);return;} if(F<515)morning(F);else if(F<875)practice2(F);else if(F<1200)wheel(F);else climax(F);
}
#include "main.h"
