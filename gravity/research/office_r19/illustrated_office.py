"""Restore the preserved native ceiling event over the actual-reviewed R18 room.

Only ownership and the first hard-fan frame change. The R16 feathered
ceiling geometry, color and dip/rebound opacity remain native and unchanged.
R18 window/floor/apron transport, furniture, camera and actors are retained.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import bpy

from research.office_r18 import illustrated_office as r18

base = r18.base
FRAME_SCOPE = r18.FRAME_SCOPE
REFERENCE_SHA256 = r18.REFERENCE_SHA256
VERSION = 'office_native_r19_preserved_ceiling_event_1'
CONTRACT = Path(__file__).with_name('event_contract.json')
CEILING_AMOUNT = 'Office event ceiling amount'
RECEIVER_NAME = 'OFFICE R18 received aperture light room ceiling'
SLASH_NAME = 'OFFICE floor1 source ceiling light penumbra'
static_field_identity = r18.static_field_identity


def source_id():
    digest = hashlib.sha256()
    for path in (Path(__file__), CONTRACT, Path(r18.__file__),
                 Path(r18.r17.__file__), Path(r18.r17.r16.__file__),
                 Path(base.__file__), base.CONTRACT_PATH):
        digest.update(path.relative_to(base.ROOT).as_posix().encode()+b'\0')
        digest.update(path.read_bytes())
    return digest.hexdigest()


def build(scene, frame=309):
    state = r18.build(scene, frame)
    contract = json.loads(CONTRACT.read_text())
    if contract['source_reference_sha256'] != REFERENCE_SHA256:
        raise ValueError('Unrecognized source reference for OFFICE R19')
    effects = [fx for fx in state['fx'] if fx['event']['floor'] == 1]
    if len(effects) != 1:
        raise RuntimeError('Expected one preserved corridor ceiling event')
    state['r19_contract'] = contract
    state['r19_ceiling_fx'] = effects[0]
    state['r19_duplicate_receiver'] = bpy.data.objects[RECEIVER_NAME]
    state['r19_ceiling_material'] = state['r17_materials'][28]
    state['r19_original_ceiling_material'] = state['materials'][28]
    if effects[0]['slashes'].name != SLASH_NAME:
        raise RuntimeError('Preserved ceiling event identity changed')
    scene['office_r19_ceiling_material'] = state['r19_ceiling_material'].name
    scene['office_r19_ceiling_owner'] = SLASH_NAME
    scene['office_r19_disabled_duplicate_owner'] = RECEIVER_NAME
    state['version'] = VERSION
    state['source_sha256'] = source_id()
    state['stats']['version'] = VERSION
    state['stats']['r19_changes'] = [
        'restore inherited native ceiling material field',
        'restore existing R16 feathered ceiling geometry and dip/rebound track',
        'hard fan starts at source330, after source329 wall/apron onset',
        'hide only duplicate R18 room-ceiling receiver; retain other transport']
    set_frame(state, frame)
    return state


def set_frame(state, frame, *, keyframe=False):
    receipt = r18.set_frame(state, frame, keyframe=keyframe)
    frame = int(frame)
    # R17 copied the original ceiling material and then suppressed its event.
    # The original producer remains keyed by the frozen R15/R16 runtime.
    original = state['r19_original_ceiling_material'].node_tree.nodes[CEILING_AMOUNT]
    target = state['r19_ceiling_material'].node_tree.nodes[CEILING_AMOUNT]
    target.outputs[0].default_value = original.outputs[0].default_value
    fx = state['r19_ceiling_fx']
    first = state['r19_contract']['hard_fan_first_frame']
    fx['slashes'].hide_render = not first <= frame <= fx['event']['end']
    receiver = state['r19_duplicate_receiver']
    receiver.hide_render = True
    if keyframe:
        target.outputs[0].keyframe_insert(data_path='default_value', frame=frame)
        fx['slashes'].keyframe_insert(data_path='hide_render', frame=frame)
        receiver.keyframe_insert(data_path='hide_render', frame=frame)
    receipt['version'] = VERSION
    receipt['r19_ceiling_event'] = event_snapshot(state['scene'])
    return receipt


def event_snapshot(scene):
    mat = bpy.data.materials[scene['office_r19_ceiling_material']]
    slash = bpy.data.objects[SLASH_NAME]
    return {
        'ceiling_amount': float(mat.node_tree.nodes[CEILING_AMOUNT].outputs[0].default_value),
        'hard_fan_visible': not bool(slash.hide_render),
        'preserved_r16_fan_opacity': float(slash.data.materials[0].node_tree.nodes[
            'Native pigment opacity'].outputs[0].default_value),
        'duplicate_ceiling_receiver_hidden': bool(bpy.data.objects[RECEIVER_NAME].hide_render)}


def preservation_exclusions(state):
    # These are the only intended frame-state differences from saved R18.
    return {'material_node': [state['r19_ceiling_material'].name, CEILING_AMOUNT],
            'object_visibility': [SLASH_NAME, RECEIVER_NAME]}


def validate(state):
    receipt = r18.validate(state)
    receipt['version'] = VERSION
    receipt['visual_status'] = 'ACTUAL_R19_SOURCE_COMPARISON_REQUIRED'
    receipt['r19_ceiling_event_changes'] = state['stats']['r19_changes']
    receipt['r19_changed_frame_state_fields'] = preservation_exclusions(state)
    receipt['r19_hard_fan_first_frame'] = state['r19_contract']['hard_fan_first_frame']
    receipt['r19_hard_fan_last_frame'] = state['r19_ceiling_fx']['event']['end']
    z = [float(v.co.z) for v in state['r19_ceiling_fx']['slashes'].data.vertices]
    receipt['r19_preserved_ceiling_support_z_range'] = [min(z), max(z)]
    receipt['r19_geometry_changes'] = 0
    receipt['r19_r18_ceiling_lobe_active'] = False
    receipt['G1'] = receipt['G2'] = receipt['G3'] = False
    return receipt
