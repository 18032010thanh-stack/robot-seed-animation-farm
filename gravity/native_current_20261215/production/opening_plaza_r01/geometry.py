"""Editable native plaza, deliberately independent of reference media files."""
import importlib.util, math, random
from pathlib import Path
import bpy
from mathutils import Vector

sp=importlib.util.spec_from_file_location('plaza_ink',Path(__file__).resolve().parents[1]/'opening_impacts_r01'/'build_impacts.py')
lib=importlib.util.module_from_spec(sp);sp.loader.exec_module(lib)
LIGHT_POOLS=[]


class Geometry:
    def __init__(self,name):self.name=name;self.vertices=[];self.faces=[];self.colors=[]
    def face(self,points,color):
        k=len(self.vertices);self.vertices.extend(tuple(p) for p in points);self.faces.append(tuple(range(k,k+len(points))));self.colors.append(lib.rgba(color))
    def beam(self,a,b,r,c,sides=6):
        a,b=Vector(a),Vector(b);axis=b-a
        if axis.length<1e-7:return
        d=axis.normalized();u=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((0,1,0))).normalized();v=d.cross(u)
        pts=[a+r*(u*math.cos(j*math.tau/sides)+v*math.sin(j*math.tau/sides)) for j in range(sides)]
        pts2=[p+axis for p in pts]
        for j in range(sides):self.face([pts[j],pts[(j+1)%sides],pts2[(j+1)%sides],pts2[j]],c)
        self.face(pts,c);self.face(pts2,c)
    def box(self,c,s,col,ink=0):
        x,y,z=c;dx,dy,dz=[v*.5 for v in s];pts=[(x+a*dx,y+b*dy,z+d*dz) for d in (-1,1) for b in (-1,1) for a in (-1,1)]
        base=lib.rgba(col)
        for k,f in enumerate(((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5))):
            self.face([pts[i] for i in f],col);self.colors[-1]=tuple(v*[.62,1.05,.91,.75,.79,.97][k] for v in base[:3])+(1,)
        if ink:
            for a,b in ((0,1),(0,2),(0,4),(1,3),(1,5),(2,3),(2,6),(3,7),(4,5),(4,6),(5,7),(6,7)):self.beam(pts[a],pts[b],ink,'#343749',4)
    def disk(self,c,r,col,n=64,inner=0):
        x,y,z=c
        for j in range(n):
            a=j*math.tau/n;b=(j+1)*math.tau/n
            if inner:self.face([(x+inner*math.cos(a),y+inner*math.sin(a),z),(x+r*math.cos(a),y+r*math.sin(a),z),(x+r*math.cos(b),y+r*math.sin(b),z),(x+inner*math.cos(b),y+inner*math.sin(b),z)],col)
            else:self.face([(x,y,z),(x+r*math.cos(a),y+r*math.sin(a),z),(x+r*math.cos(b),y+r*math.sin(b),z)],col)
    def cylinder(self,c,r,h,col,n=32):
        x,y,z=c;self.disk((x,y,z+h),r,col,n)
        for j in range(n):
            a=j*math.tau/n;b=(j+1)*math.tau/n
            self.face([(x+r*math.cos(a),y+r*math.sin(a),z),(x+r*math.cos(b),y+r*math.sin(b),z),(x+r*math.cos(b),y+r*math.sin(b),z+h),(x+r*math.cos(a),y+r*math.sin(a),z+h)],col)
    def sphere(self,c,r,col,seed=1,facets=8,rings=5):
        rng=random.Random(seed);x,y,z=c;rx,ry,rz=(r,r,r) if isinstance(r,(float,int)) else r
        grid=[]
        for a in range(rings+1):
            ph=-math.pi/2+a*math.pi/rings;row=[]
            for b in range(facets):
                th=(b+.5*(a%2))*math.tau/facets;sc=rng.uniform(.90,1.06)
                row.append((x+rx*math.cos(ph)*math.cos(th)*sc,y+ry*math.cos(ph)*math.sin(th)*sc,z+rz*math.sin(ph)*sc))
            grid.append(row)
        base=lib.rgba(col)
        for a in range(rings):
            for b in range(facets):
                self.face([grid[a][b],grid[a][(b+1)%facets],grid[a+1][(b+1)%facets],grid[a+1][b]],col)
                v=rng.uniform(.78,1.16);self.colors[-1]=tuple(k*v for k in base[:3])+(1,)
    def flush(self,noise=.1):
        mesh=bpy.data.meshes.new(self.name+'_mesh');mesh.from_pydata(self.vertices,[],self.faces);mesh.update()
        colors=mesh.color_attributes.new(name='Native_face_color',type='FLOAT_COLOR',domain='CORNER')
        for f,c in zip(mesh.polygons,self.colors):
            for j in f.loop_indices:colors.data[j].color=c
        mat=bpy.data.materials.new(self.name+'_surface');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
        vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=colors.name;e=nt.nodes.new('ShaderNodeEmission');o=nt.nodes.new('ShaderNodeOutputMaterial')
        if noise:
            tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=18;tex.inputs['Detail'].default_value=3;pos=nt.nodes.new('ShaderNodeNewGeometry');nt.links.new(pos.outputs['Position'],tex.inputs['Vector'])
            ramp=nt.nodes.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=1-noise;ramp.inputs['To Max'].default_value=1+noise;nt.links.new(tex.outputs['Fac'],ramp.inputs['Value'])
            mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;nt.links.new(vc.outputs['Color'],mult.inputs[1]);nt.links.new(ramp.outputs[0],mult.inputs[2]);surface=mult.outputs[0]
        else:surface=vc.outputs['Color']
        if self.name in ('CRATER_BROKEN_SLABS','PRONE_SUPPORT_SLAB_NATIVE'):
            pos=nt.nodes.new('ShaderNodeNewGeometry');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(pos.outputs['Normal'],sep.inputs[0]);ab=nt.nodes.new('ShaderNodeMath');ab.operation='ABSOLUTE';nt.links.new(sep.outputs['Z'],ab.inputs[0]);side=nt.nodes.new('ShaderNodeMath');side.operation='LESS_THAN';side.inputs[1].default_value=.45;nt.links.new(ab.outputs[0],side.inputs[0])
            agg=nt.nodes.new('ShaderNodeTexNoise');agg.inputs['Scale'].default_value=74;agg.inputs['Detail'].default_value=2;nt.links.new(pos.outputs['Position'],agg.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';r.color_ramp.elements[0].position=.31;r.color_ramp.elements[0].color=lib.rgba('#413d42');r.color_ramp.elements[1].position=.71;r.color_ramp.elements[1].color=lib.rgba('#b7a78f')
            for at,col in [(.38,'#695e55'),(.46,'#8f8270'),(.55,'#a69880'),(.62,'#796e62')]:r.color_ramp.elements.new(at).color=lib.rgba(col)
            nt.links.new(agg.outputs['Fac'],r.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(side.outputs[0],mix.inputs[0]);nt.links.new(surface,mix.inputs[1]);nt.links.new(r.outputs[0],mix.inputs[2]);surface=mix.outputs[0]
        if self.name=='PLAZA_PAVING_AND_FURNITURE':
            pos=nt.nodes.new('ShaderNodeNewGeometry')
            for x,y,r,road in LIGHT_POOLS:
                d=nt.nodes.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.inputs[1].default_value=(x,y,.02);nt.links.new(pos.outputs['Position'],d.inputs[0])
                fall=nt.nodes.new('ShaderNodeMapRange');fall.interpolation_type='SMOOTHERSTEP';fall.clamp=True;fall.inputs['From Min'].default_value=0;fall.inputs['From Max'].default_value=r;fall.inputs['To Min'].default_value=.65 if road else .48;fall.inputs['To Max'].default_value=0;nt.links.new(d.outputs['Value'],fall.inputs['Value'])
                add=nt.nodes.new('ShaderNodeMixRGB');add.blend_type='ADD';add.inputs[2].default_value=lib.rgba('#e6a66b' if road else '#d6c49a');nt.links.new(fall.outputs[0],add.inputs[0]);nt.links.new(surface,add.inputs[1]);surface=add.outputs[0]
        nt.links.new(surface,e.inputs[0])
        nt.links.new(e.outputs[0],o.inputs[0]);mesh.materials.append(mat);ob=bpy.data.objects.new(self.name,mesh);bpy.context.scene.collection.objects.link(ob);return ob


def camera_pose(camera,scale=42,target=(0,0,0)):
    camera.data.type='ORTHO';camera.data.ortho_scale=scale;camera.data.clip_end=600
    camera.location=Vector(target)+Vector((14,-25,34));camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()


def ground_at(camera,x,y,z=0):
    """Place independently authored geometry using observed layout landmarks."""
    width=camera.data.ortho_scale;height=width*1080/1920
    q=camera.rotation_euler.to_quaternion();origin=camera.location+q@Vector(((x/1920-.5)*width,(.5-y/1080)*height,0));ray=q@Vector((0,0,-1))
    p=origin-ray*((origin.z-z)/ray.z);return Vector((p.x,p.y,z))


def tree(g,x,y,seed):
    rng=random.Random(seed);g.box((x,y,.07),(1.35,1.35,.14),'#697475',.018);g.box((x,y,.16),(1.1,1.1,.08),'#555f59')
    g.beam((x,y,.17),(x+.08,y,2.4),.095,'#676c65',7)
    for j in range(9):
        a=j*2.4;d=.8 if j<7 else .30;cx=x+d*math.cos(a);cy=y+d*math.sin(a);cz=2.35+.3*(j%3)
        g.beam((x,y,1.4),(cx,cy,cz),.045,'#5d6b64',5)
        g.sphere((cx,cy,cz),(rng.uniform(.65,.92),rng.uniform(.66,.9),rng.uniform(.6,.85)),rng.choice(['#28565f','#38696b','#447e79','#508e82']),seed*100+j,10,6)
        for k in range(5):
            ox,oy=rng.uniform(-.55,.55),rng.uniform(-.55,.55)
            g.sphere((cx+ox,cy+oy,cz+.35),(.22,.24,.16),rng.choice(['#487e7a','#3a7173','#559087']),seed*1000+j*7+k,5,3)


def fountain(g,x,y,r=2.2):
    g.cylinder((x,y,.04),r,.13,'#b8a68f');g.cylinder((x,y,.175),r-.09,.045,'#6dafb4');g.disk((x,y,.225),r-.18,'#4aa9b4')
    g.disk((x,y,.23),r-.05,'#d4c1a5',inner=r-.12)
    g.cylinder((x,y,.23),r*.32,.43,'#b9e0d7');g.cylinder((x,y,.66),r*.29,.05,'#d5f4e0')
    for a in range(18):
        angle=a*math.tau/18;pts=[]
        for j in range(17):
            t=j/16;rr=r*.86*t;pts.append((x+rr*math.cos(angle),y+rr*math.sin(angle),.7+2.3*t*(1-t)))
        for p,q in zip(pts,pts[1:]):g.beam(p,q,.009,'#c6fff0',4)
    for a in range(8):
        angle=a*math.tau/8;pts=[]
        for j in range(16):
            t=j/15;rr=r*.25*t;pts.append((x+rr*math.cos(angle),y+rr*math.sin(angle),.71+4.0*t*(1-t)))
        for p,q in zip(pts,pts[1:]):g.beam(p,q,.012,'#edfff1',4)


def statue(g,x,y):
    g.disk((x,y,.018),4.5,'#a6a7a0',inner=3.85)
    for i in range(4):g.box((x,y,.12+i*.19),(4.0-i*.35,3.2-i*.25,.21),'#697682',.012)
    g.box((x,y,.88),(2.8,2.25,.32),'#4a5669',.014)
    bronze='#b4b393';shadow='#7f8e82';highlight='#cdceb0'
    for i in range(3):
        xx=x+(i-1)*.50;yy=y+(i%2)*.25;z=1.03
        for side in (-1,1):
            hip=(xx+side*.13,yy,z+.76);knee=(xx+side*.15,yy-.05,z+.38);foot=(xx+side*.21,yy-.16,z+.04)
            g.beam(hip,knee,.095,bronze,7);g.beam(knee,foot,.072,bronze,7);g.box((foot[0],foot[1]-.03,z+.03),(.17,.28,.10),shadow)
        g.sphere((xx,yy,z+1.03),(.24,.15,.38),bronze,30+i,8,5);g.beam((xx,yy,z+1.26),(xx,yy,z+1.38),.065,bronze)
        g.sphere((xx,yy,z+1.52),(.13,.14,.19),highlight,40+i,9,6)
        for side in (-1,1):
            shoulder=(xx+side*.21,yy,z+1.24);elbow=(xx+side*.34,yy-.07,z+1.10+(i==1)*.3);hand=(xx+side*.46,yy-.03,z+1.43+(i==1)*.25)
            g.beam(shoulder,elbow,.075,bronze,7);g.beam(elbow,hand,.06,highlight,7);g.sphere(hand,.074,highlight,60+i*2+side,7,4)


def lamp(g,x,y,road=False):
    r=1.25 if not road else 1.70;c='#bdb196' if not road else '#ce9d6f'
    LIGHT_POOLS.append((x,y,r*1.25,road))
    g.cylinder((x,y,.02),.13,.13,'#444d59',12);g.beam((x,y,.1),(x,y,2.15),.033,'#454d5a')
    g.box((x,y,2.2),(.14,.14,.26),'#f4ebbd',.012);g.box((x,y,2.36),(.21,.21,.035),'#394655')


def flag(g,x,y,seed):
    g.beam((x,y,.02),(x,y,3.1),.023,'#283d4c');rng=random.Random(seed)
    for stripe,col in enumerate(['#559ac1','#ddbc55','#e4ded1']):
        for j in range(8):
            u=j/8;v=(j+1)/8;h=.14
            def p(t,z):return (x+t*.75,y+.07*math.sin(t*7+seed),z-.12*t)
            g.face([p(u,3.08-stripe*h),p(v,3.08-stripe*h),p(v,3.08-(stripe+1)*h),p(u,3.08-(stripe+1)*h)],col)


def clip_half(poly,nx,ny,c):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da=a[0]*nx+a[1]*ny-c;db=b[0]*nx+b[1]*ny-c
        if da<=0:out.append(a)
        if (da<0)!=(db<0):
            t=da/(da-db);out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    return out


def fracture(cx,cy,post=False):
    rng=random.Random(548);radius=5.1;sites=[(0,0)]
    for j in range(155 if post else 38):
        a=rng.uniform(0,math.tau);r=radius*math.sqrt(rng.random());sites.append((r*math.cos(a),r*math.sin(a)))
    boundary=[(radius*(1+.05*math.sin(j*1.7))*math.cos(j*math.tau/64),radius*(1+.05*math.sin(j*1.7))*math.sin(j*math.tau/64)) for j in range(64)]
    g=Geometry('CRATER_BROKEN_SLABS' if post else 'PREEXISTING_FRACTURED_PAVING')
    for i,p in enumerate(sites):
        cell=boundary[:]
        for j,q in enumerate(sites):
            if i==j:continue
            cell=clip_half(cell,q[0]-p[0],q[1]-p[1],(q[0]*q[0]+q[1]*q[1]-p[0]*p[0]-p[1]*p[1])/2)
            if not cell:break
        if len(cell)<3:continue
        dist=min(1,math.hypot(*p)/radius);shrink=.90 if post else rng.uniform(.89,.96);cell=[(p[0]+(x-p[0])*shrink,p[1]+(y-p[1])*shrink) for x,y in cell]
        z=(-.8*(1-dist)**.55+.15*dist+rng.uniform(-.09,.22)) if post else rng.uniform(-.02,.035)
        slopex,slopey=(rng.uniform(-.16,.16),rng.uniform(-.16,.16)) if post else (0,0)
        top=[(cx+x,cy+y,z+(x-p[0])*slopex+(y-p[1])*slopey) for x,y in cell]
        col=rng.choice(['#798397','#7c879b','#6c778c','#8991a1','#647085']);g.face(top,col)
        for a,b in zip(top,top[1:]+top[:1]):
            g.face([a,b,(b[0],b[1],z-.24),(a[0],a[1],z-.24)],rng.choice(['#888276','#b1a58b','#a29a86','#6b6e77']) if post else '#424d64')
            g.beam(a,b,.010,'#44495e',4)
    return g.flush(.24)


def build_environment(camera,crater=True):
    LIGHT_POOLS.clear()
    camera_pose(camera);anchor=lambda x,y:ground_at(camera,x,y);cr=anchor(976,669);mon=anchor(911,484)
    g=Geometry('PLAZA_PAVING_AND_FURNITURE');g.box((0,0,-1.6),(90,90,.18),'#3c455d')
    rng=random.Random(526)
    for x in range(-36,37):
        for y in range(-36,37):
            xx=x*1.20;yy=y*1.20
            if math.hypot(xx+.6-cr.x,yy+.6-cr.y)<5.15:continue
            col=rng.choice(['#737e92','#7d8698','#788397','#89909e','#6d7b92'])
            g.face([(xx+.018,yy+.018,0),(xx+1.182,yy+.018,0),(xx+1.182,yy+1.182,0),(xx+.018,yy+1.182,0)],col)
            if x%3==0:g.face([(xx,yy,.004),(xx+.11,yy,.004),(xx+.11,yy+1.2,.004),(xx,yy+1.2,.004)],'#465368')
            if y%3==0:g.face([(xx,yy,.005),(xx+1.2,yy,.005),(xx+1.2,yy+.11,.005),(xx,yy+.11,.005)],'#465368')
            if rng.random()<.65:
                ox=rng.uniform(.1,.8);oy=rng.uniform(.1,.8);g.face([(xx+ox,yy+oy,.006),(xx+ox+.22,yy+oy+.06,.006),(xx+ox+.19,yy+oy+.16,.006),(xx+ox-.07,yy+oy+.1,.006)],'#58657b')
    statue(g,mon.x,mon.y)
    for x,y,r in [(603,912,2.5),(1274,228,1.65)]:
        p=anchor(x,y);fountain(g,p.x,p.y,r)
    for j,(x,y) in enumerate([(960,243),(1398,313),(497,618),(922,873),(1252,1035),(1745,237),(1469,73)]):
        p=anchor(x,y);tree(g,p.x,p.y,100+j)
    for j,(x,y) in enumerate([(787,195),(290,550),(1452,516),(1604,318),(1075,1018)]):
        p=anchor(x,y);lamp(g,p.x,p.y)
    for j,(x,y) in enumerate([(897,225),(1260,341),(693,781),(1165,920)]):
        p=anchor(x,y);flag(g,p.x,p.y,j)
    # Native street plane follows the observed right boundary in the reference view.
    street=[anchor(x,y) for x,y in [(1270,1200),(2010,-180),(2300,-120),(1730,1200)]]
    g.face([(p.x,p.y,.02) for p in street],'#303b54')
    for offset in (0,75,150,225):
        a=anchor(1290+offset,1200);b=anchor(2020+offset,-180);g.beam((a.x,a.y,.025),(b.x,b.y,.025),.012,'#8596ac',4)
    for j in range(13):
        sy=100+j*89;sx=1870-(sy-100)*.53;p=anchor(sx,sy);lamp(g,p.x,p.y,True)
        if j%2==0:
            g.box((p.x+.9,p.y,.35),(.80,1.65,.38),rng.choice(['#746a60','#82959b','#afb6ae','#594c58']),.012);g.box((p.x+.9,p.y,.62),(.68,.79,.24),'#30445c',.012)
    # Distant pedestrians use proportionate native heads, torsos and legs.
    for j in range(140):
        sx=rng.uniform(80,1840);sy=rng.uniform(0,1080);p=anchor(sx,sy)
        if math.hypot(p.x-cr.x,p.y-cr.y)<5.8:continue
        col=rng.choice(['#82b7c3','#b5b4b3','#7f85ac','#a0b594','#877a9b']);h=rng.uniform(.23,.38)
        g.box((p.x,p.y,h*.65),(.055,.065,h*.52),col);g.sphere((p.x,p.y,h),.035,'#c4c6c4',j,5,3)
        for side in (-1,1):g.beam((p.x+side*.017,p.y,h*.4),(p.x+side*.03,p.y+.02,0),.012,'#53667c',4)
    ground=g.flush(.13)
    # Left curtain wall: actual perspective facade, mullions, lit offices.
    facade=Geometry('PLAZA_GLASS_BUILDING');a=anchor(-280,680);b=anchor(1140,-120);edge=b-a;length=edge.length;u=edge.normalized();normal=Vector((-u.y,u.x,0))
    for col in range(int(length/.37)):
        for row in range(36):
            p=a+u*(col*.37);q=p+u*.36;z=row*.55
            color=rng.choice(['#334359','#34475e','#25394f','#3c4e64','#43546a','#354c65'])
            if rng.random()<.055:color=rng.choice(['#b9af91','#8e9b9b','#657e8b'])
            facade.face([(p.x,p.y,z),(q.x,q.y,z),(q.x,q.y,z+.525),(p.x,p.y,z+.525)],color)
    for col in range(int(length/.37)+1):
        p=a+u*(col*.37);facade.beam((p.x,p.y,0),(p.x,p.y,20),.018,'#677083',4)
    for row in range(37):facade.beam((a.x,a.y,row*.55),(b.x,b.y,row*.55),.018,'#59677c',4)
    for col in range(0,int(length/4.0)+1):
        p=a+u*(col*4);facade.box((p.x,p.y,10),(.24,.24,20),'#4d586c')
    wall=facade.flush(.06)
    before=fracture(cr.x,cr.y,False);after=fracture(cr.x,cr.y,True) if crater else None
    return {'crater_center':cr,'monument_center':mon,'ground':ground,'wall':wall,'before':before,'after':after,'anchor_camera_location':tuple(camera.location),'anchor_camera_rotation':tuple(camera.rotation_euler)}
