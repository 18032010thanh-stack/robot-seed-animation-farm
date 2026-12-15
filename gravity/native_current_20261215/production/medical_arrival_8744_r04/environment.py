"""Three authored views of one medical room; no frame-wise reconstruction."""
import math
import random
import bpy
from common import E,P,INK,group,pose,show,soft

# The same counter, door, clock, drawers and warm observation window are
# reused across these views. Quads express the camera intent of each cut.
VIEWS={
    'wide':dict(back=[(-40,84),(603,94),(603,312),(-40,302)],
                right=[(603,94),(1040,-20),(1040,610),(603,312)],
                floor=[(-70,302),(603,312),(1040,610),(-70,610)],
                door=[(513,185),(590,187),(590,314),(513,311)],
                cabinets=[(621,192),(1040,144),(1040,298),(621,286)],
                counter=[(624,302),(1040,335),(1040,539),(624,356)],
                window=[(711,69),(1040,-8),(1040,169),(711,182)],
                board=[(183,166),(486,168),(486,271),(183,270)]),
    'front':dict(back=[(-60,-70),(636,-30),(636,382),(-60,396)],
                 right=[(636,-30),(1080,-130),(1080,576),(636,382)],
                 floor=[(-60,396),(636,382),(1080,630),(-60,630)],
                 door=[(412,118),(595,119),(595,383),(412,384)],
                 cabinets=[(651,108),(1080,30),(1080,306),(651,277)],
                 counter=[(672,305),(1080,351),(1080,579),(672,428)],
                 window=[(749,-70),(1055,-145),(1055,53),(749,100)],
                 board=[(-34,42),(383,73),(383,305),(-34,316)]),
    'oblique':dict(back=[(-100,-110),(328,-75),(328,405),(-100,465)],
                   right=[(328,-75),(1100,-195),(1100,477),(328,405)],
                   floor=[(-100,465),(328,405),(1100,477),(1100,700),(-100,700)],
                   door=[(190,95),(337,136),(337,421),(190,458)],
                   cabinets=[(374,163),(1070,102),(1070,316),(374,324)],
                   counter=[(390,334),(1070,347),(1070,526),(390,441)],
                   window=[(681,-40),(1060,-95),(1060,149),(681,173)],
                   board=[(-100,28),(161,73),(161,341),(-100,389)]),
}

def qp(q,u,v):
    return ((1-v)*((1-u)*q[0][0]+u*q[1][0])+v*((1-u)*q[3][0]+u*q[2][0]),
            (1-v)*((1-u)*q[0][1]+u*q[1][1])+v*((1-u)*q[3][1]+u*q[2][1]))

def quad_cell(q,u,v,uu,vv):
    return [qp(q,u,v),qp(q,uu,v),qp(q,uu,vv),qp(q,u,vv)]

def panel(d,q,color,z,width=1.5):
    d.shape(q,color,z,INK,width)

def tiles(d,q,cols,rows,z):
    panel(d,q,'#3c5668',z,1)
    for i in range(1,cols):
        d.stroke([qp(q,i/cols,0),qp(q,i/cols,1)],'#203749',.8,z+.03)
    for i in range(1,rows):
        d.stroke([qp(q,0,i/rows),qp(q,1,i/rows)],'#23394b',.8,z+.03)

def cabinets(d,q,z):
    panel(d,q,'#53677e',z,2)
    for i in range(8):
        cell=quad_cell(q,i/8,.02,(i+1)/8,.98)
        panel(d,cell,'#4c6078' if i%3 else '#52677e',z+.03,1.25)
        d.stroke([qp(cell,.61,.85),qp(cell,.81,.85)],'#18263b',3,z+.07)
        label=quad_cell(cell,.33,.13,.63,.2)
        panel(d,label,'#8192a9',z+.08,.7)

def countertop(d,q,z):
    panel(d,q,'#a2b1c4',z,2)
    for i in range(7):
        cell=quad_cell(q,i/7,.14,(i+1)/7,1)
        panel(d,cell,'#a2b5c6' if i%2 else '#8fa5ba',z+.03,1.7)
        d.stroke([qp(cell,.77,.12),qp(cell,.77,.33)],'#31465f',3,z+.09)
    d.stroke([q[0],q[1]],'#d9ded7',4,z+.12)
    for i in range(3):
        x,y=qp(q,.22+i*.05,0)
        panel(d,[(x-7,y-18),(x+7,y-17),(x+7,y+2),(x-7,y+1)],'#d9d5e3',z+.2,.8)
    x,y=qp(q,.63,0)
    for k in range(3):
        panel(d,[(x,y-5-k*5),(x+75,y-5-k*5),(x+75,y-k*5),(x,y-k*5)],'#4d8286',z+.3+k*.03,.9)

def room(view,ranges):
    before=set(bpy.data.objects)
    v=VIEWS[view]
    d=E.Draw('MEDICAL_SHARED_ROOM_'+view.upper())
    d.poly([(-500,-500),(1600,-500),(1600,1100),(-500,1100)],'#263b56',-160)
    d.poly(v['back'],'#2f4763',-150)
    d.poly(v['right'],'#314b68',-149)
    floor=v['floor']
    d.poly(floor,'#718697',-148)
    # One floor perspective per camera, held through its entire action unit.
    vanish=(465,245) if view=='wide' else (496,211) if view=='front' else (366,258)
    for i in range(-10,18):
        end=(-240+i*106,740)
        d.stroke([vanish,end],'#283f54',1.3,-147.8)
    for y in [319,338,363,394,433,482,545,627]:
        d.stroke([(-300,y),(1300,y-12 if view!='wide' else y+5)],'#3d5261',1.1,-147.7)
    for wall in ['back','right']:
        q=v[wall]
        dado=quad_cell(q,0,.56,1,1)
        tiles(d,dado,23 if wall=='back' else 28,8,-145)
        for i in range(1,7):
            d.stroke([qp(q,i/7,0),qp(q,i/7,.56)],'#203149',1,-144.9)
    panel(d,v['board'],'#294663',-143,3)
    panel(d,quad_cell(v['board'],.015,.025,.985,.975),'#34536d',-142.9,1)
    cabinets(d,v['cabinets'],-139)
    countertop(d,v['counter'],-130)
    window=v['window']
    panel(d,window,'#283444',-138,4)
    panel(d,quad_cell(window,.025,.035,.975,.965),'#78503e',-137.8,2)
    for u in [.06,.13]:
        d.poly([qp(window,u,.10),qp(window,u+.035,.10),qp(window,u+.45,.94),qp(window,u+.40,.94)],'#b9c8d0',-137.6,alpha=.56)
    for u in [.33,.67]:
        d.stroke([qp(window,u,0),qp(window,u,1)],'#172b40',4,-137.5)
    # Door jamb and inner corridor retain depth independently of the shutters.
    door=v['door'];panel(d,door,'#a4b3b6',-142,3)
    panel(d,quad_cell(door,.06,.04,.94,.98),'#596e78',-141.8,1)
    for vv in [.29,.57,.82]:
        d.stroke([qp(door,.06,vv),qp(door,.94,vv)],'#3a4d5b',1,-141.7)
    center=qp(door,.5,0)
    cx,cy=center[0],center[1]-33
    d.ellipse(cx,cy,14,18,'#a2b4c2',-137,n=64)
    d.ring(cx,cy,14,18,'#152b40',3,-136.9,n=64)
    for k in range(12):
        a=k*math.tau/12
        d.stroke([(cx+10*math.sin(a),cy+13*math.cos(a)),(cx+12*math.sin(a),cy+15*math.cos(a))],'#26384f',.7,-136.8)
    d.stroke([(cx,cy-10),(cx,cy),(cx+7,cy+3)],'#223345',1.3,-136.7)
    # Turquoise rolling drawers at the same side of the door in both arrivals.
    x,y=qp(door,1,1)
    q=[(x+13,y-137),(x+83,y-127),(x+77,y+5),(x+9,y-4)]
    panel(d,q,'#277894',-128,2)
    for i in range(5):
        cell=quad_cell(q,.04,i/5,.96,(i+1)/5)
        panel(d,cell,'#3289a2',-127.9,1)
        d.stroke([qp(cell,.25,.3),qp(cell,.7,.3)],'#14394d',2,-127.8)
    panel(d,[(x+37,y-169),(x+63,y-167),(x+64,y-130),(x+37,y-132)],'#bc9637',-127.7,1)
    d.stroke([(x+37,y-169),(x+63,y-167)],'#71393b',5,-127.6)
    # Bin and examination step retain shared simple product geometry.
    bx,by=qp(v['board'],.5,1)
    d.shape([(bx-17,by+16),(bx+17,by+16),(bx+14,by+78),(bx-14,by+78)],'#132b45',-125,INK,1.7)
    d.ellipse(bx,by+16,17,5,'#22364b',-124.9,n=48)
    for dx in [-13,13]:d.stroke([(bx+dx,by+74),(bx+dx*1.4,by+95)],'#263c53',3,-124.8)
    sx,sy=qp(v['counter'],.2,.92)
    stool=[(sx-40,sy-4),(sx+26,sy-2),(sx+50,sy+13),(sx-21,sy+10)]
    panel(d,stool,'#52637e',-121,2)
    for x0,y0 in [stool[0],stool[1],stool[2],stool[3]]:
        d.stroke([(x0,y0),(x0-8,y0+46)],'#26364e',4,-120.9)
    panel(d,[(sx-42,sy+24),(sx+26,sy+27),(sx+39,sy+37),(sx-34,sy+36)],'#5b6c83',-120.8,2)
    d.flush()
    E.material_grain(d,['#2f4763','#314b68','#718697'],72,.045)
    soft('MEDICAL_SHARED_COOL_FLOOR_'+view,574,430,390,150,'#bfd2cf',.28,-116)
    soft('MEDICAL_SHARED_WARM_TABLE_'+view,188 if view=='wide' else 500,466,255,118,'#e8b769',.28,-115)
    if view=='wide':
        exam_table()
    all_objects=set(bpy.data.objects)-before
    root=group('MEDICAL_ROOM_VIEW_'+view.upper(),all_objects)
    show(all_objects,ranges)
    return root,all_objects

def exam_table():
    d=E.Draw('MEDICAL_NATIVE_EXAMINATION_STATION')
    panel(d,[(-95,382),(188,353),(265,402),(-34,445)],'#b48c4b',-112,2.7)
    panel(d,[(-78,388),(184,361),(239,399),(-25,437)],'#d4ae65',-111.8,1.6)
    panel(d,[(41,431),(174,414),(165,487),(43,512)],'#a08251',-111.7,2)
    d.stroke([(48,440),(157,424),(150,479),(48,500)],'#695b3f',1.4,-111.6)
    d.stroke([(53,0),(88,149)],'#172b3b',9,-111)
    d.stroke([(53,0),(88,149)],'#71899e',4,-110.9)
    panel(d,[(27,173),(159,177),(154,199),(22,194)],'#758997',-110.8,1.8)
    d.poly([(34,195),(149,199),(184,314),(-15,313)],'#f2d690',-110.6,alpha=.12)
    for i in range(9):d.stroke([(38+i*13,178),(36+i*13,194)],'#243c52',1,-110.5)
    d.ellipse(306,469,31,17,'#725d65',-110,n=72)
    d.ring(306,469,31,17,INK,2,-109.9,n=72)
    d.stroke([(306,484),(306,533)],'#3d4656',5,-109.8)
    for dx,dy in [(-31,7),(32,7),(0,-12)]:
        d.stroke([(306,529),(306+dx,535+dy)],'#65717d',4,-109.7)
    d.flush()

def door_leaves(view, ranges):
    d=E.Draw('MEDICAL_DOOR_LEAVES_'+view)
    q=VIEWS[view]['door'];objects=[]
    # Articulated shutters: projected width changes while the hinge stays put.
    for side in [0,1]:
        start=set(bpy.data.objects)
        u0,u1=(0,.49) if side==0 else (.51,1)
        leaf=quad_cell(q,u0,0,u1,1)
        panel(d,leaf,'#6c829f',-119,2)
        panel(d,quad_cell(leaf,.25,.28,.7,.47),'#273e5d',-118.8,2)
        panel(d,quad_cell(leaf,.09,.86,.94,.98),'#8494b3',-118.7,.8)
        d.flush()
        current=set(bpy.data.objects)-start
        hinge=leaf[0] if side==0 else leaf[1]
        root=group('MEDICAL_DOOR_HINGE_'+view+str(side),current,hinge)
        root.scale.x=.23 if view!='wide' else 1
        if view=='wide':
            for f,s in [(8744,1),(8763,1),(8773,.23)]:
                root.scale.x=s;root.keyframe_insert('scale',frame=f)
        else:
            root.rotation_euler.z=math.radians(7 if side==0 else -6)
        objects.extend(current)
    show(objects,ranges)
    return objects
