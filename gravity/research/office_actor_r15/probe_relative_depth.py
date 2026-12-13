"""Bounded staging ambiguity study; no scene mutation or render.

One constant camera-centred scale on the whole hero preserves his source
projection but changes his depth relative to the gripped actor. We only
test whether such a shared depth choice can explain the arm obstruction.
It is not adopted, anatomically approved, or checked against architecture.
"""
import bpy,sys,math,json
from pathlib import Path
from types import SimpleNamespace
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view

P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path[:0]=[str(P),str(ROOT)]
import office_grip_constraints_r15 as contact
from office_actors import _reachable_shoulder
from volumetric.character import _solve_two

scene=bpy.context.scene;rig=bpy.data.objects['OFFICE HERO Rig'];main=bpy.data.objects['OFFICE PROTAGONIST Rig']
profile=(.105,.108,.100,.080,.057,.055,.066,.052,.034)
rest_wrist=rig.data.bones['hand.L'].head_local.copy()
actor={'objects':[o for o in bpy.data.objects if o.name.startswith('OFFICE HERO')],
       'grip_center_rest':rest_wrist+Vector((0,-.080,0))}
l1=rig.data.bones['upper_arm.L'].length;l2=rig.data.bones['forearm.L'].length
chest=rig.data.bones['clavicle.L'].head_local.copy();rest_shoulder=rig.data.bones['clavicle.L'].tail_local.copy()
upper=list(zip((0,.15,.4,.72,1),profile[:5]));lower=list(zip((0,.14,.4,.7,1),(profile[4],*profile[5:])))

def rr(t,keys):
    for (ta,ra),(tb,rb) in zip(keys,keys[1:]):
        if t<=tb:return ra+(rb-ra)*(t-ta)/(tb-ta)
    return keys[-1][1]

def px(world):
    q=world_to_camera_view(scene,scene.camera,world);return [q.x*1920,(1-q.y)*1080]

rows=[]
for frame in (316,319,320,321,330,335,350):
    scene.frame_set(frame);bpy.context.view_layer.update()
    base=rig.matrix_world.copy();cam=scene.camera.matrix_world.translation.copy()
    baseline_head=base@rig.data.bones['head'].head_local
    for scale in (.94,.97,.985,1.,1.015,1.03,1.06):
        matrix=Matrix.Translation(cam)@Matrix.Diagonal((scale,scale,scale,1.))@Matrix.Translation(-cam)@base
        actor['rig']=SimpleNamespace(matrix_world=matrix)
        target=contact.prepare(actor,{'rig':main});delta=actor['jaw_contact']['delta_rotation']
        wrist=matrix.inverted()@target-delta@(actor['grip_center_rest']-rest_wrist)
        shoulder,protraction=_reachable_shoulder(chest,rest_shoulder,wrist,l1+l2-2e-5)
        elbow,wrist,error=_solve_two(shoulder,wrist,l1,l2,shoulder+Vector((-.25,-.55,-.25)))
        head=actor['jaw_contact']['head_local_hero'];radius=actor['jaw_contact']['head_radius_hero']
        axis=(wrist-shoulder).normalized();distance=(wrist-shoulder).length
        center=shoulder+axis*((l1*l1-l2*l2+distance*distance)/(2*distance))
        circle=(elbow-center).length;a=(elbow-center).normalized();b=axis.cross(a).normalized()
        candidates=[]
        for degree in range(-180,181,2):
            angle=math.radians(degree);joint=center+circle*(a*math.cos(angle)+b*math.sin(angle))
            margin=1e9
            for start,end,keys in ((shoulder,joint,upper),(joint,wrist,lower)):
                for i in range(31):
                    t=i/30;margin=min(margin,(start.lerp(end,t)-head).length-radius-rr(t,keys))
            candidates.append({'pole_degrees':degree,'margin_m':margin,'elbow_px':px(matrix@joint)})
        feasible=[c for c in candidates if c['margin_m']>=.003 and error<1e-5]
        selected=min(feasible,key=lambda c:abs(c['pole_degrees'])) if feasible else None
        weak=min(feasible,key=lambda c:math.dist(c['elbow_px'],(583,432))) if feasible and frame==330 else None
        row={'frame':frame,'hero_camera_scale':scale,'fixed_link_error_m':error,
          'clavicle_deg':math.degrees(protraction),'max_capsule_margin_m':max(c['margin_m'] for c in candidates),
          'nearest_feasible':selected,'weak_source330':weak,
          'hero_head_projection_delta_px':math.dist(px(matrix@rig.data.bones['head'].head_local),px(baseline_head)),
          'contact_target_body':actor['jaw_contact']['body_target']}
        rows.append(row)
        print(frame,scale,'error',round(error,6),'best',round(row['max_capsule_margin_m'],4),'choice',selected,flush=True)

out={'schema':'gravity.office.r15.shared-relative-depth-study.v1',
 'status':'DIAGNOSTIC_ONLY_NOT_ADOPTED_NO_GEOMETRY_OR_SOURCE_APPROVAL',
 'source_blend':bpy.data.filepath,'renders':0,'scene_mutated':False,
 'parameter':'One camera-centred uniform transform factor for the whole hero. This resolves projective depth ambiguity only; it is not independent frame-dependent anatomy.',
 'limitations':['Full actual C1 surface, source hand/arm silhouettes and all architecture occlusion must be checked before any candidate is adopted.',
 'The full360-degree elbow orbit is a feasibility diagnostic, not an anatomical shoulder range approval.'],
 'rows':rows}
(P/'relative_depth_study.json').write_text(json.dumps(out,indent=2)+'\n')
