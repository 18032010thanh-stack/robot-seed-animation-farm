struct V3{
 D x,y,z;
 V3 operator+(V3 a)const{return {x+a.x,y+a.y,z+a.z};}
 V3 operator-(V3 a)const{return {x-a.x,y-a.y,z-a.z};}
 V3 operator*(D a)const{return {x*a,y*a,z*a};}
 D dot(V3 a)const{return x*a.x+y*a.y+z*a.z;}
 D len()const{return sqrt(dot(*this));}
 V3 unit()const{return (*this)*(1/len());}
};
int joint_id;
Chain pose(P s,P w,int d,D scale,int guide){
 // Guide is in actor space. Reserve reach in depth, independent of the screen projection.
 D upper=70*scale,fore=65*scale,dist=length(w-s),u=dist/scale;
 D travel=max(0.,u-126.);D pro=travel*travel/(travel+6);
 if(pro>16.001)fprintf(stderr,"reach,%d,%d,%.4f\n",F,joint_id,u);
 if(dist>1e-7)s=s+(w-s)*(pro*scale/dist);
 D depth=scale*(13+54*exp(-pow(u/82.,2)));
 V3 A{s.x,s.y,0},B{w.x,w.y,depth};
 V3 v=B-A;D h=v.len();V3 dir=v.unit();
 if(h>=upper+fore){fprintf(stderr,"excess %d %g\n",F,h/scale);h=upper+fore-.02;}
 D x=(upper*upper+h*h-fore*fore)/(2*h);
 D dy=(w.y-s.y)/scale,dx=(w.x-s.x)*d/scale;
 D outward=guide==1?.98:guide==2?-.65:guide==3?-1.35:guide==4?-.27: .54-.91*sm(dx,26,82);
 V3 pole{d*outward,guide==3?.35:1.,guide==3?-.26:-.82};
 V3 p=pole-dir*pole.dot(dir);V3 axis=p.unit();
 if(guide==5){
  // Offset the bending plane toward the observer at short reach.
  D t=atan2(v.y,v.x);
  V3 normal{-d*sin(t),d*cos(t),0};
  V3 away{cos(t)*dir.z,sin(t)*dir.z,-hypot(dir.x,dir.y)};
  D roll=.57-.26*sm(u,40,123);
  axis=normal*cos(roll)+away*sin(roll);
 }
 V3 E=A+dir*x+axis*sqrt(max(0.,upper*upper-x*x));
 if(getenv("TRACE"))fprintf(stderr,"%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%d,%.6f\n",F,joint_id,s.x,s.y,E.x,E.y,E.z,w.x,w.y,depth,scale,guide,pro);
 joint_id++;
 return {s,{E.x,E.y},w};
}
