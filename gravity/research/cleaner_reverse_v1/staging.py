"""Source-specific39-frame reverse performance on the frozen cleaner asset.

The shaft, bones, coat, head and hands keep constant physical dimensions.
Sparse source anchors author placement; no source pixels are read at runtime.
"""
import math
import bpy
from mathutils import Matrix,Vector,Quaternion
from research import cleaner_character_v1 as cleaner
from research.cleaner_character_v1 import character,head as head_asset
from research.cleaner_corridor_v1 import actor_staging as forward
from research.cleaner_corridor_v1.environment import interpolate
from . import camera

SCALE=1.14
HEAD_SCALE=.5316057182266072
# Candidate canonical correction from visible cap/grip rays in one gesture plane.
# The lowest cap fixes the disclosed initial floor gauge; the pole lifts later.
# Frozen forward2.038m came from an occluded cap. Cross-cut compatibility is open.
SHAFT_LENGTH=1.0659124005141902
SHAFT_RADIUS_SCALE=1.2771670946086593
BODY_YAW=-math.pi/2
KEYS=(8398,8403,8406,8410,8416,8424,8430,8436)
SOURCE={
 8398:dict(head=(786,334,1058,608),tip=(612,658),line=(655,1080),upper=(650,1030),lower=(661,1140),tip_observed=True,grips_observed=False,twist=0.,blink=0.),
 8403:dict(head=(787,334,1058,609),tip=(591,550),line=(627,1060),upper=(612,865),lower=(625,1030),tip_observed=True,grips_observed=False,twist=0.,blink=0.),
 8406:dict(head=(787,333,1062,612),tip=(683,516),line=(676,1060),upper=(677,805),lower=(678,961),tip_observed=True,grips_observed=True,twist=0.,blink=0.),
 8410:dict(head=(786,334,1068,634),tip=(731,511),line=(684,1060),upper=(700,790),lower=(697,940),tip_observed=True,grips_observed=True,twist=0.,blink=0.),
 8416:dict(head=(772,312,1080,630),tip=(714,509),line=(676,1060),upper=(692,802),lower=(684,968),tip_observed=True,grips_observed=True,twist=0.,blink=0.),
 8424:dict(head=(768,306,1080,630),tip=(711,509),line=(676,1060),upper=(691,808),lower=(680,1000),tip_observed=True,grips_observed=True,twist=0.,blink=0.),
 8430:dict(head=(745,336,1056,670),tip=(751,550),line=(748,1070),upper=(750,804),lower=(748,1140),tip_observed=False,grips_observed=False,twist=-.8,blink=0.),
 8436:dict(head=(719,338,1035,670),tip=(748,588),line=(823,1080),upper=(785,832),lower=(832,1140),tip_observed=False,grips_observed=False,twist=-1.18,blink=1.),
}

def bounds(frame,points):
    p=[camera.project(frame,x) for x in points]
    return (min(v[0] for v in p),min(v[1] for v in p),max(v[0] for v in p),max(v[1] for v in p))

def fit_head(frame,cloud,yaw,box):
    rotation=Matrix.Rotation(yaw,3,'Z');offsets=[rotation@p*(SCALE*HEAD_SCALE) for p in cloud]
    o,r,u,f=camera.basis(frame);fl=camera.values(frame)['lens_mm']*1920/36
    guess=camera.plane(frame,((box[0]+box[2])*.5,(box[1]+box[3])*.5),value=-.05)
    co=[Vector((p.dot(r),p.dot(u),p.dot(f))) for p in offsets]
    gc=Vector(((guess-o).dot(r),(guess-o).dot(u),(guess-o).dot(f)))
    top=max(co,key=lambda p:(gc.y+p.y)/(gc.z+p.z));bot=min(co,key=lambda p:(gc.y+p.y)/(gc.z+p.z))
    tt=(540-box[1])/fl;tb=(540-box[3])/fl;a=tt*top.z-top.y;b=tb*bot.z-bot.y
    depth=(a-b)/(tb-tt);vertical=a+tt*depth
    left=min(co,key=lambda p:(gc.x+p.x)/(depth+p.z));right=max(co,key=lambda p:(gc.x+p.x)/(depth+p.z))
    tc=((box[0]+box[2])*.5-960)/fl;dl=depth+left.z;dr=depth+right.z
    horizontal=(2*tc-left.x/dl-right.x/dr)/(1/dl+1/dr)
    centre=o+r*horizontal+u*vertical+f*depth
    actual=bounds(frame,[centre+p for p in offsets])
    return centre,dict(target=list(box),predicted=list(actual),error=[a-b for a,b in zip(actual,box)],method='one_active_native_extrema_solve_no_shape_scaling')

def floor_shaft(frame,tip,pixel_tip,pixel_line,preferred):
    o,a=camera.ray(frame,pixel_tip);_,b=camera.ray(frame,pixel_line);normal=a.cross(b).normalized()
    nn=Vector((normal.x,normal.y));rhs=normal.dot(o)-normal.z*.025
    q=nn*(rhs/nn.length_squared);direction=Vector((-nn.y,nn.x)).normalized();delta=q-Vector((tip.x,tip.y))
    bb=2*delta.dot(direction);cc=delta.length_squared+(.025-tip.z)**2-SHAFT_LENGTH**2;disc=bb*bb-4*cc
    if disc<0:raise RuntimeError('Reverse rigid shaft cannot intersect the physical floor')
    points=[]
    for sign in (-1,1):
        xy=q+direction*((-bb+sign*math.sqrt(disc))*.5);p=Vector((xy.x,xy.y,.025))
        if .01<p.x<3.15:points.append(p)
    if not points:raise RuntimeError('Reverse mop floor endpoint left the real corridor')
    bottom=min(points,key=lambda p:(p-preferred).length_squared)
    return bottom,(tip-bottom).normalized()

def ray_grip(frame,pixel,bottom,axis):
    o,d=camera.ray(frame,pixel);d.normalize();w=bottom-o;c=axis.dot(d)
    return (c*w.dot(d)-w.dot(axis))/(1-c*c)

def pose_target(actor,controls,frame):
    """Frozen fixed-link pose plus a source-observed late L-wrist pronation.

    A rigid rotation of the hand/finger family changes wrist view; no link is
    stretched. The palm centre stays on its actual grip and the elbow is solved
    again with the same two link lengths. Asset geometry remains untouched.
    """
    target=character.skeleton(controls);twist=float(controls.get('wrist_twist_L',0.))
    if twist:
        side='L';old=target['hand_frames'][side];axis=old.col[1]
        new=Quaternion(axis,twist).to_matrix()@old
        grip=target['joints']['grip_L'];wrist_goal=grip-new.col[1]*character.PALM+new.col[2]*.029
        shoulder=target['joints']['shoulder_L']
        elbow,wrist,error=character._solve_two(shoulder,wrist_goal,character.UPPER,character.FORE,shoulder+Vector((-.45,.13,-.18)))
        old_wrist=target['joints']['wrist_L'].copy();rotate=new@old.transposed()
        for name,(a,b,parent) in list(target['bones'].items()):
            if name=='hand.L' or (name.endswith('.L') and name.startswith(('finger','thumb.'))):
                target['bones'][name]=(wrist+rotate@(a-old_wrist),wrist+rotate@(b-old_wrist),parent)
        target['bones']['upper_arm.L']=(shoulder,elbow,'clavicle.L');target['bones']['forearm.L']=(elbow,wrist,'upper_arm.L')
        target['joints']['wrist_L']=wrist;target['joints']['elbow_L']=elbow;target['hand_frames']['L']=new;target['wrist_clamp_errors_m']['L']=error
    rig=actor['rig'];matrices={}
    for name,(a,b,parent) in target['bones'].items():
        rest=rig.data.bones[name];old=(rest.tail_local-rest.head_local).normalized();new=(b-a).normalized()
        rotation=old.rotation_difference(new)@rest.matrix_local.to_quaternion()
        if name.startswith(('hand.','finger','thumb.')):
            side=name[-1];old_frame=character._frame(old,actor['rest']['hand_frames'][side].col[0]);new_frame=character._frame(new,target['hand_frames'][side].col[0])
            rotation=(new_frame@old_frame.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
        mat=rotation.to_matrix().to_4x4();mat.translation=a;matrices[name]=mat
        kw={'parent_matrix':matrices[parent],'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {}
        pb=rig.pose.bones[name];pb.matrix_basis=rest.convert_local_to_pose(mat,rest.matrix_local,invert=True,**kw)
        for path in ('location','rotation_quaternion','scale'):pb.keyframe_insert(path,frame=frame)
    head=actor['head'];head['root'].location=target['joints']['head'];head['root'].rotation_euler=(0,0,0)
    head_asset.set_head_view(head,yaw=controls['head_yaw'],pitch=controls.get('head_pitch',0.),frame=frame)
    head_asset.set_expression(head,blink=controls['blink'],frame=frame)
    mop=actor['mop_root'];mop.location=target['mop_bottom'];mop.rotation_mode='QUATERNION';mop.rotation_quaternion=Vector((0,0,1)).rotation_difference(target['mop_axis'])
    for obj in (head['root'],mop):
        obj.keyframe_insert('location',frame=frame);obj.keyframe_insert('rotation_quaternion' if obj==mop else 'rotation_euler',frame=frame)
    bpy.context.view_layer.update();actor['joints']=target['joints']
    return {'wrist_clamps_m':target['wrist_clamp_errors_m'],
        'max_link_error_m':max(abs((rig.pose.bones[n].tail-rig.pose.bones[n].head).length-actor['rest_lengths'][n]) for n in target['bones']),
        'max_joint_error_m':max((rig.pose.bones[n].head-a).length for n,(a,b,p) in target['bones'].items()),
        'contact_pass':False}

def build_source_grip(actor):
    """Fixed black/gold grip on the rigid shaft; native curved surface marks."""
    from research.mountain_landscape_v1.geometry import Mesh
    collection=actor['collection'];parent=actor['mop_root']
    black=head_asset._flat('Reverse worn black handle wrap','232228')
    gold=head_asset._flat('Reverse ochre handle grip spots','b4a469')
    mesh=Mesh();segments=48;r=.013
    for z in (.98,1.384,1.397):
        for i in range(segments):
            a=i*math.tau/segments;mesh.vertex((r*math.cos(a),r*math.sin(a),z))
    for row in range(2):
        for i in range(segments):
            a=row*segments+i;b=row*segments+(i+1)%segments
            mesh.faces.append((a,b,b+segments,a+segments));mesh.materials.append(0)
    mesh.faces.append(tuple(2*segments+i for i in range(segments)));mesh.materials.append(0)
    grip=mesh.object('Cleaner reverse source black grip sleeve',collection,[black]);grip.parent=parent
    actor['parts']['mop'].append(grip)
    for index in range(8):
        z=1.382-index*.052;mark=Mesh();n=40;center=(0,-.01335,z)
        for j in range(n):
            a=j*math.tau/n;b=(j+1)*math.tau/n
            def point(t):
                theta=-math.pi/2+.85*math.cos(t)
                return (.01335*math.cos(theta),.01335*math.sin(theta),z+.021*math.sin(t))
            mark.face([center,point(a),point(b)])
        obj=mark.object('Cleaner reverse handle ochre oval '+str(index),collection,[gold]);obj.parent=parent;obj['surface_owner']=grip.name
        actor['parts']['mop'].append(obj)


def build_and_bake(scene,state):
    actor=cleaner.build(scene,scale=SCALE,head_radius=.22);cloud=forward._cloud(actor)
    actor['root'].rotation_euler=(0,0,BODY_YAW);actor['head']['root'].scale=(HEAD_SCALE,)*3
    actor['mop_root'].scale=(SHAFT_RADIUS_SCALE,SHAFT_RADIUS_SCALE,SHAFT_LENGTH/(1.4*SCALE));actor['shaft_world_length_m']=SHAFT_LENGTH
    build_source_grip(actor)
    body=Matrix.Rotation(BODY_YAW,3,'Z');head_rows=[];bottom_rows=[];axis_rows=[];upper_rows=[];lower_rows=[];twist_rows=[];key_states={}
    previous=Vector((1.8,2.2,.025))
    for f in KEYS:
        s=SOURCE[f];yaw=BODY_YAW-.10
        centre,fit=fit_head(f,cloud,yaw,s['head']);tip=camera.plane(f,s['tip'],value=.025)
        lower_point=camera.plane(f,s['line'],value=.025);axis=(tip-lower_point).normalized()
        bottom=tip-axis*SHAFT_LENGTH
        if bottom.z<.024:raise RuntimeError('Canonical source gesture crosses floor')
        previous=bottom
        high=ray_grip(f,s['upper'],bottom,axis);low=ray_grip(f,s['lower'],bottom,axis)
        head_rows.append([f,*centre]);bottom_rows.append([f,*bottom]);axis_rows.append([f,*axis]);upper_rows.append([f,high]);lower_rows.append([f,low]);twist_rows.append([f,s['twist']])
        key_states[str(f)]={'source':s,'head_fit':fit,'head_center_world':list(centre),'mop_top_world':list(tip),'mop_bottom_world':list(bottom),'grip_along_shaft_m':[high,low]}
    rows=[]
    for f in camera.FRAMES:
        scene.frame_set(f);camera.set_frame(state,f)
        centre=Vector(interpolate(head_rows,f));raw_cos=(centre.z/SCALE-.73)/.75;cos=max(.25,min(.998,raw_cos));lean=math.acos(cos)
        local_head=Vector((0,-math.sin(lean)*.75,.73+math.cos(lean)*.75));root=actor['root'];root.location=centre-body@local_head*SCALE
        root.rotation_euler=(0,0,BODY_YAW);root.scale=(SCALE,)*3;bpy.context.view_layer.update()
        bottom=Vector(interpolate(bottom_rows,f));axis=Vector(interpolate(axis_rows,f)).normalized()
        controls=dict(lean=lean,mop_bottom=list(root.matrix_world.inverted()@bottom),mop_direction=list(body.transposed()@axis),
            grip=1.,grip_lower=interpolate(upper_rows,f)[0]/SCALE,grip_upper=interpolate(lower_rows,f)[0]/SCALE,
            head_yaw=-.10,head_pitch=0.,blink=1. if f>=8434 else 0.,wrist_twist_L=interpolate(twist_rows,f)[0])
        # Disclosed grasp targets may move along the fixed shaft
        # into the analytic reachable interval, never changing bone lengths.
        adjustments={}
        for side,key in (('L','grip_lower'),('R','grip_upper')):
            controls[key],adjustments[side]=forward._reachable_height(actor,controls,side,controls[key]*SCALE,root.matrix_world)
        pose=pose_target(actor,controls,f)
        for path in ('location','rotation_euler','scale'):root.keyframe_insert(path,frame=f)
        bpy.context.view_layer.update();upper=actor['mop_root'].matrix_world@Vector((0,0,1.4));actual_bottom=actor['mop_root'].matrix_world.translation.copy()
        row={'frame':f,'pose':pose,'controls':controls,'grip_adjustments':adjustments,'root_world':list(root.location),'head_center_world':list(centre),
            'floor_cosine_clamped':raw_cos!=cos,'mop_world_length_m':(upper-actual_bottom).length,'mop_floor_z':actual_bottom.z,
            'mop_top_world':list(upper),'mop_tip_projected':list(camera.project(f,upper)),'mop_glass_signed_distance_m':upper.x-state['world_window']['plane_x']}
        if f in KEYS:
            actual=[];graph=bpy.context.evaluated_depsgraph_get()
            for obj in actor['head']['objects']:
                if obj.hide_render or obj.type not in ('MESH','CURVE'):continue
                ev=obj.evaluated_get(graph);mesh=ev.to_mesh();actual.extend(ev.matrix_world@v.co for v in mesh.vertices);ev.to_mesh_clear()
            box=bounds(f,actual);row['head_actual_bounds']=list(box);row['head_bounds_error']=[a-b for a,b in zip(box,SOURCE[f]['head'])]
            row['grip_source_errors']={}
            for side,label in (('L','upper'),('R','lower')):
                p=camera.project(f,root.matrix_world@actor['joints']['grip_'+side]);row['grip_source_errors'][side]=[a-b for a,b in zip(p,SOURCE[f][label])]
        rows.append(row)
    return actor,dict(source_keys=key_states,frames=rows,uniform_actor_scale=SCALE,constant_head_scale=HEAD_SCALE,
        constant_shaft_length_m=SHAFT_LENGTH,max_bone_length_error=max(r['pose']['max_link_error_m'] for r in rows),
        maximum_wrist_clamp_m=max(max(r['pose']['wrist_clamps_m'].values()) for r in rows),
        maximum_head_bounds_residual_px=max(abs(v) for r in rows for v in r.get('head_bounds_error',[])),
        source_pose_recovered=False,G1=False,G2=False,G3=False)
