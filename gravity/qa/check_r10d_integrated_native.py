"""Check the combined R10D scene, save and reload native keys. Never render."""
import argparse
import hashlib
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'legacy_contours')]
import bpy
from mathutils import Vector
import build_volume as driver
import character_native as art
from volumetric import illustration
from volumetric.character import _rise_targets,_skeleton
from volumetric.environment import configure_hybrid_contact

FRAMES=(8058,8066,8070,8087,8098,8117)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def serial(value):
    if isinstance(value,dict):return {k:serial(v) for k,v in value.items()}
    if isinstance(value,(Vector,tuple,list)):return [serial(v) for v in value]
    return value


def pose_snapshot(scene,rig,camera,frame):
    scene.frame_set(frame);bpy.context.view_layer.update()
    return [float(v) for matrix in [rig.matrix_world,camera.matrix_world,
            *[b.matrix for b in rig.pose.bones]] for row in matrix for v in row]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--blend',type=Path,required=True)
    ap.add_argument('--receipt',type=Path,default=ROOT/'qa/r10d_integrated_native.json')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    started=time.monotonic();sid=driver.source_id()
    baseline=load_module('r10d_art_without_head_correction',ROOT/'research/rise_art_r10d/character_native.py')
    baseline_volume=load_module('volumetric._r10c_rise_baseline',ROOT/'research/rise_head_motion_r10d/baseline_volumetric_character.py')
    controls=[]
    for frame in range(8058,8118):
        old_cam,old=baseline.wide_layout(frame);new_cam,new=art.wide_layout(frame)
        assert old_cam==new_cam
        assert all(old[k]==new[k] for k in old if k!='Skull')
        assert old['Skull'][2]==new['Skull'][2]
        delta=new['HeadMotionDelta']
        assert max(abs(new['Skull'][i]-delta[i]-old['Skull'][i]) for i in (0,1))<1.e-10
        previous=baseline_volume._rise_targets(frame);current=_rise_targets(frame)
        assert all(serial(previous[k])==serial(current[k]) for k in previous if k!='head')
        protected=frame==8058 or frame>=8074
        if protected:assert serial(previous)==serial(current)
        controls.append({'frame':frame,'head_delta_design_world':list(delta),
                         'protected_endpoint_or_later':protected})
    bridges={};owners={};guides={};built_details={}
    bridge=art._connected_neck_bridge;owner=art._owned_cuff_neck_contours
    guide=art._shared_garment_guides
    active=[None]
    def record_bridge(*a,**kw):
        result=bridge(*a,**kw)
        head=a[1];end=result[-1][-2:]
        overlap=head[2]-math.dist(end,head[:2])
        assert overlap>1. and 0<math.dist(a[0],end)<2*head[2]
        bridges[active[0]]=serial({'arguments':a,'keywords':kw,'result':result,
                                  'overlap_design_px':overlap})
        return result
    def record_owner(sleeve,neck,U):
        result=owner(sleeve,neck,U)
        joint=tuple(sleeve[3][-2:])
        assert tuple(result['neck_ink'][:2])==tuple(result['U_ink'][:2])==joint
        assert 'Z' not in result['U_ink'] and result['U_fill'][-1]=='Z'
        owners[active[0]]=serial(result)
        return result
    def record_guide(sleeve,front):
        result=guide(sleeve,front);guides[active[0]]=serial(result)
        return result
    art._connected_neck_bridge=record_bridge
    art._owned_cuff_neck_contours=record_owner
    art._shared_garment_guides=record_guide
    build_art=illustration.build_frame
    def record_art(scene,actor,frame,design_camera=None):
        state=build_art(scene,actor,frame,design_camera=design_camera)
        built_details[frame]=state['details']
        return state
    illustration.build_frame=record_art
    scene,camera,room,actor,face=driver.build_scene('rise',(8058,8117),'kinematic')
    scene.frame_start=8058;scene.frame_end=8117
    for frame in range(8058,8118):
        driver._frame_state(scene,camera,actor,face,frame,'rise',keyframe=True)
    def pose(frame):
        active[0]=frame
        driver._frame_state(scene,camera,actor,face,frame,'rise')
    hybrid=illustration.bake_illustration(scene,camera,actor,FRAMES,pose_callback=pose)
    illustration.verify_native_animation(hybrid,scene)
    contact=configure_hybrid_contact(room)
    assert not [im.name for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE')]
    art_checks=[];samples={};visible={}
    for frame,state in hybrid['states'].items():
        scene.frame_set(frame);bpy.context.view_layer.update()
        count=0;error=0.;sample_rows=[]
        for obj,detail in zip(state['objects'],built_details[frame]):
            ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
            points=[ev.matrix_world@v.co for v in mesh.vertices]
            assert all(all(math.isfinite(v) for v in point) for point in points)
            indices=list(range(0,len(points),max(1,len(points)//12)))
            for index in indices:
                projected=illustration._project(hybrid['design_camera'],points[index])[0]
                error=max(error,(projected-Vector(detail['source_xy'][index])).length)
            sample_rows.append((obj.name,indices,[list(points[i]) for i in indices]))
            count+=len(points);ev.to_mesh_clear()
        assert error<.01 and state['receipt']['max_relative_art_area_error']<1.e-5
        samples[frame]=sample_rows
        visible[frame]=sorted(o.name for o in state['objects'])
        art_checks.append({'frame':frame,'finite_evaluated_vertices':count,
                           'max_reprojection_design_px':error,
                           'art_objects':len(state['objects'])})
    rig_name=actor['rig'].name;camera_name=camera.name;scene_name=scene.name
    poses={f:pose_snapshot(scene,actor['rig'],camera,f) for f in range(8058,8118)}
    all_art_names={o.name for s in hybrid['states'].values() for o in s['objects']}
    scene.frame_set(FRAMES[0]);args.blend.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend),compress=True)
    blend_sha=sha(args.blend)
    bpy.ops.wm.open_mainfile(filepath=str(args.blend),use_scripts=False)
    scene=bpy.data.scenes[scene_name];rig=bpy.data.objects[rig_name];camera=bpy.data.objects[camera_name]
    pose_error=0.;skin_error=0.
    for frame,expected in poses.items():
        actual=pose_snapshot(scene,rig,camera,frame)
        pose_error=max(pose_error,max(abs(a-b) for a,b in zip(actual,expected)))
    for frame,rows in samples.items():
        scene.frame_set(frame);bpy.context.view_layer.update()
        assert sorted(name for name in all_art_names if not bpy.data.objects[name].hide_render)==visible[frame]
        for name,indices,expected in rows:
            obj=bpy.data.objects[name];ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
            for i,p in zip(indices,expected):
                skin_error=max(skin_error,(ev.matrix_world@mesh.vertices[i].co-Vector(p)).length)
            ev.to_mesh_clear()
    assert pose_error<1.e-6 and skin_error<1.e-6
    assert driver.source_id()==sid
    report={'schema':'gravity.r10d.integrated-native.v1',
            'status':'COMBINED_NATIVE_BUILD_RELOAD_PASS_ACTUAL_GITHUB_CANARY_REQUIRED',
            'source_sha256':sid,'native_frames':list(FRAMES),'pose_frames':[8058,8117],
            'native_art_checks':art_checks,'camera_root_bone_replay_max':pose_error,
            'skin_replay_max_m':skin_error,'control_preservation':controls,
            'neck_bridge':bridges,'contour_ownership':owners,'garment_guides':guides,
            'contact':contact,'blend_sha256':blend_sha,'blend_bytes':args.blend.stat().st_size,
            'blender_version':bpy.app.version_string,'checker_sha256':sha(Path(__file__)),
            'render_calls':0,'external_image_inputs':0,'G1':False,'G2':False,'G3':False,
            'elapsed_seconds':time.monotonic()-started,
            'limits':['Six art states only; full60 art and actual motion remain gated.',
                      'Early head phase intentionally changes the R10D garment-only receipt boundary.',
                      'Floor inner/back footprint, room style and actual neck/cloth silhouette need source comparison.']}
    args.receipt.write_text(json.dumps(report,indent=2)+'\n')
    print('R10D_INTEGRATED_NATIVE',json.dumps({k:report[k] for k in (
        'status','source_sha256','camera_root_bone_replay_max','skin_replay_max_m','elapsed_seconds')}),flush=True)


if __name__=='__main__':main()
