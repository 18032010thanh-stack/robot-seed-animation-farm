"""Modular furniture and auto assets, right-handed Z up. Units in metres."""
import bpy,os,math
from stage import box,rod,cyl,mat,mesh,rad,lin,light,Vector,sin,cos,pi
from mathutils import Matrix
def empty(name,xyz):
    o=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(o);o.location=xyz
    return o
def group(name,p,parts):
    o=empty(name,p)
    for part in parts:
        part.parent=o
        part.location-=Vector(p)
    return o
def car(x=0,y=0,z=0,a=0,paint='ce1825',scale=1):
    # glTF +Z front maps to -Y. Preserve local matrices and material slots.
    sc=bpy.context.scene
    before=set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('assets/Concept.glb'),import_pack_images=True,merge_vertices=False)
    parts=set(sc.objects)-before
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(p) for o in parts if o.type=='MESH' for p in o.bound_box]
    print('car bounds',*[tuple(round(fun(v[i] for v in pts),3) for i in range(3)) for fun in (min,max)],flush=True)
    root=empty('GT • '+paint,(x,y,z))
    for ob in parts:
        if ob.parent is None:ob.parent=root
        if ob.type!='MESH':continue
        for slot in ob.material_slots:
            m=slot.material
            if not m:continue
            if m.name.startswith('Paint 1'):
                paintmat=mat(paint,.205,.54)
                b=paintmat.node_tree.nodes['Principled BSDF']
                b.inputs['Coat Weight'].default_value=.82
                b.inputs['Coat Roughness'].default_value=.105
                slot.material=paintmat
            if m.name.startswith('Glass'):slot.material=mat('16202e',.11,.64)
            if m.name.startswith('License'):slot.material=mat('171923',.29,.48)
            if m.name.startswith('Headlight'):slot.material=mat('d7faff',.25,.22,0,3.2)
            if m.name.startswith('Brakelight'):slot.material=mat('ff2024',.26,.3,0,2)
            if m.name.startswith('Tireside'):slot.material=mat('141417',.53,.1,32)
    root.rotation_euler.z=rad(a);root.scale=(scale,)*3
    return root
def label(body,pt,size,color,align='CENTER',rot=(pi/2,0,0),squeeze=1):
    obj=bpy.data.curves.new('Type','FONT');obj.body=body;obj.size=size;obj.extrude=.001
    obj.align_x=align;obj.align_y='CENTER'
    if not bpy.data.fonts.get('Lilita One'):
        font=bpy.data.fonts.load(os.path.abspath('fonts/Lilita.ttf'),check_existing=True)
    else:font=bpy.data.fonts['Lilita One']
    obj.font=font
    o=bpy.data.objects.new(body,obj);bpy.context.scene.collection.objects.link(o)
    obj.materials.append(mat(color) if type(color)==str else color)
    o.location=pt;o.rotation_euler=rot;o.scale.x=squeeze
    return o
def hoop(p,r,t,c,rot=(0,0,0),n=56):
    bpy.ops.mesh.primitive_torus_add(major_segments=n,minor_segments=10,major_radius=r,minor_radius=t,location=p,rotation=rot)
    o=bpy.context.object;o.data.materials.append(c if type(c)!=str else mat(c))
    for f in o.data.polygons:f.use_smooth=True
    return o
def toolbox(x,y,z=0):
    red=mat('ba1918',.29,.57)
    steel=mat('919197',.26,.88)
    box((x,y,z+.48),(.99,.51,.84),red,.024)
    box((x,y,z+.93),(1.02,.54,.075),'222228',.016)
    for j in range(6):
        box((x,y-.262,z+.17+.13*j),(.91,.027,.115),red,.006)
        box((x,y-.285,z+.207+.13*j),(.863,.03,.022),steel,.005)
    for side in (-1,1):
        for k in (-1,1):cyl((x+side*.4,y+k*.2,z+.052),.054,.04,'15171f',(pi/2,0,0),.005)
    for j in range(3):
        cyl((x-.39+.09*j,y+.15,z+1.061),.034,.18,['2b303d','b62614','3c5279'][j],b=.006)
        cyl((x-.39+.09*j,y+.15,z+1.171),.031,.042,'111116',b=.004)
def tires(x,y,num=3):
    for i in range(num):
        z=.125+.248*i
        hoop((x,y,z),.245,.119,mat('171618',.72,0,68))
        for j in range(-2,3):hoop((x,y,z+.031*j),.36-.003*j*j,.014,mat('222325',.69))
def lamp(x,y,z,length=3,w=.11,angle=0,power=86,col='f9fcff'):
    box((x,y,z),(length+.04,w+.038,.07),mat('191b21',.3,.7),.012,(0,0,angle))
    box((x,y,z-.035),(length,w,.02),mat(col,.3,0,0,4.7),.008,(0,0,angle))
    o=light((x,y,z-.053),(x,y,0),power,length,col,w*2)
    o.rotation_euler.z=angle
def shutter(x,y,w,h,z=0,color='62626a'):
    parts=[box((x,y,z+h/2),(w,.073,h),'1e2028')]
    metal=mat(color,.41,.49,2)
    for i in range(round(h/.12)):
        parts.append(box((x,y-.045,z+.061+i*.12),(w,.05,.116),metal,.008))
    parts.append(box((x,y-.024,z+.044),(w+.035,.144,.088),'16181c',.012))
    return group('Rolling door',(x,y,z),parts)
def stripe(x,y,z,l,w,c,ang=0):
    return box((x,y,z),(l,w,.003),c,0,(0,0,ang))
