"""Shared escort action: planted boots, projected knee flexion and supported child.

One reusable mesh per limb. Absolute shape poses are sampled from continuous
phase controls at production frames; no geometry is rebuilt during rendering.
Virtual thigh/calf controls are fixed in XYZ. Artwork projects their XY into native planar layers. This is a frontal illustration rig,
so the depth bend supplies foreshortening without a large sideways knee swing.
"""
import math

FIRST, LAST = 8810, 8939
PERIOD, STANCE = 30.0, 17.0
SAMPLE_FRAMES = list(range(FIRST, LAST + 1))

def advance(frame):
    if frame <= 8870:
        t = min(1.0, max(0.0, (frame-FIRST)/60.0))
        u = t + .10*math.sin(math.pi*t)
        return (500-17*u, 380+114*u, .44+.44*u)
    t = min(1.0, max(0.0, (frame-8871)/68.0))
    return (487-t, 491+14*t, .93+.11*t)

def projection(frame):
    return (0.0, 0.0) if frame <= 8870 else (math.radians(7), math.radians(-12))

def upper_offset(frame):
    p = 2*math.pi*(frame-FIRST)/PERIOD
    return (1.8*math.sin(p), 1.6*(1-math.cos(2*p))/2)

def projected_point(frame, x, y, z=31.0):
    tx,ty,s = advance(frame); rx,ry = projection(frame)
    dx,dy = x-480,520-y
    return (tx+s*(math.cos(ry)*dx+math.sin(ry)*math.sin(rx)*dy+.5*math.sin(ry)*math.cos(rx)*z),
            ty-s*(math.cos(rx)*dy-.5*math.sin(rx)*z))

def inverse_point(frame, x, y, z=31.0):
    tx,ty,s = advance(frame); rx,ry = projection(frame)
    dy = ((ty-y)/s+.5*math.sin(rx)*z)/math.cos(rx)
    dx = ((x-tx)/s-math.sin(ry)*math.sin(rx)*dy-.5*math.sin(ry)*math.cos(rx)*z)/math.cos(ry)
    return (480+dx,520-dy)

def foot_state(frame, guard, leg):
    """World contact stays fixed for a stance; a lifted arc joins two plants.

    Separate camera cuts reset the floor-contact coordinate system at8871.
    That cut is intentional and excluded from within-shot velocity checks.
    """
    shot_start = FIRST if frame <=8870 else 8871
    offset = (leg*15 + guard*3) % 30
    cycle = math.floor((frame-shot_start+offset)/PERIOD)
    plant = shot_start+cycle*PERIOD-offset
    phase = frame-plant
    x = (343 if guard==0 else 616)+(-22 if leg==0 else 22)
    side = -1 if leg==0 else 1
    # Sole at designY527 stays below the trouser cuff and reaches the floor.
    def anchor(f):
        f=max(shot_start, min(8870 if shot_start==FIRST else LAST, f))
        return projected_point(f,x+side*2,527,31.2)
    a,b = anchor(plant),anchor(plant+PERIOD)
    if phase < STANCE:
        target=a;angle=0.0;stance=True
    else:
        t=(phase-STANCE)/(PERIOD-STANCE)
        u=t*t*(3-2*t)
        lift=18*math.sin(math.pi*t)*advance(frame)[2]
        target=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u-lift)
        angle=-13*math.sin(math.pi*t);stance=False
    sole=inverse_point(frame,*target,31.2)
    # Sole marker (8,18) belongs to the original native boot, scale0.71.
    theta=math.radians(angle)
    ox=.71*(8*math.cos(theta)-18*math.sin(theta))
    oy=.71*(8*math.sin(theta)+18*math.cos(theta))
    ankle=(sole[0]-ox,sole[1]-oy)
    return {'ankle':ankle,'sole':sole,'target':target,'angle':angle,
            'stance':stance,'plant':plant,'phase':phase,'shot_start':shot_start}

def knee3(hip,ankle,length,side):
    dx,dy=ankle[0]-hip[0],ankle[1]-hip[1]
    distance=math.hypot(dx,dy)
    if not .001 < distance < 2*length:
        raise ValueError('Unreachable escort leg: '+str((hip,ankle,distance,2*length)))
    radius=math.sqrt(max(0.0,length*length-distance*distance/4))
    nx,ny=.16*side*dy/distance,-.16*side*dx/distance
    nz=math.sqrt(1-.16**2)
    return ((hip[0]+ankle[0])/2+radius*nx,
            (hip[1]+ankle[1])/2+radius*ny,radius*nz)

def guard_pose(frame,guard,leg):
    state=foot_state(frame,guard,leg)
    x=(343 if guard==0 else 616)+(-22 if leg==0 else 22)
    sx,sy=upper_offset(frame)
    hip=(x+sx,389+sy,0.0)
    ankle=(*state['ankle'],0.0)
    knee=knee3(hip,ankle,73.0,-1 if leg==0 else 1)
    return (hip,knee,ankle),state

def child_pose(frame,leg):
    x=459 if leg==0 else 496
    sx,sy=upper_offset(frame)
    p=2*math.pi*(frame-FIRST)/PERIOD+(math.pi if leg else 0)
    hip=(x+sx,402+sy,0.0)
    ankle=(x-5+sx+3*math.sin(p),515+sy-7*max(0,math.sin(p)),0.0)
    knee=knee3(hip,ankle,59.0,-1 if leg==0 else 1)
    return (hip,knee,ankle),4*math.sin(p)

def absolute_strip(name, poses, widths, color, z, shade):
    import bpy
    from common import E,INK
    segments=32
    def vertices(points,extra,lo,hi,depth):
        a,k,b=points
        dist1=math.dist(a,k);dist2=math.dist(k,b)
        joint=dist1/(dist1+dist2)
        centers=[]
        for i in range(segments+1):
            u=i/segments
            p,q,t=(a,k,u/joint) if u<=joint else (k,b,(u-joint)/(1-joint))
            centers.append(tuple(v+(w-v)*t for v,w in zip(p,q)))
        result=[]
        for i,(x,y,zz) in enumerate(centers):
            p,q=centers[max(0,i-1)],centers[min(segments,i+1)]
            dx,dy=q[0]-p[0],q[1]-p[1];length=max(1e-8,math.hypot(dx,dy))
            u=i/segments
            r=(widths[0]+(widths[1]-widths[0])*u/joint if u<=joint
               else widths[1]+(widths[2]-widths[1])*(u-joint)/(1-joint))+extra
            for side in (lo,hi):
                result.append((2*(x-dy/length*r*side),1080-2*(y+dx/length*r*side),depth))
        return result
    painter=E.Draw(name+'_MATERIALS');objects=[]
    for layer,extra,lo,hi,col in [('INK',2,-1,1,INK),('FILL',0,-1,1,color),('SHADE',0,.13,1,shade)]:
        depth=z+.12*len(objects)
        mesh=bpy.data.meshes.new(name+'_'+layer+'_MESH')
        coordinates=vertices(poses[0],extra,lo,hi,depth)
        mesh.from_pydata(coordinates,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(segments)])
        mesh.update();ob=bpy.data.objects.new(name+'_'+layer,mesh)
        bpy.context.collection.objects.link(ob)
        mesh.materials.append(painter.materials[painter.mat(col)])
        basis=ob.shape_key_add(name='Pose_'+str(FIRST));basis.interpolation='KEY_LINEAR'
        for frame,points in zip(SAMPLE_FRAMES[1:],poses[1:]):
            key=ob.shape_key_add(name='Pose_'+str(frame));key.interpolation='KEY_LINEAR'
            for v,co in zip(key.data,vertices(points,extra,lo,hi,depth)):v.co=co
        shape=ob.data.shape_keys;shape.use_relative=False
        shape.eval_time=0;shape.keyframe_insert('eval_time',frame=FIRST)
        shape.eval_time=10*(LAST-FIRST);shape.keyframe_insert('eval_time',frame=LAST)
        for curve in shape.animation_data.action.fcurves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'
        ob['fixed_virtual_bone_lengths']=True
        ob['artwork_depth_is_planar']=True
        ob['geometry_rebuilt_per_frame']=False
        objects.append(ob)
    return objects

def linear_pose(root,rows):
    from common import pose
    pose(root,rows)
    for curve in root.animation_data.action.fcurves:
        for key in curve.keyframe_points:key.interpolation='LINEAR'

def build(foot):
    import bpy
    from common import E
    before=set(bpy.data.objects)
    for guard in range(2):
        for leg in range(2):
            name=f'MEDICAL_WALK_GUARD_{guard}_LEG_{leg}'
            values=[guard_pose(f,guard,leg) for f in SAMPLE_FRAMES]
            absolute_strip(name,[v[0] for v in values],[20,18,14],'#78838e',30,'#505d70')
            boot,_=foot(f'MEDICAL_WALK_GUARD_{guard}_BOOT_{leg}',0,0,.71,z=31,boot=True)
            linear_pose(boot,[(f,*v[1]['ankle'],.71,v[1]['angle']) for f,v in zip(SAMPLE_FRAMES,values)])
            marker=E.lib.empty(f'MEDICAL_WALK_SOLE_{guard}_{leg}',(16,1080-36,31.2))
            # Bind the marker like the original boot contour, preserving
            # native design (8,18) before the ankle transform is evaluated.
            marker.parent=boot
            from mathutils import Matrix
            marker.matrix_parent_inverse=Matrix.Translation((0,-1080,0))
            marker['guard']=guard;marker['leg']=leg
    for leg in range(2):
        values=[child_pose(f,leg) for f in SAMPLE_FRAMES]
        absolute_strip(f'MEDICAL_WALK_CHILD_LEG_{leg}',[v[0] for v in values],[19,17,13],'#9998a7',39,'#747286')
        root,_=foot(f'MEDICAL_WALK_CHILD_FOOT_{leg}',0,0,.57,z=39.5)
        linear_pose(root,[(f,*v[0][2][:2],.57,v[1]) for f,v in zip(SAMPLE_FRAMES,values)])
    return set(bpy.data.objects)-before

def patch_advance(root):
    """Replace only the two walking cuts; retain later close-up Bezier handles."""
    from common import P
    saved=[]
    for curve in root.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            if key.co.x>LAST:
                saved.append((curve.data_path,curve.array_index,key.co.x,tuple(key.co),
                              tuple(key.handle_left),tuple(key.handle_right),
                              key.handle_left_type,key.handle_right_type,key.interpolation))
    for frame in SAMPLE_FRAMES:
        x,y,s=advance(frame)
        root.location=P.xy((x,y));root.scale=(s,s,1)
        root.keyframe_insert('location',frame=frame);root.keyframe_insert('scale',frame=frame)
    for curve in root.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            if FIRST<=key.co.x<=LAST:
                key.interpolation='CONSTANT' if key.co.x in [8870,LAST] else 'LINEAR'
    for path,index,frame,co,hl,hr,hlt,hrt,interp in saved:
        curve=root.animation_data.action.fcurves.find(path,index=index)
        key=next(k for k in curve.keyframe_points if k.co.x==frame)
        key.co=co;key.handle_left_type=hlt;key.handle_right_type=hrt
        key.handle_left=hl;key.handle_right=hr;key.interpolation=interp
