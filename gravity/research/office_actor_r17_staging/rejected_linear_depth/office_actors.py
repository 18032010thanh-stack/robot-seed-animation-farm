"""Bounded adult body/contact correction; preserved V1 camera and artwork."""
from __future__ import annotations
import hashlib,math
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
from research.office_actor_r15_staging import office_actors as base
from research.office_actor_r16_art import office_actors as prior
from research.office_actor_r17_staging import stage

VERSION='OFFICE_R17_FIXED_BODY_PROPORTIONS_AND_LOWER_JAW_STAGING_1'
_ACTOR=base._actor
_SET_FRAME=base.set_frame
_ARM=base.jaw_contact.arm

def source_id():
    h=hashlib.sha256()
    for name in ('office_actors.py','stage.py'):
        p=Path(__file__).with_name(name);h.update(p.relative_to(base.ROOT).as_posix().encode()+b'\0');h.update(p.read_bytes())
    return h.hexdigest()

def _mesh_points(actor,predicate,point):
    seen=set()
    for obj in actor['objects']:
        if obj.type!='MESH' or not predicate(obj) or obj.data.as_pointer() in seen:continue
        seen.add(obj.data.as_pointer())
        for v in obj.data.vertices:v.co=point(v.co)
        obj.data.update()

def _actor(scene,collection,materials,hero):
    actor=_ACTOR(scene,collection,materials,hero)
    rig=actor['rig'];new_toes={}
    if hero:
        # Source boots hang down beneath the bent calf. One rest design
        # changes boot direction/size, shared across all46 poses and views.
        rotation=Matrix.Rotation(math.radians(40.),3,'X')
        for suffix in ('L','R'):
            ankle=actor['joints']['ankle.'+suffix].copy()
            def point(p):return ankle+rotation@(Vector(p)-ankle)*.70
            _mesh_points(actor,lambda o:o.name.startswith(actor['name']+' sculpted hovering boot '+suffix),point)
            new_toes[suffix]=point(actor['joints']['toe.'+suffix])
        body_point=lambda p:Vector(p)
    else:
        # Actual R16 has the trouser waist and feet above the source. Extend
        # the torso into the retained leg assembly by one continuous rest
        # field; no per-frame bone stretch or image-space object offset.
        def body_point(p):
            p=Vector(p);p.z-=.10*max(0.,min(1.,(1.45-p.z)/.45));return p
        # Keep heel/toe length and volume, reduce the oversized instep.
        def foot_point(p):
            p=Vector(p);p.z=.03+(p.z-.03)*.65;return p
        _mesh_points(actor,lambda o:'bare heel instep foot' in o.name or ' toe' in o.name,foot_point)
        _mesh_points(actor,lambda o:any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers),body_point)
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bone in rig.data.edit_bones:
        if not hero and bone.name!='root':
            bone.head=body_point(bone.head);bone.tail=body_point(bone.tail)
        if hero and bone.name.startswith('foot.'):
            bone.tail=new_toes[bone.name[-1]]
        bone.align_roll(Vector((0,-1,0)))
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    if hero:
        for suffix,p in new_toes.items():actor['joints']['toe.'+suffix]=p
        rig['r17_rest_design']='Fixed hanging boot direction40degrees and size0.70; other anatomy retained'
    else:
        actor['joints']={k:body_point(v) for k,v in actor['joints'].items()}
        rig['r17_rest_design']='Shared10cm lower-body rest shift tapering continuously to zero at neck'
    actor['rest_matrices']={b.name:b.matrix_local.copy() for b in rig.data.bones}
    actor['bone_lengths']={b.name:b.length for b in rig.data.bones}
    return actor

def _with_stage(function,*args,**kwargs):
    old_set,old_arm=base.set_frame,base.jaw_contact.arm
    try:
        base.set_frame=stage.set_frame;base.jaw_contact.arm=stage.arm
        return function(*args,**kwargs)
    finally:base.set_frame=old_set;base.jaw_contact.arm=old_arm

def build(scene,office_state):
    try:
        base._actor=_actor
        pair=_with_stage(prior.build,scene,office_state)
    finally:base._actor=_ACTOR
    pair['version']=VERSION;pair['source_sha256']=source_id()
    return pair

def set_frame(pair,frame,*,keyframe=False):
    receipt=_with_stage(prior.set_frame,pair,frame,keyframe=keyframe)
    receipt['version']=VERSION
    receipt['pose_scope']='R17 fixed rest proportions, lower-view jaw latitude and continuous relative-depth/pole controls; actual full motion unapproved'
    return receipt

def validate(pair):
    result=prior.validate(pair);result['version']=VERSION
    result['construction_baseline']='Retained V1 fixed-link rig/C1 construction with one R17 rest-design correction'
    result['known_open']+=['Lower-view depth and arm-plane tracks must be reviewed at every actual frame346–354; endpoint fit cannot pass motion.',
        'Changed torso length/foot direction require source silhouette and floor/room occlusion checks in every view.',
        'R16 portrait short-crop/jaw likeness remains unapproved.']
    return result

audit_scene_visibility=base.audit_scene_visibility
