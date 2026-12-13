"""Stage2 joint scene native field, attachment, visibility and replay proof."""
from pathlib import Path
import hashlib,json,math,random,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORK=ROOT.parents[1]
sys.path[:0]=[str(HERE),str(ROOT)]
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
import office_actors
import surface
from research.office_arm_transport_r15_full.native_geometry import mesh_geometry,crossing_gate,samples,quantiles,frame_from_ring
from research.office_arm_transport_r15_full.attachment_binding import classify_points,ray_order,evaluate as evaluate_centers
from research.office_arm_transport_r15.swept_arm import field

FRAMES=tuple(range(309,355))
SOURCE_SHA='f207fadceb043c4b81e68f75cd195682d24385068c0a7998fb254f5a8151a8c3'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def pose_camera(scene):
    return {'camera':[list(r) for r in scene.camera.matrix_world],
        'camera_parameters':[scene.camera.data.lens,scene.camera.data.shift_x,scene.camera.data.shift_y],
        'rigs':{o.name:{'matrix':[list(r) for r in o.matrix_world],
            'bones':{p.name:[list(p.head),list(p.tail),[list(r) for r in p.matrix]] for p in o.pose.bones}}
            for o in scene.objects if o.type=='ARMATURE'},
        'object_visibility':{o.name:[bool(o.hide_render),bool(o.visible_camera)] for o in scene.objects}}


def geometry_digest(obj):
    if obj.type!='MESH':return None
    data={'vertices':[list(v.co) for v in obj.data.vertices],'polygons':[list(p.vertices) for p in obj.data.polygons],
        'materials':[m.name if m else None for m in obj.data.materials]}
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()


def flatten(value):
    if isinstance(value,dict):
        for k in sorted(value):yield from flatten(value[k])
    elif isinstance(value,(list,tuple)):
        for item in value:yield from flatten(item)
    elif isinstance(value,(float,int,bool)):yield float(value)


def analytic_head_margin(rig,head,points,triangles):
    M=Matrix(np.linalg.solve(np.asarray(head.matrix_world),np.asarray(rig.matrix_world)).tolist())
    hp=[M@p for p in points];tree=BVHTree.FromPolygons(hp,triangles,all_triangles=True)
    p,n,i,d=tree.find_nearest(Vector())
    return {'head_local_m':d-.30,'nearest_arm_triangle':i,'nearest_head_local_point':list(p)}


def main():
    start=time.monotonic();source=WORK/'office_research/office_actor_r15_staging_candidate.blend';assert sha(source)==SOURCE_SHA
    runtime_names=['character_native.py','room_native.py','volumetric/illustration.py','office_actors.py']
    protected={n:sha(ROOT/n) for n in runtime_names}
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False);scene=bpy.context.scene
    arm=bpy.data.objects[surface.ARM];rig=arm.find_armature();head=bpy.data.objects['OFFICE PROTAGONIST circular adult head']
    modified={surface.ARM,*surface.ATTACHMENTS}
    modified.update(n+'_outline' for n in list(modified) if n+'_outline' in bpy.data.objects)
    unchanged_data={o.name:geometry_digest(o) for o in scene.objects if o.type=='MESH' and o.name not in modified}
    old_arm={};source_states={};source_visibility={}
    for f in FRAMES:
        scene.frame_set(f);bpy.context.view_layer.update();old_arm[f]=mesh_geometry(arm,space=rig)[0]
        source_states[f]=pose_camera(scene);source_visibility[f]=bool(arm.hide_render)
    build=surface.bake(scene,FRAMES)
    (HERE/'construction_receipt.json').write_text(json.dumps(build,indent=2)+'\n')
    rows=[];expected={};pose_errors=[];visibility_rows=[]
    for f in FRAMES:
        scene.frame_set(f);bpy.context.view_layer.update();hidden=source_visibility[f]
        current=pose_camera(scene);assert current==source_states[f]
        hp,hf=mesh_geometry(head,space=rig);points,tris=mesh_geometry(arm,space=rig)
        assert all(math.isfinite(x) for p in points for x in p)
        row={'frame':f,'source_hidden':hidden,'finite_native_basis':True,'surfaces':{}}
        expected[f]={}
        for name in [surface.ARM,*surface.ATTACHMENTS]:
            obj=bpy.data.objects[name];pp,tt=mesh_geometry(obj,space=rig)
            expected[f][name]=[list(rig.matrix_world@p) for p in pp]
            if hidden:continue
            gate={'self':crossing_gate(pp,tt),'head':crossing_gate(pp,tt,hp,hf)}
            if name==surface.ARM:
                fieldrow=build['rows'][f-309]['field'];desired=[]
                for sec in fieldrow['sections']:
                    center=Vector(sec['center']);F=Matrix(sec['frame']);ax,bx,bz=sec['section_chart_ax_bx_bz']
                    desired.extend(center+F@Vector((ax*math.cos(j*math.tau/24)+bx*math.sin(j*math.tau/24),0.,bz*math.sin(j*math.tau/24))) for j in range(24))
                gate.update(head_margin=analytic_head_margin(rig,head,pp,tt),
                    native_field_error_rig_m=max((a-b).length for a,b in zip(pp,desired)),
                    endpoint_rings_error_rig_m=max((pp[i]-old_arm[f][i]).length for i in [*range(24),*range(192,216)]),
                    envelope=fieldrow['maximum_sampled_envelope_product'])
            else:
                binding=build['attachment_bindings'][name];target,section_frames=surface.evaluate_sections(points,binding)
                center_targets,center_frames=evaluate_centers(points,binding['center_binding'])
                roundtrip=max((a-b).length for a,b in zip(pp,target));shape_error=center_error=0.
                vertex_frames=[]
                for i,section in enumerate(binding['sections']):
                    size=binding['sides'];ring=pp[i*size:(i+1)*size];center=sum(ring,Vector())/size
                    center_error=max(center_error,(center-center_targets[i]).length)
                    for p,offset in zip(ring,section['offsets']):
                        shape_error=max(shape_error,((section_frames[i]['frame'].transposed()@(p-center))-Vector(offset)).length)
                        vertex_frames.append(center_frames[i])
                classifications=classify_points(samples(pp,tt),points,tris)
                camera_rig=Vector(np.linalg.solve(np.asarray(rig.matrix_world),[*scene.camera.matrix_world.translation,1.])[:3])
                order=ray_order(camera_rig,pp,vertex_frames,points,tris)
                gate.update(fixed_chart_native_error_rig_m=roundtrip,section_complete_shape_error_rig_m=shape_error,
                    section_center_chart_error_rig_m=center_error,
                    parity_disagreements=sum(r['classification_ambiguous'] for r in classifications),
                    inside_samples=sum(r['signed_distance_m']<-2.e-6 for r in classifications),sample_count=len(classifications),
                    signed_nearest_distance_min_p50_p95_max_rig_m=quantiles([r['signed_distance_m'] for r in classifications]),
                    camera_order={'front_section_vertices':sum(r['anchor_faces_camera'] for r in order),
                        'front_section_skin_precedes':sum(r['anchor_faces_camera'] and r['skin_precedes_attachment'] for r in order),
                        'all_skin_precedes':sum(r['skin_precedes_attachment'] for r in order)})
            row['surfaces'][name]=gate
        if not hidden:
            for name in (surface.ARM,'OFFICE HERO gold wrist cuff L'):
                outline=bpy.data.objects[name+'_outline']; inflation=[m for m in outline.modifiers if m.type=='DISPLACE']
                before=[m.show_viewport for m in inflation]
                for m in inflation:m.show_viewport=False
                bpy.context.view_layer.update();op,_=mesh_geometry(outline,space=rig);base,_=mesh_geometry(bpy.data.objects[name],space=rig)
                outline_error=max((p-q).length for p,q in zip(op,base))
                for m,value in zip(inflation,before):m.show_viewport=value
                bpy.context.view_layer.update()
                assert outline_error<3.e-5
                row['surfaces'][name]['outline_base_matches_error_m']=outline_error
                op,ot=mesh_geometry(outline,space=rig)
                row['surfaces'][name]['outline_head_crossings']=crossing_gate(op,ot,hp,hf)
        upper=rig.pose.bones['upper_arm.L'];q=world_to_camera_view(scene,scene.camera,rig.matrix_world@upper.tail)
        row['projected_elbow_1920x1080']=[q.x*1920,(1-q.y)*1080]
        visibility=office_actors.audit_scene_visibility(scene);visibility_rows.append(visibility)
        rows.append(row)
        print('JOINT_SURFACE',f,'hidden',hidden,'self/head',[(n,v['self']['proper_crossing_pairs'],v['head']['proper_crossing_pairs']) for n,v in row['surfaces'].items()],
            'architecture',visibility['unexpected_environment_blocked_count'],flush=True)
    # Only visible neighbouring source frames are used for interpolated
    # field checks. Hidden/cut motion blur is not part of this30fps proof.
    midpoints=[]
    for a,b in zip(FRAMES,FRAMES[1:]):
        if source_visibility[a] or source_visibility[b]:continue
        scene.frame_set(a,subframe=.5);bpy.context.view_layer.update();p,t=mesh_geometry(arm,space=rig);hp,hf=mesh_geometry(head,space=rig)
        surfaces={surface.ARM:{'self':crossing_gate(p,t),'head':crossing_gate(p,t,hp,hf)}}
        for name in surface.ATTACHMENTS:
            pp,tt=mesh_geometry(bpy.data.objects[name],space=rig);surfaces[name]={'self':crossing_gate(pp,tt),'head':crossing_gate(pp,tt,hp,hf)}
        midpoints.append({'frame':a+.5,'surfaces':surfaces})
    for name,digest in unchanged_data.items():assert geometry_digest(bpy.data.objects[name])==digest
    external=[(im.name,im.source) for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE')]
    image_nodes=[(m.name,n.name) for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
    assert not external and not image_nodes
    scene.frame_set(330);out=WORK/'office_research/office_r15_joint_surface_full46.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);blend_sha=sha(out)
    bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False);scene=bpy.context.scene
    order=list(FRAMES);random.Random(1533).shuffle(order);replay=pose_replay=0.;vis=True
    for f in order:
        scene.frame_set(f);bpy.context.view_layer.update();current=pose_camera(scene);assert current==source_states[f]
        for name in expected[f]:
            pp,_=mesh_geometry(bpy.data.objects[name]);replay=max(replay,max((p-Vector(q)).length for p,q in zip(pp,expected[f][name])))
        vis=vis and bool(bpy.data.objects[surface.ARM].hide_render)==source_visibility[f]
    assert replay<1.e-5 and vis and sha(source)==SOURCE_SHA and protected=={n:sha(ROOT/n) for n in protected}
    visible=[r for r in rows if not r['source_hidden']]
    summary={'visible_frame_count':len(visible),'source_hidden_basis_frame_count':sum(source_visibility.values()),
        'visible_arm_self_pairs':sum(r['surfaces'][surface.ARM]['self']['proper_crossing_pairs'] for r in visible),
        'visible_arm_head_pairs':sum(r['surfaces'][surface.ARM]['head']['proper_crossing_pairs'] for r in visible),
        'minimum_visible_arm_head_local_margin_m':min(r['surfaces'][surface.ARM]['head_margin']['head_local_m'] for r in visible),
        'visible_gold_self_pairs':sum(r['surfaces'][n]['self']['proper_crossing_pairs'] for r in visible for n in surface.ATTACHMENTS),
        'visible_gold_head_pairs':sum(r['surfaces'][n]['head']['proper_crossing_pairs'] for r in visible for n in surface.ATTACHMENTS),
        'visible_half_frame_self_pairs':sum(s['self']['proper_crossing_pairs'] for r in midpoints for s in r['surfaces'].values()),
        'visible_half_frame_head_pairs':sum(s['head']['proper_crossing_pairs'] for r in midpoints for s in r['surfaces'].values()),
        'unexpected_architecture_blocked_rays':sum(v['unexpected_environment_blocked_count'] for v in visibility_rows),
        'source_visible_ray_samples':sum(v['visible_sample_count'] for v in visibility_rows),
        'maximum_skin_field_error_rig_m':max(r['surfaces'][surface.ARM]['native_field_error_rig_m'] for r in visible),
        'maximum_endpoint_error_rig_m':max(r['surfaces'][surface.ARM]['endpoint_rings_error_rig_m'] for r in visible),
        'maximum_gold_whole_section_shape_error_m':max(r['surfaces'][n]['section_complete_shape_error_rig_m'] for r in visible for n in surface.ATTACHMENTS)}
    report={'status':'STAGE2_JOINT_SURFACE_NATIVE_DIAGNOSTIC_NOT_RENDERED_NOT_APPROVED','source_saved_blend_sha256':SOURCE_SHA,
        'surface_helper_sha256':sha(HERE/'surface.py'),'checker_sha256':sha(Path(__file__)),
        'construction_receipt_sha256':sha(HERE/'construction_receipt.json'),'runtime_before_after':protected,
        'summary':summary,'rows':rows,'temporal_visible_half_frames':midpoints,'architecture_visibility':visibility_rows,
        'saved_blend':str(out),'saved_blend_sha256':blend_sha,'saved_blend_bytes':out.stat().st_size,
        'saved_shuffled_world_replay_max_m':replay,'source_pose_root_camera_visibility_preserved':True,
        'non_target_meshes_preserved_count':len(unchanged_data),'external_image_inputs':external,'image_nodes':image_nodes,
        'render_calls':0,'G1':False,'G2':False,'G3':False,'elapsed_seconds':time.monotonic()-start,
        'limits':['Source-hidden states retain finite Basis and existing visibility; no inverse solve or pose repair is performed there.',
            'Gold whole-section binding preserves old signed rest placement; deeply buried piping is still an authored-placement issue.',
            'Inverted hulls share the new correction but keep their original winding/material/inflation. Ink crossings are reported separately.',
            'Numeric saved-scene checks do not certify source likeness, render style, motion or all continuous-time intersections.',
            'The original635ebc scene/proof and its rejected per-vertex attachment binder remain unchanged.']}
    (HERE/'native_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print('JOINT_SURFACE_COMPLETE',json.dumps(summary),flush=True)


if __name__=='__main__':main()
