"""V1 C1 arm + coherent gold section charts in an already-baked OFFICE scene.

API: bake(scene, frames) -> native construction receipt. No pose setters,
camera/staging changes, source image reads, render calls or save operations.
"""
import math
import bpy
from mathutils import Matrix,Vector
from research.office_r15_joint_surface.field import field,VERSION as FIELD_VERSION
from research.office_r15_joint_surface.geometry import frame_from_ring,skin_weights,inverse_skin
from research.office_r15_joint_surface.bindings import bind as bind_centers,evaluate as evaluate_centers,_frame

VERSION='V1_OFFICE_JOINT_C1_ARM_SECTION_ATTACHMENTS_R15_1'
ARM='OFFICE HERO anatomical arm L'
ATTACHMENTS={'OFFICE HERO gold wrist cuff L':24,'OFFICE HERO arm gold piping L':6}


def _rest_geometry(obj):
    obj.data.calc_loop_triangles()
    return [v.co.copy() for v in obj.data.vertices],[tuple(t.vertices) for t in obj.data.loop_triangles]


def bind_sections(arm_points,arm_triangles,points,sides):
    """One attachment chart per whole tube section, never per tube vertex.

    The previous per-vertex transport changed the tiny piping section shape
    and created self crossings. Here all vertices of each authored ring
    share one translation/rotation. Its complete shape, including shear,
    metric size and original embedding, remains fixed.
    """
    assert len(points)%sides==0
    centers=[sum(points[i:i+sides],Vector())/sides for i in range(0,len(points),sides)]
    center_bind=bind_centers(arm_points,arm_triangles,centers); sections=[]
    for i,row in enumerate(center_bind['vertices']):
        F=_frame(arm_points,row['arm_vertices'],row['normal_orientation'])
        section=points[i*sides:(i+1)*sides]
        sections.append({'offsets':[list(F.transposed()@(p-centers[i])) for p in section],
            'rest_center':list(centers[i]),'center_attachment':row})
    return {'method':'One fixed arm triangle chart per complete gold section',
        'sides':sides,'center_binding':center_bind,'sections':sections,
        'signed_rest_placement_preserved':True,'source_thickness_or_visibility_corrected':False}


def evaluate_sections(arm_points,binding):
    centers,frames=evaluate_centers(arm_points,binding['center_binding']);points=[]
    for center,frame,section in zip(centers,frames,binding['sections']):
        points.extend(center+frame['frame']@Vector(p) for p in section['offsets'])
    return points,frames


def bake(scene,frames):
    """Bake common field into native shape keys after root pose/camera bake.

    Source-hidden states retain a finite Basis and their existing visibility
    action. They are not subjected to an unnecessary inverse-skin solve.
    For a sparse diagnostic request, only the supplied visible exact frames
    receive states; callers must pass the full interval for motion output.
    """
    frames=tuple(sorted({int(f) for f in frames}))
    if not frames:raise ValueError('No OFFICE pose frames supplied')
    arm=bpy.data.objects[ARM];rig=arm.find_armature()
    if arm.get('gravity_joint_surface_version'):raise RuntimeError('Joint surface already baked')
    rest,triangles=_rest_geometry(arm);assert len(rest)==216
    charts=[];rest_frames=[];rest_errors=[]
    for i in range(9):
        _,F,chart,error=frame_from_ring(rest[i*24:(i+1)*24]);charts.append(chart);rest_frames.append(F);rest_errors.append(error)
    originals={ARM:arm};bindings={};old_rest={ARM:rest};outlines={}
    for name,sides in ATTACHMENTS.items():
        obj=bpy.data.objects[name];pts,_=_rest_geometry(obj);originals[name]=obj;old_rest[name]=pts
        bindings[name]=bind_sections(rest,triangles,pts,sides)
    # Cache source visibility before editing object data. No actor or
    # camera Actions are written by this module.
    hidden={}
    for f in frames:
        scene.frame_set(f);hidden[f]=bool(arm.hide_render)
    weights={};keys={}
    for name,obj in list(originals.items()):
        if obj.data.shape_keys:raise ValueError('Unexpected pre-existing surface corrective: '+name)
        obj.data=obj.data.copy();obj.shape_key_add(name='Basis');weights[name]=skin_weights(obj,rig);keys[name]=[]
        for mod in obj.modifiers:
            if mod.type=='ARMATURE':mod.use_deform_preserve_volume=False
        obj['gravity_joint_surface_version']=VERSION
        outline=bpy.data.objects.get(name+'_outline')
        if outline:
            assert len(outline.data.vertices)==len(obj.data.vertices)
            assert max((a.co-b.co).length for a,b in zip(outline.data.vertices,obj.data.vertices))<1.e-6
            assert skin_weights(outline,rig)==weights[name]
            if outline.data.shape_keys:raise ValueError('Unexpected pre-existing outline corrective')
            outline.data=outline.data.copy();outline.shape_key_add(name='Basis')
            for mod in outline.modifiers:
                if mod.type=='ARMATURE':mod.use_deform_preserve_volume=False
            outline['gravity_joint_surface_version']=VERSION;outlines[name]=outline
    rows=[]
    for f in frames:
        scene.frame_set(f);bpy.context.view_layer.update()
        if hidden[f]:
            rows.append({'frame':f,'source_hidden':True,'field_baked':False,
                'reason':'Preserved source hide contract; finite Basis, no inverse solve'})
            continue
        upper=rig.pose.bones['upper_arm.L'];fore=rig.pose.bones['forearm.L']
        joints=[upper.head.copy(),upper.tail.copy(),fore.tail.copy()]
        first=(upper.matrix@upper.bone.matrix_local.inverted()).to_3x3()@rest_frames[0]
        last=(fore.matrix@fore.bone.matrix_local.inverted()).to_3x3()@rest_frames[-1]
        desired,details=field(joints,charts,first,last)
        all_points={ARM:desired}
        for name in ATTACHMENTS:all_points[name],_=evaluate_sections(desired,bindings[name])
        determinants={}
        for name,pts in all_points.items():
            obj=originals[name];data,det=inverse_skin(rig,weights[name],pts);determinants[name]=det
            key=obj.shape_key_add(name=f'CommonSurface_F{f:06d}');keys[name].append((f,key))
            for p,q in zip(key.data,data):p.co=q
            if name in outlines:
                outline_key=outlines[name].shape_key_add(name=key.name)
                for p,q in zip(outline_key.data,data):p.co=q
        rows.append({'frame':f,'source_hidden':False,'field_baked':True,'field':details,
            'joints_rig_local':[list(p) for p in joints],'minimum_inverse_skin_determinants':determinants})
    # The base skin and its original inverted-hull outline receive identical
    # coordinates and weights. Outline winding, material and inflation are
    # retained; there is no stale old-arm outline after the surface change.
    for name,items in keys.items():
        for f,key in items:
            targets=[key]
            if name in outlines:targets.append(outlines[name].data.shape_keys.key_blocks[key.name])
            for item in targets:
                for value,at in ((0.,f-1),(1.,f),(0.,f+1)):
                    item.value=value;item.keyframe_insert(data_path='value',frame=at)
        for obj in [originals[name]]+([outlines[name]] if name in outlines else []):
            if obj.data.shape_keys.animation_data:
                for curve in obj.data.shape_keys.animation_data.action.fcurves:
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
    scene.frame_set(frames[0]);bpy.context.view_layer.update()
    return {'version':VERSION,'field_version':FIELD_VERSION,'requested_frames':list(frames),
        'visible_baked_frames':[f for f in frames if not hidden[f]],'source_hidden_basis_frames':[f for f in frames if hidden[f]],
        'source_section_charts_ax_bx_bz_m':[list(p) for p in charts],
        'rest_chart_reconstruction_max_m':max(rest_errors),'attachment_bindings':bindings,
        'skin_objects':list(originals),'outline_objects':[o.name for o in outlines.values()],
        'source_rest_points':{n:[list(p) for p in pts] for n,pts in old_rest.items()},
        'rows':rows,'changes_pose_camera_radius':False,'changes_attachment_signed_rest_placement':False,
        'local_render_calls':0,'G1':False,'G2':False,'G3':False}
