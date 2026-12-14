"""Source lower-view contact/stage controls over retained V1 anatomy."""
import math
import bpy
from mathutils import Vector,Matrix
from research.office_actor_r15_staging.office_actors import _track,_camera_point,_pose,RADIUS
from research.office_actor_r15_staging import office_actors as base
jaw_contact=base.jaw_contact
VERSION='OFFICE_R17_COUPLED_LOWER_CONTACT_AND_BODY_PROPORTIONS'
_ORIGINAL_ANCHOR=jaw_contact.ANCHOR.copy()
_ORIGINAL_ORIENTATION=jaw_contact.ORIENTATION.copy()
def lower_depth(frame):
    return _track([(346,1.01),(350,1.05),(354,1.15)],frame)[0]
def contact_prepare(hero,protagonist,frame):
    rotation=Matrix.Rotation(math.radians(20.),3,'X') if frame>=346 else Matrix.Identity(3)
    try:
        jaw_contact.ANCHOR=jaw_contact.HEAD+rotation@(_ORIGINAL_ANCHOR-jaw_contact.HEAD)
        jaw_contact.ORIENTATION=rotation@_ORIGINAL_ORIENTATION
        return jaw_contact.prepare(hero,protagonist)
    finally:
        jaw_contact.ANCHOR=_ORIGINAL_ANCHOR.copy();jaw_contact.ORIENTATION=_ORIGINAL_ORIENTATION.copy()

def set_frame(pair,frame,*,keyframe=False):
    frame=int(frame)
    if not 309<=frame<=354:raise ValueError('Adult pair is scoped to exact source309–354')
    scene=pair['scene'];camera=pair['office']['camera'];scene.frame_set(frame)
    x,y,r=_track(pair['head_track'],frame);hx,hy=_track(pair['contract']['hero_head_track'],frame)
    focal=1920*camera.data.lens/camera.data.sensor_width
    insert=313<=frame<=315
    nominal_depth=focal*RADIUS/r
    stage=pair['contract'].get('stage_depth_track',{})
    depth=.42 if insert else float(stage.get(str(frame),nominal_depth))
    # The reference is an illustrated stage. Its screen size cannot uniquely
    # determine metric depth: fixed-radius depth put the R11 heads through
    # ceilings and bodies behind source-foreground furniture. Solve scale
    # WITH visibility-constrained world depth while retaining the same adult
    # anatomy, actual geometry, rig and grip, and real scene occlusion.
    scale=depth*r/(focal*RADIUS)
    protagonist=pair['protagonist'];hero=pair['hero']
    family='corridor' if 326<=frame<=335 else ('lower' if frame>=346 else 'first')
    hero_controls=pair['contract']['r14_pose_design']['pose_families'][family]
    hero['pose_controls']=hero_controls
    hero['grip_pose_family']=family
    hero['r17_frame']=frame
    head_world=_camera_point(camera,x,y,depth)
    hero_world=_camera_point(camera,hx,hy,depth)
    for actor,target in ((protagonist,head_world),(hero,hero_world)):
        if actor['hero']:
            yaw=math.pi/2+camera.rotation_euler.z+hero_controls['relative_yaw_rad']
            rotation=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(hero_controls['forward_lean_rad'],3,'X')
            actor_scale=scale*hero_controls['illustration_scale']
            # Resolve the unsupported equal-camera-depth assumption for
            # the two actors with one shared window-pan shot relation (source cut F316). The
            # whole hero's projection stays unchanged before arm/contact IK.
            relative_depth=(lower_depth(frame) if frame>=346 else (1.015 if 316<=frame<=325 else 1.))
            origin=camera.matrix_world.translation
            target=origin+(target-origin)*relative_depth
            actor_scale*=relative_depth
        else:
            rotation=Matrix.Rotation(actor['yaw'],3,'Z');actor_scale=scale
        actor['rig'].scale=(actor_scale,)*3
        actor['rig'].rotation_euler=rotation.to_euler()
        actor['rig'].location=target-rotation@(actor['joints']['head']*actor_scale)
        if keyframe:
            for path in ('location','rotation_euler','scale'):
                actor['rig'].keyframe_insert(data_path=path,frame=frame)
    bpy.context.view_layer.update()
    grip=contact_prepare(hero,protagonist,frame)
    pose_receipts={'protagonist':_pose(protagonist,grip,frame,keyframe=keyframe),
                   'hero':_pose(hero,grip,frame,keyframe=keyframe)}
    hidden=frame in pair['contract']['hide_pair_frames']
    for actor in (protagonist,hero):
        for obj in actor['objects']:
            view=obj.get('gravity_head_view')
            obj.hide_render=hidden or bool(view and view!=('rear' if 326<=frame<=335 else 'side'))
        if keyframe:
            for obj in actor['objects']:obj.keyframe_insert(data_path='hide_render',frame=frame)
    for mat in pair['materials'].values():
        if not mat.use_nodes:continue
        node=mat.node_tree.nodes.get('Source graphic impact mode')
        if node:
            node.inputs[0].default_value=1. if insert else 0.
            if keyframe:node.inputs[0].keyframe_insert(data_path='default_value',frame=frame)
    star=pair['star'];star.hide_render=not insert
    center={313:(826,263),314:(881,410),315:(936,548)}.get(frame,(826,263))
    star.location=((center[0]-960)/focal*.38,(540-center[1])/focal*.38,-.38)
    star.scale=(62/focal*.38,76/focal*.38,1)
    star.rotation_euler.z=.04 if frame==315 else .10
    if keyframe:
        for path in ('location','rotation_euler','scale','hide_render'):star.keyframe_insert(data_path=path,frame=frame)
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    def px(point):
        v=world_to_camera_view(scene,camera,point);return [v.x*1920,(1-v.y)*1080,v.z]
    ph=protagonist['head'].matrix_world.translation;hh=hero['head'].matrix_world.translation
    actual_grip=hero['rig'].matrix_world@hero['rig'].pose.bones['hand.L'].matrix@Vector((0,.080,0))
    # hand local +Y follows the rest hand -Y axis. Directly evaluate the rest
    # grip-center point through the complete pose/rest transform to avoid a
    # misleading hand-bone-axis approximation in the receipt.
    hand_rest=hero['rig'].data.bones['hand.L'].matrix_local
    actual_grip=hero['rig'].matrix_world@hero['rig'].pose.bones['hand.L'].matrix@hand_rest.inverted()@hero['grip_center_rest']
    receipt={'version':VERSION,'frame':frame,'reference_pixels':0,'source_sha256':pair['source_sha256'],
             'protagonist_head_source_px':[x,y,r],'protagonist_head_native_center_px':px(ph),
             'hero_head_source_px':[hx,hy],'hero_head_native_center_px':px(hh),
             'protagonist_world_head':list(ph),'hero_world_head':list(hh),
             'native_grip_neck_gap_m':(actual_grip-grip).length,'pose_residuals':pose_receipts,
             'neck_grip_local_surface_target':hero['jaw_contact']['body_target'],
             'native_stage_depth_m':depth,'native_uniform_illustration_scale':scale,
             'hero_pose_family':family,'hero_pose_controls':dict(hero_controls),
             'hero_relative_depth':lower_depth(frame) if frame>=346 else (1.015 if 316<=frame<=325 else 1.),
             'hero_head_view':'rear' if 326<=frame<=335 else 'side',
             'nominal_fixed_radius_depth_m':nominal_depth,
             'graphic_insert':insert,'source_occlusion_hidden':hidden,'actors_renderable':True,
             'actor_design':'INDEPENDENT_ADULT_PAIR_NOT_CUP_CHILD','visual_status':'UNRENDERED_NOT_APPROVED',
             'motion_status':'NOT_VISUALLY_APPROVED'}
    pair['frame_state']=receipt
    return receipt

from volumetric.character import _solve_two

def arm(hero,shoulder,goal,pole):
    """Smallest feasible elbow-pole swing about the fixed-length arm orbit.

    A common capsule/sphere constraint replaces an elbow plane that passes
    through the other actor's head. Candidate angles stay within80 degrees
    of the original pose. Infeasibility is reported, never hidden by stretch.
    Actual evaluated mesh/head and self-intersection tests remain required.
    """
    l1=hero['bone_lengths']['upper_arm.L'];l2=hero['bone_lengths']['forearm.L']
    elbow,wrist,error=_solve_two(shoulder,goal,l1,l2,pole)
    head=hero['jaw_contact']['head_local_hero'];radius=hero['jaw_contact']['head_radius_hero']
    axis=(wrist-shoulder).normalized();distance=(wrist-shoulder).length
    along=(l1*l1-l2*l2+distance*distance)/(2*distance)
    center=shoulder+axis*along;circle=(elbow-center).length
    a=(elbow-center).normalized();b=axis.cross(a).normalized();profile=hero['arm_radius_profile']
    def lerp_radius(t,keys):
        for (ta,ra),(tb,rb) in zip(keys,keys[1:]):
            if t<=tb:return ra+(rb-ra)*(t-ta)/(tb-ta)
        return keys[-1][1]
    upper=list(zip((0,.15,.4,.72,1),profile[:5]))
    lower=list(zip((0,.14,.40,.70,1),(profile[4],*profile[5:])))
    def candidate(theta):
        joint=center+circle*(a*math.cos(theta)+b*math.sin(theta))
        margin=1.e9
        for start,end,keys in ((shoulder,joint,upper),(joint,wrist,lower)):
            for i in range(21):
                t=i/20;rr=lerp_radius(t,keys)
                margin=min(margin,(start.lerp(end,t)-head).length-radius-rr)
        return joint,margin
    options=[]
    for degree in range(-80,81):
        angle=math.radians(degree);joint,margin=candidate(angle)
        options.append((angle,joint,margin))
    feasible=[o for o in options if o[2]>=.003]
    # F330 source elbow is a weak region (583,432)+/-6px. One
    # corridor pose prior supplies its plane; the source hand/palm region
    # is not relabelled as a wrist or forced into the arm IK.
    preferred=(math.radians(_track([(346,20.),(350,38.),(354,-70.)],hero['r17_frame'])[0]) if hero.get('grip_pose_family')=='lower' else (math.radians(32.) if hero.get('grip_pose_family')=='corridor' else 0.))
    selected=min(feasible,key=lambda o:abs(o[0]-preferred)) if feasible else max(options,key=lambda o:(o[2],-abs(o[0]-preferred)))
    angle,joint,margin=selected
    hero['arm_clearance_diagnostic']={'elbow_pole_swing_rad':angle,'elbow_pole_prior_rad':preferred,'capsule_head_minimum_margin_m':margin,
      'capsule_feasible_within_80degree_swing':bool(feasible),'fixed_link_reach_error_m':error}
    return joint,wrist,error
