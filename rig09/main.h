int main(int argc,char**argv){
 int W=atoi(argv[1]),H=W*9/16;
 for(int j=2;j<argc;j++){
 double f=atof(argv[j]);S s=cairo_image_surface_create(0,W,H);init(s,W/960.);scene(f/25.);cairo_surface_flush(s);
 if(getenv("PIPE"))fwrite(cairo_image_surface_get_data(s),1,W*H*4,stdout);else{char name[60];sprintf(name,"test/%03d.png",int(f));cairo_surface_write_to_png(s,name);}
 cairo_destroy(cr);cairo_surface_destroy(s);
 }
return 0;
}
