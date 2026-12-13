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


VERSION = "gravity_v1_volume_actor_candidate_2b"
HEAD_RADIUS = .57
_EPS = 1.e-8
_ARM_UPPER, _ARM_FORE = .62, .49
_LEG_THIGH, _LEG_SHIN = .84, .72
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


def _fitting_ray(x, y):
    """The calibrated *rest* camera ray, used only to fit 3D joint targets.

    R01 treated image Y as world Z.  At this camera's downward angle that
    moved forward knees down in the image and shortened the visible shins.
    Joint fitting now respects perspective; no mesh vertex comes from a
    source contour, and all posed surfaces retain their volume/topology.
    """
    origin=Vector((0.,-10.,2.6))
    forward=Vector((0.,10.,-1.8)).normalized()
    right=Vector((1.,0.,0.));up=right.cross(forward)
    return origin,(forward+right*((x-480.)/1000.)+up*((270.-y)/1000.)).normalized()


def _fit_depth(x, y, depth):
    origin,ray=_fitting_ray(x,y)
    return origin+ray*((depth-origin.y)/ray.y)


def _joint_on_ray(x, y, parent, length, preferred_depth):
    """Fit a joint on a ray and a fixed-length bone sphere.

    The two possible depths are resolved by an authored anatomical depth
    prior, never by changing the bone length.  A miss returns the closest
    legal direction and its distance from the requested ray as a residual.
    """
    origin,ray=_fitting_ray(x,y);delta=origin-parent
    b=ray.dot(delta);c=delta.length_squared-length*length
    discriminant=b*b-c
    if discriminant>=0:
        root=math.sqrt(discriminant)
        choices=[origin+ray*t for t in (-b-root,-b+root) if t>0]
        if choices:return min(choices,key=lambda q:abs(q.y-preferred_depth)),0.
    on_ray=origin+ray*max(0.,-b)
    direction=on_ray-parent
    residual=max(0.,direction.length-length)
    if direction.length<_EPS:direction=Vector((0.,0.,1.))
    return parent+direction.normalized()*length,residual


def _source_point(frame, x, y):
    """Remove only V1's measured camera drift from a joint observation."""
    cx,cy,width=_at(frame,((8058,480,273,960),(8074,480,272,960),
                          (8087,480,271.5,960),(8098,480,270,960),
                          (8117,476.5,265,941)))
    return cx+(x-480.)*width/960.,cy+(y-270.)*width/960.


def _rise_legs():
    """One planted 3D stance, not sixty independently fitted legs."""
    joints={};errors={}
    for side,ankle_x,knee_x,knee_y,hip_x in (
            ('l',411.,400.,286.,445.),('r',495.,529.,292.,465.)):
        ankle=_fit_depth(ankle_x,342.,-.30)
        knee,error=_joint_on_ray(knee_x,knee_y+3.,ankle,_LEG_SHIN,-.65)
        hip,hip_error=_joint_on_ray(hip_x,311.,knee,_LEG_THIGH,.08)
        joints.update({f'hip_{side}':hip,f'knee_{side}':knee,f'ankle_{side}':ankle})
        errors.update({f'knee_fit_{side}':error,f'hip_fit_{side}':hip_error})
    return joints,errors


def _rise_targets(frame):
    head_xy = _at(frame,((8058,526.5,181.5),(8074,534.75,198),
                        (8087,537.5,211.25),(8098,539.5,217.5),
                        (8117,543.5,221.75)))
    load = (0.,)*5 if frame < 8098 else _at(frame,_LOAD)
    # The old near/far controls were outer clothing silhouettes, not joint
    # centers.  R02 places shoulder joints inside the observed sleeve ends.
    near = _at(frame,((8058,459,243),(8074,459,253.5),
                     (8087,461,265),(8098,463,270.5),(8117,465,275.5)))
    far = _at(frame,((8058,542,254),(8074,544,264),
                    (8087,546,276),(8098,548,282),(8117,551,288)))
    fist = _at(frame,((8058,396.25,278.75),(8074,396,273.25),
                     (8087,396.75,272.25),(8098,398,271),(8117,397,276.5)))
    # Pose targets use unscaled source design units. The driver separately
    # applies the source camera move; no screen transform is applied to mesh.
    head = Vector(((head_xy[0]-480)/100.,0.,(350-head_xy[1]-load[0])/100.))
    elbow_l=_at(frame,((8058,410,255),(8074,418,264),(8087,426,275),
                       (8098,429,280),(8117,432,285)))
    elbow_r=_at(frame,((8058,584,278),(8074,582,289),(8087,581,297),
                       (8098,580,302),(8117,582,307)))
    joints,errors=_rise_legs()
    for side,shoulder_xy,elbow_xy,wrist_xy,shoulder_y,elbow_y,wrist_y,load_y in (
            ('l',near,elbow_l,(fist[0]+8.,fist[1]-1.),.20,-.10,-.42,load[1]),
            ('r',far,elbow_r,(far[0],far[1]+15.),.32,.12,.62,load[3])):
        sx,sy=_source_point(frame,shoulder_xy[0],shoulder_xy[1]+load_y)
        ex,ey=_source_point(frame,elbow_xy[0],elbow_xy[1]+load_y)
        wx,wy=_source_point(frame,wrist_xy[0],wrist_xy[1]+(load[2] if side=='l' else load_y))
        shoulder=_fit_depth(sx,sy,shoulder_y)
        elbow,error=_joint_on_ray(ex,ey,shoulder,_ARM_UPPER,elbow_y)
        wrist,wrist_error=_joint_on_ray(wx,wy,elbow,_ARM_FORE,wrist_y)
        joints.update({f'shoulder_{side}':shoulder,f'elbow_{side}':elbow,
                       f'wrist_{side}':wrist})
        errors.update({f'elbow_fit_{side}':error,f'wrist_fit_{side}':wrist_error})
    pelvis=(joints['hip_l']+joints['hip_r'])*.5
    chest=(joints['shoulder_l']+joints['shoulder_r'])*.5
    return dict(head=head,pelvis=pelvis,chest=chest,
                **{k:v for k,v in joints.items() if not k.startswith(('hip_','knee_','elbow_'))},
                fitted_joints=joints,fitting_residuals=errors,
                head_yaw=.29,head_pitch=.035,hand_curl=.95,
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
    bones=OrderedDict();markers={};residuals=dict(p.get('fitting_residuals',{}))
    def bone(name,a,b,parent=None):
        a,b=_v(a),_v(b)
        if (b-a).length < 1.e-5:
            raise ValueError('Zero-length bone '+name)
        bones[name]=(a,b,parent)
    root=Vector((p['pelvis'].x,p['pelvis'].y,0.))
    bone('root',root,root+Vector((0,0,.20)))
    bone('pelvis',p['pelvis'],p['pelvis']+Vector((0,0,.18)),'root')
    midpoint, chest, error=_solve_two(p['pelvis'],p['chest'],.45,.47,
                                     p['pelvis']+Vector((-.12,.6,.3)))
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
        if 'fitted_joints' in p:
            elbow=p['fitted_joints']['elbow_'+side];solved_wrist=wrist;error=0.
        else:
            elbow,solved_wrist,error=_solve_two(shoulder,wrist,_ARM_UPPER,_ARM_FORE,pole)
        residuals['arm_'+side]=error
        bone('clavicle.'+suffix,chest,shoulder,'chest')
        bone('upper_arm.'+suffix,shoulder,elbow,'clavicle.'+suffix)
        bone('forearm.'+suffix,elbow,solved_wrist,'upper_arm.'+suffix)
        markers.update({f'shoulder_{side}':shoulder,f'elbow_{side}':elbow,
                        f'wrist_{side}':solved_wrist})
        # Rise holds one planted stance. Its knees were fit jointly with
        # perspective and fixed bilateral lengths, rather than guessing Y
        # while treating the image vertical as world Z.
        if 'fitted_joints' in p:
            hip=p['fitted_joints']['hip_'+side]
            knee=p['fitted_joints']['knee_'+side]
            solved_ankle=p['fitted_joints']['ankle_'+side];error=0.
        else:
            hip=p['pelvis']+Vector((-.12 if side=='l' else .12,0,0))
            pole=hip+Vector((-.10 if side=='l' else .10,-1.,-.30))
            knee,solved_ankle,error=_solve_two(hip,p['ankle_'+side],_LEG_THIGH,_LEG_SHIN,pole)
        residuals['leg_'+side]=error
        bone('thigh.'+suffix,hip,knee,'pelvis')
        bone('shin.'+suffix,knee,solved_ankle,'thigh.'+suffix)
        toe_dir=(Vector((.88 if side=='l' else -.88,-.48,0.))
                 if p['head'].z<2. else Vector((.05,-.99,0.)))
        toe_dir.normalize()
        ball=solved_ankle+toe_dir*.12+Vector((0,0,-.075))
        toe=ball+toe_dir*.105+Vector((0,0,-.008))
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
    direction=(Vector((-.72,-.06,.68)) if side=='l'
               else Vector((-.80,.10,.25)))
    if shot=='cup':
        direction=Vector((.48 if side=='l' else -.48,-.05,.88))
    basis=_frame_basis(direction,(.68,0,.72) if shot!='cup' else (1,0,0))
    palm_length=.130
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
        # The loaded fist presents its knuckles to the camera and returns
        # the fingertips toward the palm. R01 curled them behind the hand.
        angles=((1.18*curl,2.12*curl,2.90*curl) if shot!='cup'
                else (.45*curl,1.25*curl,2.12*curl))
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
    if kind=='articulated_finger_volume':obj['gravity_outline_thickness_hint']=.006
    elif kind=='palm_thenar_volume':obj['gravity_outline_thickness_hint']=.012
    elif kind=='bare_toe_volume':obj['gravity_outline_thickness_hint']=.005
    elif kind=='bare_foot_heel_instep_ball':obj['gravity_outline_thickness_hint']=.010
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


def _torso_weights(t):
    """Smooth deformation ownership along the actual trunk, not screen Y."""
    controls=((0.,'pelvis'),(.30,'spine.lower'),(.68,'spine.upper'),(1.,'chest'))
    for (a,na),(b,nb) in zip(controls,controls[1:]):
        if t<=b:
            blend=max(0.,min(1.,(t-a)/(b-a)))
            return {na:1.-blend,nb:blend}
    return {'chest':1.}


def _tank_garment(pelvis,chest,shoulder_axis,materials,rig,collection):
    """A solid-thickness garment with a U neck, armholes and two straps.

    The front/back panels share a lower side seam, separate at each
    armhole, then connect over the shoulder straps.  This is a real open
    garment surface viewed in 3D; R01's capped circular shirt had none of
    these openings and produced a rounded tube regardless of the pose.
    """
    axis=(chest-pelvis).normalized()
    basis=_frame_basis(axis,shoulder_axis);right=basis.col[0];front=basis.col[2]
    start=pelvis-axis*.17;length=(chest-pelvis).length+.35
    us=(-1.,-.85,-.68,-.52,-.30,0.,.30,.52,.68,.85,1.)
    rows=(0.,.15,.30,.45,.60,.80,1.)
    vertices=[];weights=[];faces=[];indices={};positions={};row_t={}
    def cross_width(t):
        return .335+.055*math.sin(math.pi*min(1.,t))+.015*t
    for panel,sign in (('front',1.),('back',-1.)):
        grid=[];coords=[];ts=[]
        for ri,row in enumerate(rows):
            ids=[];points=[];heights=[]
            for ci,u in enumerate(us):
                if panel=='front':
                    top=.56+.44*min(1.,(abs(u)/.68)**1.7)
                else:top=.90+.10*abs(u)
                t=row if row<=.45 else .45+(row-.45)/.55*(top-.45)
                width=cross_width(t)
                side_open=max(0.,(t-.45)/.55)*.095*abs(u)**6
                depth=(.165*math.sqrt(max(0.,1.-u*u))+side_open)*sign
                center=start+axis*(length*t)+Vector((0.,.065*math.sin(math.pi*t),0.))
                point=center+right*(width*u)+front*depth
                if panel=='back' and abs(u)==1. and row<=.45:
                    # Weld the actual side seam. Duplicate coincident
                    # rows would create zero-area side quads and bad ink.
                    ids.append(indices['front'][ri][ci])
                else:
                    ids.append(len(vertices));vertices.append(tuple(point))
                    weights.append(_torso_weights(t))
                points.append(point);heights.append(t)
            grid.append(ids);coords.append(points);ts.append(heights)
        for r in range(len(rows)-1):
            for c in range(len(us)-1):
                q=(grid[r][c],grid[r][c+1],grid[r+1][c+1],grid[r+1][c])
                faces.append(q if panel=='front' else tuple(reversed(q)))
        indices[panel]=grid;positions[panel]=coords;row_t[panel]=ts
    # The lower front/back panel indices share welded side seams. Their
    # separate upper boundary curves form the two true armhole openings.
    # Curved shoulder bridges leave the central neck opening intact.
    bridge={}
    for c,u in enumerate(us):
        if abs(u)<.68:continue
        center=(positions['front'][-1][c]+positions['back'][-1][c])*.5+axis*.025
        bridge[c]=len(vertices);vertices.append(tuple(center));weights.append({'chest':1.})
    for c in (0,1,8,9):
        faces.append((indices['front'][-1][c],indices['front'][-1][c+1],
                      bridge[c+1],bridge[c]))
        faces.append((bridge[c],bridge[c+1],indices['back'][-1][c+1],
                      indices['back'][-1][c]))
    garment=_mesh('GravityShirt',vertices,faces,weights,materials['shirt'],rig,
                  collection,'open_u_neck_armholes_shoulder_straps')
    thick=garment.modifiers.new('GarmentThickness','SOLIDIFY')
    thick.thickness=.012;thick.offset=0.;thick.use_even_offset=True
    trims=[]
    for panel in ('front','back'):
        pts=positions[panel][-1][2:9]
        ws=[_torso_weights(t) for t in row_t[panel][-1][2:9]]
        trims.append(_loft('GravityNeckBinding.'+panel,pts,[.011]*len(pts),ws,
                           materials['ink'],rig,collection,sides=8,
                           kind='garment_neck_edge_binding'))
    for side,c in (('L',0),('R',len(us)-1)):
        pts=[positions['front'][r][c] for r in range(3,len(rows))]
        pts.append(_v(vertices[bridge[c]]))
        pts.extend(positions['back'][r][c] for r in reversed(range(3,len(rows))))
        ts=[row_t['front'][r][c] for r in range(3,len(rows))]+[1.]
        ts.extend(row_t['back'][r][c] for r in reversed(range(3,len(rows))))
        trims.append(_loft('GravityArmholeBinding.'+side,pts,[.009]*len(pts),
                          [_torso_weights(t) for t in ts],materials['ink'],rig,
                          collection,sides=8,kind='garment_armhole_edge_binding'))
    return garment,trims,basis,start,length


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
    radii=[(.060,.050),(.078,.090),(.087,.070),(.102,.043),(.085,.030)]
    obj=_loft('GravityFoot.'+suffix,centers,radii,
              [{'foot.'+suffix:1.},{'foot.'+suffix:1.},{'foot.'+suffix:1.},
               {'foot.'+suffix:.65,'toes.'+suffix:.35},{'toes.'+suffix:1.}],
              material,rig,collection,sides=18,preferred=side_vector,
              kind='bare_foot_heel_instep_ball')
    result=[obj]
    for i,offset in enumerate((-.071,-.035,0.,.034,.064)):
        base=toe-direction*.045+side_vector*offset
        length=(.064,.052,.046,.039,.032)[i]
        end=base+direction*length
        radius=(.024,.021,.019,.017,.015)[i]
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
    pelvis=rest_targets['pelvis'];chest=markers['chest']
    shoulder_axis=markers['shoulder_r']-markers['shoulder_l']
    shirt,trims,torso_basis,torso_start,torso_length=_tank_garment(
        pelvis,chest,shoulder_axis,materials,rig,collection)
    keep(shirt)
    for obj in trims:keep(obj,False)
    torso_axis=(chest-pelvis).normalized()
    torso_ts=(0.,.20,.42,.66,.84,1.)
    torso_centers=[torso_start+torso_axis*(torso_length*t)
                   +Vector((0.,.065*math.sin(math.pi*t),0.)) for t in torso_ts]
    keep(_loft('GravityTorsoSkin',torso_centers,
               [(.28,.12),(.31,.14),(.33,.145),(.35,.145),(.33,.13),(.27,.115)],
               [_torso_weights(t) for t in torso_ts],materials['skin'],rig,
               collection,preferred=shoulder_axis),False)
    keep(_loft('GravityPelvisTrousers',
               [pelvis+Vector((0,0,-.10)),pelvis,pelvis+Vector((0,0,.09))],
               [(.24,.15),(.27,.175),(.24,.15)],
               [{'pelvis':1.}]*3,materials['pants'],rig,collection,
               sides=20,kind='trouser_pelvis_volume'),False)
    neck_start=markers['neck'];neck_end=rest_targets['head']+Vector((-.04,.02,-.43))
    keep(_loft('GravityNeck',[neck_start,neck_start.lerp(neck_end,.5),neck_end],
               [(.16,.12),(.14,.11),(.13,.11)],
               [{'neck':1.},{'neck':.6,'head':.4},{'head':1.}],
               materials['skin'],rig,collection,sides=18),False)
    for side in ('l','r'):
        suffix='L' if side=='l' else 'R'
        shoulder,elbow,wrist=(markers[k+'_'+side] for k in ('shoulder','elbow','wrist'))
        arm=keep(_chain_loft('GravityArm.'+suffix,[shoulder,elbow,wrist],
                   ['upper_arm.'+suffix,'forearm.'+suffix],
                   [(.112,.115),(.092,.096),(.064,.070)],
                   materials['skin'],rig,collection,sides=18))
        sleeve_end=shoulder.lerp(elbow,.26)
        keep(_loft('GravitySleeve.'+suffix,
                   [shoulder-(elbow-shoulder).normalized()*.018,
                    shoulder.lerp(elbow,.08),shoulder.lerp(elbow,.20),sleeve_end],
                   [(.138,.132),(.145,.138),(.137,.132),(.126,.125)],
                   [{'upper_arm.'+suffix:1.}]*4,materials['shirt'],rig,collection,
                   sides=20,caps=False,kind='open_cuff_sleeve_volume'))
        keep(_loft('GravitySleeveCuff.'+suffix,
                   [shoulder.lerp(elbow,.23),shoulder.lerp(elbow,.26)],
                   [(.130,.129),(.130,.129)],
                   [{'upper_arm.'+suffix:1.}]*2,materials['shirt'],rig,collection,
                   sides=20,caps=False,kind='cuff_annulus'),False)
        hip,knee,ankle=(markers[k+'_'+side] for k in ('hip','knee','ankle'))
        # Loose trouser cuffs cover the ankle; the old +.075 cuff exposed
        # a complete splayed foot where the source shows a narrow glint.
        cuff=ankle+Vector((0,0,-.065 if side=='l' else -.025))
        keep(_chain_loft('GravityTrouserLeg.'+suffix,[hip,knee,cuff],
                        ['thigh.'+suffix,'shin.'+suffix],
                        [(.155,.155),(.145,.150),(.125,.130)],
                        materials['pants'],rig,collection,sides=20,caps=False,
                        kind='continuous_trouser_knee_volume'))
        direction=(ankle-knee).normalized()
        keep(_loft('GravityTrouserCuff.'+suffix,[cuff-direction*.035,cuff],
                   [(.129,.134),(.129,.134)],[{'shin.'+suffix:1.}]*2,
                   materials['pants'],rig,collection,sides=20,caps=False,
                   kind='trouser_cuff_annulus'),False)
        for obj in _foot(side,markers,materials['skin'],rig,collection):keep(obj)
        basis,finger_specs=hands[side]
        palm_centers=[wrist+basis@Vector((0,y,0)) for y in (-.018,.015,.065,.105,.132)]
        keep(_loft('GravityPalm.'+suffix,palm_centers,
                   [(.060,.043),(.075,.050),(.090,.055),(.088,.050),(.075,.042)],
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
                   'Joint observations fit perspective rays; depth is not recovered ground truth.',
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
        'bilateral_limb_lengths':{'upper_arm':_ARM_UPPER,'forearm':_ARM_FORE,
                                  'thigh':_LEG_THIGH,'shin':_LEG_SHIN},
        'garment_topology':'U_neck_two_armholes_two_straps_open_hem',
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
    target_matrices={}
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
        # Setting PoseBone.matrix against stale evaluated parent matrices
        # made the original setter depend on the preceding frame. In a
        # long hierarchy it displaced fingers by entire body lengths.
        # Convert explicitly using the *desired* parent pose for this
        # frame. Blender handles inherit-scale rules in this native API.
        target_matrices[name]=matrix.copy()
        conversion=({'parent_matrix':target_matrices[parent],
                     'parent_matrix_local':rig.data.bones[parent].matrix_local}
                    if parent else {})
        pb.matrix_basis=rest.convert_local_to_pose(
            matrix,rest.matrix_local,invert=True,**conversion)
        if keyframe:
            pb.keyframe_insert(data_path='location',frame=frame,group=name)
            pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
            pb.keyframe_insert(data_path='scale',frame=frame,group=name)
    bpy.context.view_layer.update()
    evaluated_head_errors={name:(rig.pose.bones[name].head-a).length
                           for name,(a,b,parent) in bones.items()}
    worst_bone=max(evaluated_head_errors,key=evaluated_head_errors.get)
    worst_error=evaluated_head_errors[worst_bone]
    residuals['evaluated_bone_head_max']=worst_error
    if worst_error>1.e-4:
        raise RuntimeError(f'Evaluated pose target mismatch at F{frame}: '
                           f'{worst_bone} head residual {worst_error:.8f}')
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
    rig['gravity_pose_conversion']='explicit_parent_target_to_local_basis'
    actor['head_world_center']=tuple(actor['head'].matrix_world.translation)
    # This checks rig targets only. Geometric contact/cloth collisions need
    # evaluated meshes and actual image/motion evidence in the QA driver.
    return dict(frame=int(frame),shot=shot,landmarks=actor['landmarks'],
                head_world_center=actor['head_world_center'],
                goal_clamp_residuals=residuals,topology_unchanged=True,
                evaluated_bone_head_max=worst_error,
                visual_status='NOT_REVIEWED')
