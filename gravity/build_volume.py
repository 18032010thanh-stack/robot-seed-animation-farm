"""Render the V1 native candidate on an authorized backend with source IDs.

This driver is deliberately scope-gated. It does not output placeholders for
unimplemented sections and never substitutes the reference image for a render.
"""
import argparse
import hashlib
import json
import os
import resource
import sys
import time
from pathlib import Path

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'legacy_contours'))
import bpy
from mathutils import Matrix, Vector
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.materials import make_materials, add_outline
from volumetric.camera import make_camera, set_camera, projected_pixel
from volumetric.environment import build_chamber,build_contact
from volumetric.fx import bake_rise_fx
from volumetric.character import build_actor, set_pose
from volumetric.face import build_face, set_expression
from control.runtime.render_backend import resolve_backend


def source_id():
    paths=sorted((ROOT/'volumetric').glob('*.py'))
    paths+=[ROOT/n for n in ('build_volume.py','prepare_garment.py','native_canvas.py','room_native.py',
                             'head_native.py','character_native.py','rise_head_track.py',
                             'contact_native.py','rise_fx.py','render_config.json')]
    paths+=sorted((ROOT/'legacy_contours').glob('*.py'))
    paths+=[ROOT/'control/runtime/render_backend.py',
            ROOT/'docs/CLOUD_EXECUTION_AUTHORIZATION_20261215.md']
    h=hashlib.sha256()
    for path in sorted(set(paths)):
        h.update(path.relative_to(ROOT).as_posix().encode());h.update(b'\0');h.update(path.read_bytes())
    return h.hexdigest()


def _light(scene,name,position,power,size,color):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.location=position
    obj.rotation_euler=(Vector((0,0,.75))-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj


def build_scene(shot,fx_scope,garment_profile='kinematic'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    cfg=json.loads((ROOT/'render_config.json').read_text())
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=cfg['samples']
    scene.cycles.use_denoising=False;scene.cycles.seed=cfg['seed'];scene.cycles.use_animated_seed=False
    scene.cycles.transparent_max_bounces=128
    scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1.0;scene.render.film_transparent=False
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.world=bpy.data.worlds.new('Gravity Candidate World');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.008,.010,.024,1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.12
    camera=make_camera(scene)
    architecture=None
    if shot=='cup':
        from volumetric.cup_stage import cup_state
        cup_frames=list(range(7954,7995))
        architecture={'kind':'cup_corner','hatch':cup_state(7954)['required_hatch'],
                      'cameras':[cup_state(f)['camera'] for f in cup_frames],
                      'source_frames':cup_frames}
    room=build_chamber(scene,camera,architecture=architecture)
    if shot=='rise':
        contact=build_contact(scene,camera)
        fx=bake_rise_fx(scene,camera,*fx_scope)
        room['stats']['contact_bank']=contact['stats'];room['stats']['chalk_fx']=fx['stats']
    mats=make_materials()
    cup_lighting=None
    if shot=='cup':
        from volumetric.cup_lighting import configure
        cup_lighting=configure(scene,mats)
    actor=build_actor(mats)
    if cup_lighting is not None:actor['cup_lighting']=cup_lighting
    # Approved V2.0: authored silhouette and pose correctives drive clothing.
    # The rejected R09 full-cloth default is retained only as an explicit route.
    if garment_profile=='cloth_cache':
        cache_root=os.environ.get('GRAVITY_GARMENT_CACHE')
        if not cache_root:
            raise RuntimeError('cloth_cache explicitly selected without a verified full-shot cache')
        from volumetric.garment_cache import attach_cached_garment
        room['stats']['garment_cache']=attach_cached_garment(
            actor,shot,cache_root,expected_source_sha256=source_id(),
            expected_commit=os.environ.get('GITHUB_SHA','local-build-only'))
    elif garment_profile=='kinematic':
        from volumetric.garment_cage import replace_garment
        garment=replace_garment(actor,profile='kinematic')
        room['stats']['garment_kinematic']=garment['receipt']
    else:
        raise ValueError('Unknown garment profile: '+garment_profile)
    if shot=='rise':
        from volumetric.rise_head_style import install as install_rise_head_style
        room['stats']['rise_head_style']=install_rise_head_style(actor['head'])
    for obj in actor.get('outline_objects',actor.get('objects',[])):
        if obj.type=='MESH' and not obj.get('gravity_no_outline',False):
            default_thickness=.027 if obj==actor['head'] else .022
            add_outline(obj,obj.get('gravity_outline_thickness_hint',default_thickness))
    from volumetric.contours import configure as configure_contours
    actor['native_contours']=configure_contours(scene,actor)
    face=build_face(actor['head'],mats,radius=.57)
    if shot=='cup':
        from volumetric.cup_stage import cup_state
        from volumetric.props import build_bowl
        from volumetric.hatch import build_hatch,carve_aperture
        staging=cup_state(fx_scope[0])
        aperture=carve_aperture(room['objects'],staging['required_hatch'])
        hatch=build_hatch(scene,staging['required_hatch'],mats)
        if not aperture.get('changed_objects'):
            raise RuntimeError('Cup hatch requires an actual opening in the chamber wall')
        hatch['stats']['wall_aperture_carved']=True
        bowl=build_bowl(mats)
        actor['bowl']=bowl
        from volumetric.cup_fx import build_cup_fx,bake_cup_fx
        actor['cup_fx']=build_cup_fx(scene,bowl)
        bake_cup_fx(actor['cup_fx'],cup_state)
        room['stats']['cup_aperture']=aperture
        room['stats']['cup_hatch']=hatch.get('stats',{'status':'CANDIDATE_NOT_REVIEWED'})
        room['stats']['cup_bowl']={'nominal_dimensions':list(bowl['nominal_dimensions']),
                                  'status':bowl['status'],'limitations':bowl['limitations']}
        room['stats']['cup_lighting']={
            'version':cup_lighting['version'],'config':cup_lighting['config'],
            'status':'POSITION_AWARE_NPR_CANDIDATE_NOT_VISUALLY_APPROVED'}
        room['stats']['cup_fx']=actor['cup_fx']['stats']
    lights=[_light(scene,'Warm chamber key',(-3,-4,7),650,3,(1,.83,.61)),
            _light(scene,'Cool chamber fill',(4,-1,4),160,4,(.48,.60,1))]
    if shot=='cup':
        from volumetric.cup_fx import configure_overlay
        room['stats']['cup_foreground_fx']=configure_overlay(scene,actor['cup_fx'])
    scene['candidate_status']='NOT_VISUALLY_APPROVED'
    scene['source_reference_sha256']='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
    scene['pipeline']='native_volume_rig_plus_authored_surface_graphics'
    scene['reference_pixels']=0
    scene['cast_shadow_status']='geometry_driven_floor_contact_AO; directional_cast_shadow_pending'
    return scene,camera,room,actor,face


def _frame_state(scene,camera,actor,face,frame,shot,keyframe=False):
    scene.frame_set(frame)
    if shot=='cup':
        from volumetric.cup_stage import cup_state
        from volumetric.props import set_bowl_pose
        staging=cup_state(frame)
        actor['rig'].location=staging['actor_offset']
        actor['rig'].rotation_mode='XYZ'
        actor['rig'].rotation_euler=(0,0,staging['actor_yaw'])
        if keyframe:
            # Object transforms and pose-bone curves share this Action.
            # Key the staged root before set_pose inserts bone keys and
            # evaluates the depsgraph; otherwise the previous root key is
            # restored and then accidentally baked into every later frame.
            for path in ('location','rotation_euler','rotation_quaternion','scale'):
                actor['rig'].keyframe_insert(data_path=path,frame=frame)
        set_bowl_pose(actor['bowl']['root'],staging['bowl_position'],staging['bowl_euler'])
        actor['cup_staging']=staging
        from volumetric.cup_lighting import set_frame as set_cup_lighting
        actor['cup_lighting_emitters']=set_cup_lighting(
            actor['cup_lighting'],staging,frame,keyframe=keyframe)
        from volumetric.cup_fx import set_frame as set_cup_fx
        actor['cup_fx_state']=set_cup_fx(actor['cup_fx'],staging,frame,keyframe=False)
    set_pose(actor,frame,shot=shot,keyframe=keyframe)
    set_expression(face,frame,shot=shot)
    set_camera(camera,frame,shot=shot)
    bpy.context.view_layer.update()
    if shot=='cup':
        expected_root=(Matrix.Translation(Vector(staging['actor_offset'])) @
                       Matrix.Rotation(staging['actor_yaw'],4,'Z'))
        root_error=max(abs(actor['rig'].matrix_world[row][column]-expected_root[row][column])
                       for row in range(4) for column in range(4))
        actor['pose_residuals']['evaluated_root_world_matrix_max']=root_error
        if root_error>1.e-5:
            raise RuntimeError(f'Evaluated staged root mismatch at F{frame}: {root_error:.8f}')
    from volumetric.contours import set_frame as set_native_contours
    actor['native_contour_state']=set_native_contours(actor['native_contours'],frame,keyframe=keyframe)
    if keyframe:
        rig=actor['rig']
        for bone in rig.pose.bones:
            for path in ('location','rotation_quaternion','rotation_euler','scale'):
                bone.keyframe_insert(data_path=path,frame=frame,group=bone.name)
        keyed_objects=[rig,camera,actor['head']]
        if shot=='cup':keyed_objects.append(actor['bowl']['root'])
        for obj in keyed_objects:
            for path in ('location','rotation_euler','rotation_quaternion','scale'):
                obj.keyframe_insert(data_path=path,frame=frame)
        for path in ('lens','shift_x','shift_y'):
            camera.data.keyframe_insert(data_path=path,frame=frame)
        for obj in scene.objects:
            if obj.type=='MESH' and obj.name.startswith('Face'):
                obj.keyframe_insert(data_path='hide_render',frame=frame)


def _structure(scene,camera,actor,room):
    rig=actor['rig']
    all_meshes=[o for o in scene.objects if o.type=='MESH']
    image_inputs=[{'name':im.name,'source':im.source} for im in bpy.data.images
                  if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if image_inputs:
        raise RuntimeError('External/reference image-backed inputs prohibited: '+str(image_inputs))
    head=actor['head']
    centre=head.matrix_world.translation
    actor_objects=actor.get('objects',[])
    return {'armature_objects':sum(o.type=='ARMATURE' for o in scene.objects),
            'deform_bones':sum(b.use_deform for b in rig.data.bones),
            'bone_count':len(rig.data.bones),
            'actor_meshes':sum(o.type=='MESH' for o in actor_objects),
            'mesh_objects':len(all_meshes),
            'mesh_vertices':sum(len(o.data.vertices) for o in all_meshes),
            'camera_type':camera.data.type,'camera_lens':camera.data.lens,
            'head_projected_pixel':projected_pixel(scene,camera,centre),
            'native_room':room['stats'],'external_reference_images':0,
            'actor_structure':actor.get('structure_metrics',{}),
            'pose_evaluated_max_head_error':actor.get('pose_residuals',{}).get('evaluated_bone_head_max'),
            'visual_status':'NOT_REVIEWED','motion_status':'NOT_REVIEWED',
            'limitations':['candidate geometry and depth need source comparison',
                           'floor contact AO implemented; directional cast shadow pass still pending',
                           'retained chalk/particle FX and raised earth bank require visual review',
                           'new room camera calibration is inferred, not original']}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',required=True,type=int);parser.add_argument('--end',required=True,type=int)
    parser.add_argument('--shot',choices=['rise','cup'],default='rise')
    parser.add_argument('--out',required=True,type=Path);parser.add_argument('--save-scene',action='store_true')
    parser.add_argument('--build-only',action='store_true')
    parser.add_argument('--garment-profile',choices=['kinematic','cloth_cache'],default='kinematic')
    parser.add_argument('--art-profile',choices=['volume','hybrid_rise'],default='volume')
    parser.add_argument('--art-frames',help='Optional comma-separated native illustration states; defaults to the requested range')
    parser.add_argument('--frames',help='Optional selected source frame IDs within start/end; all are rendered without changing quality')
    parser.add_argument('--receipt-dir',type=Path,help='Native scene and receipt directory; useful for bounded cloud storage')
    parser.add_argument('--render-backend',choices=['auto','cloud','github'],default='auto')
    parser.add_argument('--source-base-commit',help='Locked source base, recorded separately from the executed working tree')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    scope=(8058,8117) if args.shot=='rise' else (7954,7994)
    if not scope[0]<=args.start<=args.end<=scope[1]:
        raise ValueError('No candidate implementation outside its declared source interval')
    requested_frames=([int(value) for value in args.frames.split(',')]
                      if args.frames else list(range(args.start,args.end+1)))
    if not requested_frames or len(set(requested_frames))!=len(requested_frames):
        raise ValueError('Selected source frames must be nonempty and unique')
    if any(frame<args.start or frame>args.end for frame in requested_frames):
        raise ValueError('Selected source frame leaves the declared render range')
    requested_frames=sorted(requested_frames)
    if args.art_profile=='hybrid_rise' and args.shot!='rise':
        raise ValueError('V1 authored hybrid illustration is implemented only for RISE')
    if args.art_frames and args.art_profile!='hybrid_rise':
        raise ValueError('Art-state selection requires the hybrid RISE profile')
    execution=resolve_backend(args.render_backend,args.source_base_commit)
    args.out.mkdir(parents=True,exist_ok=True)
    sid=source_id();durable=args.receipt_dir or ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter();scene,camera,room,actor,face=build_scene(args.shot,(args.start,args.end),args.garment_profile)
    build_seconds=time.perf_counter()-started
    # Store the complete declared candidate shot as editable animation even
    # when this request only renders selected risk frames.
    scene.frame_start=scope[0];scene.frame_end=scope[1]
    if args.shot=='cup' and actor['cup_fx'].get('overlay'):
        overlay_scene=actor['cup_fx']['overlay']['scene']
        overlay_scene.frame_start=scope[0];overlay_scene.frame_end=scope[1]
    for frame in range(scope[0],scope[1]+1):
        _frame_state(scene,camera,actor,face,frame,args.shot,keyframe=True)
    hybrid=None
    if args.art_profile=='hybrid_rise':
        from volumetric.illustration import bake_illustration,verify_native_animation
        art_frames=([int(value) for value in args.art_frames.split(',')]
                    if args.art_frames else requested_frames)
        if not set(requested_frames).issubset(art_frames):
            raise ValueError('Every requested render frame needs its own native art state')
        hybrid=bake_illustration(scene,camera,actor,art_frames,
            pose_callback=lambda frame:_frame_state(scene,camera,actor,face,frame,args.shot))
        verify_native_animation(hybrid,scene)
        room['stats']['hybrid_illustration']=hybrid['receipt']
        from volumetric.environment import configure_hybrid_contact
        room['stats']['hybrid_contact_support']=configure_hybrid_contact(room)
        scene['pipeline']='V1_authored_native_illustration_skinned_to_3D_rig_in_shared_room_depth'
    for action in bpy.data.actions:
        for fcurve in action.fcurves:
            for point in fcurve.keyframe_points:point.interpolation=('CONSTANT' if fcurve.data_path in ('hide_render','hide_viewport') else 'LINEAR')
    _frame_state(scene,camera,actor,face,args.start,args.shot)
    structure=_structure(scene,camera,actor,room)
    structure.update({'source_sha256':sid,'commit':execution['commit'],
                      'run_id':execution['run_id'],'backend':execution['backend'],
                      'execution':execution,'runtime':bpy.app.version_string,
                      'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,
                      'build_seconds':build_seconds,'actor_animation_scope':list(scope),
                      'fx_animation_scope':[args.start,args.end] if args.shot=='rise' else list(scope),
                      'full_scene_animation_complete':(args.shot=='cup' or (args.start,args.end)==scope)
                          and (hybrid is None or hybrid['receipt']['full_art_animation_complete']),
                      'art_profile':args.art_profile,
                      'art_animation_scope':hybrid['receipt']['art_animation_scope'] if hybrid else 'VOLUMETRIC_RIG',
                      'animation_completeness_scope':'implemented_candidate_components_only_not_source_content_approval',
                      'picture_fps':30,'size':[1920,1080],
                      'requested_source_frames':requested_frames,
                      'peak_rss_mib_after_build':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024})
    scene['render_execution_backend']=execution['backend']
    scene['render_execution_id']=execution['run_id']
    scene['render_source_sha256']=sid
    if args.save_scene:
        scene_path=durable/(f'{args.shot}_{args.start}_{args.end}_animated.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(scene_path),compress=True)
        structure['saved_scene']={'path':str(scene_path.resolve()),
                                 'sha256':hashlib.sha256(scene_path.read_bytes()).hexdigest(),
                                 'bytes':scene_path.stat().st_size}
    for frame in requested_frames:
        _frame_state(scene,camera,actor,face,frame,args.shot)
        receipt=dict(structure,frame=frame,source_seconds=frame/30)
        receipt['head_projected_pixel']=projected_pixel(scene,camera,actor['head'].matrix_world.translation)
        receipt['pose_goal_residuals']=dict(actor.get('pose_residuals',{}))
        receipt['native_contour_state']=actor['native_contour_state']
        if args.shot=='cup':
            receipt['cup_stage']=actor['cup_staging']
            receipt['hand_bowl_contact_status']='NOT_VISUALLY_APPROVED'
            receipt['cup_lighting_emitters']=actor['cup_lighting_emitters']
            receipt['cup_fx_state']=actor['cup_fx_state']
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{frame:06d}.png')
            t=time.perf_counter();bpy.ops.render.render(write_still=True)
            path=Path(scene.render.filepath)
            if not path.is_file():raise RuntimeError('No actual native output')
            receipt.update({'render_seconds':time.perf_counter()-t,'png_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,
                            'peak_rss_mib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024})
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('VOLUME_RECEIPT '+json.dumps(receipt),flush=True)


if __name__=='__main__':main()
