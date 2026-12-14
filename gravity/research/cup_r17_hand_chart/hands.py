"""One native finger-base/palm/wrist chart, following actual R13 image failure.

Sparse visible crease ends distinguish the wrapped and open-palm views. The
wrist uses the retained forearm direction; its finite skin tail tucks behind
the actual existing sleeve support. All geometry and that local support
transition are measured explicitly. Hidden anatomy is not recovered.
"""
from __future__ import annotations

import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector
from research.cup_r11_art import art as inherited_art
from research.cup_r11_sequence import tracks
from research.cup_r12_layers import layers as support
from volumetric.garment_kinematic import _shape

HERE = Path(__file__).resolve().parent
GRAVITY = HERE.parents[1]
VERSION = 'GRAVITY_V1_CUP_R17_COHERENT_FINGER_PALM_WRIST_CHART_1'
KEYS = (7962, 7969, 7975, 7990, 7994)
ORIGIN = {'l': np.array((449., 333.)), 'r': np.array((503., 334.))}
SCALE = {'l': 1., 'r': 1.03}
CAPS = {'l': np.array(((5.5, 1.5), (18., -5.), (30., .5), (41.5, 12.5))),
        'r': np.array(((6., 9.), (18., -2.5), (30., -9.5), (43.5, -2.5)))}
RADII = {'l': (5.1, 5.5, 5.1, 4.5), 'r': (5.2, 5.9, 6., 5.7)}
OLD_MEAN_ORDER = {'l': 29.5, 'r': 41.5}


def observations():
    inherited = json.loads((GRAVITY/'research/cup_7975_canary_r10e/snapshot/source_observations.json').read_text())
    added = json.loads((HERE/'source_view_observations.json').read_text())
    return {**inherited['frames'], **added['frames']}


OBSERVATIONS = observations()
CHART = json.loads((HERE/'chart_observations.json').read_text())['frames']
BASE_ROW = 42.
WRIST_ROW = 80.
TAIL_ROW = 110.
SLEEVE_UNDERLAP_M = .0015


def target_caps(side, frame):
    row = OBSERVATIONS[str(frame)][side]
    if 'caps_px' in row:
        return np.array(row['caps_px'], dtype=float), row['caps_sigma_px']
    return np.array([p['point_px'] for p in row['points']], dtype=float), [p['sigma_px'] for p in row['points']]


def canonical_targets(side, frame):
    target, _ = target_caps(side, frame)
    x, y, sx, sy, degrees = tracks.hand_control(side, frame)
    angle = np.radians(degrees)
    c, s = np.cos(angle), np.sin(angle)
    return ((target*.5-np.array((x, y))) @ np.array(((c, -s), (s, c))))/np.array((sx, sy))


def crease_u(side):
    return (CAPS[side][:-1,0]+CAPS[side][1:,0])*.5+1.5


def target_creases(side,frame):
    row=CHART[str(frame)][side]
    if row['crease_ends_px'] is None:return None
    return np.asarray(row['crease_ends_px'],dtype=float)


def baseline_points(side,frame,uv):
    x,y,sx,sy,degrees=tracks.hand_control(side,frame)
    angle=np.radians(degrees);c,s=np.cos(angle),np.sin(angle)
    return (np.asarray(uv)*np.array((sx,sy)))@np.array(((c,s),(-s,c)))+np.array((x,y))


def wrist_controls(side,frame):
    b=tracks.art_wrist(side,frame);a=tracks.value(tracks.ELBOWS[side],frame)
    along=(a-b)/np.linalg.norm(a-b)
    across=np.array((along[1],-along[0]))
    if across[0]<0:across=-across
    angle=np.radians(tracks.hand_control(side,frame)[4])
    hand_across=np.array((np.cos(angle),np.sin(angle)))
    centre=b+along*8.
    return centre,along,across,hand_across,float(tracks.hand_control(side,frame)[2])*.70


def _guide_positions(uv,side,frame):
    """Piecewise chart rows in half-resolution design coordinates.

    Top and visible crease rows guide the upper hand. The palm shares the
    same crease row and forearm-driven wrist. The tail gradually aligns with
    the forearm; it is not an independent triangular/rectangular paint cap.
    """
    uv=np.asarray(uv);u,v=uv[:,0],uv[:,1]
    if side=='l' and frame<7969:return baseline_points(side,frame,uv)
    cap_y=np.interp(u,CAPS[side][:,0],CAPS[side][:,1])
    cap_base=baseline_points(side,frame,np.column_stack((u,cap_y)))
    cap_delta=target_caps(side,frame)[0]*.5-baseline_points(side,frame,CAPS[side])
    top=cap_base+np.column_stack([np.interp(u,CAPS[side][:,0],cap_delta[:,i]) for i in (0,1)])
    bases=baseline_points(side,frame,np.column_stack((u,np.full(len(u),BASE_ROW))))
    cu=crease_u(side)
    base_delta=target_creases(side,frame)*.5-baseline_points(side,frame,np.column_stack((cu,np.full(3,BASE_ROW))))
    bases+=np.column_stack([np.interp(u,cu,base_delta[:,i]) for i in (0,1)])
    centre,along,across,hand_across,width=wrist_controls(side,frame)
    wrist=centre+(u-26.)[:,None]*hand_across*width
    finger_t=np.clip((v-cap_y)/(BASE_ROW-cap_y),0.,1.)
    result=top*(1-finger_t[:,None])+bases*finger_t[:,None]
    # Points above a cap still preserve the finite ink/nail thickness.
    above=v<cap_y
    result[above]+=baseline_points(side,frame,uv[above])-cap_base[above]
    palm=v>BASE_ROW
    palm_t=np.clip((v-BASE_ROW)/(WRIST_ROW-BASE_ROW),0.,1.)
    result[palm]=bases[palm]*(1-palm_t[palm,None])+wrist[palm]*palm_t[palm,None]
    tail=v>WRIST_ROW
    if np.any(tail):
        t=np.clip((v[tail]-WRIST_ROW)/(TAIL_ROW-WRIST_ROW),0.,1.)
        cross=(1-t[:,None])*hand_across+t[:,None]*across
        cross/=np.linalg.norm(cross,axis=1)[:,None]
        span=width*(1-.20*t)
        result[tail]=centre+along*(v[tail]-WRIST_ROW)[:,None]+cross*((u[tail]-26.)*span)[:,None]
    return result


def chart_positions(uv,side,frame):
    if side=='l' and frame<7969:return baseline_points(side,frame,uv)
    from . import chart
    return chart.map_points(uv,side,frame,_guide_positions)


def arm_canonical(side,frame,pixels):
    a0=np.array((364.,535.) if side=='l' else (577.,546.))
    b0=np.array((475.,416.) if side=='l' else (529.78,419.49))
    a=tracks.value(tracks.ELBOWS[side],frame);b=tracks.art_wrist(side,frame)
    v0=b0-a0;v=b-a;axis0=v0/np.linalg.norm(v0);axis=v/np.linalg.norm(v)
    normal0=np.array((-axis0[1],axis0[0]));normal=np.array((-axis[1],axis[0]))
    width=tracks.hand_control(side,frame)[2]/(1. if side=='l' else 1.03)
    q=np.asarray(pixels)-a
    return a0+(q@axis/np.linalg.norm(v))[:,None]*v0+(q@normal/width)[:,None]*normal0


class HandCanvas(support.SharedSupportCanvas):
    part = 'fill'
    digit = -1

    def _emit(self, triangles, color, matrix, clips, name):
        from . import chart
        side=self.domain[-1]
        triangles=chart.conform(triangles,side,ORIGIN[side],SCALE[side])
        obj = super()._emit(triangles, color, matrix, clips, name)
        if obj is not None:
            # Preserve the inherited semantic painter range: body/arms
            # occupy 1..23; these two twelve-component hands occupy 24..47.
            obj['canvas_order'] = int(obj['canvas_order'])+23
            obj['gravity_r17_part'] = self.part
            obj['gravity_r17_digit_order'] = self.digit
            obj['gravity_r17_outer_outline_closed'] = False
        return obj


def convert(path, side):
    origin, scale = ORIGIN[side], SCALE[side]
    result = [origin[0]+path[0]*scale, origin[1]+path[1]*scale]
    for item in path[2:]:
        result.append(item if isinstance(item, str) else tuple(origin[i % 2]+v*scale for i, v in enumerate(item)))
    return result


def outline(side):
    caps, radii = CAPS[side], RADII[side]
    if side == 'l':
        path = [7., 94., (4., 81., 0., 66., 1., 52.),
                (0., 43., 0., 36., 0., 30.)]
    else:
        # The source near palm lacks the rejected negative-width R13 flare.
        path = [7., 94., (5., 81., 1., 66., 0., 53.),
                (0., 48., 0., 43., 1., 38.)]
    x, y = caps[0]
    path.append((x-radii[0], y+10.))
    for index, ((x, y), radius) in enumerate(zip(caps, radii)):
        # Every apex is a real path endpoint retained by tessellation.
        path.append((x-radius, y+3., x-radius*.65, y, x, y))
        path.append((x+radius*.7, y, x+radius, y+3., x+radius, y+7.))
        if index < 3:
            nx, ny = caps[index+1]
            nr = radii[index+1]
            valley = max(y, ny)+11.
            path.append((x+radius, valley, nx-nr, valley, nx-nr, ny+9.))
    if side == 'l':
        path.extend(((47., 37., 44., 43., 46., 49.),
                     (49., 55., 47., 62., 45., 71.),
                     (44., 81., 44., 88., 44., 94.)))
    else:
        path.extend(((50., 36., 48., 42., 49., 48.),
                     (49., 60., 47., 72., 45., 81.),
                     (44., 87., 44., 91., 44., 94.)))
    return path


def draw_hand(canvas, side, fill):
    canvas.domain = 'hand_'+side
    path = outline(side)
    closure = path+[(38., TAIL_ROW), (14., TAIL_ROW), 'Z']
    canvas.part, canvas.digit = 'palm_and_fingers_fill', -1
    canvas.path(convert(closure, side), fill, None)
    canvas.part = 'open_outer_outline'
    canvas.path(convert(path, side), None, inherited_art.HAND_INK, 1.8)

    caps = CAPS[side]
    for digit in range(3):
        x = (caps[digit, 0]+caps[digit+1, 0])*.5
        start = max(caps[digit, 1], caps[digit+1, 1])+10.
        canvas.part, canvas.digit = 'selected_finger_boundary', digit
        canvas.line(convert([x, start, (x-1.5, 21., x+1.2, 27., x-.5, 31.),
            (x-1.5, 35., x-1.3, 39., x+1.5, BASE_ROW)], side), inherited_art.HAND_INK+'bc', 1.3)

    for digit, (x, y) in enumerate(caps):
        canvas.part, canvas.digit = 'nail_accent', digit
        canvas.line(convert([x-2.5, y+7., (x-3.2, y+2.3, x+3.1, y+2.3, x+2.6, y+7.)], side),
                    '9c87945c', .8)

    for digit, (x, y, lean) in enumerate(((17., 51., -1.5), (30., 55., 2.))):
        canvas.part, canvas.digit = 'palm_fold', -1
        canvas.line(convert([x, y, (x+lean, y+4., x+lean, y+7., x+lean*.5, y+10.)], side),
                    'b09aa65c', .8)
    canvas.part, canvas.digit = 'thumb_root_fold', -1
    thumb = ([44., 48., (47., 53., 47., 60., 42., 65.)] if side == 'l' else
             [2., 45., (0., 51., 2., 58., 7., 64.)])
    canvas.line(convert(thumb, side), inherited_art.HAND_INK+'90', 1.15)


def install(scene, rig, head, camera):
    old = [o for o in scene.objects if o.get('gravity_r12_owner') == support.VERSION
           and o.get('gravity_art_domain') in {'hand_l', 'hand_r'}]
    if len(old) != 24:
        raise RuntimeError('Expected the two frozen twelve-component R12 frontal hands')
    for obj in old:
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    canvas = HandCanvas((0, 0, 960, 540), 2, name='CUP R17 distinct native hands', scene=scene)
    fill = canvas.grad((450, 367, 561, 396), ['b3a5b1', 'c8b7bc', 'd5c1bd'])
    for side in ('l', 'r'):
        draw_hand(canvas, side, fill)
    stats = canvas.finalize()
    objects = [o for o in canvas.collection.all_objects if o.type == 'MESH']
    if len(objects) != 24 or stats['render_layers'] or stats['opacity_groups']:
        raise RuntimeError('R17 hand drawing inventory/shared-depth contract differs')
    state = {'objects': objects, 'uv': {}, 'canonical': {}, 'owners': {}, 'offsets': {},
             'cap_vertices': {}, 'crease_vertices': {}, 'tail_vertices': {},
             'rig': rig, 'head': head, 'camera': camera, 'frames': [],'sleeve_objects':{},'sleeve_offsets':{}}
    ownership = set()
    for side in ('l', 'r'):
        sleeve=next(o for o in scene.objects if o.get('gravity_art_domain')=='arm_'+side
                    and int(o.get('canvas_order',-1))==(20 if side=='l' else 14))
        state['sleeve_objects'][side]=sleeve.name
        state['sleeve_offsets'][side]=float(sleeve['gravity_r12_support_offset_m'])
        group = sorted([o for o in objects if o['gravity_art_domain'] == 'hand_'+side],
                       key=lambda o: int(o['canvas_order']))
        for rank, obj in enumerate(group):
            xy = np.array([(v.co.x, -v.co.y) for v in obj.data.vertices])
            uv = (xy-ORIGIN[side])/SCALE[side]
            state['uv'][obj.name], state['canonical'][obj.name] = uv, xy
            state['offsets'][obj.name] = -OLD_MEAN_ORDER[side]*.000018-(rank-5.5)*support.ORDER_STEP_M
            if obj['gravity_r17_part'] == 'palm_and_fingers_fill':
                ids = [int(np.argmin(np.linalg.norm(uv-cap, axis=1))) for cap in CAPS[side]]
                if any(np.linalg.norm(uv[index]-cap) > 1.e-4 for index, cap in zip(ids, CAPS[side])):
                    raise RuntimeError('Authored cap apex is absent from the actual native mesh')
                state['cap_vertices'][side] = {'object': obj.name, 'indices': ids}
                tail_ids=np.flatnonzero((abs(uv[:,1]-TAIL_ROW)<1.e-4)&(uv[:,0]>=14.-1.e-4)&(uv[:,0]<=38.+1.e-4))
                state['tail_vertices'][side]={'object':obj.name,'indices':tail_ids.tolist()}
                if len(tail_ids)<4:raise RuntimeError('Finite skin closure edge is absent from native topology')
            if obj['gravity_r17_part']=='selected_finger_boundary':
                digit=int(obj['gravity_r17_digit_order'])
                point=np.array((crease_u(side)[digit],BASE_ROW))
                index=int(np.argmin(np.linalg.norm(uv-point,axis=1)))
                state['crease_vertices'].setdefault(side,[]).append({'object':obj.name,'index':index,'digit':digit,
                    'native_edge_distance_from_authored_line_centre_design_px':float(np.linalg.norm(uv[index]-point))})
            owners, groups = [], {}
            for index, (point, local) in enumerate(zip(xy, uv)):
                if obj['gravity_r17_part'] == 'thumb_root_fold':
                    owner = 'thumb.1.'+side.upper()
                elif local[1] > WRIST_ROW:
                    owner = 'forearm.'+side.upper()
                elif local[1] >= BASE_ROW:
                    owner = 'hand.'+side.upper()
                else:
                    digit = int(np.argmin(abs(CAPS[side][:, 0]-local[0])))+1
                    joint = 3 if local[1] < CAPS[side][digit-1, 1]+15. else 2 if local[1] < 30. else 1
                    owner = f'finger{digit}.{joint}.{side.upper()}'
                if owner not in rig.pose.bones:
                    raise RuntimeError('Expected actual retained bone: '+owner)
                ownership.add(owner)
                owners.append(owner)
                if owner not in groups:
                    groups[owner] = obj.vertex_groups.new(name=owner)
                groups[owner].add([index], 1., 'REPLACE')
            state['owners'][obj.name] = owners
            obj.parent = rig
            obj.matrix_parent_inverse = Matrix.Identity(4)
            obj.matrix_basis = Matrix.Identity(4)
            modifier = obj.modifiers.new('CUP native finger palm thumb wrist ownership', 'ARMATURE')
            modifier.object = rig
            modifier.use_deform_preserve_volume = False
            obj.shape_key_add(name='Basis', from_mix=False)
            for name in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'):
                setattr(obj, name, False)
            obj['gravity_r17_owner'] = VERSION
            obj['gravity_reference_image_inputs'] = 0
    state['receipt'] = {'version': VERSION, 'persistent_mesh_objects': 24,
        'vertices': sum(len(o.data.vertices) for o in objects), 'draw_stats': stats,
        'authored_source_frames': list(KEYS), 'near_far_same_outline': False,
        'outer_outline_closed_at_wrist': {'l': False, 'r': False},
        'shared_chart_rows':{'visible_crease':BASE_ROW,'forearm_driven_wrist':WRIST_ROW,'covered_skin_closure':TAIL_ROW},
        'wrist_tail_support_transition':{'canonical_start_row':80.,'canonical_end_row':92.,
            'sleeve_underlap_m':SLEEVE_UNDERLAP_M,'preserves_cap_and_palm_support':True,
            'method':'one smooth transition to the retained forearm analytic field plus its existing layer offset and declared1.5mm underlap'},
        'actual_rig_bone_ownership': sorted(ownership),
        'retained_hook_view_changed': False, 'physical_rig_or_contact_changed': False,
        'source_image_inputs': 0, 'external_reference_images': 0,
        'G1': False, 'G2': False, 'G3': False}
    from . import chart
    state['receipt']['conforming_native_chart']=chart.receipt()
    return state


def set_frame(state, frame):
    rig, head, camera = state['rig'], state['head'], state['camera']
    origin = camera.matrix_world.translation.copy()
    rotation = camera.matrix_world.to_quaternion()
    right, up, forward = (rotation @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    focal = 960.*camera.data.lens/camera.data.sensor_width
    head_depth = (head.matrix_world.translation-origin).dot(forward)
    inverse_root = rig.matrix_world.inverted()
    matrices = {b.name: (b.matrix @ rig.data.bones[b.name].matrix_local.inverted()).inverted()
                @ inverse_root for b in rig.pose.bones}
    for obj in state['objects']:
        side = obj['gravity_art_domain'][-1]
        uv = state['uv'][obj.name]
        xy = chart_positions(uv,side,frame)
        arm_xy=arm_canonical(side,frame,xy)
        blend=np.clip((uv[:,1]-80.)/12.,0.,1.)
        blend=blend*blend*(3-2*blend)
        points = [];changes=[]
        for pixel, support_xy, owner, arm_point, amount in zip(xy, state['canonical'][obj.name], state['owners'][obj.name],arm_xy,blend):
            depth = inherited_art._depth('hand_'+side, support_xy, head_depth, 0)+state['offsets'][obj.name]
            arm_depth=inherited_art._depth('arm_'+side,arm_point,head_depth,0)+state['sleeve_offsets'][side]+SLEEVE_UNDERLAP_M
            fill_offset=-OLD_MEAN_ORDER[side]*.000018+5.5*support.ORDER_STEP_M
            arm_depth+=state['offsets'][obj.name]-fill_offset
            change=float(amount)*(arm_depth-depth);depth+=change;changes.append(change)
            world = origin+forward*depth+right*((pixel[0]-480.)*depth/focal) \
                    + up*((270.-pixel[1])*depth/focal)
            points.append(matrices[owner] @ world)
        _shape(obj, points, frame, 'cup_r17_hand_chart', True)
        obj['gravity_r17_frame_wrist_support_maximum_change_m']=max((abs(v) for v in changes),default=0.)
        obj.hide_render = not tracks.visible('hand_'+side, frame)
        obj.hide_viewport = False
        obj.keyframe_insert(data_path='hide_render', frame=frame)
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'CONSTANT'
    bpy.context.view_layer.update()
    state['frames'].append({'frame': frame, 'far_view': 'retained_hooked_caps' if frame < 7969 else 'new_far_front',
        'near_view': 'new_near_front', 'cap_controls': {side: canonical_targets(side, frame).tolist()
            for side in ('l', 'r') if side != 'l' or frame >= 7969},
        'maximum_local_wrist_support_change_m':max(float(o['gravity_r17_frame_wrist_support_maximum_change_m']) for o in state['objects']),
        'cap_and_palm_support_change_m':0.,'crease_controls_px':{side:target_creases(side,frame).tolist()
            for side in ('l','r') if side!='l' or frame>=7969}})
