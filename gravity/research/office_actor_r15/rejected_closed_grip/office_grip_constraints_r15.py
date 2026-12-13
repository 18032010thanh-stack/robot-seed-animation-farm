"""Shared jaw-contact frame using existing V1 hand anatomy and fixed links.

The image-fit anchor is a prior. A single radial contact solve against the
actual protagonist head, plus articulated thumb IK, supplies the final hand
pose. No image, camera displacement, vertex push, bone stretch or frame key.
"""
import math
from mathutils import Vector,Matrix
from volumetric.character import _solve_two

ANCHOR=Vector((-.09032158166319332,-.29399110720988936,1.493895899043162))
ORIENTATION=Matrix(((.1927783105320325,-.1888898759725769,-.962889992545088),
 (.9800520866838717,-.01125367347893863,.1984219297855419),
 (-.048315943279670426,-.9819337908373935,.18295245293983275)))
HEAD=Vector((0,0,1.74));RADIUS=.30

def prepare(hero,protagonist):
    if 'jaw_contact_samples' not in hero:
        samples=[];center=hero['grip_center_rest']
        for obj in hero['objects']:
            if obj.type!='MESH' or obj.name.endswith('_outline'):continue
            if not any(s in obj.name for s in ('neck-grip palm','grip finger')):continue
            pts=[v.co.copy() for v in obj.data.vertices]
            samples.extend(p-center for p in pts)
            for edge in obj.data.edges:
                a,b=[pts[i] for i in edge.vertices]
                samples.extend(a.lerp(b,t)-center for t in (.25,.5,.75))
            for face in obj.data.polygons:
                samples.append(sum((pts[i] for i in face.vertices),Vector())/len(face.vertices)-center)
        hero['jaw_contact_samples']=samples
    hm=hero['rig'].matrix_world;pm=protagonist['rig'].matrix_world
    ratio=hm.to_scale().x/pm.to_scale().x
    n=(ANCHOR-HEAD).normalized();points=[ORIENTATION@p*ratio for p in hero['jaw_contact_samples']]
    def clearance(offset):return min((ANCHOR+n*offset+p-HEAD).length-RADIUS for p in points)
    lo,hi=-.15,.15
    if not clearance(lo)<.003<clearance(hi):raise ValueError('Jaw surface bracket infeasible')
    for _ in range(30):
        mid=(lo+hi)/2
        if clearance(mid)<.003:lo=mid
        else:hi=mid
    offset=(lo+hi)/2;target=ANCHOR+n*offset
    rotation=hm.to_quaternion().to_matrix().inverted()@pm.to_quaternion().to_matrix()@ORIENTATION
    hero['jaw_contact']={'delta_rotation':rotation,'head_local_hero':hm.inverted()@(pm@HEAD),
      'head_radius_hero':RADIUS/ratio,'radial_surface_offset_m':offset,'body_target':list(target),
      'sample_clearance_body_m':clearance(offset),'scale_ratio':ratio}
    return pm@target

def thumb(hero,set_bone):
    """Two existing thumb links touch the head while the palm stays rigid."""
    contact=hero['jaw_contact'];rig=hero['rig'];hand=hero['pose_targets']['hand.L']
    transform=hand@hero['rest_matrices']['hand.L'].inverted()
    a=rig.data.bones['thumb.L.1'];b=rig.data.bones['thumb.L.2']
    root=transform@a.head_local;old_tip=transform@b.tail_local
    head=contact['head_local_hero'];radius=contact['head_radius_hero']
    normal=(old_tip-head).normalized()
    goal=head+normal*(radius+.018)
    pole=root+(root-head).normalized()*.30
    elbow,tip,error=_solve_two(root,goal,a.length,b.length,pole)
    set_bone(hero,'thumb.L.1',root,elbow);set_bone(hero,'thumb.L.2',elbow,tip)
    return {'thumb_tip_goal_error_m':error,'thumb_head_clearance_target_m':.018,
      'radial_surface_offset_body_m':contact['radial_surface_offset_m'],
      'sample_finger_clearance_body_m':contact['sample_clearance_body_m']}
