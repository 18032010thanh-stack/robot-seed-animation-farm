"""Isolate contact/control causes using a fixed constructor, never render.

The word neutral is reserved for a fixed, valid anatomical control chart.
Native animated V1 grasp fitting remains explicitly labelled when present.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent;GRAVITY=HERE.parents[1]
sys.path.insert(0,str(GRAVITY))
from volumetric.character import build_actor
from volumetric.props import build_bowl
from volumetric.materials import make_materials
from volumetric.camera import make_camera,set_camera,projected_pixel
from volumetric.cup_stage import cup_state
from research.cup_construction_r10d import family
from research.cup_contact_reassessment_r10d.inspect_construction_stages import raw_geometry
from research.cup_contact_reassessment_r10d.inspect_native import enrich,check_pairs
from research.cup_bowl_r10.check_candidate import _geometry


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True)
    p.add_argument('--modes',default='')
    p.add_argument('--baseline-inputs')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080
    materials=make_materials();actor=build_actor(materials);bowl=build_bowl(materials);camera=make_camera(scene)
    for bone in actor['rig'].data.bones:
        if bone.name.startswith(('hand.','finger','thumb.')):bone.inherit_scale='NONE'
    family.apply_geometry(bowl,widen_foot=False);family.attach_head_relief(scene,actor)
    original_surface=family._surface_support;original_over=family._over_hand_support
    original_cage=family.build_connected_hand
    raw={};mode={};rows=[];input_rows=[];baseline_inputs={};valid_neutral=None
    if args.baseline_inputs:
        for row in json.loads(Path(args.baseline_inputs).read_text()):
            if row['mode']=='additional_contact_off':
                baseline_inputs[row['frame'],row['side']]=[Vector(p) for names,points,radius in row['specs'] for p in points]
    def cage(*positional,**kwargs):
        obj=original_cage(*positional,**kwargs)
        names={g.index:g.name for g in obj.vertex_groups}
        data={'points':[v.co.copy() for v in obj.data.vertices],
              'faces':[tuple(p.vertices) for p in obj.data.polygons],
              'weights':[{names[g.group]:g.weight for g in v.groups} for v in obj.data.vertices]}
        data['geo']=raw_geometry(data['points'],data['faces'],data['weights'],actor['rig'].matrix_world)
        raw[positional[4]]=data
        return obj
    family.build_connected_hand=cage

    def selective_surface(state,grasp,actor,bowl):
        _,counters=original_surface(state,grasp,actor,bowl)
        if not mode['depth']:
            state['contact_depth']=lambda point,radius,blend:Vector(point)
        camera_actor=state['camera_actor']
        def sweep(tree,point,frame,rx,rz,gap):
            direction=(camera_actor-point).normalized()
            offsets=[Vector()]+[frame.col[0]*(rx*math.cos(i*math.tau/8.))+
                frame.col[2]*(rz*math.sin(i*math.tau/8.)) for i in range(8)]
            correction=0.
            for offset in offsets:
                sample=point+offset
                hit,normal,index,distance=tree.ray_cast(sample+direction*1.5,-direction,3.)
                if hit is not None:correction=max(correction,(hit-sample).dot(direction)+gap)
            return point+direction*max(0.,correction),max(0.,correction)
        def support(point,frame,rx,rz,part):
            point=Vector(point)
            if part=='thumb' and not mode.get('thumb_support',True):return point
            if mode['bowl']:
                point,shift=sweep(state['bowl_contact_tree_actor'],point,frame,rx,rz,family.SURFACE_GAP)
                counters['max_ring_correction_m']=max(counters['max_ring_correction_m'],shift)
                counters['supported_rings']+=int(shift>0.)
            if mode['head']:
                point,shift=sweep(state['head_contact_tree_actor'],point,frame,rx,rz,.0045)
                counters['head_avoidance_max_m']=max(counters['head_avoidance_max_m'],shift)
                counters['head_avoidance_sections']+=int(shift>0.)
                if shift>.35:raise RuntimeError('Unchanged 350mm control support bound exceeded')
            return point
        return support,counters
    def selective_over(base,far,camera_actor):
        if mode['far']:return original_over(base,far,camera_actor)
        return base,{'supported_sections':0,'maximum_contact_layer_m':0.}
    family._surface_support=selective_surface;family._over_hand_support=selective_over
    policies=[
        ('additional_contact_off',dict(depth=False,bowl=False,head=False,far=False)),
        ('depth_only',dict(depth=True,bowl=False,head=False,far=False)),
        ('bowl_section_only',dict(depth=False,bowl=True,head=False,far=False)),
        ('head_section_only',dict(depth=False,bowl=False,head=True,far=False)),
        ('near_over_far_only',dict(depth=False,bowl=False,head=False,far=True)),
        ('depth_plus_bowl',dict(depth=True,bowl=True,head=False,far=False)),
        ('depth_plus_head',dict(depth=True,bowl=False,head=True,far=False)),
        ('depth_plus_near_far',dict(depth=True,bowl=False,head=False,far=True)),
        ('depth_bowl_head_without_near_far',dict(depth=True,bowl=True,head=True,far=False)),
        ('all_without_thumb_support',dict(depth=True,bowl=True,head=True,far=True,thumb_support=False)),
        ('all_controls_baseline',dict(depth=True,bowl=True,head=True,far=True)),
    ]
    if args.modes:
        requested=set(args.modes.split(','));policies=[(name,policy) for name,policy in policies if name in requested]
    for name,policy in policies:
        mode.clear();mode.update(policy)
        for frame in (7962,7969,7975):
            scene.frame_set(frame);set_camera(camera,frame,'cup')
            pose=family._apply_pose(actor,bowl,frame,keyframe=False)
            design=pose['design']
            for side in ('l','r'):family._desired_skin(actor,side,design)
            geos={s:data['geo'] for s,data in raw.items()}
            head=enrich(actor['head'],_geometry(actor['head']));prop=enrich(bowl['body'],_geometry(bowl['body']))
            row={'mode':name,'frame':frame,'controls':dict(mode),
                'raw_self':{s:check_pairs(g,g,same=True,scene=scene) for s,g in geos.items()},
                'raw_inter_hand':check_pairs(geos['L'],geos['R'],scene=scene),
                'raw_hand_head':{s:check_pairs(g,head,scene=scene) for s,g in geos.items()},
                'raw_hand_bowl':{s:check_pairs(g,prop,scene=scene) for s,g in geos.items()},
                'hand_input_metrics':{}}
            for side,h in design['hands'].items():
                basis=h['basis'];inv=basis.transposed();wrist=h['wrist']
                roots=[inv@(Vector(spec[1][0])-wrist) for spec in h['specs'][:4]]
                points=[Vector(p) for spec in h['specs'] for p in spec[1]]
                if name=='additional_contact_off':baseline_inputs[frame,side]=[p.copy() for p in points]
                base=baseline_inputs[frame,side]
                deltas=[a-b for a,b in zip(points,base)];mean=sum(deltas,Vector())/len(deltas)
                elbow_angle=math.degrees((h['elbow']-h['shoulder']).angle(h['wrist']-h['elbow']))
                thumb_local=[inv@(Vector(p)-wrist) for p in h['specs'][4][1]]
                row['hand_input_metrics'][side]={'root_y_range_m':[min(p.y for p in roots),max(p.y for p in roots)],
                    'root_z_range_m':[min(p.z for p in roots),max(p.z for p in roots)],
                    'elbow_path_turn_degrees':elbow_angle,'mean_control_translation_m':tuple(mean),
                    'maximum_nonrigid_control_delta_m':max((d-mean).length for d in deltas),
                    'thumb_local_points_m':[tuple(p) for p in thumb_local]}
                input_rows.append({'mode':name,'frame':frame,'side':side,
                    'basis':[list(r) for r in basis],'wrist':tuple(wrist),'elbow':tuple(h['elbow']),
                    'shoulder':tuple(h['shoulder']),
                    'specs':[(names,[tuple(p) for p in pts],radius) for names,pts,radius in h['specs']]})
            rows.append(row)
            if name=='all_controls_baseline' and frame==7969:
                valid_neutral={s:{k:v for k,v in d.items() if k!='geo'} for s,d in raw.items()}
            print('CONTROL_ABLATION',name,frame,json.dumps({
                'self':{s:g['proper_crossing_pairs'] for s,g in row['raw_self'].items()},
                'inter':row['raw_inter_hand']['proper_crossing_pairs'],
                'head':{s:g['proper_crossing_pairs'] for s,g in row['raw_hand_head'].items()},
                'bowl':{s:g['proper_crossing_pairs'] for s,g in row['raw_hand_bowl'].items()}}),flush=True)
    neutral=[]
    for frame in (range(7954,7995) if valid_neutral is not None else ()):
        stage=cup_state(frame)
        matrix=Matrix.Translation(Vector(stage['actor_offset']))@Matrix.Rotation(stage['actor_yaw'],4,'Z')
        row={'frame':frame,'self':{}}
        for side,d in valid_neutral.items():
            geo=raw_geometry(d['points'],d['faces'],d['weights'],matrix)
            row['self'][side]=check_pairs(geo,geo,same=True)['proper_crossing_pairs']
        neutral.append(row)
    result={'status':'CAUSAL_ABLATION_FIXED_CONSTRUCTOR_NOT_GEOMETRY_PROMOTION',
        'constructor_sha256':hashlib.sha256((HERE/'profile.py').read_bytes()).hexdigest(),
        'family_sha256':hashlib.sha256((HERE/'family.py').read_bytes()).hexdigest(),
        'rows':rows,'neutral_41_rigid_anatomy_invariance':neutral,
        'neutral_definition':'One valid fixed anatomical arm/hand control chart from F7969, with only the original 41 actor root rigid transforms. Native animated wrist, finger fitting and local contact deformations are disabled for this invariant test.',
        'animated_baseline_definition':'additional_contact_off retains native V1 wrist/grip fitting and current source-posed hand anatomy; it is not called a neutral bind pose.',
        'measurement_scope':'raw shared closed cage triangles; no distance-sign proxy; adjacency excluded; coplanar candidates separate',
        'bounds_changed':False,'bowl_scale_changed':False,'source_anchors_changed':False,
        'native_pose_inputs_saved':'control_inputs.json','local_render_calls':0,
        'G1':False,'G2':False,'G3':False}
    (out/'causal_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    (out/'control_inputs.json').write_text(json.dumps(input_rows,indent=2)+'\n')
    print('NEUTRAL_INVARIANCE',len(neutral),sum(sum(r['self'].values()) for r in neutral),flush=True)


if __name__=='__main__':main()
