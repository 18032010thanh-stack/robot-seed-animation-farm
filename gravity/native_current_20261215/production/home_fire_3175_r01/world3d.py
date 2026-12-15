"""Native cross-gable house and visible room for F3175..3283.

Real world-space roof/floor/walls are observed by a moving Blender camera.
No raster input is loaded. Gold structure and roof transparency are materials.
"""
import math,random
import bpy
from mathutils import Matrix,Vector

def ease(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)

def linear(c):
    c=c.lstrip('#');v=[int(c[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)

def material(color,alpha=1,boost=1):
    name=f'HOME3D_{color}_{alpha:.6f}_{boost:.3f}'
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=linear(color);em.inputs['Strength'].default_value=boost
    if alpha<.999:
        tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=alpha;l.new(tr.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
    else:l.new(em.outputs[0],out.inputs[0])
    return m

class Mesh:
    def __init__(self,name):self.name=name;self.v=[];self.f=[];self.mi=[];self.m=[];self.lookup={}
    def poly(self,pts,color,alpha=1,boost=1):
        if alpha<=.0001:return
        k=(color,round(alpha,6),boost)
        if k not in self.lookup:self.lookup[k]=len(self.m);self.m.append(material(*k))
        off=len(self.v);self.v.extend(pts);self.f.append(tuple(range(off,off+len(pts))));self.mi.append(self.lookup[k])
    def line(self,pts,color,width=.02,alpha=1,boost=1,normal=(0,0,1)):
        for a,b in zip(pts,pts[1:]):
            a=Vector(a);b=Vector(b);d=b-a
            if d.length<1e-7:continue
            side=d.cross(Vector(normal))
            if side.length<1e-7:side=d.cross(Vector((0,1,0)))
            side.normalize();side*=width*.5
            self.poly([tuple(a-side),tuple(a+side),tuple(b+side),tuple(b-side)],color,alpha,boost)
    def box(self,lo,hi,color,edge=True,alpha=1):
        x,y,z=lo;X,Y,Z=hi;v=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
        for ids in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:self.poly([v[i] for i in ids],color,alpha)
        if edge:
            for a,b in [(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]:self.line([v[a],v[b]],'43394D',.022,alpha)
    def ellipse(self,x,y,rx,ry,z,color,n=72,alpha=1):self.poly([(x+math.cos(i*math.tau/n)*rx,y+math.sin(i*math.tau/n)*ry,z) for i in range(n)],color,alpha)
    def finish(self):
        me=bpy.data.meshes.new(self.name);me.from_pydata(self.v,[],self.f);me.update();ob=bpy.data.objects.new(self.name,me);bpy.context.scene.collection.objects.link(ob)
        for m in self.m:me.materials.append(m)
        for p,i in zip(me.polygons,self.mi):p.material_index=i
        return ob

def point(q,u,v):return tuple((1-v)*((1-u)*q[0][i]+u*q[1][i])+v*((1-u)*q[3][i]+u*q[2][i]) for i in range(3))

def tile_surface(mesh,gold,q,cols,rows,seed,alpha,glow):
    rng=random.Random(seed);palette=['706781','7C748A','666178','81788C','8B7F91','756A83','655F79']
    # Keep the backing below shingle faces. Coplanar emission polygons cause
    # visible Z-fighting even when they are batched into one native mesh.
    mesh.poly([(x,y,z-.008) for x,y,z in q],'4A425D',alpha)
    for y in range(rows):
        for x in range(cols+1):
            u0=(x-(y%2)*.5)/cols;u1=u0+1/cols;u0=max(0,u0+.002);u1=min(1,u1-.002)
            if u1<=u0:continue
            v0=y/rows+.003;v1=(y+1)/rows-.003
            quad=[point(q,u0,v0),point(q,u1,v0),point(q,u1,v1),point(q,u0,v1)]
            mesh.poly(quad,rng.choice(palette),alpha)
            if rng.random()<.22:mesh.line([point(q,u0+.002,v0+.003),point(q,min(u0+.015,u1),v0+.003)],'B1A0AA',.007,alpha)
            if glow>0:
                qq=[(a,b,c+.025) for a,b,c in quad];gold.line(qq+[qq[0]],'F6D17A',.019,glow,1.25)
    mesh.line(q+[q[0]],'3D354D',.045,alpha)
    if glow>0:gold.line([(a,b,c+.03) for a,b,c in q+[q[0]]],'FFE2A2',.04,glow,1.5)

def floor_and_room():
    p=Mesh('HOME_WORLD_FLOOR_ROOM');rng=random.Random(3175)
    p.poly([(-4.45,-3,.58),(4.45,-3,.58),(4.45,3.45,.58),(-4.45,3.45,.58)],'543B3B')
    # Long grain boards remain world-fixed as the camera rotates.
    for ix in range(50):
        x=-4.45+ix*8.9/50
        for iy in range(5):
            y=-3+iy*1.29;dy=(ix%3)*.18
            yy=max(-3,y-dy);Y=min(3.45,y+1.29-dy-.012)
            p.poly([(x+.007,yy,.59),(x+.171,yy,.59),(x+.171,Y,.59),(x+.007,Y,.59)],rng.choice(['88665E','926E62','9A7566','7D5D58','A27B68']))
            for k in range(2):p.line([(x+.035+k*.065,yy+.1,.592),(x+.025+k*.065,Y-.08,.592)],'6D4D4B',.006)
    # Furniture visible in the reference roof reveal: bed, chest, book shelf.
    p.box((2.55,1.55,.6),(4.12,3.25,1.08),'6B4B41');p.box((2.6,1.58,1.08),(4.08,3.18,1.24),'454E7C');p.box((2.72,2.65,1.25),(3.96,3.11,1.32),'8A87A6')
    p.box((-1.65,2.15,.6),(-.25,3.18,1.3),'98652C');p.poly([(-1.65,2.15,1.31),(-.25,2.15,1.31),(-.25,3.18,1.31),(-1.65,3.18,1.31)],'79553F')
    for i in range(12):p.line([(-1.61+i*.115,2.18,1.32),(-1.61+i*.115,3.15,1.32)],'9F7853',.015)
    p.box((-1.6,-2.92,.6),(1.2,-2.4,1.1),'8B6248')
    for i in range(12):p.box((-1.5+i*.21,-2.87,1.11),(-1.36+i*.21,-2.44,1.22),['49668B','B78837','A64D4D','7D7684'][i%4],False)
    p.box((-3.0,-3,.6),(-2.82,3.4,3.55),'A28F99')
    # Flat toy rug and small blocks. The child's drawn geometry is separate.
    cx,cy=1.15,.25
    p.poly([(cx-1.9,cy-1.2,.601),(cx+1.9,cy-1.2,.601),(cx+1.9,cy+1.2,.601),(cx-1.9,cy+1.2,.601)],'A97239')
    p.ellipse(cx,cy,1.82,1.13,.606,'CF9A4F');p.ellipse(cx,cy,1.68,1.03,.609,'164D66');p.ellipse(cx,cy,1.40,.81,.612,'C2AAB0')
    for i in range(20):
        a=i*math.tau/20;p.ellipse(cx+math.cos(a)*1.53,cy+math.sin(a)*.92,.055,.055,.615,'E2C3BB',n=18)
    star=[]
    for i in range(16):
        a=i*math.pi/8;r=.77 if i%2==0 else .45;star.append((cx+math.cos(a)*r,cy+math.sin(a)*r,.619))
    p.poly(star,'416078');p.ellipse(cx,cy,.36,.36,.621,'A97832')
    for x,y,c in [(0,.93,'B68A42'),(2.54,.65,'BC8B48'),(2.2,-.5,'8C6D91'),(.35,-.65,'B99756'),(2.65,.3,'4B6183')]:p.box((x,y,.62),(x+.12,y+.12,.74),c)
    return p.finish()

def walls_and_roof(frame):
    wall=Mesh('HOME_WORLD_SIDING');roof=Mesh('HOME_WORLD_ROOF');gold=Mesh('HOME_WORLD_GOLD_STRUCTURE')
    alpha=1-ease((frame-3210)/37);glow=ease((frame-3188)/18)*(1-ease((frame-3237)/10))
    # Three exterior walls and the bedroom window facing the garden.
    wall.box((-4.5,-3,.48),(-4.35,3.5,3.5),'C5B2AA',alpha=1)
    wall.box((-4.5,3.35,.48),(4.5,3.5,3.5),'B7A5A6',alpha=1)
    wall.box((4.35,-3,.48),(4.5,3.5,3.5),'D3BCAE',alpha=1)
    for x0,x1,z0,z1 in [(-4.35,4.35,.48,.95),(-4.35,4.35,2.4,3.5),(-4.35,-3.3,.95,2.4),(-1.9,-.75,.95,2.4),(.5,1.25,.95,2.4),(3.4,4.35,.95,2.4)]:wall.box((x0,-3.08,z0),(x1,-2.94,z1),'CBB4A4',False)
    # Left cross gable extends forward; ridge ties into main roof.
    wall.poly([(-4.5,-4.9,.48),(-1.25,-4.9,.48),(-1.25,-4.9,3.5),(-2.875,-4.9,5.25),(-4.5,-4.9,3.5)],'CEB6A3')
    for z in [i*.16+.56 for i in range(19)]:
        wall.line([(-4.5,-4.918,z),(-1.25,-4.918,z)],'9F8A91',.012,normal=(0,1,0));wall.line([(-1.25,-3.09,z),(4.5,-3.09,z)],'A58D94',.012,normal=(0,1,0))
    wall.box((-1.25,-4.9,.48),(-1.1,-3,3.5),'B69DA2',False)
    # Visible warm window and its timber framing.
    for x0,y,z0,w,h in [(-3.88,-4.93,1.05,1.95,1.55),(1.2,-3.1,1.05,2.15,1.55)]:
        wall.poly([(x0,y,z0),(x0+w,y,z0),(x0+w,y,z0+h),(x0,y,z0+h)],'E9BF8C')
        for a,b in [((x0,y-.015,z0),(x0+w,y-.015,z0)),((x0,y-.015,z0+h),(x0+w,y-.015,z0+h)),((x0,y-.015,z0),(x0,y-.015,z0+h)),((x0+w,y-.015,z0),(x0+w,y-.015,z0+h)),((x0+w*.5,y-.02,z0),(x0+w*.5,y-.02,z0+h)),((x0,y-.02,z0+h*.5),(x0+w,y-.02,z0+h*.5))]:wall.line([a,b],'776479',.06,normal=(0,1,0))
    wall.poly([(4.51,.1,1.05),(4.51,1.8,1.05),(4.51,1.8,2.55),(4.51,.1,2.55)],'F0CB9D')
    # Separate interior face of the same observed bedroom window; the exterior
    # surface is behind the wall when the camera looks down into the room.
    wall.poly([(4.335,.1,1.05),(4.335,1.8,1.05),(4.335,1.8,2.55),(4.335,.1,2.55)],'EFC994')
    for y0,y1,z0,z1 in [(.1,1.8,1.05,1.05),(.1,1.8,2.55,2.55),(.1,.1,1.05,2.55),(1.8,1.8,1.05,2.55)]:
        wall.line([(4.32,y0,z0),(4.32,y1,z1)],'775E6E',.055,normal=(1,0,0))
    wall.box((-.63,-3.13,.52),(.5,-3.04,2.74),'66584E',False)
    # Porch deck, posts, rails and individual stair treads.
    wall.box((-1.2,-4.7,.18),(4.5,-3,.48),'B3917D',False)
    for i in range(31):wall.line([(-1.17+i*.18,-4.65,.49),(-1.17+i*.18,-3.05,.49)],'705667',.018)
    for x in (-1.1,1.,4.4):wall.box((x-.055,-4.6,.48),(x+.055,-4.49,3.05),'D6BCA8')
    for x in [1.1+i*.18 for i in range(18)]+[-1.05+i*.18 for i in range(9)]:wall.box((x,-4.62,.5),(x+.045,-4.57,1.55),'D9C1AC',False)
    for x0,x1 in [(-1.1,.55),(1.05,4.45)]:wall.box((x0,-4.67,1.52),(x1,-4.52,1.61),'E0C7B0',False)
    for i in range(3):wall.box((.45,-5.27+i*.18,.04+i*.13),(1.4,-4.55,.17+i*.13),'B39482',False)
    # Main ridge and intersecting cross-gable are separate native surfaces.
    tile_surface(roof,gold,[(-4.7,.45,5.4),(4.7,.45,5.4),(4.7,-3.2,3.52),(-4.7,-3.2,3.52)],32,17,31,alpha,glow)
    tile_surface(roof,gold,[(-4.7,3.7,3.52),(4.7,3.7,3.52),(4.7,.45,5.4),(-4.7,.45,5.4)],32,15,32,alpha,glow)
    tile_surface(roof,gold,[(-4.7,-5.05,3.5),(-4.7,.45,3.5),(-2.875,.45,5.45),(-2.875,-5.05,5.25)],20,12,33,alpha,glow)
    tile_surface(roof,gold,[(-2.875,-5.05,5.25),(-2.875,.45,5.45),(-1.05,.45,3.5),(-1.05,-5.05,3.5)],20,12,34,alpha,glow)
    tile_surface(roof,gold,[(-1.15,-3.05,3.3),(4.6,-3.05,3.3),(4.6,-4.84,3.05),(-1.15,-4.84,3.05)],22,7,35,1,0)
    roof.box((2.1,1.8,4.7),(2.65,2.3,6.1),'AE775D',alpha=alpha)
    for z in [4.8+i*.13 for i in range(10)]:roof.line([(2.09,1.79,z),(2.66,1.79,z)],'704B4B',.014,alpha,normal=(0,1,0))
    for x,y,z in [(-1.3,.0,5.25),(-3.7,-1.2,4.5)]:roof.box((x-.03,y-.02,z),(x+.03,y+.04,z+.4),'50435A',False,alpha)
    wall.finish();roof.finish();gold.finish()

def garden():
    p=Mesh('HOME_WORLD_GROUND_TREES');rng=random.Random(3176)
    p.poly([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],'87924F')
    for i in range(1700):
        x=rng.uniform(-12,12);y=rng.uniform(-12,10);h=rng.uniform(.04,.15)
        if -4.6<x<4.6 and -5.1<y<3.6:continue
        p.poly([(x-.025,y,.012),(x+.03,y+h,.018),(x+.045,y,.012)],rng.choice(['A1A75E','687E46','B7AF6A','7C8A4C']))
    for i in range(7):
        y=-5.4-i*.6;p.poly([(.25,y,.025),(1.35,y+.04,.025),(1.3,y-.4,.025),(.2,y-.43,.025)],['9D9587','A69E90','A99E8A'][i%3])
    # Flat shaded native tree clusters still have real 3D placement and depth.
    for cx,cy,cz,r,col in [(-6.7,-5,3.8,2.3,'B97993'),(6.2,2.7,4.2,2.4,'74864A'),(-4.8,4.1,4.0,1.9,'7D8D4B')]:
        p.box((cx-.12,cy-.12,.02),(cx+.12,cy+.12,cz),'504452',False)
        for j in range(18):
            a=j*2.4;rad=(j%4)*r*.2;x=cx+math.cos(a)*rad;y=cy+math.sin(a)*rad;z=cz+math.sin(j*1.7)*.35;rr=r*(.38 if j else .72)
            n=11;pts=[(x+math.cos(k*math.tau/n)*rr,y+math.sin(k*math.tau/n)*rr,z+.15*math.sin(k*3.1)) for k in range(n)]
            p.poly(pts,col);p.line(pts+[pts[0]],'48503E',.025)
            for k in range(7):
                px=x+rng.uniform(-rr*.7,rr*.7);py=y+rng.uniform(-rr*.7,rr*.7);p.poly([(px,py,z+.2),(px+.15,py+.06,z+.21),(px+.24,py-.01,z+.2),(px+.06,py-.06,z+.2)],'A5AA60' if col!='B97993' else 'D39AAB')
    p.finish()

def camera(scene,frame):
    t=ease((frame-3198)/53);roll=math.radians(-20+2*t);target=Vector((1.15*t,-.2*t,.65+1.0*(1-t)))
    cam=scene.camera;cam.data.type='ORTHO';cam.data.ortho_scale=22.0*(1-t)+13.0*t
    cam.location=target+Vector((.8*(1-t)-4*t,-5.8,21))
    forward=(target-cam.location).normalized();right=forward.cross(Vector((0,1,0))).normalized();up=right.cross(forward).normalized()
    cam.rotation_euler=Matrix((right,up,-forward)).transposed().to_euler();cam.rotation_euler.rotate_axis('Z',roll)
    cam.data.clip_start=.01;cam.data.clip_end=250;cam.data.dof.use_dof=False
    return cam

def build(scene,frame):
    garden();floor_and_room();walls_and_roof(frame);camera(scene,frame)
    scene.cycles.transparent_max_bounces=32;scene['native_house_world']='Fixed3D cross-gable roof, room, timber boards, visible furniture; real camera push and rotation'
