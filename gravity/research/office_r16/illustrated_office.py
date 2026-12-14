"""R16 OFFICE art corrections over the frozen R15 native environment.

The R15 shell, calibrated camera, three floors, adult construction and their
source keys remain the foundation.  This layer changes authored geometry and
native surface pigment only.  No image, video, tracing raster or generated
image is read at build/render time.  All image rendering belongs to GitHub.
"""
from __future__ import annotations

import math
import random
import hashlib
from pathlib import Path

import bpy
from mathutils import Vector

from research.office_r15.runtime_candidate import illustrated_office_candidate as base
from volumetric.materials import linear_rgba

FRAME_SCOPE = base.FRAME_SCOPE
REFERENCE_SHA256 = base.REFERENCE_SHA256
VERSION = "office_native_r16_authored_effects_and_furniture_1"
_ORIGINAL = {name: getattr(base, name) for name in
             ("_impact_graphic", "_build_floor", "_fx_network", "_build_city")}


def source_id():
    digest = hashlib.sha256()
    for path in (Path(__file__), Path(base.__file__), base.CONTRACT_PATH):
        digest.update(path.relative_to(base.ROOT).as_posix().encode() + b"\0")
        digest.update(path.read_bytes())
    return digest.hexdigest()


def _impact_graphic(state):
    """Asymmetric brush masses, secondary splits and sparse paint flecks.

    Source F313--315 is an explicit graphic insert. Its native polygons are
    camera parented, as in R15, while the real adult meshes stay in front.
    The main direction/length/width controls are authored design parameters;
    they are not a regular 360-degree radial-line generator.
    """
    mats = [base._paint("R16 impact midnight", "1c1e2c", far=False),
            base._paint("R16 impact pale", "f3e3be", far=False),
            base._paint("R16 impact steel", "30374a", far=False)]
    b = base._Mesh(mats)
    depth = .6
    focal = 1920 * 26.60685115 / 36
    origin = Vector((826., 275.))

    def p(point, layer=0):
        x, y = point
        return ((x-960)/focal*depth, (540-y)/focal*depth, -depth+layer)

    b.face([p(q, -.004) for q in
            ((-1800,-1800),(3800,-1800),(3800,2800),(-1800,2800))], 0)
    # Angles follow the source's long upper/right masses and clustered
    # lower/left dry-brush accents; widths are deliberately unequal.
    strokes = [(-177,610,18),(-161,680,24),(-147,750,20),
               (-130,1120,44),(-115,1030,33),(-99,1090,26),
               (-87,1500,57),(-76,1300,76),(-63,1200,34),
               (-44,1430,25),(-25,1510,28),(-12,1450,16),
               (2,1570,63),(18,1440,60),(32,1180,39),
               (47,1060,31),(63,760,22),(82,870,28),
               (94,1400,29),(112,900,28),(130,1020,32),
               (145,1020,25),(159,730,18),(173,760,14)]
    rng = random.Random(31316)

    def brush(angle, length, width, index, mat, layer):
        a = math.radians(angle)
        axis = Vector((math.cos(a),math.sin(a)))
        normal = Vector((-axis.y,axis.x))
        # Irregular shoulders and a long taper form one contiguous swath.
        # Every primary is distinct; no equal-length spoke fan survives.
        ratios = ((.025,.06),(.18,.39),(.35,.60),(.46,.42),
                  (.50,.81),(.62,.70),(.73,1.0),(.82,.43),
                  (.92,.40),(1.,0.))
        upper = [origin + axis*(length*t) + normal*(width*w)
                 for t,w in ratios]
        lower = [origin + axis*(length*t) - normal*(width*w*(.46+.18*math.sin(index+3*t)))
                 for t,w in reversed(ratios)]
        b.face([p(q,layer) for q in upper+lower],mat)
        return axis,normal

    for i,(angle,length,width) in enumerate(strokes):
        if i in (2,4,6,7,9,12,13,18,20):
            brush(angle+1.4,length*.94,width*2.35,i,2,-.0022)
    for i,(angle,length,width) in enumerate(strokes):
        axis,normal = brush(angle,length,width,i,1,-.0014)
        # Long tapered offshoots have different starts and endpoints. Tiny
        # gaps expose the base pigment rather than adding dark outline tubes.
        for j in range(1 if i%3 else 3):
            angle2 = math.radians(angle + (-1 if j%2 else 1)*(1.3+j*.82))
            d = Vector((math.cos(angle2),math.sin(angle2)))
            n = Vector((-d.y,d.x))
            start = length*(.09+.10*rng.random())
            end = length*(.58+.52*rng.random())
            mid = start+(end-start)*.61
            pts = [origin+d*start,
                   origin+d*mid+n*(.65+2.4*rng.random()),origin+d*end,
                   origin+d*mid-n*(.35+1.2*rng.random())]
            b.face([p(q,-.0008) for q in pts],1)
        if i%2 == 0:
            # A finite ragged split cuts part of a broad stroke. It does
            # not run to the center and therefore keeps the impact mass.
            near = origin+axis*(length*.57)+normal*(width*.20)
            far = origin+axis*(length*.91)+normal*(width*.43)
            b.face([p(q,-.0004) for q in
                    (near,far+normal*width*.055,far-normal*width*.05)],0)
        if i in (1,3,8,10,13,15,19,21):
            center = origin+axis*(length*.77)+normal*(width*1.45)
            pts=[]
            for j in range(12):
                a=2*math.pi*j/12
                pts.append(center+axis*(7.5*math.cos(a))+normal*(2.6*math.sin(a)))
            b.face([p(q,-.0003) for q in pts],1)
    obj=b.object(state['collection'],'OFFICE R16 native brush collision insert')
    obj.parent=state['camera']
    obj['gravity_graphic_insert_only']=True
    obj['gravity_primary_brush_masses']=len(strokes)
    obj['gravity_art_source']='Source F313-315, manually authored vector controls'
    return obj,mats


def _separate_slab(state, objects, level):
    """Keep the modeled slab but end its cutaway visibility after the wipe.

    R15 kept the previous floor's front section in F326, where it produced
    a black top band absent from the source. Splitting its existing faces
    permits the same discrete editorial visibility used by the actor tracks.
    It neither changes the room camera nor covers the band with a new plane.
    """
    if level not in (0,1):
        return
    obj=next(o for o in objects if o.name==f'OFFICE Floor{level} architecture and desks')
    z=-4.5*level
    keep=base._Mesh(list(obj.data.materials))
    slab=base._Mesh(list(obj.data.materials))
    count=0
    for polygon in obj.data.polygons:
        points=[obj.data.vertices[i].co.copy() for i in polygon.vertices]
        is_slab=all(-1.615 < p.y < -1.425 and z-.85 < p.z < z+.035 for p in points)
        (slab if is_slab else keep).face(points,polygon.material_index)
        count+=int(is_slab)
    if count==0:
        raise RuntimeError('R16 cannot identify the preserved structural slab')
    replacement=keep.object(state['collection'],obj.name+' retained geometry')
    original=obj.data
    obj.data=replacement.data
    bpy.data.objects.remove(replacement,do_unlink=True)
    if original.users==0:
        bpy.data.meshes.remove(original)
    part=slab.object(state['collection'],f'OFFICE R16 Floor{level} editorial slab section')
    part['gravity_source_event']='Existing native slab; visible through wipe only'
    state.setdefault('r16_slab_sections',[]).append((part,325 if level==0 else 339))
    objects.append(part)


def _side_console(state,z):
    """Shared desk/leg/chair assembly on the source right corridor wall.

    The old generic bank skip left this entire source desk empty. The solved
    F330 worktop corners give x=7.18..8.14, y=1.10..5.94 at z+.76. Those
    dimensions stay fixed in world space through the moving camera.
    """
    b=base._Mesh(state['materials'])
    xl,xr,y0,y1,top=7.18,8.14,1.10,5.94,.76
    for ya,yb in ((y0,3.52),(3.52,y1)):
        b.box(((xl+xr)/2,(ya+yb)/2,z+top),(xr-xl,yb-ya,.065),4,edge=0,width=.004)
        # The source sees a cool panel on the aisle side, with warm light
        # from the glazing on its far end. Both are real finite surfaces.
        b.box((xl+.025,(ya+yb)/2,z+.40),(.055,yb-ya-.03,.66),6,edge=0,width=.004)
        for yy in (ya+.18,yb-.18):
            for x in (xl+.16,xr-.16):
                b.box((x,yy,z+.34),(.055,.055,.63),2,edge=0,width=.003)
                b.box((x,yy,z+.045),(.28,.14,.055),2,edge=0,width=.003)
    b.box(((xl+xr)/2,y0+.025,z+.40),(xr-xl,.055,.66),7,edge=0,width=.004)
    # A restrained paper stack and cup are the visible tabletop detail.
    b.box((7.54,5.53,z+top+.042),(.35,.25,.015),8,edge=0,width=.0015)
    b.box((7.87,3.92,z+top+.095),(.10,.10,.14),3,edge=0,width=.002)
    handle=[(7.925,3.92+.052*math.sin(i*math.pi/12),z+top+.098+.054*math.cos(i*math.pi/12)) for i in range(25)]
    b.polyline(handle,.006,3)
    result=[b.object(state['collection'],'OFFICE R16 corridor right worktop and source props')]
    for i,yy in enumerate((1.64,4.75)):
        chair=base._instance(state['collection'],state['chair_mesh'],
              f'OFFICE R16 corridor side console chair {i}',(8.91,yy,z),math.pi)
        chair.scale=(1.,.86,.83)
        result.append(chair)
    return result


def _desktop_details(state,level):
    """Low-density native paper/desk panels, shared across visible banks."""
    z=-4.5*level
    layout=(state['contract']['r13_layout']['lower_floor'] if level==2
            else state['contract']['r14_layout']['floor0'])
    if level==1:
        return _side_console(state,z)
    b=base._Mesh(state['materials'])
    # Small details on only the source-near banks. Far clutter has no value.
    x=layout['table_x'];top=layout['table_top']+.04
    for row in range(3):
        y=layout['table_y']+row*layout.get('row_pitch',6.17554)
        for side in (-1,1):
            xx=x+side*layout['table_width']*.28
            b.box((xx,y+.42,z+top),(.26,.35,.008),8,edge=0,width=.0012)
            b.box((xx+side*.16,y+1.14,z+top+.055),(.07,.07,.10),3,edge=0,width=.0014)
    return [b.object(state['collection'],f'OFFICE R16 Floor{level} sparse source desk details')]


def _build_floor(state,level):
    objects=_ORIGINAL['_build_floor'](state,level)
    _separate_slab(state,objects,level)
    objects.extend(_desktop_details(state,level))
    return objects


def _fx_network(state,event):
    fx=_ORIGINAL['_fx_network'](state,event)
    level=event['floor']
    # Source light at F330 is a muted ceiling field, not bright gold bars.
    accent=fx['slashes'].data.materials[0]
    accent.node_tree.nodes['Native painted light'].inputs['Color'].default_value=linear_rgba(
        'c3b9a5' if level==1 else ('e1ceb0' if level==0 else 'e5d0a9'))
    # Primary and secondary cracks share one pane; the small branch marks
    # have a subordinate width instead of every edge being the same tube.
    values=base._camera_values(state['contract'],event['start'])
    floor_z=-4.5*level
    ceiling=3.94 if level==2 else 3.7
    graph=base._Mesh(state['materials'])
    for i,path in enumerate(event.get('fracture_paths_px',[])):
        points=[base._native_point(values,*point,x=.16) for point in path]
        for point in points:
            point.z=min(floor_z+ceiling-.08,max(floor_z+.10,point.z))
        extent=sum((b-a).length for a,b in zip(points,points[1:]))
        width=.012 if extent>.75 else (.008 if extent>.30 else .0045)
        for j,(a,b) in enumerate(zip(points,points[1:])):
            graph.line(a,b,width*(1.-.16*j/max(1,len(points)-2)),24)
    replacement=graph.object(state['collection'],fx['cracks'].name+' hierarchy')
    old=fx['cracks'].data
    fx['cracks'].data=replacement.data
    bpy.data.objects.remove(replacement,do_unlink=True)
    if old.users==0:
        bpy.data.meshes.remove(old)
    fx['cracks']['gravity_art_hierarchy']='main pane fractures, secondary branches, fine tips'
    return fx


def _add_surface_pigment(mat):
    """Four-node-scale mottling on actual panels, not a painted backdrop."""
    t=mat.node_tree
    emit=t.nodes['Illustrated camera pigment']
    old=emit.inputs['Color'].links[0].from_socket
    texture=base._node(t,'ShaderNodeTexNoise','R16 restrained native panel grain')
    texture.inputs['Scale'].default_value=7.5
    texture.inputs['Detail'].default_value=1.2
    texture.inputs['Roughness'].default_value=.62
    t.links.new(t.nodes['World surface geometry'].outputs['Position'],texture.inputs['Vector'])
    amount=base._node(t,'ShaderNodeMapRange','R16 panel grain value range')
    amount.inputs['To Min'].default_value=.955
    amount.inputs['To Max'].default_value=1.035
    t.links.new(texture.outputs['Fac'],amount.inputs['Value'])
    mix=base._node(t,'ShaderNodeMixRGB','R16 panel pigment variation')
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
    t.links.new(old,mix.inputs[1]);t.links.new(amount.outputs['Result'],mix.inputs[2])
    t.links.new(mix.outputs[0],emit.inputs['Color'])


def _attach_corridor_receivers(state):
    # Add real desk illumination with the existing receiver-field primitive.
    mats=state['materials']
    for index in (4,6):
        base._surface_ellipse(mats[index],'R16 corridor console window spill',
            Vector((7.62,4.9,-3.74)),Vector((.47,0,0)),Vector((0,2.5,0)),'dce3ec',.42)
    t=mats[34].node_tree
    emit=t.nodes['Illustrated camera pigment'];old=emit.inputs['Color'].links[0].from_socket
    sep=t.nodes['World coordinates']
    above=base._node(t,'ShaderNodeMath','R16 return wall blue belt lower');above.operation='GREATER_THAN';above.inputs[1].default_value=-2.97;t.links.new(sep.outputs['Z'],above.inputs[0])
    below=base._node(t,'ShaderNodeMath','R16 return wall blue belt upper');below.operation='LESS_THAN';below.inputs[1].default_value=-2.39;t.links.new(sep.outputs['Z'],below.inputs[0])
    mask=base._node(t,'ShaderNodeMath','R16 finite return wall blue belt');mask.operation='MULTIPLY';t.links.new(above.outputs[0],mask.inputs[0]);t.links.new(below.outputs[0],mask.inputs[1])
    strength=base._node(t,'ShaderNodeMath','R16 subdued return belt');strength.operation='MULTIPLY';strength.inputs[1].default_value=.42;t.links.new(mask.outputs[0],strength.inputs[0])
    mix=base._node(t,'ShaderNodeMixRGB','R16 source return wall belt pigment');mix.inputs[2].default_value=linear_rgba('73829f');t.links.new(strength.outputs[0],mix.inputs[0]);t.links.new(old,mix.inputs[1]);t.links.new(mix.outputs[0],emit.inputs['Color'])
    for index in (6,7,10,21,33,34):
        _add_surface_pigment(mats[index])


def build(scene,frame=309):
    # Only construction hooks are swapped; all original module files remain
    # byte-identical and no caller outside this isolated route is affected.
    replacements={'_impact_graphic':_impact_graphic,'_build_floor':_build_floor,
                  '_fx_network':_fx_network}
    try:
        for name,fn in replacements.items():setattr(base,name,fn)
        state=base.build(scene,frame)
    finally:
        for name in replacements:setattr(base,name,_ORIGINAL[name])
    _attach_corridor_receivers(state)
    state['version']=VERSION;state['source_sha256']=source_id()
    state['stats']['version']=VERSION
    state['stats']['r16_changes']=['asymmetric brush impact','editorial slab release',
        'right corridor console','hierarchical pane marks','muted event receiver light']
    scene.render.use_motion_blur=False
    scene['gravity_source_cuts']='313 graphic insert; 316 return to office'
    scene['gravity_no_interpolation_across_source_cuts']=True
    set_frame(state,frame)
    return state


def set_frame(state,frame,*,keyframe=False):
    receipt=base.set_frame(state,frame,keyframe=keyframe)
    frame=int(frame)
    for obj,last in state.get('r16_slab_sections',[]):
        obj.hide_render=frame>last
        if keyframe:obj.keyframe_insert(data_path='hide_render',frame=frame)
    tracks={
        0:[(309,0.),(315,0.),(316,.53),(319,.60),(321,.50),(325,0.)],
        1:[(325,0.),(328,0.),(329,.17),(330,.34),(331,.09),(333,.075),(334,.34),(335,.41),(339,0.)],
        2:[(339,0.),(349,0.),(350,.37),(351,.23),(352,.10),(354,0.)]}
    for fx in state['fx']:
        node=fx['slashes'].data.materials[0].node_tree.nodes['Native pigment opacity']
        node.outputs[0].default_value=base._source_signal(tracks[fx['event']['floor']],frame)
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    receipt['version']=VERSION
    receipt['r16_slab_release_after']=[325,339]
    return receipt


def validate(state):
    receipt=base.validate(state)
    receipt['version']=VERSION
    receipt['native_r16_changes']=state['stats']['r16_changes']
    receipt['r16_slab_sections']=len(state.get('r16_slab_sections',[]))
    receipt['visual_status']='UNREVIEWED_NATIVE_CANDIDATE'
    return receipt

