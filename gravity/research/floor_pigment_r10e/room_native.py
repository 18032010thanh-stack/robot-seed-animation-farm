"""Observed gravity chamber at source 269.933 s, authored native contours.

Coordinates are the reference's 960 x 540 display space. This draws only the
room; character, chalk skeleton, x50 label and arrows belong to the actor/FX.
Every primitive is emitted as Blender geometry by native_canvas.Canvas.
No image, source frame, Cairo surface or custom render engine is used.
"""
from math import sin, cos, pi, atan2
import random


REFERENCE_ROOM = {
    'source_seconds': 269.933,
    'reference_size': [960, 540],
    'wall_corner': [527, 293],
    'corner_face_edges_x': [509, 527, 544],
    'vault_center_radii': [-19, 140, 250, 188],
    'window_quad': [[346.5, 108.5], [449, 132.5], [447.5, 217.5], [345.5, 207]],
    'tally_bounds': [240, 174, 104, 111],
    'vent_quad': [[379, 48], [426, 60], [425, 94], [379, 82]],
    'right_hanging_slats_bounds': [733, 191, 57, 65],
    'floor_contact': [453, 350],
    'floor_outer_ring': [638, 363, 286, 37],
    'floor_outer_ring_angle_radians': .05,
    'status': 'authored from observed image; native render comparison still required',
}


def _poly(p, pts, color, outline=None, width=1):
    p.path([*pts[0], *pts[1:], 'Z'], color, outline, width)


def _batch_lines(p, paths, color, width):
    c = p.c
    c.new_path()
    for pts in paths:
        if len(pts) < 2:
            continue
        c.move_to(*pts[0])
        for v in pts[1:]:
            c.line_to(*v)
    c.set_source(color)
    c.set_line_width(width)
    c.stroke()


def _elliptic_band(p, cx, cy, rx, ry, irx, iry, a, b, color):
    n = max(3, int(abs(b - a) * 16))
    outer = [(cx + rx*cos(a+(b-a)*j/n), cy + ry*sin(a+(b-a)*j/n)) for j in range(n+1)]
    inner = [(cx + irx*cos(a+(b-a)*j/n), cy + iry*sin(a+(b-a)*j/n)) for j in range(n, -1, -1)]
    _poly(p, outer+inner, color)


def _soft_field(p, x, y, rx, ry, stops):
    """Native shader ellipse with an authored intensity profile."""
    p.c.save();p.c.translate(x,y);p.c.scale(rx,ry)
    p.el(0,0,1,1,p.grad((0,0,1),stops))
    p.c.restore()


def _material_wear(p, fill, amplitude=.12, scale=.5, alpha_variation=0):
    """Subtle native procedural surface variation; no image-backed inputs.

    The UVs are authored screen-plane geometry coordinates. This breaks the
    untextured decal appearance without adding unrelated decorative objects.
    """
    if not hasattr(p,'_materials'):
        return  # Geometry-count inspection uses a minimal non-rendering pad.
    mat=p._material(fill)
    if mat.get('room_surface_wear'):
        return
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    uv=next((n for n in nodes if n.bl_idname=='ShaderNodeUVMap'),None)
    if uv is None:
        uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    noise=nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='3D'
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=2.6
    noise.inputs['Roughness'].default_value=.66
    links.new(uv.outputs['UV'],noise.inputs['Vector'])
    variation=nodes.new('ShaderNodeMapRange')
    variation.inputs['From Min'].default_value=0
    variation.inputs['From Max'].default_value=1
    variation.inputs['To Min'].default_value=1-amplitude
    variation.inputs['To Max'].default_value=1+amplitude
    links.new(noise.outputs['Fac'],variation.inputs['Value'])
    multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY'
    multiply.inputs[0].default_value=1
    if emission.inputs['Color'].is_linked:
        old=emission.inputs['Color'].links[0]
        source=old.from_socket;links.remove(old)
        links.new(source,multiply.inputs[1])
    else:
        multiply.inputs[1].default_value=emission.inputs['Color'].default_value
    links.new(variation.outputs['Result'],multiply.inputs[2])
    links.new(multiply.outputs['Color'],emission.inputs['Color'])
    if alpha_variation:
        surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
        factor=nodes.new('ShaderNodeMapRange')
        factor.inputs['From Min'].default_value=0
        factor.inputs['From Max'].default_value=1
        factor.inputs['To Min'].default_value=1-alpha_variation
        factor.inputs['To Max'].default_value=1+alpha_variation
        links.new(noise.outputs['Fac'],factor.inputs['Value'])
        alpha=nodes.new('ShaderNodeMath');alpha.operation='MULTIPLY'
        if surface.inputs[0].is_linked:
            old=surface.inputs[0].links[0]
            source=old.from_socket;links.remove(old)
            links.new(source,alpha.inputs[0])
        else:
            alpha.inputs[0].default_value=surface.inputs[0].default_value
        links.new(factor.outputs['Result'],alpha.inputs[1])
        links.new(alpha.outputs[0],surface.inputs[0])
    mat['room_surface_wear']=True


def _painted_surface(p, fill, strength=.42, xy_scale=(.055,.045)):
    """Broad native pigment variation, separate from subpixel surface grain.

    Source8098 has large uneven paint planes as well as scratches. The old
    wear scale supplied only tiny grain; changing its amount could not supply
    the missing scale. This uses authored coordinates and native noise only.
    The insert's existing _material_wear utility is intentionally unchanged.
    """
    if not hasattr(p,'_materials'):
        return
    mat=p._material(fill)
    if mat.get('painted_surface_r08'):
        return
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    uv=next((n for n in nodes if n.bl_idname=='ShaderNodeUVMap'),None)
    if uv is None:
        uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    coord=nodes.new('ShaderNodeVectorMath');coord.operation='MULTIPLY'
    coord.inputs[1].default_value=(*xy_scale,1.)
    links.new(uv.outputs['UV'],coord.inputs[0])
    noise=nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='2D'
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=3.2
    noise.inputs['Roughness'].default_value=.68
    links.new(coord.outputs['Vector'],noise.inputs['Vector'])
    variation=nodes.new('ShaderNodeMapRange');variation.clamp=True
    for key,value in [('From Min',.29),('From Max',.72),
                      ('To Min',1-strength),('To Max',1+strength)]:
        variation.inputs[key].default_value=value
    links.new(noise.outputs['Fac'],variation.inputs['Value'])
    multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY'
    multiply.inputs[0].default_value=1
    if emission.inputs['Color'].is_linked:
        old=emission.inputs['Color'].links[0];source=old.from_socket;links.remove(old)
        links.new(source,multiply.inputs[1])
    else:
        multiply.inputs[1].default_value=emission.inputs['Color'].default_value
    links.new(variation.outputs['Result'],multiply.inputs[2])
    links.new(multiply.outputs['Color'],emission.inputs['Color'])
    mat['painted_surface_r08']=True


def _broken_paint_opacity_r(p, fill, gain=1.7):
    """Native two-scale opacity breakup within an authored paint-loss region.

    The shape is a coarse design envelope, not a solid icon. Two UV noise
    scales remove unequal fragments and weaken edges. This changes the paint
    layer only; no raster input, overall blur or wall-base noise is introduced.
    """
    if not hasattr(p,'_materials'):return
    mat=p._material(fill)
    if mat.get('broken_paint_r'):return
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    uv=next((n for n in nodes if n.bl_idname=='ShaderNodeUVMap'),None)
    if uv is None:uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    masks=[]
    for scale,lo,hi,minimum,maximum in [((.78,1.24,1),.28,.72,.06,1.12),
                                      ((.18,.29,1),.30,.69,.10,1.03)]:
        coord=nodes.new('ShaderNodeVectorMath');coord.operation='MULTIPLY'
        coord.inputs[1].default_value=scale;links.new(uv.outputs['UV'],coord.inputs[0])
        noise=nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='2D'
        noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=1.7
        noise.inputs['Roughness'].default_value=.63
        links.new(coord.outputs[0],noise.inputs['Vector'])
        value=nodes.new('ShaderNodeMapRange');value.clamp=True
        for key,v in [('From Min',lo),('From Max',hi),('To Min',minimum),('To Max',maximum)]:
            value.inputs[key].default_value=v
        links.new(noise.outputs['Fac'],value.inputs['Value']);masks.append(value.outputs[0])
    multiply=nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY'
    links.new(masks[0],multiply.inputs[0]);links.new(masks[1],multiply.inputs[1])
    surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    alpha=nodes.new('ShaderNodeMath');alpha.operation='MULTIPLY'
    if surface.inputs[0].is_linked:
        old=surface.inputs[0].links[0];base=old.from_socket;links.remove(old)
        links.new(base,alpha.inputs[0])
    else:alpha.inputs[0].default_value=surface.inputs[0].default_value
    exposure=nodes.new('ShaderNodeMath');exposure.operation='MULTIPLY'
    links.new(multiply.outputs[0],exposure.inputs[0]);exposure.inputs[1].default_value=gain
    links.new(exposure.outputs[0],alpha.inputs[1]);links.new(alpha.outputs[0],surface.inputs[0])
    mat['broken_paint_r']=True


def _wall_loss_opacity_u(p, fill, gain=1.30):
    """Native two-scale opacity breakup within an authored paint-loss region.

    The shape is a coarse design envelope, not a solid icon. Coarse UV breakup preserves broader paint
    bodies, while a weaker fine scale modulates their interiors. This changes the paint
    layer only; no raster input, overall blur or wall-base noise is introduced.
    """
    if not hasattr(p,'_materials'):return
    mat=p._material(fill)
    if mat.get('broad_wall_loss_u'):return
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    uv=next((n for n in nodes if n.bl_idname=='ShaderNodeUVMap'),None)
    if uv is None:uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    masks=[]
    for scale,lo,hi,minimum,maximum in [((.42,.54,1),.28,.72,.52,1.02),
                                      ((.11,.17,1),.32,.66,.12,1.05)]:
        coord=nodes.new('ShaderNodeVectorMath');coord.operation='MULTIPLY'
        coord.inputs[1].default_value=scale;links.new(uv.outputs['UV'],coord.inputs[0])
        noise=nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='2D'
        noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=1.7
        noise.inputs['Roughness'].default_value=.63
        links.new(coord.outputs[0],noise.inputs['Vector'])
        value=nodes.new('ShaderNodeMapRange');value.clamp=True
        for key,v in [('From Min',lo),('From Max',hi),('To Min',minimum),('To Max',maximum)]:
            value.inputs[key].default_value=v
        links.new(noise.outputs['Fac'],value.inputs['Value']);masks.append(value.outputs[0])
    multiply=nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY'
    links.new(masks[0],multiply.inputs[0]);links.new(masks[1],multiply.inputs[1])
    surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    alpha=nodes.new('ShaderNodeMath');alpha.operation='MULTIPLY'
    if surface.inputs[0].is_linked:
        old=surface.inputs[0].links[0];base=old.from_socket;links.remove(old)
        links.new(base,alpha.inputs[0])
    else:alpha.inputs[0].default_value=surface.inputs[0].default_value
    exposure=nodes.new('ShaderNodeMath');exposure.operation='MULTIPLY'
    links.new(multiply.outputs[0],exposure.inputs[0]);exposure.inputs[1].default_value=gain
    links.new(exposure.outputs[0],alpha.inputs[1]);links.new(alpha.outputs[0],surface.inputs[0])
    mat['broad_wall_loss_u']=True


def _wall_loss_edge_v(p, fill, shape):
    """Eroded soft paint boundary from authored native edges, not source pixels."""
    if not hasattr(p,'_materials'):return
    mat=p._material(fill)
    if mat.get('native_worn_edge_v'):return
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap')
    separate=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],separate.inputs[0])
    x=separate.outputs['X'];y=separate.outputs['Y']
    def op(kind,a,b=None):
        node=nodes.new('ShaderNodeMath');node.operation=kind
        for i,value in enumerate((a,b)):
            if value is None:continue
            if isinstance(value,(int,float)):node.inputs[i].default_value=value
            else:links.new(value,node.inputs[i])
        return node.outputs[0]
    nearest=None
    for i,(ax,ay) in enumerate(shape):
        bx,by=shape[(i+1)%len(shape)];dx=bx-ax;dy=by-ay;den=dx*dx+dy*dy
        if den<1.e-10:continue
        px=op('SUBTRACT',x,ax);py=op('SUBTRACT',y,ay)
        t=op('DIVIDE',op('ADD',op('MULTIPLY',px,dx),op('MULTIPLY',py,dy)),den)
        t=op('MAXIMUM',0,op('MINIMUM',1,t))
        ex=op('SUBTRACT',px,op('MULTIPLY',t,dx))
        ey=op('SUBTRACT',py,op('MULTIPLY',t,dy))
        d2=op('ADD',op('MULTIPLY',ex,ex),op('MULTIPLY',ey,ey))
        nearest=d2 if nearest is None else op('MINIMUM',nearest,d2)
    distance=op('SQRT',op('MAXIMUM',nearest,0))
    # Reuse the wall-loss fine noise to vary erosion along the same boundary.
    fine=next(n for n in nodes if n.bl_idname=='ShaderNodeTexNoise')
    distance=op('ADD',distance,op('SUBTRACT',op('MULTIPLY',fine.outputs['Fac'],.45),.33))
    t=op('MAXIMUM',0,op('MINIMUM',1,op('DIVIDE',distance,.65)))
    feather=op('MULTIPLY',op('MULTIPLY',t,t),op('SUBTRACT',3,op('MULTIPLY',2,t)))
    mix=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    if mix.inputs[0].is_linked:
        link=mix.inputs[0].links[0];base=link.from_socket;links.remove(link)
    else:base=mix.inputs[0].default_value
    links.new(op('MULTIPLY',base,feather),mix.inputs[0])
    mat['native_worn_edge_v']='unsigned clamped edge distance;0.65design feather; procedural erosion'


def _scuff_ribbon_shapes_w4(pts, full_width, index):
    """Broken brush-shaped native regions along the existing coarse trace."""
    a,b,c=pts
    lengths=[((v[0]-u[0])**2+(v[1]-u[1])**2)**.5 for u,v in zip(pts,pts[1:])]
    total=sum(lengths)
    def at(t):
        d=t*total;j=0 if d<=lengths[0] else 1
        u,v=pts[j],pts[j+1];z=(d-(lengths[0] if j else 0))/lengths[j]
        tangent=((v[0]-u[0])/lengths[j],(v[1]-u[1])/lengths[j])
        return (u[0]+(v[0]-u[0])*z,u[1]+(v[1]-u[1])*z),(-tangent[1],tangent[0])
    patterns=[((0,.58),(.65,.96)),((.04,.44),(.52,1)),
              ((.02,.82),(.90,1)),((0,1),),((.03,.28),(.34,.76),(.83,.98))]
    result=[]
    for part,(lo,hi) in enumerate(patterns[index%len(patterns)]):
        upper=[];lower=[]
        for j,t in enumerate((0,.16,.34,.56,.78,1)):
            q,n=at(lo+(hi-lo)*t)
            profile=(.04,.72,1,.83,.60,.025)[j]
            uneven=.88+.12*sin(index*1.71+part*.9+j*2.03)
            h=full_width*.5*profile*uneven
            drift=full_width*.055*sin(index*.61+part+j*1.31)*profile
            upper.append((q[0]+n[0]*(h+drift),q[1]+n[1]*(h+drift)))
            lower.append((q[0]+n[0]*(-h*(.74+.16*cos(index+j))+drift),
                          q[1]+n[1]*(-h*(.74+.16*cos(index+j))+drift)))
        result.append(upper+list(reversed(lower)))
    return result


def _scuff_body_opacity_w5(p, fill, pigment, pts):
    """Bounded abrasion body modulation; the geometry already supplies gaps.

    W4 multiplied two broad paint-loss masks by a full-width feather, which
    left only a narrow visible core. These local pigment classes keep the
    light-mark peak restrained while retaining the ribbon's transverse body.
    """
    if not hasattr(p,'_materials'):return
    mat=p._material(fill)
    if mat.get('scuff_body_w5'):return
    dark=max(int(pigment[k:k+2],16) for k in (0,2,4))<80
    if dark:lo,hi=.78,1.04
    elif pts[0][1]>215:lo,hi=.62,.88
    elif pts[0][0]<527:lo,hi=.48,.72
    else:lo,hi=.46,.70
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap')
    coord=nodes.new('ShaderNodeVectorMath');coord.operation='MULTIPLY'
    coord.inputs[1].default_value=(.42,.54,1);links.new(uv.outputs['UV'],coord.inputs[0])
    noise=nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='2D'
    noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=1.7
    noise.inputs['Roughness'].default_value=.63;links.new(coord.outputs[0],noise.inputs['Vector'])
    factor=nodes.new('ShaderNodeMapRange');factor.clamp=True
    for key,value in [('From Min',.28),('From Max',.72),('To Min',lo),('To Max',hi)]:factor.inputs[key].default_value=value
    links.new(noise.outputs['Fac'],factor.inputs['Value'])
    mix=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    mul=nodes.new('ShaderNodeMath');mul.operation='MULTIPLY'
    if mix.inputs[0].is_linked:
        link=mix.inputs[0].links[0];base=link.from_socket;links.remove(link);links.new(base,mul.inputs[0])
    else:mul.inputs[0].default_value=mix.inputs[0].default_value
    links.new(factor.outputs['Result'],mul.inputs[1]);links.new(mul.outputs[0],mix.inputs[0])
    mat['scuff_body_w5']='single local modulation; pale/dark/blue-wall classes; no image'


def _scuff_softness_w4(p, fill, pts, full_width):
    """Native alpha falloff across the authored ribbon; no external image."""
    if not hasattr(p,'_materials'):return
    mat=p._material(fill)
    if mat.get('wall_scuff_w4'):return
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap')
    separate=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],separate.inputs[0])
    x,y=separate.outputs['X'],separate.outputs['Y']
    def op(kind,a,b=None):
        node=nodes.new('ShaderNodeMath');node.operation=kind
        for i,value in enumerate((a,b)):
            if value is None:continue
            if isinstance(value,(int,float)):node.inputs[i].default_value=value
            else:links.new(value,node.inputs[i])
        return node.outputs[0]
    nearest=None
    for a,b in zip(pts,pts[1:]):
        dx=b[0]-a[0];dy=b[1]-a[1];den=dx*dx+dy*dy
        px=op('SUBTRACT',x,a[0]);py=op('SUBTRACT',y,a[1])
        t=op('DIVIDE',op('ADD',op('MULTIPLY',px,dx),op('MULTIPLY',py,dy)),den)
        t=op('MAXIMUM',0,op('MINIMUM',1,t))
        ex=op('SUBTRACT',px,op('MULTIPLY',t,dx));ey=op('SUBTRACT',py,op('MULTIPLY',t,dy))
        d2=op('ADD',op('MULTIPLY',ex,ex),op('MULTIPLY',ey,ey))
        nearest=d2 if nearest is None else op('MINIMUM',nearest,d2)
    distance=op('SQRT',op('MAXIMUM',nearest,0))
    t=op('MAXIMUM',0,op('MINIMUM',1,op('DIVIDE',op('SUBTRACT',full_width*.5,distance),full_width*.20)))
    feather=op('MULTIPLY',op('MULTIPLY',t,t),op('SUBTRACT',3,op('MULTIPLY',2,t)))
    mix=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    if mix.inputs[0].is_linked:
        link=mix.inputs[0].links[0];base=link.from_socket;links.remove(link)
    else:base=mix.inputs[0].default_value
    links.new(op('MULTIPLY',base,feather),mix.inputs[0])
    mat['wall_scuff_w4']='W5: flat inner60percent; outer20percent edge falloff per side'


def _draw_observed_scuff_w4(p, pigment, opacity, width, pts, index):
    # Existing source-directed coarse path and pigment are retained. The
    # source has broad, broken abrasions rather than W2's uniform hairline.
    full_width=width*(3.35+.85*(.5+.5*sin(index*1.93)))
    a,b=pts[0],pts[-1]
    def tone(gain):return pigment+format(round(255*opacity*gain),'02x')
    g=p.grad((*a,*b),[(0,tone(0)),(.17,tone(.75)),
                (.55,tone(1)),(.86,tone(.65)),(1,tone(0))])
    for shape in _scuff_ribbon_shapes_w4(pts,full_width,index):_poly(p,shape,g)
    _scuff_body_opacity_w5(p,g,pigment,pts)
    _scuff_softness_w4(p,g,pts,full_width)


def _seam_profile_w4(half, reach, at, seed):
    """Unequal broad lobes in the exact W3 seam-local envelope and placement."""
    profiles=[
      [(-1,.10),(-.86,.55),(-.56,.58),(-.45,.94),(-.14,1),(.13,.92),(.25,.66),(.58,.76),(.80,.53),(1,.18),(.57,-.05),(.16,-.18),(-.39,-.13),(-.79,.03)],
      [(-1,.11),(-.81,.82),(-.57,.93),(-.31,.76),(-.20,.36),(.07,.32),(.19,.91),(.48,1),(.76,.82),(1,.16),(.66,.02),(.25,-.10),(-.24,-.18),(-.76,-.03)],
      [(-1,.10),(-.86,.43),(-.61,.45),(-.49,.82),(-.27,.89),(-.01,.74),(.19,.78),(.30,1),(.57,.94),(.81,.40),(1,.18),(.69,-.05),(.30,-.18),(-.19,-.08),(-.72,.02)],
      [(-1,.12),(-.83,.75),(-.63,.86),(-.39,.79),(-.18,.94),(.06,1),(.26,.83),(.41,.84),(.59,.48),(.81,.49),(1,.17),(.61,-.11),(.18,-.18),(-.36,-.08),(-.78,.03)],
      [(-1,.11),(-.88,.38),(-.66,.46),(-.48,.91),(-.22,1),(.02,.83),(.12,.49),(.34,.43),(.53,.76),(.76,.74),(1,.18),(.72,.01),(.31,-.18),(-.16,-.13),(-.68,-.01)]
    ]
    selector=int((at*.71+half*13.0+reach*5.0+seed*.001)%len(profiles))
    return [(u*half,v*reach if v>.18 else v) for u,v in profiles[selector]]


def _observed_wall_wear_w2(p):
    """Sparse authored source8098 paint losses, never a texture input.

    Approximate visible contour groups are expressed in the existing960x540
    room space. Keep M's broad pigment/illumination; do not reuse W1 fractured
    noise. Unequal alpha ramps weaken selected ends instead of outlining radial
    icons. This helper makes no RNG calls. Source-frame rendering is still a gate.
    """
    # (group, pigment, peak opacity, irregular closed projected silhouette).
    losses=[('L_top_dark', '11162d', 0.31,
  [(359, 0), (371, 3), (376, 9), (382, 11), (379, 15), (369, 10), (366, 13), (362, 8)]),
 ('L_top_pale', '92808f', 0.2,
  [(379.433, -0.12), (391.583, 3.24), (390.233, 8.84), (399.683, 13.32), (398.333, 18.92),
   (390.233, 16.68), (388.883, 12.2), (383.483, 13.32), (382.133, 6.6)]),
 ('L_above_vent', 'a38c98', 0.2,
  [(409.362, 22.16), (419.122, 23.28), (424.002, 27.76), (422.782, 33.36), (427.662, 37.84),
   (422.782, 36.72), (415.462, 32.24), (414.242, 27.76), (410.582, 28.88)]),
 ('L_upper_right', '927b8d', 0.15,
  [(442, 35), (448, 36), (447, 42), (451, 46), (447, 49), (444, 45), (444, 40), (441, 39)]),
 ('L_long_peel', '9b8391', 0.24,
  [(274.362, 75.822), (280.682, 77.862), (285.422, 75.822), (291.742, 80.922), (288.582, 83.982),
   (294.902, 91.122), (287.002, 89.082), (287.002, 98.262), (280.682, 92.142), (280.682, 86.022),
   (275.942, 82.962)]),
 ('L_thin_peel', '9b879c', 0.24,
  [(268.897, 118.65), (272.617, 117.6), (272.617, 123.9), (270.137, 128.1), (270.137, 134.4),
   (265.177, 132.3), (266.417, 127.05)]),
 ('L_small_warm', '9d8190', 0.18,
  [(289.056, 109.317), (295.306, 111.617), (297.806, 109.317), (301.556, 113.917), (296.556, 115.067),
   (294.056, 121.967), (290.306, 119.667), (291.556, 115.067), (287.806, 115.067)]),
 ('L_dark_return', '10152c', 0.44,
  [(297.12, 133.062), (300.48, 128.982), (299.36, 125.922), (302.72, 122.862), (307.2, 124.902),
   (310.56, 122.862), (310.56, 127.962), (316.16, 130.002), (312.8, 134.082), (306.08, 132.042),
   (301.6, 136.122), (299.36, 140.202)]),
 ('L_side_vent', '967e8f', 0.19,
  [(459, 84), (464, 85), (463, 92), (467, 96), (465, 101), (461, 98), (462, 94), (458, 91)]),
 ('L_side_dark', '10152c', 0.39,
  [(475, 124), (479, 127), (479, 132), (482, 137), (480, 143), (482, 151), (479, 148), (476, 142),
   (476, 135), (473, 131)]),
 ('L_side_peel', '9a8190', 0.2,
  [(462.11, 131.725), (468.86, 134.025), (470.21, 139.775), (476.96, 140.925), (478.31, 148.975),
   (474.26, 152.425), (468.86, 147.825), (470.21, 143.225), (464.81, 140.925), (459.41, 135.175)]),
 ('L_corner_sliver', '8e778e', 0.17,
  [(498, 111), (501, 115), (500, 122), (503, 127), (501, 131), (498, 125), (496, 123), (498, 118)]),
 ('L_blue_flake', 'a9acbc', 0.24,
  [(369.685, 245.415), (373.735, 249.015), (377.785, 244.215), (381.835, 247.815), (381.835, 253.815),
   (387.235, 253.815), (389.935, 259.815), (384.535, 258.615), (381.835, 264.615), (377.785, 259.815),
   (375.085, 264.615), (372.385, 257.415), (368.335, 255.015)]),
 ('L_lower_dark', '111a3b', 0.33,
  [(369, 270), (371, 273), (370, 279), (373, 284), (369, 285), (366, 281), (367, 276), (365, 273)]),
 ('L_blue_right', '172341', 0.27,
  [(440, 230), (442, 233), (441, 239), (444, 242), (442, 247), (439, 243), (439, 238), (437, 235)]),
 ('R_upper_dark', '10142b', 0.32,
  [(624, 38), (630, 34), (636, 27), (640, 28), (637, 34), (631, 37), (627, 41), (622, 42)]),
 ('R_upper_pale', '947f91', 0.16,
  [(650, 17), (657, 15), (656, 20), (653, 22), (654, 27), (650, 26), (648, 22)]),
 ('R_pink_cluster', '9b7e8d', 0.23,
  [(643.136, 109.018), (653.286, 107.838), (654.736, 112.558), (661.986, 111.378), (663.436, 117.278),
   (657.636, 118.458), (654.736, 124.358), (651.836, 119.638), (646.036, 120.818), (647.486, 114.918),
   (641.686, 113.738)]),
 ('R_dark_return', '10162d', 0.42,
  [(659, 146), (662, 141), (663, 137), (666, 138), (668, 135), (671, 139), (677, 138), (676, 142),
   (671, 145), (667, 144), (664, 149), (661, 153)]),
 ('R_thin_peel', '968394', 0.21,
  [(633.271, 151.743), (638.471, 148.443), (641.071, 149.543), (638.471, 155.043), (638.471, 160.543),
   (633.271, 160.543), (631.971, 156.143)]),
 ('R_seam_scuff', '10142a', 0.31,
  [(688, 121), (697, 118), (700, 115), (707, 116), (706, 120), (700, 121), (696, 125), (690, 124),
   (683, 126)]),
 ('R_under_picture', '0c1329', 0.34,
  [(785, 123), (790, 119), (793, 115), (798, 116), (801, 119), (797, 122), (791, 123), (786, 126),
   (780, 127)]),
 ('R_right_dark', '0d142b', 0.26,
  [(910, 145), (918, 142), (923, 143), (927, 141), (931, 143), (928, 145), (919, 147), (912, 147),
   (907, 150)]),
 ('R_mid_quiet', '8a7c91', 0.12,
  [(809, 142), (816, 140), (820, 141), (820, 145), (815, 145), (811, 148), (806, 148)]),
 ('R_lower_left_dark', '11162d', 0.39,
  [(639, 245), (644, 246), (647, 251), (651, 251), (653, 256), (649, 260), (644, 258), (642, 254),
   (639, 252)]),
 ('R_lower_warm', '97818e', 0.19,
  [(680.987, 241.175), (687.487, 238.875), (691.388, 243.475), (691.388, 249.225), (686.188, 250.375),
   (683.587, 256.125), (679.688, 252.675), (682.288, 248.075)]),
 ('R_lower_seam', '13172d', 0.35,
  [(701, 254), (704, 250), (708, 252), (710, 257), (714, 259), (712, 263), (707, 263), (706, 258),
   (702, 259)]),
 ('R_lower_band', '10162c', 0.29,
  [(779, 257), (786, 254), (789, 250), (792, 252), (791, 257), (786, 259), (780, 259), (774, 262)]),
 ('R_lower_right_dark', '10152c', 0.26,
  [(823, 232), (830, 230), (834, 227), (840, 229), (837, 232), (831, 234), (824, 235), (820, 236)]),
 ('R_low_pale', '8f7b8c', 0.12,
  [(890, 256), (895, 253), (899, 255), (898, 260), (894, 260), (891, 264), (889, 262)]),
 ('R_bottom_dark', '0d142b', 0.24,
  [(932, 269), (940, 265), (944, 266), (947, 270), (943, 271), (939, 270), (934, 273), (928, 274)]),
 ('R_corner_upper', '8f788c', 0.15,
  [(564, 47), (567, 43), (569, 46), (568, 51), (571, 54), (569, 57), (565, 54), (566, 50)])]
    for label,pigment,opacity,shape in losses:
        x0=min(v[0] for v in shape);x1=max(v[0] for v in shape)
        y0=min(v[1] for v in shape);y1=max(v[1] for v in shape)
        def tone(gain):return pigment+format(round(255*opacity*gain),'02x')
        g=p.grad((x0,y0,x1,y1),[(0,tone(.18)),(.28,tone(.91)),
                    (.57,tone(1)),(.84,tone(.62)),(1,tone(.05))])
        _poly(p,shape,g)
        gain={'L_long_peel':1.60,'L_top_pale':1.05,
              'L_above_vent':.90,'R_pink_cluster':.65}.get(label,1.30)
        _wall_loss_opacity_u(p,g,gain=gain)
        _wall_loss_edge_v(p,g,shape)

    # Open source-positioned traces: mostly descending on the left plane,
    # ascending on the right. Blank panel areas receive no new noise field.
    scuffs=[
      ('a8a0b8',.15,.37,[(254,49),(261,53),(268,58)]),
      ('aaa0b6',.16,.36,[(264,58),(271,63),(276,67)]),
      ('a99eaf',.19,.44,[(276,73),(287,77),(295,79)]),
      ('b1a3ad',.14,.37,[(294,76),(302,79),(312,81)]),
      ('a899a8',.15,.37,[(318,84),(326,87),(334,90)]),
      ('9d98ae',.18,.40,[(320,95),(330,98),(339,101)]),
      ('a6a0b3',.18,.42,[(325,105),(334,109),(343,112)]),
      ('aaa3b6',.17,.36,[(326,115),(334,118),(340,121)]),
      ('0c142a',.32,.48,[(300,101),(306,103),(311,103)]),
      ('0d142c',.34,.50,[(312,98),(318,100),(323,101)]),
      ('1a1b32',.26,.40,[(257,106),(264,104),(270,103)]),
      ('9b9caf',.14,.38,[(233,94),(239,98),(246,101)]),
      ('9391aa',.16,.36,[(241,124),(249,127),(260,130)]),
      ('aba2b0',.13,.35,[(289,135),(296,137),(304,138)]),
      ('9e96a8',.16,.42,[(309,141),(319,146),(327,148)]),
      ('aaa1b2',.12,.38,[(430,92),(438,95),(447,98)]),
      ('9d92a8',.17,.40,[(466,107),(478,112),(487,115)]),
      ('9892a5',.18,.41,[(474,119),(485,122),(499,127)]),
      ('aaa1b4',.14,.40,[(482,139),(490,144),(500,146)]),
      ('b6bed1',.21,.38,[(365,224),(374,227),(384,230)]),
      ('c0c8d6',.22,.41,[(376,238),(386,242),(399,246)]),
      ('9caeca',.17,.38,[(404,230),(414,234),(426,237)]),
      ('bcc3d0',.16,.37,[(418,251),(427,253),(435,254)]),
      ('1d2949',.31,.47,[(363,263),(368,264),(372,266)]),
      ('a49aaa',.14,.39,[(626,102),(636,99),(647,96)]),
      ('a69bab',.16,.39,[(642,108),(649,106),(661,103)]),
      ('a198ac',.17,.41,[(667,111),(678,108),(688,105)]),
      ('a69cab',.16,.40,[(683,124),(696,120),(707,117)]),
      ('b0a1b0',.17,.37,[(690,134),(700,132),(711,129)]),
      ('aaa0b4',.13,.38,[(684,148),(693,146),(702,144)]),
      ('10142a',.32,.51,[(676,119),(685,116),(694,113)]),
      ('0c1229',.32,.47,[(735,127),(740,124),(748,120)]),
      ('171a30',.23,.40,[(762,151),(775,148),(788,147)]),
      ('9e92a4',.10,.35,[(793,137),(805,135),(819,132)]),
      ('93889f',.11,.37,[(827,130),(837,128),(850,126)]),
      ('9c91a4',.12,.40,[(875,141),(889,138),(901,137)]),
      ('8d829a',.13,.39,[(915,156),(928,153),(946,150)]),
      ('a096a7',.14,.42,[(625,239),(638,237),(650,233)]),
      ('8e879f',.12,.38,[(759,238),(772,235),(787,234)]),
      ('9290a8',.12,.41,[(789,248),(807,245),(823,243)]),
      ('8d899e',.13,.38,[(839,260),(852,258),(866,256)]),
    ]
    for index,(pigment,opacity,width,pts) in enumerate(scuffs):
        _draw_observed_scuff_w4(p,pigment,opacity,width,pts,index)


def _seam_cluster_envelope_r10e(value, intervals):
    """Coarse authored occupancy zones, not pixel masks or per-frame fitting."""
    result=0.
    for lo,hi in intervals:
        if lo<=value<=hi:
            t=min(1.,4.*(value-lo)/(hi-lo),4.*(hi-value)/(hi-lo))
            result=max(result,t*t*(3.-2.*t))
    return result


def _seam_wear_strength_r10e(a,b,x,y):
    """One surface-space hierarchy for the overly even pale seam chains.

    Three actual R10M keys support different upper-left and right-wall wear
    classes. Lower-left blue seam and left vertical chains are deliberately
    retained. The coarse occupancy intervals are authored interpretations
    of visible groups, not exact reconstructed source flake positions.
    Values are fixed on the same wall; there is no frame or camera input.
    """
    key=tuple(round(v,3) for v in (*a,*b))
    if key==(226.,-24.87,509.,76.):
        if x<305.:return 1.
        intervals=((314.,345.),(357.,398.),(416.,449.),(467.,506.))
        value=x;peak=.82;quiet=.10
    elif key==(544.,75.,867.,-28.31):
        intervals=((548.,579.),(602.,627.),(646.,676.),(690.,718.),
                   (751.,778.),(804.,832.),(846.,867.))
        value=x;peak=.64;quiet=.12
    elif key==(544.,189.,867.,142.29):
        intervals=((549.,578.),(612.,640.),(652.,672.),(682.,707.),
                   (748.,773.),(801.,827.),(840.,867.))
        value=x;peak=.60;quiet=.09
    elif key==(598.,-10.,598.,290.):
        intervals=((6.,32.),(73.,96.),(115.,134.),(164.,190.),(240.,265.))
        value=y;peak=.60;quiet=.12
    elif key==(720.,-10.,720.,294.):
        intervals=((3.,37.),(77.,110.),(137.,166.),(217.,245.),(270.,294.))
        value=y;peak=.64;quiet=.12
    elif key==(867.,-10.,867.,297.):
        intervals=((0.,29.),(57.,91.),(129.,163.),(215.,243.),(266.,297.))
        value=y;peak=.64;quiet=.16
    else:
        # Other wall seams, the vault, source scuffs and separate cup return
        # paths retain W5. No broad wall/base-pigment correction is implied.
        return 1.
    return peak*(quiet+(1.-quiet)*_seam_cluster_envelope_r10e(value,intervals))


def _seam_paint_loss(p, paths, seed=486):
    """Retained W4 chip contours with R10E surface-space wear hierarchy.

    The original random sequence and candidate positions are consumed in
    full before visible-occupancy modulation. All531 contours and their draw
    order stay exact, preserving downstream paint depths. Fixed coarse envelopes
    provide quiet gaps and clustered bodies; class-specific pale response
    avoids changing the already reasonable lower-left/left-vertical wear.
    """
    r=random.Random(seed);groups=[[],[],[]]
    palette=('b9adb985','aea3b477','9b92ab69')
    for a,b in paths:
        dx=b[0]-a[0];dy=b[1]-a[1];length=(dx*dx+dy*dy)**.5
        tangent=(dx/length,dy/length);normal=(-tangent[1],tangent[0])
        horizontal=abs(dx)>abs(dy)
        at=r.uniform(2,5)
        while at<length-3:
            at+=r.uniform(3.0,7.5)
            if r.random()<.18:continue
            half=r.uniform(1.10,3.50) if horizontal else r.uniform(.85,3.15)
            side=r.choice([-1,1])
            reach=r.uniform(1.30,3.40) if horizontal else r.uniform(1.10,3.10)
            offset=r.uniform(1.20,2.20) if horizontal else r.uniform(.25,1.10)
            local=_seam_profile_w4(half,reach,at,seed)
            x=a[0]+tangent[0]*at;y=a[1]+tangent[1]*at
            pts=[(x+tangent[0]*u+normal[0]*((v+offset)*side),
                  y+tangent[1]*u+normal[1]*((v+offset)*side)) for u,v in local]
            group=r.randrange(3)
            strength=_seam_wear_strength_r10e(a,b,x,y)
            # Sixteenth-step material sharing bounds the node/object cost.
            # Retained W5 regions take their exact original material.
            level=1. if strength==1. else max(1.,min(16.,round(strength*16)))/16.
            color=palette[group]
            if level!=1.:
                color=color[:6]+format(round(int(color[6:8],16)*level),'02x')
            groups[group].append((pts,color))
    for shapes in groups:
        colors=[]
        for shape,color in shapes:
            _poly(p,shape,color)
            if color not in colors:colors.append(color)
        for color in colors:
            _material_wear(p,color,.25,.54,.34)
            _broken_paint_opacity_r(p,color,gain=2.20)



def _vault_cool_field_q(p, fill):
    """One broad cool illumination lobe on the authored door face.

    This addresses the observed lower/right blue rise independently of the
    dark upper paint. Coordinates and six scalar controls are not a raster.
    The material is unique to this face and follows CanvasUV during camera motion.
    """
    if not hasattr(p,'_materials'):return
    mat=p._material(fill);nodes=mat.node_tree.nodes;links=mat.node_tree.links
    em=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap')
    sep=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],sep.inputs[0])
    def math(op,a,b=None):
        n=nodes.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:links.new(v,n.inputs[i])
        return n.outputs[0]
    dx=math('DIVIDE',math('SUBTRACT',sep.outputs['X'],124),32)
    dy=math('DIVIDE',math('SUBTRACT',sep.outputs['Y'],165),70)
    exponent=math('ADD',math('MULTIPLY',dx,dx),math('MULTIPLY',dy,dy))
    weight=math('POWER',2.718281828459045,math('MULTIPLY',exponent,-1))
    field=nodes.new('ShaderNodeMixRGB');field.blend_type='MULTIPLY'
    field.inputs[0].default_value=1;field.inputs[1].default_value=(.004,.007,.025,1)
    links.new(weight,field.inputs[2])
    add=nodes.new('ShaderNodeMixRGB');add.blend_type='ADD';add.inputs[0].default_value=1
    old=em.inputs['Color'].links[0];base=old.from_socket;links.remove(old)
    links.new(base,add.inputs[1]);links.new(field.outputs[0],add.inputs[2])
    links.new(add.outputs[0],em.inputs['Color'])
    mat['vault_q_broad_field']='single cool lobe; no image input'


def _vault_paint_losses_q(p):
    """Sparse source-positioned broken paint groups, in door design space."""
    losses=[('99a0bd', 0.23, [(1, 131), (5, 130), (9, 132), (13, 131), (17, 133), (14, 135), (10, 134), (7, 136), (4, 133), (0, 134)]), ('a5adc5', 0.26, [(40, 135), (46, 136), (50, 135), (55, 137), (59, 138), (56, 140), (50, 139), (47, 141), (44, 138)]), ('9ba9c4', 0.2, [(75, 140), (80, 140), (83, 142), (87, 141), (91, 144), (88, 145), (84, 144), (80, 145), (78, 143)]), ('a6acc6', 0.2, [(123, 144), (128, 144), (131, 146), (137, 146), (140, 149), (134, 149), (131, 148), (127, 149), (126, 147)]), ('96a4c2', 0.21, [(174, 153), (177, 151), (179, 153), (179, 156), (182, 159), (179, 161), (178, 157), (175, 156)]), ('98a7c6', 0.18, [(171, 165), (175, 164), (177, 167), (175, 169), (175, 173), (172, 172), (173, 168)]), ('a7b0c9', 0.17, [(165, 178), (168, 177), (171, 179), (170, 183), (167, 184), (168, 181)]), ('98a6c5', 0.17, [(149, 204), (152, 201), (154, 202), (153, 207), (150, 209), (148, 207)]), ('9ca9c7', 0.18, [(126, 231), (132, 230), (135, 231), (133, 233), (129, 233), (127, 235), (124, 234)]), ('92a0bb', 0.16, [(67, 247), (72, 247), (75, 249), (80, 249), (81, 251), (76, 251), (73, 250), (69, 251)]), ('8794b0', 0.14, [(20, 258), (26, 259), (30, 258), (34, 260), (31, 262), (27, 261), (25, 263), (21, 261)]), ('8294b5', 0.12, [(57, 205), (64, 204), (68, 207), (66, 209), (61, 208), (58, 209)]), ('8194b6', 0.13, [(100, 190), (105, 189), (108, 191), (114, 191), (116, 194), (112, 196), (108, 194), (104, 195), (102, 192)]), ('0c1230', 0.19, [(90, 121), (95, 120), (96, 123), (101, 124), (99, 127), (94, 126), (92, 128), (89, 125)]), ('101737', 0.18, [(71, 218), (75, 215), (79, 217), (78, 221), (82, 223), (79, 226), (74, 225), (74, 222)])]
    for pigment,alpha,shape in losses:
        x0=min(x for x,y in shape);x1=max(x for x,y in shape)
        y0=min(y for x,y in shape);y1=max(y for x,y in shape)
        def tint(t):return pigment+format(round(255*alpha*t),'02x')
        g=p.grad((x0,y0,x1,y1),[(0,tint(.12)),(.30,tint(.92)),
                    (.63,tint(1)),(.85,tint(.53)),(1,tint(.08))])
        _poly(p,shape,g)
        _broken_paint_opacity_r(p,g,gain=1.55)


def _observed_wear_regions_u(p):
    """Additional broad wall-paint groups, native coarse authored envelopes."""
    groups=[
      ('898496',.18,[(368,-3),(379,0),(381,4),(389,3),(392,9),(387,14),(381,12),(379,8),(374,10),(371,6)]),
      ('927d8c',.20,[(407,22),(413,24),(414,29),(419,31),(418,35),(414,33),(412,29),(408,29)]),
      ('8c788c',.17,[(432,43),(439,44),(443,47),(445,52),(441,54),(438,50),(434,51),(435,47)]),
      ('0e1830',.35,[(254,116),(261,113),(265,116),(263,122),(258,123),(255,128),(251,126),(254,122)]),
      ('8990a5',.18,[(279,140),(287,140),(289,145),(295,147),(294,152),(289,150),(284,153),(283,147),(279,146)]),
      ('92a6bc',.23,[(371,213),(376,215),(379,224),(384,223),(387,230),(383,234),(380,232),(379,239),(374,236),(373,229),(369,225)]),
      ('95adc4',.22,[(388,235),(391,237),(393,244),(397,246),(395,250),(391,249),(389,254),(386,249),(384,247),(386,242)]),
      ('19274a',.30,[(424,238),(430,240),(431,248),(437,250),(438,258),(433,260),(430,255),(427,255),(426,248),(422,244)]),
      ('213151',.27,[(405,269),(410,267),(413,272),(416,273),(414,280),(410,279),(407,283),(404,279)]),
      ('88798d',.17,[(561,30),(566,33),(566,38),(573,39),(574,44),(569,47),(565,42),(562,43),(559,38)]),
      ('847185',.17,[(567,126),(574,127),(578,133),(584,132),(587,138),(583,141),(580,138),(575,141),(574,135),(569,133)]),
      ('908093',.21,[(621,237),(628,237),(633,241),(638,240),(641,245),(636,248),(631,245),(628,248),(623,244),(619,244)]),
      ('908092',.21,[(658,242),(663,241),(667,247),(671,248),(672,254),(668,257),(665,253),(660,254),(661,248),(657,247)]),
      ('918292',.18,[(674,263),(679,261),(683,264),(686,269),(681,272),(677,269),(673,269)]),
      ('14182d',.26,[(748,267),(753,263),(758,264),(760,270),(756,273),(749,273),(746,277),(743,274)]),
      ('877989',.14,[(832,278),(839,276),(842,280),(848,282),(845,285),(840,283),(836,285),(830,282)])]
    for pigment,opacity,shape in groups:
        x0=min(x for x,y in shape);x1=max(x for x,y in shape)
        y0=min(y for x,y in shape);y1=max(y for x,y in shape)
        def color(k):return pigment+format(round(255*opacity*k),'02x')
        fill=p.grad((x0,y0,x1,y1),[(0,color(.18)),(.20,color(.80)),
                    (.48,color(1)),(.80,color(.76)),(1,color(.10))])
        _poly(p,shape,fill)
        _wall_loss_opacity_u(p,fill)
        _wall_loss_edge_v(p,fill,shape)


def _wall_illumination_field(p):
    """Low-order source-measured illumination on native wall layers only.

    Six scalar coefficients per channel/side replace repeated global color
    guesses. No raster is sampled here. The coefficients are fitted from QA
    medians; qa/wall_field_fit_r08.json records the masks and uncertainty.
    Copied materials isolate subsequent window/door/props/floor materials.
    """
    if not hasattr(p,'_materials'):
        return
    import bpy
    from native_canvas import _inverse, _affine_point
    name='GravityWallIlluminationR08C'
    group=bpy.data.node_groups.get(name)
    if group is None:
        group=bpy.data.node_groups.new(name,'ShaderNodeTree')
        group.interface.new_socket(name='Factor',in_out='OUTPUT',socket_type='NodeSocketColor')
        nodes=group.nodes;links=group.links
        output=nodes.new('NodeGroupOutput')
        coordinates=nodes.new('ShaderNodeUVMap');coordinates.uv_map='RoomDesignUV'
        separate=nodes.new('ShaderNodeSeparateXYZ')
        links.new(coordinates.outputs['UV'],separate.inputs[0])
        def math(op,a,b=None):
            n=nodes.new('ShaderNodeMath');n.operation=op
            for index,value in enumerate((a,b)):
                if value is None:continue
                if isinstance(value,(int,float)):n.inputs[index].default_value=value
                else:links.new(value,n.inputs[index])
            return n.outputs[0]
        x=separate.outputs['X'];y=separate.outputs['Y']
        u=math('DIVIDE',math('SUBTRACT',x,480),250)
        v=math('DIVIDE',math('SUBTRACT',y,145),145)
        u=math('MAXIMUM',-1.1,math('MINIMUM',1.8,u))
        v=math('MAXIMUM',-1.0,math('MINIMUM',1.0,v))
        basis=[1,u,v,math('MULTIPLY',u,v),math('MULTIPLY',u,u),math('MULTIPLY',v,v)]
        coefficients={
            'left':[
                [.2304349148,1.2183636539,.3821169167,.1492620746,.1407297059,-.4549785651],
                [-.0416344644,.9582259991,.1704129692,-.4587403057,.4726149557,-.3906948578],
                [-.1568213764,.1872010843,-.0790909192,-.7890862097,.3796011275,-.3442239814]],
            'right':[
                [1.2279451186,-2.7175352676,.8695141050,-.2879849898,.9492083042,-.2465474661],
                [1.1223701412,-2.4083510194,.7713069256,-.2923569607,.7878051852,-.1823294853],
                [.7086941235,-1.2196391534,.3966011863,.0393652266,.2104852665,-.3265175324]]}
        fields={}
        for side,channels in coefficients.items():
            combine=nodes.new('ShaderNodeCombineXYZ')
            for i,c in enumerate(channels):
                value=c[0]
                for coefficient,term in zip(c[1:],basis[1:]):
                    value=math('ADD',value,math('MULTIPLY',coefficient,term))
                factor=math('POWER',2.718281828459045,value)
                factor=math('MAXIMUM',.25,math('MINIMUM',1.8,factor))
                links.new(factor,combine.inputs[i])
            fields[side]=combine.outputs[0]
        side_mix=nodes.new('ShaderNodeMixRGB');side_mix.blend_type='MIX'
        links.new(math('GREATER_THAN',x,527),side_mix.inputs[0])
        links.new(fields['left'],side_mix.inputs[1]);links.new(fields['right'],side_mix.inputs[2])
        # The two raised corner strips were measured separately and already
        # have matching values. They are outside the fitted wall-panel mask.
        active=math('MAXIMUM',math('LESS_THAN',x,508.5),math('GREATER_THAN',x,544.5))
        corner_mix=nodes.new('ShaderNodeMixRGB');corner_mix.blend_type='MIX'
        links.new(active,corner_mix.inputs[0]);corner_mix.inputs[1].default_value=(1,1,1,1)
        links.new(side_mix.outputs[0],corner_mix.inputs[2]);links.new(corner_mix.outputs[0],output.inputs['Factor'])
    copies={};inverse_canvas=_inverse(p.c.matrix)
    for obj in list(p.collection.all_objects):
        if obj.type!='MESH' or obj.get('canvas_order',0)<=1:continue
        # All layers, including locally transformed glow ellipses, share the
        # room's authored coordinates. This keeps illumination attached to
        # the room during the actual8058–8117 camera movement and overscan.
        design_uv=obj.data.uv_layers.new(name='RoomDesignUV')
        for loop in obj.data.loops:
            vertex=obj.data.vertices[loop.vertex_index].co
            design_uv.data[loop.index].uv=_affine_point(inverse_canvas,(vertex.x,-vertex.y))
        old=obj.data.materials[0]
        if old.name not in copies:
            new=old.copy();new.name=old.name+'_wall_lit'
            nodes=new.node_tree.nodes;links=new.node_tree.links
            em=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
            correction=nodes.new('ShaderNodeGroup');correction.node_tree=group
            multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1
            if em.inputs['Color'].is_linked:
                link=em.inputs['Color'].links[0];source=link.from_socket;links.remove(link)
                links.new(source,multiply.inputs[1])
            else:multiply.inputs[1].default_value=em.inputs['Color'].default_value
            links.new(correction.outputs['Factor'],multiply.inputs[2]);links.new(multiply.outputs[0],em.inputs['Color'])
            new['native_low_order_wall_illumination']=True;copies[old.name]=new
        obj.data.materials[0]=copies[old.name]


FLOOR_FIELD = {
    # Fitted against 401 median source samples, excluding actor and contact
    # details. These are a few shader parameters, never source image pixels.
    # Full method and predicted errors: qa/floor_field_fit_r04.json.
    'y_knots': (320.,350.,410.,470.,550.),
    'base_linear_rgb': (
        (.0092159213,.0114165008,.0590097839),
        (.0205963788,.0286006914,.0804386578),
        (.0162114224,.0237611552,.0726698915),
        (.0150536477,.0223487864,.0692305349),
        (.0219204696,.0297185451,.0771585996)),
    'warm': (452.8887414,343.4014880,196.5165409,21.1530374,3.6588816,
             (.1978524995,.1829973587,.1612172754)),
    'cool': (439.4966439,365.0,234.1409006,158.8653557,2.0,
             (.0285559939,.0419452249,.0859369658)),
}


def _encode_linear_rgb(values):
    return tuple(12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055
                 for c in values)+(1.,)


def _floor_lighting(p, fill):
    """Replace opaque glow overlays with two fitted fields in the floor shader.

    Each field is exp(-elliptical_radius ** power), scaled in linear RGB.
    The blue ambient field extends into the foreground; the warm field is
    localized around the source contact area and has no opacity plateau.
    """
    if not hasattr(p,'_materials'):
        return
    mat=p._material(fill);nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap')
    separate=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],separate.inputs[0])
    old=emission.inputs['Color'].links[0]
    color_socket=old.from_socket;links.remove(old)
    def math_node(operation,a,b=None):
        node=nodes.new('ShaderNodeMath');node.operation=operation
        for index,value in enumerate((a,b)):
            if value is None:continue
            if isinstance(value,(int,float)):node.inputs[index].default_value=value
            else:links.new(value,node.inputs[index])
        return node.outputs[0]
    for field in (FLOOR_FIELD['warm'],FLOOR_FIELD['cool']):
        cx,cy,sx,sy,power,coefficient=field
        dx=math_node('DIVIDE',math_node('SUBTRACT',separate.outputs['X'],cx),sx)
        dy=math_node('DIVIDE',math_node('SUBTRACT',separate.outputs['Y'],cy),sy)
        radius2=math_node('ADD',math_node('MULTIPLY',dx,dx),math_node('MULTIPLY',dy,dy))
        exponent=radius2 if power==2 else math_node('POWER',radius2,power/2)
        value=math_node('POWER',2.718281828459045,math_node('MULTIPLY',exponent,-1))
        field_color=nodes.new('ShaderNodeMixRGB');field_color.blend_type='MULTIPLY'
        field_color.inputs[0].default_value=1
        field_color.inputs[1].default_value=(*coefficient,1)
        links.new(value,field_color.inputs[2])
        addition=nodes.new('ShaderNodeMixRGB');addition.blend_type='ADD'
        addition.inputs[0].default_value=1
        links.new(color_socket,addition.inputs[1]);links.new(field_color.outputs['Color'],addition.inputs[2])
        color_socket=addition.outputs['Color']
    links.new(color_socket,emission.inputs['Color'])
    mat['analytic_floor_field']='R04: two fitted scalar fields; no raster inputs'


def _observed_tallies_s(p):
    """Ten irregular rows of source-observed counting marks.

    The low-resolution source does not establish every glyph. Groups of upright strokes with ascending crossing slashes
+    are visible. Exact counts in individual compressed groups remain uncertain.
+    Keep the observed10rows and irregularity, not the S/T horizontal-bar topology.
    Reuse the existing native chalk emitter, batching its triangles by tone.
    """
    from head_native import draw_chalk_path
    local=random.Random(809810)
    class ChalkBatch:
        def __init__(self):self.c=p.c;self.parts={}
        def _emit(self,triangles,color,matrix,clips,label):
            assert matrix==p.c.matrix and clips==p.c.clips
            self.parts.setdefault(color,[]).extend(triangles)
    batch=ChalkBatch();halos=[]
    # Coarse row controls only: left/top, group count, horizontal pitch,
    # and vertical drift per group. Glyph correspondence is uncertain.
    rows=[(244,175.5,8,9.3,.74),(238.5,185.8,10,10.1,.65),
          (244,196.4,12,8.7,.62),(243,207.0,10,9.7,.54),
          (243,217.5,10,9.1,.43),(242,228.2,10,9.6,.34),
          (241.7,239.0,10,9.6,.29),(237.8,249.8,12,9.1,.24),
          (237.5,261.0,11,9.4,.13),(236.8,272.2,12,9.3,.08)]
    for row,(left,top,count,pitch,drift) in enumerate(rows):
        for col in range(count):
            x=left+col*pitch+local.uniform(-.65,.65)
            y=top+col*drift+local.uniform(-.8,.8)
            sx=local.uniform(.84,1.14);sy=local.uniform(.84,1.13)
            lean=local.uniform(-.17,.13)
            # Four uneven uprights and one crossing gesture. Some broken
            # sticks are intentionally shorter; no font or image is used.
            paths=[[(.15,.3),(-.1,7.2)],[(1.8,.15),(1.65,7.0)],
                   [(3.5,.6),(3.35,7.5)],[(5.0,1.1),(4.85,7.4)],
                   [(-.8,5.5),(6.1,2.0)]]
            if (row*7+col)%5==1:
                paths[1]=[(1.8,.6),(1.65,5.9)]
                paths[3]=[(5.0,2.0),(4.85,7.0)]
            if (row*7+col)%7==3:
                paths[2]=[(3.5,.8),(3.35,5.6)]
            for k,pts in enumerate(paths):
                coords=[]
                for xx,yy in pts:
                    coords.append((x+sx*xx+lean*yy+local.uniform(-.30,.30),
                                   y+sy*yy+local.uniform(-.45,.45)))
                q=[*coords[0],*coords[1:]];width=local.uniform(.98,1.34)
                halos.append(coords)
                draw_chalk_path(batch,q,width,seed=809800+row*100+col*5+k,
                                tones=('aebcd544','c4ccdf66','879ab832','b5c3d543'))
    _batch_lines(p,halos,'afbadb0b',2.35)
    for color,triangles in batch.parts.items():
        p._emit(triangles,color,p.c.matrix,p.c.clips,'background_counting_marks')


SUN_ARCS=(
    ([471.2,202.0,(468.2,201.6,466.7,203.8,466.9,207.2)],.80),
    ([466.9,207.2,(467.1,210.8,468.8,213.7,471.6,214.1)],1.0),
    ([471.6,214.1,(474.5,214.4,476.7,212.6,476.5,208.7)],.30),
    ([476.5,208.7,(476.3,205.0,474.9,202.4,471.2,202.0)],.14),
)
SUN_RAYS=(
    ([469.4,201.9,(469.2,200.0),(469.1,198.2)],1.0),
    ([467.4,203.0,(465.7,201.8),(464.4,199.9)],.95),
    ([467.0,207.5,(464.4,207.3),(462.4,207.1)],1.0),
    ([468.0,212.4,(465.9,213.7),(464.3,215.0)],.80),
    ([470.0,213.8,(469.5,216.8),(469.2,219.1)],.90),
    ([473.4,214.0,(473.8,216.8),(474.1,218.7)],.40),
    ([476.0,212.9,(478.0,214.1),(479.6,215.3)],.26),
    ([476.5,208.9,(480.0,209.0)],.19),
    ([475.1,203.4,(476.4,201.7),(477.6,200.2)],.26),
)


def draw_room_sun_annotation(p):
    """Emit softly layered worn pigment, with no lighting/glow effect."""
    for q,strength in SUN_ARCS:
        p.path(q,None,(.48,.38,.22,.030*strength),2.00)
        p.path(q,None,(.48,.38,.22,.110*strength),1.30)
        p.path(q,None,(.392,.314,.176,.560*strength),.62)
    for q,strength in SUN_RAYS:
        p.line(q,(.48,.38,.22,.025*strength),1.80)
        p.line(q,(.48,.38,.22,.090*strength),1.15)
        p.line(q,(.392,.314,.176,.500*strength),.58)


"""Deterministic pigment composition on the retained native floor strokes.

This is an isolated renderer experiment. Authoring curves, geometry, UVs,
camera, illumination and contact field remain fixed. Layer alpha is composed
in the floor's RGB shader rather than sampled through many transparent
surfaces. No images, raster masks or additional geometry are used.
"""
import math
import bpy

_floor_mark_version='V1_floor_mark_pigment_isolated_r10e_1'

_floor_mark_diagonal=[626.,337.,(614.,357.,604.,372.,596.,389.),(583.,413.,562.,446.,550.,466.),(545.,477.)]
_floor_mark_front_arc=[210.,383.,(248.,411.,425.,448.,609.,456.),(765.,467.,889.,472.,1070.,466.)]
_floor_mark_long_diagonal=[-120.,443.,(148.,419.,376.,381.,574.,344.)]
_floor_mark_underlay_divisions=[
    [-250.,348.,(311.,324.),(744.,334.),(1240.,351.)],
    [-250.,380.,(300.,338.),(711.,348.),(1240.,363.)],
    [-250.,454.,(233.,390.),(576.,344.),(812.,322.)],
    [299.,323.,(87.,353.),(-180.,396.)],
    [761.,322.,(893.,349.),(1093.,394.)],
]

def _floor_mark_point(a,b,c,d,t):
    q=1-t
    return tuple(q*q*q*a[i]+3*q*q*t*b[i]+3*q*t*t*c[i]+t*t*t*d[i] for i in range(2))

def _floor_mark_polyline(path,tolerance=.06):
    points=[tuple(path[:2])]
    def flatten(a,b,c,d):
        chord=math.dist(a,d)
        cross=lambda p:abs((d[0]-a[0])*(p[1]-a[1])-(d[1]-a[1])*(p[0]-a[0]))/max(chord,1e-9)
        if max(cross(b),cross(c))<=tolerance:
            points.append(d);return
        ab=tuple((a[i]+b[i])*.5 for i in range(2));bc=tuple((b[i]+c[i])*.5 for i in range(2));cd=tuple((c[i]+d[i])*.5 for i in range(2))
        abc=tuple((ab[i]+bc[i])*.5 for i in range(2));bcd=tuple((bc[i]+cd[i])*.5 for i in range(2));m=tuple((abc[i]+bcd[i])*.5 for i in range(2))
        flatten(a,ab,abc,m);flatten(m,bcd,cd,d)
    for seg in path[2:]:
        if len(seg)==2: points.append(tuple(seg))
        else:flatten(points[-1],tuple(seg[:2]),tuple(seg[2:4]),tuple(seg[4:6]))
    return points

def _floor_mark_linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4

def _floor_mark_make_group():
    name='GravityFloorMarkPigmentR10E'
    if name in bpy.data.node_groups:return bpy.data.node_groups[name]
    group=bpy.data.node_groups.new(name,'ShaderNodeTree')
    group.interface.new_socket(name='Ground',in_out='INPUT',socket_type='NodeSocketColor')
    group.interface.new_socket(name='Color',in_out='OUTPUT',socket_type='NodeSocketColor')
    n,l=group.nodes,group.links
    inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
    uv=n.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    sep=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['UV'],sep.inputs[0]);x,y=sep.outputs['X'],sep.outputs['Y']
    def mathnode(op,*args):
        node=n.new('ShaderNodeMath');node.operation=op
        for i,v in enumerate(args):
            if isinstance(v,(float,int)):node.inputs[i].default_value=v
            else:l.new(v,node.inputs[i])
        return node.outputs[0]
    def line_distance(path):
        pts=_floor_mark_polyline(path);minimum=None
        for a,b in zip(pts,pts[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1];den=dx*dx+dy*dy
            xx=mathnode('SUBTRACT',x,a[0]);yy=mathnode('SUBTRACT',y,a[1])
            t=mathnode('DIVIDE',mathnode('ADD',mathnode('MULTIPLY',xx,dx),mathnode('MULTIPLY',yy,dy)),den)
            t=mathnode('MINIMUM',mathnode('MAXIMUM',t,0.),1.)
            rx=mathnode('SUBTRACT',xx,mathnode('MULTIPLY',t,dx));ry=mathnode('SUBTRACT',yy,mathnode('MULTIPLY',t,dy))
            d2=mathnode('ADD',mathnode('MULTIPLY',rx,rx),mathnode('MULTIPLY',ry,ry))
            minimum=d2 if minimum is None else mathnode('MINIMUM',minimum,d2)
        return mathnode('SQRT',minimum)
    def ellipse_distance(cx,cy,a,b,angle):
        dx=mathnode('SUBTRACT',x,cx);dy=mathnode('SUBTRACT',y,cy);c,s=math.cos(angle),math.sin(angle)
        xx=mathnode('ADD',mathnode('MULTIPLY',dx,c),mathnode('MULTIPLY',dy,s))
        yy=mathnode('ADD',mathnode('MULTIPLY',dx,-s),mathnode('MULTIPLY',dy,c))
        xx=mathnode('ABSOLUTE',xx);yy=mathnode('ABSOLUTE',yy)
        theta=mathnode('ARCTAN2',mathnode('MULTIPLY',yy,a),mathnode('MULTIPLY',xx,b))
        # Solve the nearest ellipse point within the narrow existing ribbon.
        # The previous first-order implicit distance lost ~0.4 design pixels
        # near the high-curvature tips. No per-frame correction is involved.
        for _ in range(4):
            sn=mathnode('SINE',theta);cs=mathnode('COSINE',theta)
            first=mathnode('ADD',mathnode('MULTIPLY',mathnode('MULTIPLY',sn,cs),b*b-a*a),
                mathnode('SUBTRACT',mathnode('MULTIPLY',mathnode('MULTIPLY',xx,sn),a),mathnode('MULTIPLY',mathnode('MULTIPLY',yy,cs),b)))
            second=mathnode('ADD',mathnode('MULTIPLY',mathnode('SUBTRACT',mathnode('MULTIPLY',cs,cs),mathnode('MULTIPLY',sn,sn)),b*b-a*a),
                mathnode('ADD',mathnode('MULTIPLY',mathnode('MULTIPLY',xx,cs),a),mathnode('MULTIPLY',mathnode('MULTIPLY',yy,sn),b)))
            theta=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('SUBTRACT',theta,mathnode('DIVIDE',first,mathnode('MAXIMUM',second,1e-7))),0.),math.pi*.5)
        rx=mathnode('SUBTRACT',xx,mathnode('MULTIPLY',mathnode('COSINE',theta),a))
        ry=mathnode('SUBTRACT',yy,mathnode('MULTIPLY',mathnode('SINE',theta),b))
        return mathnode('SQRT',mathnode('ADD',mathnode('MULTIPLY',rx,rx),mathnode('MULTIPLY',ry,ry)))
    def ramp(socket,stops):
        node=n.new('ShaderNodeValToRGB');node.color_ramp.interpolation='LINEAR'
        for i,(pos,value) in enumerate(stops):
            e=node.color_ramp.elements[i] if i<2 else node.color_ramp.elements.new(pos)
            e.position=pos;e.color=(value,value,value,1.)
        l.new(socket,node.inputs[0]);return node.outputs['Color']
    def pigment(color,distance,width,alpha,under):
        # A quarter-design-pixel shoulder only regularizes the field boundary;
        # retained stroke mesh silhouettes provide actual camera antialiasing.
        profile=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('DIVIDE',mathnode('SUBTRACT',width*.5+.12,distance),.24),0.),1.)
        fac=mathnode('MULTIPLY',profile,alpha)
        node=n.new('ShaderNodeMixRGB');node.blend_type='MIX';l.new(fac,node.inputs[0]);l.new(under,node.inputs[1]);node.inputs[2].default_value=tuple(_floor_mark_linear(int(color[i:i+2],16)/255.) for i in (0,2,4))+(1.,)
        return node.outputs[0]
    diagonal=line_distance(_floor_mark_diagonal);front=line_distance(_floor_mark_front_arc);long=line_distance(_floor_mark_long_diagonal)
    color=inp.outputs['Ground']
    # Retain the faint divisions underneath these opaque strips at crossings.
    # Their original geometry remains visible outside the primary marks.
    for path in _floor_mark_underlay_divisions:
        color=pigment('a6b1cb',line_distance(path),.7,7/255.,color)
    t=mathnode('DIVIDE',mathnode('SUBTRACT',y,337.),143.)
    # Preserve the exact existing width/opacity family and paint order.
    for width,byte in [(8.,2),(6.,3),(4.4,4),(2.9,5),(1.5,5)]:
        a=ramp(t,[(0.,0.),(.24,byte/255.),(.68,byte/255.),(.86,3/255.),(1.,0.)])
        color=pigment('aebdda',diagonal,width,a,color)
        color=pigment('bbc7dd',front,width,byte/255.,color)
    for width,byte in [(5.5,2),(3.5,4),(1.7,5)]:color=pigment('a3b2ce',long,width,byte/255.,color)
    outer=ellipse_distance(638.,363.,286.,37.,.05)
    for width,byte in [(6.,2),(4.2,3),(2.5,4),(1.1,4)]:color=pigment('b5c1dc',outer,width,byte/255.,color)
    inner=ellipse_distance(642.,354.,107.,17.,.045)
    for width,byte in [(3.7,2),(2.1,3),(.8,4)]:color=pigment('b7b0c5',inner,width,byte/255.,color)
    l.new(color,out.inputs['Color'])
    group['gravity_version']=_floor_mark_version;group['reference_images']=0
    group['polyline_segment_counts']=[len(_floor_mark_polyline(p))-1 for p in (_floor_mark_diagonal,_floor_mark_front_arc,_floor_mark_long_diagonal)]
    return group

def _floor_mark_apply(p, floor_fill, first_order, last_order):
    base=p._material(floor_fill)
    material=base.copy();material.name='GravityFloorMarksOpaquePigmentR10E'
    nodes,links=material.node_tree.nodes,material.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    before=emission.inputs['Color'].links[0].from_socket
    links.remove(emission.inputs['Color'].links[0])
    pigment=nodes.new('ShaderNodeGroup');pigment.node_tree=_floor_mark_make_group()
    links.new(before,pigment.inputs['Ground']);links.new(pigment.outputs['Color'],emission.inputs['Color'])
    output=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial')
    for link in list(output.inputs['Surface'].links):links.remove(link)
    links.new(emission.outputs[0],output.inputs['Surface'])
    material['gravity_floor_mark_pigment']=_floor_mark_version
    changed=[]
    for obj in p.collection.all_objects:
        if obj.type=='MESH' and first_order<int(obj.get('canvas_order',0))<=last_order:
            obj.data.materials.clear();obj.data.materials.append(material)
            obj['gravity_floor_mark_pigment']=_floor_mark_version;changed.append(obj.name)
    return {'version':_floor_mark_version,'objects':changed,'group_nodes':len(pigment.node_tree.nodes),'reference_images':0,'local_renders':0}


def draw_room(p):
    """Emit the chamber at the original camera layout; caller owns finalize()."""
    r = random.Random(269933)
    # Continuous overscan allows the real shot's modest rise without blank edges.
    p.box(-400, -400, 1760, 1300, '10152d')
    left_wall=p.grad((90,-80,540,330), ['171a35','444053','383d58'])
    right_wall=p.grad((535,30,1010,280), ['42394e','23213a','0e1128'])
    _poly(p, [(-400,-400),(527,-400),(527,301),(-400,336)],left_wall)
    _poly(p, [(527,-400),(1360,-400),(1360,329),(527,301)],right_wall)
    _material_wear(p,left_wall,.13,.72)
    _material_wear(p,right_wall,.14,.72)
    _painted_surface(p,left_wall,.16,(.052,.038))
    _painted_surface(p,right_wall,.14,(.048,.038))
    p.glow(327,230,205,131,'3d60b767')
    p.glow(395,236,74,65,'6196c252')
    # Observed cool spill above/below the window has irregular paint beneath
    # it; its upper lobe was missing from the previous flat wall treatment.
    p.glow(396,118,64,35,'648cb029')

    # Main metal plate seams: left wall recedes toward the right-hand corner.
    left_vertical = [(-70,-400,-48,330),(92,-400,105,323),
                     (226,-400,228,316),(356,-400,355,308),
                     (453,-400,454,302),(508,-400,509,299)]
    for x0,y0,x1,y1 in left_vertical:
        p.line([x0,y0,(x1,y1)], '15182f', 1.7)
        p.line([x0+1.5,y0,(x1+1.5,y1)], '77717b18', .6)
    for pts in [((-400,-248),(509,76)),((-400,37),(509,190)),
                ((-400,303),(509,291))]:
        _batch_lines(p,[pts],'15182f',1.6)
        _batch_lines(p,[[(x,y+1.2) for x,y in pts]],'aaa2a31b',.6)
    for x in [598,616,720,867,1037,1223]:
        ybase = 301+(x-536)*.021
        p.line([x,-400,(x,ybase)], '14172c', 1.7)
        p.line([x+1.5,-400,(x+1.5,ybase)], '7b73831c', .6)
    for pts in [((544,75),(1360,-186)),((544,189),(1360,71)),
                ((544,291),(1360,313))]:
        _batch_lines(p,[pts],'15182f',1.6)
        _batch_lines(p,[[(x,y+1.2) for x,y in pts]],'aaa2a31b',.6)

    # Slightly inset structural corner; paired highlights are part of its depth.
    _poly(p, [(509,-400),(527,-400),(527,301),(509,299)],
          p.grad((509,0,527,0),['37354c','3d384e']))
    _poly(p, [(527,-400),(544,-400),(544,301),(527,301)],
          p.grad((527,0,544,0),['403b52','39344c']))
    p.line([509,-400,(509,299)],'191a32',1.3)
    p.line([527,-400,(527,301)],'302b444b',.9)
    p.line([544,-400,(544,301)],'17192f',1.3)
    p.line([509,76,(527,86),(544,75)],'191a31',1.35)
    p.line([509,190,(527,197),(544,189)],'191a31',1.35)

    # Preserve M micro-scratches and all downstream Random draws. Replace
    # the generic radial islands with source-positioned pigment contours.
    for color, count, width in [('9995ad15',85,.6),('c1a69c13',65,.75),
                                ('12162c36',90,.75),('627c9e22',75,.6)]:
        paths=[]
        for _ in range(count):
            x=r.uniform(-120,1100);y=r.uniform(-120,297)
            length=r.uniform(2,8);dy=r.uniform(-2,3)
            paths.append([(x,y),(x+length*.4,y+dy*.8),
                          (x+length,y+dy),(x+length*.74,y+dy+2)])
        _batch_lines(p,paths,color,width)
    peel_colors=['8e7e9734','79758f32','6d687f36',
                 'b09a9e27','8e687e2b','14172c40']
    for _ in range(125):
        x=r.uniform(235,955);y=r.uniform(-55,290)
        if 344<x<455 and 106<y<221:
            continue
        rx=r.uniform(2.5,8);ry=r.uniform(4,14)
        shape=[]
        for j in range(14):
            a=2*pi*j/14
            rad=r.uniform(.33,1)
            shape.append((x+rx*cos(a)*rad,y+ry*sin(a)*rad))
        # Consume the exact M choice even though this radial icon is omitted.
        # Subsequent rusty trails/rivets/vault/tallies must retain the M RNG.
        r.choice(peel_colors)
    # W2 replaces both generic islands and the former flat fixed flakes.
    _observed_wall_wear_w2(p)
    rust=[]
    for _ in range(86):
        x=r.uniform(231,1000);y=r.uniform(-70,246)
        if 345<x<455 and 90<y<220:
            continue
        length=r.uniform(12,74)
        rust.append([(x,y),(x+r.uniform(-1,1),y+length*.45),
                     (x+r.uniform(-1.5,1.5),min(290,y+length))])
    _batch_lines(p,rust,'7549512e',1.1)
    # Unequal wider rust streaks beneath selected upper joints. Their
    # placement/vertical direction are observed; the hidden wall is not used.
    for x,y,length,width in [(275,-8,63,2.2),(290,5,45,1.5),(305,17,51,2.0),
         (314,24,34,1.0),(379,74,22,1.8),(457,82,58,1.7),(472,94,62,2.7),
         (485,94,48,1.6),(493,104,34,1.3),(561,88,52,1.7),(575,81,58,2.3),
         (588,83,37,1.5),(650,63,53,2.3),(661,65,70,1.1),(670,60,44,2.0),
         (745,124,53,1.8),(765,132,50,1.3),(680,207,56,1.8),(694,214,37,1.5)]:
        g=p.grad((x,y,x,y+length),[(0,'6b424d00'),(.18,'70474f42'),
                  (.65,'6e444d35'),(1,'6b424d00')])
        p.path([x,y,(x-.6,y+length*.35,x+.7,y+length*.67,x-.2,y+length)],None,g,width)
    seam_chips=[]
    for xbase in [228,355,454,509,598,720,867]:
        for _ in range(31):
            y=r.uniform(-40,290);x=xbase+r.uniform(-1.8,1.8)
            seam_chips.append([(x,y),(x+r.uniform(-1.3,1.3),y+r.uniform(.6,3.1))])
    _batch_lines(p,seam_chips,'b2afc130',.7)
    _seam_paint_loss(p,[((228,-15),(228,288)),((355,-15),(355,290)),
       ((454,-15),(454,291)),((509,-10),(509,291)),((598,-10),(598,290)),
       ((720,-10),(720,294)),((867,-10),(867,297)),
       ((226,-24.87),(509,76)),((226,142.36),(509,190)),
       ((544,75),(867,-28.31)),((544,189),(867,142.29))])

    # Rivet heads catch small highlights along metal joints.
    rivets=[]
    for x in [228,355,454,509,598,616,720,867]:
        for y in [8,69,145,210,284]:
            rivets.append((x+r.uniform(-1,1),y+r.uniform(-4,4)))
    for x,y in rivets:
        p.el(x,y,1.75,1.4,'171e30',None)
        p.line([x-.75,y-.6,(x+.5,y-.5)],'b0a6b34e',.7)

    _observed_wear_regions_u(p)
    # Local cool spill observed around the existing window, native gradients.
    p.glow(404,115,26,11,'89708038')
    p.glow(370,228,18,36,'76a9d814')
    _wall_illumination_field(p)

    # Vault O: four independently observed projected contours at source8098.
    # Sparse authored geometry only; no source images, pixel mesh or common
    # affine applied to the beam, utility plate or hardware. Hidden closures
    # stay offscreen and are not claims about the original construction.
    def vault_outline(points):
        slopes=[(b[0]-a[0])/(b[1]-a[1]) for a,b in zip(points,points[1:])]
        tangent=[slopes[0]]
        for a,b in zip(slopes,slopes[1:]):
            tangent.append(0. if a*b<=0 else 2*a*b/(a+b))
        tangent.append(slopes[-1])
        path=[-300,points[0][1],points[0]]
        for i,(a,b) in enumerate(zip(points,points[1:])):
            dy=(b[1]-a[1])/3
            path.append((a[0]+tangent[i]*dy,a[1]+dy,
                         b[0]-tangent[i+1]*dy,b[1]-dy,*b))
        path.extend([(-300,points[-1][1]),'Z'])
        return path
    vault_face=[(-90, -30), (-15, 0), (53, 25), (90.5, 50), (116.5, 75), (133, 100), (144, 125), (148, 150), (147, 175), (138.5, 200), (121.5, 225), (88.5, 250), (67, 260), (36, 268), (0, 271), (-150, 290)]
    vault_inner_flange=[(0, -30), (49, 0), (89, 25), (118, 50), (140, 75), (155, 100), (163.5, 125), (167.5, 150), (167, 175), (160.5, 200), (147, 225), (124.5, 250), (82, 275), (52, 285), (0, 291), (-100, 315)]
    vault_outer_flange=[(61, -30), (101, 0), (131.5, 25), (154.5, 50), (172.5, 75), (184, 100), (193.5, 125), (197.5, 150), (197.5, 175), (193, 200), (182.5, 225), (168, 250), (144, 275), (107.5, 300), (83, 310), (48, 320), (0, 330)]
    vault_outer_rim=[(108, -30), (146, 0), (172, 25), (189.5, 50), (205.5, 75), (216, 100), (224, 125), (230, 150), (231, 175), (229, 200), (221, 225), (211.5, 250), (194, 275), (149, 300), (133.5, 310), (110, 320), (80, 330)]
    p.path(vault_outline(vault_outer_rim),
           p.grad((-70,5,220,244),['11162f','20253f','10203f']),'0b1328',2.)
    # Five painted patches have diagonal ends, independently placed on the
    # visible rim. Median colors/centroids come from the earlier N QA; each
    # quadrilateral is a sparse, manually observed shape, not a raster trace.
    _poly(p,[(152, 9), (173.5, 29), (173.5, 41), (152.5, 20)],'2d1b13',None)
    _poly(p,[(197, 66), (212, 91), (207.5, 102), (195.5, 79)],'4b301d',None)
    _poly(p,[(225, 128), (229, 152), (218, 164.5), (217, 142)],'6d541f',None)
    _poly(p,[(228.5, 190), (223, 217), (209, 222.5), (213, 201)],'71591f',None)
    _poly(p,[(208.5, 249), (195.5, 272), (178, 275.5), (190.5, 254)],'634d1c',None)
    outer_flange_fill=p.grad((0,0,0,310),[(0,'141430'),(.36,'222955'),
                    (.55,'1d254f'),(.71,'222953'),(1,'171f42')])
    inner_flange_fill=p.grad((0,0,0,290),[(0,'141530'),(.35,'232a56'),
                    (.57,'202851'),(.76,'222955'),(1,'192043')])
    p.path(vault_outline(vault_outer_flange),outer_flange_fill,'0c142e',1.8)
    p.path(vault_outline(vault_inner_flange),inner_flange_fill,'111b30',1.7)
    _painted_surface(p,outer_flange_fill,.12,(.032,.012))
    _painted_surface(p,inner_flange_fill,.11,(.036,.014))
    vault_fill=p.grad((0,0,0,300),[(0,'0d0d22'),(.28,'0e0f26'),
                    (.52,'12183b'),(.74,'141b41'),(1,'171f43')])
    p.path(vault_outline(vault_face),vault_fill,'0c142c',1.7)
    _material_wear(p,vault_fill,.13,.64)
    _vault_cool_field_q(p,vault_fill)
    _painted_surface(p,vault_fill,.16,(.065,.008))
    # Broad vertical pigment stains lie beneath hardware. Sparse warm fields
    # vary paint hue without tinting the flange, wall, actor or floor.
    p.c.save();p.c.new_path()
    q=vault_outline(vault_face)
    p.c.move_to(q[0],q[1])
    for segment in q[2:]:
        if segment=='Z':p.c.close_path()
        elif len(segment)==2:p.c.line_to(*segment)
        else:p.c.curve_to(*segment)
    p.c.clip()
    _soft_field(p,96,206,7,44,[(0,'60443b25'),(.40,'60443b18'),(1,'60443b00')])
    _soft_field(p,123,244,10,28,[(0,'5b453818'),(.35,'5b453810'),(1,'5b453800')])
    _soft_field(p,15,237,3,24,[(0,'5c443b14'),(.45,'5c443b0b'),(1,'5c443b00')])
    p.c.restore()
    # The source has a thin oblique panel seam across the face/flanges, in
    # addition to the thick upper brace. Original-pixel grid QA places it at
    # approximately(0,129),(147,148.5),(197,159), in design coordinates.
    p.path([-100,115,(0,129),(147,148.5),(198,159.5)],None,'0c1430',1.25)
    p.path([-100,116,(0,130),(147,149.5),(198,160.5)],None,'8695b41b',.55)
    # A single observed brace, its join, and the clipped utility plate retain
    # their own screen projection. No lower straight brace is visible.
    _poly(p,[(-100, 50), (133, 98), (151, 101), (158, 118), (-100, 74)],'17243e','101a2e',1.6)
    p.line([66,85,(66,102.5)],'111a30',1.05)
    p.line([64.8,86,(65,90)],'9a99b337',.75)
    _poly(p,[(-46, 140), (45, 150), (45, 196), (-46, 188)],'111d32','0e1529',1.7)
    _poly(p,[(-37, 151), (37, 157), (37, 188), (-37, 182)],'17223b','303b55',1.0)
    p.line([-25,166,(24,169.5)],'091426',3.6)
    # Inner flange bolts, exposed intermediate bolts, and carrier bolts are
    # separately observed. Do not replace these with a regular24-bolt ring.
    for x,y,radius in [(49, 11, 3.6), (88, 32, 3.6), (119, 61, 3.5), (142, 93, 3.7), (154, 124, 3.8), (158.8, 155.5, 3.7), (154.3, 187.8, 3.7), (140, 216.5, 3.7), (116.9, 240.7, 3.7), (84.7, 261.5, 3.8), (44.6, 274.8, 3.6), (1, 278, 3.6), (142, 48, 4.3), (189, 159, 4.3), (140, 263, 4.5), (163.5, 52, 4.5), (192.2, 103.5, 4.4), (205, 150.5, 4.6), (199, 200.3, 4.5), (177.5, 245.7, 4.7), (140, 286, 4.6)]:
        p.el(x,y,radius,radius*.98,'171c38','11162e',.65)
        p.el(x-.55,y-.6,.8,.65,'52608119',None)
    # Four evidenced plates: one partly cropped above, two at the right,
    # one low left. Each has one large central bolt and an inset border.
    for quad,bolt in [([(71, -8), (97, 3), (87, 20), (62, 7)], [83, 5, 5.2]), ([(155.5, 96), (180, 91), (190, 111), (164, 118)], [173, 104, 5.1]), ([(164, 201), (190, 211), (180, 231), (154, 220)], [170.5, 213, 5.3]), ([(60, 287), (85, 279), (96, 301), (70, 311)], [77, 293, 5.9])]:
        _poly(p,quad,'222841','10162e',1.6)
        mx=sum(v[0] for v in quad)/4;my=sum(v[1] for v in quad)/4
        inset=[(mx+(x-mx)*.77,my+(y-my)*.77) for x,y in quad]
        _poly(p,inset,None,'11192f',.9)
        x,y,radius=bolt
        p.el(x,y,radius,radius*.98,'171c38','11162e',.7)
        p.line([quad[0][0]+1,quad[0][1]+1,
                (quad[3][0]+1,quad[3][1]-1)],'7884a526',.8)
    # Consume the original45/65 wear sampling exactly. Generic radial chips
    # are replaced with sparse authored losses; later props retain their RNG.
    vaultscratches=[]
    for _ in range(45):
        x=r.uniform(-80,203);y=r.uniform(8,303)
        if ((x+19)/203)**2+((y-140)/154)**2<1:
            vaultscratches.append([(x,y),(x+r.uniform(3,13),y+r.uniform(-2,3))])
    _batch_lines(p,vaultscratches,'8898bd10',.6)
    for _ in range(65):
        x=r.uniform(-80,214);y=r.uniform(2,311)
        if ((x+19)/229)**2+((y-140)/171)**2>=1:
            continue
        rx=r.uniform(2,9);ry=r.uniform(1,4.5)
        pts=[]
        for j in range(10):
            a=2*pi*j/10;d=r.uniform(.35,1)
            pts.append((x+rx*cos(a)*d,y+ry*sin(a)*d))
        r.choice(['92a1be25','667ca735','101a3b48'])
    _vault_paint_losses_q(p)

    # Source vent: narrow purple frame and10 thin slat intervals.
    _poly(p,[(379,48),(426,60),(425,94),(379,82)],'292346','211b43',2.15)
    vent_fill=p.grad((382,53,423,88),['211b46','292147','30264b'])
    _poly(p,[(382,53),(423,64),(422,88),(382,77)],vent_fill,None)
    _material_wear(p,vent_fill,.12,.8)
    for j in range(10):
        y=54.2+j*2.45
        p.line([383,y,(422,y+10.4)],'1d193d',.72)
        p.line([383,y+.75,(422,y+11.15)],'57476e33',.48)
    p.line([379.8,81,(424.4,92.9)],'41355370',.85)

    # Observation window P: independently observed outer metal, reveal,
    # glass and reflection boundaries at source8098. Four connected bevel
    # faces carry broad color gradients; no source image is a material input.
    outer=[(346.5,108.5),(449,132.5),(447.5,217.5),(345.5,207)]
    metal=[(348,110.5),(447,134.5),(446.5,214),(347.5,205.5)]
    opening=[(356.5,119),(442,138),(441.5,205),(356.5,192.5)]
    _poly(p,outer,'25233f','1b1d36',1.2)
    _poly(p,[metal[0],metal[1],opening[1],opening[0]],
          p.grad((348,112,447,135),[(0,'484158'),(.20,'595870'),(.65,'687083'),(1,'626c85')]),None)
    _poly(p,[metal[0],opening[0],opening[3],metal[3]],
          p.grad((352,113,352,204),[(0,'484158'),(.12,'48435b'),(.28,'515c7b'),(.55,'646f8a'),(1,'687ca3')]),None)
    _poly(p,[opening[3],opening[2],metal[2],metal[3]],
          p.grad((355,207,447,207),[(0,'687fa3'),(.55,'687fa3'),(1,'696c7c')]),None)
    _poly(p,[metal[1],metal[2],opening[2],opening[1]],
          p.grad((444,137,444,215),['626b83','686f87']),None)
    _poly(p,opening,'292941','24243e',1.2)
    glass=[(357,136),(413,147),(413,200.5),(357,192)]
    _poly(p,glass,p.grad((357,137,413,202),[(0,'5f535d'),(.40,'5f535d'),(1,'5b505a')]),None)
    _poly(p,[opening[0],opening[1],glass[1],glass[0]],
          p.grad((0,119,0,147),['292941','343752']),None)
    _poly(p,[glass[1],opening[1],opening[2],glass[2]],'31304a',None)
    # Reflection ribbon slopes/widths follow observed row intervals. Clip the
    # two authored quads to the actual glass face, not to any raster mask.
    def clip_glass(poly):
        for j,aa in enumerate(glass):
            bb=glass[(j+1)%len(glass)]
            def side(v):return (bb[0]-aa[0])*(v[1]-aa[1])-(bb[1]-aa[1])*(v[0]-aa[0])
            output=[]
            for k,cur in enumerate(poly):
                prev=poly[k-1];sc=side(cur);sp=side(prev)
                if (sc>=0)!=(sp>=0):
                    t=sp/(sp-sc);output.append((prev[0]+t*(cur[0]-prev[0]),prev[1]+t*(cur[1]-prev[1])))
                if sc>=0:output.append(cur)
            poly=output
        return poly
    _poly(p,clip_glass([(357,153),(390,200),(392.5,200),(357,149.5)]),'b7b3b077',None)
    _poly(p,clip_glass([(357,160),(357,176),(373,199),(383.5,199)]),'b7b3b077',None)
    # Draw the recess boundary after its faces: before them it was covered,
    # making the P window read like one flat panel. These are native strokes.
    p.line([*opening[0],opening[1],opening[2]],'24203f',2.3)
    p.line([*opening[2],opening[3],opening[0]],'24203e',1.55)
    p.line([413,147,(413,200.5)],'28213f',2.55)
    p.line([357,136,(413,147)],'292240',2.35)
    p.line([348,110.5,(447,134.5)],'81869b28',.6)
    for x,y in [(352.5,127),(352.5,184),(443,146.5)]:
        p.el(x,y,2,2.2,'2a2945',None)

    # Preserve the original room RNG before emitting the observed10rows.
    for row,count in enumerate([8,8,9,9,10,9,9,9,9,9,9,9,9,9]):
        for col in range(count):r.uniform(-1.1,1.1);r.uniform(-.8,.8)
    _observed_tallies_s(p)
    # A few looser tallies at window-right, partly hidden by actor.
    ticks=[]
    for row in range(5):
        for col in range(6):
            x=455+col*6.8;y=230+row*6.5
            ticks.extend([[(x,y),(x-.2,y+3.8)],[(x+2,y),(x+1.9,y+3.6)]])
    _batch_lines(p,ticks,'aebfcb35',.65)
    draw_room_sun_annotation(p)

    # Locally projected framed image; source boundaries constrain the shear.
    from native_canvas import _multiply
    p.c.save();p.c.matrix=_multiply(p.c.matrix,(1,-.105,0,1,0,.105*724))
    _poly(p,[(711,-120),(1160,-196),(1160,30),(711,101)],'14132b','0c1026',2.7)
    _poly(p,[(724,-108),(1147,-181),(1147,18),(724,79)],'17345e',None)
    _poly(p,[(724,41),(795,11),(836,2),(905,-10),(1147,-65),
             (1147,18),(724,79)],p.grad((724,0,960,0),['113932','082426','071b1e']),None)
    _poly(p,[(747,31),(767,22),(852,61),(828,66)],'435b6c24',None)
    _poly(p,[(824,4),(846,-3),(927,48),(900,52)],'3f556321',None)
    p.line([712,100,(1160,29)],'25233b55',1.1)
    p.c.restore()

    # Observed three narrow rails, coupling and shallow bench/supports.
    p.line([568,215,(723,202),(1000,177)],'111a31',10.4)
    for offset in (-2.8,0,2.8):
        p.line([568,215+offset,(723,202+offset),(1000,177+offset)],'202842',1.9)
        p.line([568,214.55+offset,(723,201.55+offset),(1000,176.55+offset)],'4b4e6b4b',.52)
    p.path([644,202,(644,200,649,199,651,201),(653,212),
            (654,216,651,217,647,217),(645,215),'Z'],'1b1d37','14172e',1.2)
    p.line([646,202,(648,215)],'53516b4b',.7)
    p.line([600,214,(600,263)],'20213b',1.45)
    p.line([605,214,(605,263)],'47405855',.7)
    p.line([714,205,(714,263)],'1d2039',1.55)
    _poly(p,[(568,264),(713,264),(723,267),(563,269)],'33334c','1a1d34',1.15)
    _poly(p,[(563,269),(723,267),(723,272),(568,274)],'25283f','161a31',1.15)
    p.line([569,268,(717,267)],'6260784d',.65)
    _poly(p,[(584,274),(590,274),(601,295),(596,295)],'272a43','171b32',1.05)
    _poly(p,[(710,273),(716,272),(724,296),(718,296)],'23263f','161a32',1.1)
    p.line([722,273,(722,296)],'11162e',1.6)
    p.box(665,248.5,12,12,'151d36','11182d',1.0)
    p.box(667,251,8,7,'14223d',None)
    for x in (668,670,672,674):p.line([x,251.5,(x,257)],'3f567d8b',.7)
    p.path([733,194,(784,189),(789,238),(784,241),(783,248),
            (772,255,765,258,756,254),(746,250,741,249,734,253),'Z'],
           p.grad((733,192,785,255),['352723','34261d','30241f']), '151627',1.3)
    for j in range(9):
        x=737+j*5.6
        y=194-j*.5
        p.line([x,y,(x+.3,249+r.uniform(-2,2))], '1c1720',.65)
        p.line([x+1.4,y,(x+1.4,246)],'66544028',.55)

    # Skirting starts below the tallies, higher than the ground plane.
    _poly(p,[(-400,324),(536,306),(1360,319),(1360,329),(-400,337)],'10162a',None)
    _poly(p,[(218,288),(536,285),(536,310),(218,313)],'252840','12182d',1.7)
    _poly(p,[(536,287),(1360,305),(1360,324),(536,310)],'15172d',None)
    p.line([220,289,(535,286)],'64637d35',.7)
    _poly(p,[(358,295),(416,295),(416,302),(357,302)],'9a7140','242538',1.5)
    _poly(p,[(354,303),(416,302),(416,310),(354,310)],'735137','242538',1.5)
    p.line([358,295,(416,295)],'b091636e',1.1)
    floor_first=p._draw_count if hasattr(p,'_draw_count') else 0
    floor_poly=[(-400,330),(536,306),(1360,319),(1360,900),(-400,900)]
    floor_fill=p.grad((0,320,0,550),[
        ((y-320)/230,_encode_linear_rgb(rgb))
        for y,rgb in zip(FLOOR_FIELD['y_knots'],FLOOR_FIELD['base_linear_rgb'])])
    _poly(p,floor_poly,floor_fill,None)
    _floor_lighting(p,floor_fill)
    _material_wear(p,floor_fill,.10,.63)
    _painted_surface(p,floor_fill,.025,(.018,.08))

    # Authored source floor divisions. Most apparent curves are broad, faint
    # perspective circles; a bright fan of radial grid lines is absent.
    floorlines=[ [(-250,348),(311,324),(744,334),(1240,351)],
                 [(-250,380),(300,338),(711,348),(1240,363)],
                 [(-250,454),(233,390),(576,344),(812,322)],
                 [(299,323),(87,353),(-180,396)],
                 [(761,322),(893,349),(1093,394)] ]
    _batch_lines(p,floorlines,'a6b1cb07',.7)
    # Source floor marks have broad, soft shoulders. The former narrow lines
    # looked like a perspective wire grid, and one continued to the image
    # bottom after the source mark had already faded around y480.
    floor_marks_first=p._draw_count if hasattr(p,'_draw_count') else 0
    diagonal=[626,337,(614,357,604,372,596,389),
              (583,413,562,446,550,466),(545,477)]
    front_arc=[210,383,(248,411,425,448,609,456),
               (765,467,889,472,1070,466)]
    for width,alpha in [(8.0,'02'),(6.0,'03'),(4.4,'04'),(2.9,'05'),(1.5,'05')]:
        fade=p.grad((0,337,0,480),[(0,'aebdda00'),(.24,'aebdda'+alpha),
             (.68,'aebdda'+alpha),(.86,'aebdda03'),(1,'aebdda00')])
        p.path(diagonal,None,fade,width)
        p.path(front_arc,None,'bbc7dd'+alpha,width)
    for width,alpha in [(5.5,'02'),(3.5,'04'),(1.7,'05')]:
        p.path([-120,443,(148,419,376,381,574,344)],None,'a3b2ce'+alpha,width)
    # One tilted wide ellipse and one restrained inner pressure mark.
    for width,alpha in [(6.0,'02'),(4.2,'03'),(2.5,'04'),(1.1,'04')]:
        p.el(638,363,286,37,None,'b5c1dc'+alpha,width,ang=.05)
    for width,alpha in [(3.7,'02'),(2.1,'03'),(.8,'04')]:
        p.el(642,354,107,17,None,'b7b0c5'+alpha,width,ang=.045)

    if hasattr(p,'_materials'):
        _floor_mark_apply(p,floor_fill,floor_marks_first,p._draw_count)

    # The feet sit in a real irregular, shallow depression. A filled basin and
    # chipped lip reproduce occlusion without concentric wire contours.
    basin_fill=p.grad((450,337,450,366),['a99fa33c','77718070','423e5944'])
    p.path([360,350,(367,341,408,338,451,339),
            (496,339,528,343,535,350),(537,357,492,365,446,362),
            (406,363,369,359,360,350),'Z'],
           basin_fill,None,0)
    _material_wear(p,basin_fill,.20,.7,.3)
    # Small basin irregularities; the front lip partly hides the loaded feet.
    p.el(413,351,14,2.2,'13162967',None)
    p.el(490,351,17,2.2,'14182b67',None)
    # Preserve the RNG position of later unrelated floor details. The former
    # isolated rim-chip stroke is replaced by the continuous field below.
    for _ in range(42):
        r.random();r.uniform(-3,3);r.uniform(-2,2)
        r.uniform(1,5);r.uniform(-1.5,1.5)
    # Observed cracks branch asymmetrically out of the contact patch.
    _batch_lines(p,[[(438,356),(406,359),(381,366),(339,377),(292,388),
                     (228,398),(196,414),(113,435)],
                    [(497,354),(526,360),(550,369),(588,375),(659,383)],
                    [(406,350),(391,349.5),(380,351.5)],
                    [(425,349),(422,345),(411,342)],
                    [(485,347),(496,344),(512,346)]], '101c35bf',1.15)
    scuffs=[]
    for _ in range(96):
        a=r.random()*2*pi;u=r.random()**.5
        x=450+94*cos(a)*u;y=351+15*sin(a)*u
        scuffs.append([(x,y),(x+r.uniform(2,9),y+r.uniform(-1,1))])
    _batch_lines(p,scuffs,'2a2b3d35',.6)
    # Dark scraped/granular patch to the right of the basin is visibly distinct.
    for _ in range(66):
        a=r.random()*2*pi;u=r.random()**.5
        x=610+69*cos(a)*u;y=352+12*sin(a)*u
        w=r.uniform(2.5,10.5);h=r.uniform(.5,1.7)
        _poly(p,[(x-w,y),(x-w*.4,y-h),(x+w*.35,y-h*.7),
                 (x+w,y),(x+w*.6,y+h),(x-w*.6,y+h*.4)],
              r.choice(['25304468','242b416b','34344958','1d2c4368']))
        p.path([x-w*.45,y+h*.55,(x+w*.2,y+h*.9,x+w*.6,y+h*.4,x+w*.9,y)],
               None,'c0b7c328',.48)
    for color in ['25304468','242b416b','34344958','1d2c4368']:
        _material_wear(p,color,.25,.75,.4)
    # Light scratches on the wider floor; retain the dark foreground falloff.
    floorwear=[]
    for _ in range(42):
        x=r.uniform(50,930);y=r.uniform(319,430)
        floorwear.append([(x,y),(x+r.uniform(3,17),y+r.uniform(-.8,.8))])
    _batch_lines(p,floorwear,'b4bad00c',.6)
    # Separate elliptical floor falloff keeps the lit basin while suppressing
    # the source's dark blue foreground and side edges.
    p.c.save();p.c.new_path();p.c.move_to(*floor_poly[0])
    for pt in floor_poly[1:]:p.c.line_to(*pt)
    p.c.close_path();p.c.clip()
    p.c.translate(466,343);p.c.scale(620,292)
    p.box(-3,-4,6,8,p.grad((0,0,1),[(0,'0b0d2600'),(.23,'0b0d2600'),
              (.49,'0b102a43'),(.72,'080e27a0'),(1,'060b24db')]))
    p.c.restore()
    p.box(-400,-400,1760,1300,p.grad((486,269,657),
          [(0,'07091d00'),(.42,'07091d00'),(.73,'070b232c'),(1,'0409208c')]))
    # Source8098 medians at center-front y349..364 require a broad local
    # shadow, beyond the thin foreground lip. It belongs behind the actor.
    _basin_floor_shadow(p,floor_first)
    _basin_rim(p,foreground=False)


def _basin_floor_shadow(p,first_order):
    """Apply the measured local falloff to floor pigment, without alpha fog.

    D's transparent dark ellipse approximated values but introduced visible
    Monte Carlo grain over a broad area. This acts on existing native floor
    emission colors, leaves their opacity unchanged, and adds no geometry.
    """
    if not hasattr(p,'_materials'):return
    import bpy
    from native_canvas import _inverse, _affine_point
    group=bpy.data.node_groups.get('GravityBasinFloorShadowR08E')
    if group is None:
        group=bpy.data.node_groups.new('GravityBasinFloorShadowR08E','ShaderNodeTree')
        group.interface.new_socket(name='Factor',in_out='OUTPUT',socket_type='NodeSocketColor')
        nodes=group.nodes;links=group.links;output=nodes.new('NodeGroupOutput')
        uv=nodes.new('ShaderNodeUVMap');uv.uv_map='BasinFloorDesignUV'
        center=nodes.new('ShaderNodeVectorMath');center.operation='SUBTRACT'
        center.inputs[1].default_value=(449,365,0);links.new(uv.outputs['UV'],center.inputs[0])
        norm=nodes.new('ShaderNodeVectorMath');norm.operation='MULTIPLY'
        norm.inputs[1].default_value=(1/85.,1/22.,0);links.new(center.outputs[0],norm.inputs[0])
        length=nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';links.new(norm.outputs[0],length.inputs[0])
        profile=nodes.new('ShaderNodeValToRGB');profile.color_ramp.interpolation='EASE'
        for i,(pos,brightness) in enumerate([(0,.25),(.40,.25),(.58,.33),(.73,.60),(.85,.93),(1,1)]):
            el=profile.color_ramp.elements[i] if i<2 else profile.color_ramp.elements.new(pos)
            el.position=pos;el.color=(brightness,brightness,brightness,1)
        links.new(length.outputs['Value'],profile.inputs[0]);links.new(profile.outputs['Color'],output.inputs['Factor'])
    copies={};inverse_canvas=_inverse(p.c.matrix)
    for obj in list(p.collection.all_objects):
        if obj.type!='MESH' or obj.get('canvas_order',0)<=first_order:continue
        layer=obj.data.uv_layers.new(name='BasinFloorDesignUV')
        for loop in obj.data.loops:
            vertex=obj.data.vertices[loop.vertex_index].co
            layer.data[loop.index].uv=_affine_point(inverse_canvas,(vertex.x,-vertex.y))
        old=obj.data.materials[0]
        if old.name not in copies:
            new=old.copy();new.name=old.name+'_basin_shadow'
            nodes=new.node_tree.nodes;links=new.node_tree.links
            emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
            correction=nodes.new('ShaderNodeGroup');correction.node_tree=group
            multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1
            if emission.inputs['Color'].is_linked:
                link=emission.inputs['Color'].links[0];source=link.from_socket;links.remove(link)
                links.new(source,multiply.inputs[1])
            else:multiply.inputs[1].default_value=emission.inputs['Color'].default_value
            links.new(correction.outputs['Factor'],multiply.inputs[2]);links.new(multiply.outputs[0],emission.inputs['Color'])
            new['native_basin_floor_shadow']=True;copies[old.name]=new
        obj.data.materials[0]=copies[old.name]


# Paired source-visible inner edge / outer toe anchors. These are authored
# world/design coordinates, not a texture, image mask or inferred hidden mesh.
_BANK_INNER=((375,348.2),(377,347.2),(386,344.7),(400,342.1),
 (422,342.2),(449,342.2),(477,342.7),(503,343.7),(511.5,346.4),
 (516,348.1),(513.5,349.6),(503,349.4),(483,348.6),(450,348.1),
 (418,348.2),(395,349.3),(382,348.5))
_BANK_OUTER=((360.5,348.5),(366,343.3),(378,339.1),(397,337.3),
 (421,336.5),(449,336.3),(478,336.6),(505,338.2),(522.5,342.6),
 (525,349.3),(520.5,352.9),(507,354.5),(486,355.3),(450,355.8),
 (415,355.9),(390,354.0),(373,352.8))


# A distinct irregular crest/inner-cut boundary: source-local observed relief,
# not a Gaussian lift of the same smoothed two-row annulus.
_BANK_CREST=((0,366.5,348),(.33,367.3,346.8),(.62,369.5,347.2),
 (.85,371,344.8),(1,372,345.4),(1.2,371.7,343.5),(1.5,376,343.3),
 (1.75,375.6,341.8),(2,381.5,342.2),(2.2,384,340.5),(2.55,387.5,341),
 (3,397,339.7),(4,422,338.8),(5,449,338),(6,478,338.7),(7,505,339.6),
 (7.3,512,341.5),(7.6,515,343.0),(7.9,518,342.7),(8,519,344.0),
 (8.2,518.4,345.3),(8.5,521,346.5),(8.7,520.5,347.2),(9,520.5,349.1),
 (9.2,519.5,350.0),(9.5,517.5,350.8),(10,516,351.5),
 (11,505,351.9),(12,486,351),(13,450,350.2),(14,415,350.9),
 (15,390,352),(15.3,385,350.6),(15.7,380.5,351),(16,373.8,350.4),
 (16.2,373.1,348.9),(16.5,369.5,349.1),(16.8,368.5,348.4),(17,366.5,348))


def _bank_crest_point(u):
    for a,b in zip(_BANK_CREST,_BANK_CREST[1:]):
        if u<=b[0]:
            t=(u-a[0])/(b[0]-a[0])
            return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return _BANK_CREST[-1][1:]


def _bank_point(anchors,u):
    i=int(u);t=u-i;n=len(anchors)
    q=[anchors[(i+j)%n] for j in (-1,0,1,2)]
    return tuple(.5*((2*q[1][k])+(-q[0][k]+q[2][k])*t+
        (2*q[0][k]-5*q[1][k]+4*q[2][k]-q[3][k])*t*t+
        (-q[0][k]+3*q[1][k]-3*q[2][k]+q[3][k])*t*t*t)
        for k in (0,1))


def _bank_profile(v,stops):
    if v<=stops[0][0]:return stops[0][1]
    for (a,ca),(b,cb) in zip(stops,stops[1:]):
        if v<=b:
            t=(v-a)/(b-a)
            return tuple(x+(y-x)*t for x,y in zip(ca,cb))
    return stops[-1][1]


def _basin_side_planes(p, foreground):
    """Source8098 side cut/facet silhouettes, attached to the existing bank.

    Coordinates are hand-authored observed design-space edges. Their anatomical
    or physical origin is not assumed. No image/reference pixel arrays loaded.
    The small rear planes precede the actor; front planes meet the same crest.
    """
    if not foreground:
        # Left cut: dark upper slab, lighter broken crest and interior facet.
        p.path([372.4,345.1,(375.9,343.3),(380.0,343.4),(384.1,342.7),
                (388.4,342.5),(391.5,343.2),(395.0,344.3),(391.2,345.7),
                (384.0,346.4),(380.6,348.0),(376.4,348.4),(373.4,347.0),'Z'],
               p.grad((380,342,380,348.5),['827b8c','6e6576','686170']),None,0)
        p.path([371.8,344.9,(375.1,343.3),(379.4,343.0),(383.8,343.2),
                (388.0,342.0),(391.0,342.3),(394.6,344.0),(392.9,344.1),
                (388.1,343.1),(384.4,344.0),(379.3,343.9),(375.1,344.6),
                (373.2,346.1),'Z'],
               p.grad((379,342,379,346),['aaa4b0','8f8e9f']),None,0)
        p.path([378.8,347.5,(382.0,346.8),(389.6,346.4),(395.8,346.8),
                (399.0,349.0),(391.1,350.5),(387.3,350.2),(383.0,348.6),'Z'],
               p.grad((385,346.4,385,350.5),['85818f','898a99','777585']),None,0)
        p.path([374.0,345.9,(377.0,345.1),(379.0,345.5),(376.9,347.4),
                (375.2,348.3),(373.3,347.1),'Z'],
               p.grad((374,345.5,377,348.3),['777180','605968']),None,0)
        # Right crest has a small bright folded plane and a dark inner cut.
        p.path([512.9,343.8,(516.2,342.4),(519.1,342.9),(521.9,344.2),
                (522.0,345.0),(518.7,344.0),(516.7,343.8),(513.8,345.3),'Z'],
               p.grad((516,342.5,519,345),['aaa0ab','948794']),None,0)
        p.path([514.2,345.0,(518.8,344.4),(521.9,345.8),(522.0,348.0),
                (518.5,350.4),(513.2,351.0),(514.5,348.7),'Z'],
               p.grad((515.5,344.5,520,350.4),['807180','635460','80717e']),None,0)
    else:
        # Sloping front-facing strips share the rear cuts, without free fins.
        p.path([371.7,347.8,(374.1,348.4),(377.4,350.1),(381.2,350.9),
                (386.9,351.8),(391.7,351.7),(392.2,353.5),(386.5,353.1),
                (380.1,352.8),(375.2,351.3),(372.0,349.6),'Z'],
               p.grad((376,348,376,353.5),['797281','585263']),None,0)
        # Two observed interrupted facets; no continuous C/Z highlight.
        p.path([377.8,348.9,(380.0,349.5),(381.2,350.6),(380.3,350.9),
                (378.6,350.0),'Z'],
               p.grad((378,349,381,351),['8b8795','7d798b']),None,0)
        p.path([384.2,351.0,(386.5,351.5),(389.0,351.6),(389.4,352.4),
                (387.4,352.2),(385.0,351.8),'Z'],'777383',None,0)
        p.path([511.0,350.4,(514.7,349.9),(518.7,348.9),(521.1,347.8),
                (520.1,350.4),(517.3,351.5),(513.1,352.0),(509.5,352.4),'Z'],
               p.grad((514,349,515,352.3),['817380','655a6b']),None,0)
        p.path([513.2,351.2,(517.1,350.5),(520.6,349.4),(522.5,350.0),
                (518.5,351.3),(514.1,352.1),(510.8,352.2),'Z'],
               p.grad((513,350,519,352),['958995','777080']),None,0)


# Low-order source-measured front-face pigment controls. This is a sparse
# material profile, not an image texture. Vertex colors use their actual world
# position; interpolated triangulation metadata distorted the prior v-slope.
_FRONT_PIGMENT_PROFILES = ((430, ((346, (129, 128, 137)), (348, (110, 109, 118)), (349, (98, 96, 108)), (350, (76, 74, 86)), (352, (69, 67, 79)), (354, (70, 70, 83)), (355, (66, 66, 79)), (356, (45, 43, 57)))), (450, ((346, (136, 133, 143)), (348, (112, 109, 119)), (349, (102, 99, 109)), (350, (81, 78, 88)), (352, (75, 72, 82)), (354, (63, 59, 72)), (355, (60, 56, 69)), (356, (59, 55, 68)))), (470, ((346, (139, 135, 148)), (348, (126, 122, 135)), (349, (110, 106, 119)), (350, (95, 91, 104)), (352, (73, 71, 83)), (354, (73, 69, 84)), (355, (68, 64, 79)), (356, (62, 58, 75)))))


def _bank_front_pigment(x,y):
    def row(values):
        if y<=values[0][0]:return values[0][1]
        for (ya,a),(yb,b) in zip(values,values[1:]):
            if y<=yb:
                t=(y-ya)/(yb-ya)
                return tuple(c+(d-c)*t for c,d in zip(a,b))
        return values[-1][1]
    values=[(xx,row(r)) for xx,r in _FRONT_PIGMENT_PROFILES]
    if x<=values[0][0]:return values[0][1]
    for (xa,a),(xb,b) in zip(values,values[1:]):
        if x<=xb:
            t=(x-xa)/(xb-xa)
            return tuple(c+(d-c)*t for c,d in zip(a,b))
    return values[-1][1]


def _basin_rim(p, foreground=False):
    """Connected opaque bank with an observed crest-to-toe cross section.

    The geometry splits at the left/right bank turns: the back is behind
    the actor and the front is in front. There is no horizontal alpha mask.
    Existing separate local sole-contact shapes are preserved by the caller.
    E's broad opaque-floor color shadow remains unchanged beneath this bank.
    """
    import bpy,math
    from native_canvas import _affine_point,_area,_lc
    if p.c.clips:raise ValueError('Bank surface uses its own closed boundaries')
    side=((0,(118,112,125)),(.25,(126,119,131)),(.40,(144,140,151)),
          (.45,(151,148,158)),(.55,(143,141,153)),(.75,(136,135,147)),(1,(129,130,144)))
    back=((0,(126,119,131)),(.25,(138,128,141)),(.40,(149,140,152)),
          (.45,(157,148,159)),(.60,(151,145,157)),(1,(141,139,153)))
    front=((0,(113,109,120)),(.25,(107,103,116)),(.40,(103,99,113)),
           (.45,(98,93,107)),(.60,(84,79,92)),(.75,(73,68,83)),(1,(62,59,75)))
    n=len(_BANK_INNER);start,end=(9,n) if foreground else (0,9)
    # The broad side crowns are chipped in attached2--6design-pixel groups.
    # The front remains a shallow continuous face, not a necklace of fins.
    transverse=(0,.06,.12,.20,.30,.45,.60,.75,.90,1.)
    def vertex(u,v):
        inner=_bank_point(_BANK_INNER,u);outer=_bank_point(_BANK_OUTER,u)
        frontward=u>=9
        amount=math.sin(math.pi*((u-9)/(n-9) if frontward else u/9))
        amount=max(0.,amount)**.65
        if frontward:
            t=(u-9)/(n-9)
            ease=lambda x:max(0.,min(1.,x))**2*(3-2*max(0.,min(1.,x)))
            amount=ease(t/.32)*ease((1-t)/.18)
        crest=_bank_crest_point(u)
        a,b,t=(inner,crest,v/.45) if v<=.45 else (crest,outer,(v-.45)/.55)
        x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
        base=_bank_profile(v,side)
        target=_bank_profile(v,front if frontward else back)
        pigment=[a+(b-a)*amount for a,b in zip(base,target)]
        patch=1+.018*math.sin(u*5.7+.4)+.010*math.sin(u*17.3+v*2)
        # Attached paint planes follow the actual crest segments. Their
        # contrast is concentrated on the inner cut, not spread as pink fog.
        side_gain=(1-amount) if frontward else 1.
        patch+=side_gain*(.05*math.sin(u*13.1)+.025*math.sin(u*28.3))*math.sin(math.pi*v)
        if x>523 and y<352:
            amount_right=min(1.,(x-523)/8.)
            floor_side=(117,115,128)
            pigment=[a+(b-a)*amount_right*.85 for a,b in zip(pigment,floor_side)]
        color=tuple(max(0.,min(1.,c*patch/255.)) for c in pigment)
        return (x,y),_lc(color)
    # Each connected face is triangulated as its actual simple polygon.
    # Pairing equally numbered samples created folded quads at jagged crests.
    # Boundary triangulation preserves the observed independent row shapes.
    from native_canvas import _triangles,_cross
    triangles=[];colors=[]
    us=sorted(set([start+(end-start)*j/((end-start)*10) for j in range((end-start)*10+1)]+
                  [r[0] for r in _BANK_CREST if start<=r[0]<=end]))
    def boundary(u,v):
        inner=_bank_point(_BANK_INNER,u);outer=_bank_point(_BANK_OUTER,u);crest=_bank_crest_point(u)
        if v==0:return inner
        if v==.45:return crest
        return outer
    for va,vb in ((0.,.45),(.45,1.)):
        top=[(*boundary(u,va),u,va) for u in us]
        bottom=[(*boundary(u,vb),u,vb) for u in reversed(us)]
        points=top+bottom;poly=[q[:2] for q in points]
        # Refuse intersecting face outlines instead of silently resolving a
        # source contour error via winding fill.
        for i,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
            for j in range(i+2,len(poly)):
                if i==0 and j==len(poly)-1:continue
                c,d=poly[j],poly[(j+1)%len(poly)]
                if _cross(a,b,c)*_cross(a,b,d)<-1.e-8 and _cross(c,d,a)*_cross(c,d,b)<-1.e-8:
                    raise ValueError(f'BankH face boundary crossing front={foreground} row={va}:{vb} edges={i},{j}')
        def meta(v):
            match=min(points,key=lambda q:(q[0]-v[0])**2+(q[1]-v[1])**2)
            if math.hypot(match[0]-v[0],match[1]-v[1])>.001:raise ValueError('Unexpected interior tessellation vertex')
            return (v[0],v[1],match[2],match[3])
        pending=[tuple(meta(v) for v in tri) for tri in _triangles(poly)]
        while pending:
            tri=pending.pop();dist=[math.dist(tri[i][:2],tri[(i+1)%3][:2]) for i in range(3)];k=max(range(3),key=dist.__getitem__)
            if dist[k]>2.5:
                a,b,c=tri[k],tri[(k+1)%3],tri[(k+2)%3];m=tuple((x+y)*.5 for x,y in zip(a,b));pending.extend([(a,m,c),(m,b,c)]);continue
            world=tuple(_affine_point(p.c.matrix,v[:2]) for v in tri)
            if abs(_area(list(world)))<1.e-8:continue
            col=[]
            for v in tri:
                base_color=vertex(v[2],v[3])[1]
                if foreground:
                    ease=lambda z:max(0.,min(1.,z))**2*(3-2*max(0.,min(1.,z)))
                    blend=ease((v[0]-395)/30)*ease((514-v[0])/29)
                    measured=_bank_front_pigment(v[0],v[1])
                    target=_lc(tuple(min(1.,channel*1.01/255) for channel in measured))
                    base_color=tuple(c+(d-c)*blend for c,d in zip(base_color,target))
                col.append(base_color)
            col=tuple(col)
            triangles.append(world);colors.extend(tuple(reversed(col)) if _area(list(world))>0 else col)
    obj=p._emit(triangles,'ffffff',p.c.matrix,[],
                'basin_front_connected' if foreground else 'basin_rear_connected')
    assert obj and len(obj.data.vertices)==len(colors)
    attr=obj.data.color_attributes.new(name='BasinPigment',type='FLOAT_COLOR',domain='CORNER')
    for loop in obj.data.loops:attr.data[loop.index].color=colors[loop.vertex_index]
    mat=obj.data.materials[0].copy();mat.name='BasinOpaqueFront' if foreground else 'BasinOpaqueRear'
    obj.data.materials[0]=mat;nodes=mat.node_tree.nodes;links=mat.node_tree.links
    pigment=nodes.new('ShaderNodeVertexColor');pigment.layer_name='BasinPigment'
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(.27,.50,0);links.new(uv.outputs['UV'],scale.inputs[0])
    noise=nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='2D'
    noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=1.2
    noise.inputs['Roughness'].default_value=.52;links.new(scale.outputs[0],noise.inputs['Vector'])
    range_node=nodes.new('ShaderNodeMapRange')
    range_node.inputs['From Min'].default_value=0;range_node.inputs['From Max'].default_value=1
    range_node.inputs['To Min'].default_value=.92;range_node.inputs['To Max'].default_value=1.06
    links.new(noise.outputs['Fac'],range_node.inputs['Value'])
    mult=nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
    links.new(pigment.outputs['Color'],mult.inputs[1]);links.new(range_node.outputs[0],mult.inputs[2])
    em=next(node for node in nodes if node.bl_idname=='ShaderNodeEmission')
    links.new(mult.outputs[0],em.inputs['Color'])
    mix=next(node for node in nodes if node.bl_idname=='ShaderNodeMixShader')
    for link in list(mix.inputs[0].links):links.remove(link)
    mix.inputs[0].default_value=1.
    obj['source']='authored_connected_bank_opaque_vertex_pigment_no_images'
    obj['native_basin_revision']='M';mat['native_basin_opaque']=True
    _basin_side_planes(p,foreground)
    if foreground:
        # Observed curved, wider main fissure. It crosses the front lip once;
        # no unsupported diagonal spur above it and no duplicate floor line.
        crack=[443.0,353.6,(444.4,354.0,446.7,355.2,446.0,356.3),
               (446.1,358.1,439.7,360.0,437.3,361.7),
               (438.2,363.1,443.7,363.7,444.3,365.2),
               (445.0,367.8,442.6,369.4,431.3,372.1),
               (431.4,376.7,427.8,380.8,425.2,384.8)]
        p.path(crack,None,p.grad((0,353.6,0,384.8),
               [(0,'3c344819'),(.25,'20253c35'),(.82,'14213d3b'),(1,'1e2c5010')]),4.8)
        p.path(crack,None,p.grad((0,353.6,0,384.8),
               [(0,'312a3aff'),(.18,'2f2b3cff'),(.38,'191a2cff'),
                (.70,'1b2140ff'),(.94,'162243f8'),(1,'1e2c51b0')]),2.7)


def draw_contact_foreground(p):
    """Source-observed foreground earth lip, drawn after the actor.

    Anchored to the verified initial-wide contact around (450,350). Later
    contacts must be compared before reusing it under a different pose/camera.
    It conceals only the bottom edge of the loaded feet; it does not replace
    the foot geometry or cover upper ankle errors.
    """
    p.path([364,350.5,(373,352.5,394,354.4,415,354.5),
            (438,355.5,463,356,484,354.5),(508,353.5,525,351.5,533,349.8),
            (533,352.2),(523,355,508,356.5,485,357.5),
            (462,359,435,359,414,358),(393,357.5,373,355,364,352.3),'Z'],
           p.grad((375,354,530,354),['302c39e8','383342ec','6f6477d9']),None,0)
    p.path([415,350.4,(420,348.8,425,349.1,429,351.8),
            (421,352.5),(415,351.8),'Z'],'5b4d59e8',None,0)
    p.path([484,350.0,(489,348.4,494,348.9,499,351.6),
            (497,352.5),(485,352.0),'Z'],'7c7387e0',None,0)
    p.path([373,352.2,(387,354.4,402,355.0,413,355.2)],None,'b3a1ad36',.55)

