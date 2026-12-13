"""Create an additional editable Grease Pencil pose library from the analytical ink rig.
One key per frame, no imported footage. Stroke contours flattened to < 0.55 screen units.
"""
import bpy,os,math
import ink
from ink import actor,begin,hand
assert os.environ.get('GITHUB_ACTIONS')=='true'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=100;sc.render.fps=24
sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('Film Gate');cam.type='ORTHO';cam.ortho_scale=9.60
camera=bpy.data.objects.new('Portrait',cam);sc.collection.objects.link(camera);camera.location.z=10;sc.camera=camera
bank=getattr(bpy.data,'grease_pencils_v3',None) or getattr(bpy.data,'grease_pencils')
if hasattr(bpy.data,'grease_pencils_v3'):bank=bpy.data.grease_pencils_v3
gp=bank.new('Ink library')
ob=bpy.data.objects.new('Wardrobe | Red + Green',gp);sc.collection.objects.link(ob)
if hasattr(gp,'stroke_depth_order'):gp.stroke_depth_order='2D'
layer=gp.layers.new('Poses',set_active=True)
layer.use_lights=False
cache={};records=[]
def rgba(c):
    rgb=ink.col(c)
    return tuple(v**2.2 for v in rgb[:3])+(rgb[-1],)
def style(fill,stroke):
    pair=(fill,stroke)
    if pair in cache:return cache[pair]
    m=bpy.data.materials.new((fill or 'n/a')+' | '+(stroke or 'n/a'))
    bpy.data.materials.create_gpencil_data(m)
    d=m.grease_pencil;d.show_stroke=bool(stroke);d.show_fill=bool(fill)
    if fill:d.fill_color=rgba(fill)
    if stroke:d.color=rgba(stroke)
    ob.data.materials.append(m);i=len(cache);cache[pair]=i
    return i
def record(c,w,k):
    ctx=ink.ctx
    m=ctx.get_matrix()
    sx,sy=m.transform_distance(1,0)
    radius=max(.0001,math.hypot(sx,sy)*w/200)
    ctx.set_tolerance(.48)
    points=[]
    idx=style(c,k if w else None)
    for code,xy in ctx.copy_path_flat():
        if code==0 or code==3:
            if len(points)>=2:records.append((idx,points,radius,code==3))
            points=[]
        if code in (0,1):
            x,y=m.transform_point(*xy)
            points.append(((x-270)/100,(480-y)/100,0))
    if len(points)>=2:records.append((idx,points,radius,False))
    ctx.new_path()
ink.paint=record
poses=[('Crossed arms','cross','shut'),('Explanation','offer','squint'),('Delight','idle','beam'),('Surprise','head','wow'),('Back view','back','back'),('Sprint','run','effort'),('Question','ask','doubt'),('Amazed','shrug','gasp')]
for j,(name,p,mood) in enumerate(poses):
    sc.timeline_markers.new(name,frame=j*16+1)
    for v in range(16):
        fr=j*16+v+1
        records.clear();begin(540,960)
        t=math.tau*v/16;s=math.sin(t)
        actor(270,169+6*s,.792,v,p,mood,op=.57*max(0,s),turn=.14+.36*math.cos(t),tilt=.08*s,g=j>=6,phase=t,gesture=.55*s)
        d=layer.frames.new(fr).drawing;d.add_strokes([len(q[1]) for q in records])
        for stroke,(idx,pts,r,cyc) in zip(d.strokes,records):
            stroke.cyclic=cyc;stroke.material_index=idx
            for point,xyz in zip(stroke.points,pts):
                point.position=xyz;point.opacity=1;point.radius=r
        if hasattr(d,'tag_positions_changed'):d.tag_positions_changed()
    print(name,len(records),flush=True)
bpy.context.view_layer.objects.active=ob
ob.select_set(True)
sc.frame_start=1;sc.frame_end=128;sc.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Actors.blend'),compress=True)
