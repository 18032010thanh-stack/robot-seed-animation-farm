import bpy, math, random, os
from mathutils import Vector
from pathlib import Path
OUT=Path("out/branding");OUT.mkdir(parents=True,exist_ok=True)
def mat(name,c):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new("ShaderNodeEmission");e.inputs[0].default_value=(*c,1);o=n.new("ShaderNodeOutputMaterial");m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
def reset(w,h):
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene;s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=8;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG";s.view_settings.view_transform="Standard";s.world.color=(0,0,0)
 bpy.ops.object.camera_add(location=(0,0,30));c=bpy.context.object;c.rotation_euler=(0,0,0);c.data.type="ORTHO";c.data.ortho_scale=w/100;s.camera=c
def poly(name,pts,z,m):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,y,z) for x,y in pts],[],[list(range(len(pts)))]);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
def rect(x,y,w,h,z,m):
 return poly("panel",[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],z,m)
def line(a,b,w,z,m):
 x,y=a;u,v=b;d=math.hypot(u-x,v-y);p=(-(v-y)*w/(2*d),(u-x)*w/(2*d));return poly("stroke",[(x+p[0],y+p[1]),(u+p[0],v+p[1]),(u-p[0],v-p[1]),(x-p[0],y-p[1])],z,m)
def mark(x,y,k,z,white,red):
 pts=[(-2.5,1.6),(-1.45,-1.7),(0,.65),(1.45,-1.7),(2.5,1.6)]
 for a,b in zip(pts,pts[1:]):line((x+a[0]*k,y+a[1]*k),(x+b[0]*k,y+b[1]*k),.57*k,z,white)
 poly("forge spark",[(x+a*k,y+b*k) for a,b in [(.3,1.6),(-.65,.05),(.05,.05),(-.4,-1.4),(1.1,.55),(.35,.55)]],z+.1,red)
def text(body,x,y,width,z,m,font):
 c=bpy.data.curves.new(body,"FONT");c.body=body;c.align_x="CENTER";c.align_y="CENTER";c.font=font;o=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(o);o.location=(x,y,z);c.materials.append(m);bpy.context.view_layer.update();o.scale=(width/o.dimensions.x,)*3
def save(name):
 s=bpy.context.scene;s.render.filepath=str(OUT/(name+".png"));bpy.ops.wm.save_as_mainfile(filepath=str((OUT/(name+".blend")).resolve()));bpy.ops.render.render(write_still=True)
reset(800,800)
bg=mat("charcoal",(.006,.008,.012));white=mat("ivory",(.88,.9,.92));red=mat("ember",(.65,.025,.045))
rect(0,0,8,8,0,bg);mark(0,.1,1,2,white,red);save("WILLFORGE_LOGO")
reset(2560,1440)
bg=mat("night",(.009,.014,.025));white=mat("ivory",(.88,.9,.92));red=mat("ember",(.65,.025,.045));gold=mat("warm windows",(.44,.23,.07));muted=mat("muted type",(.32,.38,.45))
rect(0,0,26,15,0,bg)
rng=random.Random(365)
for layer in range(3):
 m=mat("skyline "+str(layer),(.016-layer*.003,.024-layer*.004,.038-layer*.006))
 x=-13
 while x<13:
  w=rng.uniform(.65,1.7);h=rng.uniform(1.4,4.9)+layer*.2;y=-7.2+h/2
  rect(x+w/2,y,w-.04,h,.2+layer*.3,m)
  for ix in range(int(w/.24)):
   for iy in range(int(h/.36)):
    if rng.random()<.22:rect(x+.13+ix*.24,-7.05+iy*.36,.075,.13,.25+layer*.3,gold)
  x+=w
# Keep all key text within central 1546 x 423 safe region.
font=bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
mark(0,1.18,.28,3,white,red)
text("WILLFORGE",0,.12,10.8,3,white,font)
rect(0,-.72,1.0,.045,3,red)
text("FORGE YOUR WILL. BREAK YOUR LIMITS.",0,-1.22,10.5,3,muted,font)
save("WILLFORGE_BANNER")
