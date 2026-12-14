"""Native frame coverage, exact replay and limited temporal visibility probes.

These checks do not grant a contact or rendered-motion approval. The actual
rig/contact failures remain inherited; rays are finite camera diagnostics.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from research.cup_r11_sequence import entry as base, tracks
from research.cup_r12_layers import diagnostic as old_diagnostic
from . import motion


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def points(mesh):
    result=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',result)
    return result.reshape(-1,3)


def evaluated(obj):
    item=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=item.to_mesh()
    local=points(mesh);faces=[tuple(p.vertices) for p in mesh.polygons]
    matrix=np.asarray(item.matrix_world,dtype=np.float64)
    world=local.astype(np.float64)@matrix[:3,:3].T+matrix[:3,3]
    result={'coordinates_sha256':hashlib.sha256(local.tobytes()).hexdigest(),
        'topology_sha256':digest(faces),'vertices':len(local),'faces':len(faces),
        'matrix_world':matrix.tolist(),'hide_render':bool(obj.hide_render),
        'visible_camera':bool(obj.visible_camera),'hide_viewport':bool(obj.hide_viewport)}
    item.to_mesh_clear()
    return result,world,faces


def project(scene,world):
    inverse=np.asarray(scene.camera.matrix_world.inverted(),dtype=np.float64)
    local=np.asarray(world)@inverse[:3,:3].T+inverse[:3,3]
    depth=-local[:,2];focal=1920.*scene.camera.data.lens/scene.camera.data.sensor_width
    with np.errstate(divide='raise',invalid='raise'):
        xy=np.c_[960.+local[:,0]*focal/depth,540.-local[:,1]*focal/depth]
    return xy,depth


def selected_protected(scene,art_names):
    physical={'GravityHeadVolume','GravityGoldBowlClosedShell','GravityArmHand.L','GravityArmHand.R'}
    garment={o.name for o in scene.objects if o.get('gravity_garment_version')}
    result=[]
    live={o for component in bpy.data.scenes for o in component.objects}
    for obj in live:
        if obj.name in art_names or obj.type not in {'MESH','CURVE'}:continue
        face=obj.get('gravity_face_state_group') is not None
        keep=(obj.name in physical or obj.name in garment
              or obj.get('gravity_outline_source') in physical|garment
              or (face and not obj.hide_render)
              or (obj.get('gravity_fx_version') and not obj.hide_render))
        if keep:result.append(obj)
    return sorted(result,key=lambda o:o.name)


def animated_owners():
    owners={}
    live={o for scene in bpy.data.scenes for o in scene.objects}
    data={o.data for o in live if o.data is not None}
    families={'objects':live,
        'shape_keys':{d.shape_keys for d in data if hasattr(d,'shape_keys') and d.shape_keys is not None},
        'materials':{m for d in data if hasattr(d,'materials') for m in d.materials if m},
        'lights':{o.data for o in live if o.type=='LIGHT'},
        'cameras':{o.data for o in live if o.type=='CAMERA'},
        'worlds':{s.world for s in bpy.data.scenes if s.world is not None}}
    for family,items in families.items():
        for obj in items:
            if obj.animation_data and obj.animation_data.action:
                owners[family+'/'+obj.name]=obj
            tree=getattr(obj,'node_tree',None)
            if tree and tree.animation_data and tree.animation_data.action:
                owners[family+'/'+obj.name+'/node_tree']=tree
    return owners


def allowed_art_owners(state):
    return {'objects/'+o.name for o in state['objects']}|{
        'shape_keys/'+o.data.shape_keys.name for o in state['objects']}


def retained_animation_digest(state):
    excluded=allowed_art_owners(state);rows={}
    for name,owner in animated_owners().items():
        if name in excluded:continue
        action=owner.animation_data.action
        rows[name]=[(c.data_path,c.array_index,c.extrapolation,
            [(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation,
              k.handle_left_type,k.handle_right_type) for k in c.keyframe_points]) for c in action.fcurves]
    return {'sha256':digest(rows),'animated_owners':len(rows)}


def animated_values(state):
    excluded=allowed_art_owners(state);rows={}
    for name,owner in animated_owners().items():
        if name in excluded:continue
        values={}
        for curve in owner.animation_data.action.fcurves:
            value=owner.path_resolve(curve.data_path)
            if hasattr(value,'__len__'):value=value[curve.array_index]
            values[curve.data_path+'/'+str(curve.array_index)]=value
        rows[name]=values
    return digest(rows)


def protected_frame(scene,state):
    rows={o.name:evaluated(o)[0] for o in selected_protected(scene,{o.name for o in state['objects']})}
    rig=state['rig'];camera=scene.camera
    record={'objects':rows,'bones':{b.name:[list(r) for r in b.matrix] for b in rig.pose.bones},
        'rig_world':[list(r) for r in rig.matrix_world], 'camera_world':[list(r) for r in camera.matrix_world],
        'lens':camera.data.lens,'camera_shift':[camera.data.shift_x,camera.data.shift_y],
        'face_groups':sorted({o.get('gravity_face_state_group') for o in scene.objects
            if o.get('gravity_face_state_group') and not o.hide_render}),
        'animated_values_sha256':animated_values(state),
        'component_frames':{s.name:s.frame_current for s in bpy.data.scenes}}
    return {'sha256':digest(record),'objects':len(rows),'face_groups':record['face_groups'],
        'component_frames':record['component_frames']}


def art_fingerprint(scene,state):
    return {o.name:evaluated(o)[0] for o in state['objects']}


def existing_canary_key_hashes(state):
    rows={}
    for obj in state['objects']:
        rows[obj.name]={}
        for frame in motion.CANARIES:
            key=obj.data.shape_keys.key_blocks[f'POSE_CUP_R12_LAYERS_F{frame:06d}']
            array=np.empty(len(key.data)*3,dtype=np.float32);key.data.foreach_get('co',array)
            rows[obj.name][str(frame)]=hashlib.sha256(array.tobytes()).hexdigest()
    return rows


def coverage(scene,state,frame,subframe=0.):
    for component in bpy.data.scenes:component.frame_set(frame,subframe=subframe)
    bpy.context.view_layer.update();rows=[]
    for obj in state['objects']:
        values=[k.value for k in obj.data.shape_keys.key_blocks if k.name!='Basis']
        rows.append({'object':obj.name,'corrective_sum':sum(values),
            'active_correctives':sum(abs(v)>1e-7 for v in values),
            'visible':not obj.hide_render,'domain':obj['gravity_art_domain']})
    return {'frame':frame+subframe,'minimum_corrective_sum':min(x['corrective_sum'] for x in rows),
        'maximum_corrective_sum':max(x['corrective_sum'] for x in rows),
        'basis_only_objects':sum(abs(x['corrective_sum'])<1e-7 for x in rows),
        'visible_basis_only_objects':sum(x['visible'] and abs(x['corrective_sum'])<1e-7 for x in rows),
        'visible_domains':dict(Counter(x['domain'] for x in rows if x['visible']))}


def opaque(obj):
    for material in obj.data.materials:
        if material is None or not material.use_nodes:return False
        mixes=[n for n in material.node_tree.nodes if n.bl_idname=='ShaderNodeMixShader']
        if len(mixes)!=1:return False
        factor=mixes[0].inputs[0]
        if factor.is_linked:
            node=factor.links[0].from_node
            if node.bl_idname!='ShaderNodeValToRGB' or any(e.color[3]<.99999 for e in node.color_ramp.elements):return False
        elif float(factor.default_value)<.99999:return False
    return True


def moving_queries(frame):
    rows=[];domains={'neck':'body','forearm':'arm_l','near_shoulder':'arm_r'}
    for index,(region,x,y) in enumerate(old_diagnostic.QUERIES):
        domain=domains[region]
        if not tracks.visible(domain,frame):continue
        xy=tracks.positions(tracks.prepare(domain,np.array([[x*.5,y*.5]])),frame)[0]*2.
        rows.append({'id':region+'/'+str(index),'domain':domain,'pixel':xy.tolist()})
    for side in ('l','r'):
        domain='hook_l' if side=='l' and frame<7969 else 'hand_'+side
        if not tracks.visible(domain,frame):continue
        if domain=='hook_l':canonical=np.array([(x,y) for x in (8,26,44) for y in (10,22)],dtype=float)
        else:
            origin=np.array((449.,333.) if side=='l' else (503.,334.));scale=1. if side=='l' else 1.03
            canonical=np.array([(x,y) for x in (10,26,42) for y in (12,42,70)],dtype=float)*scale+origin
        for index,xy in enumerate(tracks.positions(tracks.prepare(domain,canonical),frame)*2.):
            rows.append({'id':domain+'/'+str(index),'domain':domain,'pixel':xy.tolist()})
    return rows


def frame_diagnostic(scene,state,frame):
    base.scene_frame(frame);art={};trees=[];projection=[];domains={}
    for obj in state['objects']:
        record,world,faces=evaluated(obj);art[obj.name]=record
        if obj.hide_render:continue
        xy,depth=project(scene,world)
        expected=tracks.positions(state['templates'][obj.name],frame)*2.
        if not np.isfinite(xy).all() or np.any(depth<=0):raise RuntimeError('Nonfinite or behind-camera native art')
        error=np.linalg.norm(xy-expected,axis=1)
        projection.append({'object':obj.name,'domain':obj['gravity_art_domain'],
            'maximum_authored_projection_error_px':float(error.max()),'minimum_camera_depth_m':float(depth.min())})
        domain=obj['gravity_art_domain'];domains.setdefault(domain,[]).append(xy)
        trees.append({'object':obj.name,'domain':domain,'order':int(obj['canvas_order']),
            'opaque':opaque(obj),'tree':BVHTree.FromPolygons([Vector(p) for p in world],faces)})
    for name,domain in (('GravityHeadVolume','head'),('GravityGoldBowlClosedShell','bowl')):
        record,world,faces=evaluated(bpy.data.objects[name])
        trees.append({'object':name,'domain':domain,'order':None,'opaque':True,
            'tree':BVHTree.FromPolygons([Vector(p) for p in world],faces)})
    camera=scene.camera;origin=camera.matrix_world.translation
    rotation=camera.matrix_world.to_quaternion()
    right,up,forward=(rotation@Vector(v) for v in ((1,0,0),(0,1,0),(0,0,-1)))
    focal=1920.*camera.data.lens/camera.data.sensor_width;ray_rows=[];inversions=[]
    for query in moving_queries(frame):
        x,y=query['pixel'];direction=(forward+right*((x-960.)/focal)+up*((540.-y)/focal)).normalized()
        hits=[]
        for item in trees:
            hit,normal,face,distance=item['tree'].ray_cast(origin,direction,20.)
            if hit is not None:hits.append({k:v for k,v in item.items() if k!='tree'}|{'distance_m':distance})
        hits.sort(key=lambda h:h['distance_m'])
        for i,a in enumerate(hits):
            for b in hits[i+1:]:
                if a['domain']==b['domain'] and a['order'] is not None and a['order']<b['order']:
                    inversions.append({'probe':query['id'],'domain':a['domain'],
                        'front_order':a['order'],'behind_order':b['order'],
                        'depth_reversal_m':b['distance_m']-a['distance_m']})
        opaque_hits=[h for h in hits if h['opaque']]
        ray_rows.append(dict(query,first_opaque=opaque_hits[0] if opaque_hits else None,
            first_two_opaque_gap_m=(opaque_hits[1]['distance_m']-opaque_hits[0]['distance_m']) if len(opaque_hits)>1 else None,
            opaque_domains=[h['domain'] for h in opaque_hits]))
    bowl_tree=next(t['tree'] for t in trees if t['domain']=='bowl')
    rig=state['rig'];contacts={}
    for side in ('L','R'):
        names=[f'hand.{side}',*[f'finger{i}.3.{side}' for i in range(1,5)],f'thumb.3.{side}']
        for name in names:
            bone=rig.pose.bones.get(name)
            if bone is None:continue
            point=rig.matrix_world@(bone.head if name.startswith('hand.') else bone.tail)
            nearest,normal,index,distance=bowl_tree.find_nearest(point)
            contacts[name]={'world':list(point),'pixel':project(scene,np.array([point]))[0][0].tolist(),
                'bone_marker_to_bowl_surface_m':distance}
    lengths={b.name:abs((b.tail-b.head).length-rig.data.bones[b.name].length) for b in rig.pose.bones}
    garment=[]
    for obj in selected_protected(scene,{o.name for o in state['objects']}):
        if obj.get('gravity_garment_version') and obj.type=='MESH':
            keys=obj.data.shape_keys
            garment.append({'object':obj.name,'visible_camera':bool(obj.visible_camera),
                'authored_correctives':len(keys.key_blocks)-1 if keys else 0,
                'evaluated_corrective_sum':sum(k.value for k in keys.key_blocks if k.name!='Basis') if keys else None})
    bounds={d:[*np.concatenate(v).min(axis=0).tolist(),*np.concatenate(v).max(axis=0).tolist()] for d,v in domains.items()}
    head_world=np.array([bpy.data.objects['GravityHeadVolume'].matrix_world.translation])
    bowl_world=np.array([bpy.data.objects['GravityGoldBowlClosedShell'].matrix_world.translation])
    return {'frame':frame,'art_sha256':digest(art),'protected':protected_frame(scene,state),
        'art_objects':art,'projection':projection,'domain_bounds_px':bounds,
        'maximum_authored_projection_error_px':max(x['maximum_authored_projection_error_px'] for x in projection),
        'head_center_px':project(scene,head_world)[0][0].tolist(),
        'bowl_origin_px':project(scene,bowl_world)[0][0].tolist(),
        'max_bone_length_difference_from_rest_m':max(lengths.values()),
        'marker_to_bowl_diagnostic':contacts,'native_garment':garment,
        'same_domain_layer_inversions':inversions,'camera_owner_probes':ray_rows,
        'physical_contact_pass':False,'G1':False,'G2':False,'G3':False}


def temporal_summary(rows):
    events=[];steps=[]
    for a,b in zip(rows,rows[1:]):
        qa={q['id']:q for q in a['camera_owner_probes']};qb={q['id']:q for q in b['camera_owner_probes']}
        changes=[]
        for name in sorted(set(qa)&set(qb)):
            da=qa[name]['first_opaque'];db=qb[name]['first_opaque']
            da=da['domain'] if da else None;db=db['domain'] if db else None
            if da!=db:changes.append({'probe':name,'from':da,'to':db,'pixel':qb[name]['pixel']})
        if changes:events.append({'from_frame':a['frame'],'to_frame':b['frame'],'changes':changes})
        steps.append({'from_frame':a['frame'],'to_frame':b['frame'],
            'head_step_px':math.dist(a['head_center_px'],b['head_center_px']),
            'bowl_step_px':math.dist(a['bowl_origin_px'],b['bowl_origin_px']),
            'maximum_marker_step_px':max(math.dist(a['marker_to_bowl_diagnostic'][n]['pixel'],v['pixel'])
                for n,v in b['marker_to_bowl_diagnostic'].items())})
    return {'frames':len(rows),'owner_transition_events':events,'motion_steps':steps,
        'maximum_head_step_px':max(x['head_step_px'] for x in steps),
        'maximum_bowl_step_px':max(x['bowl_step_px'] for x in steps),
        'maximum_bone_marker_step_px':max(x['maximum_marker_step_px'] for x in steps),
        'layer_inversion_frames':[r['frame'] for r in rows if r['same_domain_layer_inversions']],
        'camera_probe_scope':'Tracked47 R12 neck/forearm/shoulder rays plus visible hand/hook interior probes; finite sampling, not a whole-surface ownership proof.',
        'contact_scope':'Distances from actual skeletal markers to actual bowl surface only. They are not fingertip pad contact, signed clearance or an intersection pass.',
        'visual_motion_pass':False,'physical_contact_pass':False,'G1':False,'G2':False,'G3':False}
