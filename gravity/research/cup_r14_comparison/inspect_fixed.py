"""Recreate frozen R14 targets once and inspect them without changing design.

The saved R12/R14 input sources are immutable. This is deliberately separate
from the rejected R14 production entry and retains its clearance failure.
"""
from __future__ import annotations
import argparse,hashlib,json,sys
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]
import bpy,numpy as np
from mathutils import Vector
from research.cup_r14_support import support,validation,entry as rejected
from research.cup_r12_layers import entry as r12,diagnostic as layers
from research.cup_r11_sequence import entry as base
from research.cup_r11_cached import entry as cached
from research.cup_7975_canary_r10e import entry as frozen
from research.cup_construction_r13_review import inspect_saved as shared

R14_SOURCE='9521aa08121b6c8fd9e4bc8e04ff8a6447621d7a34469a9a946194ce4f6cceb0'


def witnesses(scene):
    arms=validation.arms(scene)
    obstacles={key:validation.geo(bpy.data.objects[name]) for key,name in (
        ('head','GravityHeadVolume'),('bowl','GravityGoldBowlClosedShell'))}
    rows=[]
    for side,arm in arms.items():
        for name,obstacle in obstacles.items():
            for i,j in arm['tree'].overlap(obstacle['tree']):
                points,coplanar=validation.triangle_crossings(
                    [arm['points'][v] for v in arm['triangles'][i]],
                    [obstacle['points'][v] for v in obstacle['triangles'][j]])
                if points:
                    world=Vector(tuple(sum(p[k] for p in points)/len(points) for k in range(3)))
                    rows.append({'pair':'arm_'+side+'/'+name,'pixel':shared.pixel(scene,world),
                                 'world':list(world),'triangles':[i,j]})
    return rows


def ray_hits(camera,supports,xy):
    x,y=xy
    origin=Vector(camera['origin'])
    ray=Vector(camera['forward']+camera['right']*((x-960.)/camera['focal'])
               +camera['up']*((540.-y)/camera['focal'])).normalized()
    rows=[]
    for obj in supports:
        point,normal,index,distance=obj['tree'].ray_cast(origin,ray,20.)
        if point is not None:
            rows.append({'domain':obj['domain'],'object':obj['object'],'distance_m':distance})
    return sorted(rows,key=lambda r:r['distance_m'])


def ownership_comparison(scene,old_supports,new_supports,frame_plan,old_witness,new_witness):
    # Query a regular pixel grid plus both sides of every old/new obstacle
    # crossing. The grid is not an image or an authoring/masking input.
    pixels=np.concatenate([r['pixels'] for r in frame_plan['objects'].values()])
    lo=np.maximum(np.floor(pixels.min(axis=0)).astype(int),[0,0])
    hi=np.minimum(np.ceil(pixels.max(axis=0)).astype(int),[1919,1079])
    queries={(float(x)+.5,float(y)+.5) for x in range(int(lo[0]),int(hi[0])+1,4)
             for y in range(int(lo[1]),int(hi[1])+1,4)}
    for row in old_witness+new_witness:
        x,y=row['pixel']
        for dx in (-2.,-1.,0.,1.,2.):
            for dy in (-2.,-1.,0.,1.,2.):
                queries.add((x+dx,y+dy))
    differences=[];counts=Counter();ambiguous=[]
    for xy in sorted(queries):
        old=ray_hits(frame_plan['camera'],old_supports,xy)
        new=ray_hits(frame_plan['camera'],new_supports,xy)
        old_domain=old[0]['domain'] if old else None
        new_domain=new[0]['domain'] if new else None
        counts[str(old_domain)+' -> '+str(new_domain)]+=1
        if old_domain==new_domain:continue
        old_gap=old[1]['distance_m']-old[0]['distance_m'] if len(old)>1 else None
        new_gap=new[1]['distance_m']-new[0]['distance_m'] if len(new)>1 else None
        row={'pixel':list(xy),'before':old[:4],'after':new[:4],
             'old_first_two_gap_m':old_gap,'new_first_two_gap_m':new_gap}
        # Do not discard near-coincident probes: retain them separately for
        # source review; they do not silently become a passing ownership test.
        if ((old_gap is not None and old_gap<5.e-6) or
            (new_gap is not None and new_gap<5.e-6)):
            ambiguous.append(row)
        else:differences.append(row)
    return {'query_count':len(queries),'grid_step_px':4,'transition_counts':dict(counts),
        'unambiguous_domain_changes':differences,'near_coincident_domain_changes':ambiguous,
        'scope':'First opaque native art/head/bowl hit. Transparent layers, shaders and secondary rays excluded.'}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--r12',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    sid,files,_,_=rejected.source_identity()
    if sid!=R14_SOURCE:raise RuntimeError('Rejected R14 source was changed')
    runtime=cached.runtime_identity()
    scene=r12.open_candidate(args.r12,rejected.R12_SOURCE)
    names=rejected.identity(scene)
    rig=bpy.data.objects[names['rig']]
    actor={'rig':rig,'head':bpy.data.objects['GravityHeadVolume']}
    bowl={'body':bpy.data.objects['GravityGoldBowlClosedShell']}
    modified={o.name for o in support.owned(scene)}
    retained=sorted(o.name for o in rejected.art_objects(scene) if o.name not in modified)
    baseline={}
    for frame in support.KEYS:
        base.scene_frame(frame)
        obstacles={k:shared.geometry(bpy.data.objects[n]) for k,n in (
            ('head','GravityHeadVolume'),('bowl','GravityGoldBowlClosedShell'))}
        baseline[frame]={'protected':frozen.capture(scene,actor,bowl),
            'retained_hash':rejected.retained_geometry_signature(retained),'flags':validation.flags(),
            'contacts':validation.contacts(scene),'owners':validation.ownership(scene,frame),
            'witnesses':witnesses(scene),'supports':shared.camera_supports(scene),
            'hand_head_bowl_clearance':shared.art_contact(scene,obstacles)}
    computed=support.plan(scene)
    application=[support.apply(scene,computed,frame) for frame in support.KEYS]
    report={'status':'FROZEN_TARGET_COMPARISON_RETAINING_FAILED_ORIGINAL_GATE',
        'rejected_source_sha256':sid,'r12_scene_sha256':cached.sha(args.r12),'runtime':runtime,
        'comparison_source_sha256':cached.sha(Path(__file__)),
        'comparison_helper_sha256':cached.sha(GRAVITY/'research/cup_construction_r13_review/inspect_saved.py'),
        'computed_support_separation':computed['separation'],'support_frames':computed['summaries'],
        'application':application,'frames':[],'original_clearance_gate_pass':False,
        'saved_input_scene_mutations':0,'target_design_changes':0,'source_image_inputs':0,
        'local_render_calls':0,'G1':False,'G2':False,'G3':False}
    for frame in support.KEYS:
        base.scene_frame(frame);old=baseline[frame]
        protected=frozen.compare(old['protected'],frozen.capture(scene,actor,bowl))
        if rejected.retained_geometry_signature(retained)!=old['retained_hash'] or validation.flags()!=old['flags']:
            raise RuntimeError('Retained art or visibility changed')
        new_witness=witnesses(scene)
        new_supports=shared.camera_supports(scene)
        obstacles={k:shared.geometry(bpy.data.objects[n]) for k,n in (
            ('head','GravityHeadVolume'),('bowl','GravityGoldBowlClosedShell'))}
        row={'frame':frame,'before_contacts':old['contacts'],'after_contacts':validation.contacts(scene),
            'before_arm_owners':old['owners'],'after_arm_owners':validation.ownership(scene,frame),
            'before_obstacle_witnesses':old['witnesses'],'after_obstacle_witnesses':new_witness,
            'head_bowl_vertex_precedence':validation.obstacle_order(scene,computed['frames'][frame]),
            'first_hit_comparison':ownership_comparison(scene,old['supports'],new_supports,
                computed['frames'][frame],old['witnesses'],new_witness),
            'before_hand_head_bowl_clearance':old['hand_head_bowl_clearance'],
            'after_hand_head_bowl_clearance':shared.art_contact(scene,obstacles),
            'protected_native':protected,'retained_44_geometry_sha256':old['retained_hash'],
            'all_visibility_ray_flags_sha256':old['flags']}
        report['frames'].append(row)
        # Persist each completed row so a later diagnostic failure cannot erase evidence.
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(report,indent=2)+'\n')
        changes=row['first_hit_comparison']['unambiguous_domain_changes']
        other=[r for r in changes if {r['before'][0]['domain'] if r['before'] else None,
            r['after'][0]['domain'] if r['after'] else None}!={'arm_l','arm_r'}]
        print('FROZEN_R14_COMPARISON',json.dumps({'frame':frame,'contacts':row['after_contacts'],
            'hand_clearance':row['after_hand_head_bowl_clearance']['proper_crossing_pairs'],
            'first_hit_domain_changes':len(changes),'non_arm_pair_owner_changes':len(other),
            'near_coincident_changes':len(row['first_hit_comparison']['near_coincident_domain_changes']),
            'obstacle_vertex_precedence':row['head_bowl_vertex_precedence']['obstacles']}),flush=True)
    base.scene_frame(7975)
    report['inherited_47_point_layer_regression']=layers.inspect(scene,rejected.art_objects(scene))
    report['completed_frames']=list(support.KEYS)
    report['source_visible_owner_review']='PENDING_EXACT_SOURCE_REVIEW'
    args.out.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
