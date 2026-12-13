"""Read-only elbow-orbit feasibility, not a pose or surface approval.

The prior +/-80 degree bound was exploratory. Sample the complete fixed-link
orbit before deciding whether the problem is a pole family or actor staging.
The scene is only evaluated. No geometry, animation or camera is edited.
"""
import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

P=Path(__file__).resolve().parent; ROOT=P.parents[1]
sys.path.insert(0,str(ROOT))
from volumetric.character import _solve_two

scene=bpy.context.scene
hero=bpy.data.objects['OFFICE HERO Rig']
main=bpy.data.objects['OFFICE PROTAGONIST Rig']
head=bpy.data.objects['OFFICE PROTAGONIST circular adult head']
profile=(.105,.108,.100,.080,.057,.055,.066,.052,.034)
rows=[]

def px(point):
    q=world_to_camera_view(scene,scene.camera,hero.matrix_world@point)
    return [q.x*1920,(1-q.y)*1080]

def rr(t,keys):
    for (ta,ra),(tb,rb) in zip(keys,keys[1:]):
        if t<=tb:return ra+(rb-ra)*(t-ta)/(tb-ta)
    return keys[-1][1]

for frame in (316,318,319,320,321,330,335,350):
    scene.frame_set(frame);bpy.context.view_layer.update()
    shoulder=hero.pose.bones['upper_arm.L'].head.copy()
    wrist=hero.pose.bones['hand.L'].head.copy()
    l1=hero.data.bones['upper_arm.L'].length;l2=hero.data.bones['forearm.L'].length
    elbow,wrist,error=_solve_two(shoulder,wrist,l1,l2,shoulder+Vector((-.25,-.55,-.25)))
    h=hero.matrix_world.inverted()@head.matrix_world.translation
    radius=.30*main.matrix_world.to_scale().x/hero.matrix_world.to_scale().x
    axis=(wrist-shoulder).normalized();distance=(wrist-shoulder).length
    center=shoulder+axis*((l1*l1-l2*l2+distance*distance)/(2*distance))
    circle=(elbow-center).length;a=(elbow-center).normalized();b=axis.cross(a).normalized()
    upper=list(zip((0,.15,.4,.72,1),profile[:5]))
    lower=list(zip((0,.14,.40,.70,1),(profile[4],*profile[5:])))
    candidates=[]
    for degree in range(-180,181):
        angle=math.radians(degree);joint=center+circle*(a*math.cos(angle)+b*math.sin(angle))
        samples=[]
        for start,end,keys in ((shoulder,joint,upper),(joint,wrist,lower)):
            samples.extend((start.lerp(end,i/40)-h).length-radius-rr(i/40,keys) for i in range(41))
        projected=px(joint)
        candidates.append({'pole_degrees':degree,'capsule_margin_m':min(samples),
                           'elbow_px':projected})
    feasible=[q for q in candidates if q['capsule_margin_m']>=.003]
    nearest=min(feasible,key=lambda q:abs(q['pole_degrees'])) if feasible else None
    weak=None
    if frame==330:
        weak=min(feasible,key=lambda q:math.dist(q['elbow_px'],(583,432))) if feasible else None
    rows.append({'frame':frame,'shoulder_px':px(shoulder),'wrist_px':px(wrist),
        'fixed_link_error_m':error,'maximum_margin_m':max(q['capsule_margin_m'] for q in candidates),
        'nearest_feasible':nearest,'nearest_to_weak_source330':weak,'candidates':candidates})
    print(frame,'nearest feasible',nearest,'weak330',weak,flush=True)

out={'schema':'gravity.office.r15.elbow-orbit-feasibility.v1',
     'status':'READ_ONLY_FULL_ORBIT_DIAGNOSTIC_NOT_ANATOMICAL_POSE_APPROVAL',
     'source_blend':bpy.data.filepath,'render_calls':0,'scene_mutated':False,
     'model':'Fixed links and existing shoulder/wrist; linear interpolated-radius capsules. Actual C1 skin, source silhouettes and occlusion remain independent gates.',
     'source_constraint':'Only F330 elbow583,432 +/-6px is an identified weak joint observation. Other source regions are not fitted as elbow joints.',
     'rows':rows}
(P/'elbow_orbit_study.json').write_text(json.dumps(out,indent=2)+'\n')
