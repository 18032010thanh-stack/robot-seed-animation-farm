"""Build isolated native room and compare geometry/UVs to saved actual R10D.

No render call, source image, actor build, runtime edit or reference texture.
"""
import argparse,array,hashlib,json,math,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent;GRAVITY=HERE.parents[1]
sys.path[:0]=[str(HERE),str(GRAVITY),str(GRAVITY/'legacy_contours')]
import bpy
import native_canvas
sys.modules['ink']=native_canvas
import room_native
assert Path(room_native.__file__).resolve()==HERE/'room_native.py'
from volumetric.camera import make_camera,set_camera
from volumetric.environment import build_chamber


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def mesh_state(objects):
    rows=[]
    for obj in sorted(objects,key=lambda o:int(o['canvas_order'])):
        mesh=obj.data;digest=hashlib.sha256()
        for data,key,length,kind in ((mesh.vertices,'co',3,'f'),(mesh.loops,'vertex_index',1,'i')):
            values=array.array(kind,[0])*(len(data)*length);data.foreach_get(key,values)
            if kind=='f':assert all(math.isfinite(v) for v in values)
            digest.update(values.tobytes())
        for layer in mesh.uv_layers:
            digest.update(layer.name.encode())
            values=array.array('f',[0])*(len(layer.data)*2);layer.data.foreach_get('uv',values)
            assert all(math.isfinite(v) for v in values);digest.update(values.tobytes())
        depth=mesh.attributes.get('ChamberDesignDepth')
        assert depth
        values=array.array('f',[0])*len(depth.data);depth.data.foreach_get('value',values)
        assert all(math.isfinite(v) and v>0 for v in values);digest.update(values.tobytes())
        rows.append({'canvas_order':int(obj['canvas_order']),'vertices':len(mesh.vertices),
          'polygons':len(mesh.polygons),'geometry_uv_depth_sha256':digest.hexdigest()})
    return rows


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--actual-blend',type=Path,required=True)
    ap.add_argument('--save-blend',type=Path,required=True)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);started=time.monotonic()
    source_paths=['room_native.py','volumetric/environment.py','volumetric/camera.py','native_canvas.py']
    runtime_before={n:sha(GRAVITY/n) for n in source_paths}
    assert runtime_before['room_native.py']==sha(HERE.parent/'room_r10e/baseline_room_native.py')
    actual_sha=sha(args.actual_blend)
    bpy.ops.wm.open_mainfile(filepath=str(args.actual_blend),load_ui=False,use_scripts=False)
    original=[o for o in bpy.context.scene.objects if o.type=='MESH'
      and o.get('source_role')=='V1 authored surface pigment projected onto candidate 3D room planes']
    baseline=mesh_state(original)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.resolution_percentage=100;scene.render.fps=30
    scene.frame_start=8058;scene.frame_end=8117
    camera=make_camera(scene)
    room=build_chamber(scene,camera)
    candidate=mesh_state(room['objects'])
    assert candidate==baseline,'Candidate changed saved R10D chamber geometry/UV/order'
    cameras=[]
    for frame in (8058,8087,8117):
        scene.frame_set(frame);set_camera(camera,frame,'rise');bpy.context.view_layer.update()
        for name in ('location','rotation_euler'):camera.keyframe_insert(data_path=name,frame=frame)
        for name in ('lens','shift_x','shift_y'):camera.data.keyframe_insert(data_path=name,frame=frame)
        cameras.append({'frame':frame,'location':list(camera.location),
                        'rotation_euler':list(camera.rotation_euler),'lens':camera.data.lens,
                        'shift_x':camera.data.shift_x,'shift_y':camera.data.shift_y})
    assert not [im for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE')]
    assert not [n for mat in bpy.data.materials if mat.use_nodes for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
    assert room['stats']['reference_images']==0 and not room['stats']['camera_cache']
    scene['gravity_room_candidate']='ISOLATED_R10E_FLOOR_PIGMENT_NOT_RENDERED_NOT_APPROVED'
    scene['gravity_room_candidate_sha256']=sha(HERE/'room_native.py')
    scene['gravity_source_pixels']=0
    args.save_blend.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.save_blend),compress=True)
    saved_sha=sha(args.save_blend)
    bpy.ops.wm.open_mainfile(filepath=str(args.save_blend),load_ui=False,use_scripts=False)
    restored=[o for o in bpy.context.scene.objects if o.type=='MESH'
      and o.get('source_role')=='V1 authored surface pigment projected onto candidate 3D room planes']
    assert mesh_state(restored)==baseline
    assert sha(args.actual_blend)==actual_sha and sha(args.save_blend)==saved_sha
    runtime_after={n:sha(GRAVITY/n) for n in source_paths}
    assert runtime_before==runtime_after
    result={'schema':'gravity.room.r10e-native-preservation.v1',
      'status':'ISOLATED_NATIVE_GEOMETRY_UV_DEPTH_AND_RELOAD_PROOF_NOT_VISUAL_PASS',
      'blender_version':bpy.app.version_string,'actual_run':49096600989,
      'actual_saved_scene':args.actual_blend.name,'actual_saved_scene_sha256':actual_sha,
      'candidate_saved_scene':args.save_blend.name,'candidate_saved_scene_sha256':saved_sha,
      'candidate_saved_scene_bytes':args.save_blend.stat().st_size,
      'floor_mark_objects':sum(bool(o.get('gravity_floor_mark_pigment')) for o in restored),
      'pigment_shader_nodes':len(bpy.data.node_groups['GravityFloorMarkPigmentR10E'].nodes),
      'curve_segment_counts':list(bpy.data.node_groups['GravityFloorMarkPigmentR10E']['polyline_segment_counts']),
      'candidate_room_sha256':sha(HERE/'room_native.py'),
      'executed_room_source_sha256':sha(Path(room_native.__file__)),
      'room_mesh_count':len(candidate),'finite_vertices':sum(r['vertices'] for r in candidate),
      'native_polygons':sum(r['polygons'] for r in candidate),
      'all_actual_geometry_uv_depth_and_draw_order_exactly_equal':True,
      'saved_reload_geometry_equal':True,'source_actual_blend_unchanged':True,
      'actual_baseline_and_candidate_geometry_manifest':candidate,
      'native_room_stats':room['stats'],'cameras':cameras,
      'runtime_hashes_before':runtime_before,'runtime_hashes_after':runtime_after,
      'runtime_unchanged':True,'render_calls':0,'reference_image_inputs':0,
      'actor_in_scene':False,'elapsed_seconds':time.monotonic()-started,
      'G1':False,'G2':False,'G3':False,'production_expansion_allowed':False,
      'limits':['This proves material-only ownership while preserving the actual saved room geometry and homogeneous UV/depth.',
        'The scene is background-only and is not a final shot, rendered image, likeness pass or motion pass.',
        'Perceived seam occupancy and pigment contrast require actual integrated GitHub comparison at all3 retained source keys.',
        'Panel patch layout, broad light and floor mark shapes remain unchanged; low-opacity stroke composition is the only floor change.']}
    (HERE/'native_preservation_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print('ROOM_R10E_NATIVE_COMPLETE',json.dumps({k:result[k] for k in ('elapsed_seconds','room_mesh_count','finite_vertices','native_polygons','candidate_saved_scene_sha256','all_actual_geometry_uv_depth_and_draw_order_exactly_equal','render_calls')}),flush=True)


if __name__=='__main__':main()
