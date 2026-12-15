#!/usr/bin/env python3
"""Scoped fullscreen continuity revision; immutable R05 art/scene retained.

At4981 the television bezel has left the camera. The authored building must
continue beyond the old screen aperture, as it does in the next4983 shot.
Only the native scalar UV crop is bypassed for these two fullscreen frames.
"""
import importlib.util
from pathlib import Path
import bpy

HERE=Path(__file__).resolve()
s=importlib.util.spec_from_file_location('tv_frozen_r05_entry',HERE.parent/'entry.py');E=importlib.util.module_from_spec(s);s.loader.exec_module(E)
_original_build=E.build

def build(args,unit):
    scene=_original_build(args,unit)
    if unit=='screen_push':
        count=0
        for ma in bpy.data.materials:
            if not ma.name.startswith('four_live_native_scalar_wipe_') or not ma.use_nodes:continue
            nt=ma.node_tree;n=nt.nodes;l=nt.links
            output=next(q for q in n if q.type=='OUTPUT_MATERIAL')
            outer=output.inputs['Surface'].links[0].from_node
            if outer.type!='MIX_SHADER' or not outer.inputs[0].links:raise RuntimeError('Expected native scalar aperture mask')
            prior=outer.inputs[0].links[0].from_socket
            bypass=n.new('ShaderNodeMath');bypass.operation='MAXIMUM';bypass.name='Fullscreen_native_geometry_extent'
            l.new(prior,bypass.inputs[0]);l.new(bypass.outputs[0],outer.inputs[0])
            for f,v in [(4886,0),(4980,0),(4981,1),(4982,1)]:bypass.inputs[1].default_value=v;bypass.inputs[1].keyframe_insert('default_value',frame=f)
            count+=1
        if not count:raise RuntimeError('No four-portrait native masks found')
        print('R06_FULLSCREEN_APERTURE_MASKS '+str(count),flush=True)
    return scene

E.build=build
E.HERE=HERE
E.DEPENDENCIES=list(E.DEPENDENCIES)+['chamber_tv_4886_r01/entry.py']
if __name__=='__main__':E.main()
