"""Bounded native staging of the frozen cleaner in the fixed corridor.

This is a first production candidate, not a recovered 3D performance. Sparse
manually observed source anchors drive root placement and ordinary fixed-link
articulation. No source file is read, no projected contour is made into a mesh,
and no render or camera-fit code is called here. All 60 forward poses are baked.
"""
from __future__ import annotations

import math
import bpy
from mathutils import Matrix, Vector
from research import cleaner_character_r02 as cleaner
from research.cleaner_character_r02 import character
from . import environment

VERSION = 'GRAVITY_V1_CLEANER_CORRIDOR_FORWARD_STAGING_R02'
from research.cleaner_character_r02 import props
from research.cleaner_character_r02.source_identity import source_identity
CHARACTER_SOURCE_SHA256 = source_identity()[0]
FRAMES = tuple(range(8316, 8376))
KEYS = (8316, 8341, 8356, 8371, 8375)
ACTOR_SCALE = 1.14
BODY_YAW = -1.15
FLOOR_MOP_ROOT_Z = .025

# Full-resolution manual observations. The 8375 row is an explicit authored
# hold of the last inspected source state; it is not another observed key.
# Early pole endpoints are occluded by the head/neck. They are a continuation
# of the observed straight shaft, and must not be counted as source tip fits.
SOURCE = {
    8316: dict(head_bounds=(345.,354.,606.,586.), rear_turn=0.,
               pole_upper=(490.,579.), pole_line_lower=(300.,1060.), pole_x=.15,
               pole_tip_observed=False, grip_near=(370.,856.), grip_far=(430.,746.)),
    8341: dict(head_bounds=(580.,386.,862.,648.), rear_turn=-.55,
               pole_upper=(715.,638.), pole_line_lower=(552.,1040.), pole_x=.15,
               pole_tip_observed=False, grip_near=(585.,953.), grip_far=(654.,820.)),
    8356: dict(head_bounds=(766.,431.,1097.,729.), rear_turn=.08,
               pole_upper=(703.,731.), pole_line_lower=(708.,1077.), pole_x=.04,
               pole_tip_observed=True, hidden_grip_near_m=1.33, hidden_grip_far_m=1.51),
    8371: dict(head_bounds=(782.,432.,1110.,731.), rear_turn=.08,
               pole_upper=(522.,766.), pole_line_lower=(583.,1077.), pole_x='glass',
               pole_tip_observed=True, hidden_grip_near_m=1.43, hidden_grip_far_m=1.64),
}
# Late shaft cap/line have a free depth orientation. Retain the physically
# source-matching directions used by actualV1; do not falsely extend the
# observed cap-on-glass coordinate to every point of the whole shaft.
SOURCE[8356]['retained_axis_world']=(-.4103984236717224,.5768671035766602,.7062559723854065)
SOURCE[8371]['retained_axis_world']=(-.5785866975784302,.45444804430007935,.6772845387458801)
SOURCE[8375] = dict(SOURCE[8371], authored_hold=True)


def _project(frame, point):
    origin, right, up, forward = environment.camera_basis(frame)
    p = Vector(point)-origin
    z = p.dot(forward)
    if z <= .02:
        raise ValueError('Cleaner staging point is behind or too close to the camera')
    focal = 1920*environment.camera_values(frame)['lens_mm']/36
    return (960+focal*p.dot(right)/z, 540-focal*p.dot(up)/z)


def _ray(frame, pixel):
    origin, right, up, forward = environment.camera_basis(frame)
    focal = 1920*environment.camera_values(frame)['lens_mm']/36
    return origin, forward+right*((pixel[0]-960)/focal)+up*((540-pixel[1])/focal)


def _cloud(actor):
    """Actual evaluated native head geometry, expressed in its view control."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    inverse = actor['head']['orientation'].matrix_world.inverted()
    result = []
    for obj in actor['head']['objects']:
        if obj.hide_render or obj.type not in ('MESH', 'CURVE'):
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        transform = inverse @ evaluated.matrix_world
        result.extend(transform @ v.co for v in mesh.vertices)
        evaluated.to_mesh_clear()
    if not result:
        raise RuntimeError('Native cleaner head has no evaluated geometry')
    return result


def _bounds(frame, points):
    projected = [_project(frame, p) for p in points]
    return (min(p[0] for p in projected), min(p[1] for p in projected),
            max(p[0] for p in projected), max(p[1] for p in projected))


def _world_head_yaw(frame, observation):
    box = observation['head_bounds']
    pixel = ((box[0]+box[2])*.5, (box[1]+box[3])*.5)
    _, ray = _ray(frame, pixel)
    toward_camera = Vector((-ray.x, -ray.y, 0)).normalized()
    front = Vector((toward_camera.y, -toward_camera.x, 0))
    return math.atan2(front.x, -front.y)+observation['rear_turn']


def _fit_head_once(frame, cloud, scale, yaw, observation):
    """One active-extrema perspective solve, with no geometry/fit iteration.

    Native crown/jaw support fixes depth and vertical position. Horizontal
    placement aligns the midpoint of the actual left/right supports. Width
    disagreement is retained as a measured design residual, not flattened.
    """
    box = observation['head_bounds']
    pixel = ((box[0]+box[2])*.5, (box[1]+box[3])*.5)
    guess = environment.ray_to_plane(frame, *pixel, axis='X', value=.18)
    origin, right, up, forward = environment.camera_basis(frame)
    rotation = Matrix.Rotation(yaw, 3, 'Z')
    offsets = [rotation @ p*scale for p in cloud]
    camera_offsets = [Vector((p.dot(right), p.dot(up), p.dot(forward))) for p in offsets]
    gc = Vector(((guess-origin).dot(right), (guess-origin).dot(up), (guess-origin).dot(forward)))
    top = max(camera_offsets, key=lambda p:(gc.y+p.y)/(gc.z+p.z))
    bottom = min(camera_offsets, key=lambda p:(gc.y+p.y)/(gc.z+p.z))
    focal = 1920*environment.camera_values(frame)['lens_mm']/36
    tt = (540-box[1])/focal
    tb = (540-box[3])/focal
    a = tt*top.z-top.y
    b = tb*bottom.z-bottom.y
    depth = (a-b)/(tb-tt)
    vertical = a+tt*depth
    if not .75 < depth < 5.:
        raise RuntimeError('Native head depth solve left the bounded corridor staging region')
    left = min(camera_offsets, key=lambda p:(gc.x+p.x)/(depth+p.z))
    rightmost = max(camera_offsets, key=lambda p:(gc.x+p.x)/(depth+p.z))
    tc = (pixel[0]-960)/focal
    dl, dr = depth+left.z, depth+rightmost.z
    horizontal = (2*tc-left.x/dl-rightmost.x/dr)/(1/dl+1/dr)
    centre = origin+right*horizontal+up*vertical+forward*depth
    native_bounds = _bounds(frame, [centre+p for p in offsets])
    return centre, {'method':'one_active_extrema_native_perspective_solve',
                    'target_bounds_px':list(box), 'predicted_bounds_px':list(native_bounds),
                    'bounds_error_px':[x-y for x,y in zip(native_bounds,box)],
                    'support_selection_iterations':1, 'visual_pass':False}


def _floor_shaft(frame, upper, line_pixel, length, preferred, first=False):
    """A line-plane/circle construction, never a length-changing shaft."""
    if first:
        lower = environment.ray_to_plane(frame, *line_pixel, axis='X', value=upper.x)
        axis = (upper-lower).normalized()
        if axis.z <= .1:
            raise RuntimeError('Observed first shaft cannot meet the assumed floor')
        length = (upper.z-FLOOR_MOP_ROOT_Z)/axis.z
        return upper-axis*length, axis, length
    origin, first_ray = _ray(frame, SOURCE[frame]['pole_upper'])
    _, second_ray = _ray(frame, line_pixel)
    normal = first_ray.cross(second_ray).normalized()
    nn = Vector((normal.x,normal.y))
    if nn.length_squared < 1e-9:
        raise RuntimeError('Shaft image plane is parallel to the floor')
    rhs = normal.dot(origin)-normal.z*FLOOR_MOP_ROOT_Z
    q = nn*(rhs/nn.length_squared)
    direction = Vector((-nn.y,nn.x)).normalized()
    delta = q-Vector((upper.x,upper.y))
    b = 2*delta.dot(direction)
    c = delta.length_squared+(FLOOR_MOP_ROOT_Z-upper.z)**2-length*length
    discriminant = b*b-4*c
    if discriminant < 0:
        raise RuntimeError('Fixed native shaft has no floor/image-plane solution')
    candidates = []
    for sign in (-1.,1.):
        xy = q+direction*((-b+sign*math.sqrt(discriminant))*.5)
        point = Vector((xy.x,xy.y,FLOOR_MOP_ROOT_Z))
        _,_,_,forward = environment.camera_basis(frame)
        if point.x >= .01 and (point-origin).dot(forward) > .04:
            candidates.append(point)
    if not candidates:
        raise RuntimeError('Fixed native shaft floor solutions are outside the corridor/camera')
    bottom = min(candidates,key=lambda p:(p-preferred).length_squared)
    return bottom, (upper-bottom).normalized(), length


def _interp(rows, frame):
    return environment.interpolate(rows, frame)


def _reachable_height(actor, controls, side, requested_world, root_matrix):
    """Single analytic interval for a rigid palm gripping the actual shaft.

    Only source-clipped late grips use this interval. It changes the authored
    grip position along the pole, never bone lengths or the visible early grip
    observations. Any movement is retained explicitly in the receipt.
    """
    temporary = character.skeleton(controls)
    axis = temporary['mop_axis']
    bottom = temporary['mop_bottom']
    shoulder = temporary['joints']['shoulder_'+side]
    basis = temporary['hand_frames'][side]
    forward = basis.col[1]
    offset = -forward*character.PALM+basis.col[2]*.029
    delta = bottom+offset-shoulder
    projection = delta.dot(axis)
    distance_squared = delta.length_squared-projection*projection
    radius = character.UPPER+character.FORE-.003
    if distance_squared > radius*radius:
        return requested_world/ACTOR_SCALE, {'analytic_reachable_interval':False,
                    'requested_world_m':requested_world,'height_adjustment_world_m':0.}
    extent = math.sqrt(max(0.,radius*radius-distance_squared))
    lo,hi = -projection-extent, -projection+extent
    lo=max(lo,.12/ACTOR_SCALE)
    hi=min(hi,(actor['shaft_world_length_m']-.025)/ACTOR_SCALE)
    if hi<lo:
        return requested_world/ACTOR_SCALE, {'analytic_reachable_interval':False,
                    'requested_world_m':requested_world,'height_adjustment_world_m':0.}
    requested = requested_world/ACTOR_SCALE
    native = min(max(requested,lo),hi)
    return native, {'analytic_reachable_interval':True,
        'requested_world_m':requested_world,'height_adjustment_world_m':(native-requested)*ACTOR_SCALE,
        'reachable_actor_local_interval_m':[lo,hi]}


def _actual_head_bounds(scene, actor, frame):
    graph = bpy.context.evaluated_depsgraph_get()
    points = []
    for obj in actor['head']['objects']:
        if obj.hide_render or obj.type not in ('MESH','CURVE'):
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        points.extend(evaluated.matrix_world @ v.co for v in mesh.vertices)
        evaluated.to_mesh_clear()
    return _bounds(frame, points)


def build_and_bake(scene, env_state):
    actor = cleaner.build(scene, scale=ACTOR_SCALE, head_radius=.22)
    actor['root'].rotation_mode = 'XYZ'
    actor['root'].rotation_euler = (0,0,BODY_YAW)
    bpy.context.view_layer.update()
    cloud = _cloud(actor)
    first = SOURCE[8316]
    box = first['head_bounds']
    first_guess = environment.ray_to_plane(8316,(box[0]+box[2])*.5,(box[1]+box[3])*.5,axis='X',value=.18)
    first_yaw = _world_head_yaw(8316,first)
    rot = Matrix.Rotation(first_yaw,3,'Z')
    native_box = _bounds(8316,[first_guess+rot @ p*ACTOR_SCALE for p in cloud])
    head_scale = (box[3]-box[1])/(native_box[3]-native_box[1])
    if not .45 < head_scale < 1.15:
        raise RuntimeError('First native cleaner head fit exceeds the bounded constant size range')
    neck_support=cleaner.configure_head_scale(actor,head_scale)
    glass_x = float(env_state['world_window']['plane_x'])
    key_states = {}
    head_rows=[]; yaw_rows=[]; pole_bottom_rows=[]; pole_axis_rows=[]; near_rows=[];far_rows=[]
    shaft_length = props.CANONICAL_WORLD_LENGTH
    for frame in KEYS:
        observation=SOURCE[frame]
        yaw=_world_head_yaw(frame,observation)
        centre,head_fit=_fit_head_once(frame,cloud,ACTOR_SCALE*head_scale,yaw,observation)
        x=glass_x if observation['pole_x']=='glass' else float(observation['pole_x'])
        upper=environment.ray_to_plane(frame,*observation['pole_upper'],axis='X',value=x)
        lower=environment.ray_to_plane(frame,*observation['pole_line_lower'],axis='X',value=x)
        axis=Vector(observation['retained_axis_world']).normalized() if 'retained_axis_world' in observation else (upper-lower).normalized()
        bottom=upper-axis*shaft_length
        if bottom.z<0.:raise RuntimeError('Canonical shaft candidate penetrates corridor floor')
        grips={}
        for label in ('near','far'):
            observed=observation.get('grip_'+label)
            if observed:
                target=environment.ray_to_plane(frame,*observed,axis='X',value=x)
                grips[label]=(target-bottom).dot(axis)
            else:
                grips[label]=shaft_length-(2.038358683-float(observation['hidden_grip_'+label+'_m']))
        head_rows.append((frame,*centre));yaw_rows.append((frame,yaw))
        pole_bottom_rows.append((frame,*bottom));pole_axis_rows.append((frame,*axis))
        near_rows.append((frame,grips['near']));far_rows.append((frame,grips['far']))
        key_states[str(frame)]={'observation':observation,'head_fit':head_fit,
            'head_centre_world':list(centre),'head_world_yaw':yaw,'mop_upper_world':list(upper),
            'mop_bottom_world':list(bottom),'mop_axis_world':list(axis),'desired_grip_distances_world_m':grips}
    # The prop has its own constant physical scale; all 60 states retain this
    # exact shaft length. Its endpoint remains local(0,0,1.4) in mop_root.
    prop_scale=shaft_length/(1.4*ACTOR_SCALE)
    actor['shaft_world_length_m']=shaft_length
    prop_gauge=props.set_world_gauge(actor,shaft_length)
    socket=bpy.data.objects.new('Cleaner upper shaft endpoint socket',None)
    actor['collection'].objects.link(socket);socket.parent=actor['mop_root'];socket.location=(0,0,1.4)
    socket.empty_display_size=.025;socket['geometry_owner']='Cleaner mop shaft native endpoint'
    actor['mop_upper_socket']=socket
    actor['staging_version']=VERSION
    frames=[]
    body_rotation=Matrix.Rotation(BODY_YAW,3,'Z')
    for frame in FRAMES:
        scene.frame_set(frame)
        environment.set_frame(env_state,frame,keyframe=False)
        head_centre=Vector(_interp(head_rows,frame))
        head_yaw=_interp(yaw_rows,frame)[0]
        raw_cosine=(head_centre.z/ACTOR_SCALE-.73)/.75
        cosine=max(.50,min(.995,raw_cosine))
        lean=math.acos(cosine)
        local_head=Vector((0,-math.sin(lean)*.75,.73+math.cos(lean)*.75))
        root=actor['root'];root.location=head_centre-body_rotation @ local_head*ACTOR_SCALE
        root.rotation_euler=(0,0,BODY_YAW);root.scale=(ACTOR_SCALE,)*3
        bpy.context.view_layer.update()
        bottom=Vector(_interp(pole_bottom_rows,frame));axis=Vector(_interp(pole_axis_rows,frame)).normalized()
        inverse=root.matrix_world.inverted()
        local_bottom=inverse @ bottom
        local_axis=body_rotation.transposed() @ axis
        controls={'lean':lean,'mop_bottom':list(local_bottom),'mop_direction':list(local_axis),
                  'grip':1.,'head_yaw':head_yaw-BODY_YAW,'head_pitch':0.,'head_roll':0.,'blink':0.}
        desired_near=_interp(near_rows,frame)[0];desired_far=_interp(far_rows,frame)[0]
        # Source near forearm owns the ochre patch (native R) and the lower
        # initial grip. The asset's parameter names do not override anatomy.
        controls['grip_upper']=desired_near/ACTOR_SCALE
        controls['grip_lower']=desired_far/ACTOR_SCALE
        adjustments={}
        if frame>=8356:
            for side,value,key in (('R',desired_near,'grip_upper'),('L',desired_far,'grip_lower')):
                controls[key],adjustments[side]=_reachable_height(actor,controls,side,value,root.matrix_world)
        pose_receipt=cleaner.pose(actor,controls,frame=frame)
        # The reusable asset carries a default nod at its placement root.
        # This shot uses a neutral placement root and the explicit articulated
        # view control; head yaw is never applied twice as profile_left.
        actor['head']['root'].rotation_euler=(0,0,0)
        actor['head']['root'].keyframe_insert('rotation_euler',frame=frame)
        actor['mop_root'].scale=prop_gauge['root_scale']
        for path in ('location','rotation_euler','scale'):
            root.keyframe_insert(path,frame=frame)
        bpy.context.view_layer.update()
        actual_upper=socket.matrix_world.translation.copy()
        actual_bottom=actor['mop_root'].matrix_world.translation.copy()
        endpoint_px=_project(frame,actual_upper)
        row={'frame':frame,'root_world':list(root.location),'lean_radians':lean,
             'head_world_yaw':head_yaw,'head_placement_root_nod_compensated':True,
             'body_scale_gauge_cosine_was_clamped':abs(raw_cosine-cosine)>1e-10,
             'pose':pose_receipt,'hidden_grip_height_adjustments':adjustments,
             'mop_upper_socket':socket.name,'mop_upper_world':list(actual_upper),
             'mop_bottom_world':list(actual_bottom),'mop_upper_projected_px':list(endpoint_px),
             'mop_world_length_m':(actual_upper-actual_bottom).length,
             'mop_root_floor_distance_m':actual_bottom.z,
             'mop_upper_glass_signed_distance_m':actual_upper.x-glass_x,
             'mop_upper_within_window_aperture':
                environment.WORLD['window_y_near']<=actual_upper.y<=environment.WORLD['window_y_far'] and
                environment.WORLD['window_z_bottom']<=actual_upper.z<=environment.WORLD['window_z_top'],
             'contact_pass':False,'visual_pass':False}
        if frame in KEYS:
            observation=SOURCE[frame]
            actual_bounds=_actual_head_bounds(scene,actor,frame)
            row['head_actual_bounds_px']=list(actual_bounds)
            row['head_bounds_error_px']=[a-b for a,b in zip(actual_bounds,observation['head_bounds'])]
            row['mop_upper_anchor_error_px']=[a-b for a,b in zip(endpoint_px,observation['pole_upper'])]
            row['mop_upper_anchor_is_observed_tip']=observation['pole_tip_observed'] and not observation.get('authored_hold',False)
            row['source_grip_errors_px']={}
            for side,label in (('R','near'),('L','far')):
                observed=observation.get('grip_'+label)
                if observed:
                    actual=root.matrix_world @ actor['joints']['grip_'+side]
                    point=_project(frame,actual)
                    row['source_grip_errors_px'][side]={'projected_px':list(point),
                        'source_px':list(observed),'error_px':[a-b for a,b in zip(point,observed)]}
        frames.append(row)
    # Explicit global-frame keys prevent saved-scene interpolation surprises.
    for action in bpy.data.actions:
        if not any(action is obj.animation_data.action for obj in
                   [actor['root'],actor['rig'],actor['mop_root'],actor['head']['root'],actor['head']['orientation']]
                   if obj.animation_data and obj.animation_data.action):
            continue
        for curve in action.fcurves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'
    scene.frame_set(8316);bpy.context.view_layer.update()
    receipt={'version':VERSION,'character_source_sha256':CHARACTER_SOURCE_SHA256,
        'frame_start':8316,'frame_end':8375,'native_baked_frame_count':len(frames),
        'source_observed_keys':[8316,8341,8356,8371],'authored_last_key_hold':8375,
        'actor_uniform_scale':ACTOR_SCALE,'head_constant_uniform_scale':head_scale,
        'head_authored_radius_m':.22,'body_world_yaw_radians':BODY_YAW,
        'shaft_constant_world_length_m':shaft_length,'shaft_constant_prop_axial_scale':prop_scale,
        'shaft_world_gauge':prop_gauge,'neck_support':neck_support,
        'late_shaft_depth_directions':'preserved actualV1 source-line hypothesis, without old floor pin',
        'mop_upper_socket':socket.name,'mop_upper_local_in_mop_root':[0.,0.,1.4],
        'geometry_fit_iterations':1,'camera_changes':0,'external_reference_images':0,
        'reference_image_inputs':0,'local_renders':0,'key_states':key_states,'frames':frames,
        'maximum_bone_head_error_m':max(r['pose']['maximum_bone_head_error_m'] for r in frames),
        'maximum_link_length_error_m':max(r['pose']['maximum_link_length_error_m'] for r in frames),
        'maximum_wrist_clamp_error_m':max(v for r in frames for v in r['pose']['wrist_clamp_errors_m'].values()),
        'maximum_head_bounds_error_px':max(abs(v) for r in frames for v in r.get('head_bounds_error_px',[])),
        'G1':False,'G2':False,'G3':False,'physical_contact_pass':False,
        'limits':[
          'Manual sparse source anchors have observation uncertainty; native head width/feature design remain unapproved.',
          'A single constant head size and the floor/actor scale are authored monocular gauges, not recovered dimensions.',
          'The1.0659124005m canonical shaft is the reverse gesture-plane/floor-gauge candidate, not a uniquely measured length.',
          'Early forward caps and all bottom positions are unobserved; no floor pin is imposed. Their signed floor heights remain disclosed.',
          'Later visible caps keep their real X anchor; full shaft depth directions are preserved from actualV1. Only early visible grip rays use a shared X plane.',
          'The rejected whole-shaft-glass-plane version exposed a source-absent hand at8371; preserved evidence is excluded from runtime.',
          'Later hidden hands use an explicitly recorded analytic reachable-height adjustment when necessary.',
          'All 60 poses are native-baked, but intermediate source timing, clothing deformation, visibility and contact need actual renders.',
          'The 8375 endpoint holds the last inspected source state; no extra source observation is invented.',
          'Shaft-to-glass distance is measured at the real native endpoint; the attention accent does not certify a collision.',
          'Reverse asset compatibility is provided; the frozen reverse pose adapter is not modified or visually certified.'
        ]}
    actor['staging_receipt']=receipt
    return actor,receipt
