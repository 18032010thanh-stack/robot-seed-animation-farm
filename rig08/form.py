import bpy,math,struct
from math import sin,cos,pi
bpy.ops.wm.read_factory_settings(use_empty=True)
file=open('form.bin','wb')
def build(label,rows,m,g):
    n=64
    def point(k,row):
        y,x,z,cy,d=row
        a=2*pi*k/n
        return (x*sin(a), y+d*cos(a), cy+z*cos(a))
    verts=[point(k,r) for r in rows for k in range(n)]
    faces=[(j*n+k,(j+1)*n+k,(j+1)*n+(k+1)%n,j*n+(k+1)%n) for j in range(len(rows)-1) for k in range(n)]
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(label,mesh);bpy.context.collection.objects.link(obj)
    for poly in mesh.polygons:poly.use_smooth=True
    obj['material']=m
    file.write(struct.pack('4i',m,g,len(rows),n))
    for v in mesh.vertices:file.write(struct.pack('6f',*v.co,*v.normal))
def coat(m,g):
    build('Jacket',[(-124,1,1,0,0),(-120,32,25,0,0),(-111,51,34,0,2),(-99,59,40,0,4),(-86,61,41,0,4),(-65,57,40,0,4),(-41,58,41,0,4),(-18,62,43,0,2),(-8,61,43,0,2),(-3,56,41,0,2),(8,55,40,0,2),(13,53,39,0,2),(14,.2,.2,0,0)],m,g)
    build('Ribbing',[(-4,54,41,0,2),(-2,58,44,0,2),(9,57,43,0,2),(13,54,41,0,2),(14,48,36,0,2)],m+1,g+1)
    build('Hood',[(-136,1,1,-10,0),(-134,45,33,-13,14),(-128,59,42,-11,16),(-119,66,49,-10,19),(-108,65,54,-10,21),(-99,59,53,-10,22),(-92,36,39,-10,25)],m+2,g+2)
coat(1,10)
build('Cardigan',[(-122,.1,.1,0,0),(-120,32,26,0,3),(-113,48,33,0,3),(-101,59,39,0,4),(-84,60,39,0,4),(-55,58,41,0,4),(-17,65,43,0,3),(15,77,49,0,1),(24,79,51,0,2),(27,76,49,0,1),(28,.1,.1,0,0)],4,20)
build('Collar',[(-129,15,13,0,0),(-123,40,28,0,7),(-113,47,35,0,17),(-109,45,36,0,19)],5,21)
build('Face',[(109*sin(a),110*cos(a),103*cos(a),0,0) for a in [(i/48-.5)*(pi-.001) for i in range(49)]],0,30)
file.close()
