"""Actual empty chamber8437–8521; local build proof, GitHub-only rendering."""
import argparse,hashlib,importlib.util,json,math,os,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.dont_write_bytecode=True;sys.path[:0]=[str(HERE),str(ROOT),str(ROOT/'legacy_contours')]
import bpy
from mathutils import Vector
import native_canvas
sys.modules['ink']=native_canvas
from controls import *
import scene as stage
from volumetric.camera import projected_pixel,basis

spec=importlib.util.spec_from_file_location('empty_shared_cleaner_head',ROOT/'research/cleaner_character_v1/head.py')
head_api=importlib.util.module_from_spec(spec);spec.loader.exec_module(head_api)


def source_paths():
    paths=list((ROOT/'volumetric').glob('*.py'))+list((ROOT/'legacy_contours').glob('*.py'))
    paths += [ROOT/n for n in ('native_canvas.py','room_native.py','render_config.json')]
    paths += [ROOT/'research/cleaner_character_v1/head.py']
    paths += [HERE/n for n in ('entry.py','scene.py','controls.py')]
    return sorted(set(paths))


def source_closure():return {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths()}


def source_id():
    h=hashlib.sha256()
    for p in source_paths():h.update(p.relative_to(ROOT).as_posix().encode());h.update(b'\0');h.update(p.read_bytes())
    return h.hexdigest()


def configure():
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    cfg=json.loads((ROOT/'render_config.json').read_text())
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=cfg['samples']
    scene.cycles.use_denoising=False;scene.cycles.seed=cfg['seed'];scene.cycles.use_animated_seed=False
    scene.cycles.max_bounces=5;scene.cycles.glossy_bounces=3;scene.cycles.diffuse_bounces=2;scene.cycles.transparent_max_bounces=128
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1;scene.frame_start=START;scene.frame_end=END
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    world=bpy.data.worlds.new('Empty native chamber world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.025,.03,.045,1);world.node_tree.nodes['Background'].inputs[1].default_value=.25;scene.world=world
    data=bpy.data.cameras.new('EmptySourceCamera');camera=bpy.data.objects.new('EmptySourceCamera',data);scene.collection.objects.link(camera);scene.camera=camera
    data.type='PERSP';data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.lens=22.5;data.clip_start=.015;data.clip_end=120
    camera.location=DESIGN_POSITION;camera.rotation_mode='XYZ';camera.rotation_euler=Vector(FORWARD).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update();return scene,camera


def set_camera(camera,window,frame,keyframe=False):
    s=state(frame);camera.location=s['camera_position'];right,up,forward=basis(camera)
    normalized=[]
    for point in window['outer_world']:
        delta=point-camera.location;depth=delta.dot(forward);normalized.append((delta.dot(right)/depth,delta.dot(up)/depth))
    focal=s['window_width']/(max(x for x,y in normalized)-min(x for x,y in normalized))
    camera.data.lens=focal*36./960.
    cx=480+focal*sum(x for x,y in normalized)/4;cy=270-focal*sum(y for x,y in normalized)/4
    camera.data.shift_x=(cx-s['window_center'][0])/960.
    camera.data.shift_y=(s['window_center'][1]-cy)/960.
    if keyframe:
        camera.keyframe_insert('location',frame=frame)
        for name in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(name,frame=frame)
    return dict(position=list(camera.location),lens=camera.data.lens,shift=[camera.data.shift_x,camera.data.shift_y],
                guide_center=list(s['window_center']),guide_width=s['window_width'],
                status='inferred metric dolly plus observed window center/width; not original camera recovery')


def build():
    start=time.perf_counter();scene,camera=configure()
    room=stage.build_retained_walls(scene,camera);print('EMPTY_RETAINED_WALLS '+str(len(room['objects'])),flush=True)
    window=stage.build_window(scene,camera,room,head_api)
    props=stage.build_room_props(scene,camera,room);floor=stage.build_floor(scene,camera)
    dark=stage.build_dark_prints(scene,camera,floor)
    set_camera(camera,window,END);bpy.context.view_layer.update()
    late=stage.build_late_prints(scene,camera,floor)
    expected={}
    for f in range(START,END+1):
        scene.frame_set(f);cam=set_camera(camera,window,f,True);event=stage.set_events(scene,window,dark,late,f,True);bpy.context.view_layer.update()
        expected[f]={'camera':cam,'camera_matrix':[list(r) for r in camera.matrix_world],
                     'cleaner_location':list(window['cleaner']['root'].location),'events':event,
                     'outline_alpha':late['outline_alpha'].default_value,'grain_alpha':late['grain_alpha'].default_value}
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'
    scene['gravity_candidate_version']=VERSION;scene['gravity_source_range']=[START,END]
    scene['pipeline']='V1_static_native_chamber_real_glossy_depression_source_events_shared_elderly_cleaner'
    scene['reference_pixels']=0;scene['candidate_status']='SOURCE_READY_AWAITING_ACTUAL_GITHUB_CANARIES'
    scene.frame_set(START);bpy.context.view_layer.update()
    return dict(scene=scene,camera=camera,room=room,window=window,props=props,floor=floor,dark=dark,late=late,
                expected=expected,build_seconds=time.perf_counter()-start)


def _trace(camera,x,y,scene,maximum=8):
    right,up,forward=basis(camera);f=960*camera.data.lens/camera.data.sensor_width
    direction=(forward+right*((x-480+960*camera.data.shift_x)/f)+up*((270-y+960*camera.data.shift_y)/f)).normalized()
    origin=camera.location.copy();rows=[];deps=bpy.context.evaluated_depsgraph_get()
    for _ in range(maximum):
        hit,point,normal,index,obj,matrix=scene.ray_cast(deps,origin,direction,distance=100.)
        if not hit:break
        origin=point+direction*.0002
        if obj.hide_render or not obj.visible_camera:continue
        rows.append(obj.name)
        if 'backing' in obj.name:break
    return rows


def validate(bundle,frames,reopened=False):
    scene=bundle['scene'];camera=bundle['camera'];rows=[];max_matrix=max_lens=max_cleaner=0.
    if any(i.source in {'FILE','MOVIE','SEQUENCE'} for i in bpy.data.images):raise RuntimeError('External reference images are forbidden')
    root=bundle['window']['cleaner']['root']
    for f,expected in bundle['expected'].items():
        scene.frame_set(f);bpy.context.view_layer.update()
        error=max(abs(camera.matrix_world[r][c]-expected['camera_matrix'][r][c]) for r in range(4) for c in range(4));max_matrix=max(max_matrix,error)
        lens=abs(camera.data.lens-expected['camera']['lens']);max_lens=max(max_lens,lens)
        cleaner=max(abs(root.location[i]-expected['cleaner_location'][i]) for i in range(3));max_cleaner=max(max_cleaner,cleaner)
        if max(error,lens,cleaner)>1.e-5:raise RuntimeError('Saved native camera or cleaner replay changed')
        if f in frames:
            points=[projected_pixel(scene,camera,p) for p in bundle['window']['outer_world']]
            center=[sum(p[i]/2 for p in points)/4 for i in (0,1)];want=state(f)['window_center']
            center_error=math.dist(center,want);width=max(p[0]/2 for p in points)-min(p[0]/2 for p in points)
            if center_error>.005 or abs(width-state(f)['window_width'])>.005:raise RuntimeError('Analytic camera/window projection replay changed')
            names=_trace(camera,*center,scene)
            if any(bpy.data.objects[name].get('gravity_scene_surface')=='static native chamber wall' for name in names):
                raise RuntimeError('Retained wall still occludes the real window aperture')
            rows.append(dict(frame=f,window_center_design_px=center,window_center_replay_error=center_error,
                             window_width_design_px=width,window_ray_objects=names,
                             source_state=state(f),camera=expected['camera']))
    scene.frame_set(END);bpy.context.view_layer.update();visible_radii=[]
    for contour in bundle['late']['footprint_world_profiles']:
        for point in contour:
            x,y,z=projected_pixel(scene,camera,point)
            if z>0 and 0<=x<=1920 and 0<=y<=1080:
                visible_radii.append(math.hypot(point.x-BASIN_CENTER[0],point.y-BASIN_CENTER[1])/BASIN_RADIUS)
    if not visible_radii or max(visible_radii)>1.001:raise RuntimeError('A visible source footprint escapes the physical basin')
    return dict(runtime=bpy.app.version_string,saved_reopened=reopened,continuous_source_frames=85,
        camera_matrix_max_error=max_matrix,lens_max_error=max_lens,cleaner_location_max_error=max_cleaner,
        requested_frame_checks=rows,external_reference_images=0,render_calls=0,
        native_mesh_objects=sum(o.type=='MESH' for o in scene.objects),native_curve_objects=sum(o.type=='CURVE' for o in scene.objects),
        real_reflection_wall_objects=bundle['room']['reflection_contributors'],
        physical_window_depth_m=bundle['window']['depth_m'],native_chalk_granules=bundle['late']['granules'],
        max_footprint_basin_radius_fraction=bundle['late']['footprint_max_basin_radius_fraction'],
        visible_footprint_max_basin_radius_fraction=max(visible_radii),
        status='NATIVE_STRUCTURE_ONLY_NOT_VISUAL_APPROVAL')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--shot',choices=['chamber_empty'],default='chamber_empty');ap.add_argument('--art-profile',choices=['native_chamber_empty'],default='native_chamber_empty')
    ap.add_argument('--start',type=int,required=True);ap.add_argument('--end',type=int,required=True);ap.add_argument('--frames');ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--save-scene',action='store_true');ap.add_argument('--build-only',action='store_true');ap.add_argument('--verify-reopen',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);check(args.start);check(args.end)
    if args.end<args.start:raise ValueError('Invalid source range')
    frames=sorted(set(map(int,args.frames.split(',')))) if args.frames else list(range(args.start,args.end+1))
    if not frames or any(not args.start<=f<=args.end for f in frames):raise ValueError('Invalid exact source frame list')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('User requires all actual rendering on GitHub Actions')
    sid=source_id();args.out.mkdir(parents=True,exist_ok=True);durable=args.out if args.build_only else ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True)
    bundle=build();checked=validate(bundle,frames);scene=bundle['scene'];saved_hash=None
    path=durable/f'chamber_empty_{args.start}_{args.end}_animated.blend'
    if args.save_scene or args.verify_reopen:
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);saved_hash=hashlib.sha256(path.read_bytes()).hexdigest()
    if args.verify_reopen:
        camera_name=bundle['camera'].name;cleaner_name=bundle['window']['cleaner']['root'].name
        bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False);scene=bpy.context.scene;bundle['scene']=scene;bundle['camera']=bpy.data.objects[camera_name]
        bundle['window']['cleaner']['root']=bpy.data.objects[cleaner_name];checked=validate(bundle,frames,True)
    metrics=dict(version=VERSION,source_sha256=sid,source_closure=source_closure(),source_range=[START,END],risk_frames=list(RISK_FRAMES),
        source_reference_sha256=REFERENCE_SHA256,status='SOURCE_READY_AWAITING_ACTUAL_GITHUB_CANARIES',
        build_seconds=bundle['build_seconds'],native_validation=checked,saved_scene_sha256=saved_hash,
        continuous_camera_and_event_frames=85,reference_pixels=0,render_calls=0,
        reflection='actual Cycles glossy rays see the same static V1 walls, not a duplicate image or compositing card',
        visual_gates={'G1_graphics':False,'G2_motion':False,'G3_complete_video':False},
        limits=['New camera metric depth/dolly is inferred; source-window guides do not prove full-frame match.',
          'Warm material transition, floor/room contrast and real reflection require actual GitHub comparison.',
          'Foot impression shape, granular timing and lower-head sill occlusion require actual stills and full85-frame motion.',
          'First-shot R13floor and ReturnR13 anatomy are separate frozen candidates, not imported here.'])
    if args.build_only:(durable/'native_receipt.json').write_text(json.dumps(metrics,indent=2)+'\n')
    for f in frames:
        scene.frame_set(f);bpy.context.view_layer.update()
        row=dict(metrics,frame=f,source_seconds=f/30.,fps=30,size=[1920,1080],external_reference_images=0,
                 commit=os.environ.get('GITHUB_SHA','local-build-only'),events=state(f),camera=bundle['expected'][f]['camera'])
        if not args.build_only:
            scene.render.filepath=str(args.out.resolve()/f'frame_{f:06d}.png');started=time.perf_counter();bpy.ops.render.render(write_still=True)
            out=Path(scene.render.filepath)
            if not out.is_file():raise RuntimeError('Actual GitHub output missing')
            row.update(render_calls=1,render_seconds=time.perf_counter()-started,png_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),bytes=out.stat().st_size)
        (durable/f'F{f:06d}.json').write_text(json.dumps(row,indent=2)+'\n')
    print('EMPTY_NATIVE_RECEIPT '+json.dumps({k:v for k,v in metrics.items() if k!='source_closure'}),flush=True)


if __name__=='__main__':main()
