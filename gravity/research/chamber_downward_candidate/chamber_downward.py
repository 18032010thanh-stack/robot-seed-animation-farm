"""PRIVATE PART05_001 F8266--8315 executable candidate; NOT ASSET READY.

One perspective camera, unchanged R07 58-bone actor and native chamber/floor.
The source observations never enter a shader or image datablock. This module
loads only static world-space rig controls and camera parameters from its own
candidate_config.json. It has no rendering entry point. All actual rendering
must be performed by the root's scoped GitHub workflow after G1 review.

Known blocking result: with this bounded room/camera gauge the current fixed
shin lengths miss the observed final knee marks by >120px. That is preserved
as a failed hypothesis, not hidden by scaling legs or moving planted feet.
"""
from __future__ import annotations
import json, math, random
from pathlib import Path
from collections import OrderedDict
import bpy
from mathutils import Matrix, Quaternion, Vector
from volumetric import character as native_actor
from volumetric import face as native_face

VERSION='gravity_downward_private_candidate_1'
FIRST,LAST=8266,8315
CONFIG=json.loads((Path(__file__).with_name('candidate_config.json')).read_text())
REFERENCE_SHA256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'


def _frame(frame):
    if isinstance(frame,bool) or int(frame)!=frame or not FIRST<=frame<=LAST:
        raise ValueError('Downward candidate is scoped only to global F8266--8315')
    return int(frame)


def _mix_keys(frame,keys,fields):
    frame=_frame(frame)
    if frame<=keys[0]['frame']:return {k:keys[0][k] for k in fields}
    for a,b in zip(keys,keys[1:]):
        if frame<=b['frame']:
            t=(frame-a['frame'])/(b['frame']-a['frame']);t=t*t*(3-2*t)
            def mix(x,y):
                if isinstance(x,(list,tuple)):return [mix(u,v) for u,v in zip(x,y)]
                if isinstance(x,dict):return {k:mix(x[k],y[k]) for k in x}
                return x*(1-t)+y*t
            return {k:mix(a[k],b[k]) for k in fields}
    return {k:keys[-1][k] for k in fields}


def camera_state(frame):
    cfg=CONFIG['camera'];key=_mix_keys(frame,cfg['keys'],('pitch_down_radians','lens_scale','pixel_offset_delta'))
    F,U,R=(Vector(cfg[k]) for k in ('forward','up','right'));a=key['pitch_down_radians']
    front=F*math.cos(a)-U*math.sin(a);up=U*math.cos(a)+F*math.sin(a)
    off=[x+y for x,y in zip(cfg['pixel_offset'],key['pixel_offset_delta'])]
    return {'position':cfg['base_position'],'right':tuple(R),'up':tuple(up),'forward':tuple(front),
            'lens':cfg['lens_mm']*key['lens_scale'],'shift_x':-off[0]/1920.,'shift_y':off[1]/1920.,
            'type':'PERSP','scope':[FIRST,LAST],'status':'NONUNIQUE_METRIC_CAMERA_CANDIDATE'}


def _targets_for(frame):
    values=_mix_keys(frame,CONFIG['actor']['keys'],('targets',))['targets']
    p={name:Vector(v) for name,v in values.items()}
    fixed={s:Vector(v) for s,v in CONFIG['actor']['ankles_world_fixed'].items()}
    # Bound pelvis height against the unchanged fixed bilateral chain lengths.
    # This is a sub-mm IK reach cap in the final sparse fit, not foot sliding.
    maxz=p['pelvis'].z
    for s,sign in (('l',-1.),('r',1.)):
        hip=p['pelvis']+Vector((sign*.12,0,0));delta=hip-fixed[s]
        horizontal2=delta.x**2+delta.y**2
        maxz=min(maxz,fixed[s].z+math.sqrt(max(0,(.84+.72-.00001)**2-horizontal2)))
    cap=max(0,p['pelvis'].z-maxz);p['pelvis'].z=maxz
    joints={};residuals={'pelvis_reach_cap_m':cap}
    for side,sign in (('l',-1.),('r',1.)):
        hip=p['pelvis']+Vector((sign*.12,0,0))
        knee,ankle,err=native_actor._solve_two(hip,fixed[side],.84,.72,hip+Vector((.85,-.30,-.3)))
        joints.update({f'hip_{side}':hip,f'knee_{side}':knee,f'ankle_{side}':fixed[side]})
        p[f'ankle_{side}']=fixed[side];residuals[f'leg_reach_{side}']=err
        shoulder=p[f'shoulder_{side}'];wrist=p[f'wrist_{side}']
        elbow,solved,err=native_actor._solve_two(shoulder,wrist,.62,.49,shoulder+Vector((sign*.10,-.12,-.5)))
        joints[f'elbow_{side}']=elbow;p[f'wrist_{side}']=solved;residuals[f'arm_reach_{side}']=err
    p.update(fitted_joints=joints,fitting_residuals=residuals,cup_center=None,transform=None,
             hand_curl=0.,head_yaw=.30,head_pitch=.02)
    return p


def downward_state(frame):
    frame=_frame(frame);p=_targets_for(frame)
    return {'version':VERSION,'frame':frame,'scope':[FIRST,LAST],
            'camera':camera_state(frame),'targets_actor':{k:tuple(v) for k,v in p.items() if isinstance(v,Vector)},
            'eye_opening':max(0.,min(1.,(frame-8271)/4)),
            'foot_plant':'BILATERAL_WORLD_FIXED_NO_STEP','rings_visible':frame>=8305,
            'particles_visible':frame>=8306,'floor_z':0.,'status':'PRIVATE_G1_CANDIDATE_WITH_KNOWN_REPROJECTION_FAILURE'}


def set_camera(camera,frame,keyframe=False):
    state=camera_state(frame);camera.location=state['position']
    R,U,F=(Vector(state[k]) for k in ('right','up','forward'))
    camera.rotation_euler=Matrix((R,U,-F)).transposed().to_euler()
    camera.data.type='PERSP';camera.data.sensor_width=36.;camera.data.sensor_fit='HORIZONTAL'
    for key in ('lens','shift_x','shift_y'):setattr(camera.data,key,state[key])
    camera['source_frame']=frame;camera['source_shot']='chamber_downward';camera['calibration_status']=state['status']
    if keyframe:
        for path in ('location','rotation_euler'):camera.keyframe_insert(data_path=path,frame=frame)
        for path in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(data_path=path,frame=frame)
    return state


def apply_pose(actor,frame,keyframe=False):
    """Pose the existing 58-bone mesh with fixed limb lengths and hanging hands."""
    targets=_targets_for(frame);bones,markers,residuals=native_actor._skeleton(targets)
    toe_direction=Vector(CONFIG['actor']['toe_direction_world']).normalized()
    for side in ('l','r'):
        suffix=side.upper();ankle=markers['ankle_'+side]
        ball=ankle+toe_direction*.12+Vector((0,0,-.075));toe=ball+toe_direction*.105+Vector((0,0,-.008))
        bones['foot.'+suffix]=(ankle,ball,'shin.'+suffix);bones['toes.'+suffix]=(ball,toe,'foot.'+suffix)
        markers['ball_'+side]=ball;markers['toe_'+side]=toe
    hand_bases={}
    for side in ('l','r'):
        # The hand's native neutral anatomical frame follows its forearm.
        # These are hanging/open hands, not the loaded rise fists.
        hand_bases[side]=native_actor._hand_bones(bones,markers,side,0.,'rise',neutral_bind=True)[0]
    rig=actor['rig'];rig.location=(0,0,0);rig.rotation_euler=(0,0,0)
    if set(bones)!=set(actor['rest_bones']):raise RuntimeError('Downward pose cannot change bone topology')
    target_matrices={}
    for name,(a,b,parent) in bones.items():
        pb=rig.pose.bones[name];rest=rig.data.bones[name]
        rest_direction=(rest.tail_local-rest.head_local).normalized();direction=(b-a).normalized()
        rotation=rest_direction.rotation_difference(direction)@rest.matrix_local.to_quaternion()
        if name=='chest':
            rotation=(native_actor._chest_frame(markers)@actor['rest_chest_frame'].transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
        if name.startswith('forearm_twist_'):
            side='l' if name.endswith('.L') else 'r';suffix=side.upper()
            old=native_actor._frame_basis(rest_direction,actor['hand_rest_bases'][side].col[0]);new=native_actor._frame_basis(direction,hand_bases[side].col[0])
            full=(new@old.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
            rotation=target_matrices['forearm.'+suffix].to_quaternion().slerp(full,.5 if '_mid.' in name else 1.)
        if name.startswith(('hand.','finger','thumb.')):
            side='l' if name.endswith('.L') else 'r'
            old=native_actor._frame_basis(rest_direction,actor['hand_rest_bases'][side].col[0]);new=native_actor._frame_basis(direction,hand_bases[side].col[0])
            rotation=(new@old.transposed()).to_quaternion()@rest.matrix_local.to_quaternion()
        if name=='head':rotation=Quaternion((0,0,1),targets['head_yaw'])@Quaternion((1,0,0),targets['head_pitch'])@rotation
        matrix=rotation.to_matrix().to_4x4();matrix.translation=a;target_matrices[name]=matrix
        conversion=({'parent_matrix':target_matrices[parent],'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {})
        pb.matrix_basis=rest.convert_local_to_pose(matrix,rest.matrix_local,invert=True,**conversion)
        if keyframe:
            for path in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=path,frame=frame,group=name)
    bpy.context.view_layer.update()
    error=max((rig.pose.bones[n].head-a).length for n,(a,b,parent) in bones.items())
    if error>1e-4:raise RuntimeError('Explicit-parent pose conversion mismatch')
    topology={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in actor['objects']}
    if topology!=actor['mesh_topology']:raise RuntimeError('Downward posing changed fixed actor topology')
    actor['landmarks']={n:tuple(v) for n,v in markers.items()};actor['landmarks_world']=dict(actor['landmarks'])
    actor['current_shot']='chamber_downward';actor['current_frame']=frame;actor['pose_residuals']=residuals
    rig['source_frame']=frame;rig['source_shot']='chamber_downward'
    return {'frame':frame,'evaluated_bone_head_max_m':error,'topology_unchanged':True,'rig_bones':len(bones),
            'fixed_ankles_world':CONFIG['actor']['ankles_world_fixed'],'goal_residuals':residuals,
            'landmarks_world':actor['landmarks'],'visual_status':'NOT_REVIEWED_KNOWN_KNEE_PROJECTION_FAILURE'}


def build_expression_groups(face):
    """Five immutable native drawing states on the same spherical head."""
    groups=[]
    for index in range(5):
        opened=index/4;name=f'downward_open_{index}'
        def draw(pad,opened=opened):
            pad._semantic_family='eyes_brows'
            native_face._draw_heavy_eyes(pad,.53*(1-opened))
            # One authored brow transition, no screen-facing reprojected paths.
            for sign in (-1,1):
                x1=sign*29;x2=sign*11
                y1=-19*(1-opened)-22*opened;y2=-27*(1-opened)-24*opened
                pad.line([x1,y1,(x2,y2)],native_face.INK,3.2)
            pad._semantic_family='mouth';pad.line([-5,17,(5,17)],native_face.INK,2.8)
            pad._semantic_family=None
            native_face._draw_feature(pad,'sweat_residual',native_face.legacy._sweat_marks,False)
        objects=native_face._build_group(face['head'],face['radius'],name,draw)
        face['groups'][name]=objects;groups.append(name)
    face['downward_groups']=groups
    face['objects']=tuple(o for group in face['groups'].values() for o in group)+tuple(face['always'])
    return {'groups':groups,'source_eye_boundary':[8272,8275],
            'sweat_timing':'Visible through8275; subsequent disappearance/crop not precisely isolated; retained surface mark is explicit candidate',
            'status':'NEW_SHOT_NATIVE_HEAD_SURFACE_STATES_NOT_VISUALLY_APPROVED'}


def set_face(face,frame,keyframe=False):
    frame=_frame(frame);index=max(0,min(4,frame-8271));selected=face['downward_groups'][index]
    for name,group in face['groups'].items():
        for obj in group:
            hidden=name!=selected;obj.hide_render=hidden;obj.hide_viewport=hidden
            obj.rotation_mode='QUATERNION';obj.rotation_quaternion=Quaternion((1,0,0,0))
            if keyframe:
                for path in ('hide_render','hide_viewport'):obj.keyframe_insert(data_path=path,frame=frame)
    for obj in face['always']:obj.hide_render=False;obj.hide_viewport=False
    face['active']=selected
    return {'frame':frame,'group':selected,'source_observed_eye_opening':(8272,8275),'status':'SURFACE_POSE_CANDIDATE'}


def add_surface_100g(actor):
    """Native stencil shader in persistent front-panel UVs, no text/image plane.

    UVs follow the actual deformed cloth; this first candidate uses the R07
    front-panel grid contract. Changing that asset requires a new binding.
    """
    shirt=next(o for o in actor['objects'] if o.name=='GravityShirt')
    if len(shirt.data.polygons)<160:raise ValueError('R07 garment panel contract changed')
    uv=shirt.data.uv_layers.new(name='DownwardStencilUV')
    us=(-1.,-.90,-.80,-.70,-.62,-.54,-.44,-.32,-.20,-.10,0.,.10,.20,.32,.44,.54,.62,.70,.80,.90,1.)
    for poly in shirt.data.polygons:
        for li in poly.loop_indices:
            vid=shirt.data.loops[li].vertex_index
            uv.data[li].uv=((us[vid%21]+1)/2,(vid//21)/8) if poly.index<160 and vid<189 else (-10,-10)
    mat=shirt.data.materials[0].copy();mat.name='Downward_100G_Native_Cloth_Stencil';shirt.data.materials[0]=mat
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    output=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output)
    previous=output.inputs['Surface'].links[0].from_socket;links.remove(output.inputs['Surface'].links[0])
    uvnode=nodes.new('ShaderNodeUVMap');uvnode.uv_map=uv.name;sep=nodes.new('ShaderNodeSeparateXYZ');links.new(uvnode.outputs[0],sep.inputs[0])
    def mathnode(op,a,b=None):
        node=nodes.new('ShaderNodeMath');node.operation=op
        for i,value in enumerate((a,b)):
            if value is None:continue
            if isinstance(value,(float,int)):node.inputs[i].default_value=float(value)
            else:links.new(value,node.inputs[i])
        return node.outputs[0]
    x=mathnode('MULTIPLY',mathnode('SUBTRACT',sep.outputs['X'],.30),8.7)
    y=mathnode('MULTIPLY',mathnode('SUBTRACT',sep.outputs['Y'],.32),5.7)
    x=mathnode('SUBTRACT',x,mathnode('MULTIPLY',y,.14))
    boxes=[]
    def box(cx,cy,rx,ry):
        xx=mathnode('SUBTRACT',mathnode('ABSOLUTE',mathnode('SUBTRACT',x,cx)),rx)
        yy=mathnode('SUBTRACT',mathnode('ABSOLUTE',mathnode('SUBTRACT',y,cy)),ry)
        boxes.append(mathnode('LESS_THAN',mathnode('MAXIMUM',xx,yy),0.))
    # Italic stencil strokes; small gaps preserve the observed printed character.
    box(.30,.49,.065,.49);box(.20,.88,.13,.065);box(.30,.045,.19,.045)
    for base in (.70,1.64):
        box(base+.07,.50,.07,.39);box(base+.65,.50,.07,.39)
        for cx in (base+.21,base+.51):box(cx,.955,.11,.045);box(cx,.045,.11,.045)
    base=2.58
    box(base+.07,.50,.07,.39);box(base+.35,.955,.25,.045);box(base+.35,.045,.25,.045)
    box(base+.65,.27,.07,.23);box(base+.51,.49,.21,.055)
    mask=boxes[0]
    for b in boxes[1:]:mask=mathnode('MAXIMUM',mask,b)
    emission=nodes.new('ShaderNodeEmission');emission.inputs['Color'].default_value=(.020,.025,.044,1);emission.inputs['Strength'].default_value=1.
    mix=nodes.new('ShaderNodeMixShader');links.new(mask,mix.inputs[0]);links.new(previous,mix.inputs[1]);links.new(emission.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],output.inputs['Surface'])
    shirt['downward_native_stencil']='100G_semantic_cloth_uv_not_camera_plane';shirt['downward_stencil_grid_contract']='R07 front160quads /9x21sourcevertices'
    return {'object':shirt.name,'material':mat.name,'reference_pixels':0,'route':'native_scalar_stencil_in_deformed_front_cloth_UV',
            'status':'CONCRETE_COMPONENT_CANDIDATE_GLYPH_SHAPE_AND_PLACEMENT_NEED_ACTUAL_RENDER'}


def _curve(name,points,material,radius):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=1;data.bevel_depth=radius;data.bevel_resolution=2
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    for pt,co in zip(spline.points,points):pt.co=(*co,1.)
    spline.use_cyclic_u=True;obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj);data.materials.append(material)
    return obj


def _fx_material(name,alpha):
    mat=bpy.data.materials.new(name);mat.use_nodes=True;nodes,links=mat.node_tree.nodes,mat.node_tree.links;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial');trans=nodes.new('ShaderNodeBsdfTransparent');em=nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value=(.60,.72,.77,1);em.inputs['Strength'].default_value=1.
    fac=nodes.new('ShaderNodeValue');fac.name='Opacity';fac.outputs[0].default_value=alpha
    mix=nodes.new('ShaderNodeMixShader');links.new(fac.outputs[0],mix.inputs[0]);links.new(trans.outputs[0],mix.inputs[1]);links.new(em.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs[0])
    return mat


def build_floor_effects():
    """World-space sole loops, expanding floor circles and seeded dust specks."""
    ankles={s:Vector(v) for s,v in CONFIG['actor']['ankles_world_fixed'].items()};toe=Vector(CONFIG['actor']['toe_direction_world']).normalized();across=Vector((-toe.y,toe.x,0))
    objects=[];sole=[];waves=[];dots=[]
    for side in ('l','r'):
        mat=_fx_material('DownwardSoleInk.'+side,.72)
        pts=[tuple(toe*(.23*math.cos(a)*(1+.08*math.sin(a)))+across*(.105*math.sin(a))) for a in [i*math.tau/64 for i in range(64)]]
        obj=_curve('DownwardSoleLoop.'+side,pts,mat,.0022);obj.location=ankles[side]+toe*.10+Vector((0,-.10,-ankles[side].z+.076))
        sole.append(obj);objects.append(obj)
    center=(ankles['l']+ankles['r'])*.5+toe*.10;center.z=.077
    for i in range(3):
        mat=_fx_material('DownwardWaveInk.'+str(i),.35)
        obj=_curve('DownwardFloorWave.'+str(i),[(math.cos(a),math.sin(a),0) for a in [j*math.tau/96 for j in range(96)]],mat,.0013)
        obj.location=center;waves.append(obj);objects.append(obj)
    rng=random.Random(82668315);mat=_fx_material('DownwardDustInk',.72)
    for i in range(24):
        a=rng.uniform(0,math.tau);r=rng.uniform(.24,.66);origin=center+Vector((math.cos(a)*r,math.sin(a)*r,.02+rng.uniform(0,.06)))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rng.uniform(.002,.005),location=origin)
        obj=bpy.context.object;obj.name=f'DownwardFloorDot.{i:02d}';obj.data.materials.append(mat);obj['birth_position']=tuple(origin)
        dots.append(obj);objects.append(obj)
    return {'objects':objects,'sole':sole,'waves':waves,'dots':dots,'status':'NATIVE_3D_EFFECT_CANDIDATE_NO_RENDER_QA',
            'reference_onsets':{'sole_loops':8305,'waves_and_dots':8306},'plane_world_z':.077}


def set_floor_effects(fx,frame,keyframe=False):
    frame=_frame(frame)
    for obj in fx['sole']:obj.hide_render=frame<8305;obj.hide_viewport=frame<8305
    for i,obj in enumerate(fx['waves']):
        age=max(0.,frame-8305-i*.7);r=.24+age*(.12-.013*i)
        obj.scale=(r,r,1);obj.hide_render=frame<8306;obj.hide_viewport=frame<8306
        opacity=max(.08,.42-age*.028)
        value=obj.data.materials[0].node_tree.nodes['Opacity'].outputs[0];value.default_value=opacity
        if keyframe:value.keyframe_insert(data_path='default_value',frame=frame)
    for i,obj in enumerate(fx['dots']):
        age=max(0,frame-8306);p=Vector(obj['birth_position']);p.z+=.006*age-.00022*age*age;obj.location=p
        obj.hide_render=frame<8306;obj.hide_viewport=frame<8306
    if keyframe:
        for obj in fx['objects']:
            for path in ('location','scale','hide_render','hide_viewport'):obj.keyframe_insert(data_path=path,frame=frame)
    return {'frame':frame,'sole_visible':frame>=8305,'waves_and_dots_visible':frame>=8306,
            'floor_plane_z':fx['plane_world_z'],'status':'KEYED_NATIVE_EFFECT_CANDIDATE'}


def set_frame(scene,camera,actor,face,fx,frame,keyframe=False):
    scene.frame_set(_frame(frame));cam=set_camera(camera,frame,keyframe);pose=apply_pose(actor,frame,keyframe)
    expression=set_face(face,frame,keyframe);effects=set_floor_effects(fx,frame,keyframe)
    bpy.context.view_layer.update()
    return {'frame':frame,'camera':cam,'pose':pose,'face':expression,'effects':effects,'visual_status':'NOT_REVIEWED'}
