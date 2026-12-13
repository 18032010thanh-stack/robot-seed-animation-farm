"""Native fixed-chart cuff/piping rebind study; no render or production edit."""
from pathlib import Path
import hashlib,json,math,random,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORK=ROOT.parents[1]
sys.path[:0]=[str(HERE),str(ROOT)]
import bpy
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
from native_geometry import mesh_geometry,skin_weights,inverse_skin,crossing_gate,samples,quantiles
from attachment_binding import bind,evaluate,classify_points,ray_order,VERSION

FRAMES=tuple(range(309,355))
NAMES=('OFFICE HERO gold wrist cuff L','OFFICE HERO arm gold piping L')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def rest_geometry(obj):
    obj.data.calc_loop_triangles()
    return [v.co.copy() for v in obj.data.vertices],[tuple(t.vertices) for t in obj.data.loop_triangles]


def stat(points,triangles,arm,arm_triangles,origin,frames):
    classifications=classify_points(samples(points,triangles),arm,arm_triangles)
    order=ray_order(origin,points,frames,arm,arm_triangles)
    return {'surface_sample_count':len(classifications),
        'signed_surface_distance_min_p50_p95_max_rig_m':quantiles([r['signed_distance_m'] for r in classifications]),
        'inside_samples':sum(r['signed_distance_m']<-2.e-6 for r in classifications),
        'outside_samples':sum(r['signed_distance_m']>2.e-6 for r in classifications),
        'parity_disagreements':sum(r['classification_ambiguous'] for r in classifications),
        'vertex_camera_ray_counts':{'all':len(order),'anchor_front':sum(r['anchor_faces_camera'] for r in order),
            'skin_precedes':sum(r['skin_precedes_attachment'] for r in order),
            'front_anchor_skin_precedes':sum(r['anchor_faces_camera'] and r['skin_precedes_attachment'] for r in order)},
        'front_anchor_skin_ahead_max_m':max([r['skin_ahead_of_attachment_m'] for r in order if r['anchor_faces_camera']]+[0.]),
        'self_crossings':crossing_gate(points,triangles),
        'arm_crossings':crossing_gate(points,triangles,arm,arm_triangles)}


def main():
    start=time.monotonic(); raw=json.loads((HERE/'native_full46_receipt.json').read_text())
    source=Path(raw['saved_blend']);source_sha=sha(source); assert source_sha==raw['saved_blend_sha256']
    original_input=WORK/'office_research/office_actor_r15_candidate.blend'; source_r15_sha=sha(original_input)
    protected={n:sha(ROOT/n) for n in ['character_native.py','room_native.py','volumetric/illustration.py']}
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False);scene=bpy.context.scene
    arm=bpy.data.objects['OFFICE HERO C1 transported arm L full46']; original_arm=bpy.data.objects['OFFICE HERO anatomical arm L'];rig=arm.find_armature()
    rest_arm,arm_tris=rest_geometry(original_arm)
    bindings={}; candidates={}; original_objects={}; weights={}; keys={}; rest_stats={}
    for name in NAMES:
        original=bpy.data.objects[name]; original_objects[name]=original; pts,tris=rest_geometry(original)
        binding=bind(rest_arm,arm_tris,pts); bindings[name]=binding
        candidate=original.copy(); candidate.data=original.data.copy(); candidate.name=name+' C1 chart rebind'
        scene.collection.objects.link(candidate);candidate.shape_key_add(name='Basis')
        for mod in candidate.modifiers:
            if mod.type=='ARMATURE':mod.use_deform_preserve_volume=False
        candidate['gravity_attachment_candidate']=VERSION;candidate['gravity_rendered']=False
        candidates[name]=candidate;weights[name]=skin_weights(candidate,rig);keys[name]=[]
        old_class=classify_points(samples(pts,tris),rest_arm,arm_tris)
        rest_stats[name]={'source_vertices':len(pts),'source_triangles':len(tris),'binding_rest_roundtrip_m':binding['rest_roundtrip_max_m'],
            'old_authored_signed_normal_offset_min_p50_p95_max_m':quantiles([p['rest_tangent_binormal_normal_offset_m'][2] for p in binding['vertices']]),
            'old_authored_inside_sample_count':sum(p['signed_distance_m']<-2.e-6 for p in old_class),
            'old_authored_sample_count':len(old_class),'parity_disagreements':sum(p['classification_ambiguous'] for p in old_class),
            'arm_triangle_chart_ids':sorted({p['arm_triangle'] for p in binding['vertices']})}
    rows=[];expected={};bound_snapshots={}
    for f in FRAMES:
        scene.frame_set(f);bpy.context.view_layer.update();arm_points,arm_tris=mesh_geometry(arm,space=rig)
        old_arm,_=mesh_geometry(original_arm,space=rig)
        camera_rig=Vector(np.linalg.solve(np.asarray(rig.matrix_world,dtype=float),[*scene.camera.matrix_world.translation,1.])[:3])
        hidden=raw['rows'][f-309]['source_hidden']; row={'frame':f,'source_hidden':hidden,'attachments':{}}; expected[f]={}
        for name in NAMES:
            desired,frames=evaluate(arm_points,bindings[name]);candidate=candidates[name]
            key=candidate.shape_key_add(name=f'CommonArmChart_F{f:06d}');keys[name].append(key)
            rest,det=inverse_skin(rig,weights[name],desired)
            for item,p in zip(key.data,rest):item.co=p
            for old in keys[name]:old.value=0.
            key.value=1.;bpy.context.view_layer.update()
            actual,tris=mesh_geometry(candidate,space=rig);baseline,_=mesh_geometry(original_objects[name],space=rig)
            error=max((p-q).length for p,q in zip(actual,desired))
            # Binding coordinates and signed metric normal offsets must
            # remain the same under every pose, including hidden ones.
            offset_error=normal_error=0.
            for p,frame,record in zip(actual,frames,bindings[name]['vertices']):
                coords=frame['frame'].transposed()@(p-frame['anchor']); old=Vector(record['rest_tangent_binormal_normal_offset_m'])
                offset_error=max(offset_error,(coords-old).length);normal_error=max(normal_error,abs(coords.z-old.z))
            assert max(error,offset_error)<3.e-5
            projected=[];projected_old=[]
            for pts,target in ((actual,projected),(baseline,projected_old)):
                for p in pts:
                    q=world_to_camera_view(scene,scene.camera,rig.matrix_world@p);target.append([q.x*1920,(1.-q.y)*1080])
            stats=stat(actual,tris,arm_points,arm_tris,camera_rig,frames)
            old_vs_new=stat(baseline,tris,arm_points,arm_tris,camera_rig,frames)
            row['attachments'][name]={'native_inverse_skin_max_rig_m':error,'fixed_chart_offset_replay_max_m':offset_error,
                'fixed_signed_normal_offset_replay_max_m':normal_error,'minimum_inverse_skin_determinant':det,
                'rebound':stats,'old_unrebound_against_new_arm':old_vs_new,
                'projected_change_max_px':float(np.linalg.norm(np.asarray(projected)-np.asarray(projected_old),axis=1).max()),
                'target_negative_normal_offset_vertex_count':sum(v['rest_tangent_binormal_normal_offset_m'][2]<-2.e-6 for v in bindings[name]['vertices'])}
            expected[f][name]=[list(rig.matrix_world@p) for p in actual]
        rows.append(row)
        print('OFFICE_ATTACHMENT',f,'hidden',hidden,'self',[row['attachments'][n]['rebound']['self_crossings']['proper_crossing_pairs'] for n in NAMES],
            'inside',[row['attachments'][n]['rebound']['inside_samples'] for n in NAMES],flush=True)
    for name in NAMES:
        for key,f in zip(keys[name],FRAMES):
            for value,at in [(0.,f-1),(1.,f),(0.,f+1)]:key.value=value;key.keyframe_insert(data_path='value',frame=at)
        for curve in candidates[name].data.shape_keys.animation_data.action.fcurves:
            for k in curve.keyframe_points:k.interpolation='LINEAR'
        for obj in [original_objects[name],bpy.data.objects.get(name+'_outline')]:
            if obj:obj.animation_data_clear();obj.hide_render=True
    bindingdoc={'status':'FIXED_REST_ARM_SURFACE_CHART_NOT_SOURCE_IMAGE_FIT','source_r15_sha256':source_r15_sha,
        'bindings':bindings,'rest_evidence':rest_stats,'normal_offset_policy':'Preserve old placement, including negative/embedded offsets; no automatic outward art correction'}
    (HERE/'attachment_bindings.json').write_text(json.dumps(bindingdoc,indent=2)+'\n')
    scene.frame_set(330);out=WORK/'office_research/office_arm_transport_r15_full46_attachments.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);blend_sha=sha(out)
    names={n:o.name for n,o in candidates.items()};bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False);scene=bpy.context.scene
    order=list(FRAMES);random.Random(2602).shuffle(order);replay=0.;visible=[]
    for f in order:
        scene.frame_set(f);bpy.context.view_layer.update()
        for name in NAMES:
            obj=bpy.data.objects[names[name]];pp,_=mesh_geometry(obj)
            replay=max(replay,max((p-Vector(q)).length for p,q in zip(pp,expected[f][name])))
            visible.append(bool(obj.hide_render)==rows[f-309]['source_hidden'])
    assert replay<1.e-5 and all(visible)
    assert source_sha==sha(source) and source_r15_sha==sha(original_input) and protected=={n:sha(ROOT/n) for n in protected}
    report={'status':'FULL46_FIXED_CHART_ATTACHMENT_REBIND_DIAGNOSTIC_NOT_VISUAL_APPROVAL',
        'source_full46_blend_sha256':source_sha,'original_r15_sha256':source_r15_sha,
        'helper_sha256':sha(HERE/'attachment_binding.py'),'checker_sha256':sha(Path(__file__)),
        'binding_receipt_sha256':sha(HERE/'attachment_bindings.json'),'rest_evidence':rest_stats,'rows':rows,
        'saved_shuffled_world_replay_max_m':replay,'saved_visibility_matches':all(visible),
        'saved_blend':str(out),'saved_blend_sha256':blend_sha,'saved_blend_bytes':out.stat().st_size,
        'runtime_R10E_before_after':protected,'local_render_calls':0,'G1':False,'G2':False,'G3':False,'elapsed_seconds':time.monotonic()-start,
        'limits':['The same fixed chart transports existing gold geometry. It does not repair source-authored rest placement.',
            'Signed normal offsets and independent three-ray parity are reported. Negative offsets are not hidden by an unsigned-distance summary.',
            'Camera order checks use the arm skin as occluder; head, other actor and architecture occlusion remain joint-scene checks.',
            'Proper gold/skin intersection can be an intended embedded-band contact; self intersections and source-visible ownership must be reviewed separately.',
            'This geometry study does not rebind inverted-hull outlines, does not render and does not approve a new drawn seam.',
            'The C1 arm still crosses the head at319–321 and334–335 with the preserved input skeleton.']}
    (HERE/'attachment_native_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print('OFFICE_ATTACHMENTS_COMPLETE',json.dumps({'replay':replay,'elapsed_seconds':report['elapsed_seconds'],'rest':rest_stats}),flush=True)


if __name__=='__main__':main()
