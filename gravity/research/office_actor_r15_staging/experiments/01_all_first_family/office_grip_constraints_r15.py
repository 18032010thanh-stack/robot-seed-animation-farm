"""Shared jaw-contact frame using existing V1 hand anatomy and fixed links.

The image-fit anchor is a prior. A single radial contact solve against the
actual protagonist head, plus articulated thumb IK, supplies the final hand
pose. No image, camera displacement, vertex push, bone stretch or frame key.
"""
import math
from mathutils import Vector,Matrix
from volumetric.character import _solve_two

ANCHOR=Vector((-.025037956136732556,-.24449112477527418,1.4947711979705751))
# The wrist approaches from the hero side, above the contact patch. Palm
# thickness faces the jaw; MCPs spread across the hand, not up the neck.
_tangent=Vector((0,-.75,.66)).normalized()
_spread=Vector((1,0,0))
_inward=_tangent.cross(_spread)
ORIENTATION=Matrix((_inward,_tangent,_spread)).transposed()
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
    spread=contact['delta_rotation']@Vector((0,0,1))
    # The new open-palm family opposes the thumb pad against the jaw nearest
    # its fixed CMC root. The obsolete closed-neck tip is not a contact cue.
    normal=((root-head).normalized()+spread*.05).normalized()
    goal=head+normal*(radius+.016)
    pole=root+(root-head).normalized()*.30+spread*.15
    elbow,tip,error=_solve_two(root,goal,a.length,b.length,pole)
    set_bone(hero,'thumb.L.1',root,elbow);set_bone(hero,'thumb.L.2',elbow,tip)
    return {'thumb_tip_goal_error_m':error,'thumb_head_clearance_target_m':.016,
      'radial_surface_offset_body_m':contact['radial_surface_offset_m'],
      'sample_finger_clearance_body_m':contact['sample_clearance_body_m']}

def arm(hero,shoulder,goal,pole):
    """Smallest feasible elbow-pole swing about the fixed-length arm orbit.

    A common capsule/sphere constraint replaces an elbow plane that passes
    through the other actor's head. Candidate angles stay within80 degrees
    of the original pose. Infeasibility is reported, never hidden by stretch.
    Actual evaluated mesh/head and self-intersection tests remain required.
    """
    l1=hero['bone_lengths']['upper_arm.L'];l2=hero['bone_lengths']['forearm.L']
    elbow,wrist,error=_solve_two(shoulder,goal,l1,l2,pole)
    head=hero['jaw_contact']['head_local_hero'];radius=hero['jaw_contact']['head_radius_hero']
    axis=(wrist-shoulder).normalized();distance=(wrist-shoulder).length
    along=(l1*l1-l2*l2+distance*distance)/(2*distance)
    center=shoulder+axis*along;circle=(elbow-center).length
    a=(elbow-center).normalized();b=axis.cross(a).normalized();profile=hero['arm_radius_profile']
    def lerp_radius(t,keys):
        for (ta,ra),(tb,rb) in zip(keys,keys[1:]):
            if t<=tb:return ra+(rb-ra)*(t-ta)/(tb-ta)
        return keys[-1][1]
    upper=list(zip((0,.15,.4,.72,1),profile[:5]))
    lower=list(zip((0,.14,.40,.70,1),(profile[4],*profile[5:])))
    def candidate(theta):
        joint=center+circle*(a*math.cos(theta)+b*math.sin(theta))
        margin=1.e9
        for start,end,keys in ((shoulder,joint,upper),(joint,wrist,lower)):
            for i in range(21):
                t=i/20;rr=lerp_radius(t,keys)
                margin=min(margin,(start.lerp(end,t)-head).length-radius-rr)
        return joint,margin
    options=[]
    for degree in range(-80,81):
        angle=math.radians(degree);joint,margin=candidate(angle)
        options.append((angle,joint,margin))
    feasible=[o for o in options if o[2]>=.003]
    # F330 source elbow is a weak region (583,432)+/-6px. One
    # corridor pose prior supplies its plane; the source hand/palm region
    # is not relabelled as a wrist or forced into the arm IK.
    preferred=math.radians(32.) if hero.get('grip_pose_family')=='corridor' else 0.
    selected=min(feasible,key=lambda o:abs(o[0]-preferred)) if feasible else max(options,key=lambda o:(o[2],-abs(o[0]-preferred)))
    angle,joint,margin=selected
    hero['arm_clearance_diagnostic']={'elbow_pole_swing_rad':angle,'elbow_pole_prior_rad':preferred,'capsule_head_minimum_margin_m':margin,
      'capsule_feasible_within_80degree_swing':bool(feasible),'fixed_link_reach_error_m':error}
    return joint,wrist,error
