"""One static world-floor paint candidate over the retained R10E chamber.

Only two existing mark families change. Their meshes still transfer onto
the actual floor plane through volumetric.environment; no image, compositor
plane, animated paint or camera correction is introduced.
"""
import importlib.util
import math
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
VERSION = 'V1_RISE_FLOOR_MARK_LAYOUT_PROFILE_R13_1'

# Coarse observed stations of the long foreground curve at source F8098.
# The fixed-camera residual at F8058/F8117 is deliberately not animated away.
FRONT_STATIONS = ((210., 389.), (260., 410.), (400., 438.),
                  (600., 458.), (800., 464.5), (1070., 457.))
FRONT_RESPONSE = ((210., .50), (260., .88), (320., 1.38),
                  (400., 1.50), (480., 1.42), (650., .74),
                  (750., .31), (850., .32), (930., .21), (1070., .08))
DIAGONAL_WIDTH_SCALE = 2.0
DIAGONAL_RESPONSE = ((337., .0), (365., .12), (380., .32),
                     (400., .82), (425., .65), (448., .62),
                     (468., .55), (480., .40))


def station_curve(points):
    """Six broad stations -> smooth, monotone cubic segments, not a trace."""
    h = [b[0]-a[0] for a, b in zip(points, points[1:])]
    slopes = [(b[1]-a[1])/dx for a, b, dx in zip(points, points[1:], h)]
    tangent = [slopes[0]]
    for j in range(1, len(points)-1):
        a, b = slopes[j-1:j+1]
        w1, w2 = 2*h[j]+h[j-1], h[j]+2*h[j-1]
        tangent.append(0. if a*b <= 0 else (w1+w2)/(w1/a+w2/b))
    tangent.append(slopes[-1])
    path = [*points[0]]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        third = (b[0]-a[0])/3.
        path.append((a[0]+third, a[1]+tangent[i]*third,
                     b[0]-third, b[1]-tangent[i+1]*third, *b))
    return path


FRONT_PATH = station_curve(FRONT_STATIONS)
spec = importlib.util.spec_from_file_location('_rise_floor_retained_room', ROOT/'room_native.py')
retained = importlib.util.module_from_spec(spec)
spec.loader.exec_module(retained)
BASE_FRONT_PATH = retained._floor_mark_front_arc
BASE_DIAGONAL_PATH = retained._floor_mark_diagonal
original_make_group = retained._floor_mark_make_group


def _same_path(a, b):
    return list(a) == list(b)


def _linear_rgb(hex_color):
    return tuple(retained._floor_mark_linear(int(hex_color[i:i+2], 16)/255.)
                 for i in (0, 2, 4))


def make_group():
    group = original_make_group()
    if group.get('rise_floor_r13'):
        return group
    nodes, links = group.nodes, group.links
    uv = next(n for n in nodes if n.bl_idname == 'ShaderNodeUVMap'
              and n.uv_map == 'CanvasUV')
    sep = next(l.to_node for l in uv.outputs['UV'].links
               if l.to_node.bl_idname == 'ShaderNodeSeparateXYZ')

    def math_node(operation, a, b):
        node = nodes.new('ShaderNodeMath')
        node.operation = operation
        for i, value in enumerate((a, b)):
            if isinstance(value, (int, float)):
                node.inputs[i].default_value = value
            else:
                links.new(value, node.inputs[i])
        return node.outputs[0]

    def response(axis, stops, label):
        lo, hi = stops[0][0], stops[-1][0]
        amount = math_node('DIVIDE', math_node('SUBTRACT', axis, lo), hi-lo)
        maximum = max(v for _, v in stops)
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.label = label
        ramp.color_ramp.interpolation = 'EASE'
        for i, (position, value) in enumerate(stops):
            e = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new((position-lo)/(hi-lo))
            e.position = (position-lo)/(hi-lo)
            e.color = (value/maximum,)*3+(1.,)
        links.new(amount, ramp.inputs[0])
        return math_node('MULTIPLY', ramp.outputs['Color'], maximum)

    front_response = response(sep.outputs['X'], FRONT_RESPONSE, 'Static worn arc pigment')
    diagonal_response = response(sep.outputs['Y'], DIAGONAL_RESPONSE, 'Static broad diagonal pigment')
    counts = {'front_arc': 0, 'diagonal': 0}
    shared_distance = None
    for pigment in list(nodes):
        if pigment.bl_idname != 'ShaderNodeMixRGB' or pigment.blend_type != 'MIX':
            continue
        rgb = tuple(pigment.inputs[2].default_value[:3])
        if max(abs(a-b) for a, b in zip(rgb, _linear_rgb('bbc7dd'))) < 1.e-6:
            family, gain = 'front_arc', front_response
        elif max(abs(a-b) for a, b in zip(rgb, _linear_rgb('aebdda'))) < 1.e-6:
            family, gain = 'diagonal', diagonal_response
        else:
            continue
        if not pigment.inputs[0].is_linked:
            raise RuntimeError('Retained floor pigment has no coverage input')
        fac = pigment.inputs[0].links[0].from_socket
        if family == 'diagonal':
            # Existing support profile: alpha * min(max((halfwidth + shoulder
            # - distance)/shoulderwidth, 0), 1). Widen distance and mesh by the
            # same factor so no opaque strip edge clips the pigment.
            node = fac.node.inputs[0].links[0].from_node
            for expected in ('MINIMUM', 'MAXIMUM', 'DIVIDE', 'SUBTRACT'):
                if node.bl_idname != 'ShaderNodeMath' or node.operation != expected:
                    raise RuntimeError('Retained diagonal profile changed')
                if expected != 'SUBTRACT':
                    node = node.inputs[0].links[0].from_node
            distance = node.inputs[1].links[0].from_socket
            if shared_distance is None:
                shared_distance = math_node('DIVIDE', distance, DIAGONAL_WIDTH_SCALE)
            links.new(shared_distance, node.inputs[1])
        links.new(math_node('MULTIPLY', fac, gain), pigment.inputs[0])
        counts[family] += 1
    if counts != {'front_arc': 5, 'diagonal': 5}:
        raise RuntimeError('Expected exactly five retained layers per changed mark: '+str(counts))
    group['rise_floor_r13'] = VERSION
    group['gravity_version'] = VERSION
    group['reference_images'] = 0
    group['animated_paint_controls'] = False
    group['changed_family_count'] = 2
    return group


class MarkCanvas:
    def __init__(self, canvas):
        self.canvas = canvas
        self.rewritten = {'front_arc': 0, 'diagonal': 0}

    def __getattr__(self, key):
        return getattr(self.canvas, key)

    def path(self, q, f=None, k='171329', w=2):
        points, fill, stroke, width = q, f, k, w
        family = None
        if _same_path(points, BASE_FRONT_PATH) and fill is None:
            points, family = FRONT_PATH, 'front_arc'
        elif _same_path(points, BASE_DIAGONAL_PATH) and fill is None:
            width, family = width*DIAGONAL_WIDTH_SCALE, 'diagonal'
        before = self.canvas._draw_count
        result = self.canvas.path(points, fill, stroke, width)
        if family:
            self.rewritten[family] += 1
            for obj in self.canvas.collection.all_objects:
                if before < int(obj.get('canvas_order', 0)) <= self.canvas._draw_count:
                    obj['rise_floor_r13_family'] = family
        return result


def draw_room(canvas):
    proxy = MarkCanvas(canvas)
    retained.draw_room(proxy)
    if proxy.rewritten != {'front_arc': 5, 'diagonal': 5}:
        raise RuntimeError('Retained room did not expose expected paint families: '+str(proxy.rewritten))


# Retained draw_room owns all floor materials, cracks, basin, light fields,
# paint order and the room RNG. Only its two curve inputs/group are changed.
retained._floor_mark_front_arc = FRONT_PATH
retained._floor_mark_make_group = make_group
retained._floor_mark_version = VERSION

# Supply every unchanged helper expected from room_native to the real V1
# environment module. The scoped draw_room wrapper above owns only marks.
for _name in dir(retained):
    if _name not in globals() and not _name.startswith('__'):
        globals()[_name] = getattr(retained, _name)
