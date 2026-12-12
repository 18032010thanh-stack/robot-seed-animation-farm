"""Native lower-body insert, source frames 8118--8143 only.

Authored projected contours at 960x540.  No image is loaded or generated here.
The distinct insert perspective is not a crop of the preceding wide drawing.
The caller supplies native_canvas.Canvas and owns camera, finalize and render.
Key contours are observed at8118,8130 and8143. The decoded interval supplies
seat timing, a four-frame arm deformation, staggered bone-diagram flips and
an impact-ring envelope. Interpolated contours still require native motion QA.
"""
from math import sin, cos, pi, hypot, atan2

from head_native import draw_chalk_path
from room_native import _batch_lines, _material_wear
from native_canvas import _affine_point, _inverse, _triangles, _area

INK = '080712'
KEYS = (8118, 8130, 8143)
# Exact decoded source seat-bottom track: median dark silhouette y over
# x370--419, checked against the source sequence. It captures the early hold,
# two-pixel compression and later lift which three evenly timed keys missed.
SEAT_BOTTOM_TRACK=(320,320,322,322,322,321,319.5,316,316,309,297,297,
                   293,291,287,284,278.5,274,272.5,268,266,261,251,248,246,244)
CHALK_CIRCLES=(
 ((375,179,15.5),(435,150,27)),((375,179,15.5),(435,149,27.5)),
 ((375,182,15),(434,152,27)),((375,182,15),(434,152,27.5)),
 ((375,182,15),(434,152,27)),((374,181,15),(434,151,27.5)),
 ((374,179,15),(434,149,27.5)),((373,175,15),(435,144,27.5)),
 ((371,175,14.5),(434,144,27.5)),((369,167,14.5),(436,135,28)),
 ((368,151,15.5),(439,121,28)),((367,149,16),(438,119,28)),
 ((363,146,14.5),(439,113,28.5)),((362,143,14.5),(439,109,28.5)),
 ((359,136,15),(439,102,29)),((358,131,15),(440,97,29)),
 ((357,122,16),(441,90,29.5)),((356,117,16),(442,84,29.5)),
 ((354,116,15.5),(442,82,29.5)),((353,189,16),(443,76,30)),
 ((354,189,16.5),(443,74,30)),((355,184,16.5),(443,218,30)),
 ((357,173,16.5),(440,206,30)),((358,169,16.5),(439,203,30)),
 ((358,167,16.5),(439,201,30)),((358,165,16.5),(439,199,30)))


def _track(frame, values):
    position=max(0.,min(25.,float(frame)-8118))
    i=int(position);j=min(25,i+1);t=position-i
    return values[i]+(values[j]-values[i])*t


def _pose_value(frame, values):
    bottom=_track(frame,SEAT_BOTTOM_TRACK)
    if frame<=8130:a,b,t=values[0],values[1],(320-bottom)/27.
    else:a,b,t=values[1],values[2],(293-bottom)/49.
    if isinstance(a,(int,float)):return a+(b-a)*t
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _value(frame, values):
    if frame <= KEYS[1]:
        a, b, t = values[0], values[1], (frame-KEYS[0])/(KEYS[1]-KEYS[0])
    else:
        a, b, t = values[1], values[2], (frame-KEYS[1])/(KEYS[2]-KEYS[1])
    if isinstance(a, (int, float)):
        return a+(b-a)*t
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def _path_at(frame, paths):
    """Interpolate identical authored cubic topology, never a skeleton tube."""
    if not len(paths[0]) == len(paths[1]) == len(paths[2]):
        raise ValueError('Insert key contour topology differs')
    out = []
    for parts in zip(*paths):
        if isinstance(parts[0], str):
            if len(set(parts)) != 1:
                raise ValueError('Insert contour command differs')
            out.append(parts[0])
        elif isinstance(parts[0], (tuple, list)):
            if len({len(x) for x in parts}) != 1:
                raise ValueError('Insert cubic point count differs')
            out.append(_pose_value(frame, parts))
        else:
            out.append(_pose_value(frame, parts))
    return out


def _mix_paths(a,b,t):
    out=[]
    for x,y in zip(a,b):
        if isinstance(x,str):out.append(x)
        elif isinstance(x,(tuple,list)):out.append(tuple(v+(w-v)*t for v,w in zip(x,y)))
        else:out.append(x+(y-x)*t)
    return out


def _map_path(q,transform):
    out=list(transform(*q[:2]))
    for item in q[2:]:
        if isinstance(item,str):out.append(item)
        else:
            values=[]
            for i in range(0,len(item),2):values.extend(transform(item[i],item[i+1]))
            out.append(tuple(values))
    return out


def _poly(p, points, fill, stroke=None, width=1):
    p.path([*points[0], *points[1:], 'Z'], fill, stroke, width)


def _soft_ribbon(p, q, radius, color, strength=1., taper=True,gain_stops=None):
    """One native mesh with a continuous transverse alpha field.

    R01's nested solid strokes made visible concentric highlight bands. This
    ribbon carries its own small analytic UV field, not an image or blur pass.
    Only a source-visible contour determines its geometry.
    """
    if p.c.clips:
        raise ValueError('Insert soft ribbon needs an unclipped authored path')
    c=p.c;c.new_path();c.move_to(*q[:2])
    for item in q[2:]:
        if item=='Z':raise ValueError('Insert soft ribbon expects an open path')
        if len(item)==6:c.curve_to(*item)
        else:c.line_to(*item)
    inverse=_inverse(c.matrix)
    points=[_affine_point(inverse,xy) for xy in c._paths[0]['points']]
    c.new_path()
    distances=[0.]
    for a,b in zip(points,points[1:]):
        distances.append(distances[-1]+hypot(b[0]-a[0],b[1]-a[1]))
    total=max(distances[-1],1.)
    lanes=(-1.,-.7,-.4,0.,.4,.7,1.)
    rows=[];uv={}
    for i,(x,y) in enumerate(points):
        a=points[max(0,i-1)];b=points[min(len(points)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];length=max(hypot(dx,dy),1.e-6)
        t=distances[i]/total
        end=min(1.,max(.075,t/.055),max(.075,(1-t)/.055)) if taper else 1.
        r=radius*end*(.88+.12*sin(pi*t)**2)
        row=[]
        for lane in lanes:
            point=_affine_point(c.matrix,(x-dy/length*r*lane,y+dx/length*r*lane))
            row.append(point)
            uv[(round(point[0],8),round(point[1],8))]=(t,(lane+1.)*.5)
        rows.append(row)
    triangles=[]
    for a,b in zip(rows,rows[1:]):
        for k in range(len(lanes)-1):
            triangles.extend([(a[k],a[k+1],b[k+1]),(a[k],b[k+1],b[k])])
    stops=[(0,0),(.12,8),(.24,40),(.36,125),(.5,242),
           (.64,125),(.76,40),(.88,8),(1,0)]
    fill=p.grad((0,0,0,1),[(pos,color+f'{round(alpha*strength):02x}') for pos,alpha in stops])
    uv_order=[]
    for tri in triangles:
        a,b,d=tri;cross=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
        if abs(cross)<2.e-8:continue
        ordered=tuple(reversed(tri)) if cross>0 else tri
        uv_order.extend(uv[(round(v[0],8),round(v[1],8))] for v in ordered)
    obj=p._emit(triangles,fill,(1,0,0,1,0,0),[], 'insert_feathered_ribbon')
    if obj:
        layer=obj.data.uv_layers['CanvasUV']
        for loop in obj.data.loops:
            layer.data[loop.index].uv=uv_order[loop.vertex_index]
        if gain_stops:
            # Optional longitudinal gain retains one continuous soft ribbon.
            # It is used for the observed dimmer knuckle reflection only.
            mat=obj.data.materials[0].copy();mat.name+='ObservedLongitudinalGain';obj.data.materials[0]=mat
            nodes=mat.node_tree.nodes;links=mat.node_tree.links
            uv_node=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap')
            separate=nodes.new('ShaderNodeSeparateXYZ');links.new(uv_node.outputs['UV'],separate.inputs[0])
            ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='LINEAR'
            for i,(position,gain) in enumerate(gain_stops):
                e=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(position)
                e.position=position;e.color=(1,1,1,gain)
            links.new(separate.outputs['X'],ramp.inputs[0])
            surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
            previous=surface.inputs[0].links[0].from_socket
            alpha=_math_node(nodes,links,'MULTIPLY',previous,ramp.outputs['Alpha'])
            links.new(alpha,surface.inputs[0])
        obj['source']='authored_native_contour_with_analytic_alpha'


def _rim(p, q, width=3.0):
    _soft_ribbon(p,q,width*1.8,'f0cea1')


def _arm_rim(p,q,width,frame,shift=False,hand_gain=False):
    # Measured8118 arm profiles: source FWHM8--11px against R03's4--5px.
    # Source is broader and less bright at its center. Retain one smooth
    # field, rather than returning to the visible nested bands from R01.
    if shift:
        amount=max(0.,min(1.,_pose_value(frame,[1.,0.,0.])))
        q=_map_path(q,lambda x,y:(x,y+amount*(4. if x<=310 else 3. if x<=430 else 2.)))
    _soft_ribbon(p,q,width*3.3,'e4c08e',.96,True,
                 [(0,.62),(.22,.62),(.32,1.),(1,1.)] if hand_gain else None)


def _feathered_fill(p,q,fill,feather=3.,name='insert_feathered_surface'):
    """Native inner mesh and a continuous alpha bank around its contour.

    The existing Canvas triangulator handles the authored polygon. A second
    UV carries only edge coverage, so color fields remain in design-space UV.
    This replaces hard filled edges without raster masks or stacked glows.
    """
    if p.c.clips:raise ValueError('Insert feathered surface expects no clip')
    c=p.c;c.new_path();c.move_to(*q[:2])
    for item in q[2:]:
        if item=='Z':c.close_path()
        elif len(item)==6:c.curve_to(*item)
        else:c.line_to(*item)
    inverse=_inverse(c.matrix)
    points=[_affine_point(inverse,v) for v in c._paths[0]['points']]
    c.new_path()
    if hypot(points[0][0]-points[-1][0],points[0][1]-points[-1][1])<1.e-6:points.pop()
    winding=1. if _area(points)>0 else -1.
    inner=[];outer=[];count=len(points)
    for i,(x,y) in enumerate(points):
        a=points[(i-1)%count];b=points[(i+1)%count]
        dx,dy=b[0]-a[0],b[1]-a[1];length=max(hypot(dx,dy),1.e-6)
        width=feather(x,y) if callable(feather) else feather
        nx,ny=-dy/length*winding*width*.5,dx/length*winding*width*.5
        inner.append((x+nx,y+ny));outer.append((x-nx,y-ny))
    authored=[(tri,(1.,1.,1.)) for tri in _triangles(inner)]
    for i in range(count):
        j=(i+1)%count
        authored.extend([((outer[i],outer[j],inner[j]),(0.,0.,1.)),
                         ((outer[i],inner[j],inner[i]),(0.,1.,1.))])
    triangles=[];alpha_order=[]
    for tri,alpha in authored:
        world=tuple(_affine_point(c.matrix,v) for v in tri)
        area=_area(list(world))
        if abs(area)<1.e-8:continue
        triangles.append(world)
        alpha_order.extend(tuple(reversed(alpha)) if area>0 else alpha)
    obj=p._emit(triangles,fill,c.matrix,[],name)
    if not obj:return
    layer=obj.data.uv_layers.new(name='InsertEdgeCoverage')
    for loop in obj.data.loops:layer.data[loop.index].uv=(alpha_order[loop.vertex_index],0.)
    mat=obj.data.materials[0].copy();mat.name+='FeatheredBank';obj.data.materials[0]=mat
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    previous=surface.inputs[0].links[0].from_socket if surface.inputs[0].is_linked else surface.inputs[0].default_value
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='InsertEdgeCoverage'
    split=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],split.inputs[0])
    ramp=nodes.new('ShaderNodeMapRange');ramp.clamp=True;ramp.interpolation_type='SMOOTHERSTEP'
    links.new(split.outputs['X'],ramp.inputs['Value'])
    alpha=_math_node(nodes,links,'MULTIPLY',previous,ramp.outputs['Result'])
    links.new(alpha,surface.inputs[0])
    obj['source']='authored_native_surface_with_feathered_boundary'
    return obj


def _math_node(nodes,links,operation,a,b=None):
    node=nodes.new('ShaderNodeMath');node.operation=operation
    for value,socket in ((a,node.inputs[0]),(b,node.inputs[1])):
        if value is None:continue
        if isinstance(value,(int,float)):socket.default_value=value
        else:links.new(value,socket)
    return node.outputs[0]


def _floor_field(p,fill):
    """Low-frequency native light field fitted to 31 clear floor anchors.

    It replaces the isolated elliptical halo, not the source texture. There
    are four RGB coefficients and three Gaussian lobes; no sampled image
    array is retained in or read by the production scene.
    """
    mat=p._material(fill);nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    sep=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],sep.inputs[0])
    def gaussian(cx,cy,sx,sy):
        x=_math_node(nodes,links,'DIVIDE',_math_node(nodes,links,'SUBTRACT',sep.outputs['X'],cx),sx)
        y=_math_node(nodes,links,'DIVIDE',_math_node(nodes,links,'SUBTRACT',sep.outputs['Y'],cy),sy)
        r=_math_node(nodes,links,'ADD',_math_node(nodes,links,'MULTIPLY',x,x),_math_node(nodes,links,'MULTIPLY',y,y))
        return _math_node(nodes,links,'EXPONENT',_math_node(nodes,links,'MULTIPLY',r,-1))
    coefficients=[(0.,.00439353,.03788998),(.06241414,.08745731,.14233340),
                  (.23140739,.22263371,.24756600),(.09928001,.11962509,.19106793)]
    lobes=[gaussian(450,260,1100,105),gaussian(450,395,455,76),gaussian(450,518,330,95)]
    rgb=nodes.new('ShaderNodeCombineColor');rgb.mode='RGB'
    for channel in range(3):
        value=coefficients[0][channel]
        for i,lobe in enumerate(lobes):
            value=_math_node(nodes,links,'ADD',value,_math_node(nodes,links,'MULTIPLY',lobe,coefficients[i+1][channel]))
        links.new(value,rgb.inputs[channel])
    links.new(rgb.outputs['Color'],emission.inputs['Color'])
    mat['insert_floor_field']='three_native_gaussians_from_sparse_clear_floor_anchors'


def _basin_field(p,fill):
    # Source side slopes are substantially darker than the center at the same
    # y. R01's one-dimensional gradient erased that bowl depth.
    mat=p._material(fill)
    if mat.get('insert_basin_field'):return
    mat['insert_basin_field']=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    current=emission.inputs['Color'].links[0].from_socket
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap')
    sep=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],sep.inputs[0])
    x=_math_node(nodes,links,'DIVIDE',_math_node(nodes,links,'SUBTRACT',sep.outputs['X'],440),240)
    x2=_math_node(nodes,links,'MULTIPLY',x,x)
    factor=_math_node(nodes,links,'EXPONENT',_math_node(nodes,links,'MULTIPLY',_math_node(nodes,links,'MULTIPLY',x2,x2),-1))
    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX'
    links.new(factor,mix.inputs[0])
    # Linear equivalents of the muted gray-violet side slope #413c48.
    mix.inputs[1].default_value=(.05286,.04519,.06480,1.)
    links.new(current,mix.inputs[2]);links.new(mix.outputs[0],emission.inputs['Color'])


BOWL_STOPS=((0,'8e8c96'),(.169,'96959c'),(.337,'99969e'),(.506,'898b98'),
            (.674,'757486'),(.843,'6c7089'),(1,'666d85'))


def _basin_fill(p):
    return p.grad((0,320,0,498),BOWL_STOPS)


def _fissure(p,points,widths):
    # Observed slab cracks widen toward camera and have unequal opposing
    # banks. They are dark gaps, rather than constant-width radial pen lines.
    left=[];right=[]
    for i,((x,y),width) in enumerate(zip(points,widths)):
        a=points[max(i-1,0)];b=points[min(i+1,len(points)-1)]
        dx,dy=b[0]-a[0],b[1]-a[1];length=max(hypot(dx,dy),1.e-6)
        nx,ny=-dy/length,dx/length
        left.append((x+nx*width*.40,y+ny*width*.40))
        right.append((x-nx*width*.60,y-ny*width*.60))
    polygon=left+list(reversed(right))
    _feathered_fill(p,[*polygon[0],*polygon[1:],'Z'],
        p.grad((0,300,0,550),['263149','101a33']),min(2.7,min(widths)*.7),'insert_slab_gap')
    q=[*right[0],*right[1:]]
    _soft_ribbon(p,q,4.8,'b8c0d4',.34,False)


def _soft_scuff(p,q,color):
    # A few authored curved patches, with native low-frequency edge wear.
    # This field softens the pigment boundary; it does not generate new marks.
    _material_wear(p,color,.22,.29)
    _feathered_fill(p,q,color,4.2,'insert_worn_patch')


def _floor_transform(p, frame):
    s, dx, dy = _value(frame, [(1.,0.,0.), (1.042,1.5,6.), (1.084,5.,12.)])
    p.c.translate(447+dx, 400+dy)
    p.c.scale(s, s)
    p.c.translate(-447, -400)


def _foot_transform(p, frame, left):
    bounds = ([(220,375,363,457), (209,379,359,467), (198,382,354,475)] if left else
              [(535,355,700,446), (537,362,706,454), (538,358,714,466)])
    x, y, x1, y1 = _value(frame, bounds)
    a, b, c, d = bounds[0]
    p.c.translate(x, y)
    p.c.scale((x1-x)/(c-a), (y1-y)/(d-b))
    p.c.translate(-a, -b)


PIT = [151,391,(155,365,180,349,223,335),(256,324,309,322,352,319),
       (459,305,592,316,670,341),(715,357,737,382,742,406),
       (741,420,731,430,719,436),(700,447),(675,454),(650,461.5),
       (625,467.5),(600,477),(575,481.5),(550,485.5),(525,486),
       (500,486.5),(475,488),(450,488),(425,487),(400,486),
       (379,487),(365,484.5),(350,483.5),(337,480),(325,478),
       (300,474),(275,470.5),(250,465),(239,463),(225,455),
       (210,454),(200,448.5),(185,444),(173,436),(159,429),
       (146,417),(151,391),'Z']


def _background(p, frame):
    p.c.save(); _floor_transform(p, frame)
    floor = p.grad((0,120,0,570), [(0,'34435f'),(.38,'43526c'),(1,'343d5a')])
    p.box(-140,-120,1240,780,floor)
    _floor_field(p,floor)
    _material_wear(p, floor, .035, .34)
    wall = p.grad((0,-40,0,145), ['151a33','222943','26324e'])
    _poly(p,[(-140,-120),(1100,-120),(1100,119),(-140,150)],wall)
    _material_wear(p, wall, .15, .6)
    for x in [25,98,184,298,838,908]:
        p.line([x,-100,(x+6,126)],'0d142b',2.5)
    p.path([-100,135,(120,126,267,118,437,117),(790,116,962,115,1100,110)],None,'121b33',4)
    _poly(p,[(24,56),(150,47),(143,121),(25,125)],'171d36','0c142b',2)
    p.path([802,96,(941,85),(944,102),(806,111),'Z'],'755f3c','302d3c',3)
    marks=[]
    for j in range(15):
        x=34+j*20
        y=-3+(j%3)*5
        for k in range(4):
            xx=x+k*3.1
            marks.append([(xx,y),(xx+.7,y+17+(k%2)*3)])
        marks.append([(x-1,y+14),(x+11,y+3)])
    _batch_lines(p, marks, '93a3c35a',1.5)
    for pts in [
        [(8,35),(17,34),(18,44),(23,46),(14,49),(10,42)],
        [(82,21),(86,28),(80,35),(84,41),(74,39),(73,31)],
        [(886,12),(893,20),(889,28),(897,36),(889,40),(882,29)],
        [(916,50),(923,49),(923,63),(929,69),(917,68),(913,58)],
        [(15,101),(24,98),(28,105),(19,110),(14,108)]]:
        _poly(p,pts,'66738b55')
    # Four low-contrast worn floor arcs, not the six sharp R01 grid strokes.
    for q,w in [([0,165,(242,113,698,136,960,202)],1.4),
                ([-25,262,(272,185,718,197,1000,314)],1.4),
                ([-25,311,(263,225,744,247,1020,393)],1.6),
                ([-20,470,(250,334,750,353,1000,481)],1.5)]:
        _soft_ribbon(p,q,w,'a4afc2',.25,False)
    cracks=[
        [(0,222),(94,249),(104,269),(181,286)],
        [(-20,339),(52,346),(84,355),(163,367)],
        [(-20,447),(71,434),(115,424),(163,423)],
        [(-20,549),(101,501),(241,461)],
        [(245,550),(311,517),(337,489)],
        [(558,551),(529,516),(506,487)],
        [(1000,550),(840,507),(687,462)],
        [(1000,516),(855,483),(720,452)],
        [(1000,396),(890,402),(806,403),(743,398)],
        [(1000,365),(926,358),(857,369),(748,371)],
        [(1000,252),(904,278),(817,298),(696,325)]]
    widths=[(3.4,3.7,4.,2.8),(2.5,1.8,2.6,3.8),(2.2,3.2,1.7,2.8),
            (8.,5.,2.4),(10.,6.,2.2),(10.,7.,2.4),(9.,6.,3.),
            (5.3,3.7,2.7),(3.,2.7,2.4,2.2),(4.2,3.5,2.7,3.),(2.8,3.4,4.3,2.8)]
    for points,values in zip(cracks,widths):_fissure(p,points,values)
    # These existing cracks are occluded at8118 and become visible under the
    # rising seat. The exact late insert shows them; they are not new rays.
    for q in [[318,216,(341,268),(351,298),(363,329)],
              [506,230,(494,253),(497,275),(487,289),(482,309),(461,329)]]:
        p.line(q,'4e5260bd',2.4)
        _soft_ribbon(p,[q[0]+2,q[1],*((v[0]+2,v[1]) for v in q[2:])],1.7,'c0c3d0',.65)
    # Local worn slab banks are separate source-observed patches. They do not
    # form the complete bright halo removed in R02. Positions/widths are
    # authored from the exact near-edge and contact crops, not random noise.
    banks=[
      ([134,395,(140,380,150,367,168,363),(161,378,159,398,162,414),
         (165,426,173,437,184,442),(165,437,151,432,146,421),
         (138,411,136,404,134,395),'Z'],'bfcbd34c',8.),
      ([162,432,(183,448,206,451,226,461),(244,469,263,474,282,477),
         (303,481,324,482,338,489),(315,486,290,487,271,480),
         (243,476,218,470,198,461),(178,452,165,444,162,432),'Z'],'cad0dd30',5.5),
      ([252,477,(299,486,354,496,403,497),(416,502),
         (374,505,316,499,263,486),(252,477),'Z'],'cad0dd22',6.5),
      ([462,493,(507,495,566,489,614,478),(621,482),
         (584,493,532,502,465,502),(462,493),'Z'],'cad0dd22',6.5),
      ([700,446,(728,428,743,408,738,391),(736,378,728,367,721,364),
         (743,374,754,396,751,416),(750,432,732,451,711,460),
         (700,446),'Z'],'d3cbd32e',8.)]
    for q,color,width in banks:_feathered_fill(p,q,color,width,'insert_local_worn_bank')
    # Irregular depressed slab boundary, with a wider soft bank at the sides
    # and the source's thin, broken near edge. It is no longer a hard oval.
    bowl=_basin_fill(p)
    _basin_field(p,bowl)
    _material_wear(p,bowl,.025,.24)
    _feathered_fill(p,PIT,bowl,lambda x,y:7.5 if (x<200 or x>700) and y<449 else 2.0,
                   'insert_depressed_slab')
    _soft_ribbon(p,[152,390,(177,352,270,323,352,320),(459,308,589,316,666,341)],
                 6.4,'403a45',.55)
    p.line([200,448.5,(210,454),(225,455),(239,463),(250,465),
            (275,470.5),(300,474),(325,478),(337,480),(350,483.5),
            (365,484.5),(379,487),(400,486),(425,487),(450,488),
            (475,488),(500,486.5),(525,486),(550,485.5),(575,481.5),
            (600,477),(625,467.5),(650,461.5),(675,454)],'473d58a8',.75)
    _soft_ribbon(p,[155,392,(142,418,159,439,185,451)],9,'423849',.55)
    _soft_ribbon(p,[718,371,(740,395,731,421,708,440)],8,'493b49',.45)
    # Faint existing footprint/scuff impressions in the basin, not new debris.
    p.line([443,399,(434,389,450,383,471,389),(490,391,499,401,504,411)],'6f6c7950',8)
    p.line([353,472,(373,481,397,477,416,470),(423,468,429,463,436,462)],'474457a0',6.2)
    p.line([417,470,(428,468,432,464,436,462)],'bfc0ccab',2)
    # Two isolated impressions and one connected worn patch are visible in
    # the exact source. R01/R02's regular separated diamonds were incorrect.
    _soft_scuff(p,[718,441,(726,436,734,434,741,439),
        (744,442,749,443,752,445),(745,450,731,450,722,447),
        (716,447,714,444,718,441),'Z'],'595968de')
    _soft_scuff(p,[777,441,(784,437,797,437,805,440),
        (812,443,810,446,804,448),(794,447,786,449,780,445),
        (776,445,774,442,777,441),'Z'],'354157e5')
    _soft_scuff(p,[851,414,(863,410,877,412,887,415),
        (899,413,909,414,919,418),(912,422,909,423,913,427),
        (929,424,950,429,963,435),(975,440,976,446,963,451),
        (950,453,945,450,939,452),(949,456,957,457,963,464),
        (973,475,976,490,963,501),(941,505,914,501,900,498),
        (890,504,877,500,870,496),(854,495,840,492,830,487),
        (815,490,805,484,805,478),(789,476,778,472,784,467),
        (774,461,764,463,765,457),(770,451,791,453,804,458),
        (814,453,827,453,840,457),(849,454,853,451,860,449),
        (844,445,835,441,837,435),(849,433,860,436,870,437),
        (864,430,861,431,851,428),(841,424,840,418,851,414),'Z'],'23314bdc')
    for q,r in [([854,439,(882,448,907,450,929,453)],2.9),
                ([804,461,(823,467,850,468,870,473)],2.4),
                ([866,476,(893,480,922,481,949,485)],3.2),
                ([912,432,(929,439,947,440,963,442)],2.5)]:
        _soft_ribbon(p,q,r,'6b7893',.65)
    p.c.restore()


def _contact_pockets(p, frame):
    for left,cx,cy,rx,ry in [(True,268,435,94,22),(False,596,430,101,18)]:
        p.c.save();_foot_transform(p,frame,left)
        p.c.translate(cx,cy);p.c.scale(rx,ry)
        p.el(0,0,1,1,p.grad((0,0,1),[(0,'242430'),(.64,'252530'),(.84,'30303dce'),(1,'30303d00')]))
        p.c.restore()
    # Deterministic pale fragments are already visible inside contact pockets.
    for left,pts in [(True,[(194,432),(211,429),(345,436),(354,433)]),
                     (False,[(513,431),(524,429),(678,432),(689,430)])]:
        p.c.save();_foot_transform(p,frame,left)
        for i,(x,y) in enumerate(pts):p.el(x,y,.65 if i%2 else .85,.65,'c6c3ccb8')
        p.c.restore()


def _feet(p, frame):
    p.c.save();_foot_transform(p,frame,True)
    q=[233,371,(247,373,272,373,290,370),(291,390,302,403,314,414),
       (327,425,346,433,354,439),(360,445,360,448,354,451),
       (333,454,297,448,272,440),(253,435,237,435,225,428),
       (224,413,227,390,233,371),'Z']
    p.path(q,p.grad((246,376,303,451),['8c8791','96909a','827a8f']),INK,9.5)
    p.path([231,392,(244,399,264,408,284,405),(281,415,269,423,256,420),
            (246,415,236,409,229,406),'Z'],'646076',None)
    p.path([232,375,(253,384,276,387,290,379),(290,391,282,401,270,402),
            (251,401,241,392,231,385),'Z'],'5b586f',None)
    p.path([226,408,(247,418,271,424,288,438),(304,448,324,449,337,451),
            (306,451,272,440,251,436),(240,433,232,432,225,429),'Z'],'5d5b72',None)
    _rim(p,[289,374,(290,390,300,403,315,417),(330,430,343,436,350,445)],4.1)
    p.line([295,425,(301,432)],'645b77',5.6)
    p.line([309,425,(316,433)],'645b77',5.6)
    p.line([241,385,(239,399,237,411,236,419)],'37324869',1.1)
    p.c.restore()

    p.c.save();_foot_transform(p,frame,False)
    q=[577,353,(593,353,618,364,634,376),(632,387,634,396,649,402),
       (665,409,681,414,697,418),(685,431,660,441,632,445),
       (596,446,565,438,540,431),(538,412,545,395,554,384),
       (564,374,570,366,577,353),'Z']
    p.path(q,p.grad((575,356,619,443),['85818f','7d7889','858093']),INK,10)
    p.path([554,385,(565,391,569,404,587,412),(600,419,613,414,623,403),
            (618,420,607,430,586,427),(571,421,553,417,545,416),'Z'],'59576e',None)
    p.path([542,417,(569,420,593,430,614,436),(631,441,654,439,674,432),
            (658,443,641,448,622,447),(593,443,564,439,540,431),'Z'],'4d4c66',None)
    p.path([576,355,(585,367,607,378,630,380),(629,394,622,403,610,405),
            (588,408,578,392,565,381),'Z'],'656278',None)
    # Source has a broad dark loaded underside before it disappears under the
    # pressure bank. This changes the inset skin boundary, not foot proportion.
    p.path([540,422,(558,426,584,430,603,433.5),
            (613,437,621,439,627,441),(622,446,609,447,597,444),
            (571,440,550,435,540,431),'Z'],INK,None)
    _rim(p,[575,359,(570,374,556,384,551,394)],3.4)
    _rim(p,[628,378,(630,395,650,405,681,417)],4)
    p.line([629,383,(625,394),(620,402)],INK,7)
    p.line([634,430,(638,438)],'514a68',5.2)
    p.line([646,428,(650,435)],'514a68',5.0)
    p.line([657,424,(661,431)],'514a68',4.8)
    p.c.restore()


LEFT_LEG=[
 [153,120,(135,131,137,157,145,186),(158,232,174,300,190,350),
  (195,369,201,379,214,384),(239,391,272,384,291,371),
  (304,361,311,344,304,325),(296,294,287,261,279,240),
  (278,230,274,230,273,245),(256,231,249,194,233,165),
  (214,145,185,130,153,120),'Z'],
 [137,137,(119,145,124,171,131,199),(145,242,162,308,178,363),
  (183,382,191,391,204,395),(230,402,265,394,285,382),
  (298,372,305,354,297,334),(289,303,279,266,269,225),
  (267,216,263,216,261,230),(246,217,236,187,222,166),
  (201,149,171,141,137,137),'Z'],
 [117,115,(94,126,98,150,109,184),(123,234,147,310,165,369),
  (173,390,183,397,197,401),(224,408,257,401,278,388),
  (292,377,299,358,290,336),(282,302,268,252,249,204),
  (246,194,242,194,241,209),(222,197,204,168,190,148),
  (171,130,145,121,117,115),'Z']]

RIGHT_LEG=[
 [648,215,(702,180,751,152,781,153),(800,160,803,173,789,199),
  (763,244,726,294,693,345),(681,363,674,377,663,383),
  (641,378,601,360,582,341),(568,330,573,316,586,299),
  (607,270,629,243,648,215),'Z'],
 [651,204,(710,169,770,141,798,147),(818,152,821,171,805,198),
  (774,244,737,297,702,353),(691,372,684,385,671,391),
  (647,384,607,366,588,347),(574,335,577,322,590,304),
  (614,269,634,235,651,204),'Z'],
 [672,189,(732,153,789,126,815,135),(838,145,838,167,823,193),
  (793,242,749,303,710,365),(699,384,690,396,676,403),
  (651,396,611,377,592,356),(577,344,581,328,594,309),
  (619,270,646,222,672,189),'Z']]

SEAT=[
 [270,117,(342,93,447,93,542,102),(630,101,702,109,746,132),
  (754,163,716,194,671,216),(596,248,533,270,482,292),
  (447,311,414,322,383,315),(334,309,300,282,281,252),
  (275,240,273,225,273,212),(238,216,204,202,177,186),
  (154,172,151,147,167,136),(204,118,241,108,270,117),'Z'],
 [258,100,(331,73,444,56,540,70),(628,75,705,91,756,116),
  (765,147,724,174,679,198),(604,226,543,250,491,272),
  (451,291,418,297,388,288),(339,282,303,258,271,229),
  (264,219,263,207,261,198),(229,202,191,190,163,176),
  (142,161,135,143,150,128),(188,109,225,96,258,100),'Z'],
 [239,61,(315,37,439,14,539,30),(630,43,714,64,774,96),
  (783,126,741,150,692,175),(615,200,548,221,495,238),
  (452,246,418,246,391,240),(341,237,303,216,251,201),
  (245,192,243,183,241,172),(210,178,172,168,143,156),
  (121,142,115,126,130,111),(168,87,207,69,239,61),'Z']]


def _trousers(p, frame):
    right=_path_at(frame,RIGHT_LEG);left=_path_at(frame,LEFT_LEG)
    p.path(right,p.grad((682,201,619,376),['343641','2b2d39','242632']),INK,10)
    # Follow the observed cuff endpoints rather than scaling the entire pose.
    p.c.save();_foot_transform(p,frame,False)
    p.path([778,168,(745,227,689,319,656,367),(663,375),(690,345,748,253,789,180),'Z'],
           '3c3b47',None)
    _batch_lines(p,[[(594,325),(601,331)],[(612,338),(621,344)],
                    [(633,350),(643,356)],[(653,361),(662,366)]],'141621',4.4)
    p.c.restore()
    p.path(left,p.grad((160,180,292,350),['373944','292c39','30323f']),INK,10.5)
    p.c.save();_foot_transform(p,frame,True)
    p.path([157,181,(170,224,183,292,198,343),(207,368,220,376,239,378),
            (213,378,201,369,196,349),(179,285,165,223,157,181),'Z'],'202330',None)
    _batch_lines(p,[[(217,360),(225,365)],[(239,367),(248,366)],
                    [(260,363),(269,359)],[(280,353),(286,348)]],'141622',4)
    p.c.restore()
    rim=_path_at(frame,[
        [283,254,(288,279,298,318,300,341),(302,351,299,360,292,366)],
        [273,238,(278,271,289,319,292,351),(294,362,290,370,284,375)],
        [249,211,(259,251,276,315,281,352),(285,365,280,375,275,382)]])
    _rim(p,rim,3.2)
    seat=_path_at(frame,SEAT)
    p.path(seat,p.grad((420,100,417,318),['414358','30364b','293044']),INK,9)
    p.path(_path_at(frame,[
      [304,166,(309,209,321,276,362,305),(337,296,310,279,291,255),(284,225,291,191,304,166),'Z'],
      [292,146,(302,188,317,255,365,279),(340,271,309,252,282,228),(273,201,279,169,292,146),'Z'],
      [269,110,(289,156,313,209,367,237),(342,228,307,210,258,195),(249,165,256,134,269,110),'Z']]),
      '242c40',None)
    p.line(_path_at(frame,[
      [511,252,(550,240,604,225,644,225)],
      [513,228,(553,218,610,207,650,204)],
      [517,203,(560,203,624,202,675,198)]]),'11131e',7)
    p.line(_path_at(frame,[
      [411,200,(412,222,424,240,437,248)],
      [406,174,(408,194,419,213,433,224)],
      [396,136,(402,157,417,175,430,184)]]),'25293c',4)


ARM_L=[
 [201,94,(240,83,277,61,321,52),(350,43,380,32,400,31),
  (416,34,423,47,430,60),(432,79,433,101,429,116),
  (396,132,354,152,330,156),(324,158,319,152,314,153),
  (279,153,246,158,220,163),(219,145,207,116,201,94),'Z'],
 [151,119,(149,97,153,74,166,58),(206,42,262,20,312,-1),
  (352,-18,389,-28,411,-31),(427,-15,435,13,430,33),
  (402.25,45.75,371.6875,57.9375,340.84375,68.71875),
  (330.5625,72.3125,320.25,75.75,310,79),(270,92,239,101,227,104),
  (211,125,187,146,151,119),'Z'],
 [121,111,(115,75,114,28,128,-9),(164,-31,230,-55,293,-77),
  (326,-88,358,-100,384,-103),(403,-84,416,-51,412,-29),
  (382,-17,346.9375,-6.6875,311.875,1.9375),
  (300.1875,4.8125,288.5,7.5,277,10),(237,22,210,27,205,29),
  (205,68,204,102,195,113),'Z']]

HAND_L=[
 [176,46,(163,44,153,52,147,65),(137,69,134,80,139,91),
  (130,99,136,114,146,124),(147,139,158,145,172,142),
  (187,136,202,126,219,120),(222,108,215,96,205,89),
  (193,70,185,52,176,46),'Z'],
 [145,109,(134,109,127,115,125,123),(118,129,122,141,127,148),
  (122,157,130,167,138,172),(144,181,155,180,164,175),
  (173,168,180,156,180,143),(176,132,168,123,161,119),
  (154,112,149,109,145,109),'Z'],
 [119,109,(109,111,102,117,100,126),(92,133,99,146,105,151),
  (101,161,112,169,119,171),(127,179,139,176,146,169),
  (155,159,158,145,151,134),(147,123,139,116,132,114),
  (126,110,122,109,119,109),'Z']]

ARM_R=[
 [744,89,(792,86,826,103,864,125),(903,145,935,163,962,185),
  (980,205,982,229,964,243),(941,256,907,239,880,229),
  (847,217,816,204,793,187),(779,159,770,123,744,89),'Z'],
 [748,34,(789,21,820,31,861,51),(903,70,937,93,970,113),
  (984,138,989,168,968,188),(942,203,909,195,879,188),
  (845,180,816,174,798,162),(783,127,766,72,748,34),'Z'],
 [747,-40,(793,-48,828,-31,868,-11),(908,10,940,32,972,49),
  (990,73,993,107,973,127),(946,143,909,138,877,131),
  (844,123,817,117,799,106),(783,68,765,1,747,-40),'Z']]


def _align_arm_plane(p,old_a,old_b,new_a,new_b):
    vx,vy=old_b[0]-old_a[0],old_b[1]-old_a[1]
    wx,wy=new_b[0]-new_a[0],new_b[1]-new_a[1]
    p.c.translate(*new_a)
    p.c.rotate(atan2(wy,wx)-atan2(vy,vx))
    scale=hypot(wx,wy)/hypot(vx,vy);p.c.scale(scale,scale)
    p.c.translate(-old_a[0],-old_a[1])


def _arm_planes(p,frame,arm):
    # Existing native clipping keeps the observed sleeve/forearm planes on
    # the arm silhouette. Only the8118 plane contours are measured directly;
    # their transfer to later authored keys awaits those actual render gates.
    c=p.c;c.save();c.new_path();c.move_to(*arm[:2])
    for item in arm[2:]:
        if item=='Z':c.close_path()
        elif len(item)==6:c.curve_to(*item)
        else:c.line_to(*item)
    c.clip()
    c.save()
    _align_arm_plane(p,(220,130),(333,115),
        _pose_value(frame,[(220,130),(201,94),(156,55)]),
        _pose_value(frame,[(333,115),(333,41),(323,-19)]))
    p.path([214,149,(239,143,278,146,317,143),(327,143,331,142,335,140),
            (335,148,331,152,325,154),(293,156,252,160,219,159),
            (215,157,213,153,214,149),'Z'],
           p.grad((0,143,0,164),['867e90','777185','69677b']),None)
    p.line([294,77,(306,83,317,87,327,86)],'766a82',4.1)
    c.restore()
    c.save()
    _align_arm_plane(p,(333,100),(425,90),
        _pose_value(frame,[(333,100),(333,35),(322,-30)]),
        _pose_value(frame,[(425,90),(424,19),(406,-39)]))
    p.path([330,65,(349,53,380,40,398,37),(412,41,422,51,426,63),
            (429,80,429,99,425,112),(401,127,365,143,334,150),
            (339,121,337,88,330,65),'Z'],
           p.grad((335,65,428,128),['8e8a8d','807c83','6d6b74']),None)
    p.path([337,130,(358,132,398,118,426,107),(426,116),
            (401,133,362,151,332,153),(337,130),'Z'],'686675',None)
    p.path([326,61,(336,83,343,114,342,144),(337,152,332,154,330,150),
            (334,124,329,88,321,65),'Z'],'4b4757',None)
    p.line([344,69,(357,63,369,58,374,54)],'62636f',5.2)
    c.restore();c.restore()


def _left_hand(p,frame):
    bulge=8120<=frame<=8123
    hand_frame=8118 if bulge else frame
    p.c.save()
    if bulge:p.c.translate(0,2 if frame<=8122 else 1)
    p.path(_path_at(hand_frame,HAND_L),p.grad((146,53,212,134),['a29ca7','b1a9af','8d8898']),INK,9)
    for paths in [
      [[155,72,(163,87,176,96,187,104)], [129,124,(140,133,145,145,146,158)], [105,127,(115,132,121,145,120,158)]],
      [[173,61,(182,73,191,83,194,90),(191,103,179,116,163,126)],
       [141,118,(151,128,161,137,165,145),(161,157,153,165,146,170)],
       [117,119,(128,128,139,137,141,144),(137,157,129,165,123,168)]],
      [[142,94,(151,106,158,114,164,123)], [126,146,(134,155,140,163,143,170)], [100,148,(108,157,116,165,121,169)]]]:
        p.line(_path_at(hand_frame,paths),INK,4.4)
    p.c.restore()


def _arm_connector(p,frame):
    # Folded cloth/neck connector visible beside the sleeved upper arm. R02
    # omitted this shape and exposed a thin horizontal attachment bar.
    q=_path_at(frame,[
      [432,60,(451,60,464,72,474,87),(485,102,473,118,464,136),
       (460,150,454,165,443,173),(432,183,417,175,414,161),
       (408,149,423,135,428,119),(434,99,438,78,432,60),'Z'],
      [434,-2,(452,4,468,20,478,33),(488,48,473,66,463,84),
       (456,97,453,111,442,120),(433,132,414,123,412,110),
       (408,97,423,81,428,65),(434,46,439,20,434,-2),'Z'],
      [413,-78,(431,-70,447,-51,456,-38),(465,-23,452,-5,444,12),
       (437,28,433,40,425,48),(415,58,398,49,397,35),
       (393,22,407,6,412,-10),(419,-30,422,-57,413,-78),'Z']])
    gy=_pose_value(frame,[70,14,-59])
    p.path(q,p.grad((425,gy,476,gy+77),['9795a1','717280','333b4e']),INK,6.6)
    p.line(_path_at(frame,[
      [439,78,(451,84,457,91,455,100),(448,118,442,143,437,161)],
      [439,22,(453,29,459,37,456,47),(448,67,440,91,435,108)],
      [418,-51,(432,-44,438,-37,434,-27),(426,-9,419,18,415,35)]]),'222637',5.2)


CHEST=[
 [477,66,(484,70,497,81,494,91),(488,111,476,138,475,156),
  (474,179,487,195,512,208),(532,222,552,230,574,226),
  (616,223,661,201,688,180),(700,170,710,160,715,154),
  (727,138,735,126,743,113),(714,125,676,135,653,114),
  (652,87,665,54,678,27),(583,-26,526,11,477,66),'Z'],
 [478,0,(485,5,499,14,496,22),(489,42,478,60,477,77),
  (475,105,494,132,521,147),(544,159,568,169,588,171),
  (635,166,688,137,713,111),(726,99,737,84,742,76),
  (751,62,761,46,767,35),(725,78,686,84,660,62),
  (650,40,666,0,683,-25),(592,-73,526,-51,478,0),'Z'],
 [477,-92,(484,-87,497,-79,494,-71),(487,-51,475,-35,474,-18),
  (474,7,490,31,511,49),(539,67,568,79,593,80),
  (636,76,682,54,709,30),(723,20,735,9,741,0),
  (750,-14,762,-27,768,-41),(725,-16,688,-11,661,-31),
  (652,-55,667,-94,684,-119),(588,-162,517,-142,477,-92),'Z']]


def _chest_value(frame,values):
    bottom=_track(frame,SEAT_BOTTOM_TRACK)
    if frame<=8130:
        a,b,t=values[0],values[1],(320-bottom)/27.
    else:
        # Independent front flexion: source tip171 at8130,112 at8138,
        #80 at8143. The head arc is a separate occluder above this surface.
        fraction=(171-112)/(171-80)
        t=(293-bottom)/27.*fraction if frame<=8138 else fraction+(1-fraction)*(266-bottom)/22.
        a,b=values[1],values[2]
    if isinstance(a,(int,float)):return a+(b-a)*t
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _chest_path(frame,paths):
    result=[]
    for values in zip(*paths):
        result.append(values[0] if isinstance(values[0],str) else _chest_value(frame,values))
    return result


def _chest(p,frame):
    # The pointed folded surface is the front of the shirt/chest, not a jaw
    # or a newly invented face. Source-visible corners/occlusion are authored.
    low=_chest_value(frame,[226,171,80])
    p.path(_chest_path(frame,CHEST),p.grad((502,low-158,622,low),
        ['3d4055','44475d','373d53']),INK,6.5)
    left=_chest_path(frame,[
      [559,80,(566,91,569,113,568,131),(568,152,573,165,579,173)],
      [576,31,(584,47,578,70,576,86),(578,101,585,113,591,118)],
      [579,-63,(587,-47,581,-24,579,-9),(581,6,586,18,592,23)]])
    right=_chest_path(frame,[
      [655,126,(643,139,630,157,611,171)],
      [660,76,(654,88,641,101,625,116)],
      [667,-19,(657,-7,646,8,632,20)]])
    for q in (left,right):
        p.line(q,'2c3045',4.1)
        p.line(_map_path(q,lambda x,y:(x+3.2,y)),'393e53',2.2)


def _upper_crop(p, frame):
    # Only the source-visible cropped torso/arms are authored; no new head pose.
    _chest(p,frame)
    _arm_connector(p,frame)
    p.path(_path_at(frame,ARM_R),p.grad((804,58,919,236),['a09aa6','a9a1ab','8b8498']),INK,10)
    p.line(_path_at(frame,[
      [841,175,(869,198,904,220,939,225)],
      [854,132,(885,155,918,166,947,165)],
      [866,66,(895,88,927,104,949,98)]]),'6f667f',5)
    p.line(_path_at(frame,[
      [812,130,(837,143,851,140,864,137)],
      [810,104,(837,111,864,107,884,102)],
      [807,51,(839,58,871,51,893,42)]]),'776c83',4)
    _rim(p,_path_at(frame,[
      [755,97,(798,89,825,108,854,124),(904,151,938,170,961,189)],
      [758,41,(800,24,826,40,860,54),(904,74,942,101,969,116)],
      [757,-31,(799,-41,833,-24,868,-8),(907,14,942,34,969,54)]]),4.2)
    bulge=8120<=frame<=8123
    if bulge:
        _left_hand(p,frame)
        p.c.save();p.c.translate(0,-1 if frame==8123 else 0)
        p.path([162,111,(191,99,213,99,230,91),(272,77,313,56,350,48),
                (379,43,408,48,427,64),(434,70,430,88,420,103),
                (389,137,346,151,291,157),(239,169,190,166,161,147),
                (156,137,153,119,162,111),'Z'],
               p.grad((286,66,294,162),['b4acb0','c1b9b6','888195']),INK,8.5)
        p.line([226,131,(232,136,241,137,244,141)],INK,6.5)
        p.c.restore()
    else:
        arm=_path_at(frame,ARM_L)
        p.path(arm,p.grad((231,72,392,147),['b1a8ad','ada7ad','777685']),None)
        _arm_planes(p,frame,arm)
        p.path(arm,None,INK,10)
        p.line(_path_at(frame,[
      [323,61,(332,83,338,116,339,144),(338,152,339,160,332,163)],
      [316,-1,(330,23,337,49,338,69),(338,69,338,69,338,69)],
      [299,-77,(316,-51,327,-16,329,-2),(329,-2,329,-2,329,-2)]]),INK,7)
        p.line(_path_at(frame,[
      [234,141,(255,137,280,130,300,121)],
      [229,79,(254,75,278,67,298,57)],
      [159,18,(150,34,152,52,158,66)]]),'70697f',5)
        _left_hand(p,frame)
    if bulge:
        _arm_rim(p,[151,69,(160,59,169,54,177,57),(193,61,207,89,222,94),
                (267,79,315,54,350,52),(382,47,405,51,427,68),
                (438,76,444,56,453,53),(476,48,500,47,518,45)],3.8,frame,hand_gain=True)
    else:
        _arm_rim(p,_path_at(frame,[
      [151,69,(160,59,169,53,177,56),(192,61,202,82,217,92),(230,103,249,87,271,78),(321,58,366,44,400,39),(414,43,423,60,430,62)],
      [128,121,(132,112,140,110,146,115),(159,122,168,134,176,136),(180,103,180,78,191,66),(234,45,280,25,318,9),(354,-9,391,-20,411,-22)],
      [103,129,(107,118,116,113,122,116),(136,122,144,131,149,138),(152,119,152,110,148,100),(153,78,150,47,158,25),(189,6,238,-12,277,-23)]]),3.8,frame,shift=True,hand_gain=True)
        _arm_rim(p,_path_at(frame,[
          [430,62,(437,62,443,51,450,49),(474,46,497,45,518,43)],
          [411,-22,(421,-19,429,-8,440,-8),(465,-14,489,-16,512,-17)],
          [384,-103,(394,-98,408,-84,420,-80),(444,-86,469,-89,491,-92)]]),3.8,frame,shift=True)
    # Source f8118 contains only the large chin/lower-head arc at top. It moves
    # entirely out of view by the last key, independently of the lifting hips.
    chin_dy=_pose_value(frame,[0,-69,-151])
    p.c.save();p.c.translate(0,chin_dy)
    p.path([483,-76,(514,-18,538,39,592,71),(642,107,711,112,770,82),
            (819,60,848,18,875,-36),(730,-130,587,-130,483,-76),'Z'],
           p.grad((624,-45,677,103),['303348','323548','262a3f']),INK,10)
    p.c.restore()


LEFT_BONE = [178,135,(181,126,190,128,194,134),(195,141,191,148,196,153),
    (238,167,295,185,337,198),(346,196,352,187,357,192),
    (361,202,359,225,353,233),(346,239,342,221,336,216),
    (292,198,238,181,198,168),(191,172,188,183,178,181),
    (167,180,170,169,177,160),(170,154,173,144,178,135),'Z']

RIGHT_BONE=[
 [461,169,(469,173,481,185,495,190),(601,165,690,145,744,132),
  (748,122,743,108,753,101),(766,91,778,103,782,117),
  (786,129,787,138,779,145),(791,147,796,164,794,181),
  (792,196,781,202,772,193),(765,187,762,181,759,175),
  (676,192,584,213,502,225),(488,233,480,253,469,251),
  (456,249,453,231,455,212),(456,194,458,180,461,169),'Z'],
 [461,143,(470,149,483,158,497,163),(605,153,701,141,760,132),
  (765,121,762,107,772,101),(785,92,798,104,801,119),
  (805,131,806,141,798,147),(809,151,813,170,809,187),
  (805,202,793,207,784,197),(777,190,773,184,769,177),
  (681,184,587,194,504,196),(489,206,477,225,466,221),
  (453,218,449,202,452,183),(454,165,458,152,461,143),'Z'],
 [455,88,(461,77,480,105,509,111),(618,116,718,120,787,124),
  (792,113,787,98,798,93),(811,85,823,98,826,113),
  (832,130,831,141,821,148),(831,152,834,173,829,188),
  (825,202,813,207,804,196),(797,189,792,181,791,175),
  (691,166,594,157,507,149),(492,150,477,172,467,175),
  (454,174,448,158,449,139),(449,116,451,100,455,88),'Z']]


RIGHT_BONE_PRE_FLIP=[467,99,(478,108,488,122,501,131),(617,133,713,128,785,125),
  (791,114,786,103,798,97),(811,90,825,101,824,115),
  (825,127,827,142,814,147),(826,150,830,171,823,195),
  (821,205,806,207,796,195),(789,185,785,175,781,169),
  (676,170,582,164,502,165),(490,175,476,189,463,190),
  (448,191,444,174,447,154),(449,132,456,112,467,99),'Z']


def _bone_affine(q, target_a, target_b, flip=False):
    # The source shaft angle and discrete roll are explicit diagram states;
    # circles remain separate observed anchors, not a guessed anatomical rig.
    a=(186.,154.);b=(347.,213.)
    vx,vy=b[0]-a[0],b[1]-a[1];wx,wy=target_b[0]-target_a[0],target_b[1]-target_a[1]
    den=vx*vx+vy*vy
    def trans(x,y):
        x-=a[0];y-=a[1]
        u=(x*vx+y*vy)/den;v=(y*vx-x*vy)/den
        if flip:v=-v
        return target_a[0]+u*wx-v*wy,target_a[1]+u*wy+v*wx
    result=list(trans(q[0],q[1]))
    for c in q[2:]:
        if isinstance(c,str):result.append(c)
        else:
            values=[]
            for i in range(0,len(c),2):values.extend(trans(c[i],c[i+1]))
            result.append(tuple(values))
    return result


def _chalk_circle(p, x, y, radius, seed):
    k=.5522847498*radius
    q=[x+radius,y,(x+radius,y+k,x+k,y+radius,x,y+radius),
       (x-k,y+radius,x-radius,y+k,x-radius,y),
       (x-radius,y-k,x-k,y-radius,x,y-radius),
       (x+k,y-radius,x+radius,y-k,x+radius,y),'Z']
    draw_chalk_path(p,q,2.8,seed=seed)


def _chalk(p, frame):
    a=_pose_value(frame,[(186,154),(177,156),(147,147)])
    b=_pose_value(frame,[(347,213),(345,184),(340,128)])
    # Source switches diagram orientation on different exact frames for each
    # thigh. Neither the bone end nor its circle sweeps through the shaft.
    draw_chalk_path(p,_bone_affine(LEFT_BONE,a,b,flip=frame>=8137),2.65,seed=81181)
    bottom=_track(frame,SEAT_BOTTOM_TRACK)
    if frame<=8130:
        right=_mix_paths(RIGHT_BONE[0],RIGHT_BONE[1],(320-bottom)/27.)
    elif frame<=8138:
        right=_mix_paths(RIGHT_BONE[1],RIGHT_BONE_PRE_FLIP,(293-bottom)/27.)
    else:
        post=_map_path(RIGHT_BONE[2],lambda x,y:(x+4*max(0,min(1,(800-x)/345.)),
                                              y+19*max(0,min(1,(800-x)/345.))))
        right=_mix_paths(post,RIGHT_BONE[2],(261-bottom)/17.)
    draw_chalk_path(p,right,2.8,seed=81182)
    left,right=CHALK_CIRCLES[max(0,min(25,int(frame)-8118))]
    _chalk_circle(p,*left,81183)
    _chalk_circle(p,*right,81184)


def _foreground_contact(p, frame):
    # The right forefoot recedes into the sloping near edge.  This is actual
    # source occlusion; the left foot retains its full observed bare outline.
    p.c.save();_foot_transform(p,frame,False)
    # Exact dark-foot columns: source sole ends byx625; source has no exposed
    # dark sole atx630--675. R03's bank was6--10px too low there. The edge now
    # follows that observed overlap, with native geometric feather coverage.
    q=[594,449,(626,444,658,434,681,420),(687,416,692,411,697,410),
       (710,418,708,439,690,452),(658,472,597,484,534,488),
       (554,474,578,460,594,449),'Z']
    _feathered_fill(p,q,_basin_fill(p),3.8,'insert_pressure_bank')
    _soft_ribbon(p,[600,448,(632,441,661,432,681,420),(687,416,692,411,697,410)],
                 3.1,'41394a',.34)
    p.c.restore()
    # The decoded sequence resolves this as an expanding impact ring: a small
    # contact mark at8130, rapid expansion8131--8134, then fading by8141.
    # Its cause is not inferred; only the visible ring and four flecks are drawn.
    ring={8130:(733,451,4.1,1.1,1.),8131:(737,453,23.5,5.3,1.),
          8132:(740,454,36.,7.7,1.),8133:(743,456,43.5,9.,.96),
          8134:(744,457,47.,9.8,.93),8135:(745,458,49.,10.2,.87),
          8136:(746,459,50.,10.5,.78),8137:(746,460,50.,10.7,.67),
          8138:(746,461,50.,10.8,.48),8139:(747,462,50.,10.9,.28),
          8140:(748,462,50.,10.9,.12)}
    if int(frame) in ring:
        x,y,rx,ry,strength=ring[int(frame)]
        if frame==8130:p.el(x,y,rx,ry,'e8e9ef',None)
        else:
            p.el(x,y,rx,ry,None,'e3e6f0'+f'{round(238*strength):02x}',1.0)
            lift=-5.5 if frame==8131 else -3.5 if frame==8132 else 0.
            for i,t in enumerate((-.90,-.32,.32,.90)):
                p.el(x+rx*t,y+lift-(1.2 if i%2 and frame<=8132 else 0),
                     1.15,1.45,'e7e9f2'+f'{round(240*strength):02x}',None)


def draw_closeup(p, frame):
    """Draw exactly source 8118--8143, with a fixed 960x540 camera layout."""
    if not 8118 <= frame <= 8143:
        raise ValueError('Lower-body insert belongs only to source8118--8143')
    before=p.stats.get('objects',0) if hasattr(p,'stats') else 0
    _background(p,frame)
    _contact_pockets(p,frame)
    _feet(p,frame)
    _trousers(p,frame)
    _upper_crop(p,frame)
    _foreground_contact(p,frame)
    _chalk(p,frame)
    return {'source_frame':frame,'design_resolution':[960,540],
            'pose_keys':list(KEYS),'native_only':True,
            'objects_added':p.stats.get('objects',0)-before if hasattr(p,'stats') else None,
            'quality_status':'R04_NATIVE_SOURCE_REQUIRES_ACTUAL_STATIC_AND_MOTION_GATES'}
