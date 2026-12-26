#include "render.h"
#include "tools.h"
#include "chart.h"
#include "close.inc"
#include "wide.inc"
void scene(D t){
 int n=int(round(t*25))/325+1;
 if(n==4)closeAction(t);else wideAction(t);
}
#include "main.h"
