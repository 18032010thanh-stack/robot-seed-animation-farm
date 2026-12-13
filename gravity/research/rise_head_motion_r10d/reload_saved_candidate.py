"""Read-only replay of the already baked isolated head candidate; never render."""
import argparse, hashlib, json, math, sys, time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import check_candidate as proof
import bpy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--blend',type=Path,required=True)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    started=time.monotonic();before=proof.runtime_hashes()
    controls,minimum_step=proof.control_checks();protected=proof.protected_sources()
    blend_sha=proof.sha(args.blend)
    bpy.ops.wm.open_mainfile(filepath=str(args.blend),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;rig=next(o for o in scene.objects if o.type=='ARMATURE')
    camera=scene.camera;design=bpy.data.objects['V1HybridDesignCamera']
    assert len(rig.data.bones)==58
    assert scene['gravity_head_phase_sha256']==proof.sha(HERE/'rise_head_track.py')
    assert scene['gravity_head_motion_candidate']=='ISOLATED_NOT_RENDERED_NOT_APPROVED'
    groups={frame:[] for frame in range(8058,8075)}
    for obj in scene.objects:
        if obj.get('gravity_geometry_role')=='V1_illustration_surface_bound_to_3D_skeleton':
            groups[int(obj['gravity_source_frame'])].append(obj)
            assert obj['gravity_raster_inputs']==0 and obj['gravity_reference_pixels']==0
            assert obj['gravity_source_art_lineage']=='V1 R11 + R10C art + isolated R10D shared head motion'
    assert all(groups.values())
    all_art=[o for items in groups.values() for o in items]
    forward=proof.replay(scene,rig,camera,range(8058,8118))
    reverse=proof.replay(scene,rig,camera,range(8117,8057,-1))
    previous={row['frame']:row for row in forward}
    geometry=[];visibility=[];bridges=[]
    for row in reverse:
        frame=row['frame'];scene.frame_set(frame);bpy.context.view_layer.update()
        for key in ('head_world','foot_L_world','foot_R_world','head_projected_fullres'):
            assert max(abs(a-b) for a,b in zip(row[key],previous[frame][key]))<1.e-6
        expected={o.name for o in groups.get(frame,[])}
        actual={o.name for o in all_art if not o.hide_render}
        assert actual==expected,(frame,'saved art visibility',actual^expected)
        assert not any(o.visible_camera for o in scene.objects if o.get('gravity_face_version'))
        visibility.append({'frame':frame,'visible_art_objects':len(actual),
                           'expected_art_objects':len(expected),'exact_match':True})
        _,control=proof.art.wide_layout(frame)
        head_xy,_=proof.illustration._project(design,rig.matrix_world@rig.pose.bones['head'].head)
        head=(head_xy.x,head_xy.y,control['Skull'][2])
        # Independently evaluate the saved drawing's shared left sleeve endpoint.
        # The original control is (475,261), its first-pose target is (471,233).
        left=proof.art.at(frame,(8058,459,228),(8074,459,238.5),(8087,461,250),
                          (8098,463,255.5),(8117,465,260.5))
        load=proof.art.late_load_offsets(frame)
        left=proof.art._world(frame,left[0],left[1]+load['near_shoulder_y'])
        current=(left[0]+12.,left[1]+5.5)
        first=proof.art._world(8058,471,233)
        weight=proof.art.at(frame,(8058,1),(8074,.6),(8087,.18),(8098,0),(8117,0))[0]
        shoulder=(current[0]+(first[0]-471)*weight,current[1]+(first[1]-236.5)*weight)
        bridge=proof.art._connected_neck_bridge(shoulder,head);end=bridge[-1][-2:]
        overlap=head[2]-math.dist(end,head[:2]);length=math.dist(shoulder,end)
        assert overlap>1. and 0<length<2*head[2]
        bridges.append({'frame':frame,'head_from_saved_rig_in_design_space':list(head),
                        'shared_shoulder':list(shoulder),'bridge_endpoint':list(end),
                        'overlap_design_pixels':overlap,'bridge_length_design_pixels':length})
        if frame in groups:
            finite=0;max_bind=0.
            for obj in groups[frame]:
                assert any(m.type=='ARMATURE' and m.object==rig for m in obj.modifiers)
                max_bind=max(max_bind,max(abs(v) for vertex in obj.data.vertices for v in vertex.co))
                evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
                assert all(math.isfinite(v) for vertex in mesh.vertices for v in vertex.co)
                finite+=len(mesh.vertices);evaluated.to_mesh_clear()
            assert max_bind<8.
            geometry.append({'frame':frame,'art_objects':len(groups[frame]),
                             'finite_evaluated_vertices':finite,'maximum_absolute_bind_coordinate_m':max_bind})
    images=[im.name for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE')]
    assert not images
    assert proof.sha(args.blend)==blend_sha
    after=proof.runtime_hashes();assert after==before
    report={'schema':'gravity.rise.r10d-shared-head-native-proof.v1',
        'status':'ISOLATED_SAVED_NATIVE_POSE_ART_NECK_REPLAY_VERIFIED_NOT_VISUAL_PASS',
        'blender_version':bpy.app.version_string,'runtime_hashes_before':before,'runtime_hashes_after':after,
        'runtime_unchanged':True,'protected_source':protected,'all60_control_checks':controls,
        'minimum_phase_step_over_65537_samples':minimum_step,'pose_frame_count':60,
        'pose_frames':[8058,8117],'art_frames':list(groups),'art_frame_count':len(groups),
        'bone_count':len(rig.data.bones),'native_art_animation_scope':'EARLY17_ONLY_NOT_FULL60_ART',
        'saved_scene_name':args.blend.name,'saved_scene_sha256':blend_sha,
        'saved_scene_bytes':args.blend.stat().st_size,'saved_scene_unchanged':True,
        'reload_method':'Reused already baked .blend with use_scripts=False; forward and reverse60 native-key replay. No setters, new art, rendering or saved-scene mutation.',
        'pose_forward':forward,'pose_reverse':reverse,'saved_art_visibility':visibility,
        'saved_geometry_checks':geometry,'neck_control_geometry_checks':bridges,
        'presave_assertions':{'art_states_completed':17,'max_reprojection_error_design_pixels_less_than':.01,
            'max_relative_art_area_error_less_than':1.e-5,'minimum_inverse_skin_determinant_at_least':.08,
            'maximum_absolute_bind_coordinate_m_less_than':8.,
            'evidence':'check_candidate.py completed all17 HEAD_NATIVE_GEOMETRY lines and saved the scene before a later checker frame-selection assertion. These are passed bounds, not reconstructed exact per-frame values.'},
        'prior_checker_error':{'frame':8074,'assertion':'art visibility',
            'cause':'Comparison loop read scene8058 left by the reverse pose replay instead of setting each row frame.',
            'corrected_check':'scene.frame_set(row.frame) and view-layer update before reading visibility',
            'scene_rebaked_after_fix':False,'candidate_or_runtime_changed_for_fix':False,
            'proof_receipt':'checker_frame_selection_error.json'},
        'candidate_sha256':{p.name:proof.sha(p) for p in (HERE/'rise_head_track.py',HERE/'character_native.py',HERE/'volumetric_character.py',Path(__file__))},
        'reference_image_inputs':0,'render_calls':0,'elapsed_seconds':time.monotonic()-started,
        'G1':False,'G2':False,'G3':False,'production_expansion_allowed':False,
        'limits':['BaselineR10C art plus isolated head correction only; separate R10D garment/floor are not integrated here.',
          'All60 native rig/camera controls replayed; only early17 art states exist in this saved scene.',
          'Neck intersection is a control-space geometric check, not a rendered neckline approval.',
          'Source resemblance, combined cloth/neck interaction and motion require actual GitHub canary review.']}
    (HERE/'native_motion_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print('HEAD_RELOAD_COMPLETE',json.dumps({'seconds':report['elapsed_seconds'],'frames':60,'art_states':17,
          'vertices':sum(r['finite_evaluated_vertices'] for r in geometry),'blend_sha256':blend_sha,
          'max_bone_error':max(r['maximum_bone_head_error_m'] for r in forward+reverse),
          'min_neck_overlap':min(r['overlap_design_pixels'] for r in bridges),'render_calls':0}),flush=True)


if __name__=='__main__':main()
