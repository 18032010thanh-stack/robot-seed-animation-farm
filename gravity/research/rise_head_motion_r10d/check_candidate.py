"""Build/reload the isolated shared head candidate in Blender, never render."""
import argparse,ast,hashlib,importlib.util,json,math,sys,time,tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.path[:0]=[str(HERE),str(GRAVITY),str(GRAVITY/'legacy_contours')]
import bpy
from mathutils import Vector
import native_canvas
sys.modules['ink']=native_canvas
import volumetric


def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    spec.loader.exec_module(module)
    return module


baseline_volume=load_module('volumetric._r10c_head_baseline',HERE/'baseline_volumetric_character.py')
# The actor hashes its true sibling surface sources at build time. Stage the
# exact unchanged dependencies beside the candidate so its provenance remains
# truthful; never redirect __file__ to the unmodified production actor.
STAGED_SURFACE_DIRECTORY=Path(tempfile.mkdtemp(prefix='gravity_v1_head_surface_'))
(STAGED_SURFACE_DIRECTORY/'character.py').write_bytes((HERE/'volumetric_character.py').read_bytes())
for name in ('hand_cage.py','torso_neck.py','neckline_anchor.py','pants_cage.py'):
    (STAGED_SURFACE_DIRECTORY/name).write_bytes((GRAVITY/'volumetric'/name).read_bytes())
volume=load_module('volumetric.character',STAGED_SURFACE_DIRECTORY/'character.py')
volumetric.character=volume
baseline_art=load_module('_r10c_head_art_baseline',HERE/'baseline_character_native.py')
art=load_module('character_native',HERE/'character_native.py')
from rise_head_track import early_head_phase
from volumetric.materials import make_materials
from volumetric.camera import make_camera,set_camera,projected_pixel
from volumetric import illustration


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def serial(value):
    if isinstance(value,dict):return {k:serial(v) for k,v in value.items()}
    if isinstance(value,(Vector,tuple,list)):return [serial(v) for v in value]
    return value


def runtime_hashes():
    expected=json.loads((HERE/'baseline_receipt.json').read_text())['source_sha256']
    actual={name:sha(GRAVITY/name) for name in expected}
    assert actual==expected,'Runtime moved after isolated baseline snapshot'
    return actual


def function_map(path):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text()).body
            if isinstance(n,ast.FunctionDef)}


def protected_sources():
    a=function_map(HERE/'baseline_character_native.py');b=function_map(HERE/'character_native.py')
    changed=[k for k in a if a[k]!=b[k]]
    assert changed==['wide_layout','draw_character'],changed
    a=function_map(HERE/'baseline_volumetric_character.py');b=function_map(HERE/'volumetric_character.py')
    changed_volume=[k for k in a if a[k]!=b[k]]
    assert changed_volume==['_rise_targets'],changed_volume
    assert a['set_pose']==b['set_pose'] and a['_skeleton']==b['_skeleton']
    return {'art_changed_functions':changed,'volume_changed_functions':changed_volume,
            'head_local_arc_and_expression_source_sha256':sha(GRAVITY/'head_native.py'),
            'camera_source_sha256':sha(GRAVITY/'volumetric/camera.py'),
            'all_other_function_ASTs_identical':True}


def control_checks():
    result=[]
    for frame in range(8058,8118):
        old_camera,old_controls=baseline_art.wide_layout(frame)
        new_camera,new_controls=art.wide_layout(frame)
        assert old_camera==new_camera
        for name in old_controls:
            if name!='Skull':assert old_controls[name]==new_controls[name]
        assert old_controls['Skull'][2]==new_controls['Skull'][2]
        delta=new_controls['HeadMotionDelta']
        restored=tuple(new_controls['Skull'][i]-delta[i] for i in (0,1))
        assert max(abs(restored[i]-old_controls['Skull'][i]) for i in (0,1))<1.e-12
        old_target=baseline_volume._rise_targets(frame);new_target=volume._rise_targets(frame)
        for name in old_target:
            if name!='head':assert serial(old_target[name])==serial(new_target[name]),(frame,name)
        old_bones,_,_=baseline_volume._skeleton(old_target)
        new_bones,_,_=volume._skeleton(new_target)
        for name in old_bones:
            if name not in ('head','neck'):assert serial(old_bones[name])==serial(new_bones[name]),(frame,name)
        protected=(frame==8058 or frame>=8074)
        if protected:
            assert serial(old_target)==serial(new_target)
            assert old_controls['Skull']==new_controls['Skull'] and delta==(0.,0.)
        result.append({'frame':frame,'source_head_changed':not protected,
                       'head_delta_design_world':list(delta),'head_radius_unchanged':True,
                       'body_reference_restored':True,'camera_unchanged':True,
                       'nonhead_targets_and_nonhead_neck_bones_unchanged':True,
                       'protected_endpoint_or_later':protected})
    values=[early_head_phase(8058+i/4096.) for i in range(16*4096+1)]
    assert min(values)>=0 and max(values)<=1
    minimum_step=min(b-a for a,b in zip(values,values[1:]))
    assert minimum_step>=-1.e-12
    return result,minimum_step


def matrix_list(matrix):return [list(row) for row in matrix]


def replay(scene,rig,camera,frames):
    rows=[]
    for frame in frames:
        scene.frame_set(frame);bpy.context.view_layer.update()
        target=volume._rise_targets(frame);bones,_,_=volume._skeleton(target)
        errors={name:(rig.matrix_world@rig.pose.bones[name].head-a).length
                for name,(a,b,parent) in bones.items()}
        maximum=max(errors.values());assert maximum<1.e-5,(frame,maximum)
        root_error=max(abs(rig.matrix_world[r][c]-float(r==c)) for r in range(4) for c in range(4))
        assert root_error<1.e-7
        actual_head=rig.matrix_world@rig.pose.bones['head'].head
        projected=projected_pixel(scene,camera,actual_head)
        row={'frame':frame,'maximum_bone_head_error_m':maximum,'root_error':root_error,
             'head_world':list(actual_head),'head_projected_fullres':projected,
             'foot_L_world':list(rig.matrix_world@rig.pose.bones['foot.L'].head),
             'foot_R_world':list(rig.matrix_world@rig.pose.bones['foot.R'].head)}
        rows.append(row)
    return rows


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--blend',type=Path,required=True)
    ap.add_argument('--out',type=Path,default=HERE/'native_motion_receipt.json')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    before=runtime_hashes();protected=protected_sources();checks,minimum_step=control_checks()
    started=time.monotonic();bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.resolution_percentage=100;scene.render.fps=30
    scene.frame_start=8058;scene.frame_end=8117
    camera=make_camera(scene);actor=volume.build_actor(make_materials());rig=actor['rig']
    for frame in range(8058,8118):
        scene.frame_set(frame)
        # Source root/camera keys precede any pose/depsgraph reevaluation.
        rig.location=(0,0,0);rig.rotation_euler=(0,0,0);rig.scale=(1,1,1)
        for name in ('location','rotation_euler','scale'):rig.keyframe_insert(data_path=name,frame=frame)
        set_camera(camera,frame,'rise')
        for name in ('location','rotation_euler'):camera.keyframe_insert(data_path=name,frame=frame)
        for name in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(data_path=name,frame=frame)
        volume.set_pose(actor,frame,'rise',keyframe=True)
    for ob in (camera,camera.data,rig):
        if ob.animation_data and ob.animation_data.action:
            for curve in ob.animation_data.action.fcurves:
                for key in curve.keyframe_points:key.interpolation='LINEAR'
    poses_before=replay(scene,rig,camera,range(8058,8118))
    bridges={};bridge=art._connected_neck_bridge
    def record_bridge(shoulder,head):
        path=bridge(shoulder,head);end=path[-1][-2:]
        overlap=head[2]-math.dist(end,head[:2]);length=math.dist(shoulder,end)
        assert overlap>1. and 0<length<2*head[2]
        bridges[int(scene.frame_current)]={'shoulder':list(shoulder),'head':list(head),
            'endpoint':list(end),'overlap_design_pixels':overlap,'bridge_length_design_pixels':length}
        return path
    art._connected_neck_bridge=record_bridge
    art_frames=list(range(8058,8075))
    # Isolated import paths differ from the eventual root integration paths.
    # Record the code actually executed rather than the untouched runtime art.
    illustration.source_identity=lambda:{
        'character_native.py':sha(HERE/'character_native.py'),
        'volumetric/character.py':sha(HERE/'volumetric_character.py'),
        'rise_head_track.py':sha(HERE/'rise_head_track.py'),
        'head_native.py':sha(GRAVITY/'head_native.py'),
        'native_canvas.py':sha(GRAVITY/'native_canvas.py'),
        'volumetric/illustration.py':sha(GRAVITY/'volumetric/illustration.py')}
    hybrid=illustration.bake_illustration(scene,camera,actor,art_frames)
    illustration.verify_native_animation(hybrid,scene)
    geometry=[]
    for frame in art_frames:
        scene.frame_set(frame);bpy.context.view_layer.update();state=hybrid['states'][frame]
        finite=0;sampled=0;maximum_error=0.
        for obj in state['objects']:
            obj['gravity_source_art_lineage']='V1 R11 + R10C art + isolated R10D shared head motion'
            obj['gravity_visual_approval']='NOT_RENDERED_NOT_APPROVED'
            ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
            for vertex in mesh.vertices:
                if not all(math.isfinite(x) for x in vertex.co):raise AssertionError('Non-finite art vertex')
            finite+=len(mesh.vertices);ev.to_mesh_clear()
        receipt=state['receipt'];assert receipt['max_reprojection_error_design_pixels']<.01
        assert receipt['max_relative_art_area_error']<1.e-5
        assert receipt['minimum_inverse_skin_determinant']>=.08
        assert receipt['maximum_absolute_bind_coordinate_m']<8.
        geometry.append({'frame':frame,'art_objects':len(state['objects']),
            'finite_vertices':finite,'max_reprojection_error_design_pixels':receipt['max_reprojection_error_design_pixels'],
            'relative_art_area_error':receipt['max_relative_art_area_error'],
            'minimum_inverse_skin_determinant':receipt['minimum_inverse_skin_determinant'],
            'maximum_absolute_bind_coordinate_m':receipt['maximum_absolute_bind_coordinate_m'],
            'neck_bridge':bridges[frame]})
        print('HEAD_NATIVE_GEOMETRY',json.dumps({'frame':frame,'vertices':finite,'neck_overlap':bridges[frame]['overlap_design_pixels']}),flush=True)
    images=[im.name for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE')]
    assert not images
    rig_name=rig.name;camera_name=camera.name
    expected_visibility={frame:[obj.name for obj in state['objects']] for frame,state in hybrid['states'].items()}
    scene['gravity_head_motion_candidate']='ISOLATED_NOT_RENDERED_NOT_APPROVED'
    scene['gravity_head_phase_sha256']=sha(HERE/'rise_head_track.py')
    scene['gravity_art_scope']='EARLY17_STATES_ONLY; rig/camera poses8058..8117'
    scene.frame_set(8066);args.blend.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend),compress=True)
    blend_sha=sha(args.blend);blend_bytes=args.blend.stat().st_size
    bpy.ops.wm.open_mainfile(filepath=str(args.blend),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;rig=bpy.data.objects[rig_name];camera=bpy.data.objects[camera_name]
    # Saved native keys only: no setters, imported draw code or art rebuild.
    frames=list(range(8117,8057,-1));poses_after=replay(scene,rig,camera,frames)
    by_before={r['frame']:r for r in poses_before}
    for row in poses_after:
        scene.frame_set(row['frame']);bpy.context.view_layer.update()
        before_row=by_before[row['frame']]
        for name in ('head_world','foot_L_world','foot_R_world','head_projected_fullres'):
            assert max(abs(a-b) for a,b in zip(row[name],before_row[name]))<1.e-6,(row['frame'],name)
        if row['frame'] in expected_visibility:
            expected=set(expected_visibility[row['frame']])
            actual={name for names in expected_visibility.values() for name in names if not bpy.data.objects[name].hide_render}
            assert actual==expected,(row['frame'],'art visibility')
    assert sha(args.blend)==blend_sha
    after=runtime_hashes();assert after==before
    report={'schema':'gravity.rise.r10d-shared-head-native-proof.v1',
        'status':'ISOLATED_NATIVE_POSE_ART_NECK_AND_RELOAD_PROOF_NOT_VISUAL_PASS',
        'blender_version':bpy.app.version_string,'runtime_hashes_before':before,'runtime_hashes_after':after,
        'runtime_unchanged':True,'protected_source':protected,'all60_control_checks':checks,
        'minimum_phase_step_over_65537_samples':minimum_step,'pose_frames':[8058,8117],
        'pose_frame_count':60,'art_frames':art_frames,'art_frame_count':len(art_frames),
        'native_art_animation_scope':'EARLY17_DIAGNOSTIC_ONLY_NOT_FULL60_ART',
        'saved_scene_name':args.blend.name,'saved_scene_sha256':blend_sha,'saved_scene_bytes':blend_bytes,
        'reload_method':'open saved.blend with use_scripts=False; replay60 frames in reverse; no pose setter or rebuild',
        'pose_before_save':poses_before,'pose_after_reload':poses_after,'geometry_checks':geometry,
        'reload_preserved_head_feet_camera_and_art_visibility':True,
        'head_radius_and_local_arc_unchanged':True,'body_warp_reference_restored':True,
        'reference_images':0,'render_calls':0,'elapsed_seconds':time.monotonic()-started,
        'candidate_sha256':{p.name:sha(p) for p in (HERE/'rise_head_track.py',HERE/'character_native.py',HERE/'volumetric_character.py',Path(__file__))},
        'actual_surface_code_sha256':actor['surface_receipts']['code_sha256'],
        'actual_hybrid_source_identity':hybrid['receipt']['source_identity'],
        'G1':False,'G2':False,'G3':False,'production_expansion_allowed':False,
        'limits':['This scene contains baselineR10C art plus the isolated head candidate, not the separate R10D garment or floor candidates.',
          'Numerical proof does not certify visual source likeness, contact shadows, neckline appearance or final motion.',
          'Only early17 art states were rebuilt; unchanged later controls and all60 native rig/camera keys were checked.',
          'Root must run combined proof and actual GitHub canary after integration; the older R10D garment receipt preserving head is not a combined-head approval.']}
    args.out.write_text(json.dumps(report,indent=2)+'\n')
    print('HEAD_NATIVE_COMPLETE',json.dumps({'seconds':report['elapsed_seconds'],'frames':60,'art_states':17,'blend_sha256':blend_sha,'render_calls':0}),flush=True)


if __name__=='__main__':main()
