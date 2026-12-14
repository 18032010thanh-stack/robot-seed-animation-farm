"""Complete only the missing R12 artwork states on the retained native bake."""
from __future__ import annotations

import bpy
import numpy as np
from research.cup_r11_sequence import tracks
from research.cup_r12_layers import layers

START, END = 7954, 7994
CANARIES = (7962, 7969, 7975, 7990, 7994)


def restore_state(scene):
    """Recover the original design coordinates and owners from saved R12 data.

    Basis still contains the native Canvas design mesh; the five frozen
    correctives hold its posed native coordinates. No path is redrawn.
    """
    objects = sorted((o for o in scene.objects if o.get('gravity_r12_owner') == layers.VERSION),
                     key=lambda o: o.name)
    rigs = [o for o in scene.objects if o.type == 'ARMATURE']
    if len(objects) != 56 or len(rigs) != 1 or len(rigs[0].data.bones) != 58:
        raise RuntimeError('Frozen R12 art/rig inventory differs')
    templates, canonical, owners, offsets = {}, {}, {}, {}
    for obj in objects:
        keys = obj.data.shape_keys
        if keys is None or keys.key_blocks.get('Basis') is None:
            raise RuntimeError('Missing frozen native design Basis: '+obj.name)
        xy = np.array([(v.co.x, -v.co.y) for v in keys.key_blocks['Basis'].data])
        domain = obj['gravity_art_domain']
        templates[obj.name] = tracks.prepare(domain, xy)
        canonical[obj.name] = xy if domain != 'hook_l' else xy+np.array((449.,333.))
        group_names = {g.index: g.name for g in obj.vertex_groups}
        names = []
        for vertex in obj.data.vertices:
            groups = [g for g in vertex.groups if g.weight > 0.]
            if len(groups) != 1 or groups[0].weight != 1.:
                raise RuntimeError('Retained R12 rigid art ownership differs')
            owner = group_names[groups[0].group]
            if owner not in rigs[0].data.bones:
                raise RuntimeError('Retained art bone owner missing')
            names.append(owner)
        owners[obj.name] = names
        offsets[obj.name] = float(obj['gravity_r12_support_offset_m'])
    return {'objects':objects, 'templates':templates, 'canonical':canonical,
        'owners':owners, 'offsets':offsets, 'rig':rigs[0],
        'head':bpy.data.objects['GravityHeadVolume'], 'camera':scene.camera, 'frames':[]}


def authored_frames(obj):
    prefix = 'POSE_CUP_R12_LAYERS_F'
    return sorted(int(k.name[len(prefix):]) for k in obj.data.shape_keys.key_blocks
                  if k.name.startswith(prefix))


def complete_missing(state):
    from research.cup_r11_sequence.entry import scene_frame
    before = {o.name:authored_frames(o) for o in state['objects']}
    if any(value != list(CANARIES) for value in before.values()):
        raise RuntimeError('The input must be exactly the frozen five-key R12 art')
    for frame in range(START, END+1):
        if frame in CANARIES:
            continue
        scene_frame(frame)
        layers.set_frame(state, frame)
        print('CUP_R18_COMPLETED_RETAINED_ART_FRAME', frame, flush=True)
    expected = list(range(START, END+1))
    if any(authored_frames(o) != expected for o in state['objects']):
        raise RuntimeError('An artwork object still lacks a native source-frame corrective')
    return {'input_authored_frames':list(CANARIES), 'added_frames':[f for f in expected if f not in CANARIES],
        'authored_frames':expected, 'persistent_mesh_objects':len(state['objects']),
        'art_vertices':sum(len(o.data.vertices) for o in state['objects']),
        'rig_rebuilt':False, 'existing_paths_redrawn':False, 'existing_canary_keys_rewritten':False,
        'support_method':'unchanged R12 curved support, tessellation, bone ownership and centered depth ordering',
        'R13_hand_component_merged':False, 'R15_bowl_merged':False, 'R17_hand_chart_merged':False}
