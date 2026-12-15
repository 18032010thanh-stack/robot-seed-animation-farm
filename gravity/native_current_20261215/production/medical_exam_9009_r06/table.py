"""One native volumetric table/strapped-child asset, with three camera views.

The orbit is a continuous transform of an authored 3D asset. The child's cel
face is a native camera-facing control attached to the physical head joint.
No per-frame geometry generation or copied source projection is used.
"""
import math
import bpy
from common import E,V,INK,FIRST,LAST,mesh,box,tube,empty,plane_import,scene_pose,show,smooth

RANGES=[(9009,9080),(9189,9227),(9265,9302)]

def extrude(name,outline,z,height,color,parent):
    n=len(outline)
    vertices=[(x,y,zz) for zz in [z,z+height] for x,y in outline]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    ob=mesh(name,vertices,faces,color,parent)
    tube(name+'_INK',[(x,y,z+height+.1) for x,y in outline+[outline[0]]],1.2,INK,parent)
    return ob

def body(root):
    # One top-plane anatomical layout, extruded into shallow native volume.
    torso=[(-100,-37),(93,-39),(118,-57),(139,-45),(125,-24),
           (125,24),(139,45),(118,57),(93,39),(-100,37)]
    extrude('EXAM_CHILD_GRAY_SHIRT',torso,24,22,'#a4a1af',root)
    extrude('EXAM_CHILD_SHIRT_SHADOW',[(-96,-34),(75,-34),(105,-20),(106,-6),(-95,-9)],46.2,.2,'#7a778d',root)
    for side in [-1,1]:
        yy=side*20
        leg=[(-222,yy-16),(-91,yy-18),(-89,yy+18),(-218,yy+15)]
        extrude('EXAM_CHILD_TROUSER_'+str(side),leg,24,15,'#9b98a9',root)
        tube('EXAM_CHILD_PANT_FOLD_'+str(side),[(-170,yy-10,39.4),(-178,yy+3,39.4),(-164,yy+8,39.4)],.8,'#626174',root)
        foot=[(-223,yy-15),(-241,yy-18),(-259,yy-14),(-270,yy-5),(-267,yy+12),(-247,yy+15),(-224,yy+12)]
        extrude('EXAM_CHILD_BARE_FOOT_'+str(side),foot,24,14,'#ded9e5',root)
        for k in range(4):
            tube('EXAM_CHILD_TOE_'+str(side)+'_'+str(k),[(-259+k*4,yy-10,38.5),(-263+k*4,yy-4,38.5)],.8,'#9b8eaf',root)
        shoulder=(112,side*49,40);elbow=(48,side*59,35);wrist=(-20,side*65,34)
        tube('EXAM_CHILD_ARM_INK_'+str(side),[shoulder,elbow,wrist],8.4,INK,root)
        tube('EXAM_CHILD_ARM_SKIN_'+str(side),[(x,y,z+1) for x,y,z in [shoulder,elbow,wrist]],7.1,'#d3cce0',root)
        palm=[(-20,side*65-7),(-42,side*65-8),(-49,side*65-2),(-43,side*65+8),(-20,side*65+7)]
        extrude('EXAM_CHILD_RESTING_PALM_'+str(side),palm,32,6,'#d8d2e3',root)
        for k in range(3):
            tube('EXAM_CHILD_RESTING_FINGER_'+str(side)+'_'+str(k),[(-44,side*65-5+k*4,38.5),(-30,side*65-4+k*4,38.5)],.7,'#8c819e',root)
    extrude('EXAM_CHILD_NECK',[(122,-21),(163,-22),(166,23),(122,23)],35,17,'#d3cce0',root)
    tube('EXAM_CHILD_COLLAR',[ (119,-24,47),(112,-12,49),(111,11,49),(122,25,47)],1.2,INK,root)
    # Native stencil in the physical shirt plane. It rotates with the body.
    before=set(bpy.data.objects)
    letters=V.H.stencil('EXAM_CHILD_100G','100 G',459,260,14,'#6d687b',z=0,cut='#a4a1af',spacing=.08)
    # Convert this centered historical drawing core directly into local units.
    # The stencil returns native CURVE objects. Transform complete object
    # coordinates so both curves and meshes work, preserving its .015/.04
    # depth order instead of flattening all glyph layers onto one plane.
    from mathutils import Matrix
    bpy.context.view_layer.update()
    convert=Matrix.Translation((0,0,46.6)) @ Matrix.Diagonal((.5,.5,1,1))
    for ob in letters:
        world=ob.matrix_world.copy()
        ob.parent=root;ob.matrix_parent_inverse=Matrix.Identity(4)
        ob.matrix_basis=convert @ world
    return set(bpy.data.objects)-before

def strap(root,x,width,index):
    # A continuous belt follows the table, body and front hanging tail.
    section=[(-105,-74),(-103,14),(-88,26),(-58,42),(-38,64),
             (36,64),(62,43),(88,23),(102,10)]
    verts=[]
    for y,z in section:verts.extend([(x-width/2,y,z),(x+width/2,y,z)])
    mesh('EXAM_CONTINUOUS_BROWN_RESTRAINT_'+str(index),verts,
         [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(section)-1)],'#a28453',root)
    for side in [-1,1]:
        tube('EXAM_STRAP_EDGE_'+str(index)+'_'+str(side),[(x+side*width*.47,y,z+.2) for y,z in section],.6,'#d0b27f',root)
    # Metal buckle surrounds the belt tail without detaching from it.
    tube('EXAM_STRAP_BUCKLE_'+str(index),[(x-width*.32,-106,-18),(x+width*.32,-106,-18),
         (x+width*.32,-106,-31),(x-width*.32,-106,-31),(x-width*.32,-106,-18)],2.3,'#bcc8c6',root)

def face(anchor,table_root):
    before=set(bpy.data.objects)
    d=E.Draw('EXAM_CHILD_RESTING_HEAD')
    d.ellipse(0,0,70,72,'#d8d2e3',0,n=128)
    d.ring(0,0,70,72,INK,3.7,.1,n=128);d.flush()
    V.H.disk_material(d.objects[0],[(0,'#f1e6d7'),(.38,'#e3dce5'),(.76,'#c9c2dc'),(1,'#a097b9')])
    f=E.Draw('EXAM_CHILD_TIRED_FACE')
    for x in [-24,25]:
        f.shape(f'M{x-9} -11 L{x+9} -11 Q{x+9} 5 {x} 6 Q{x-9} 5 {x-9} -11 Z',INK,2,None,0)
        f.stroke([(x-12,-13),(x+12,-12)],INK,3,2.1)
        f.stroke([(x-12,-37),(x+11,-37)],INK,3.5,2.2)
    f.stroke([(-8,28),(10,29)],INK,3,2.3)
    f.stroke('M9 -70 Q11 -95 23 -91 Q35 -87 29 -76 Q23 -68 18 -75 Q15 -83 22 -82',INK,4,2.4)
    f.flush()
    drop=E.Draw('EXAM_CHILD_EYE_DROP')
    drop.shape('M26 11 Q22 18 27 22 Q32 22 32 17 Z','#89b8cf',3,INK,.8)
    drop.flush();V.opacity(drop.objects,[(FIRST,0),(9274,0),(9283,1),(9302,1),(9303,0),(LAST,0)],'exam_eye_drop')
    objects=set(bpy.data.objects)-before
    billboard=empty('EXAM_NATIVE_CEL_HEAD_CAMERA_CONTROL')
    location=billboard.constraints.new('COPY_LOCATION');location.target=anchor
    rotation=billboard.constraints.new('COPY_ROTATION');rotation.target=bpy.context.scene.camera
    scale=billboard.constraints.new('COPY_SCALE');scale.target=table_root
    roll=empty('EXAM_CHILD_LYING_HEAD_ROLL',billboard)
    # The native cel is the front surface of the head volume. Offset along
    # the active room camera normal without changing its screen projection;
    # the physical joint remains fixed on the same horizontal table.
    roll.location.z=70
    plane_import(objects,(0,0),roll)
    for frame,angle in [(9009,-108),(9080,-112),(9189,-94),(9197,-107),(9227,-114),
                         (9265,-90),(9302,-90),(LAST,-90)]:
        roll.rotation_euler.z=math.radians(angle);roll.keyframe_insert('rotation_euler',frame=frame)
    smooth(roll)
    for curve in roll.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            if round(key.co.x) in [9080,9227]:key.interpolation='CONSTANT'
    show(objects,RANGES)
    return billboard,objects

def build():
    before=set(bpy.data.objects);root=empty('EXAM_SHARED_NATIVE_3D_TABLE_AND_CHILD')
    box('EXAM_TABLE_STEEL_BASE',(0,0,-8),(565,188,21),'#6f8195',root)
    box('EXAM_TABLE_WARM_PAD',(-3,0,9),(541,170,15),'#bba474',root)
    box('EXAM_TABLE_PEDESTAL',(0,0,-112),(99,116,191),'#8e9aaf',root)
    box('EXAM_TABLE_FOOT_BASE',(0,0,-210),(202,180,20),'#718097',root)
    box('EXAM_CHILD_DARK_HEADREST',(215,0,30),(131,145,26),'#282735',root)
    for y in [-94,94]:
        tube('EXAM_TABLE_RAIL_'+str(y),[(-275,y,-10),(279,y,-10)],2.5,'#c4c9be',root)
        for x in [-252,-83,83,251]:box('EXAM_RAIL_BRACKET', (x,y,-5),(20,7,19),'#879bb1',root)
    body(root)
    for i,(x,w) in enumerate([(-203,19),(-49,29),(86,30)]):strap(root,x,w,i)
    anchor=empty('EXAM_CHILD_PHYSICAL_HEAD_JOINT',root);anchor.location=(215,0,93)
    # The cable bundle and console retain true depth through the orbit.
    for i in range(5):
        tube('EXAM_HEAD_CONSOLE_CABLE_'+str(i),[(264,(-2+i)*10,39),(308,(-2+i)*14,16),
             (370,54+i*8,34),(403,104+i*6,135)],1.8,'#424158' if i%2 else '#666b88',root)
    box('EXAM_MONITOR_CONSOLE_BODY',(411,128,74),(100,76,99),'#a4b5be',root)
    box('EXAM_MONITOR_SCREEN',(407,94,147),(95,9,68),'#537479',root)
    tube('EXAM_MONITOR_SCREEN_EDGE',[(361,88,115),(454,88,115),(454,88,178),(361,88,178),(361,88,115)],3,INK,root)
    for j in range(4):box('EXAM_CONSOLE_SWITCH_'+str(j),(377+j*18,85,94),(7,8,6),'#ad8353' if j%2 else '#5c8a98',root)
    scene_pose(root,[(9009,635,432,1.10,-52,-18),(9080,820,505,1.28,-52,-22),
                     (9189,494,290,.88,-56,-4),(9197,501,322,.92,-50,-17),(9227,505,340,.94,-48,-24),
                     (9265,385,350,.96,-78,0),(9272,267,365,1.48,-78,0),(9302,159,375,1.98,-78,0)],
               cut_after=[9080,9227])
    objects=set(bpy.data.objects)-before
    show(objects,RANGES)
    head,head_objects=face(anchor,root)
    return root,objects|head_objects|{head}
