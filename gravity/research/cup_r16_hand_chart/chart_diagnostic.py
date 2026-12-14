"""Actual evaluated crease, skin closure, support and inherited crossing checks.

These are native construction diagnostics. No image quality or contact gate is
inferred from matching the authored chart. The existing double-precision proper
crossing predicate and its original epsilon are reused without modification.
"""
from __future__ import annotations
from collections import Counter
import math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from research.cup_construction_r13_review import inspect_saved as shared
from . import hands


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


def world_vertices(obj):
    evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
    result=[evaluated.matrix_world@v.co for v in mesh.vertices]
    faces=[tuple(p.vertices) for p in mesh.polygons]
    evaluated.to_mesh_clear();return result,faces


def features(scene,state,frame):
    crease_rows=[];closure_rows=[];outline_rows=[];orientation=[]
    origin=scene.camera.matrix_world.translation
    for side in ('l','r'):
        if side=='l' and frame<7969:continue
        target=hands.target_creases(side,frame)
        for item in sorted(state['crease_vertices'][side],key=lambda v:v['digit']):
            obj=bpy.data.objects[item['object']];points,_=world_vertices(obj)
            actual=shared.pixel(scene,points[item['index']]);digit=item['digit']
            crease_rows.append({'side':side,'digit_order':digit,'actual_native_line_edge_px':actual,
                'authored_visible_crease_centre_px':target[digit].tolist(),
                'edge_to_authored_centre_error_px':math.dist(actual,target[digit]),
                'observed':hands.CHART[str(frame)][side]['observed'][digit],
                'sigma_px':hands.CHART[str(frame)][side]['sigma_px'][digit]})
        sleeve=bpy.data.objects[state['sleeve_objects'][side]];sleeve_geo=shared.geometry(sleeve)
        if not opaque(sleeve):raise RuntimeError('Skin underlap owner is not an opaque native forearm fill')
        for kind in ('closure','outline'):
            if kind=='closure':
                handle=state['tail_vertices'][side];obj=bpy.data.objects[handle['object']];ids=handle['indices']
            else:
                obj=next(o for o in scene.objects if o.get('gravity_r16_owner')==hands.VERSION
                         and o.get('gravity_art_domain')=='hand_'+side and o.get('gravity_r16_part')=='open_outer_outline')
                ids=np.flatnonzero(state['uv'][obj.name][:,1]>=92.).tolist()
            points,_=world_vertices(obj);rows=[];seen=set()
            for index in ids:
                p=points[index];key=tuple(round(float(v),7) for v in p)
                if key in seen:continue
                seen.add(key);ray=p-origin;distance=ray.length;ray.normalize()
                hit,normal,face,hit_distance=sleeve_geo['tree'].ray_cast(origin,ray,20.)
                gap=None if hit is None else float(distance-hit_distance)
                rows.append({'pixel':shared.pixel(scene,p),'own_sleeve_hit':hit is not None,
                             'sleeve_in_front_gap_m':gap,'covered':hit is not None and gap>.0003})
            result={'side':side,'tested_unique_native_vertices':len(rows),
                    'uncovered_vertices':sum(not row['covered'] for row in rows),
                    'minimum_sleeve_front_gap_m':min((row['sleeve_in_front_gap_m'] for row in rows if row['sleeve_in_front_gap_m'] is not None),default=None),
                    'owner_object':sleeve.name,'rows':rows}
            (closure_rows if kind=='closure' else outline_rows).append(result)
        fill=bpy.data.objects[state['tail_vertices'][side]['object']]
        points,faces=world_vertices(fill);uv=state['uv'][fill.name]
        projected=np.array([shared.pixel(scene,p) for p in points])
        flipped=[];tiny=0
        for index,ids in enumerate(faces):
            if len(ids)!=3:raise RuntimeError('Native hand fill is no longer triangulated')
            a,b,c=uv[list(ids)];p,q,r=projected[list(ids)]
            reference=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            actual=(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(reference)<1e-8 or abs(actual)<1e-6:tiny+=1
            elif reference*actual<0:flipped.append({'triangle':index,'projected_centre_px':projected[list(ids)].mean(axis=0).tolist(),'signed_area_product':float(reference*actual)})
        orientation.append({'side':side,'triangles':len(faces),'flipped_triangles':len(flipped),
                            'tiny_triangles_not_counted':tiny,'examples':flipped[:8]})
    return {'frame':frame,'creases':crease_rows,'skin_closure':closure_rows,'open_outline_ends':outline_rows,
            'fill_chart_orientation':orientation,'maximum_crease_edge_error_px':max((r['edge_to_authored_centre_error_px'] for r in crease_rows),default=0.),
            'uncovered_skin_closure_vertices':sum(r['uncovered_vertices'] for r in closure_rows),
            'uncovered_outer_outline_end_vertices':sum(r['uncovered_vertices'] for r in outline_rows),
            'flipped_fill_triangles':sum(r['flipped_triangles'] for r in orientation),
            'independent_visual_or_physical_contact_pass':False}


def combined(scene,side):
    domains={'arm_'+side,'hand_'+side}
    if side=='l':domains.add('hook_l')
    points=[];triangles=[];owners=[]
    for obj in scene.objects:
        if obj.hide_render or not obj.visible_camera or obj.get('gravity_art_domain') not in domains:continue
        geo=shared.geometry(obj);offset=len(points);points.extend(geo['points'])
        for face in geo['triangles']:
            triangles.append(tuple(index+offset for index in face))
            owners.append({'object':obj.name,'domain':obj['gravity_art_domain'],'opaque':opaque(obj)})
    return {'points':points,'triangles':triangles,'owners':owners,
            'tree':BVHTree.FromPolygons(points,triangles,all_triangles=True)}


def crossing_diagnostic(scene):
    left,right=combined(scene,'l'),combined(scene,'r');counts=Counter();opaque_counts=Counter();witnesses=[]
    coincident=0
    for i,j in left['tree'].overlap(right['tree']):
        hits,coincidence=shared.triangle_crossings([left['points'][v] for v in left['triangles'][i]],
                                                 [right['points'][v] for v in right['triangles'][j]])
        coincident+=int(coincidence)
        if not hits:continue
        a,b=left['owners'][i],right['owners'][j];pair=a['domain']+'/'+b['domain'];counts[pair]+=1
        if a['opaque'] and b['opaque']:opaque_counts[pair]+=1
        p=Vector(tuple(sum(v[k] for v in hits)/len(hits) for k in range(3)))
        witnesses.append({'world':list(p),'pixel':shared.pixel(scene,p),'regions':[a['domain'],b['domain']],
                          'objects':[a['object'],b['object']],'opaque':[a['opaque'],b['opaque']]})
    obstacles={key:shared.geometry(bpy.data.objects[name]) for key,name in (
        ('head','GravityHeadVolume'),('bowl','GravityGoldBowlClosedShell'))}
    contact=shared.art_contact(scene,obstacles)
    obstacle_counts=Counter()
    for row in contact['rows']:obstacle_counts[row['other']]+=row['proper_crossing_pairs']
    roi=[w for w in witnesses if 1098<=w['pixel'][0]<=1107 and 752<=w['pixel'][1]<=784]
    return {'frame':scene.frame_current,'proper_crossing_pairs':sum(counts.values()),'domain_pairs':dict(counts),
            'opaque_opaque_domain_pairs':dict(opaque_counts),'coplanar_candidates_not_counted':coincident,
            'R13_known7969_region_witnesses':roi,'witnesses':witnesses,
            'hand_art_head_bowl_crossings':dict(obstacle_counts),
            'proper_crossing_predicate':'unchanged cup_contact_reassessment_r10d.inspect_native.triangle_crossings EPS2e-6',
            'physical_construction_failures_repaired':False,'G1':False,'G2':False,'G3':False}


def summary(features_by_frame,before_crossings,after_crossings):
    eligible=[];rows=[]
    for feature in features_by_frame:
        f=feature['frame'];before=before_crossings[str(f)];after=after_crossings[str(f)]
        opaque_hand=sum(v for k,v in after['opaque_opaque_domain_pairs'].items() if 'hand_' in k or 'hook_' in k)
        obstacle_regressions={k:after['hand_art_head_bowl_crossings'].get(k,0)-before['hand_art_head_bowl_crossings'].get(k,0)
                              for k in ('head','bowl')}
        reasons=[]
        if feature['uncovered_skin_closure_vertices']:reasons.append('native skin closure remains exposed')
        if feature['uncovered_outer_outline_end_vertices']:reasons.append('native lower outline endpoint remains exposed')
        if feature['flipped_fill_triangles']:reasons.append('native chart triangles fold in projection')
        if feature['maximum_crease_edge_error_px']>6.:reasons.append('native crease edge misses authored control by more than6px')
        if opaque_hand:reasons.append('proper opaque opposing hand/arm art crossings remain')
        if any(v>0 for v in obstacle_regressions.values()):reasons.append('new hand-art/head-or-bowl proper crossings')
        if not reasons:eligible.append(f)
        rows.append({'frame':f,'eligible_for_actual_diagnostic':not reasons,'blockers':reasons,
                     'opaque_opposing_hand_crossings':opaque_hand,'head_bowl_crossing_change':obstacle_regressions})
    return {'structurally_eligible_diagnostic_keys':eligible,'rows':rows,
            'G1':False,'G2':False,'G3':False,
            'meaning':'Limited eligibility for actual sparse diagnostic imagery, never physical or visual approval.'}
