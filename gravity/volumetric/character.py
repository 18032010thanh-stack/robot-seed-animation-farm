"""Gravity V1 volumetric actor candidate, not a visually approved character.

Blender 4.3.2. X is horizontal, Y depth, Z up; actor front is -Y. Meshes
are closed/lofted volumes and retain their topology while an armature poses.
The measured rise landmarks/timing below are transcribed from V1
character_native.py at 66919c6. They are 2D fitting targets, not measured 3D
anatomy. Depth, proportions and cup/orbit blocking are explicitly candidates.

No reference images, generated images, foreign model or external rig is used.
Root owns materials, outline creation, cameras, renders and visual review.
"""
from __future__ import annotations

import math
from collections import OrderedDict

import bpy
from mathutils import Matrix, Quaternion, Vector


VERSION = "gravity_v1_volume_actor_candidate_1"
HEAD_RADIUS = .57
_EPS = 1.e-8
_LOAD = (
    (8098,0,0,0,0,0),(8099,5.25,4.5,-1.5,4.5,5),
    (8100,5.5,5,-1,5,4.5),(8101,4.25,3.5,-1,3,2.5),
    (8102,3.25,2.5,-.5,2.5,2.5),(8103,3.5,3,-1,2.5,3),
    (8104,4,3.5,-1.5,3,3),(8105,3.75,3.5,-1.5,3,2.5),
    (8106,1,1,-1,.5,1),(8107,.5,0,-1,-.5,.5),
    (8108,3.25,3,-2,2.5,2),(8109,3,2.5,-2,2,2),
    (8110,1.25,1,-1.5,.5,1),(8111,1,.5,-1.5,.5,.5),
    (8112,.25,.5,-1,0,.5),(8113,0,0,-1.5,-.5,.5),
    (8114,-1,-1,-.5,-1,-.5),(8115,-1,-1,-.5,-1.5,-1),
    (8116,-.25,0,-1,-.5,-.5),(8117,0,0,0,0,0),
)


def _v(value):
    return value.copy() if isinstance(value, Vector) else Vector(value)


def _ease(value):
    value = max(0., min(1., float(value)))
    return value * value * (3. - 2. * value)


def _at(frame, keys):
    if frame <= keys[0][0]:
        return tuple(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if frame <= b[0]:
            t = _ease((frame-a[0])/(b[0]-a[0]))
            return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return tuple(keys[-1][1:])


def _frame_basis(axis, preferred=(1.,0.,0.)):
    """Right-handed orthonormal frame; local Y follows the given axis."""
    y = _v(axis).normalized()
    x = _v(preferred) - y * _v(preferred).dot(y)
    if x.length < 1.e-5:
        x = Vector((0.,0.,1.)) - y*y.z
    x.normalize()
    z = x.cross(y).normalized()
    return Matrix(((x.x,y.x,z.x),(x.y,y.y,z.y),(x.z,y.z,z.z)))


def _solve_two(start, end, length_a, length_b, pole):
    """Analytic IK with fixed lengths and explicit pole, returning a knee/elbow.

    Unreachable goals are clamped and reported. This is deterministic and
    independent of render order. No bone stretching is used.
    """
    start, end, pole = _v(start), _v(end), _v(pole)
    delta = end-start
    distance = delta.length
    direction = delta.normalized() if distance > _EPS else Vector((0.,0.,1.))
    usable = max(abs(length_a-length_b)+1.e-5,
                 min(length_a+length_b-1.e-5, distance))
    solved_end = start+direction*usable
    along = (length_a*length_a-length_b*length_b+usable*usable)/(2.*usable)
    height = math.sqrt(max(0.,length_a*length_a-along*along))
    bend = pole-start-direction*(pole-start).dot(direction)
    if bend.length < 1.e-5:
        bend = direction.cross(Vector((1.,0.,0.)))
    if bend.length < 1.e-5:
        bend = direction.cross(Vector((0.,1.,0.)))
    bend.normalize()
    return start+direction*along+bend*height, solved_end, abs(distance-usable)


def _rise_targets(frame):
    head_xy = _at(frame,((8058,526.5,181.5),(8074,534.75,198),
                        (8087,537.5,211.25),(8098,539.5,217.5),
                        (8117,543.5,221.75)))
    load = (0.,)*5 if frame < 8098 else _at(frame,_LOAD)
    near = _at(frame,((8058,459,228),(8074,459,238.5),
                     (8087,461,250),(8098,463,255.5),(8117,465,260.5)))
    far = _at(frame,((8058,531,245),(8074,533,255),
                    (8087,535,267),(8098,538,273),(8117,541,279)))
    fist = _at(frame,((8058,396.25,278.75),(8074,396,273.25),
                     (8087,396.75,272.25),(8098,398,271),(8117,397,276.5)))
    # Pose targets use unscaled source design units. The driver separately
    # applies the source camera move; no screen transform is applied to mesh.
    head = Vector(((head_xy[0]-480)/100.,0.,(350-head_xy[1]-load[0])/100.))
    shoulder_l = Vector(((near[0]-480)/100.,.25,(350-near[1]-load[1])/100.))
    shoulder_r = Vector(((far[0]-480)/100.,.10,(350-far[1]-load[3])/100.))
    wrist_l = Vector(((fist[0]-480)/100.,-.77,(350-fist[1]-load[2])/100.+.055))
    # The far grip is partly hidden. It is a candidate knee-local anchor,
    # not a falsely claimed measured anatomical point.
    wrist_r = Vector((.60,-.34,.71-load[3]/400.))
    return dict(head=head,pelvis=Vector((-.31,.14,.46)),
                chest=(shoulder_l+shoulder_r)*.5,
                shoulder_l=shoulder_l,shoulder_r=shoulder_r,
                wrist_l=wrist_l,wrist_r=wrist_r,
                ankle_l=Vector((-.71,-.10,.13)),
                ankle_r=Vector((.02,.18,.13)),
                head_yaw=.29,head_pitch=.035,hand_curl=.86,
                cup_center=None,transform=None)


def _cup_targets(frame):
    lift = _at(frame,((7954,2.13),(7960,2.37),(7968,2.44),
                     (7975,2.22),(7985,2.11),(7994,2.11)))[0]
    yaw = _at(frame,((7954,.64),(7964,.61),(7969,.40),
                    (7974,.10),(7984,.02),(7994,0.)))[0]
    cup = Vector((.04,-.52,lift))
    return dict(head=Vector((0.,0.,2.84)),pelvis=Vector((0.,.14,1.48)),
                chest=Vector((0.,.12,2.12)),
                shoulder_l=Vector((-.34,.10,2.20)),
                shoulder_r=Vector((.34,.10,2.20)),
                wrist_l=cup+Vector((-.22,.02,-.06)),
                wrist_r=cup+Vector((.22,.02,-.06)),
                ankle_l=Vector((-.23,-.02,.13)),
                ankle_r=Vector((.23,.05,.13)),head_yaw=yaw,
                head_pitch=.04,hand_curl=.54,cup_center=cup,transform=None)


def _targets(frame, shot):
    if frame != int(frame):
        raise ValueError("Source frame must be an integer")
    frame = int(frame)
    if shot == 'rise' and 8058 <= frame <= 8117:
        return _rise_targets(frame)
    if shot == 'cup' and 7954 <= frame <= 7994:
        return _cup_targets(frame)
    if shot in ('orbit','chamber_pullback') and 6807 <= frame <= 6892:
        # A bounded actual-shot blocking candidate. The real source holds a
        # reclining actor while the camera moves; do not rotate the actor
        # merely to counterfeit that camera motion.
        p = _cup_targets(7994)
        p['head_yaw']=.08;p['head_pitch']=.04;p['hand_curl']=.6
        p['wrist_l']=Vector((-.70,-.15,2.12))
        p['wrist_r']=Vector((.48,-.36,2.32))
        rotate=Matrix.Rotation(math.radians(82.),4,'Y')
        translation=Vector((.38,-.12,.69))-rotate.to_3x3()@p['head']
        p['transform']=Matrix.Translation(translation)@rotate
        p['cup_center']=None
        return p
    raise ValueError(f"No authored actor target for shot={shot!r}, frame={frame}")


def _skeleton(targets):
    """Return ordered bone head/tail/parent and projected fitting landmarks."""
    p = targets
    bones=OrderedDict();markers={};residuals={}
    def bone(name,a,b,parent=None):
        a,b=_v(a),_v(b)
        if (b-a).length < 1.e-5:
            raise ValueError('Zero-length bone '+name)
        bones[name]=(a,b,parent)
    root=Vector((p['pelvis'].x,p['pelvis'].y,0.))
    bone('root',root,root+Vector((0,0,.20)))
    bone('pelvis',p['pelvis'],p['pelvis']+Vector((0,0,.18)),'root')
    midpoint, chest, error=_solve_two(p['pelvis'],p['chest'],.48,.47,
                                     p['pelvis']+Vector((0,.7,.4)))
    residuals['spine_goal']=error
    bone('spine.lower',p['pelvis'],midpoint,'pelvis')
    bone('spine.upper',midpoint,chest,'spine.lower')
    bone('chest',chest,chest+Vector((0,0,.13)),'spine.upper')
    neck=chest+Vector((.06,0,.08))
    bone('neck',neck,p['head'],'chest')
    bone('head',p['head'],p['head']+Vector((0,0,.23)),'neck')
    markers.update(head=p['head'],pelvis=p['pelvis'],chest=chest,neck=neck)
    for side in ('l','r'):
        suffix='L' if side=='l' else 'R'
        shoulder=p['shoulder_'+side];wrist=p['wrist_'+side]
        pole=(Vector((-.80,-.45,1.23)) if side=='l' else Vector((1.25,.15,.61)))
        if p['head'].z>2.:
            pole=Vector((-.70 if side=='l' else .70,.05,1.82))
        elbow,solved_wrist,error=_solve_two(shoulder,wrist,.78,.62,pole)
        residuals['arm_'+side]=error
        bone('clavicle.'+suffix,chest,shoulder,'chest')
        bone('upper_arm.'+suffix,shoulder,elbow,'clavicle.'+suffix)
        bone('forearm.'+suffix,elbow,solved_wrist,'upper_arm.'+suffix)
        markers.update({f'shoulder_{side}':shoulder,f'elbow_{side}':elbow,
                        f'wrist_{side}':solved_wrist})
        # Equal .90/.80 bone lengths; depth supplies foreshortening. These
        # rest depths are inferred, not copied from source pixels.
        if p['head'].z<2.:
            hip=p['pelvis']+Vector((-.08 if side=='l' else .08,
                                   -.085 if side=='l' else .079,0))
            pole=Vector((-.81,-.724,.62)) if side=='l' else Vector((.51,-.284,.56))
        else:
            hip=p['pelvis']+Vector((-.12 if side=='l' else .12,0,0))
            pole=hip+Vector((-.10 if side=='l' else .10,-1.,-.30))
        ankle=p['ankle_'+side]
        knee,solved_ankle,error=_solve_two(hip,ankle,.90,.80,pole)
        residuals['leg_'+side]=error
        bone('thigh.'+suffix,hip,knee,'pelvis')
        bone('shin.'+suffix,knee,solved_ankle,'thigh.'+suffix)
        toe_dir=Vector((.88,-.48,0.)) if p['head'].z<2. else Vector((.05,-.99,0.))
        toe_dir.normalize()
        ball=solved_ankle+toe_dir*.17+Vector((0,0,-.075))
        toe=ball+toe_dir*.15+Vector((0,0,-.008))
        bone('foot.'+suffix,solved_ankle,ball,'shin.'+suffix)
        bone('toes.'+suffix,ball,toe,'foot.'+suffix)
        markers.update({f'hip_{side}':hip,f'knee_{side}':knee,
                        f'ankle_{side}':solved_ankle,f'ball_{side}':ball,
                        f'toe_{side}':toe})
    if p['cup_center'] is not None:
        markers['cup_center']=p['cup_center'].copy()
    return bones,markers,residuals


def _hand_bones(bones,markers,side,curl,shot):
    suffix='L' if side=='l' else 'R';wrist=markers['wrist_'+side]
    direction=Vector((-.03,.12,-1.)) if side=='l' else Vector((-.15,.32,-1.))
    if shot=='cup':
        direction=Vector((.48 if side=='l' else -.48,-.05,.88))
    basis=_frame_basis(direction,(1,0,0));palm_length=.145
    def world(local):return wrist+basis@Vector(local)
    def add(name,a,b,parent):bones[name]=(world(a),world(b),parent)
    add('hand.'+suffix,(0,0,0),(0,palm_length,0),'forearm.'+suffix)
    markers['palm_'+side]=world((0,palm_length*.62,0))
    specs=[]
    finger_lengths=((.071,.048,.033),(.080,.054,.036),
                    (.074,.051,.034),(.060,.042,.029))
    for index,(x,lengths) in enumerate(zip((-.069,-.024,.025,.069),finger_lengths)):
        start=Vector((x,palm_length-.010+(.005 if index in (1,2) else 0),0))
        local_points=[start.copy()]
        angles=(.45*curl,1.25*curl,2.12*curl)
        for length,angle in zip(lengths,angles):
            start=start+Vector((0.,math.cos(angle),math.sin(angle)))*length
            local_points.append(start.copy())
        names=[]
        for joint,(a,b) in enumerate(zip(local_points,local_points[1:]),1):
            name=f'finger{index+1}.{joint}.{suffix}';names.append(name)
            add(name,a,b,'hand.'+suffix if joint==1 else names[-2])
        specs.append((names,[world(q) for q in local_points],.022 if index!=3 else .018))
    sign=-1. if side=='l' else 1.
    thumb=[Vector((sign*.071,.036,-.012))]
    # Opposed thumb retains a metacarpal plus two phalanges, separately
    # articulated; it is not a fifth parallel finger.
    for d,length in ((Vector((sign*.78,.50,.36)),.073),
                     (Vector((-sign*.12,.64,.76)),.055),
                     (Vector((-sign*.58,.34,.74)),.038)):
        thumb.append(thumb[-1]+d.normalized()*length)
    names=[]
    for i,(a,b) in enumerate(zip(thumb,thumb[1:]),1):
        name=f'thumb.{i}.{suffix}';names.append(name)
        add(name,a,b,'hand.'+suffix if i==1 else names[-2])
    specs.append((names,[world(q) for q in thumb],.026))
    return basis,specs


def _mesh(name,vertices,faces,weights,material,rig,collection,kind):
    mesh=bpy.data.meshes.new(name+'Mesh');mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    mesh.materials.append(material)
    for poly in mesh.polygons:poly.use_smooth=True
    groups={}
    for index,weight_map in enumerate(weights):
        total=sum(weight_map.values())
        if total<=0:raise ValueError('Unweighted vertex in '+name)
        for bone,weight in weight_map.items():
            if bone not in groups:groups[bone]=obj.vertex_groups.new(name=bone)
            if weight>0:groups[bone].add([index],weight/total,'REPLACE')
    if groups:
        deform=obj.modifiers.new('GravityArmature','ARMATURE');deform.object=rig
        deform.use_deform_preserve_volume=True
    obj['gravity_actor_version']=VERSION;obj['gravity_geometry_role']=kind
    obj['gravity_visual_status']='CANDIDATE_NOT_REVIEWED'
    obj['gravity_reference_image_inputs']=0
    return obj


def _loft(name,centers,radii,ring_weights,material,rig,collection,
          sides=16,caps=True,kind='anatomical_loft',preferred=(1,0,0)):
    centers=[_v(c) for c in centers];vertices=[];weights=[];faces=[]
    for i,(center,radius,weight_map) in enumerate(zip(centers,radii,ring_weights)):
        before=centers[max(0,i-1)];after=centers[min(len(centers)-1,i+1)]
        basis=_frame_basis(after-before,preferred)
        if isinstance(radius,(int,float)):rx,rz=radius,radius
        else:rx,rz=radius
        for j in range(sides):
            angle=2*math.pi*j/sides
            local=Vector((rx*math.cos(angle),0.,rz*math.sin(angle)))
            vertices.append(tuple(center+basis@local));weights.append(dict(weight_map))
    for ring in range(len(centers)-1):
        for j in range(sides):
            a=ring*sides+j;b=ring*sides+(j+1)%sides
            # Our ring basis is local X/Z with its centerline along local Y.
            # X cross Z points opposite Y, so walk longitudinally first to
            # keep every outer surface normal facing away from the volume.
            faces.append((a,a+sides,b+sides,b))
    if caps:
        faces.append(tuple(range(sides)))
        faces.append(tuple(reversed([(len(centers)-1)*sides+j for j in range(sides)])))
    obj=_mesh(name,vertices,faces,weights,material,rig,collection,kind)
    if not caps:
        solid=obj.modifiers.new('GarmentThickness','SOLIDIFY');solid.thickness=.012
        solid.offset=0.;solid.use_even_offset=True
    return obj


def _chain_loft(name,points,bone_names,radius_keys,material,rig,collection,
                sides=16,caps=True,kind='skinned_joint_loft'):
    """One continuous mesh through all joints, with close joint loops."""
    points=[_v(q) for q in points];centers=[];radii=[];weights=[]
    for segment,(a,b) in enumerate(zip(points,points[1:])):
        steps=(0.,.10,.28,.50,.74,.90,1.)
        for t in steps:
            if segment and t==0.:continue
            centers.append(a.lerp(b,t))
            r0,r1=radius_keys[segment],radius_keys[segment+1]
            if isinstance(r0,(int,float)):r0=(r0,r0)
            if isinstance(r1,(int,float)):r1=(r1,r1)
            # An asymmetric anatomical profile, not a rounded capsule end.
            fullness=1.+(.08 if segment==0 else .14)*math.sin(math.pi*t)
            radii.append(tuple((x+(y-x)*t)*fullness for x,y in zip(r0,r1)))
            own=bone_names[segment];blend={own:1.}
            if segment>0 and t<.24:
                w=.5*(1.-t/.24);blend={own:1.-w,bone_names[segment-1]:w}
            if segment<len(bone_names)-1 and t>.76:
                w=.5*(t-.76)/.24;blend={own:1.-w,bone_names[segment+1]:w}
            weights.append(blend)
    return _loft(name,centers,radii,weights,material,rig,collection,sides,caps,kind)


def _sphere_head(material,rig,collection,center):
    segments=64;rings=32;vertices=[(0.,0.,HEAD_RADIUS)];faces=[]
    for row in range(1,rings):
        phi=math.pi*row/rings
        for col in range(segments):
            theta=2*math.pi*col/segments
            vertices.append((HEAD_RADIUS*math.sin(phi)*math.cos(theta),
                             HEAD_RADIUS*math.sin(phi)*math.sin(theta),
                             HEAD_RADIUS*math.cos(phi)))
    bottom=len(vertices);vertices.append((0.,0.,-HEAD_RADIUS))
    for col in range(segments):
        faces.append((0,1+col,1+(col+1)%segments))
    for row in range(rings-2):
        start=1+row*segments
        for col in range(segments):
            a=start+col;b=start+(col+1)%segments
            faces.append((a,a+segments,b+segments,b))
    start=1+(rings-2)*segments
    for col in range(segments):
        faces.append((start+col,bottom,start+(col+1)%segments))
    mesh=bpy.data.meshes.new('GravityHeadVolumeMesh');mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new('GravityHeadVolume',mesh);collection.objects.link(obj)
    mesh.materials.append(material)
    for poly in mesh.polygons:poly.use_smooth=True
    obj.location=center
    # Keep the surface centered at its own local origin, unit scale, facing
    # -Y. Bone parenting retains the world rest matrix and animates the
    # object transform; face children inherit the same head pose.
    desired=Matrix.Translation(center)
    obj.parent=rig;obj.parent_type='BONE';obj.parent_bone='head'
    bpy.context.view_layer.update();obj.matrix_world=desired
    bpy.context.view_layer.update()
    obj['gravity_head_radius']=HEAD_RADIUS
    obj['gravity_actor_version']=VERSION
    obj['gravity_geometry_role']='closed_head_volume_bone_parented'
    return obj


def _foot(side,markers,material,rig,collection):
    suffix='L' if side=='l' else 'R';ankle=markers['ankle_'+side]
    ball=markers['ball_'+side];toe=markers['toe_'+side]
    direction=Vector((toe.x-ankle.x,toe.y-ankle.y,0.)).normalized()
    side_vector=Vector((-direction.y,direction.x,0.))
    centers=[ankle-direction*.105+Vector((0,0,-.065)),
             ankle-direction*.030+Vector((0,0,-.025)),
             ankle+direction*.060+Vector((0,0,-.040)),
             ball, toe-direction*.035]
    radii=[(.075,.065),(.10,.115),(.115,.090),(.135,.055),(.115,.035)]
    obj=_loft('GravityFoot.'+suffix,centers,radii,
              [{'foot.'+suffix:1.},{'foot.'+suffix:1.},{'foot.'+suffix:1.},
               {'foot.'+suffix:.65,'toes.'+suffix:.35},{'toes.'+suffix:1.}],
              material,rig,collection,sides=18,preferred=side_vector,
              kind='bare_foot_heel_instep_ball')
    result=[obj]
    for i,offset in enumerate((-.093,-.047,0.,.045,.083)):
        base=toe-direction*.045+side_vector*offset
        length=(.080,.064,.057,.048,.039)[i]
        end=base+direction*length
        radius=(.030,.026,.024,.022,.019)[i]
        centers=[base-direction*.012,base+direction*length*.35,end-direction*.005,end]
        result.append(_loft(f'GravityToe{i+1}.{suffix}',centers,
                            [(radius,radius*.80),(radius,radius*.82),
                             (radius*.72,radius*.68),(.004,.004)],
                            [{'toes.'+suffix:1.}]*4,material,rig,collection,
                            sides=10,preferred=side_vector,kind='bare_toe_volume'))
    return result


def build_actor(materials: dict) -> dict:
    """Build one fixed-topology, bone-deformed actor at source F8058 rest.

    Required keys: skin, shirt, pants, ink. Root applies outlines once after
    this call; ``outline_objects`` excludes hidden body/cuff duplicates.
    Returned ``head`` is a unit-scale local-origin sphere for face.py.
    """
    required=('skin','shirt','pants','ink')
    missing=[key for key in required if key not in materials]
    if missing:raise KeyError('Actor material keys missing: '+','.join(missing))
    collection=bpy.data.collections.new('GravityV1VolumetricActor')
    bpy.context.scene.collection.children.link(collection)
    rest_targets=_rise_targets(8058);bones,markers,residuals=_skeleton(rest_targets)
    hands={}
    for side in ('l','r'):
        hands[side]=_hand_bones(bones,markers,side,rest_targets['hand_curl'],'rise')
    data=bpy.data.armatures.new('GravityV1Armature');rig=bpy.data.objects.new('GravityV1Rig',data)
    collection.objects.link(rig);rig.show_in_front=True
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(a,b,parent) in bones.items():
        eb=data.edit_bones.new(name);eb.head=a;eb.tail=b
        if parent is not None:eb.parent=data.edit_bones[parent]
        eb.use_connect=False
        eb.align_roll(Vector((0.,-1.,0.)))
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    for pb in rig.pose.bones:pb.rotation_mode='QUATERNION'
    rig['gravity_actor_version']=VERSION
    rig['gravity_visual_status']='VOLUME_RIG_CANDIDATE_NOT_FINAL'
    rig['gravity_depth_status']='inferred_depth_requires_source_multiview_validation'
    objects=[];outline=[]
    def keep(obj,outer=True):
        objects.append(obj)
        if outer:outline.append(obj)
        return obj
    pelvis=rest_targets['pelvis'];chest=markers['chest'];spine_mid=bones['spine.lower'][1]
    torso_centers=[pelvis+Vector((0,0,-.11)),pelvis,spine_mid,
                   chest-Vector((0,0,.10)),chest+Vector((0,0,.12))]
    torso_weights=[{'pelvis':1.},{'pelvis':.7,'spine.lower':.3},
                   {'spine.lower':.5,'spine.upper':.5},
                   {'spine.upper':.4,'chest':.6},{'chest':1.}]
    keep(_loft('GravityTorsoSkin',torso_centers,
               [(.29,.18),(.31,.20),(.29,.18),(.34,.21),(.16,.13)],
               torso_weights,materials['skin'],rig,collection),False)
    shirt=keep(_loft('GravityShirt',torso_centers,
                     [(.35,.225),(.38,.245),(.34,.235),(.40,.24),(.18,.15)],
                     torso_weights,materials['shirt'],rig,collection,
                     sides=24,caps=False,kind='continuous_shirt_body'))
    keep(_loft('GravityPelvisTrousers',
               [pelvis+Vector((0,0,-.14)),pelvis,pelvis+Vector((0,0,.12))],
               [(.31,.22),(.35,.245),(.30,.21)],
               [{'pelvis':1.}]*3,materials['pants'],rig,collection,
               sides=20,kind='trouser_pelvis_volume'))
    neck_start=markers['neck'];neck_end=rest_targets['head']+Vector((-.04,.02,-.43))
    keep(_loft('GravityNeck',[neck_start,neck_start.lerp(neck_end,.5),neck_end],
               [(.13,.13),(.12,.12),(.14,.14)],
               [{'neck':1.}]*3,materials['skin'],rig,collection,sides=18),False)
    for side in ('l','r'):
        suffix='L' if side=='l' else 'R'
        shoulder,elbow,wrist=(markers[k+'_'+side] for k in ('shoulder','elbow','wrist'))
        arm=keep(_chain_loft('GravityArm.'+suffix,[shoulder,elbow,wrist],
                   ['upper_arm.'+suffix,'forearm.'+suffix],
                   [(.125,.14),(.105,.11),(.075,.085)],
                   materials['skin'],rig,collection,sides=18))
        sleeve_end=shoulder.lerp(elbow,.40)
        keep(_loft('GravitySleeve.'+suffix,
                   [shoulder-(elbow-shoulder).normalized()*.045,
                    shoulder.lerp(elbow,.12),shoulder.lerp(elbow,.30),sleeve_end],
                   [(.19,.195),(.20,.20),(.185,.19),(.175,.18)],
                   [{'upper_arm.'+suffix:1.}]*4,materials['shirt'],rig,collection,
                   sides=20,caps=False,kind='open_cuff_sleeve_volume'))
        keep(_loft('GravitySleeveCuff.'+suffix,
                   [shoulder.lerp(elbow,.37),shoulder.lerp(elbow,.40)],
                   [(.179,.184),(.179,.184)],
                   [{'upper_arm.'+suffix:1.}]*2,materials['shirt'],rig,collection,
                   sides=20,caps=False,kind='cuff_annulus'),False)
        hip,knee,ankle=(markers[k+'_'+side] for k in ('hip','knee','ankle'))
        cuff=ankle+Vector((0,0,.075))
        keep(_chain_loft('GravityTrouserLeg.'+suffix,[hip,knee,cuff],
                        ['thigh.'+suffix,'shin.'+suffix],
                        [(.205,.21),(.18,.185),(.135,.145)],
                        materials['pants'],rig,collection,sides=20,caps=False,
                        kind='continuous_trouser_knee_volume'))
        direction=(ankle-knee).normalized()
        keep(_loft('GravityTrouserCuff.'+suffix,[cuff-direction*.035,cuff],
                   [(.141,.15),(.141,.15)],[{'shin.'+suffix:1.}]*2,
                   materials['pants'],rig,collection,sides=20,caps=False,
                   kind='trouser_cuff_annulus'),False)
        for obj in _foot(side,markers,materials['skin'],rig,collection):keep(obj)
        basis,finger_specs=hands[side]
        palm_centers=[wrist+basis@Vector((0,y,0)) for y in (-.025,.015,.075,.13,.155)]
        keep(_loft('GravityPalm.'+suffix,palm_centers,
                   [(.068,.047),(.082,.055),(.095,.058),(.092,.052),(.078,.043)],
                   [{'hand.'+suffix:1.}]*5,materials['skin'],rig,collection,
                   sides=16,preferred=basis.col[0],kind='palm_thenar_volume'))
        for finger_index,(names,points,radius) in enumerate(finger_specs,1):
            radii=[(radius,radius*.92),(radius*.95,radius*.90),
                   (radius*.82,radius*.77),(radius*.55,radius*.51)]
            keep(_chain_loft(f'GravityDigit{finger_index}.{suffix}',points,names,radii,
                             materials['skin'],rig,collection,sides=12,
                             kind='articulated_finger_volume'))
    head=keep(_sphere_head(materials['skin'],rig,collection,rest_targets['head']))
    actor=dict(rig=rig,head=head,objects=objects,outline_objects=outline,
               collection=collection,rest_bones=bones,landmarks={},controls=list(bones),
               head_radius=HEAD_RADIUS,materials=materials,current_shot=None,
               mesh_topology={obj.name:(len(obj.data.vertices),len(obj.data.polygons))
                              for obj in objects},
               limitations=[
                   'Depth and body proportions are inferred fitting candidates.',
                   'Cup and reclining blocking require same-frame source fitting.',
                   'No garment wrinkle corrective shape keys have passed visual QA.',
                   'Finger joint anatomy, thumb opposition and knee contact are unapproved.',
                   'No scene visual or motion approval follows from mesh/rig validity.'])
    actor['structure_metrics']={
        'version':VERSION,'bone_count':len(bones),'mesh_objects':len(objects),
        'vertices':sum(len(obj.data.vertices) for obj in objects),
        'faces':sum(len(obj.data.polygons) for obj in objects),
        'armature_deformed_meshes':sum(any(m.type=='ARMATURE' for m in o.modifiers) for o in objects),
        'head_bone_parented':head.parent_type=='BONE',
        'reference_image_inputs':0,'fixed_topology':True,
        'thumb_bones_per_hand':3,'finger_bones_per_hand':12,
        'status':'STRUCTURE_CANDIDATE_REQUIRES_GITHUB_BUILD_AND_VISUAL_QA'}
    set_pose(actor,8058,'rise')
    return actor


def set_pose(actor: dict, frame: int, shot: str='rise', keyframe: bool=False):
    """Pose existing mesh/armature; never recreate the actor or its topology.

    For a scrub-able .blend call this at every authored frame with keyframe
    True; interpolation is LINEAR between exact 30 FPS samples. Camera and
    face expression animation remain the driver's responsibility.
    """
    targets=_targets(frame,shot);bones,markers,residuals=_skeleton(targets)
    hand_shot='cup' if shot=='cup' else 'rise'
    for side in ('l','r'):
        _hand_bones(bones,markers,side,targets['hand_curl'],hand_shot)
    transform=targets['transform']
    if transform is not None:
        bones=OrderedDict((name,(transform@a,transform@b,parent))
                          for name,(a,b,parent) in bones.items())
        markers={name:transform@point for name,point in markers.items()}
    rig=actor['rig']
    if set(bones)!=set(actor['rest_bones']):
        raise RuntimeError('Pose cannot change the actor bone topology')
    for name,(a,b,parent) in bones.items():
        pb=rig.pose.bones[name];rest=rig.data.bones[name]
        rest_direction=(rest.tail_local-rest.head_local).normalized()
        direction=(b-a).normalized()
        delta=rest_direction.rotation_difference(direction)
        rotation=delta@rest.matrix_local.to_quaternion()
        if name=='head':
            yaw=Quaternion((0,0,1),targets['head_yaw'])
            pitch=Quaternion((1,0,0),targets['head_pitch'])
            if transform is not None:
                rotation=transform.to_quaternion()@yaw@pitch@rest.matrix_local.to_quaternion()
            else:rotation=yaw@pitch@rotation
        matrix=rotation.to_matrix().to_4x4();matrix.translation=a
        pb.matrix=matrix
        if keyframe:
            pb.keyframe_insert(data_path='location',frame=frame,group=name)
            pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
            pb.keyframe_insert(data_path='scale',frame=frame,group=name)
    bpy.context.view_layer.update()
    if keyframe and rig.animation_data and rig.animation_data.action:
        for curve in rig.animation_data.action.fcurves:
            for point in curve.keyframe_points:point.interpolation='LINEAR'
    current={obj.name:(len(obj.data.vertices),len(obj.data.polygons)) for obj in actor['objects']}
    if current!=actor['mesh_topology']:
        raise RuntimeError('Actor mesh topology changed while posing')
    actor['landmarks']={name:tuple(point) for name,point in markers.items()}
    actor['pose_residuals']=residuals;actor['current_shot']=shot
    actor['current_frame']=int(frame)
    rig['source_frame']=int(frame);rig['source_shot']=shot
    rig['gravity_pose_candidate']=True
    actor['head_world_center']=tuple(actor['head'].matrix_world.translation)
    # This checks rig targets only. Geometric contact/cloth collisions need
    # evaluated meshes and actual image/motion evidence in the QA driver.
    return dict(frame=int(frame),shot=shot,landmarks=actor['landmarks'],
                head_world_center=actor['head_world_center'],
                goal_clamp_residuals=residuals,topology_unchanged=True,
                visual_status='NOT_REVIEWED')
