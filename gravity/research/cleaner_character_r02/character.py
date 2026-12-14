"""Reusable V1 elderly cleaner with a fixed-link native rig and work coat.

No source images, frame textures, AI assets or local render code. Root/stage
placement is configurable. Pose controls solve limbs analytically with the
existing V1 two-link IK helper; fingers curl by rotation, never link scaling.
"""
from __future__ import annotations
from collections import OrderedDict
import math
import bpy
from mathutils import Matrix,Vector
from volumetric.character import _solve_two,_frame_basis
from volumetric.materials import add_outline
from . import head as head_asset

VERSION='GRAVITY_V1_REUSABLE_ELDERLY_CLEANER_R02'
UPPER=.335
FORE=.295
PALM=.075
FINGER_LENGTHS=((.032,.024,.019),(.037,.027,.021),(.034,.025,.020),(.028,.022,.018))
MCP_X=(-.028,-.009,.011,.029)


def _frame(direction,across):
    return _frame_basis(Vector(direction).normalized(),Vector(across).normalized())


def skeleton(controls=None):
    c=dict(controls or {});lean=float(c.get('lean',.18))
    pelvis=Vector((0,0,.73));spine=Vector((0,-math.sin(lean),math.cos(lean)))
    chest=pelvis+spine*.465;head_center=chest+spine*.285
    bones=OrderedDict();bones['pelvis']=(pelvis-Vector((0,0,.10)),pelvis,None)
    bones['chest']=(pelvis,chest,'pelvis');bones['neck']=(chest,head_center,'chest')
    joints={'pelvis':pelvis,'chest':chest,'head':head_center};clamps={};hand_frames={}
    mop_bottom=Vector(c.get('mop_bottom',(-.15,-.40,.025)))
    mop_axis=Vector(c.get('mop_direction',(0,0,1))).normalized()
    tangent=mop_axis.cross(Vector((0,-1,0)))
    if tangent.length<.001:tangent=mop_axis.cross(Vector((1,0,0)))
    tangent.normalize()
    grip=float(c.get('grip',1.));grip=max(0.,min(1.,grip))
    for side,sign in (('L',-1.),('R',1.)):
        shoulder=chest+Vector((sign*.205,0,.018))
        bones['clavicle.'+side]=(chest,shoulder,'chest')
        height=float(c.get('grip_lower' if side=='L' else 'grip_upper',.82 if side=='L' else 1.08))
        target=mop_bottom+mop_axis*height
        forward=tangent*(-sign);across=mop_axis
        basis=_frame(forward,across)
        wrist_goal=target-forward*PALM+basis.col[2]*.029
        elbow,wrist,error=_solve_two(shoulder,wrist_goal,UPPER,FORE,
            shoulder+Vector((sign*.45,.13,-.18)))
        clamps[side]=error
        bones['upper_arm.'+side]=(shoulder,elbow,'clavicle.'+side)
        bones['forearm.'+side]=(elbow,wrist,'upper_arm.'+side)
        bones['hand.'+side]=(wrist,wrist+forward*PALM,'forearm.'+side)
        hand_frames[side]=basis
        joints.update({'shoulder_'+side:shoulder,'elbow_'+side:elbow,'wrist_'+side:wrist,'grip_'+side:target})
        for digit,(across_offset,lengths) in enumerate(zip(MCP_X,FINGER_LENGTHS),1):
            pos=wrist+basis @ Vector((across_offset,PALM,0))
            angle=math.pi/2;parent='hand.'+side
            for joint,length in enumerate(lengths,1):
                # A fixed-radius tangent-family curl: solve each desired
                # direction, then interpolate its angle with the open pose.
                next_angle=angle-2*math.asin(length/(2*.029))
                delta=Vector((0,.029*(math.cos(next_angle)-math.cos(angle)),
                              .029*(math.sin(next_angle)-math.sin(angle))))
                bend=math.atan2(delta.z,delta.y)*grip
                endpoint=pos+basis @ Vector((0,length*math.cos(bend),length*math.sin(bend)))
                name=f'finger{digit}.{joint}.{side}'
                bones[name]=(pos,endpoint,parent);parent=name;pos=endpoint;angle=next_angle
        pos=wrist+basis @ Vector((sign*.036,.025,-.004))
        thumb_directions=(Vector((-sign*.65,.55,-.52)).normalized(),Vector((-sign*.45,.72,-.53)).normalized())
        parent='hand.'+side
        for j,(length,direction) in enumerate(zip((.036,.029),thumb_directions),1):
            endpoint=pos+basis @ (direction*length)
            name=f'thumb.{j}.{side}';bones[name]=(pos,endpoint,parent);parent=name;pos=endpoint
        hip=pelvis+Vector((sign*.085,0,0));ankle_goal=Vector((sign*.11,-.035,.075))
        knee,ankle,error=_solve_two(hip,ankle_goal,.355,.335,hip+Vector((0,-.4,-.25)))
        bones['thigh.'+side]=(hip,knee,'pelvis');bones['shin.'+side]=(knee,ankle,'thigh.'+side)
        bones['foot.'+side]=(ankle,ankle+Vector((0,-.17,-.025)),'shin.'+side)
        joints.update({'hip_'+side:hip,'knee_'+side:knee,'ankle_'+side:ankle})
    return {'bones':bones,'joints':joints,'hand_frames':hand_frames,'wrist_clamp_errors_m':clamps,
        'mop_bottom':mop_bottom,'mop_axis':mop_axis,'controls':c,'lean':lean}


def _rig(collection,root,bones):
    data=bpy.data.armatures.new('Cleaner fixed-link skeleton')
    rig=bpy.data.objects.new('Cleaner fixed-link rig',data);collection.objects.link(rig);rig.parent=root
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(a,b,parent) in bones.items():
        bone=data.edit_bones.new(name);bone.head=a;bone.tail=b
        if parent:bone.parent=data.edit_bones[parent]
        bone.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    for pb in rig.pose.bones:pb.rotation_mode='QUATERNION'
    rig['gravity_cleaner_owner']=VERSION;rig['gravity_fixed_link_lengths']=True
    return rig


def _bound_mesh(name,verts,faces,weights,material,rig,collection,outline=.0025):
    data=bpy.data.meshes.new(name+'_mesh');data.from_pydata(verts,[],faces);data.update()
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);obj.parent=rig
    data.materials.append(material)
    groups={name:obj.vertex_groups.new(name=name) for name in set(k for row in weights for k in row)}
    for index,row in enumerate(weights):
        for bone,weight in row.items():groups[bone].add([index],weight,'REPLACE')
    modifier=obj.modifiers.new('Native fixed-link cleaner deformation','ARMATURE');modifier.object=rig
    modifier.use_deform_preserve_volume=False
    for face in data.polygons:face.use_smooth=True
    obj['gravity_cleaner_owner']=VERSION;obj['gravity_reference_image_inputs']=0
    objects=[obj]
    if outline:objects.append(add_outline(obj,outline))
    return objects


def _tube_arrays(points,radii,owners,preferred_x,segments=16):
    vertices=[];faces=[];weights=[]
    for j,(point,radius,weight) in enumerate(zip(points,radii,owners)):
        direction=points[min(j+1,len(points)-1)]-points[max(j-1,0)]
        basis=_frame(direction,preferred_x)
        for i in range(segments):
            theta=2*math.pi*i/segments
            vertices.append(tuple(point+basis @ Vector((radius*math.cos(theta),0,radius*math.sin(theta)))))
            weights.append(weight)
        if j:
            for i in range(segments):
                a=(j-1)*segments+i;b=(j-1)*segments+(i+1)%segments
                faces.append((a,a+segments,b+segments,b))
    faces.append(tuple(reversed(range(segments))))
    faces.append(tuple((len(points)-1)*segments+i for i in range(segments)))
    return vertices,faces,weights


def _coat_torso(rest,rig,collection,material):
    joints=rest['joints'];pelvis=joints['pelvis'];chest=joints['chest']
    vertices=[];faces=[];weights=[];segments=48
    sections=[(.36,.185,.130),(.49,.190,.130),(.65,.160,.120),(.78,.145,.115),
              (.94,.158,.130),(1.08,.190,.140),(1.19,.210,.150),(1.25,.170,.130),
              (1.32,.100,.100),(1.35,.065,.070)]
    for j,(z,rx,ry) in enumerate(sections):
        centre_y=-max(0.,z-.73)*math.tan(rest['lean'])
        for i in range(segments):
            theta=2*math.pi*i/segments
            vertices.append((rx*math.cos(theta),centre_y+ry*math.sin(theta),z))
            t=max(0.,min(1.,(z-.74)/.25));weights.append({'pelvis':1-t,'chest':t})
        if j:
            for i in range(segments):
                a=(j-1)*segments+i;b=(j-1)*segments+(i+1)%segments
                faces.append((a,b,b+segments,a+segments))
    faces.extend((tuple(reversed(range(segments))),tuple((len(sections)-1)*segments+i for i in range(segments))))
    objects=_bound_mesh('Cleaner R02 tapered coat connected back yoke',vertices,faces,weights,material,rig,collection,.0034)
    shade=head_asset._flat('Cleaner R02 coat authored back mass','17151f');obj=objects[0];obj.data.materials.append(shade)
    for face in obj.data.polygons:
        c=sum((obj.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
        centre_y=-max(0.,c.z-.73)*math.tan(rest['lean'])
        if c.y-centre_y>-.016:face.material_index=1
    return objects


def _coat_detail(name,coords,material,rig,collection,bone='chest',outline=.0015):
    # These are actual shallow, bent cloth panels, not screen-space sheets.
    triangles=[(0,i,i+1) for i in range(1,len(coords)-1)]
    return _bound_mesh(name,coords,triangles,[{bone:1.} for p in coords],material,rig,collection,outline)


def _sleeve(side,rest,rig,collection,material):
    upper='upper_arm.'+side;fore='forearm.'+side
    shoulder,elbow,_=rest['bones'][upper];_,wrist,_=rest['bones'][fore]
    points=[];radii=[];weights=[]
    for j in range(11):
        t=j/10.;points.append(shoulder.lerp(elbow,t));radii.append(.064-.016*t)
        weights.append({upper:1.})
    weights[-1]={upper:.5,fore:.5}
    for j in range(1,12):
        t=j/11.;points.append(elbow.lerp(wrist,t));radii.append(.050-.014*t)
        weights.append({fore:1.})
    verts,faces,owners=_tube_arrays(points,radii,weights,(1,0,0),24)
    # Cross sections keep the existing fixed limb axes, with a bounded
    # flatter cloth surface and a painted near/back shadow mass.
    for j,centre in enumerate(points):
        for i in range(24):
            q=Vector(verts[j*24+i])-centre
            q.x*=.86
            verts[j*24+i]=tuple(centre+q)
    objects=_bound_mesh('Cleaner R02 tapered cloth sleeve '+side,verts,faces,owners,material,rig,collection,.003)
    obj=objects[0];shade=head_asset._flat('Cleaner R02 sleeve back mass '+side,'17151f');obj.data.materials.append(shade)
    for face in obj.data.polygons:
        ring=min(len(points)-1,min(face.vertices)//24)
        c=sum((obj.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
        if c.y-points[ring].y>.009:face.material_index=1
    return objects


def _hand(side,rest,rig,collection,skin,patch,ink):
    wrist=rest['joints']['wrist_'+side];basis=rest['hand_frames'][side]
    vertices=[];faces=[];weights=[];segments=24
    for j,(y,rx,rz) in enumerate(((0,.022,.011),(.015,.032,.013),(.035,.038,.014),(.055,.039,.013),(.073,.034,.010))):
        for i in range(segments):
            theta=2*math.pi*i/segments
            vertices.append(tuple(wrist+basis @ Vector((rx*math.cos(theta),y,rz*math.sin(theta)))))
            weights.append({'hand.'+side:1.})
        if j:
            for i in range(segments):
                a=(j-1)*segments+i;b=(j-1)*segments+(i+1)%segments;faces.append((a,a+segments,b+segments,b))
    faces.extend((tuple(reversed(range(segments))),tuple(4*segments+i for i in range(segments))))
    for digit in range(1,5):
        points=[];radii=[];owners=[]
        for joint in range(1,4):
            name=f'finger{digit}.{joint}.{side}';a,b,_=rest['bones'][name]
            for step in range(0 if joint==1 else 1,6):
                t=step/5.;points.append(a.lerp(b,t));radii.append((.0088-.0007*(digit==4))*(1.-.13*((joint-1+t)/3.)))
                owners.append({name:1.})
        points.append(points[-1]+(points[-1]-points[-2]).normalized()*.005);radii.append(.003);owners.append(owners[-1])
        vv,ff,ww=_tube_arrays(points,radii,owners,basis.col[0],14);offset=len(vertices)
        vertices.extend(vv);faces.extend(tuple(i+offset for i in f) for f in ff);weights.extend(ww)
    points=[];radii=[];owners=[]
    for joint in (1,2):
        name=f'thumb.{joint}.{side}';a,b,_=rest['bones'][name]
        for step in range(0 if joint==1 else 1,6):
            t=step/5.;points.append(a.lerp(b,t));radii.append(.011-.002*(joint-1+t));owners.append({name:1.})
    vv,ff,ww=_tube_arrays(points,radii,owners,basis.col[0],16);offset=len(vertices)
    vertices.extend(vv);faces.extend(tuple(i+offset for i in f) for f in ff);weights.extend(ww)
    objects=_bound_mesh('Cleaner anatomical palm fingers thumb '+side,vertices,faces,weights,skin,rig,collection,.0013)
    for digit in range(1,5):
        name=f'finger{digit}.3.{side}';a,b,_=rest['bones'][name]
        frame=_frame(b-a,basis.col[0]);center=a.lerp(b,.6)
        coords=[]
        for i in range(20):
            angle=2*math.pi*i/20
            coords.append(tuple(center+frame @ Vector((.0058*math.cos(angle),.0075*math.sin(angle),-.0075))))
        objects+=_coat_detail('Cleaner small curved nail '+side+str(digit),coords,patch,rig,collection,name,.0005)
    return objects


def _attach_curve(name,points,mat,rig,collection,bone,radius=.0008):
    # Convert a real native curve to a skinned mesh so it follows the same
    # articulation as its cloth/palm owner after save and reopen.
    obj=head_asset._curve(name,points,mat,collection,None,radius)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    bpy.ops.object.convert(target='MESH');obj=bpy.context.object;obj.select_set(False)
    obj.parent=rig;group=obj.vertex_groups.new(name=bone);group.add(list(range(len(obj.data.vertices))),1.,'REPLACE')
    modifier=obj.modifiers.new('Detail fixed native owner','ARMATURE');modifier.object=rig
    return obj


def _sewn_patch(name,a,b,position,width,length,radius,normal,material,stitch,ink,rig,collection,bone,ragged=False):
    direction=(b-a).normalized();basis=_frame(direction,direction.cross(Vector(normal)))
    center=a.lerp(b,position)
    def point(x,y,extra=0.):
        return center+basis @ Vector((x,y,math.sqrt(max(.00002,radius*radius-x*x))+.0012+extra))
    vertices=[];faces=[];rows=6;columns=6
    for j in range(rows+1):
        for i in range(columns+1):
            x=width*(2*i/columns-1);y=length*(2*j/rows-1)
            if ragged and j==rows:y+=.0035*(1 if i%2 else -1)
            vertices.append(tuple(point(x,y)))
            if i and j:
                q=j*(columns+1)+i;faces.append((q-columns-2,q-columns-1,q,q-1))
    objects=_bound_mesh(name,vertices,faces,[{bone:1.} for p in vertices],material,rig,collection,0.)
    border=[point(-width,-length,.0003),point(width,-length,.0003),point(width,length,.0003),
            point(-width,length,.0003),point(-width,-length,.0003)]
    objects.append(_attach_curve(name+' narrow sewn border',border,ink,rig,collection,bone,.00065))
    for i in range(7):
        y=length*(-.88+1.76*i/6)
        for side in (-1,1):
            objects.append(_attach_curve(name+' side stitch',[point(side*width*.90,y,.0007),
                point(side*(width+.004),y+.001,.0007)],stitch,rig,collection,bone,.0007))
    for i in range(5):
        x=width*(-.82+1.64*i/4)
        for side in (-1,1):
            objects.append(_attach_curve(name+' edge stitch',[point(x,side*length*.91,.0007),
                point(x+.001,side*(length+.004),.0007)],stitch,rig,collection,bone,.0007))
    return objects


def build(scene,collection=None,root_transform=None,scale=1.,head_radius=.22):
    if collection is None:
        collection=bpy.data.collections.new('Reusable elderly cleaner');scene.collection.children.link(collection)
    root=head_asset._empty('Cleaner actor placement',collection)
    if root_transform is not None:root.matrix_world=Matrix(root_transform)
    root.scale=tuple(v*float(scale) for v in root.scale)
    rest=skeleton();rig=_rig(collection,root,rest['bones'])
    head=head_asset.build_head(scene,collection,radius=head_radius)
    head['root'].parent=root;head['root'].location=rest['joints']['head']
    head['root']['gravity_joint_owner']='neck.tail via fixed-link pose API'
    materials=head['materials'];ink=head_asset._flat('Cleaner coat seam ink','383129')
    patch=head_asset._flat('Cleaner ochre elbow patch','938551')
    wrist_patch=head_asset._flat('Cleaner faded green cuff repair','a6a881')
    shoulder_patch=head_asset._flat('Cleaner dark blue shoulder repair','293142')
    stitch=head_asset._flat('Cleaner pale patch stitches','bac9b1')
    dark=head_asset._flat('Cleaner dark turtleneck','302e3c')
    inset=head_asset._flat('Cleaner blue undershirt','394658')
    nails=head_asset._flat('Cleaner muted nail keratin','c6b98f')
    parts={'coat':[],'sleeves':[],'hands':[],'details':[],'legs':[],'head':head['objects']}
    parts['coat']+=_coat_torso(rest,rig,collection,materials['coat'])
    # The collar is built after the head-size gauge is available. Its top
    # buries into the scaled jaw, instead of ending in an exposed flat cap.
    cy=-.47*math.tan(rest['lean'])
    parts['details']+=_coat_detail('Cleaner blue shirt V',[(-.115,cy-.13,1.19),(.115,cy-.13,1.19),(0,cy-.145,1.01)],inset,rig,collection)
    for side,sign in (('L',-1.),('R',1.)):
        parts['sleeves']+=_sleeve(side,rest,rig,collection,materials['coat'])
        parts['hands']+=_hand(side,rest,rig,collection,materials['skin'],nails,ink)
        coords=[(sign*.16,cy-.125,1.25),(sign*.10,cy-.15,1.17),(-sign*.018,cy-.159,1.035),
                (-sign*.015,cy-.16,.92),(sign*.094,cy-.153,1.045),(sign*.20,cy-.12,1.21)]
        parts['details']+=_coat_detail('Cleaner overlapping coat lapel '+side,coords,materials['coat'],rig,collection)
        # Distinct repairs are observed in the source: a large ochre near
        # elbow patch, a smaller frayed pale cuff repair and a blue shoulder
        # repair. They follow cylindrical cloth support and actual bones.
        bone='forearm.'+side;a,b,_=rest['bones'][bone]
        t=.40 if side=='R' else .83
        parts['details']+=_sewn_patch('Cleaner '+('ochre elbow' if side=='R' else 'frayed cuff')+' repair',
            a,b,t,.030 if side=='R' else .027,.047 if side=='R' else .031,.050-.014*t,
            (0,-1,0),patch if side=='R' else wrist_patch,stitch,ink,rig,collection,bone,side=='L')
        if side=='R':
            ua,ub,_=rest['bones']['upper_arm.R']
            parts['details']+=_sewn_patch('Cleaner blue outer shoulder repair',ua,ub,.24,.020,.039,.059,
                (1,0,0),shoulder_patch,stitch,ink,rig,collection,'upper_arm.R')
        hip=rest['joints']['hip_'+side];knee=rest['joints']['knee_'+side];ankle=rest['joints']['ankle_'+side]
        vv,ff,ww=_tube_arrays([hip,knee,ankle],[.070,.052,.045],[{'thigh.'+side:1.},{'thigh.'+side:.5,'shin.'+side:.5},{'shin.'+side:1.}],(1,0,0),20)
        parts['legs']+=_bound_mesh('Cleaner trouser leg '+side,vv,ff,ww,dark,rig,collection,.002)
        shoe,items=head_asset._ellipsoid('Cleaner worn low shoe '+side,tuple(ankle+Vector((0,-.065,-.035))),(.065,.14,.040),dark,collection,None,.002,32,16)
        for obj in items:
            obj.parent=rig;g=obj.vertex_groups.new(name='foot.'+side);g.add(list(range(len(obj.data.vertices))),1.,'REPLACE')
            mod=obj.modifiers.new('Fixed foot attachment','ARMATURE');mod.object=rig
        parts['legs']+=items
        px=sign*.125
        parts['details']+=_coat_detail('Cleaner sewn pocket '+side,[(px-.043,-.13,.66),(px+.043,-.13,.66),(px+.043,-.135,.61),(px-.043,-.135,.61)],materials['coat'],rig,collection,'pelvis')
    for z in (.91,.78,.65,.53):
        cy=-max(0.,z-.73)*math.tan(rest['lean'])
        obj,items=head_asset._ellipsoid('Cleaner coat button',(0,cy-.137,z),(.009,.004,.009),ink,collection,None,.0005,20,12)
        for o in items:
            o.parent=rig;g=o.vertex_groups.new(name='chest' if z>.8 else 'pelvis');g.add(list(range(len(o.data.vertices))),1.,'REPLACE')
            mod=o.modifiers.new('Native coat button owner','ARMATURE');mod.object=rig
        parts['details']+=items
    mop_root=head_asset._empty('Cleaner mop placement',collection,root)
    from . import props
    parts['mop']=props.build_mop(collection,mop_root)
    state={'version':VERSION,'root':root,'rig':rig,'joints':rest['joints'],'parts':parts,'head':head,
        'rest':rest,'collection':collection,'mop_root':mop_root,'mop':parts['mop'],
        'rest_lengths':{name:(b-a).length for name,(a,b,parent) in rest['bones'].items()},
        'reference_image_inputs':0,'G1':False,'G2':False,'G3':False}
    configure_head_scale(state,1.)
    pose(state,{})
    return state


def configure_head_scale(state,scale):
    """Rebuild only collar support for one constant head-size gauge.

    Fixed neck/body links never change. Call after a stage changes head.root
    scale, before animation is baked. End caps are buried in skull and coat.
    """
    for obj in state.get('neck_objects',[]):
        if obj in state['parts']['coat']:state['parts']['coat'].remove(obj)
        bpy.data.objects.remove(obj,do_unlink=True)
    state['head']['root'].scale=(float(scale),)*3
    rest=state['rest'];rig=state['rig'];collection=state['collection']
    a=rest['joints']['chest'];b=rest['joints']['head'];axis=(b-a).normalized();length=(b-a).length
    radius=state['head']['radius']*scale
    top=length-radius*.48
    distances=(.008,.035,top*.52,top*.80,top)
    radii=(.060,.058,.054,.048,.044)
    points=[a+axis*d for d in distances]
    vv,ff,ww=_tube_arrays(points,radii,[{'neck':1.}]*len(points),(1,0,0),48)
    dark=head_asset._flat('Cleaner R02 rounded neck dark cloth','302a37')
    objects=_bound_mesh('Cleaner R02 jaw-tucked rounded collar',vv,ff,ww,dark,rig,collection,.002)
    front=Vector((0,-1,0));front=(front-axis*front.dot(axis)).normalized();side=axis.cross(front)
    verts=[];faces=[];rows=18;cols=8
    for j in range(rows+1):
        t=j/rows;d=.040+(top-.018-.040)*t;r=.058+(.044-.058)*(d-.035)/(top-.035)
        half=.26*math.sqrt(max(.015,math.sin(math.pi*t)))
        for i in range(cols+1):
            angle=-half+2*half*i/cols
            verts.append(tuple(a+axis*d+(front*math.cos(angle)+side*math.sin(angle))*(r+.0008)))
            if i and j:
                q=j*(cols+1)+i;faces.append((q-cols-2,q-cols-1,q,q-1))
    light=head_asset._flat('Cleaner R02 narrow collar front lining','c1b184')
    objects+=_bound_mesh('Cleaner R02 curved collar front lining',verts,faces,[{'neck':1.}]*len(verts),light,rig,collection,0.)
    state['parts']['coat']+=objects;state['neck_objects']=objects
    state['neck_support']={'head_constant_scale':float(scale),'scaled_head_radius_local':radius,
                           'neck_link_length_local':length,'collar_top_distance_local':top,
                           'collar_top_jaw_overlap_margin_local':radius*.52,
                           'upper_cap_intended_inside_scaled_skull':True,'visual_contact_pass':False}
    return state['neck_support']


def pose(state,controls=None,frame=None):
    target=skeleton(controls);rig=state['rig'];matrices={}
    for name,(a,b,parent) in target['bones'].items():
        rest=rig.data.bones[name];old=(rest.tail_local-rest.head_local).normalized();new=(b-a).normalized()
        rotation=old.rotation_difference(new) @ rest.matrix_local.to_quaternion()
        if name.startswith(('hand.','finger','thumb.')):
            side=name[-1];old_frame=_frame(old,state['rest']['hand_frames'][side].col[0])
            new_frame=_frame(new,target['hand_frames'][side].col[0])
            rotation=(new_frame @ old_frame.transposed()).to_quaternion() @ rest.matrix_local.to_quaternion()
        matrix=rotation.to_matrix().to_4x4();matrix.translation=a;matrices[name]=matrix
        kw={'parent_matrix':matrices[parent],'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {}
        rig.pose.bones[name].matrix_basis=rest.convert_local_to_pose(matrix,rest.matrix_local,invert=True,**kw)
        if frame is not None:
            pb=rig.pose.bones[name]
            pb.keyframe_insert('location',frame=frame);pb.keyframe_insert('rotation_quaternion',frame=frame)
            pb.keyframe_insert('scale',frame=frame)
    state['head']['root'].location=target['joints']['head']
    state['head']['root'].rotation_euler.x=target['lean']*.45
    c=target['controls']
    head_asset.set_head_view(state['head'],view=c.get('head_view','front'),yaw=c.get('head_yaw'),
        pitch=float(c.get('head_pitch',0.)),roll=float(c.get('head_roll',0.)),frame=frame)
    head_asset.set_expression(state['head'],blink=float(c.get('blink',0.)),frame=frame)
    state['mop_root'].location=target['mop_bottom']
    state['mop_root'].rotation_mode='QUATERNION'
    state['mop_root'].rotation_quaternion=Vector((0,0,1)).rotation_difference(target['mop_axis'])
    if frame is not None:
        for obj in (state['head']['root'],state['mop_root']):
            obj.keyframe_insert('location',frame=frame)
            obj.keyframe_insert('rotation_quaternion' if obj.rotation_mode=='QUATERNION' else 'rotation_euler',frame=frame)
    bpy.context.view_layer.update()
    maximum_head_error=max((rig.pose.bones[n].head-a).length for n,(a,b,p) in target['bones'].items())
    maximum_length_error=max(abs((rig.pose.bones[n].tail-rig.pose.bones[n].head).length-state['rest_lengths'][n]) for n in target['bones'])
    state['joints']=target['joints']
    return {'frame':frame,'maximum_bone_head_error_m':maximum_head_error,
        'maximum_link_length_error_m':maximum_length_error,'wrist_clamp_errors_m':target['wrist_clamp_errors_m'],
        'hand_palm_scaling':False,'contact_gate_pass':False,'visual_gate_pass':False}
