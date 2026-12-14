"""Native cleaner-corridor scene build and saved replay.

The primary 60-frame shot integrates the frozen reusable cleaner. Reverse
views remain environment diagnostics until their two actors are staged.
"""
from __future__ import annotations
from array import array
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
VERSION='GRAVITY_V1_CLEANER_CORRIDOR_NATIVE_SCENE_R02'
FRAMES=tuple(range(8316,8376))+tuple(range(8398,8437))


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def is_cleaner_object(obj):
    # The frozen native vector emitter gives facial-ink objects generic
    # path names. Ownership and the placement ancestry include those too.
    if obj.get('gravity_cleaner_owner'):return True
    current=obj
    while current is not None:
        if current.name.startswith('Cleaner'):return True
        current=current.parent
    return False


def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());digest=hashlib.sha256()
    for relative,expected in sorted(closure['files'].items()):
        raw=(ROOT/relative).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:raise RuntimeError('Frozen corridor dependency changed: '+relative)
        digest.update(relative.encode()+b'\0'+raw)
    return digest.hexdigest(),closure


def build_scene():
    import bpy
    from research.cleaner_corridor_r02 import environment
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.name='CleanerCorridorNativeScene'
    cfg=json.loads((ROOT/'render_config.json').read_text());scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.cycles.samples=cfg['samples'];scene.cycles.seed=cfg['seed'];scene.cycles.use_animated_seed=False;scene.cycles.use_denoising=False
    scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2;scene.cycles.transparent_max_bounces=128
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1.;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
    scene.render.use_motion_blur=False;scene.render.film_transparent=False
    scene.view_settings.view_transform=cfg['view_transform'];scene.view_settings.look=cfg['look'];scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
    scene.frame_start=8316;scene.frame_end=8436
    world=bpy.data.worlds.new('CORRIDOR cool ambient world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.18,.28,1);world.node_tree.nodes['Background'].inputs[1].default_value=.24;scene.world=world
    scene.use_nodes=True;t=scene.node_tree;t.nodes.clear();layer=t.nodes.new('CompositorNodeRLayers')
    glow=t.nodes.new('CompositorNodeGlare');glow.name='Actual distant lamp optical glow';glow.glare_type='FOG_GLOW';glow.quality='HIGH';glow.threshold=1.6;glow.size=8;glow.mix=0
    out=t.nodes.new('CompositorNodeComposite');t.links.new(layer.outputs['Image'],glow.inputs['Image']);t.links.new(glow.outputs['Image'],out.inputs['Image'])
    state=environment.build(scene)
    from research.cleaner_corridor_r02 import actor_staging
    actor,receipts=actor_staging.build_and_bake(scene,state)
    state['cleaner']=actor;state['actor_staging_receipts']=receipts;state['character_present']=True
    # No unstaged primary pose may leak into the later reverse cut.
    for obj in list(scene.objects):
        if is_cleaner_object(obj):
            # Existing eyelid visibility keys remain owned by the head API.
            if obj.animation_data and obj.animation_data.action and any(f.data_path=='hide_render' for f in obj.animation_data.action.fcurves):
                obj.hide_render=True;obj.keyframe_insert(data_path='hide_render',frame=8398);obj.keyframe_insert(data_path='hide_render',frame=8436)
            else:
                for f,hidden in ((8316,False),(8375,False),(8398,True),(8436,True)):
                    obj.hide_render=hidden;obj.keyframe_insert(data_path='hide_render',frame=f)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            if curve.data_path=='hide_render':
                for key in curve.keyframe_points:key.interpolation='CONSTANT'
    install_contact_accent(scene,state)
    scene.frame_set(8316);return scene,state


def install_contact_accent(scene,state):
    """Observed attention/tap accent owned by the real glass and mop end."""
    import math
    import bpy
    from mathutils import Vector
    from research.cleaner_corridor_r02 import environment
    from research.mountain_landscape_v1.geometry import polyline
    material=environment.pigment('native glass contact accent','c1d0dd',alpha=.66,light=False)
    collection=state['collection'];rings=[]
    for index,r in enumerate((.024,.051)):
        obj=polyline('CORRIDOR native glass contact ring '+str(index),[(0,r*math.cos(i*math.tau/64),r*math.sin(i*math.tau/64)) for i in range(64)],.0012,material,collection,True)
        obj['effect_owner']='native mop endpoint projected onto the same real glass plane';rings.append(obj)
    for i in range(8):
        a=i*math.tau/8
        obj=polyline('CORRIDOR native glass contact radial tick '+str(i),[(0,r*math.cos(a),r*math.sin(a)) for r in (.031,.038)],.0010,material,collection)
        rings.append(obj)
    probes=[]
    for frame in FRAMES:
        scene.frame_set(frame);bpy.context.view_layer.update();endpoint=state['cleaner']['mop_root'].matrix_world@Vector((0,0,1.4))
        visible=8367<=frame<=8375
        for index,obj in enumerate(rings):
            obj.location=(state['world_window']['plane_x']+.003,endpoint.y,endpoint.z)
            factor=max(.80,min(1.20,1+.05*(frame-8371)));obj.scale=(1,factor,factor);obj.hide_render=not visible
            for path in ('location','scale','hide_render'):obj.keyframe_insert(data_path=path,frame=frame)
        if frame in (8367,8371,8375):
            probes.append({'frame':frame,'native_handle_endpoint':list(endpoint),'glass_plane_x':state['world_window']['plane_x'],
                           'endpoint_glass_signed_distance_m':endpoint.x-state['world_window']['plane_x'],'contact_pass':False})
    for obj in rings:
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:key.interpolation='CONSTANT' if curve.data_path=='hide_render' else 'LINEAR'
    state['contact_accent_probes']=probes


def captured_world_matrix(obj):
    """Canonical ordinary hidden transforms avoid Blender's lazy draw cache.

    Visibility and local transforms are not changed. Constrained or special
    parent chains retain their actual evaluated matrix. Visible objects
    always use matrix_world, as they do in the production image.
    """
    if not obj.hide_render:return obj.matrix_world
    def ordinary(current):
        if current.constraints:return None
        if current.parent is None:return current.matrix_basis.copy()
        if current.parent_type!='OBJECT':return None
        parent=ordinary(current.parent)
        return None if parent is None else parent @ current.matrix_parent_inverse @ current.matrix_basis
    canonical=ordinary(obj)
    return obj.matrix_world if canonical is None else canonical


def capture(scene):
    return {'objects':{o.name:{'matrix':[list(r) for r in captured_world_matrix(o)],'hide_render':bool(o.hide_render),
                              'bones':{b.name:[list(r) for r in b.matrix] for b in o.pose.bones} if o.type=='ARMATURE' else {}} for o in sorted(scene.objects,key=lambda o:o.name)},
            'camera_lens':scene.camera.data.lens}


def capture_scope(scene):
    import bpy
    states={}
    for frame in FRAMES:scene.frame_set(frame);bpy.context.view_layer.update();states[str(frame)]=capture(scene)
    return states


def difference(a,b):
    if type(a)!=type(b):raise RuntimeError('Native corridor replay type mismatch')
    if isinstance(a,dict):
        if a.keys()!=b.keys():raise RuntimeError('Native corridor replay identities differ')
        return max((difference(a[k],b[k]) for k in a),default=0.)
    if isinstance(a,list):
        if len(a)!=len(b):raise RuntimeError('Native corridor replay array lengths differ')
        return max((difference(x,y) for x,y in zip(a,b)),default=0.)
    if isinstance(a,(str,bool)):
        if a!=b:raise RuntimeError('Native corridor visibility mismatch')
        return 0.
    return abs(a-b)


def geometry_digest(components=None):
    import bpy
    digest=hashlib.sha256()
    # The frozen cleaner converts sewn curves into retained skinned meshes.
    # Their zero-user construction curves are not scene geometry and Blender
    # correctly drops them on save. Hash every live owner, including hidden
    # objects, rather than those unlinked intermediate datablocks.
    objects=list(bpy.context.scene.objects)
    meshes={o.data for o in objects if o.type=='MESH'}
    curves={o.data for o in objects if o.type=='CURVE'}
    component=None
    def feed(raw):
        digest.update(raw)
        if component is not None:component.update(raw)
    for mesh in sorted(meshes,key=lambda m:m.name):
        component=hashlib.sha256() if components is not None else None
        feed(mesh.name.encode()+b'\0');coords=array('f',[0.])*(len(mesh.vertices)*3);mesh.vertices.foreach_get('co',coords);feed(coords.tobytes())
        ids=array('i',[0])*len(mesh.loops);mesh.loops.foreach_get('vertex_index',ids);feed(ids.tobytes())
        mids=array('i',[0])*len(mesh.polygons);mesh.polygons.foreach_get('material_index',mids);feed(mids.tobytes())
        if components is not None:components['mesh:'+mesh.name]=component.hexdigest()
    for curve in sorted(curves,key=lambda c:c.name):
        component=hashlib.sha256() if components is not None else None
        feed(curve.name.encode()+b'\0')
        for spline in curve.splines:
            values=array('f',[0.])*(len(spline.points)*4);spline.points.foreach_get('co',values);feed(values.tobytes())
        if components is not None:components['curve:'+curve.name]=component.hexdigest()
    for obj in sorted(objects,key=lambda o:o.name):
        if obj.type=='MESH' and obj.vertex_groups:
            component=hashlib.sha256() if components is not None else None
            feed(obj.name.encode()+b'\0')
            for group in obj.vertex_groups:feed(f'{group.index}:{group.name}'.encode()+b'\0')
            for vertex in obj.data.vertices:
                for group in vertex.groups:feed(f'{vertex.index}:{group.group}:{group.weight:.9g};'.encode())
            if components is not None:components['vertex_groups:'+obj.name]=component.hexdigest()
    return digest.hexdigest()


def evaluated_actor_snapshot(scene):
    import bpy
    digest=hashlib.sha256();coordinates={}
    for frame in (8316,8341,8356,8371,8375):
        scene.frame_set(frame);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
        for obj in sorted(scene.objects,key=lambda o:o.name):
            if obj.type!='MESH' or not is_cleaner_object(obj):continue
            evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
            digest.update(str(frame).encode()+b'\0'+obj.name.encode()+b'\0')
            coords=array('f',[0.])*(len(mesh.vertices)*3);mesh.vertices.foreach_get('co',coords);digest.update(coords.tobytes())
            coordinates[f'{frame}:{obj.name}']=coords;evaluated.to_mesh_clear()
    return digest.hexdigest(),coordinates


def evaluated_actor_digest(scene):return evaluated_actor_snapshot(scene)[0]


def actor_coordinate_difference(expected,actual):
    import math
    if expected.keys()!=actual.keys():raise RuntimeError('Saved evaluated actor object identities changed')
    maximum=0.;changes=[]
    for name,old in expected.items():
        new=actual[name]
        if len(old)!=len(new):raise RuntimeError('Saved evaluated actor vertex count changed: '+name)
        error=0.;index=0
        for i,(a,b) in enumerate(zip(old,new)):
            if not math.isfinite(a) or not math.isfinite(b):raise RuntimeError('Nonfinite evaluated actor coordinate: '+name)
            delta=abs(a-b)
            if delta>error:error=delta;index=i
        maximum=max(maximum,error)
        if error:changes.append({'frame_object':name,'maximum_absolute_actor_local_error':error,
                                 'vertex_index':index//3,'axis_index':index%3,'constructed_value':old[index],'reopened_value':new[index]})
    return maximum,sorted(changes,key=lambda item:item['maximum_absolute_actor_local_error'],reverse=True)[:12]


def main():
    if '--source-id' in sys.argv:print(source_identity()[0]);return
    ap=argparse.ArgumentParser();ap.add_argument('--start',required=True,type=int);ap.add_argument('--end',required=True,type=int)
    ap.add_argument('--out',required=True,type=Path);ap.add_argument('--save-scene',action='store_true');ap.add_argument('--build-only',action='store_true')
    ap.add_argument('--diagnostic-environment-only',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if args.start>args.end or any(f not in FRAMES for f in range(args.start,args.end+1)):raise ValueError('Scope is8316–8375 or8398–8436; child frontal cut is independent')
    if not args.build_only:
        if os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('Blender images render on GitHub only')
        if args.start>=8398 and not args.diagnostic_environment_only:raise RuntimeError('Reverse cleaner and foreground child are not staged; only an explicitly labelled environment diagnostic is allowed')
    sid,closure=source_identity();started=time.perf_counter()
    import bpy
    from research.cleaner_corridor_r02 import environment
    scene,state=build_scene()
    unused_construction_data={'curves':[c.name for c in bpy.data.curves if c.users==0],
                              'meshes':[m.name for m in bpy.data.meshes if m.users==0]}
    staged=state['actor_staging_receipts']
    print('CLEANER_STAGING_MEASUREMENTS',json.dumps({key:staged[key] for key in
          ('maximum_head_bounds_error_px','maximum_wrist_clamp_error_m','maximum_link_length_error_m','shaft_constant_world_length_m')}),flush=True)
    structural=environment.validate(state);expected=capture_scope(scene);geometry_components={};geometry=geometry_digest(geometry_components);actor_geometry,actor_coordinates=evaluated_actor_snapshot(scene)
    actor_staging=state['actor_staging_receipts'];contact_probes=state['contact_accent_probes'];surface_art=state['surface_art_receipt']
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid;scene['candidate_status']='PRIMARY_CLEANER_NATIVE_CANDIDATE_REVERSE_UNSTAGED'
    scene['source_shots']='PART05_002,PART05_004';scene['primary_cleaner_present']=True;scene['missing_reverse_foreground_child']=True
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    scene.frame_set(args.start);blend=durable/f'cleaner_corridor_r02_{args.start}_{args.end}_animated.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True);blend_sha=sha(blend)
    del state
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene
    replay=capture_scope(scene);error=difference(expected,replay);reopened_components={};reopened_geometry=geometry_digest(reopened_components)
    reopened_actor_geometry,reopened_actor_coordinates=evaluated_actor_snapshot(scene)
    actor_error,actor_changes=actor_coordinate_difference(actor_coordinates,reopened_actor_coordinates)
    validation={'object_and_bone_transform_maximum_error':error,'static_geometry_exact_equal':geometry==reopened_geometry,
                'constructed_static_geometry_sha256':geometry,'reopened_static_geometry_sha256':reopened_geometry,
                'changed_static_geometry_components':[name for name in sorted(set(geometry_components)|set(reopened_components)) if geometry_components.get(name)!=reopened_components.get(name)],
                'evaluated_actor_exact_equal':actor_geometry==reopened_actor_geometry,
                'constructed_evaluated_actor_sha256':actor_geometry,'reopened_evaluated_actor_sha256':reopened_actor_geometry,
                'evaluated_actor_maximum_absolute_local_coordinate_error':actor_error,
                'evaluated_actor_hash_gate':'STRICT_BYTE_EQUAL','hidden_transform_probe':'canonical_ordinary_parent_basis_no_visibility_changes',
                'static_geometry_scope':'every scene-owned mesh, curve and vertex group, including hidden objects',
                'unused_construction_datablocks_not_part_of_scene':unused_construction_data,
                'largest_evaluated_actor_coordinate_differences':actor_changes}
    print('CLEANER_NATIVE_REPLAY_DIAGNOSTIC',json.dumps(validation),flush=True)
    (args.out/'build_validation_attempt.json').write_text(json.dumps(validation,indent=2)+'\n')
    if error>=3e-5 or geometry!=reopened_geometry or actor_geometry!=reopened_actor_geometry:raise RuntimeError('Saved native corridor transform, static geometry or evaluated geometry equality failed')
    common={'version':VERSION,'source_sha256':sid,'source_closure_file_count':len(closure['files']),'source_reference_sha256':environment.REFERENCE_SHA256,
            'commit':os.environ.get('GITHUB_SHA','local-build-only'),'run_id':os.environ.get('GITHUB_RUN_ID'),
            'runtime':bpy.app.version_string,'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,'size':[1920,1080],'picture_fps':30,
            'implemented_environment_scopes':[[8316,8375],[8398,8436]],'implemented_primary_actor_scope':[8316,8375],'excluded_source_range':[8376,8397],
            'native_baked_frames':len(FRAMES),'saved_scene_sha256':blend_sha,'native_geometry_sha256':geometry,
            'saved_evaluated_actor_geometry_sha256':reopened_actor_geometry,'saved_scene_replay_maximum_error':error,'native_replay_validation':validation,
            'build_seconds':time.perf_counter()-started,'source_image_inputs':0,'external_reference_images':0,'local_render_calls':0,
            'diagnostic_role':'PRIMARY_NATIVE_SCENE_CANDIDATE_REVERSE_ENVIRONMENT_ONLY','full_scene_animation_complete':False,'primary_character_present':True,'reverse_foreground_child_present':False,
            'actor_staging':actor_staging,'contact_accent_probes':contact_probes,'surface_art':surface_art,
            'actual_native_render_viewed':False,'continuous_motion_compared':False,'G1':False,'G2':False,'G3':False,'structural':structural,
            'known_open':json.loads((HERE/'integration_contract.json').read_text())['known_open']}
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);receipt=dict(common,frame=frame,primary_scene_elements_implemented=frame<=8375,
                                           visual_status='PRIMARY_NATIVE_SCENE_UNAPPROVED' if frame<=8375 else 'ACTORLESS_REVERSE_ENVIRONMENT_DIAGNOSTIC')
        if not args.build_only:
            path=args.out.resolve()/f'frame_{frame:06d}.png';scene.render.filepath=str(path);t=time.perf_counter();bpy.ops.render.render(write_still=True)
            receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(path),bytes=path.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if args.build_only:(HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')
    print('CLEANER_CORRIDOR_RECEIPT',json.dumps({'source_sha256':sid,'build_seconds':common['build_seconds'],'saved_scene_replay_maximum_error':error,'frames':len(FRAMES),'G1':False,'G2':False,'G3':False}),flush=True)


if __name__=='__main__':main()
