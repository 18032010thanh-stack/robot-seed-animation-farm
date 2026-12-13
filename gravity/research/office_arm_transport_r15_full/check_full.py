"""Frozen C1 field through the saved46 poses, with no local render/setters."""
from pathlib import Path
import hashlib,json,math,random,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; WORK=ROOT.parents[1]
sys.path[:0]=[str(HERE),str(ROOT)]
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from research.office_arm_transport_r15.swept_arm import field,VERSION,STATIONS
from native_geometry import frame_from_ring,mesh_geometry,crossing_gate,skin_weights,inverse_skin,samples,quantiles

FRAMES=tuple(range(309,355))
# Native object/armature float32 transforms at scale~0.04 introduce <30um
# local error (about1um world). This numerical read budget does not alter
# field radii, contact clearances, triangle tests or source pose tolerances.
NUMERICAL_BUDGET=3.e-5
EXPECTED_SOURCE='635ebc6b1843d09f336b53e2e8d15fbdac1e6aea9ed3821a028eff072225ec34'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def field_at(rig,charts,rest_frames):
    upper=rig.pose.bones['upper_arm.L']; fore=rig.pose.bones['forearm.L']
    points=[upper.head.copy(),upper.tail.copy(),fore.tail.copy()]
    first=(upper.matrix@upper.bone.matrix_local.inverted()).to_3x3()@rest_frames[0]
    last=(fore.matrix@fore.bone.matrix_local.inverted()).to_3x3()@rest_frames[-1]
    vertices,details=field(points,charts,first,last)
    return vertices,details,points


def head_clearance(scene,rig,head,points,triangles):
    transform=Matrix(np.linalg.solve(np.asarray(head.matrix_world,dtype=float),np.asarray(rig.matrix_world,dtype=float)).tolist())
    local=[transform@p for p in points]; tree=BVHTree.FromPolygons(local,triangles,all_triangles=True)
    nearest,normal,index,distance=tree.find_nearest(Vector())
    return {'minimum_analytic_sphere_margin_head_local_m':distance-.30,
            'nearest_arm_triangle':index,'nearest_arm_ring_ids':sorted({q//24 for q in triangles[index]}),
            'nearest_arm_point_head_local':list(nearest),
            'units':'Protagonist head local metres, not world metres after actor staging',
            'native_head_radius_bounds_m':[min(v.co.length for v in head.data.vertices),max(v.co.length for v in head.data.vertices)]}


def snapshot(scene,rig):
    return {'bones':{p.name:[list(p.head),list(p.tail),[list(r) for r in p.matrix]] for p in rig.pose.bones},
            'root_matrix':[list(r) for r in rig.matrix_world],
            'camera_matrix':[list(r) for r in scene.camera.matrix_world],
            'camera_parameters':[scene.camera.data.lens,scene.camera.data.shift_x,scene.camera.data.shift_y]}


def main():
    start=time.monotonic(); source=WORK/'office_research/office_actor_r15_candidate.blend'
    assert sha(source)==EXPECTED_SOURCE
    protected={n:sha(ROOT/n) for n in ['character_native.py','room_native.py','volumetric/illustration.py']}
    pilot=ROOT/'research/office_arm_transport_r15'
    frozen={p.name:sha(p) for p in pilot.iterdir() if p.is_file()}
    dependency_paths=['research/office_arm_transport_r15/swept_arm.py','research/cup_construction_r10d/sweep.py','research/cup_contact_reassessment_r10d/inspect_native.py']
    deps={n:sha(ROOT/n) for n in dependency_paths}
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False); scene=bpy.context.scene
    original=bpy.data.objects['OFFICE HERO anatomical arm L']; rig=original.find_armature()
    head=bpy.data.objects['OFFICE PROTAGONIST circular adult head']
    charts=[]; rest_frames=[]; reconstruction=[]
    for i in range(9):
        _,F,chart,error=frame_from_ring([v.co.copy() for v in original.data.vertices[i*24:(i+1)*24]])
        charts.append(chart); rest_frames.append(F); reconstruction.append(error)
    candidate=original.copy(); candidate.data=original.data.copy(); candidate.name='OFFICE HERO C1 transported arm L full46'
    scene.collection.objects.link(candidate)
    # Keep the original saved visibility action unmodified until all source
    # states have been measured. Shape states belong only to the copy.
    for mod in candidate.modifiers:
        if mod.type=='ARMATURE': mod.use_deform_preserve_volume=False
    candidate.shape_key_add(name='Basis'); weights=skin_weights(original,rig)
    candidate['gravity_candidate']=VERSION; candidate['gravity_rendered']=False
    candidate['gravity_pose_scope']='SAVED_SOURCE46_NATIVE_ONLY_NOT_VISUAL_APPROVAL'
    rows=[]; expected={}; snapshots={}; local_states={}; baseline_states={}; keys=[]; failed=[]
    for f in FRAMES:
        scene.frame_set(f); bpy.context.view_layer.update(); hidden=bool(original.hide_render)
        desired,details,points=field_at(rig,charts,rest_frames)
        key=candidate.shape_key_add(name=f'CommonSweep_F{f:06d}'); keys.append(key)
        rest,determinant=inverse_skin(rig,weights,desired)
        for item,p in zip(key.data,rest): item.co=p
        for old in keys: old.value=0.
        key.value=1.; bpy.context.view_layer.update()
        actual,triangles=mesh_geometry(candidate,space=rig); base,_=mesh_geometry(original,space=rig)
        error=max((a-b).length for a,b in zip(actual,desired))
        if error>=NUMERICAL_BUDGET:
            diagnostic={'status':'INVERSE_SKIN_CHECKER_SETUP_FAILURE_NOT_ACCEPTED','frame':f,'error_m':error,
                'minimum_determinant':determinant,'rig_world':[list(r) for r in rig.matrix_world],
                'candidate_world':[list(r) for r in candidate.matrix_world],
                'candidate_basis':[list(r) for r in candidate.matrix_basis],
                'candidate_parent_inverse':[list(r) for r in candidate.matrix_parent_inverse],
                'active_keys':{k.name:k.value for k in candidate.data.shape_keys.key_blocks if k.value},
                'largest_errors':sorted([{'vertex':i,'error':(a-b).length,'actual':list(a),'desired':list(b),
                    'rest':list(rest[i]),'weights':weights[i]} for i,(a,b) in enumerate(zip(actual,desired))],key=lambda r:r['error'],reverse=True)[:5]}
            (HERE/'native_setup_diagnostic.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
            print('NATIVE_SETUP_FAILURE',json.dumps(diagnostic),flush=True)
        endpoint_error=max((actual[i]-base[i]).length for i in [*range(24),*range(192,216)])
        full_chart_error=0.
        for section in details['sections']:
            index=details['sections'].index(section); center=Vector(section['center']); F=Matrix(section['frame']); chart=charts[index]
            for j in range(24):
                q=F.transposed()@(actual[index*24+j]-center); a=j*math.tau/24
                full_chart_error=max(full_chart_error,(q-Vector((chart[0]*math.cos(a)+chart[1]*math.sin(a),0.,chart[2]*math.sin(a)))).length)
        hp,hf=mesh_geometry(head,space=rig)
        self_gate=crossing_gate(actual,triangles); head_gate=crossing_gate(actual,triangles,hp,hf)
        projected=[]
        for p in points:
            q=world_to_camera_view(scene,scene.camera,rig.matrix_world@p); projected.append([q.x*1920,(1.-q.y)*1080])
        row={'frame':f,'source_hidden':hidden,'field':details,
             'bone_lengths_m':[(points[1]-points[0]).length,(points[2]-points[1]).length],
             'native_inverse_skin_error_m':error,'minimum_inverse_skin_determinant':determinant,
             'numerical_read_budget_met':max(error,endpoint_error,full_chart_error)<NUMERICAL_BUDGET,
             'maximum_inverse_skin_rest_coordinate_m':max(p.length for p in rest),
             'native_inverse_skin_world_error_m':max(((rig.matrix_world@a)-(rig.matrix_world@b)).length for a,b in zip(actual,desired)),
             'root_linear_scale':list(rig.matrix_world.to_scale()),
             'float32_transform_roundoff_estimate_rig_m':float(8*np.finfo(np.float32).eps*np.linalg.norm(np.linalg.inv(np.asarray(rig.matrix_world)[:3,:3]),ord=np.inf)*max(1.,np.linalg.norm(np.asarray(rig.matrix_world)[:3,3],ord=np.inf))),
             'protected_endpoint_rings_error_m':endpoint_error,'full_section_chart_error_m':full_chart_error,
             'old_self':crossing_gate(base,triangles),'new_self':self_gate,
             'old_arm_head':crossing_gate(base,triangles,hp,hf),'new_arm_head':head_gate,
             'head_clearance':head_clearance(scene,rig,head,actual,triangles),
             'joints_rig_local':[list(p) for p in points],'joints_projected_1920x1080':projected,
             'upper_forearm_angle_deg':math.degrees((points[1]-points[0]).angle(points[2]-points[1]))}
        rows.append(row); expected[f]=[list(rig.matrix_world@p) for p in actual]
        local_states[f]=np.asarray(actual); baseline_states[f]=np.asarray(base); snapshots[f]=snapshot(scene,rig)
        print('OFFICE_SWEEP_FULL',f,'old/new self',row['old_self']['proper_crossing_pairs'],self_gate['proper_crossing_pairs'],
              'head',head_gate['proper_crossing_pairs'],'margin',round(row['head_clearance']['minimum_analytic_sphere_margin_head_local_m'],7),flush=True)
    for key,f in zip(keys,FRAMES):
        for value,at in [(0.,f-1),(1.,f),(0.,f+1)]: key.value=value; key.keyframe_insert(data_path='value',frame=at)
    for curve in candidate.data.shape_keys.animation_data.action.fcurves:
        for key in curve.keyframe_points: key.interpolation='LINEAR'
    # Visibility isolation in the new diagnostic file only. No source
    # animation action is modified, and no runtime/artwork is replaced.
    for obj in [original,bpy.data.objects.get(original.name+'_outline')]:
        if obj:
            obj.animation_data_clear(); obj.hide_render=True; obj['gravity_replaced_in_isolated_native_only']=True
    intervals=[]; midpoints=[]
    for a,b in zip(FRAMES,FRAMES[1:]):
        left=rows[a-309]; right=rows[b-309]
        d=local_states[b]-local_states[a]; old=baseline_states[b]-baseline_states[a]
        section_angles=[]
        for x,y in zip(left['field']['sections'],right['field']['sections']):
            section_angles.append(math.degrees((Matrix(x['frame']).to_quaternion().rotation_difference(Matrix(y['frame']).to_quaternion())).angle))
        intervals.append({'frames':[a,b],'new_vertex_step_rig_m':quantiles(np.linalg.norm(d,axis=1)),
            'old_vertex_step_rig_m':quantiles(np.linalg.norm(old,axis=1)),
            'change_in_new_minus_old_correction_rig_m':quantiles(np.linalg.norm(d-old,axis=1)),
            'maximum_section_frame_step_deg':max(section_angles),
            'handle_step':right['field']['tension_from_geometry']-left['field']['tension_from_geometry'],
            'source_visibility_changes':left['source_hidden']!=right['source_hidden'],
            'source_view_family_boundary':b in [313,316,326,336,346],
            'note':'Frame differences include authored shot/pose changes; not a motion-quality threshold.'})
        scene.frame_set(a,subframe=.5); bpy.context.view_layer.update()
        desired,details,points=field_at(rig,charts,rest_frames)
        actual,triangles=mesh_geometry(candidate,space=rig); hp,hf=mesh_geometry(head,space=rig)
        midpoints.append({'frame':a+.5,'field_handle':details['tension_from_geometry'],
            'direct_field_sampled_envelope':details['maximum_sampled_envelope_product'],
            'saved_shape_interpolation_vs_direct_field_error_rig_m':quantiles([(p-q).length for p,q in zip(actual,desired)]),
            'saved_shape_interpolation_self':crossing_gate(actual,triangles),
            'saved_shape_interpolation_head':crossing_gate(actual,triangles,hp,hf),
            'direct_field_self':crossing_gate(desired,triangles),
            'direct_field_head':crossing_gate(desired,triangles,hp,hf),
            'head_clearance':head_clearance(scene,rig,head,actual,triangles)})
    # Measure one-sided limits at every interior baked key. Linear key values
    # are continuous; this verifies the evaluated skin/rotation evaluation.
    one_sided=[]
    for f in FRAMES[1:-1]:
        values=[]
        for value in (f-1.e-4,f+1.e-4):
            scene.frame_set(math.floor(value),subframe=value-math.floor(value)); bpy.context.view_layer.update()
            pp,_=mesh_geometry(candidate,space=rig); values.append(np.asarray(pp))
        one_sided.append({'frame':f,'max_displacement_across_0_0002_frame_m':float(np.linalg.norm(values[1]-values[0],axis=1).max())})
    scene.frame_set(330); out=WORK/'office_research/office_arm_transport_r15_full46.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True); blend_sha=sha(out)
    candidate_name=candidate.name; rig_name=rig.name; bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False)
    scene=bpy.context.scene; candidate=bpy.data.objects[candidate_name]; rig=bpy.data.objects[rig_name]
    order=list(FRAMES); random.Random(1515).shuffle(order); replay=bone_error=matrix_error=camera_error=0.; visibility=[]
    for f in order:
        scene.frame_set(f); bpy.context.view_layer.update(); pp,_=mesh_geometry(candidate)
        replay=max(replay,max((p-Vector(q)).length for p,q in zip(pp,expected[f])))
        old=snapshots[f]; now=snapshot(scene,rig)
        for p in rig.pose.bones:
            bone_error=max(bone_error,(p.head-Vector(old['bones'][p.name][0])).length,(p.tail-Vector(old['bones'][p.name][1])).length)
            matrix_error=max(matrix_error,float(np.abs(np.asarray(now['bones'][p.name][2])-np.asarray(old['bones'][p.name][2])).max()))
        matrix_error=max(matrix_error,float(np.abs(np.asarray(now['root_matrix'])-np.asarray(old['root_matrix'])).max()))
        camera_error=max(camera_error,float(np.abs(np.asarray(now['camera_matrix'])-np.asarray(old['camera_matrix'])).max()),
                         max(abs(a-b) for a,b in zip(now['camera_parameters'],old['camera_parameters'])))
        visibility.append(bool(candidate.hide_render)==rows[f-309]['source_hidden'])
    assert replay<1.e-5 and bone_error<1.e-6 and matrix_error<1.e-6 and camera_error<1.e-6 and all(visibility)
    assert sha(source)==EXPECTED_SOURCE and frozen=={p.name:sha(p) for p in pilot.iterdir() if p.is_file()}
    assert protected=={n:sha(ROOT/n) for n in protected} and deps=={n:sha(ROOT/n) for n in deps}
    row330=rows[330-309]; actual330=np.asarray(row330['joints_projected_1920x1080'][1]); weak=np.asarray([583.,432.])
    active=[r for r in rows if not r['source_hidden']]
    report={'status':'ISOLATED_FULL46_NATIVE_FIELD_DIAGNOSTIC_NOT_VISUAL_OR_MOTION_APPROVAL',
        'source_saved_blend_sha256':EXPECTED_SOURCE,'source_field_frozen':frozen,'dependencies':deps,
        'checker_sha256':sha(Path(__file__)),'native_geometry_sha256':sha(HERE/'native_geometry.py'),
        'runtime_R10E_before_after':protected,'frame_count':46,'source_section_charts_ax_bx_bz_m':[list(r) for r in charts],
        'source_principal_radius_profile_m':[np.linalg.svd([[a,b],[0,c]],compute_uv=False).tolist() for a,b,c in charts],
        'rest_chart_reconstruction_max_m':max(reconstruction),'radius_endpoints_poles_camera_changed':False,
        'inverse_skin_method':'Symbolic rig-local inverse linear skinning; native float32 evaluation error measured separately',
        'native_local_numerical_read_budget_m':NUMERICAL_BUDGET,
        'rows':rows,'temporal_intervals':intervals,'temporal_subframe_checks':midpoints,'key_limit_continuity':one_sided,
        'weak_source_elbow_F330':{'source_px':[583,432],'source_uncertainty_px':6,'native_unchanged_projected_elbow_px':actual330.tolist(),
            'delta_native_minus_source_px':(actual330-weak).tolist(),'radial_difference_px':float(np.linalg.norm(actual330-weak)),
            'weak_source_diagnostic_only_not_a_per_key_fit':True},
        'summary':{'all46_old_self_pairs':sum(r['old_self']['proper_crossing_pairs'] for r in rows),
            'all46_new_self_pairs':sum(r['new_self']['proper_crossing_pairs'] for r in rows),
            'all46_new_arm_head_pairs':sum(r['new_arm_head']['proper_crossing_pairs'] for r in rows),
            'visible_new_arm_head_pairs':sum(r['new_arm_head']['proper_crossing_pairs'] for r in active),
            'minimum_visible_head_local_margin_m':min(r['head_clearance']['minimum_analytic_sphere_margin_head_local_m'] for r in active),
            'maximum_native_skin_error_m':max(r['native_inverse_skin_error_m'] for r in rows),
            'maximum_endpoint_error_m':max(r['protected_endpoint_rings_error_m'] for r in rows),
            'maximum_section_chart_error_m':max(r['full_section_chart_error_m'] for r in rows),
            'maximum_sampled_envelope_product':max(r['field']['maximum_sampled_envelope_product'] for r in rows),
            'midframe_saved_interpolation_self_pairs':sum(r['saved_shape_interpolation_self']['proper_crossing_pairs'] for r in midpoints),
            'midframe_direct_field_self_pairs':sum(r['direct_field_self']['proper_crossing_pairs'] for r in midpoints),
            'maximum_midframe_interpolation_vs_field_m':max(r['saved_shape_interpolation_vs_direct_field_error_rig_m'][-1] for r in midpoints)},
        'shuffled_replay_order':order,'native_world_point_replay_max_m':replay,'native_bone_replay_max_m':bone_error,
        'native_bone_root_matrix_replay_max':matrix_error,'native_camera_replay_max':camera_error,'all46_visibility_replay':all(visibility),
        'saved_blend':str(out),'saved_blend_sha256':blend_sha,'saved_blend_bytes':out.stat().st_size,
        'local_render_calls':0,'G1':False,'G2':False,'G3':False,'elapsed_seconds':time.monotonic()-start,
        'limits':['Native full46 and selected subframes do not certify source visual likeness or continuous-time global intersection freedom.',
            'The head-local analytic sphere margin supplements, not replaces, the actual native head triangle crossing gate.',
            'Shape keys linearly interpolate stored inverse-skin states; the direct common field and the interpolated native mesh are separately measured at half frames.',
            'Gold cuff, piping and inverted-hull outline have not yet been rebound in this geometry-only file.',
            'F319–321 infeasibility at the preserved skeleton must not be hidden by moving individual vertices or shrinking sections.']}
    (HERE/'native_full46_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print('OFFICE_SWEEP_FULL_COMPLETE',json.dumps(report['summary']),flush=True)


if __name__=='__main__': main()
