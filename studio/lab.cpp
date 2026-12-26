#include "render.h"
void scene(D t){
 int f=round(t*25);
 draw(load("bg/b.png"),-2,-2,964,544);
 Model::picture(f,atoi(getenv("SIZE")?getenv("SIZE"):"1440"));
}
#include "main.h"
