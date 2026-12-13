"""Export actual frozen R06 anatomy for a bounded private solve. NO RENDER."""
from pathlib import Path
import sys, json, hashlib, time
import numpy as np
import bpy

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'frozen'))
from volumetric.character import build_actor,set_pose
from volumetric.materials import make_materials
from volumetric.props import build_bowl,PROFILE
from volumetric.cup_stage import cup_state
from volumetric.cup_lighting import emitter_positions

started=time.monotonic()
manifest=json.loads((ROOT/'input_manifest.json').read_text())
for row in manifest['files']:
    assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.resolution_x=1920;scene.render.resolution_y=1080
scene.render.resolution_percentage=100;scene.render.fps=30
scene.frame_start=7954;scene.frame_end=7994
mats=make_materials();actor=build_actor(mats);rig=actor['rig'];bowl=build_bowl(mats)
names=list(rig.data.bones.keys());index={n:i for i,n in enumerate(names)}
rest=np.array([np.array(rig.data.bones[n].matrix_local) for n in names])
parents=[index.get(rig.data.bones[n].parent.name,-1) if rig.data.bones[n].parent else -1 for n in names]
arrays={'rest_matrices':rest,'rest_inverse':np.linalg.inv(rest),
        'rest_heads':np.array([tuple(rig.data.bones[n].head_local) for n in names]),
        'rest_tails':np.array([tuple(rig.data.bones[n].tail_local) for n in names])}
metadata={'blender':bpy.app.version_string,'bone_names':names,'bone_parents':parents,
          'head_radius':.57,'arm_lengths':[.62,.49],'bowl_profile':PROFILE,
          'hand_objects':{},'no_local_render':True,'main_source_edited':False}
for side,suffix in [('l','L'),('r','R')]:
    ob=bpy.data.objects['GravityArmHand.'+suffix]
    ob.data.calc_loop_triangles()
    verts=np.array([tuple(v.co) for v in ob.data.vertices])
    weights=np.zeros((len(verts),len(names)))
    groups={g.name:[] for g in ob.vertex_groups if g.name.startswith('GravityPad')}
    for v in ob.data.vertices:
        for g in v.groups:
            n=ob.vertex_groups[g.group].name
            if n in index:weights[v.index,index[n]]=g.weight
            elif n in groups and g.weight>.25:groups[n].append(v.index)
    wrist=np.array(rig.data.bones['hand.'+suffix].head_local)
    basis=np.array(actor['hand_rest_bases'][side])
    local=(verts-wrist)@basis
    patch={}
    for digit in range(1,5):
        ids=np.array(groups['GravityPadFinger'+str(digit)],dtype=int)
        # Stable volar distal-pad patch; not the closest point reselected per frame.
        end_bone=index[f'finger{digit}.3.{suffix}']
        qualified=ids[weights[ids,end_bone]>.55]
        target_y=np.quantile(local[qualified,1],.48)
        chosen=sorted(qualified,key=lambda v:abs(local[v,1]-target_y))[:3]
        patch[str(digit)]=[int(i) for i in chosen]
    arrays['hand_'+side+'_vertices']=verts
    arrays['hand_'+side+'_weights']=weights
    arrays['hand_'+side+'_triangles']=np.array([tuple(p.vertices) for p in ob.data.loop_triangles])
    arrays['hand_'+side+'_basis']=basis
    arrays['hand_'+side+'_rest_wrist']=wrist
    metadata['hand_objects'][side]={'name':ob.name,'base_vertices':len(verts),
       'semantic_pad_vertices':groups,'stable_distal_patch_vertices':patch,
       'modifiers':[m.type for m in ob.modifiers]}
body=bpy.data.objects['GravityGoldBowlClosedShell'];body.data.calc_loop_triangles()
arrays['bowl_vertices']=np.array([tuple(v.co) for v in body.data.vertices])
arrays['bowl_triangles']=np.array([tuple(t.vertices) for t in body.data.loop_triangles])
states=[];bones_world=[];head_centres=[];baseline_hand=[];lights=[]
for frame in range(7954,7995):
    scene.frame_set(frame)
    s=cup_state(frame);rig.location=s['actor_transform']['translation']
    rig.rotation_euler=(0,0,s['actor_transform']['yaw_z'])
    set_pose(actor,frame,'cup',keyframe=True)
    rig.keyframe_insert(data_path='location',frame=frame)
    rig.keyframe_insert(data_path='rotation_euler',frame=frame)
    bowl['root'].location=s['bowl_position'];bowl['root'].rotation_euler=s['bowl_euler']
    bowl['root'].keyframe_insert(data_path='location',frame=frame)
    bowl['root'].keyframe_insert(data_path='rotation_euler',frame=frame)
    bpy.context.view_layer.update()
    bones_world.append(np.array([np.array(rig.matrix_world@rig.pose.bones[n].matrix) for n in names]))
    head_centres.append(tuple(actor['head'].matrix_world.translation))
    states.append(s);lights.append({'frame':frame,'source_time_state':emitter_positions(s)})
    # Verify the pure LBS representation against Blender before subdivision.
    sample={}
    for side,suffix in [('l','L'),('r','R')]:
        ob=bpy.data.objects['GravityArmHand.'+suffix]
        sub=next(m for m in ob.modifiers if m.type=='SUBSURF');sub.show_viewport=False
        bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
        ev=ob.evaluated_get(deps);mesh=ev.to_mesh()
        sample[side]=np.array([tuple(ev.matrix_world@v.co) for v in mesh.vertices])
        ev.to_mesh_clear();sub.show_viewport=True
    baseline_hand.append(sample)
arrays['baseline_bone_world']=np.array(bones_world)
arrays['head_centres']=np.array(head_centres)
for side in ('l','r'):
    arrays['baseline_hand_'+side+'_world']=np.array([r[side] for r in baseline_hand])
np.savez_compressed(ROOT/'anatomy_inputs.npz',**arrays)
(ROOT/'scene_inputs.json').write_text(json.dumps({'metadata':metadata,'states':states},indent=2)+'\n')
(ROOT/'source_time_lighting.json').write_text(json.dumps({'status':'OBSERVED_SOURCE_TIME_CONTROLS_FROZEN_NOT_LIGHTING_APPROVAL',
    'frame_scope':[7954,7994],'lighting_version':'gravity_cup_authored_npr_candidate_5',
    'policy':'Consume these frame-indexed controls unchanged during geometry solve; do not recompute from new bowl withdrawal.',
    'frames':lights},indent=2)+'\n')
scene.frame_set(7969)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'r06_anatomy.blend'),compress=True)
report={'status':'INPUT_EXPORT_ONLY_NO_VISUAL_OR_CONTACT_APPROVAL','elapsed_seconds':time.monotonic()-started,
    'blender':bpy.app.version_string,'bone_count':len(names),'bowl_vertices':len(arrays['bowl_vertices']),
    'hands':metadata['hand_objects'],'input_hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
        for p in ['anatomy_inputs.npz','scene_inputs.json','source_time_lighting.json','r06_anatomy.blend']},
    'local_render':False,'main_source_edits':False}
(ROOT/'export_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('hands',)},indent=2))
