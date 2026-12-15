"""Native illustration adapters for the mirror/sepia interlude.

The human face is reused read-only from the frozen chamber-window355 helper.
All clipping is geometry or native shader math; no raster mask is read.
"""
import importlib.util,math
from pathlib import Path
import bpy
from mathutils import Matrix
from native import Canvas,path_points
from support import Draw,keyed,lerp,clamp,ease

ROOT=Path(__file__).resolve().parent
def module(name,path):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
A=module('immutable_mirror_human_face',ROOT.parent/'chamber_window_2820_r01/art.py')

def vec_key(f,keys):
    return tuple(keyed(f,[(k,v[i]) for k,v in keys]) for i in range(len(keys[0][1])))

def subdraw(d,x,y,s=1,angle=0):
    xx,yy=d.points([(x,y)])[0]
    return Draw(d.c,xx,yy,d.sx*s,d.sy*s,d.angle+angle)

def clip_polygon(poly,quad):
    for a,b in zip(quad,quad[1:]+quad[:1]):
        if not poly:return []
        def signed(p):return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        out=[];q=poly[-1];dq=signed(q)
        for p in poly:
            dp=signed(p)
            if (dp>=0)!=(dq>=0):
                t=dq/(dq-dp);out.append(tuple(q[i]+(p[i]-q[i])*t for i in range(len(p))))
            if dp>=0:out.append(p)
            q,dq=p,dp
        poly=out
    return poly

def clip_canvas(canvas,quad):
    verts=[];faces=[];colors=[]
    for face,col in zip(canvas.faces,canvas.colors):
        p=[(canvas.verts[i][0],-canvas.verts[i][1],canvas.verts[i][2]) for i in face]
        q=clip_polygon(p,quad)
        if len(q)<3:continue
        a=len(verts);verts.extend((x,-y,z) for x,y,z in q);faces.append(tuple(range(a,a+len(q))));colors.append(col)
    canvas.verts,canvas.faces,canvas.colors=verts,faces,colors
    return canvas

def native_face(collection,f,x,y,scale=.1,angle=0,clip=None,closed=False,feature_shift=0,worried=None):
    before=set(bpy.data.objects)
    root,objects=A.face(f,f,{f:'neutral'},sunset=False,nod=False,gold=False)
    start=set(bpy.data.objects)
    A.D.Z=80
    if worried:
        for ob in objects:
            if any(s in ob.name for s in ['human_mouth','human_smile_folds','human_philtrum','human_chin_fold']):ob.hide_render=True
        if worried=='temple':
            A.shape('mirror_worried_mouth','M480 568 Q551 542 629 555 L628 564 Q552 555 481 575 Z','#423339',None)
            A.line('mirror_worried_lower_lip','M504 590 Q557 596 603 579','#99816a',2.3)
            A.line('mirror_worried_mouth_corners','M479 561 L474 579 M628 552 L633 565','#604b43',2.1)
        else:
            A.shape('mirror_worried_mouth','M422 574 Q490 558 561 576 L560 583 Q488 573 423 583 Z','#423339',None)
            A.line('mirror_worried_lower_lip','M437 597 Q491 610 549 597','#99816a',2.4)
            A.line('mirror_worried_mouth_corners','M421 569 L416 584 M562 571 L568 584','#604b43',2.2)
        A.line('mirror_worried_nasal_folds','M411 413 Q385 446 388 486 M564 410 Q595 443 592 483','#8a735c',2)
        A.line('mirror_worried_philtrum','M467 443 L463 513 M489 445 L493 512','#a38e70',1.5)
    if closed:
        for ob in objects:
            if any(s in ob.name for s in ['eye_white','iris','pupil','eye_glint','small_glint','upper_lash','lower_lid','eyelid_crease','under_eye']):ob.hide_render=True
        A.line('mirror_closed_left_eye','M333 270 Q382 290 438 268','#625548',3)
        A.line('mirror_closed_right_eye','M536 267 Q603 287 669 263','#625548',3)
    # Attach the local view corrections without changing frozen geometry or its
    # animated point data. Iris aperture spaces move with the same feature rig.
    for ob in set(bpy.data.objects)-start:
        ob.parent=root;ob.location.x-=100
    if feature_shift:
        features=bpy.data.objects.new('mirror_view_specific_feature_offset',None);bpy.context.collection.objects.link(features);features.parent=root
        for ob in list(root.children):
            if ob==features:continue
            name=ob.name
            if any(s in name for s in ['human_nose','nostril','nose_bottom','human_cheek','human_smile','human_philtrum','_eye','_iris','_pupil','_glint','_lash','_lid','_brow','human_mouth','human_chin_fold','mirror_worried','mirror_closed']):
                basis=ob.matrix_basis.copy();ob.parent=features;ob.matrix_basis=basis
        features.location.x=feature_shift*2
    A.pose(root,[(f,x,y,scale,angle)])
    bpy.context.scene.frame_set(f);bpy.context.view_layer.update()
    objects=set(bpy.data.objects)-before
    if clip:
        space=A.C.clip_materials(objects,A.p2(clip),'native_mirror_aperture')
        objects.add(space)
    adapter=bpy.data.objects.new('MIRROR_NATIVE_FACE_DESIGN_ADAPTER',None);collection.objects.link(adapter)
    adapter.matrix_world=Matrix.Translation((480,-270,0))@Matrix.Diagonal((.5,.5,.5,1))
    for ob in objects:
        if ob.parent not in objects:ob.parent=adapter
        for c in list(ob.users_collection):c.objects.unlink(ob)
        collection.objects.link(ob)
    bpy.context.view_layer.update()
    adapter['source_helper_sha256']='ff71259134f5d5255a47f02c0944827b3ce082195f475988c714ae456d3c73f1'
    adapter['native_reflection_geometry']=bool(clip)
    return adapter,objects

def limb(d,p,widths,color,outline='292533',width=1.2):
    normals=[]
    for i,q in enumerate(p):
        a=p[max(0,i-1)];b=p[min(len(p)-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];r=math.hypot(dx,dy) or 1;normals.append((-dy/r,dx/r))
    left=[(p[0]+n[0]*w/2,p[1]+n[1]*w/2) for p,n,w in zip(p,normals,widths)]
    right=[(p[0]-n[0]*w/2,p[1]-n[1]*w/2) for p,n,w in zip(p,normals,widths)]
    d.path(left+right[::-1],color,outline,width)

def smooth_limb(d,points,widths,color,outline='292533',width=1.2):
    """Rounded native sleeve contour through shoulder, elbow and cuff."""
    centers=[];ws=[]
    pp=[points[0]]+points+[points[-1]]
    for i in range(len(points)-1):
        a,b,c,e=pp[i:i+4]
        for k in range(14):
            t=k/14;t2=t*t;t3=t2*t
            centers.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-e[j])*t2+(-a[j]+3*b[j]-3*c[j]+e[j])*t3) for j in range(2)))
            ws.append(widths[i]*(1-t)+widths[i+1]*t)
    centers.append(points[-1]);ws.append(widths[-1])
    ns=[]
    for i,q in enumerate(centers):
        a=centers[max(0,i-1)];b=centers[min(len(centers)-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];r=math.hypot(dx,dy) or 1;ns.append((-dy/r,dx/r))
    left=[(p[0]+n[0]*w/2,p[1]+n[1]*w/2) for p,n,w in zip(centers,ns,ws)]
    right=[(p[0]-n[0]*w/2,p[1]-n[1]*w/2) for p,n,w in zip(centers,ns,ws)]
    a=math.atan2(ns[-1][1],ns[-1][0]);end=[(centers[-1][0]+math.cos(a-math.pi*k/12)*ws[-1]/2,centers[-1][1]+math.sin(a-math.pi*k/12)*ws[-1]/2) for k in range(1,12)]
    a=math.atan2(-ns[0][1],-ns[0][0]);cap=[(centers[0][0]+math.cos(a-math.pi*k/18)*ws[0]/2,centers[0][1]+math.sin(a-math.pi*k/18)*ws[0]/2) for k in range(1,18)]
    d.path(left+end+right[::-1]+cap,color,outline,width)
    return centers

def star(d,x,y,r,color='D7AD52',n=8,inner=.36):
    p=[]
    for i in range(n*2):
        a=-math.pi/2+i*math.pi/n;rr=r if i%2==0 else r*inner;p.append((x+rr*math.cos(a),y+rr*math.sin(a)))
    d.path(p,color,'72572D',.9);d.ellipse(x,y,r*.27,r*.27,'D5B269','80623B',.55,n=44)
