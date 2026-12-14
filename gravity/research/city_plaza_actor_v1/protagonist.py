"""One bounded final-shot adult pose candidate on the frozen plaza support.

Reuses the actual V1 adult protagonist rig, anatomy, trousers, band, toes,
crown curl and native tucked pocket hands. Source observations are scalar
controls only. No Daybreak is invented in PART16_048. This does not repair the
frozen early environment camera, and no structural metric is a visual PASS.
"""
from __future__ import annotations
import json,math
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from research.office_actor_r15_staging import office_actors as body
from research.office_actor_r16_art import office_actors as art
from research.city_plaza_v1 import environment as plaza

HERE=Path(__file__).resolve().parent
VERSION='GRAVITY_V1_FINAL_PLAZA_ACTOR_1'
SCALE=1.4
# Observed head circle until336; afterwards the head is partly/fully hidden.
# Source-key rows: frame,head x/y/radius, image-left sole, image-right sole,
# left/right ankle depth offset, inferred head-support worldY (0 = observed).
# A folded leg's hidden ankle target is explicitly inferred, not a source
# measurement. Native limbs retain their fixed existing V1 lengths.
KEYS=[
 [33894,959,477,80,927,875,985,802,-.04,-.17,0.],
 [33900,959,440,81,934,830,960,884,-.06,-.02,0.],
 [33906,959,520,80,932,780,951,966,-.35,-.02,0.],
 [33912,959,500,79,931,750,956,927,-.35,-.02,0.],
 [33918,958,494,71,931,714,958,884,-.32,-.02,0.],
 [33924,958,503,61,940,698,963,837,-.30,-.02,0.],
 [33930,957,525,50,945,701,976,796,-.28,-.02,0.],
 [33936,946,584,41,916,759,960,790,-.08,-.02,0.],
 [33942,930,716,34,904,877,965,811,-.02,-.32,37.35],
 [33948,918,785,27,900,932,923,874,-.02,-.25,37.35],
 [33954,909,828,23,896,954,915,896,-.02,-.23,37.35],
 [33960,900,852,20,890,958,908,909,-.02,-.22,37.35],
 [33975,895,870,18,885,956,901,922,-.02,-.18,37.35],
 [33990,895,875,17,885,961,900,943,.03,.05,38.80],
 [34014,895,875,17,885,961,900,943,.03,.05,38.80],
]

def _row(frame):
    return body._track(KEYS,frame)

def _palette():
    mats=art._materials()
    mats['skin']=body._palette('final pale adult skin','e4e2ed','928ba8',light=(-.4,-.6,.65))
    mats['head_skin']=body._palette('final rounded head crescent','e8e6f2','9c95b1',light=(-.30,-.67,.68))
    mats['pants']=body._palette('final gray trousers','868391','4c485f',light=(-.4,-.6,.65))
    for name in ('skin','head_skin','pants'):
        ramp=next(n for n in mats[name].node_tree.nodes if n.type=='VALTORGB')
        ramp.color_ramp.interpolation='EASE'
        ramp.color_ramp.elements[0].position=.035
        ramp.color_ramp.elements[1].position=.28 if name=='head_skin' else .38
    return mats

def _camera_point(cam,x,y,depth=None,world_y=None):
    rot=cam.rotation_euler.to_matrix();right=rot@Vector((1,0,0));up=rot@Vector((0,1,0));forward=rot@Vector((0,0,-1))
    focal=1920*cam.data.lens/cam.data.sensor_width
    ray=forward+right*((x-960)/focal)+up*((540-y)/focal)
    if world_y is not None:depth=(world_y-cam.location.y)/ray.y
    return cam.location+ray*depth,depth

def _project(cam,p):
    q=cam.matrix_world.inverted()@Vector(p);f=1920*cam.data.lens/cam.data.sensor_width
    return Vector((960+f*q.x/-q.z,540-f*q.y/-q.z))

def _write_pose(actor):
    rig=actor['rig']
    for name,target in actor['pose_targets'].items():
        rest=rig.data.bones[name];parent=rest.parent
        conversion=({'parent_matrix':actor['pose_targets'][parent.name],
                     'parent_matrix_local':parent.matrix_local} if parent else {})
        rig.pose.bones[name].matrix_basis=rest.convert_local_to_pose(target,rest.matrix_local,invert=True,**conversion)

def build(scene,environment_state):
    col=bpy.data.collections.new('PLAZA ACTOR source protagonist');scene.collection.children.link(col)
    saved={'_head':body._head,'_hands':body._hands}
    try:
        body._head=art._head;body._hands=art._hands
        actor=body._actor(scene,col,_palette(),False)
    finally:
        for key,value in saved.items():setattr(body,key,value)
    actor['name']='PLAZA ACTOR PROTAGONIST'
    for obj in list(col.objects):
        obj.name=obj.name.replace('OFFICE PROTAGONIST','PLAZA ACTOR PROTAGONIST')
        obj['gravity_source_shot']='PART16_048';obj['gravity_actor_candidate']=VERSION
        obj['gravity_native_reference_pixels']=0
    rig=actor['rig'];rig.rotation_euler=(0,0,math.pi);rig.scale=(SCALE,)*3
    actor['source_curl'].rotation_euler.z=math.radians(135)
    actor['environment']=environment_state;actor['scene']=scene;actor['frame_diagnostics']={}
    actor['initial_bind_geometry']=sum(len(o.data.vertices) for o in actor['objects'] if o.type=='MESH')
    for frame in range(*[plaza.FRAME_SCOPE[0],plaza.FRAME_SCOPE[1]+1]):
        scene.frame_set(frame);bpy.context.view_layer.update()
        pose(actor,frame,keyframe=True)
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
    return actor

def pose(actor,frame,keyframe=False):
    scene=actor['scene'];cam=scene.camera;rig=actor['rig'];j=actor['joints']
    x,y,r,lx,ly,rx,ry,lo,ro,plane=_row(frame)
    focal=1920*cam.data.lens/cam.data.sensor_width
    world_head,depth=_camera_point(cam,x,y,depth=focal*body.RADIUS*SCALE/r,
                                   world_y=plane if frame>=33942 else None)
    rotation=Matrix.Rotation(math.pi,3,'Z')
    rig.location=world_head-rotation@(j['head']*SCALE)
    rig.rotation_euler=(0,0,math.pi);rig.scale=(SCALE,)*3
    bpy.context.view_layer.update()
    actor['pose_targets']={name:mat.copy() for name,mat in actor['rest_matrices'].items()}
    residuals={};targets={}
    # Rear camera: image-left leg is the protagonist's anatomical right.
    for suffix,px,py,offset in (('R',lx,ly,lo),('L',rx,ry,ro)):
        world_sole,_=_camera_point(cam,px,py,depth=depth+offset)
        # The native heel/instep/sole has real thickness below its ankle.
        ankle_goal=rig.matrix_world.inverted()@(world_sole+Vector((0,0,.070*SCALE)))
        hip=j['hip.'+suffix]
        # A backward folded knee follows the source, without stretching either
        # link or drawing a 2D surrogate leg between screen landmarks.
        pole=hip+Vector((-.10 if suffix=='L' else .10,.65,-.30))
        knee,ankle,error=body._solve_two(hip,ankle_goal,actor['bone_lengths']['thigh.'+suffix],actor['bone_lengths']['shin.'+suffix],pole)
        body._set_bone(actor,'thigh.'+suffix,hip,knee)
        body._set_bone(actor,'shin.'+suffix,knee,ankle)
        toe_vector=j['toe.'+suffix]-j['ankle.'+suffix]
        # In the deeply folded swing the heel turns upward, exposing the sole.
        fold=max(0.,min(1.,(ankle.z-.28)/.48))
        toe_vector=Matrix.Rotation(-.85*fold,3,'X')@toe_vector
        body._set_bone(actor,'foot.'+suffix,ankle,ankle+toe_vector)
        residuals[suffix]={'ankle_goal_error_m':float(error),
                           'sole_target_px':[float(px),float(py)],'target_is_occluded_inference':bool(offset<-.20),
                           'ankle_world':list(rig.matrix_world@ankle),
                           'ankle_projected_px':list(_project(cam,rig.matrix_world@ankle)),
                           'goal_world':list(world_sole)}
        targets[suffix]=world_sole
    # Arms/hands, body/head and digits retain the actual pocket rest design.
    for name in actor['pose_targets']:
        if name.startswith(('finger','thumb')):
            rest=rig.data.bones[name];parent=rest.parent
            actor['pose_targets'][name]=actor['pose_targets'][parent.name]@parent.matrix_local.inverted()@rest.matrix_local
    _write_pose(actor)
    if keyframe:
        for path in ('location','rotation_euler','scale'):rig.keyframe_insert(data_path=path,frame=frame)
        for pb in rig.pose.bones:
            for path in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=path,frame=frame)
    bpy.context.view_layer.update()
    head_world=actor['head'].matrix_world.translation
    error=(Vector((x,y))-_project(cam,head_world)).length
    diagnostic={'frame':frame,'source_head_circle_px':[x,y,r],
                'head_observed':frame<=33936,'head_support_world_y':float(world_head.y),
                'constant_actor_scale':SCALE,'head_projection_error_px':float(error),
                'legs':residuals,'visibility_keyframes':False,
                'source_observation':'original private MP4, manually inspected bounded final-shot keys',
                'status':'CONSTRUCTION_CANDIDATE_NOT_CONTACT_OR_MOTION_PASS'}
    actor['frame_diagnostics'][str(frame)]=diagnostic
    return diagnostic

def occlusion_diagnostic(actor,frame):
    """Finite native visibility samples and closest frozen-crater surface.

    This is a geometry query only, not a rendered appearance or contact PASS.
    It exposes incompatible staging instead of hiding limbs via render flags.
    """
    from mathutils.bvhtree import BVHTree
    scene=actor['scene'];scene.frame_set(frame);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
    vertices=[];polys=[];names=[]
    for obj in actor['environment']['objects']:
        if obj.type!='MESH' or obj.get('gravity_asset_role') not in {'closed fractured concrete slab','closed crater earth with branching fracture walls'}:continue
        mesh=obj.data;start=len(vertices);vertices.extend(obj.matrix_world@v.co for v in mesh.vertices)
        for p in mesh.polygons:polys.append(tuple(start+i for i in p.vertices));names.append(obj.name)
    bvh=BVHTree.FromPolygons(vertices,polys,all_triangles=False)
    rig=actor['rig'];camera=scene.camera;origin=camera.matrix_world.translation
    samples=[]
    for obj in actor['objects']:
        if obj.type!='MESH' or obj.name.endswith('_outline') or 'toe' in obj.name:continue
        evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
        step=max(1,len(mesh.vertices)//48)
        for vi in range(0,len(mesh.vertices),step):
            vertex=mesh.vertices[vi]
            p=evaluated.matrix_world@vertex.co;delta=p-origin
            if delta.length<1e-6:continue
            hit=bvh.ray_cast(origin,delta.normalized(),max(0.,delta.length-1e-4))
            samples.append(hit[0] is None)
        evaluated.to_mesh_clear()
    feet={}
    for side in ('L','R'):
        obj=next(o for o in actor['objects'] if 'bare heel instep foot '+side in o.name and not o.name.endswith('_outline'))
        ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
        d=[]
        for vi in range(0,len(mesh.vertices),max(1,len(mesh.vertices)//32)):
            v=mesh.vertices[vi]
            p=ev.matrix_world@v.co;q,normal,index,distance=bvh.find_nearest(p)
            if q is not None:d.append((distance,names[index]))
        ev.to_mesh_clear()
        if d:
            nearest=min(d)
            feet[side]={'nearest_sample_surface_distance_m':float(nearest[0]),'nearest_object':nearest[1],
                        'note':'Minimum vertex/surface distance is not proof of sole planting or nonpenetration.'}
    return {'frame':frame,'crater_visible_surface_samples':sum(samples),'sample_count':len(samples),
            'crater_occluded_surface_samples':len(samples)-sum(samples),'foot_support':feet,
            'all_actor_render_flags_retained':all(not o.hide_render for o in actor['objects']),
            'rendered_visual_assessment':False}

def validate(actor):
    rig=actor['rig'];errors=[]
    for pb in rig.pose.bones:
        errors.append(abs((pb.tail-pb.head).length-actor['bone_lengths'][pb.name]))
    return {'version':VERSION,'reused_asset':'V1 OFFICE adult protagonist with R16 native pocket hands/head curl',
            'primary_protagonist_present':True,'daybreak_present':False,'native_armature_bones':len(rig.data.bones),
            'native_actor_objects':len(actor['objects']),'constant_actor_scale':SCALE,
            'maximum_evaluated_local_bone_length_error_m':max(errors),
            'hand_pose':'native tucked pocket rest, not hidden palms',
            'actor_hidden_for_ending':False,'ending_method':'physical rearward path behind frozen crater solids',
            'source_image_inputs':0,'status':'NATIVE_ACTOR_BUILD_NOT_VISUAL_OR_CONTACT_APPROVAL'}
