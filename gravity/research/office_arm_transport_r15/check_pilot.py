"""Three-key OFFICE arm pilot in saved source poses; no render/runtime edit."""
from pathlib import Path
import hashlib,json,math,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORK=ROOT.parents[1]
sys.path[:0]=[str(HERE),str(ROOT)]
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from research.cup_rigid_constraints_r10e.surfaces import Surface
from swept_arm import field,VERSION

FRAMES=(309,316,350)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def frame_from_ring(points):
    center=sum(points,Vector())/len(points)
    x=(points[0]-center).normalized();z=(points[6]-center).normalized()
    y=z.cross(x).normalized();z=x.cross(y).normalized()
    # Saved source-width corrections leave a planar oblique ellipse chart.
    # Keep its shear as well as extent; orthogonalising the ellipse itself
    # would change endpoint rings despite preserving their nominal radii.
    chart=((points[0]-center).dot(x),(points[6]-center).dot(x),(points[6]-center).dot(z))
    F=Matrix(((x.x,y.x,z.x),(x.y,y.y,z.y),(x.z,y.z,z.z)))
    restored=[center+F@Vector((chart[0]*math.cos(j*math.tau/24)+chart[1]*math.sin(j*math.tau/24),
                                0.,chart[2]*math.sin(j*math.tau/24))) for j in range(24)]
    assert max((a-b).length for a,b in zip(points,restored))<1.e-6
    return center,F,chart

def mesh_geometry(obj,transform=None):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();mesh.calc_loop_triangles()
    T=(transform@ev.matrix_world) if transform is not None else ev.matrix_world
    points=[T@v.co for v in mesh.vertices];faces=[tuple(t.vertices) for t in mesh.loop_triangles]
    ev.to_mesh_clear();return points,faces

def main():
    start=time.monotonic();source=WORK/'office_research/office_actor_r15_candidate.blend';source_sha=sha(source)
    protected={n:sha(ROOT/n) for n in ['character_native.py','room_native.py','volumetric/illustration.py']}
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False);scene=bpy.context.scene
    original=bpy.data.objects['OFFICE HERO anatomical arm L'];rig=original.find_armature()
    head=bpy.data.objects['OFFICE PROTAGONIST circular adult head']
    assert len(original.data.vertices)==216
    centers=[];rest_frames=[];radii=[]
    for i in range(9):
        c,F,r=frame_from_ring([v.co.copy() for v in original.data.vertices[i*24:(i+1)*24]])
        centers.append(c);rest_frames.append(F);radii.append(r)
    candidate=original.copy();candidate.data=original.data.copy();candidate.name='OFFICE HERO C1 transported arm L pilot'
    scene.collection.objects.link(candidate)
    for mod in candidate.modifiers:
        if mod.type=='ARMATURE':mod.use_deform_preserve_volume=False
    candidate.shape_key_add(name='Basis');original.hide_render=True
    candidate['gravity_candidate']=VERSION;candidate['gravity_rendered']=False
    candidate['gravity_pose_scope']='THREE_NATIVE_KEYS_NOT_FULL46_MOTION'
    names={g.index:g.name for g in original.vertex_groups}
    weights=[{names[g.group]:g.weight for g in v.groups if names[g.group] in rig.data.bones} for v in original.data.vertices]
    rows=[];expected={};bone_snapshots={};keys=[]
    for f in FRAMES:
        scene.frame_set(f);bpy.context.view_layer.update()
        upper=rig.pose.bones['upper_arm.L'];fore=rig.pose.bones['forearm.L']
        points=[upper.head.copy(),upper.tail.copy(),fore.tail.copy()]
        first=(upper.matrix@upper.bone.matrix_local.inverted()).to_3x3()@rest_frames[0]
        last=(fore.matrix@fore.bone.matrix_local.inverted()).to_3x3()@rest_frames[-1]
        desired,details=field(points,radii,first,last)
        key=candidate.shape_key_add(name=f'CommonSweep_F{f:06d}');keys.append(key)
        maximum=0.
        for i,(p,w) in enumerate(zip(desired,weights)):
            blend=Matrix(((0.,)*4,)*4);total=sum(w.values())
            for name,value in w.items():
                pb=rig.pose.bones[name];M=pb.matrix@pb.bone.matrix_local.inverted()
                for r in range(4):
                    for c in range(4):blend[r][c]+=M[r][c]*value/total
            assert abs(blend.to_3x3().determinant())>.05
            key.data[i].co=blend.inverted()@p
        for old in keys:old.value=0.
        key.value=1.;bpy.context.view_layer.update()
        actual,triangles=mesh_geometry(candidate,rig.matrix_world.inverted())
        error=max((a-b).length for a,b in zip(actual,desired));assert error<1.e-5
        base,_=mesh_geometry(original,rig.matrix_world.inverted())
        endpoint_error=max((actual[i]-base[i]).length for i in [*range(24),*range(192,216)])
        if endpoint_error>=1.e-5:
            failure={'frame':f,'native_inverse_error':error,'endpoint_error':endpoint_error,
                'first_error':max((actual[i]-base[i]).length for i in range(24)),
                'last_error':max((actual[i]-base[i]).length for i in range(192,216)),
                'desired_first':list(actual[0]),'old_first':list(base[0]),
                'desired_last':list(actual[192]),'old_last':list(base[192]),
                'field':details,'first_transform':[list(r) for r in first],'last_transform':[list(r) for r in last]}
            (HERE/'endpoint_setup_diagnostic.json').write_text(json.dumps(failure,indent=2)+'\n')
            print('ENDPOINT_DIAGNOSTIC',endpoint_error,failure['first_error'],failure['last_error'],flush=True)
        assert endpoint_error<1.e-5
        world=[rig.matrix_world@p for p in actual];surface=Surface(world,triangles,orient=False)
        baseline=Surface([rig.matrix_world@p for p in base],triangles,orient=False)
        hp,hf=mesh_geometry(head);head_surface=Surface(hp,hf,orient=False)
        self_gate=surface.crossing_gate();head_gate=surface.crossing_gate(head_surface)
        invhead=head.matrix_world.inverted();local=[invhead@p for p in world]
        tree=BVHTree.FromPolygons(local,triangles,all_triangles=True)
        attachments={}
        for name in ('OFFICE HERO gold wrist cuff L','OFFICE HERO arm gold piping L'):
            pp,_=mesh_geometry(bpy.data.objects[name])
            old=np.array([baseline.tree.find_nearest(p)[3] for p in pp]);new=np.array([surface.tree.find_nearest(p)[3] for p in pp])
            attachments[name]={'old_p50_p95_max_world_m':np.quantile(old,[.5,.95,1.]).tolist(),
                               'new_p50_p95_max_world_m':np.quantile(new,[.5,.95,1.]).tolist(),
                               'attachment_rebound':False}
        for value,at in [(0.,f-1),(1.,f),(0.,f+1)]:key.value=value;key.keyframe_insert(data_path='value',frame=at)
        row={'frame':f,'field':details,'bone_lengths_m':[(points[1]-points[0]).length,(points[2]-points[1]).length],
             'native_inverse_skin_error_m':error,'protected_endpoint_rings_error_m':endpoint_error,
             'old_self':baseline.crossing_gate(),'new_self':self_gate,'new_head_crossings':head_gate,
             'new_minimum_head_signed_in_head_units_m':tree.find_nearest(Vector())[3]-.30,
             'attachments':attachments}
        rows.append(row);expected[f]=[list(p) for p in world]
        bone_snapshots[f]={b.name:[list(b.head),list(b.tail)] for b in rig.pose.bones}
        print('OFFICE_SWEEP_PILOT',f,'tension',details['tension_from_geometry'],'old_self',row['old_self']['proper_crossing_pairs'],
              'new_self',self_gate['proper_crossing_pairs'],'head',head_gate['proper_crossing_pairs'],
              'head_margin',row['new_minimum_head_signed_in_head_units_m'],flush=True)
    for curve in candidate.data.shape_keys.animation_data.action.fcurves:
        for key in curve.keyframe_points:key.interpolation='LINEAR'
    scene.frame_set(309);out=WORK/'office_research/office_arm_transport_r15_3keys.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);blend_sha=sha(out)
    name=candidate.name;rig_name=rig.name;bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False)
    scene=bpy.context.scene;candidate=bpy.data.objects[name];rig=bpy.data.objects[rig_name];replay=0.;bone_error=0.
    for f in (350,309,316):
        scene.frame_set(f);bpy.context.view_layer.update();pp,_=mesh_geometry(candidate)
        replay=max(replay,max((p-Vector(q)).length for p,q in zip(pp,expected[f])))
        for b in rig.pose.bones:
            old=bone_snapshots[f][b.name]
            bone_error=max(bone_error,(b.head-Vector(old[0])).length,(b.tail-Vector(old[1])).length)
    assert replay<1.e-5 and bone_error<1.e-6
    assert sha(source)==source_sha and protected=={n:sha(ROOT/n) for n in protected}
    report={'status':'ISOLATED_SHARED_FIELD_THREE_KEY_NATIVE_PILOT_NOT_VISUAL_APPROVAL',
        'source_saved_blend_sha256':source_sha,'helper_sha256':sha(HERE/'swept_arm.py'),'checker_sha256':sha(Path(__file__)),
        'source_section_charts_ax_bx_bz_m':[list(r) for r in radii],
        'source_principal_radius_profile_m':[np.linalg.svd([[a,b],[0,c]],compute_uv=False).tolist() for a,b,c in radii],
        'radius_profile_changed':False,'source_section_shear_preserved':True,
        'endpoints_lengths_poles_camera_changed':False,'runtime_R10E_before_after':protected,
        'rows':rows,'native_world_point_replay_max_m':replay,'native_bone_replay_max_m':bone_error,
        'saved_blend':str(out),'saved_blend_sha256':blend_sha,'saved_blend_bytes':out.stat().st_size,
        'local_render_calls':0,'G1':False,'G2':False,'G3':False,'elapsed_seconds':time.monotonic()-start,
        'limits':['Three inverse-skin shape states from one geometry formula, not full46 motion.',
                  'Radii and endpoint rings are preserved; changed intermediate silhouette still requires actual source comparison.',
                  'Gold cuff and piping are measured but not rebound. Their surface placement remains a separate integration gate.',
                  'All head/mesh crossings are reported; no vertex push, radius shrink or camera compensation is allowed.']}
    (HERE/'native_pilot_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print('OFFICE_SWEEP_COMPLETE',json.dumps({k:report[k] for k in ['native_world_point_replay_max_m','native_bone_replay_max_m','elapsed_seconds']}),flush=True)

if __name__=='__main__':main()
