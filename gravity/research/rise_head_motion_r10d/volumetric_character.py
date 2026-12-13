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
from rise_head_track import source_head_xy

import bpy
from mathutils import Matrix, Quaternion, Vector


VERSION = "gravity_v1_approved_foundation_actor_r10_1"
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
    # Same pure source-space control as the authored V1 head and neck.
    head_xy = source_head_xy(frame,head_xy)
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
    # Positive load is an observed downward image displacement. Undo the
    # measured camera move before intersecting its ray with the head-depth
    # plane; R01/R02's linear image-Y/world-Z shortcut drifted at F8117.
    head = _fit_depth(*_source_point(frame,head_xy[0],head_xy[1]+load[0]),0.)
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
                garment_impact=load[4]/100.,
                head_yaw=.29,head_pitch=.035,hand_curl=.95,
                cup_center=None,transform=None)


def _cup_targets(frame):
    from .cup_stage import cup_state
    from .props import PROFILE,_outer_at
    stage=cup_state(frame)
    cup=_v(stage['bowl_position_actor']);head=_v(stage['head_position_actor'])
    grasp=stage['bowl']['grasp_weight'];rise=head.z-2.84
    wrists={};hand_grips={};fitting={}
    body=stage.get('body_targets_actor',{})
    actor_yaw=stage['actor_transform']['yaw_z']
    to_actor=Matrix.Rotation(-actor_yaw,3,'Z')
    camera_out=to_actor@(_v(stage['camera']['position'])-_v(stage['bowl_position']))
    camera_out.z=0.;camera_out.normalize()
    profile_center_z=(min(q[1] for q in PROFILE[:11])+max(q[1] for q in PROFILE[:11]))*.5
    for side in ('l','r'):
        observed=_v(stage['wrists_local'][side])
        grip_data=stage['grips']['far' if side=='l' else 'near']
        dorsal=_v(grip_data.get('dorsal_normal_actor',
                   Matrix.Rotation(-.36 if side=='l' else .36,3,'Z')@camera_out))
        dorsal.z=0.;dorsal.normalize()
        # At7954 the annotated wrists are below the crop and explicitly
        # inferred. The far dummy point would require a 1.4-unit reach
        # from a 1.11-unit arm. Use a physical relaxed arm while grasp=0;
        # bring it into the observed reach before contact is established.
        relaxed=Vector((-.39 if side=='l' else .39,-.05,1.20))
        reach=_ease(grasp/.60)
        wrist=relaxed.lerp(observed,reach)
        contact=wrist.copy()
        if grasp>0.:
            contact.z=max(cup.z-.235,min(cup.z-.165,contact.z))
            # Both source hands cover the near bowl hemisphere. Their
            # visible fingernails establish dorsal-facing-camera palms;
            # the earlier opposing radial grip was a semantic mistake.
            outward=_v(grip_data.get('contact_normal_actor',contact-cup));outward.z=0.
            screen_right=Vector((0.,0.,1.)).cross(camera_out)
            angle=math.atan2(outward.dot(screen_right),outward.dot(camera_out))
            angle=max(-.85,min(.85,angle))
            outward=(camera_out*math.cos(angle)+screen_right*math.sin(angle)).normalized()
            # Match the physical bowl profile at the upper finger pads.
            # The allowance is pad radius plus the authored small inward
            # flexion of a cup grip, not an arbitrary prop intersection.
            pad_height=max(-.10,min(.115,contact.z+.235-cup.z))
            angle=math.atan2(outward.y,outward.x)
            surface,normal=_outer_at(pad_height+profile_center_z,angle)
            radius=math.hypot(surface.x,surface.y)+.047
            contact.x=cup.x+outward.x*radius;contact.y=cup.y+outward.y*radius
            wrist=wrist.lerp(contact,_ease(grasp))
        wrists[side]=wrist
        hand_grips[side]={'center':cup.copy(),'grasp':grasp,
                          'dorsal':dorsal,'camera_outward':camera_out.copy()}
        fitting[side]={'stage_wrist':tuple(observed),'wrist_target':tuple(wrist),
                       'correction_distance':(wrist-observed).length,
                       'stage_point_observed':False,
                       'wrist_evidence':'inferred_from_palm_cluster_not_a_measured_joint',
                       'palm_visibility':('below_crop' if frame<7959 else
                                          'occluded_far_grip' if side=='l' and frame<7969 else
                                          'visible_cluster_approximate'),
                       'reason':'below_crop_relaxed_reach_then_bowl_profile_contact',
                       'grasp_weight':grasp}
    return dict(head=head,pelvis=_v(body.get('pelvis',(0.,.12,1.38))),
                chest=_v(body.get('chest',(0.,.08,1.90+rise*.5))),
                shoulder_l=_v(body.get('shoulder_l',(-.42,.08,1.98+rise*.5))),
                shoulder_r=_v(body.get('shoulder_r',(.42,.08,1.98+rise*.5))),
                wrist_l=wrists['l'],wrist_r=wrists['r'],
                ankle_l=Vector((-.23,-.02,.13)),
                ankle_r=Vector((.23,.05,.13)),head_yaw=stage['head_yaw'],
                head_pitch=stage['head_pitch'],hand_curl=stage['grips']['hand_curl'],
                hand_grips=hand_grips,grip_fitting=fitting,
                actor_transform_expected=stage['actor_transform'],
                cup_center=cup,transform=None)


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
    # One cloth control moves the loose hem along gravity as the trunk
    # compresses. It is a 3D posture response, not a keyed screen contour.
    compression=_ease((.556-(p['chest'].z-p['pelvis'].z))/.27)
    hem=p['pelvis']+Vector((0.,0.,-.10-.075*compression-p.get('garment_impact',0.)))
    bone('garment.hem',hem,hem+Vector((0,0,.10)),'pelvis')
    markers['garment_hem']=hem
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
        # Two auxiliary roll controls distribute pronation through the
        # forearm. They preserve the same elbow/wrist endpoints and bone
        # lengths; the hand must not twist a continuous wrist all at once.
        bone('forearm_twist_mid.'+suffix,elbow,solved_wrist,'forearm.'+suffix)
        bone('forearm_twist_end.'+suffix,elbow,solved_wrist,'forearm_twist_mid.'+suffix)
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


def _hand_bones(bones,markers,side,curl,shot,grip=None,neutral_bind=False):
    suffix='L' if side=='l' else 'R';wrist=markers['wrist_'+side]
    direction=(Vector((-.72,-.06,.68)) if side=='l'
               else Vector((-.80,.10,.25)))
    if shot=='cup':
        direction=Vector((.48 if side=='l' else -.48,-.05,.88))
    preferred=Vector((.68,0,.72) if shot!='cup' else (1,0,0))
    if neutral_bind:
        direction=(wrist-markers['elbow_'+side]).normalized()
        preferred=Vector((1.,0.,0.))
    if shot=='cup' and grip:
        inward=-_v(grip['dorsal']) if 'dorsal' in grip else grip['center']-wrist
        inward.z=0.
        if inward.length<1.e-5:inward=Vector((1.,0.,0.) if side=='l' else (0.,1.,0.))
        inward.normalize();up=Vector((0.,0.,1.))
        direction=(up+inward*.04).normalized()
        preferred=up.cross(inward)
    basis=_frame_basis(direction,preferred)
    palm_length=.105
    def world(local):return wrist+basis@Vector(local)
    def add(name,a,b,parent):bones[name]=(world(a),world(b),parent)
    add('hand.'+suffix,(0,0,0),(0,palm_length,0),'forearm.'+suffix)
    markers['palm_'+side]=world((0,palm_length*.62,0))
    specs=[]
    # R09's 1.20 length boost made the digits read as four long comb teeth.
    # A single compact proportion profile is shared by bind, fist and grip.
    finger_lengths=tuple(tuple(v*.92 for v in lengths) for lengths in
                         ((.071,.048,.033),(.080,.054,.036),
                          (.074,.051,.034),(.060,.042,.029)))
    for index,(x,lengths) in enumerate(zip((-.069,-.024,.025,.069),finger_lengths)):
        start=Vector((x,palm_length-.010+(.005 if index in (1,2) else 0),0))
        # The loaded fist presents its knuckles to the camera and returns
        # the fingertips toward the palm. R01 curled them behind the hand.
        angles=((1.22*curl,2.18*curl,2.95*curl) if shot!='cup'
                else (.16*curl,.36*curl,.55*curl))
        if neutral_bind:angles=(0.,0.,0.)
        spread=(-.14,-.045,.045,.14)[index] if neutral_bind else 0.
        def finger_points(extra=0.):
            point=start.copy();points=[point.copy()]
            for length,angle,gain in zip(lengths,angles,(.65,1.0,1.3)):
                bent=angle+extra*gain
                step=Vector((math.sin(spread)*math.cos(bent),
                             math.cos(spread)*math.cos(bent),math.sin(bent)))
                point=point+step*length
                points.append(point.copy())
            return points
        extra=0.
        if shot=='cup' and grip and grip['grasp']>.0:
            from .props import PROFILE,_outer_at
            center_z=(min(q[1] for q in PROFILE[:11])+max(q[1] for q in PROFILE[:11]))*.5
            pad_radius=.011 if index!=3 else .009
            def pad_gap(value):
                point=world(finger_points(value)[-1])-grip['center']
                z=max(-.1319,min(.1379,point.z+center_z))
                surface,normal=_outer_at(z,math.atan2(point.y,point.x));surface.z-=center_z
                return (point-surface).dot(normal)-pad_radius
            low,high=0.,None
            # Fit each digit to the same actual bowl surface using joint
            # flexion. Shorter outside fingers need more wrap than the
            # middle finger; moving one whole flat hand left them floating.
            # On a flared bowl, large flexion can lower the fingertip into
            # a narrower section and make the gap positive again. Search
            # the first crossing, rather than assuming a monotone gap.
            if pad_gap(low)>0.:
                for step in range(1,33):
                    candidate=.85*step/32.
                    if pad_gap(candidate)<=0.:
                        high=candidate;break
                    low=candidate
            if high is not None:
                for _ in range(18):
                    middle=(low+high)*.5
                    if pad_gap(middle)>0.:low=middle
                    else:high=middle
                extra=(low+high)*.5*_ease(grip['grasp'])
        local_points=finger_points(extra)
        names=[]
        for joint,(a,b) in enumerate(zip(local_points,local_points[1:]),1):
            name=f'finger{index+1}.{joint}.{suffix}';names.append(name)
            add(name,a,b,'hand.'+suffix if joint==1 else names[-2])
        if shot=='cup':markers[f'finger{index+1}_tip_{side}']=world(local_points[-1])
        specs.append((names,[world(q) for q in local_points],.0225 if index!=3 else .019))
    sign=-1. if side=='l' else 1.
    thumb=[Vector((sign*.071,.036,-.012))]
    # Opposed thumb retains a metacarpal plus two phalanges, separately
    # articulated; it is not a fifth parallel finger.
    thumb_segments=((Vector((sign*.78,.50,.36)),.073),
                    (Vector((-sign*.12,.64,.76)),.055),
                    (Vector((-sign*.58,.34,.74)),.038))
    if shot=='cup' and not neutral_bind:
        # The opposed thumb folds toward the inner bowl/palm, instead of
        # displaying an unrelated protruding hook between the two hands.
        thumb_segments=((Vector((sign*.50,.44,.74)),.073),
                        (Vector((-sign*.70,.50,.52)),.055),
                        (Vector((-sign*.80,.38,.45)),.038))
    for d,length in thumb_segments:
        thumb.append(thumb[-1]+d.normalized()*length)
    names=[]
    for i,(a,b) in enumerate(zip(thumb,thumb[1:]),1):
        name=f'thumb.{i}.{suffix}';names.append(name)
        add(name,a,b,'hand.'+suffix if i==1 else names[-2])
    if shot=='cup':markers['thumb_tip_'+side]=world(thumb[-1])
    specs.append((names,[world(q) for q in thumb],.026))
    return basis,specs


def _mesh(name,vertices,faces,weights,material,rig,collection,kind):
    mesh=bpy.data.meshes.new(name+'Mesh');mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    # The armature modifier deforms relative to object space. Parenting is
    # separately required for a whole-actor rig-object turn/translation.
    # At the identity bind used here this preserves the exact rise mesh.
    obj.parent=rig;obj.matrix_parent_inverse=Matrix.Identity(4)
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
          sides=16,caps=True,kind='anatomical_loft',preferred=(1,0,0),section_frames=None):
    centers=[_v(c) for c in centers];vertices=[];weights=[];faces=[]
    for i,(center,radius,weight_map) in enumerate(zip(centers,radii,ring_weights)):
        before=centers[max(0,i-1)];after=centers[min(len(centers)-1,i+1)]
        basis=section_frames[i] if section_frames is not None else _frame_basis(after-before,preferred)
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
        solid.offset=0.;solid.use_even_offset=False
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
            if kind=='articulated_finger_volume' and segment==0 and t<.50:
                # A real knuckle/web belongs gradually to the first
                # phalanx. Nearest-surface transfer from a rigid capped
                # finger otherwise folds the palm-facing root at a fist.
                digit=_ease(t/.50);hand='hand.'+own.rsplit('.',1)[-1]
                blend={name:value*digit for name,value in blend.items()}
                blend[hand]=1.-digit
            weights.append(blend)
    return _loft(name,centers,radii,weights,material,rig,collection,sides,caps,kind)


def _torso_weights(t,cloth=False):
    """Smooth deformation ownership along the actual trunk, not screen Y."""
    controls=((0.,'garment.hem' if cloth else 'pelvis'),
              (.30,'spine.lower'),(.68,'spine.upper'),(1.,'chest'))
    for (a,na),(b,nb) in zip(controls,controls[1:]):
        if t<=b:
            blend=max(0.,min(1.,(t-a)/(b-a)))
            return {na:1.-blend,nb:blend}
    return {'chest':1.}


def _torso_section(pelvis,chest,shoulder_axis,t):
    """Gravity-aligned hip sections blend into the actual shoulder axis.

    A crouching torso's centerline is oblique. Making every cross-section
    perpendicular to that line tilted the entire hem down toward the knee
    and created R02's pointed triangular skirt. Cross-section orientation
    now follows pelvis/shoulder anatomy independently of the centerline.
    """
    right=Vector((1.,0.,0.)).lerp(shoulder_axis.normalized(),_ease(t)).normalized()
    front=Vector((right.y,-right.x,0.)).normalized()
    up=front.cross(right).normalized()
    basis=Matrix(((right.x,up.x,front.x),(right.y,up.y,front.y),(right.z,up.z,front.z)))
    start=pelvis+Vector((0.,0.,-.10));end=chest+Vector((0.,0.,.14))
    center=start.lerp(end,t)+Vector((0.,.05*math.sin(math.pi*t),0.))
    return center,basis


def _chest_frame(markers):
    """Full anatomical shoulder frame, including standing/crouched roll."""
    right=(markers['shoulder_r']-markers['shoulder_l']).normalized()
    front=Vector((right.y,-right.x,0.)).normalized()
    up=front.cross(right).normalized()
    return Matrix(((right.x,up.x,front.x),(right.y,up.y,front.y),
                   (right.z,up.z,front.z)))


def _tank_garment(pelvis,chest,shoulder_axis,materials,rig,collection,markers):
    """A single connected soft garment: hem, curved neck and short sleeves.

    The earlier asset put outlined rigid sleeve cylinders beside a separate
    chest panel.  Here the sleeve rows are welded to the actual armhole
    boundary, and shoulder/clavicle weights carry the cloth into a standing
    pose. No capped shoulder geometry or per-frame topology is generated.
    """
    us=(-1.,-.90,-.80,-.70,-.62,-.54,-.44,-.32,-.20,-.10,0.,
        .10,.20,.32,.44,.54,.62,.70,.80,.90,1.)
    rows=(0.,.15,.30,.45,.58,.70,.82,.92,1.)
    vertices=[];weights=[];faces=[];indices={};positions={};panel_weights={}
    def cross_width(t):
        return .335+.055*math.sin(math.pi*min(1.,t))+.015*t
    def append(point,weight):
        index=len(vertices);vertices.append(tuple(point));weights.append(dict(weight))
        return index
    for panel,sign in (('front',1.),('back',-1.)):
        grid=[];coords=[];all_weights=[]
        for ri,row in enumerate(rows):
            ids=[];points=[];row_weights=[]
            for ci,u in enumerate(us):
                # A smooth, centered scoop follows the chest anatomy. A
                # shifted piecewise V had put a pointed armor plate below
                # the neck at the close cup camera.
                top=(.52+.48*min(1.,abs(u)/.62)**2 if panel=='front'
                     else .88+.12*abs(u))
                t=row if row<=.45 else .45+(row-.45)/.55*(top-.45)
                width=cross_width(t)
                side_open=max(0.,(t-.45)/.55)*.095*abs(u)**6
                depth=(.165*math.sqrt(max(0.,1.-u*u))+side_open)*sign
                center,basis=_torso_section(pelvis,chest,shoulder_axis,t)
                point=center+basis.col[0]*(width*u)+basis.col[2]*depth
                hem_height=pelvis.z-.10;neck_bind_height=chest.z-.23
                cw=max(0.,min(1.,(point.z-hem_height)/
                               max(.25,neck_bind_height-hem_height)))
                lateral=max(_ease((abs(u)-.18)/.82)*_ease((t-.35)/.65),
                            _ease((abs(u)-.65)/.35)*_ease((t-.25)/.20))
                sw=cw*lateral*.75;aw=cw*lateral*.20
                suffix='L' if u<0 else 'R'
                wm={'garment.hem':1.-cw,'chest':cw-sw-aw,
                    'clavicle.'+suffix:sw,'upper_arm.'+suffix:aw}
                if panel=='back' and abs(u)==1. and row<=.45:
                    ids.append(indices['front'][ri][ci])
                else:ids.append(append(point,wm))
                points.append(point);row_weights.append(wm)
            grid.append(ids);coords.append(points);all_weights.append(row_weights)
        for r in range(len(rows)-1):
            for c in range(len(us)-1):
                q=(grid[r][c],grid[r][c+1],grid[r+1][c+1],grid[r+1][c])
                faces.append(q if panel=='front' else tuple(reversed(q)))
        indices[panel]=grid;positions[panel]=coords;panel_weights[panel]=all_weights
    bridge={}
    for c,u in enumerate(us):
        if abs(u)<.62:continue
        center=(positions['front'][-1][c]+positions['back'][-1][c])*.5+Vector((0,0,.018))
        suffix='L' if u<0 else 'R'
        bridge[c]=append(center,{'chest':.10,'clavicle.'+suffix:.90})
    for c in (*range(0,4),*range(16,20)):
        faces.extend(((indices['front'][-1][c],indices['front'][-1][c+1],
                       bridge[c+1],bridge[c]),
                      (bridge[c],bridge[c+1],indices['back'][-1][c+1],
                       indices['back'][-1][c])))
    cuff_loops={}
    for side,c in (('l',0),('r',len(us)-1)):
        suffix='L' if side=='l' else 'R'
        # Front/back share the axilla vertex at row .45. This is one
        # closed armhole loop, not coincident surfaces with hidden caps.
        loop=[indices['front'][r][c] for r in range(3,len(rows))]
        loop.append(bridge[c])
        loop.extend(indices['back'][r][c] for r in reversed(range(4,len(rows))))
        shoulder=markers['shoulder_'+side];elbow=markers['elbow_'+side]
        direction=(elbow-shoulder).normalized()
        basis=_frame_basis(direction,shoulder_axis)
        center=sum((_v(vertices[i]) for i in loop),Vector())/len(loop)
        # Preserve cyclic armhole correspondence, then spread it into a
        # smooth cuff rather than welding an unrelated circular cylinder.
        angles=[]
        for index in loop:
            q=_v(vertices[index])-center
            angles.append(math.atan2(q.dot(basis.col[2]),q.dot(basis.col[0])))
        old=loop
        length=.175 if side=='l' else .120
        for fraction in (.35,.70,1.):
            ring=[]
            ring_center=shoulder+direction*(length*fraction)
            for index,angle in zip(loop,angles):
                radius_x=.133-.009*fraction;radius_z=.130-.008*fraction
                cuff_point=ring_center+basis@Vector((radius_x*math.cos(angle),0.,
                                                     radius_z*math.sin(angle)))
                initial=_v(vertices[index])
                point=initial.lerp(cuff_point,_ease(fraction))
                blend=_ease(fraction)
                wm={name:value*(1.-blend) for name,value in weights[index].items()}
                wm['upper_arm.'+suffix]=wm.get('upper_arm.'+suffix,0.)+blend
                ring.append(append(point,wm))
            for j in range(len(loop)):
                k=(j+1)%len(loop)
                face=(old[j],old[k],ring[k],ring[j])
                faces.append(face if side=='l' else tuple(reversed(face)))
            old=ring
        cuff_loops[suffix]=old
    garment=_mesh('GravityShirt',vertices,faces,weights,materials['shirt'],rig,
                  collection,'connected_curved_neck_shoulders_and_short_sleeves')
    # Recompute connected-surface winding once before Solidify. It cannot
    # invent caps over the neck, lower hem or sleeve openings.
    import bmesh
    bm=bmesh.new();bm.from_mesh(garment.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(garment.data);bm.free();garment.data.update()
    garment['gravity_outline_thickness_hint']=.018
    smooth=garment.modifiers.new('Soft garment subdivision','SUBSURF')
    smooth.subdivision_type='CATMULL_CLARK';smooth.levels=1;smooth.render_levels=1
    thick=garment.modifiers.new('GarmentThickness','SOLIDIFY')
    # Folded sleeve normals can make even-offset angle compensation
    # unbounded. The actual R05 F7990/F8064 meshes displaced up to 1.043m
    # for an 8mm shell. Constant-normal thickness keeps each side at 4mm.
    thick.thickness=.008;thick.offset=0.;thick.use_even_offset=False
    trims=[]
    # One continuous neckline binder, with the same skinned points and
    # ownership as the garment boundary. Subdivision rounds the cloth edge;
    # the narrow binder carries the intentional illustrated neckline.
    neck_loop=indices['front'][-1][4:17]+[bridge[16]]
    neck_loop+=list(reversed(indices['back'][-1][4:17]))+[bridge[4]]
    neck_loop.append(neck_loop[0])
    pts=[_v(vertices[i]) for i in neck_loop];ws=[weights[i] for i in neck_loop]
    trims.append(_loft('GravityNeckBinding',pts,[.007]*len(pts),ws,
                      materials['ink'],rig,collection,sides=8,
                      kind='continuous_curved_garment_neck_binding'))
    for suffix,loop in cuff_loops.items():
        loop=loop+[loop[0]]
        trims.append(_loft('GravityCuffBinding.'+suffix,
                          [_v(vertices[i]) for i in loop],[.0055]*len(loop),
                          [weights[i] for i in loop],materials['ink'],rig,
                          collection,sides=8,kind='continuous_sleeve_cuff_binding'))
    return garment,trims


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


def _nail_ink(materials):
    """Muted native line material; it is a detail, never an outline shell."""
    if 'skin_detail' in materials:return materials['skin_detail']
    from .materials import linear_rgba
    name='GRAVITY_VOL_skin_detail_4'
    existing=bpy.data.materials.get(name)
    if existing:return existing
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links;nodes.clear()
    path=nodes.new('ShaderNodeLightPath')
    ink=nodes.new('ShaderNodeEmission');ink.inputs['Color'].default_value=linear_rgba('777080')
    clear=nodes.new('ShaderNodeBsdfTransparent')
    mix=nodes.new('ShaderNodeMixShader');out=nodes.new('ShaderNodeOutputMaterial')
    links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
    links.new(clear.outputs[0],mix.inputs[1]);links.new(ink.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],out.inputs['Surface'])
    mat['gravity_image_inputs']=0;mat['gravity_geometry_role']='muted_dorsal_nail_ink'
    return mat


def _nails(suffix,basis,finger_specs,materials,rig,collection):
    """Small skinned dorsal nail arcs establish the observed hand facing."""
    result=[];ink=_nail_ink(materials)
    for index,(names,points,radius) in enumerate(finger_specs[:4],1):
        axis=(points[-1]-points[-2]).normalized()
        frame=_frame_basis(axis,basis.col[0]);right=frame.col[0];dorsal=-frame.col[2]
        center=points[-2].lerp(points[-1],.58)+dorsal*(radius*.69+.0015)
        # A rounded U is open toward the finger base. Thin geometry rather
        # than a screen-space icon follows the distal phalanx at any view.
        vertices=[];weights=[];faces=[]
        for i in range(19):
            angle=-.10*math.pi+1.20*math.pi*i/18.
            radial=right*(math.cos(angle)*radius*.55)+axis*(math.sin(angle)*.012)
            for width in (-.0013,.0013):
                normal=(right*math.cos(angle)+axis*math.sin(angle)).normalized()
                point=center+radial+normal*width
                vertices.append(tuple(point));weights.append({names[-1]:1.})
            if i:faces.append((2*i-2,2*i,2*i+1,2*i-1))
        obj=_mesh(f'GravityNail{index}.{suffix}',vertices,faces,weights,ink,rig,
                  collection,'dorsal_nail_surface_ribbon')
        obj['gravity_no_outline']=True
        result.append(obj)
    return result


def build_actor(materials: dict) -> dict:
    """Build a fixed actor with neutral arms on the source F8058 body bind.

    Required keys: skin, shirt, pants, ink. Root applies outlines once after
    this call; ``outline_objects`` excludes hidden body/cuff duplicates.
    Returned ``head`` is a unit-scale local-origin sphere for face.py.
    """
    required=('skin','shirt','pants','ink')
    missing=[key for key in required if key not in materials]
    if missing:raise KeyError('Actor material keys missing: '+','.join(missing))
    collection=bpy.data.collections.new('GravityV1VolumetricActor')
    bpy.context.scene.collection.children.link(collection)
    rest_targets=_rise_targets(8058)
    # The far source arm folds back near itself. Unioning it in that pose
    # creates an unintended skin bridge/handle. Both arms must be open at
    # asset construction, as well as the fingers. Authored shot targets
    # below remain unchanged; the completed rig poses them after build.
    for side,sign in (('l',-1.),('r',1.)):
        shoulder=rest_targets['shoulder_'+side]
        elbow=shoulder+Vector((sign*.65,.04,-.76)).normalized()*_ARM_UPPER
        wrist=elbow+Vector((sign*.18,-.08,-.98)).normalized()*_ARM_FORE
        rest_targets['fitted_joints']['elbow_'+side]=elbow
        rest_targets['fitted_joints']['wrist_'+side]=wrist
        rest_targets['wrist_'+side]=wrist
    bones,markers,residuals=_skeleton(rest_targets)
    hands={}
    for side in ('l','r'):
        # An open, separated neutral bind lets the one-time union retain
        # real interdigital webs. Remeshing a closed fist would fuse digits.
        hands[side]=_hand_bones(bones,markers,side,0.,'rise',neutral_bind=True)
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
    shirt,trims=_tank_garment(
        pelvis,chest,shoulder_axis,materials,rig,collection,markers)
    keep(shirt)
    for obj in trims:keep(obj,False)
    torso_ts=(0.,.20,.42,.66,.84,1.)
    torso_sections=[_torso_section(pelvis,chest,shoulder_axis,t) for t in torso_ts]
    from .torso_neck import build_torso_neck
    from .neckline_anchor import bind_neckline_to_cage
    torso_neck,torso_neck_receipt=build_torso_neck(
        materials['skin'],rig,collection,rest_targets,markers,torso_sections)
    keep(torso_neck,False)
    neckline_binder=next(o for o in trims if o.name=='GravityNeckBinding')
    neckline_receipt=bind_neckline_to_cage(shirt,neckline_binder,torso_neck,rig)
    from .pants_cage import build_pants
    pants,pants_receipt=build_pants(materials['pants'],rig,collection,
                                  rest_targets,markers,shirt)
    keep(pants)
    for side in ('l','r'):
        suffix='L' if side=='l' else 'R'
        shoulder,elbow,wrist=(markers[k+'_'+side] for k in ('shoulder','elbow','wrist'))
        arm=_chain_loft('GravityArmSource.'+suffix,[shoulder,elbow,wrist],
                   ['upper_arm.'+suffix,'forearm.'+suffix],
                   [(.112,.115),(.092,.096),(.064,.070)],
                   materials['skin'],rig,collection,sides=20)
        # R06 private: explicit hand ports consume this unchanged-bone arm cage.
        hip,knee,ankle=(markers[k+'_'+side] for k in ('hip','knee','ankle'))
        for obj in _foot(side,markers,materials['skin'],rig,collection):keep(obj)
        basis,finger_specs=hands[side]
        from .hand_cage import build_connected_hand, fit_rest_nails
        skin=build_connected_hand(arm,rig,collection,materials['skin'],suffix,
                                  wrist,elbow,basis,finger_specs)
        skin['gravity_actor_version']=VERSION+' R06_PRIVATE_HAND_CAGE'
        keep(skin)
        nails=_nails(suffix,basis,finger_specs,materials,rig,collection)
        fit_rest_nails(nails,skin)
        for nail in nails:keep(nail,False)
    head=keep(_sphere_head(materials['skin'],rig,collection,rest_targets['head']))
    actor=dict(rig=rig,head=head,objects=objects,outline_objects=outline,
               collection=collection,rest_bones=bones,landmarks={},controls=list(bones),
               hand_rest_bases={side:value[0] for side,value in hands.items()},
               rest_chest_frame=_chest_frame(markers),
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
    # Code provenance travels with the actual actor build receipt. Hash at
    # build time so a later integrated copy records the files it truly ran.
    import hashlib
    from pathlib import Path
    source_dir=Path(__file__).resolve().parent
    surface_code_sha256={name:hashlib.sha256((source_dir/name).read_bytes()).hexdigest()
                        for name in ('character.py','hand_cage.py','torso_neck.py','neckline_anchor.py','pants_cage.py')}
    actor['surface_receipts']={'torso_neck':torso_neck_receipt,'neckline_anchor':neckline_receipt,
                               'pants':pants_receipt,
                               'code_sha256':surface_code_sha256,
                               'status':'R07_SURFACE_CANDIDATE_NO_VISUAL_OR_CONTACT_APPROVAL'}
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
        'garment_topology':'one_connected_curved_neck_shoulders_sleeves_open_hem',
        'hand_skin_topology':'R06_explicit_shared_vertex_palm_finger_ports_thumb_web',
        'surface_revision':{
            'version':'R07_CONNECTED_PANTS_AND_BOUNDED_CLOTH_THICKNESS',
            'code_sha256':surface_code_sha256,
            'hand_subdivision_after_armature':1,
            'pants':{key:pants_receipt[key] for key in
                     ('version','vertex_count','quad_count','intended_boundary_loops',
                      'removed_source_objects','shirt_modified')},
            'cloth_thickness_policy':'CONSTANT_NORMAL_OFFSET_EVEN_COMPENSATION_DISABLED',
            'torso_neck':{key:torso_neck_receipt[key] for key in
                          ('version','vertices','quads','rings','neck_chest_shared_vertex_surface',
                           'internal_junction_caps','per_frame_rebuilds')},
            'neckline_anchor':{key:neckline_receipt[key] for key in
                               ('version','boundary_unique_vertices','transition_vertices',
                                'rest_max_displacement_m','front_back_U_lateral_up_profile_max_change_m',
                                'binder_centres_and_weights_shared_with_cloth','per_frame_pushout')},
            'contact_status':'UNAPPROVED_RETAINED_ARTICULATION_HAS_MEASURED_GAPS',
            'visual_status':'ACTUAL_GITHUB_SOURCE_COMPARISON_REQUIRED'},
        'hand_build_metrics':{o.name:{'vertices':len(o.data.vertices),
                                    'seconds':float(o.get('gravity_build_seconds',0.)),
                                    'voxel_size':float(o.get('gravity_voxel_size',0.)),
                                    'transfer_max_distance':float(o.get('gravity_weight_transfer_max_distance',0.))}
                              for o in objects if o.get('gravity_geometry_role')=='connected_arm_palm_webbing_five_digits'},
        'garment_controls':'gravity_aligned_hem_to_shoulder_sections_plus_posture_sag_bone',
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
    hand_shot='cup' if shot=='cup' else 'rise';hand_bases={}
    for side in ('l','r'):
        hand_bases[side]=_hand_bones(
            bones,markers,side,targets['hand_curl'],hand_shot,
            targets.get('hand_grips',{}).get(side))[0]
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
        if name=='chest':
            # A translation-only chest left the crouched bind's shoulder
            # plane slanted while both cup shoulders stood level. Rotate
            # the entire upper garment by the same anatomical frame used
            # to build it; child joint targets remain explicit below.
            old_frame=actor['rest_chest_frame'];new_frame=_chest_frame(markers)
            rotation=(new_frame@old_frame.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
        if name.startswith('forearm_twist_'):
            side='l' if name.endswith('.L') else 'r';suffix=side.upper()
            old_frame=_frame_basis(rest_direction,actor['hand_rest_bases'][side].col[0])
            new_frame=_frame_basis(direction,hand_bases[side].col[0])
            fully_turned=(new_frame@old_frame.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
            unturned=target_matrices['forearm.'+suffix].to_quaternion()
            rotation=unturned.slerp(fully_turned,.5 if '_mid.' in name else 1.)
        if name.startswith(('hand.','finger','thumb.')):
            # Joint positions alone do not determine palm facing. Preserve
            # the full local hand frame while pronating around the bowl;
            # otherwise a minimal bone-direction rotation leaves the
            # fingers sideways or curling away from the contact surface.
            side='l' if name.endswith('.L') else 'r'
            rest_hand=rig.data.bones['hand.'+('L' if side=='l' else 'R')]
            rest_basis=actor.get('hand_rest_bases',{}).get(side)
            if rest_basis is None:
                rest_basis=_frame_basis(rest_hand.tail_local-rest_hand.head_local,(.68,0,.72))
            old_frame=_frame_basis(rest_direction,rest_basis.col[0])
            new_frame=_frame_basis(direction,hand_bases[side].col[0])
            rotation=(new_frame@old_frame.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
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
    actor['landmarks_space']='ARMATURE_LOCAL'
    actor['landmarks_world']={name:tuple(rig.matrix_world@point) for name,point in markers.items()}
    actor['grip_fitting']=targets.get('grip_fitting',{})
    actor['pose_residuals']=residuals;actor['current_shot']=shot
    actor['current_frame']=int(frame)
    rig['source_frame']=int(frame);rig['source_shot']=shot
    rig['gravity_pose_candidate']=True
    rig['gravity_pose_conversion']='explicit_parent_target_to_local_basis'
    actor['head_world_center']=tuple(actor['head'].matrix_world.translation)
    if actor.get('garment_kinematic'):
        from .garment_kinematic import update_pose as update_garment_pose
        update_garment_pose(actor,int(frame),shot,keyframe=keyframe)
    # This checks rig targets only. Geometric contact/cloth collisions need
    # evaluated meshes and actual image/motion evidence in the QA driver.
    return dict(frame=int(frame),shot=shot,landmarks=actor['landmarks'],
                landmarks_space=actor['landmarks_space'],
                landmarks_world=actor['landmarks_world'],
                grip_fitting=actor['grip_fitting'],
                head_world_center=actor['head_world_center'],
                goal_clamp_residuals=residuals,topology_unchanged=True,
                evaluated_bone_head_max=worst_error,
                visual_status='NOT_REVIEWED')
