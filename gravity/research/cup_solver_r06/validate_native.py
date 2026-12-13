"""Evaluate both bounded candidates on downloaded R06 geometry. NO RENDER.

Run with Blender4.3.2. Reads saved poses, replaces pose transforms only in this
private process, evaluates actual ARMATURE->SUBSURF surfaces and writes receipts.
The input .blend and production source are never overwritten.
"""
from pathlib import Path
import json,sys,math,time,hashlib
import numpy as np
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent.parent
NATIVE=BASE/'private_qa/volume_r06_b002/outputs/volume-ffd5074c7a3f2b8b/cup_7969_7969_animated.blend'
data=np.load(ROOT/'anatomy_inputs.npz')
inputs=json.loads((ROOT/'scene_inputs.json').read_text());meta=inputs['metadata'];states=inputs['states']
targets={r['frame']:r for r in json.loads((ROOT/'source_targets.json').read_text())['frames']}
names=meta['bone_names'];ni={n:i for i,n in enumerate(names)}

def safe(v):
    if isinstance(v,np.ndarray):return v.tolist()
    if isinstance(v,np.generic):return v.item()
    raise TypeError(type(v).__name__)

def geometry(ob,deps):
    ev=ob.evaluated_get(deps);mesh=ev.to_mesh();mesh.calc_loop_triangles()
    verts=[ev.matrix_world@v.co for v in mesh.vertices]
    tris=[tuple(t.vertices) for t in mesh.loop_triangles]
    groups=[{g.group:g.weight for g in v.groups} for v in mesh.vertices]
    ev.to_mesh_clear()
    return {'vertices':verts,'triangles':tris,'groups':groups,
            'tree':BVHTree.FromPolygons(verts,tris,all_triangles=True)}

def inside_shell(tree,point):
    direction=Vector((.813172,.271913,.514931)).normalized();origin=point.copy();hits=0
    for _ in range(24):
        pos,normal,index,distance=tree.ray_cast(origin,direction,20.)
        if pos is None:break
        hits+=1;origin=pos+direction*1e-5
    return bool(hits%2)

def signed_distance(tree,point):
    q,n,idx,d=tree.find_nearest(point)
    if q is None:return None
    sign=-1. if (point-q).dot(n)<-1e-7 and inside_shell(tree,point) else 1.
    return sign*d

def proper_crossings(a,b,max_count=30):
    count=0
    for ia,ib in a['tree'].overlap(b['tree']):
        aa=[a['vertices'][i] for i in a['triangles'][ia]]
        bb=[b['vertices'][i] for i in b['triangles'][ib]]
        found=False
        for polygon,triangle in ((aa,bb),(bb,aa)):
            for p,q in zip(polygon,polygon[1:]+polygon[:1]):
                d=q-p;length=d.length
                if length<1e-9:continue
                hit=intersect_ray_tri(*triangle,d.normalized(),p,True)
                if hit is not None and 2e-5<(hit-p).length<length-2e-5:
                    found=True;break
            if found:break
        if found:
            count+=1
            if count>=max_count:break
    return {'proper_crossing_count_up_to_limit':count,'limit':max_count,'truncated':count>=max_count}

def project(points,state):
    p=np.array([tuple(v) for v in points]);c=state['camera'];d=p-np.array(c['position'])
    f=1920*c['lens_mm']/c['sensor_width_mm'];z=d@np.array(c['forward'])
    return np.c_[960+f*(d@np.array(c['right']))/z,540-f*(d@np.array(c['up']))/z]

def visible_vertex_indices(geo,C,blockers,ids=None):
    result=[]
    for i in (range(len(geo['vertices'])) if ids is None else ids):
        p=geo['vertices'][i];d=p-C;length=d.length
        if length<1e-8:continue
        direction=d/length;visible=True
        for tree in blockers:
            hit,normal,idx,dist=tree.ray_cast(C,direction,max(0.,length-.001))
            if hit is not None:visible=False;break
        if visible:result.append(i)
    return result

started=time.monotonic();bpy.ops.wm.open_mainfile(filepath=str(NATIVE))
scene=bpy.data.scenes.get('Scene',bpy.context.scene)
if bpy.context.window:bpy.context.window.scene=scene
rig=bpy.data.objects['GravityV1Rig'];bowlroot=bpy.data.objects['GravityGoldBowlRoot']
head=bpy.data.objects['GravityHeadVolume'];bowlob=bpy.data.objects['GravityGoldBowlClosedShell']
assert list(rig.data.bones.keys())==names
rest_error=float(np.max(abs(np.array([np.array(rig.data.bones[n].matrix_local) for n in names])-data['rest_matrices'])))
assert rest_error<2e-6,rest_error
identity={};patch_groups={}
for side,suffix in [('l','L'),('r','R')]:
    ob=bpy.data.objects['GravityArmHand.'+suffix]
    verts=np.array([tuple(v.co) for v in ob.data.vertices])
    err=float(np.max(abs(verts-data['hand_'+side+'_vertices'])))
    assert err<2e-6,(side,err)
    patch_groups[side]={}
    for digit,ids in meta['hand_objects'][side]['stable_distal_patch_vertices'].items():
        g=ob.vertex_groups.new(name='SolverStablePad'+digit);g.add(ids,1.,'REPLACE');patch_groups[side][digit]=g.index
    identity[side]={'base_vertices':len(verts),'rest_vertex_max_error_m':err,
                    'native_modifiers':[m.type for m in ob.modifiers]}
bowldiff=float(np.max(abs(np.array([tuple(v.co) for v in bowlob.data.vertices])-data['bowl_vertices'])))
assert bowldiff<2e-6,bowldiff
allreports=[]
for hypothesis in ('H0_FIXED_SIZE','H1_GLOBAL_SCALE'):
    pose=np.load(ROOT/(hypothesis+'_pose.npz'))
    proposal=json.loads((ROOT/(hypothesis+'_result.json')).read_text())
    rows=[]
    for fi,frame in enumerate(pose['frames']):
        frame=int(frame);scene.frame_set(frame);state=states[fi]
        # Native whole-actor transform is retained; targets are converted once.
        rig.location=state['actor_transform']['translation'];rig.rotation_euler=(0,0,state['actor_transform']['yaw_z'])
        bpy.context.view_layer.update();inv=rig.matrix_world.inverted()
        desired={n:inv@Matrix(pose['bone_world'][fi,ni[n]].tolist()) for n in names}
        for name in names:
            rest=rig.data.bones[name];parent=rest.parent.name if rest.parent else None
            kw={'parent_matrix':desired[parent],'parent_matrix_local':rig.data.bones[parent].matrix_local} if parent else {}
            rig.pose.bones[name].matrix_basis=rest.convert_local_to_pose(desired[name],rest.matrix_local,invert=True,**kw)
        M=Matrix.Identity(4);R=pose['bowl_rotation'][fi]*float(pose['bowl_scale'])
        for i in range(3):
            for j in range(3):M[i][j]=float(R[i,j])
        M.translation=Vector(pose['bowl_position'][fi]);bowlroot.matrix_world=M
        bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
        pose_error=max(float(np.max(abs(np.array(rig.pose.bones[n].matrix)-np.array(desired[n])))) for n in names)
        assert pose_error<3e-5,(frame,pose_error)
        bg=geometry(bowlob,deps);hg=geometry(head,deps)
        headC=head.matrix_world.translation;headR=float(head['gravity_head_radius'])
        _,_,_,bd=bg['tree'].find_nearest(headC)
        hands={side:geometry(bpy.data.objects['GravityArmHand.'+side.upper()],deps) for side in ('l','r')}
        torso={n:geometry(bpy.data.objects[n],deps) for n in ['GravityTorsoNeck','GravityShirt'] if n in bpy.data.objects}
        fixed={n:geometry(bpy.data.objects[n],deps) for n in ['GravityCupHatchClosedFrame','GravityCupHatchRecessedPane'] if n in bpy.data.objects}
        C=Vector(state['camera']['position']);active=state['bowl']['grasp_weight']>.7
        row={'frame':frame,'active_grasp':active,'fit_key':frame in (7954,7964,7969,7974,7994),
            'held_out_bowl_hand_key':frame in (7959,7984),'native_pose_max_error':pose_error,
            'bowl_head_gap_m':bd-headR,'hands':{},'failures':[]}
        if bd-headR<.005-1e-4:row['failures'].append('bowl_head_clearance')
        for side in ('l','r'):
            geo=hands[side];ob=bpy.data.objects['GravityArmHand.'+side.upper()]
            bone_groupids={g.index for g in ob.vertex_groups if g.name in rig.data.bones and g.name.startswith(('finger','thumb.','hand.'))}
            finger_groupids={g.index for g in ob.vertex_groups if g.name in rig.data.bones and g.name.startswith('finger')}
            selected=[i for i,g in enumerate(geo['groups']) if sum(w for k,w in g.items() if k in bone_groupids)>.6]
            fingerids=[i for i,g in enumerate(geo['groups']) if sum(w for k,w in g.items() if k in finger_groupids)>.6]
            patches=[]
            for digit,gi in patch_groups[side].items():
                ids=[i for i,g in enumerate(geo['groups']) if g.get(gi,0)>.05]
                assert ids,(frame,side,digit,'missing evaluated contact patch')
                weights=np.array([geo['groups'][i][gi] for i in ids]);weights/=weights.sum()
                point=Vector(np.sum(np.array([tuple(geo['vertices'][i]) for i in ids])*weights[:,None],axis=0))
                distance=signed_distance(bg['tree'],point)
                patches.append({'digit':int(digit),'evaluated_patch_vertices':len(ids),
                                'centroid_world':list(point),'signed_surface_gap_m':distance})
            distances=[signed_distance(bg['tree'],geo['vertices'][i]) for i in selected]
            mind=min(distances);_,_,_,hd=geo['tree'].find_nearest(headC)
            crossings=proper_crossings(geo,bg)
            vtx_visible=visible_vertex_indices(geo,C,[geo['tree'],bg['tree'],hg['tree'],hands['r' if side=='l' else 'l']['tree']],fingerids)
            image=project([geo['vertices'][i] for i in vtx_visible],state) if vtx_visible else np.empty((0,2))
            inside=(image[:,0]>=0)&(image[:,0]<1920)&(image[:,1]>=0)&(image[:,1]<1080) if len(image) else np.zeros(0,dtype=bool)
            image=image[inside]
            center=(image.min(axis=0)+image.max(axis=0))*.5 if len(image) else None
            obs=targets.get(frame);key='screen_far_visible_finger_cluster_center_px' if side=='l' else 'screen_near_visible_finger_cluster_center_px'
            target=obs['hands'][key] if obs else None
            error=float(np.linalg.norm(center-np.array(target))) if center is not None and target is not None else None
            handrow={'evaluated_vertices':len(geo['vertices']),'patches':patches,
                'minimum_hand_vertex_to_bowl_signed_m':mind,'hand_head_triangle_sphere_gap_m':hd-headR,
                'hand_bowl_triangle_crossings':crossings,'visible_finger_vertices_in_image':len(image),
                'visible_finger_bbox_center_px':None if center is None else center.tolist(),
                'source_visible_cluster_target_px':target,'visible_cluster_center_error_px':error,
                'cluster_comparison_limit':'Visible bbox-centre proxy versus manual cluster centre; not an exact semantic landmark.'}
            row['hands'][side]=handrow
            if active:
                if any(p['signed_surface_gap_m'] is None or not -.001<=p['signed_surface_gap_m']<=.003 for p in patches):row['failures'].append(side+'_actual_pad_contact')
                if mind<-.001 or crossings['proper_crossing_count_up_to_limit']:row['failures'].append(side+'_hand_bowl_intersection')
                if hd-headR<.003-1e-4:row['failures'].append(side+'_hand_head_clearance')
            if target is not None and (error is None or error>15):row['failures'].append(side+'_visible_source_finger_cluster')
            if frame==7954 and len(image)>0:row['failures'].append(side+'_source_absent_hand_visible')
        row['hand_hand_crossings']=proper_crossings(hands['l'],hands['r'])
        if active and row['hand_hand_crossings']['proper_crossing_count_up_to_limit']:row['failures'].append('hand_hand_intersection')
        row['bowl_other_crossings']={name:proper_crossings(bg,g) for name,g in {**torso,**fixed}.items()}
        for name,c in row['bowl_other_crossings'].items():
            if c['proper_crossing_count_up_to_limit']:row['failures'].append('bowl_'+name+'_intersection')
        # Direct native head ray ordering of each actual bowl vertex.
        head_hidden=[]
        for i,p in enumerate(bg['vertices']):
            delta=p-C;length=delta.length
            hit,_,_,dist=hg['tree'].ray_cast(C,delta.normalized(),max(0,length-.001))
            if hit is not None:head_hidden.append(i)
        row['bowl_vertices_occluded_by_head']=len(head_hidden)
        if frame==7954 and not head_hidden:row['failures'].append('source7954_head_bowl_occlusion_missing')
        # Reach/crop checks are explicitly shared with the actual posed bones.
        row['reach_and_crop']={}
        for side in ('l','r'):
            suffix=side.upper();E=rig.matrix_world@rig.pose.bones['forearm.'+suffix].head
            W=rig.matrix_world@rig.pose.bones['hand.'+suffix].head
            S=rig.matrix_world@rig.pose.bones['upper_arm.'+suffix].head
            lengths=[(E-S).length,(W-E).length]
            px=project([E,W],state);d=px[1]-px[0]
            cropx=float(px[0,0]+(1080-px[0,1])/d[1]*d[0]) if abs(d[1])>1e-8 else None
            clamped=proposal['frames'][fi]['hands'][side]['IK_clamp_m']
            row['reach_and_crop'][side]={'upper_forearm_lengths_m':lengths,'source_target_IK_clamp_m':clamped,
                  'elbow_wrist_pixels':px.tolist(),'forearm_crop_x':cropx}
            if active and clamped>1e-4:row['failures'].append(side+'_unreachable_contact_wrist')
            if max(abs(lengths[0]-.62),abs(lengths[1]-.49))>1e-4:row['failures'].append(side+'_bone_length_error')
            if frame==7994 and px[0,1]<1060:row['failures'].append(side+'_source_elbow_crop')
        rows.append(row)
        if fi%10==0:print(json.dumps({'hypothesis':hypothesis,'frame':frame,'failure_count':len(row['failures']),
                                    'bowl_head_gap_m':row['bowl_head_gap_m']}),flush=True)
    groups={}
    for row in rows:
        for failure in row['failures']:groups.setdefault(failure,[]).append(row['frame'])
    report={'schema':'gravity-private-cup-native-validation/1','hypothesis':hypothesis,
       'status':'FAIL_CONSTRAINTS_CANDIDATE_NOT_APPROVED' if groups else 'GEOMETRY_GATES_ONLY_VISUAL_UNAPPROVED',
       'input_native_blend':str(NATIVE),'input_native_blend_sha256':hashlib.sha256(NATIVE.read_bytes()).hexdigest(),
       'blender':bpy.app.version_string,'native_rest_matrix_error':rest_error,'native_hand_identity':identity,
       'native_bowl_rest_vertex_error':bowldiff,'source_cameras_unchanged':True,'head_shape_unchanged':True,
       'frames_evaluated':41,'held_out_bowl_hand_keys':[7959,7984],
       'failure_frame_groups':groups,'frames':rows,
       'assumptions':['Current R06 sphere head and fixed camera/body/hatch remain hypotheses.',
                      'Held-out scope is bowl/hand observations only; existing camera/head used those source head samples.',
                      'Actual surface contact/penetration is evaluated, but no rendered source similarity approval is claimed.',
                      'Finger cluster bbox centroid is an approximate comparison to manually observed cluster centre.',
                      'No actual native candidate frame was rendered locally; all image QA remains for GitHub.'],
       'local_render':False,'main_source_edited':False,'native_input_overwritten':False}
    (ROOT/(hypothesis+'_native_validation.json')).write_text(json.dumps(report,default=safe,indent=2)+'\n')
    allreports.append({k:report[k] for k in ('hypothesis','status','failure_frame_groups')})
(ROOT/'native_validation_summary.json').write_text(json.dumps({'status':'NATIVE_PRIVATE_VALIDATION_COMPLETE',
    'elapsed_seconds':time.monotonic()-started,'hypotheses':allreports,'local_render':False,
    'validator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2)+'\n')
print(json.dumps({'elapsed_seconds':time.monotonic()-started,'hypotheses':allreports},indent=2))
