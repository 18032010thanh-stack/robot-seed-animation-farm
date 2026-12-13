"""Bounded native steam/rim candidate for Gravity source F7954--7994.

Four thin 3D curve wisps and a bowl-local analytic haze volume are rendered in a native foreground layer; the
bowl-surface rim remains depth-tested in the base scene. This reconstructs
the source's graphic wisps across the face, not physical steam or the
original authoring software. No image input, actor mask or local render.

The native curve/transparent-emission construction follows retained V1
props._ink_curve and native_canvas's analytic glow approach. Geometry is
anchored to the actual bowl root; vertical steam is compensated into its
local frame so tilting the vessel does not tilt gravity/up.
"""
from __future__ import annotations
import math
import bpy
from mathutils import Euler,Vector

VERSION='gravity_cup_native_fx_spill_full_parent_candidate_r10c'
FRAME_START,FRAME_END=7954,7994
CONFIG={
    'steam_color':'f7ecd8','steam_opacity':.23,'steam_radius':.0020,
    'rim_color':'fff1cd','rim_opacity':.78,'rim_radius':.0028,
    'rim_inset':.004,'rim_lift':.0015,
    'haze_enabled':True,'haze_color':'e4bb83','haze_strength':.35,
    'haze_radii':(.40,.36,.47),
    'source_onset':'7954 absent;7958 emerging;between-key onset uncertain',
    'status':'R10_NATIVE_STEAM_AND_BOWL_LOCAL_SOFT_HAZE_UNREVIEWED',
}
# Local mouth offsets, approximate peak length, period, phase. These are
# compact stream identities, not independently traced screen coordinates.
STREAMS=(
    (-.085,-.015,.230,17.,.05),
    (-.028, .012,.285,19.,.38),
    ( .026,-.020,.210,16.,.67),
    ( .078, .018,.250,21.,.86),
)


def _linear(color):
    values=[int(color[i:i+2],16)/255. for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values)+(1.,)


def _smooth(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)


def _onset(frame):
    return .80*_smooth(7954.,7958.,frame)+.20*_smooth(7958.,7962.,frame)


def _key(socket,path,frame,interpolation='LINEAR'):
    socket.keyframe_insert(data_path=path,frame=frame)
    animation=socket.id_data.animation_data
    if not animation or not animation.action:return
    prefix=socket.path_from_id(path)
    for curve in animation.action.fcurves:
        if curve.data_path==prefix:
            for point in curve.keyframe_points:
                if abs(point.co.x-frame)<1e-5:point.interpolation=interpolation


def _camera_only(obj):
    for name in ('visible_diffuse','visible_glossy','visible_transmission',
                 'visible_shadow','visible_volume_scatter'):
        if hasattr(obj,name):setattr(obj,name,False)
    obj['gravity_no_outline']=True
    obj['gravity_fx_version']=VERSION
    obj['gravity_reference_images']=0


def _surface_material(name,color):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links;nodes.clear()
    output=nodes.new('ShaderNodeOutputMaterial')
    transparent=nodes.new('ShaderNodeBsdfTransparent')
    emission=nodes.new('ShaderNodeEmission');emission.inputs['Color'].default_value=_linear(color)
    emission.inputs['Strength'].default_value=1.
    gain=nodes.new('ShaderNodeValue');gain.name='Source-shot FX opacity';gain.outputs[0].default_value=0.
    path=nodes.new('ShaderNodeLightPath')
    multiply=nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY'
    links.new(gain.outputs[0],multiply.inputs[0]);links.new(path.outputs['Is Camera Ray'],multiply.inputs[1])
    mix=nodes.new('ShaderNodeMixShader')
    links.new(multiply.outputs[0],mix.inputs[0]);links.new(transparent.outputs[0],mix.inputs[1])
    links.new(emission.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],output.inputs['Surface'])
    mat['gravity_fx_version']=VERSION;mat['gravity_reference_images']=0
    mat['gravity_ray_role']='camera_only_transparent_native_line'
    return mat,gain


def _curve(collection,name,points,radius,material,parent,cyclic=False):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=1
    data.bevel_depth=radius;data.bevel_resolution=1;data.use_fill_caps=not cyclic
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    for target,point in zip(spline.points,points):target.co=(*point,1.)
    spline.use_cyclic_u=cyclic;data.materials.append(material)
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);obj.parent=parent
    _camera_only(obj)
    return obj


def _mouth_rim(bowl,config):
    root,body=bowl['root'],bowl['body']
    relative=root.matrix_world.inverted() @ body.matrix_world
    vertices=[relative @ vertex.co for vertex in body.data.vertices]
    top=max(v.z for v in vertices)
    ring=[v for v in vertices if abs(v.z-top)<1e-5]
    if len(ring)<8:raise ValueError('Actual bowl needs an identifiable top mouth ring')
    center=Vector((sum(v.x for v in ring)/len(ring),sum(v.y for v in ring)/len(ring),top))
    ring.sort(key=lambda v:math.atan2(v.y-center.y,v.x-center.x))
    points=[]
    for p in ring:
        inward=Vector((center.x-p.x,center.y-p.y,0.)).normalized()
        q=p+inward*config['rim_inset'];q.z+=config['rim_lift']
        points.append(tuple(q))
    return points,tuple(center)


def _optional_haze(collection,parent,config):
    """One soft, camera-only emission volume anchored to the real bowl.

    No scattering/absorption or physical heat simulation is claimed. Its
    radial field vanishes at the closed boundary. Actual CPU cost/appearance
    must be measured by the GitHub risk gate before production acceptance.
    """
    # A closed UV sphere defines a compact volume, never a full-screen fog.
    segments,rings=20,12
    vertices=[(0.,0.,1.)]
    for j in range(1,rings):
        phi=math.pi*j/rings
        for i in range(segments):
            angle=math.tau*i/segments
            vertices.append((math.sin(phi)*math.cos(angle),math.sin(phi)*math.sin(angle),math.cos(phi)))
    bottom=len(vertices);vertices.append((0.,0.,-1.));faces=[]
    for i in range(segments):faces.append((0,1+i,1+(i+1)%segments))
    for j in range(rings-2):
        a=1+j*segments;b=a+segments
        for i in range(segments):
            n=(i+1)%segments;faces.append((a+i,b+i,b+n,a+n))
    last=1+(rings-2)*segments
    for i in range(segments):faces.append((last+i,bottom,last+(i+1)%segments))
    mesh=bpy.data.meshes.new('CupLocalHazeClosedBoundary');mesh.from_pydata(vertices,[],faces);mesh.update()
    counter=bpy.data.objects.new('CupHazeParentScaleCompensation',None)
    collection.objects.link(counter);counter.parent=parent
    counter['gravity_fx_role']='native_haze_parent_scale_compensation'
    obj=bpy.data.objects.new('CupLocalHaze_NativeVolumeCandidate',mesh);collection.objects.link(obj);obj.parent=counter
    obj.scale=config['haze_radii'];_camera_only(obj)
    mat=bpy.data.materials.new('CupOptionalAnalyticHaze');mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links;nodes.clear()
    xyz=nodes.new('ShaderNodeTexCoord')
    offset=nodes.new('ShaderNodeVectorMath');offset.operation='SUBTRACT';offset.inputs[1].default_value=(.5,.5,.5)
    links.new(xyz.outputs['Generated'],offset.inputs[0])
    scale=nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=2.
    links.new(offset.outputs['Vector'],scale.inputs[0])
    radius2=nodes.new('ShaderNodeVectorMath');radius2.operation='DOT_PRODUCT'
    links.new(scale.outputs['Vector'],radius2.inputs[0]);links.new(scale.outputs['Vector'],radius2.inputs[1])
    falloff=nodes.new('ShaderNodeMath');falloff.operation='SUBTRACT';falloff.inputs[0].default_value=1.;falloff.use_clamp=True
    links.new(radius2.outputs['Value'],falloff.inputs[1])
    soften=nodes.new('ShaderNodeMath');soften.operation='POWER';soften.inputs[1].default_value=3.
    links.new(falloff.outputs[0],soften.inputs[0])
    gain=nodes.new('ShaderNodeValue');gain.name='Source-shot haze gain';gain.outputs[0].default_value=0.
    strength=nodes.new('ShaderNodeMath');strength.operation='MULTIPLY'
    links.new(soften.outputs[0],strength.inputs[0]);links.new(gain.outputs[0],strength.inputs[1])
    path=nodes.new('ShaderNodeLightPath');camera=nodes.new('ShaderNodeMath');camera.operation='MULTIPLY'
    links.new(strength.outputs[0],camera.inputs[0]);links.new(path.outputs['Is Camera Ray'],camera.inputs[1])
    emission=nodes.new('ShaderNodeEmission');emission.inputs['Color'].default_value=_linear(config['haze_color'])
    links.new(camera.outputs[0],emission.inputs['Strength'])
    output=nodes.new('ShaderNodeOutputMaterial');links.new(emission.outputs[0],output.inputs['Volume'])
    mesh.materials.append(mat);mat['gravity_reference_images']=0;mat['gravity_fx_version']=VERSION
    mat['gravity_haze_status']='PROP_LOCAL_ANALYTIC_VOLUME_REQUIRES_GITHUB_QA'
    if hasattr(mat.cycles,'volume_step_rate'):mat.cycles.volume_step_rate=2.
    return obj,gain


def build_cup_fx(scene,bowl,config=None):
    """Create native FX attached to the actual bowl returned by build_bowl.

    Does not alter the bowl, shader foundation, camera, scene compositor or
    render settings. All new geometry is parented through one FX root to the
    real bowl. Call configure_overlay only after all base objects exist.
    R10 adds a bounded native haze volume after R09 exposed the missing spill.
    """
    c=dict(CONFIG);c.update(config or {})
    if 'root' not in bowl or 'body' not in bowl or 'steam_origin' not in bowl.get('landmarks_local',{}):
        raise ValueError('Cup FX requires the real bowl root/body/steam_origin contract')
    collection=bpy.data.collections.new('GravityCupNativeFXCandidate');scene.collection.children.link(collection)
    root=bpy.data.objects.new('GravityCupNativeFXRoot',None);collection.objects.link(root);root.parent=bowl['root']
    root['gravity_fx_version']=VERSION;root['gravity_source_scope']=(FRAME_START,FRAME_END)
    root['gravity_visual_status']='UNRENDERED_CANDIDATE_NOT_APPROVED'
    origin=Vector(bowl['landmarks_local']['steam_origin'])
    streams=[];objects=[];controls=[]
    for i,identity in enumerate(STREAMS):
        mat,gain=_surface_material('CupSteam_%02d_Material'%i,c['steam_color'])
        obj=_curve(collection,'CupSteam_%02d'%i,[tuple(origin+Vector((identity[0],identity[1],j*.03))) for j in range(9)],
                   c['steam_radius']*(.87+(.13 if i%2 else 0.)),mat,root)
        obj['gravity_fx_role']='thin_tapered_native_3D_steam_streak'
        streams.append({'object':obj,'identity':identity,'gain':gain});objects.append(obj);controls.append(gain)
    rim_points,rim_center=_mouth_rim(bowl,c)
    mat,gain=_surface_material('CupWarmRim_Material',c['rim_color'])
    rim=_curve(collection,'CupWarmSurfaceRim',rim_points,c['rim_radius'],mat,root,True)
    rim['gravity_fx_role']='surface_bound_actual_bowl_mouth_highlight'
    objects.append(rim);controls.append(gain)
    haze=None
    if c['haze_enabled']:
        haze=_optional_haze(collection,root,c);objects.append(haze[0]);controls.append(haze[1])
    return {'version':VERSION,'root':root,'bowl_root':bowl['root'],'objects':objects,
            'collection':collection,
            'streams':streams,'rim':rim,'rim_gain':gain,'haze':haze,'controls':controls,
            'steam_origin':origin,'rim_center':rim_center,'config':c,'keyed_frames':set(),
            'stats':{'status':'UNRENDERED_CANDIDATE_NOT_APPROVED','source_scope':[FRAME_START,FRAME_END],
                'baked_fx_scope':None,'stream_count':4,'native_curve_count':5,
                'optional_haze_enabled':bool(haze),'reference_image_inputs':0,
                'attachment':'real_bowl_root_parent; steam rises in world_Z',
                'animation_dependency':'bowl_parent_pose_must_be_baked_by_scene_driver',
                'source_onset':c['source_onset'],
                'limitations':['stream count/opacity/phase approximate; needs actual render and motion comparison',
                               'bowl/head volume overlap remains unapproved; foreground FX does not certify clearance',
                               'no image texture, actor mask or smoke simulation']}}


def configure_overlay(scene,fx):
    """Render the native steam curves and local haze over the base image.

    The secondary scene shares the actual animated camera, steam objects
    and their empty transform ancestors. It never links the room, actor,
    bowl mesh or rim. The base scene excludes only the steam collection.
    Separate film settings keep the base world/background unchanged while
    the steam render has transparent film. Base compositor nodes and any
    Freestyle contribution are retained upstream of one Alpha Over node.

    Call after scene construction and before saving/rendering. The render
    pipeline evaluates linked Render Layers scenes at the current frame;
    no handlers, image loading, raster cache or manual camera copy is used.
    This foreground convention deliberately bypasses actor occlusion for
    the graphic wisps. It does not resolve or approve bowl/head overlap.
    """
    if fx.get('overlay'):
        return fx['overlay']['stats']
    if scene.camera is None:
        raise ValueError('Configure native steam after the base camera exists')
    if scene.use_nodes and len([n for n in scene.node_tree.nodes if n.bl_idname=='CompositorNodeComposite'])>1:
        raise ValueError('Explicitly select one base Composite output before adding steam')
    steam=[stream['object'] for stream in fx['streams']]
    if len(steam)!=4 or any(obj.type!='CURVE' for obj in steam):
        raise ValueError('Foreground steam requires exactly four native curves')
    # All haze is native geometry at the bowl, never an image mask. Like the
    # source's illustrated steam, its transparent layer is composited in front.
    renderables=steam+([fx['haze'][0]] if fx.get('haze') else [])
    # Validate transform dependencies before changing scene membership.
    controls={scene.camera}
    for obj in renderables+[scene.camera]:
        parent=obj.parent
        while parent is not None:
            if parent.type not in {'EMPTY','ARMATURE','CAMERA'}:
                raise ValueError('Steam transform ancestor would render geometry: '+parent.name)
            controls.add(parent);parent=parent.parent
    original_camera=scene.camera
    original_film=scene.render.film_transparent
    original_freestyle=scene.render.use_freestyle
    original_layer_freestyle={layer.name:layer.use_freestyle for layer in scene.view_layers}
    base_objects={obj.as_pointer() for obj in scene.objects}- {obj.as_pointer() for obj in renderables}
    foreground=bpy.data.collections.new('GravityCupForegroundSteam')
    scene.collection.children.link(foreground)
    for obj in renderables:
        # Exclusive membership prevents duplicate rendering from a second
        # collection path when the base layer excludes this collection.
        for owner in tuple(obj.users_collection):owner.objects.unlink(obj)
        foreground.objects.link(obj)
        obj['gravity_fx_compositing_role']='native_foreground_graphic_wisp_not_depth_clearance_proof'
    def layer_collection(parent,collection):
        if parent.collection==collection:return parent
        for child in parent.children:
            found=layer_collection(child,collection)
            if found:return found
        return None
    for layer in scene.view_layers:
        target=layer_collection(layer.layer_collection,foreground)
        if target is None:raise RuntimeError('Steam collection is absent from base view layer')
        target.exclude=True
    overlay=bpy.data.scenes.new(scene.name+'_CupSteamForeground')
    overlay.collection.children.link(foreground)
    dependency=bpy.data.collections.new('GravityCupSteamTransformDependencies')
    overlay.collection.children.link(dependency)
    for obj in sorted(controls,key=lambda o:o.name):dependency.objects.link(obj)
    overlay.camera=original_camera
    overlay.world=scene.world
    overlay.frame_start,overlay.frame_end=scene.frame_start,scene.frame_end
    overlay.frame_set(scene.frame_current,subframe=scene.frame_subframe)
    for name in ('engine','resolution_x','resolution_y','resolution_percentage',
                 'pixel_aspect_x','pixel_aspect_y','fps','fps_base',
                 'use_border','use_crop_to_border','border_min_x','border_max_x',
                 'border_min_y','border_max_y','use_motion_blur','motion_blur_shutter',
                 'filter_size','threads_mode','threads'):
        if hasattr(scene.render,name):setattr(overlay.render,name,getattr(scene.render,name))
    overlay.render.film_transparent=True
    overlay.render.use_freestyle=False
    overlay.render.use_compositing=False
    overlay.render.use_sequencer=False
    overlay.render.image_settings.file_format='PNG'
    overlay.render.image_settings.color_mode='RGBA'
    if scene.render.engine=='CYCLES':
        for name in ('device','samples','use_adaptive_sampling','adaptive_threshold',
                     'adaptive_min_samples','max_bounces','diffuse_bounces',
                     'glossy_bounces','transmission_bounces','transparent_max_bounces',
                     'volume_bounces','seed','use_animated_seed','pixel_filter_type',
                     'filter_width','shading_system'):
            if hasattr(scene.cycles,name):setattr(overlay.cycles,name,getattr(scene.cycles,name))
        # Denoising thin transparent lines can erase their small footprint.
        overlay.cycles.use_denoising=False
    for name in ('view_transform','look','exposure','gamma'):
        if hasattr(scene.view_settings,name):
            setattr(overlay.view_settings,name,getattr(scene.view_settings,name))
    overlay.display_settings.display_device=scene.display_settings.display_device
    overlay_layer=overlay.view_layers[0]
    overlay_layer.name='CupSteamForeground'
    overlay_layer.use_freestyle=False
    overlay_layer.use_pass_combined=True
    overlay['gravity_fx_role']='native_steam_curves_and_bowl_local_haze_no_actor_or_room'
    overlay['gravity_reference_images']=0
    # Enable, but never clear, the base compositor. Existing grading,
    # Freestyle mixing and other authored base work remain upstream.
    scene.use_nodes=True
    nodes,links=scene.node_tree.nodes,scene.node_tree.links
    composite=next((n for n in nodes if n.bl_idname=='CompositorNodeComposite'),None)
    if composite is None:
        composite=nodes.new('CompositorNodeComposite')
    prior=list(composite.inputs['Image'].links)
    if prior:
        base_image=prior[0].from_socket
    else:
        base_node=nodes.new('CompositorNodeRLayers');base_node.name='Cup unchanged base render'
        base_node.scene=scene;base_node.layer=scene.view_layers[0].name
        base_image=base_node.outputs['Image']
    rendered=nodes.new('CompositorNodeRLayers');rendered.name='Cup native steam render'
    rendered.scene=overlay;rendered.layer=overlay_layer.name
    over=nodes.new('CompositorNodeAlphaOver');over.name='Cup graphic steam over preserved base'
    over.inputs[0].default_value=1.
    # Blender Render Layers images are already premultiplied; do not
    # multiply their edge opacity twice.
    over.use_premultiply=False;over.premul=0.
    links.new(base_image,over.inputs[1]);links.new(rendered.outputs['Image'],over.inputs[2])
    links.new(over.outputs['Image'],composite.inputs['Image'])
    scene.render.use_compositing=True
    assert scene.camera==original_camera and scene.render.film_transparent==original_film
    assert scene.render.use_freestyle==original_freestyle
    assert all(layer.use_freestyle==original_layer_freestyle[layer.name] for layer in scene.view_layers)
    assert base_objects.issubset({obj.as_pointer() for obj in scene.objects})
    assert set(overlay.objects)==set(renderables)|controls
    assert fx['rim'] not in overlay.objects.values()
    stats={'version':VERSION,'status':'NATIVE_FOREGROUND_CANDIDATE_NOT_RENDER_APPROVAL',
           'base_scene':scene.name,'overlay_scene':overlay.name,
           'overlay_view_layer':overlay_layer.name,'steam_objects':[obj.name for obj in steam],
           'base_exclusion':'steam_collection_only','rim_in_base':True,
           'overlay_renderable_curves':4,'overlay_room_actor_bowl_meshes':0,
           'base_camera_shared':True,'base_film_transparent_preserved':original_film,
           'overlay_film_transparent':True,'base_freestyle_preserved':original_freestyle,
           'overlay_freestyle':False,'premultiplied_alpha':True,
           'reference_image_inputs':0,'haze_enabled':bool(fx.get('haze')),
           'overlap_status':'BOWL_HEAD_VOLUME_OVERLAP_UNAPPROVED_FOREGROUND_FX_IS_NOT_CLEARANCE_PROOF'}
    fx['overlay']={'scene':overlay,'collection':foreground,'controls':controls,
                   'render_node':rendered,'alpha_over':over,'stats':stats}
    fx['stats']['foreground_overlay']=stats
    return stats


def set_frame(fx,stage,frame,keyframe=False):
    if isinstance(frame,bool) or frame!=int(frame) or not FRAME_START<=frame<=FRAME_END:
        raise ValueError('Cup FX source scope is7954--7994 only')
    frame=int(frame);c=fx['config'];onset=_onset(frame)
    bpy.context.view_layer.update()
    parent_matrix=fx['root'].matrix_world.copy()
    basis=parent_matrix.to_3x3()
    if abs(basis.determinant())<1e-9:
        raise ValueError('Cup FX needs an invertible native parent transform')
    # The complete actual parent transform owns the steam rise. A rotation
    # inverse alone cannot compensate a shallow elliptical vessel scale.
    up=basis.inverted() @ Vector((0,0,1))
    rotation=parent_matrix.to_quaternion()
    scale=parent_matrix.to_scale()
    for stream in fx['streams']:
        x,y,height,period,offset=stream['identity']
        phase=((frame-FRAME_START)/period+offset)%1.
        # Fade to zero at the phase wrap; a surviving line must not jump
        # downward when its short rising cycle restarts.
        opacity=c['steam_opacity']*onset*math.sin(math.pi*phase)**2
        # Very small side wander avoids a mechanical straight rod while
        # retaining the source's nearly vertical line language.
        for index,point in enumerate(stream['object'].data.splines[0].points):
            t=index/8.
            rise=.018+.055*phase+height*t
            wander=.0028*math.sin(math.tau*(t*.65+phase))*math.sin(math.pi*t)
            p=fx['steam_origin']+Vector((x+wander,y,0.))+up*rise
            point.co=(*p,1.);point.radius=.08+.92*math.sin(math.pi*t)**.55
            if keyframe:_key(point,'co',frame);_key(point,'radius',frame)
        stream['gain'].outputs[0].default_value=opacity
        if keyframe:_key(stream['gain'].outputs[0],'default_value',frame)
    fx['rim_gain'].outputs[0].default_value=c['rim_opacity']*onset
    if keyframe:_key(fx['rim_gain'].outputs[0],'default_value',frame)
    if fx['haze']:
        obj,gain=fx['haze']
        counter=obj.parent
        # Current FX root is identity beneath the native bowl's R*S. This
        # separate scale compensator gives R*S*S^-1*R^-1*D = D, preserving
        # the world-upright haze ellipsoid without a sheared object matrix.
        columns=[basis.col[i].normalized() for i in range(3)]
        if any(abs(columns[i].dot(columns[j]))>1e-5 for i in range(3) for j in range(i+1,3)):
            raise ValueError('Haze parent contains unsupported affine shear')
        counter.location=fx['steam_origin']
        counter.scale=tuple(1./q for q in scale)
        obj.location=rotation.inverted() @ Vector((0.,0.,.10))
        obj.rotation_mode='QUATERNION';obj.rotation_quaternion=rotation.inverted()
        h=stage['required_hatch'];delta=Vector(stage['bowl_position'])-Vector(h['center'])
        transfer=_smooth(.40,.62,delta.dot(Vector(h['normal'])))
        gain.outputs[0].default_value=c['haze_strength']*onset*(.45+.55*transfer)
        if keyframe:
            _key(gain.outputs[0],'default_value',frame)
            for path in ('location','rotation_quaternion'):_key(obj,path,frame)
            for path in ('location','scale'):_key(counter,path,frame)
    if keyframe:fx['keyed_frames'].add(frame)
    return {'frame':frame,'onset':onset,'steam_opacities':[s['gain'].outputs[0].default_value for s in fx['streams']],
            'rim_opacity':fx['rim_gain'].outputs[0].default_value,
            'haze_enabled':bool(fx['haze']),'status':'NATIVE_FX_CANDIDATE_NOT_RENDER_APPROVAL'}


def bake_cup_fx(fx,state_fn,start=FRAME_START,end=FRAME_END):
    """Bake the complete41-frame FX scope; never silently bake a risk-key slice.

    This does not key or mutate the external bowl root. Its41-frame pose
    action remains the responsibility of the scene driver.
    """
    if (start,end)!=(FRAME_START,FRAME_END):
        raise ValueError('Bake the complete41-frame cup FX scope; partial visibility banks are not accepted')
    for frame in range(start,end+1):set_frame(fx,state_fn(frame),frame,keyframe=True)
    for obj in list(fx['objects']):
        for frame,hidden in ((start-1,True),(start,False),(end,False),(end+1,True)):
            obj.hide_render=hidden
            _key(obj,'hide_render',frame,'CONSTANT')
    fx['stats']['baked_fx_scope']=[start,end]
    fx['stats']['baked_fx_frames']=len(fx['keyed_frames'])
    return fx['stats']
