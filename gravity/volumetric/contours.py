"""Native visible-object contours for Gravity's connected arm/hand skin.

R04's inflated backface shell reversed otherwise front-facing wrist faces
and drew false interior black bands.  This candidate draws visible object
contours without offsetting or remeshing the skin.  It is deliberately
restricted to the existing GravityArmHand.L/R objects.

API:
    state = configure(scene, actor)
    receipt = set_frame(state, source_frame, keyframe=False)

The caller owns actor/camera posing and rendering.  No local render, source
image input, per-frame geometry rebuild or anatomical fitting occurs here.
The initial stroke profile is a bounded R05 diagnostic, not visual approval.
"""
from __future__ import annotations

import json
import math

import bpy
from mathutils import Vector


VERSION = 'gravity_v1_native_articulated_contours_5'
SUBJECT_NAMES = ('GravityArmHand.L', 'GravityArmHand.R')
COLLECTION_NAME = 'Gravity R05 articulated contour subjects'
LINESET_NAME = 'Gravity R05 visible articulated contours'
STYLE_NAME = 'Gravity R05 articulated contour stroke'

# One initial shared profile for the causal proof.  The width is projected
# from a model-space reference size, not fitted independently at each frame.
# Close cup views reach about 5--6 px; the wide view is about 1.5 px.  Actual
# source line weight and motion stability remain GitHub review decisions.
WORLD_STROKE_REFERENCE = .0075
WIDTH_MIN_PX, WIDTH_MAX_PX = .90, 6.0


def _subjects(actor):
    objects = {obj.name: obj for obj in actor['objects']}
    missing = [name for name in SUBJECT_NAMES if name not in objects]
    if missing:
        raise ValueError('Missing connected contour subjects: '+','.join(missing))
    result = [objects[name] for name in SUBJECT_NAMES]
    if any(obj.type != 'MESH' for obj in result):
        raise TypeError('Articulated contour subjects must be native meshes')
    if any(obj.get('gravity_outline_source') for obj in result):
        raise ValueError('Contour subjects cannot be outline-shell duplicates')
    return result


def configure(scene, actor):
    """Configure a collection-limited native Freestyle candidate.

    The existing connected skin, rig, shape and all unrelated outlines are
    preserved.  Only hulls naming these two source meshes are hidden from
    rendering.  If Freestyle was previously off, dormant default line sets
    are disabled before enabling it, so this does not turn on scene-wide
    default strokes. Existing active Freestyle work is otherwise retained.
    """
    if not bpy.app.build_options.freestyle:
        raise RuntimeError('This Blender build does not include Freestyle')
    subjects = _subjects(actor)
    subject_set = set(subjects)
    collection = bpy.data.collections.get(COLLECTION_NAME)
    if collection is None:
        collection = bpy.data.collections.new(COLLECTION_NAME)
        collection['gravity_contour_owner'] = VERSION
    elif collection.get('gravity_contour_owner') != VERSION:
        raise RuntimeError('Refusing to overwrite an unrelated contour collection')
    if any(obj not in subject_set for obj in collection.objects):
        raise RuntimeError('Contour collection contains an unexpected object')
    if collection.name not in scene.collection.children:
        scene.collection.children.link(collection)
    for obj in subjects:
        if obj.name not in collection.objects:
            collection.objects.link(obj)

    view_layer = (bpy.context.view_layer if bpy.context.scene == scene
                  else scene.view_layers[0])
    settings = view_layer.freestyle_settings
    was_enabled = bool(scene.render.use_freestyle and view_layer.use_freestyle)
    dormant_disabled = []
    if not was_enabled:
        for line_set in settings.linesets:
            if line_set.name != LINESET_NAME and line_set.show_render:
                dormant_disabled.append(line_set.name)
                line_set.show_render = False
    scene.render.use_freestyle = True
    view_layer.use_freestyle = True
    scene.render.line_thickness_mode = 'ABSOLUTE'
    scene.render.line_thickness = 1.0
    settings.mode = 'EDITOR'
    settings.use_smoothness = True
    # Camera-space mesh geometry changes in both authored shots. Reusing a
    # static view map would invalidate animation even if one still looked OK.
    settings.use_view_map_cache = False
    settings.use_culling = False

    line_set = settings.linesets.get(LINESET_NAME)
    if line_set is None:
        line_set = settings.linesets.new(LINESET_NAME)
    line_set.show_render = True
    line_set.select_by_visibility = True
    line_set.visibility = 'VISIBLE'
    line_set.select_by_edge_types = True
    line_set.edge_type_combination = 'OR'
    line_set.edge_type_negation = 'INCLUSIVE'
    line_set.select_by_collection = True
    line_set.collection = collection
    line_set.collection_negation = 'INCLUSIVE'
    line_set.select_by_face_marks = False
    # Image-border culling can break temporal continuity during hand entry.
    line_set.select_by_image_border = False
    for edge_type in ('silhouette', 'border', 'crease', 'edge_mark',
                      'external_contour', 'material_boundary',
                      'suggestive_contour', 'ridge_valley'):
        setattr(line_set, 'select_'+edge_type, False)
    line_set.select_contour = True

    style = bpy.data.linestyles.get(STYLE_NAME)
    if style is None:
        style = bpy.data.linestyles.new(STYLE_NAME)
        style['gravity_contour_owner'] = VERSION
    elif style.get('gravity_contour_owner') != VERSION:
        raise RuntimeError('Refusing to overwrite an unrelated line style')
    line_set.linestyle = style
    from .materials import linear_rgba
    style.color = linear_rgba('090817')[:3]
    style.alpha = 1.0
    style.thickness = 4.0
    style.thickness_position = 'CENTER'
    style.caps = 'ROUND'
    style.use_chaining = True
    style.chaining = 'PLAIN'
    style.use_same_object = True

    hidden_hulls = []
    for obj in scene.objects:
        if obj.get('gravity_outline_source') in SUBJECT_NAMES:
            hidden_hulls.append({'name': obj.name,
                                 'previous_hide_render': bool(obj.hide_render)})
            obj.hide_render = True
            obj['gravity_contour_suppressed_hull'] = VERSION
    if len(hidden_hulls) != 2:
        # A fresh driver may skip building these hulls entirely. Both zero
        # and the exact pair are valid; a partial/duplicated set is suspect.
        if hidden_hulls:
            raise RuntimeError('Expected zero or exactly two articulated hulls')

    state = {'scene': scene, 'actor': actor, 'view_layer': view_layer,
             'collection': collection, 'line_set': line_set, 'line_style': style,
             'subjects': subjects, 'hidden_hulls': hidden_hulls,
             'dormant_line_sets_disabled': dormant_disabled}
    receipt = {
        'version': VERSION, 'subjects': list(SUBJECT_NAMES),
        'selection': 'collection_inclusive_visible_object_contour_only',
        'skin_geometry_changed': False, 'rig_changed': False,
        'per_frame_geometry_rebuilds': 0,
        'hidden_hulls': hidden_hulls,
        'dormant_line_sets_disabled': dormant_disabled,
        'stroke_profile': {'world_reference': WORLD_STROKE_REFERENCE,
                           'minimum_px': WIDTH_MIN_PX, 'maximum_px': WIDTH_MAX_PX},
        'status': 'R05_CAUSAL_CANDIDATE_REQUIRES_GITHUB_IMAGE_AND_RUNTIME_REVIEW',
        'limits': ['Does not fix palm shelf, finger gesture, neck tube or skin folds.',
                   'Freestyle cost and occlusion by other hulls remain untested.',
                   'One pixel profile cannot establish final source stroke likeness.']}
    state['configuration_receipt'] = receipt
    scene['gravity_articulated_contours'] = json.dumps(receipt, sort_keys=True)
    return state


def set_frame(state, frame, keyframe=False):
    """Set camera-scale line width after the caller poses actor and camera.

    This function never changes the scene frame, actor or camera. With
    keyframe=True the line-style thickness is baked at the global source
    frame, using linear interpolation between the caller's exact samples.
    """
    if isinstance(frame, bool) or frame != int(frame):
        raise ValueError('Contour frame must be an integer source frame')
    scene, actor = state['scene'], state['actor']
    camera = scene.camera
    if camera is None or camera.data.type != 'PERSP':
        raise ValueError('This bounded contour profile requires a perspective camera')
    bpy.context.view_layer.update()
    inverse_camera = camera.matrix_world.inverted()
    rig = actor['rig']
    depths = []
    for suffix in ('L', 'R'):
        bone_name = 'hand.'+suffix
        if bone_name not in rig.pose.bones:
            raise ValueError('Missing hand control for projected stroke scale')
        point = rig.matrix_world @ rig.pose.bones[bone_name].head
        depth = -(inverse_camera @ point).z
        if not math.isfinite(depth) or depth <= camera.data.clip_start:
            raise ValueError('Hand depth is behind the camera or inside its near clip')
        depths.append(float(depth))
    mean_depth = sum(depths)/len(depths)
    frame_corners = camera.data.view_frame(scene=scene)
    xspan = max(v.x for v in frame_corners)-min(v.x for v in frame_corners)
    width = scene.render.resolution_x*scene.render.resolution_percentage/100.
    focal_px = width*abs(frame_corners[0].z)/xspan
    requested = focal_px*WORLD_STROKE_REFERENCE/mean_depth
    thickness = max(WIDTH_MIN_PX, min(WIDTH_MAX_PX, requested))
    style = state['line_style']
    style.thickness = thickness
    if keyframe:
        style.keyframe_insert(data_path='thickness', frame=int(frame))
        if style.animation_data and style.animation_data.action:
            for curve in style.animation_data.action.fcurves:
                if curve.data_path == 'thickness':
                    for point in curve.keyframe_points:
                        point.interpolation = 'LINEAR'
    receipt = {'source_frame': int(frame), 'version': VERSION,
               'wrist_camera_depths': depths, 'mean_wrist_depth': mean_depth,
               'camera_focal_px': focal_px, 'requested_width_px': requested,
               'applied_width_px': thickness, 'keyframed': bool(keyframe),
               'selection': 'visible_object_contour_only',
               'geometry_changed': False,
               'visual_status': 'NOT_REVIEWED'}
    state['last_frame_receipt'] = receipt
    scene['gravity_articulated_contour_frame'] = json.dumps(receipt, sort_keys=True)
    return receipt
