"""Source-directed adult art corrections over the unchanged R15 construction.

Keeps head/root tracks, camera, fixed arm links, grasp solution and the C1
surface. It repairs observed visual causes: collapsed curl projection,
hands modeled outside pockets, quiff/portrait mismatch and excess cape.
This candidate is independent of the frozen OFFICE R16 environment entry.
"""
from __future__ import annotations
import math
import hashlib
from pathlib import Path

import bpy
from mathutils import Vector

from research.office_actor_r15_staging import office_actors as base
from research.office_actor_r16_art.portrait import build_portrait
from volumetric.character import _loft
from volumetric.materials import linear_rgba

VERSION='office_adult_pair_r16_source_art_candidate_1'
_ORIGINAL={name:getattr(base,name) for name in
           ('_materials','_head','_hands','_cape','_v1_goldface_cleanup')}


def source_id():
    h=hashlib.sha256()
    for p in (Path(__file__),Path(__file__).with_name('portrait.py'),Path(base.__file__),base.DATA):
        h.update(p.relative_to(base.ROOT).as_posix().encode()+b'\0');h.update(p.read_bytes())
    return h.hexdigest()


def _materials():
    m=_ORIGINAL['_materials']()
    # Preserve the palette and directional form light but avoid a seven
    # percent normal ramp that produces hard triangular sleeve patches.
    for name in ('skin','hero_skin','suit','pants'):
        ramp=next(n for n in m[name].node_tree.nodes if n.bl_idname=='ShaderNodeValToRGB')
        ramp.color_ramp.interpolation='EASE'
        ramp.color_ramp.elements[0].position=.035
        ramp.color_ramp.elements[1].position=.43
    m['cape_soft']=base._palette('R16 subdued source cape','c4b998','958975')
    halo_emit=next(n for n in m['halo'].node_tree.nodes if n.bl_idname=='ShaderNodeEmission')
    halo_emit.inputs['Strength'].default_value=.94
    m['halo_diffuse']=base._palette('R16 broad halo falloff','e4c984','e4c984',flat=True,alpha=.055,strength=1.05)
    return m


def _head(actor):
    _ORIGINAL['_head'](actor)
    if not actor['hero']:
        actor['outer']=[(obj,.0165 if obj==actor['head'] else width) for obj,width in actor['outer']]
        curl=next(o for o in actor['objects'] if 'single crown curl' in o.name)
        curl['gravity_art_component']='source crown curl, two fixed view-family planes'
        actor['source_curl']=curl
    else:
        aura=next(o for o in actor['objects'] if o.name.endswith('soft halo aura'))
        aura.data.bevel_depth=.026
        points=[tuple(p.co[:3]) for p in aura.data.splines[0].points]
        outer=base._curve(actor['name']+' R16 diffuse halo falloff',points,
            actor['materials']['halo_diffuse'],actor['collection'],radius=.048,
            parent=actor['head'],cyclic=True)
        actor['objects'].append(outer)


def _hands(actor):
    if actor['hero']:
        return _ORIGINAL['_hands'](actor)
    # The prior 'pocket' hand continued forward/down outside the trousers.
    # Construct the palm and fingers INSIDE the trouser volume. Existing
    # wrist/forearm bones and all long-link lengths remain unchanged.
    m=actor['materials'];rig=actor['rig'];col=actor['collection']
    for suffix,sign in (('L',-1),('R',1)):
        wrist=actor['joints']['wrist.'+suffix];bone='hand.'+suffix
        start=wrist+Vector((-sign*.014,.012,-.020))
        end=wrist+Vector((-sign*.040,.072,-.061))
        palm=_loft(actor['name']+' native tucked pocket palm '+suffix,[start,end],
            [(.027,.017),(.028,.018)],[{bone:1}]*2,m['skin'],rig,col,sides=16,
            kind='hand_inside_trouser_pocket')
        actor['objects'].append(palm)
        for i in range(4):
            p=end+Vector(((i-1.5)*.012,0,0));q=p+Vector((0,.016,-.035))
            names=base._digit_bones(actor,f'finger{i+1}.'+suffix,[p,p.lerp(q,.5),q],bone)
            obj=_loft(actor['name']+f' native tucked finger{i+1} '+suffix,
                [p,p.lerp(q,.5),q],[(.007,.007),(.008,.008),(.006,.006)],
                base._digit_weights(names,3),m['skin'],rig,col,sides=10,
                kind='finger_inside_trouser_pocket')
            actor['objects'].append(obj)
        a=start+Vector((sign*.020,.010,-.006));b=end+Vector((sign*.020,0,.014))
        names=base._digit_bones(actor,'thumb.'+suffix,[a,b],bone)
        thumb=_loft(actor['name']+' native tucked thumb '+suffix,[a,b],
                    [(.009,.009),(.008,.008)],base._digit_weights(names,2),
                    m['skin'],rig,col,sides=10)
        actor['objects'].append(thumb)
        opening=[(sign*.164,-.068,.997),(sign*.146,-.099,.974),(sign*.139,-.106,.945)]
        actor['objects'].append(base._stroke_skin(actor,'source pocket seam '+suffix,
                               opening,'pelvis',m['anatomy'],.0027))
    actor['hand_art_status']='Native palms/digits tucked into trouser pockets; no visibility deletion'


def _cape(actor):
    _ORIGINAL['_cape'](actor)
    for obj in actor['objects']:
        if obj.type!='MESH' or 'cape' not in obj.name:continue
        # The source has a restrained back strip; the former gold sail
        # projected far outside the body in the lower and corridor views.
        for v in obj.data.vertices:
            v.co.x*=.64
            v.co.y=.205+(v.co.y-.25)*.42
        obj.data.update()
        if 'native short gold cape' in obj.name:
            obj.data.materials.clear();obj.data.materials.append(actor['materials']['cape_soft'])


def build(scene,office_state):
    patches={'_materials':_materials,'_head':_head,'_hands':_hands,
             '_cape':_cape,'_v1_goldface_cleanup':build_portrait}
    try:
        for name,fn in patches.items():setattr(base,name,fn)
        pair=base.build(scene,office_state)
    finally:
        for name in patches:setattr(base,name,_ORIGINAL[name])
    pair['version']=VERSION;pair['source_sha256']=source_id()
    pair['r16_art_components']=['source crown curl','native tucked pocket hands',
        'short-crop adult portrait','softer form pigment','restrained cape','diffuse halo']
    set_frame(pair,scene.frame_current)
    return pair


def set_frame(pair,frame,*,keyframe=False):
    receipt=base.set_frame(pair,frame,keyframe=keyframe)
    # The source's curl keeps its readable authored plane within each view
    # family. It remains a genuine curve attached to the native head bone.
    curl=pair['protagonist']['source_curl']
    angle=-8. if 326<=frame<=335 else (89. if frame>=346 else 85.)
    curl.rotation_euler.z=math.radians(angle)
    if keyframe:curl.keyframe_insert(data_path='rotation_euler',frame=frame)
    insert=313<=frame<=315
    for actor in (pair['protagonist'],pair['hero']):
        for obj in actor['objects']:
            detail=bool(obj.get('gravity_graphic_detail'))
            # Explicit source graphic insert: keep the outer silhouette and
            # suppress only internal face glyphs and folds during this cut.
            detail=detail or any(s in obj.name for s in (
                'relaxed pupil','heavy calm lid','calm brow','small calm mouth',
                'source pocket seam','bare pectoral accent','collarbone',
                'scapular accent','navel','trouser knee fold'))
            if detail and insert:obj.hide_render=True
            if keyframe and detail:obj.keyframe_insert(data_path='hide_render',frame=frame)
    receipt['version']=VERSION
    receipt['r16_art_components']=pair['r16_art_components']
    receipt['curl_family_angle_degrees']=angle
    receipt['hand_art_status']=pair['protagonist']['hand_art_status']
    receipt['pose_scope']='R15 root/head/grasp/fixed-link poses preserved; no elbow-only false repair'
    return receipt


def validate(pair):
    receipt=base.validate(pair)
    receipt['version']=VERSION
    receipt['native_r16_art_components']=pair['r16_art_components']
    receipt['construction_baseline']='R15 rig/head tracks/grasp and C1 surface preserved'
    receipt['visual_status']='UNREVIEWED_NATIVE_ART_CANDIDATE'
    return receipt


audit_scene_visibility=base.audit_scene_visibility
