"""Native lower-body insert, source frames 8118--8143 only.

Authored projected contours at 960x540.  No image is loaded or generated here.
The distinct insert perspective is not a crop of the preceding wide drawing.
The caller supplies native_canvas.Canvas and owns camera, finalize and render.
Base contours are observed at8118,8130 and8143; the near arm has additional
observed8137/8139 keys. The decoded interval supplies local hand/cap tracks,
seat timing, discrete crease/reflection appearances, a four-frame arm bulge,
staggered diagram flips and an impact ring. Native motion QA is still required.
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


def _keyed_path(frame,frames,paths):
    """Interpolate observed contour keys against the measured lift timing."""
    for i in range(len(frames)-1):
        if frame<=frames[i+1]:
            a=SEAT_BOTTOM_TRACK[frames[i]-8118];b=SEAT_BOTTOM_TRACK[frames[i+1]-8118]
            t=max(0.,min(1.,(a-_track(frame,SEAT_BOTTOM_TRACK))/(a-b)))
            return _mix_paths(paths[i],paths[i+1],t)
    return paths[-1]


def _contour_min_x(q):
    minimum=q[0];start=tuple(q[:2])
    for part in q[2:]:
        if isinstance(part,str):continue
        if len(part)==6:
            for i in range(1,49):
                t=i/48.;u=1-t
                minimum=min(minimum,u*u*u*start[0]+3*u*u*t*part[0]+3*u*t*t*part[2]+t*t*t*part[4])
            start=(part[4],part[5])
        else:minimum=min(minimum,part[0]);start=tuple(part)
    return minimum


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



def _surface_reflection(p,base,q,width,color,strength=1.,surface_profile=True,
                        start_gain=True):
    """An authored distance field on one filled native mesh, never a strip.

    The surface is triangulated once and subdivided for a scalar UV field.
    Closest distance to the observed contour is evaluated at native vertices;
    Blender interpolates it through one material. An independent unsigned
    distance rejects false zero crossings beyond an open ridge endpoint.
    No offset rows can fold or stack alpha. There is no image or texture.
    """
    if p.c.clips:raise ValueError('Surface field expects its explicit closed boundary')
    c=p.c
    def points(path):
        c.new_path();c.move_to(*path[:2])
        for item in path[2:]:
            if item=='Z':c.close_path()
            elif len(item)==6:c.curve_to(*item)
            else:c.line_to(*item)
        result=c._paths[0]['points'][:];c.new_path();return result
    boundary=points(base);ridge=points(q)
    pending=list(_triangles(boundary));triangles=[]
    while pending:
        a,b,d=pending.pop()
        lengths=((a[0]-b[0])**2+(a[1]-b[1])**2,
                 (b[0]-d[0])**2+(b[1]-d[1])**2,
                 (d[0]-a[0])**2+(d[1]-a[1])**2)
        k=max(range(3),key=lengths.__getitem__)
        if lengths[k]<=3.5**2:triangles.append((a,b,d));continue
        u,v,w=((a,b,d),(b,d,a),(d,a,b))[k]
        mid=((u[0]+v[0])*.5,(u[1]+v[1])*.5)
        pending.extend([(u,mid,w),(mid,v,w)])
    segments=[];distance=0.
    for a,b in zip(ridge,ridge[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1];length=hypot(dx,dy)
        if length<1.e-8:continue
        segments.append((a,dx,dy,length,length*length,distance));distance+=length
    cache={}
    def uv(point):
        key=(round(point[0],8),round(point[1],8))
        if key in cache:return cache[key]
        best=float('inf');signed=0.;along=0.
        for a,dx,dy,length,square,start in segments:
            t=max(0.,min(1.,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/square))
            vx,vy=point[0]-a[0]-t*dx,point[1]-a[1]-t*dy
            d2=vx*vx+vy*vy
            if d2<best:
                best=d2;sign=1. if vx*dy-vy*dx>=0 else -1.
                signed=sign*d2**.5;along=(start+t*length)/max(distance,1.)
        across=(signed/width+.35)/1.35 if surface_profile else (signed/width+1.)*.5
        cache[key]=(along,across,best**.5/width);return cache[key]
    stops=([(0,0),(.08,80),(.25926,242),(.40,190),(.55,95),
            (.72,25),(.88,3),(1,0)] if surface_profile else
           [(0,0),(.12,8),(.24,40),(.36,125),(.5,242),
            (.64,125),(.76,40),(.88,8),(1,0)])
    fill=p.grad((0,0,0,1),[(x,color+f'{round(a*strength):02x}') for x,a in stops])
    # Unsigned distance is continuous across an endpoint tangent. Signed
    # distance alone changes from +far to -far there, and interpolation can
    # falsely cross the bright zero ridge. Reject remote triangles regardless
    # of that sign; the one-edge margin preserves real support intersections.
    margin=3.5/(width*(1.35 if surface_profile else 2.))
    visible=[]
    for tri in triangles:
        fields=[uv(v) for v in tri]
        if min(v[2] for v in fields)>1.+3.5/width:continue
        values=[v[1] for v in fields]
        if min(values)>1+margin or max(values)<-margin:continue
        visible.append(tri)
    triangles=visible
    uv_order=[]
    for tri in triangles:
        if abs(_area(list(tri)))<1.e-8:continue
        ordered=tuple(reversed(tri)) if _area(list(tri))>0 else tri
        uv_order.extend(uv(v) for v in ordered)
    obj=p._emit(triangles,fill,(1,0,0,1,0,0),[],'insert_surface_reflection')
    if obj:
        layer=obj.data.uv_layers['CanvasUV']
        support=obj.data.uv_layers.new(name='FieldUnsignedDistance')
        for loop in obj.data.loops:
            along,across,unsigned=uv_order[loop.vertex_index]
            layer.data[loop.index].uv=(along,across)
            support.data[loop.index].uv=(unsigned,0.)
        # Do not mutate Canvas's cached base material: each surface gets its
        # own support mask and its optional existing along/start gain.
        mat=obj.data.materials[0].copy();mat.name+='BoundedSurfaceField';obj.data.materials[0]=mat
        nodes=mat.node_tree.nodes;links=mat.node_tree.links
        surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
        previous=surface.inputs[0].links[0].from_socket
        support_uv=nodes.new('ShaderNodeUVMap');support_uv.uv_map='FieldUnsignedDistance'
        split=nodes.new('ShaderNodeSeparateXYZ');links.new(support_uv.outputs['UV'],split.inputs[0])
        gate=nodes.new('ShaderNodeMapRange');gate.clamp=True;gate.interpolation_type='SMOOTHERSTEP'
        gate.inputs['From Min'].default_value=.85;gate.inputs['From Max'].default_value=1.
        gate.inputs['To Min'].default_value=1.;gate.inputs['To Max'].default_value=0.
        links.new(split.outputs['X'],gate.inputs['Value'])
        alpha=_math_node(nodes,links,'MULTIPLY',previous,gate.outputs['Result'])
        links.new(alpha,surface.inputs[0])
        if start_gain:
            uv_node=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap' and n.uv_map=='CanvasUV')
            separate=nodes.new('ShaderNodeSeparateXYZ');links.new(uv_node.outputs['UV'],separate.inputs[0])
            ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='LINEAR'
            for i,(position,gain) in enumerate(((0,0),(.035,.75),(.1,1.),(1,1.))):
                e=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(position)
                e.position=position;e.color=(1,1,1,gain)
            links.new(separate.outputs['X'],ramp.inputs[0])
            surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
            previous=surface.inputs[0].links[0].from_socket
            alpha=_math_node(nodes,links,'MULTIPLY',previous,ramp.outputs['Alpha'])
            links.new(alpha,surface.inputs[0])
        obj['source']='authored_surface_scalar_distance_field_no_images'
        obj['field_vertices']=len(cache)
        obj['field_support']='unsigned_distance_width_guard_0.85_to_1.0'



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
    # R04's thin closed strips retained flat caps and sharp inset facets. Use
    # the existing continuous-alpha ribbon on the same observed worn banks.
    # The depression occludes their inner halves. Five local, softly ending
    # contours retain the source's interrupted wear, rather than a full halo.
    banks=[
      ([154,366,(145,378,140,390,143,405),(147,421,158,433,178,441)],
       12.5,'bfcbd3',.23),
      ([166,437,(184,450,211,459,237,467),(272,480,308,484,338,488)],
       9.5,'cad0dd',.16),
      ([257,480,(301,489,355,499,412,500)],7.5,'cad0dd',.095),
      ([465,498,(512,498,570,491,618,480)],7.0,'cad0dd',.08),
      ([710,451,(731,438,747,423,747,408),(749,389,738,375,727,367)],
       12.5,'d3cbd3',.16)]
    for q,radius,color,strength in banks:_soft_ribbon(p,q,radius,color,strength,True)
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


def _right_body_path(frame):
    # The observed gray body surface continues up behind the chalk cap.
    # G ended this fill at the old leg/seat joint, exposing background and
    # three unrelated black closing edges inside one continuous surface.
    old=_path_at(frame,RIGHT_LEG)
    prefix=_frame_path(frame,(8118,8126,8130,8133,8137,8139,8143),[
      [0,0,(680,176,721,126,744,111),(750,100,756,98,765,101),
       (786,105,800,124,806,142),(810,160,805,184,789,199)],
      [0,0,(678,164,702,112,729,97),(750,93,763,94,773,99),
       (792,107,806,125,811,144),(815,163,810,183,794,199)],
      [0,0,(684,156,705,92,735,78),(763,78,783,85,791,96),
       (808,105,820,125,824,143),(828,160,822,182,805,198)],
      [0,0,(688,148,710,83,738,74),(768,74,790,83,802,93),
       (820,102,833,120,836,139),(840,159,831,180,812,197)],
      [0,0,(693,141,712,80,735,78),(767,77,794,83,812,92),
       (828,101,840,119,843,138),(846,158,838,178,818,195)],
      [0,0,(695,138,710,75,731,72),(767,72,799,80,816,89),
       (832,99,844,117,847,135),(850,155,842,176,821,194)],
      [0,0,(698,135,705,70,726,67),(762,65,801,76,820,85),
       (836,95,848,112,851,131),(854,151,846,174,823,193)]])
    prefix[:2]=old[:2]
    # Exact lower-leg/cuff controls and endpoints are retained.
    prefix[-1]=(*prefix[-1][:-2],*old[3][-2:])
    return prefix+old[4:]


# Low-frequency sRGB coefficients fitted to private source gray cloth states.
# Only these21 coefficients/state enter Blender; no source image/array is read.
CAP_GRAY_FRAMES=(8133,8137,8143)
CAP_GRAY_COEFFICIENTS=[[[0.19315382788817703, 0.19529644830765575, 0.24903078691112723], [0.00875424911468969, 0.003069358303340609, -0.0003805113151143357], [-0.03732828428563561, -0.042403042155380384, -0.03323973211159033], [0.0062378015612683715, 0.006733763337753068, 0.0012066648118443787], [0.021631545420363166, 0.025481602528060802, 0.017934166988478616], [-0.007955824583614577, 0.002093068841375578, 0.005679957426401552], [0.037681485924646714, 0.04144210241320007, 0.040293572873841464]], [[0.2110419428819498, 0.20755464580972777, 0.25677860222894], [0.000270938796008556, 0.0005677600671810182, -0.003027136946517635], [-0.005791729962637558, -0.0006586524660376433, 0.0018165652685903579], [-0.022078924851885492, -0.01973790285435414, -0.01579070757792264], [-0.009474856804839608, -0.005307600077843228, -0.0048893935017836326], [-7.604415071497399e-06, 0.0005173800185764674, 0.004729783714136757], [0.10555878713932279, 0.1304319621218928, 0.11995568995789699]], [[0.24340909489480864, 0.23831718967716212, 0.28158377302513005], [-0.031030698010202876, -0.03000498911153712, -0.027321356144226757], [0.002504668053909143, 0.006936782117580433, 0.010368576456730342], [-0.03903959096286463, -0.033769519546654046, -0.028616592304150923], [-0.03263187999858863, -0.034002993623758256, -0.029570291053872714], [0.02676117895586084, 0.027024981433832872, 0.02868378088448007], [0.048425398844481986, 0.06982667074490383, 0.06288580225608646]]]


def _cap_gray_material(p,frame,overlay=False):
    """One analytic cloth field on the existing SEAT/right body surfaces.

    Their old unrelated gradients caused a visible diagonal material seam.
    Modify the actual opaque materials and attenuate the old cap grade within
    the same smooth support; no new covering surface or image is introduced.
    """
    gain=_frame_path(frame,(8130,8133,8143),[[0.],[1.],[1.]])[0]
    if gain<=0:return
    obj=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
    mat=obj.data.materials[0].copy();obj.data.materials[0]=mat
    mat.name='Source fitted continuous cap gray '+('old grade support' if overlay else 'opaque cloth')
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    xy=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],xy.inputs[0])
    cap=_frame_path(frame,(8118,8126,8130,8137,8143),[
        [775,159],[780,159],[793,154],[810,143],[816,132]])
    x=_math_node(nodes,links,'SUBTRACT',xy.outputs['X'],cap[0]-810.)
    y=_math_node(nodes,links,'SUBTRACT',xy.outputs['Y'],cap[1]-143.)
    def smooth(value,lo,hi):
        node=nodes.new('ShaderNodeMapRange');node.clamp=True;node.interpolation_type='SMOOTHSTEP'
        node.inputs['From Min'].default_value=lo;node.inputs['From Max'].default_value=hi
        node.inputs['To Min'].default_value=0.;node.inputs['To Max'].default_value=1.
        links.new(value,node.inputs['Value']);return node.outputs['Result']
    def mul(a,b):return _math_node(nodes,links,'MULTIPLY',a,b)
    def sub(a,b):return _math_node(nodes,links,'SUBTRACT',a,b)
    mask=mul(mul(smooth(x,640.,670.),sub(1.,smooth(x,818.,840.))),
             mul(smooth(y,80.,94.),sub(1.,smooth(y,206.,226.))))
    mask=mul(mask,gain)
    if overlay:
        surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
        previous=surface.inputs[0].links[0].from_socket
        links.new(mul(previous,sub(1.,mask)),surface.inputs[0])
    else:
        u=_math_node(nodes,links,'DIVIDE',sub(x,735.),85.)
        v=_math_node(nodes,links,'DIVIDE',sub(y,155.),60.)
        center=_math_node(nodes,links,'ADD',115.,mul(.07,sub(x,710.)))
        ry=_math_node(nodes,links,'DIVIDE',sub(y,center),16.)
        g=_math_node(nodes,links,'EXPONENT',mul(-.5,mul(ry,ry)))
        reflection=mul(g,mul(smooth(x,667.,690.),sub(1.,smooth(x,752.,775.))))
        basis=(1.,u,v,mul(u,u),mul(v,v),mul(u,v),reflection)
        coefficients=[]
        for row in range(7):
            coefficients.append(_frame_path(frame,CAP_GRAY_FRAMES,[state[row] for state in CAP_GRAY_COEFFICIENTS]))
        color=nodes.new('ShaderNodeCombineXYZ')
        for channel in range(3):
            value=mul(basis[0],coefficients[0][channel])
            for b,c in zip(basis[1:],coefficients[1:]):
                value=_math_node(nodes,links,'ADD',value,mul(b,c[channel]))
            value=_math_node(nodes,links,'MINIMUM',.5,_math_node(nodes,links,'MAXIMUM',.041,value))
            value=_math_node(nodes,links,'POWER',_math_node(nodes,links,'DIVIDE',
                _math_node(nodes,links,'ADD',value,.055),1.055),2.4)
            links.new(value,color.inputs[channel])
        emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
        previous=emission.inputs['Color'].links[0].from_socket if emission.inputs['Color'].is_linked else None
        blend=nodes.new('ShaderNodeMixRGB');blend.blend_type='MIX';links.new(mask,blend.inputs[0])
        if previous:links.new(previous,blend.inputs[1])
        else:blend.inputs[1].default_value=emission.inputs['Color'].default_value
        links.new(color.outputs['Vector'],blend.inputs[2]);links.new(blend.outputs['Color'],emission.inputs['Color'])
    obj['cap_tone']='continuous_authored_analytic_gray_no_images'
    obj['cap_tone_role']='attenuated_old_cap_grade' if overlay else 'existing_opaque_cloth_surface'


def _right_body_folds(p,frame):
    # The source creases are short rounded cores with soft narrow shoulders.
    # A/C endpoints and slopes are projected measurements, not anatomy.
    # Keep K's late B start; early B starts under the chalk shaft rather than
    # extending diagonally down-left into I's unsupported visible Y/stub.
    paths=[
      [[693,140,(713,143,735,151,754,155)],
       [701,140,(720,143,742,150,757,154)],
       [716,138,(736,141,753,149,768,155)],
       [738,133,(755,136,772,142,786,149)],
       [738,133,(756,137,776,143,787,149)]],
      [[744,178,(758,173,777,166,793,162)],
       [746,179,(762,174,780,166,795,162)],
       [758,178,(773,171,792,162,809,158)],
       [778,169,(791,164,808,157,824,154)],
       [775,169,(791,161,812,151,830,147)]],
      [[723,182,(733,183,747,188,756,192)],
       [728,182.5,(738,183,751,189,758,192.5)],
       [730,181,(744,184,760,190,773,194)],
       [714,170,(734,172,758,176,779,185)],
       [739,169,(754,173,771,179,785,183)]]]
    for i,keys in enumerate(paths):
        q=_frame_path(frame,(8118,8126,8130,8137,8143),keys)
        if i==1:
            rgb=_frame_path(frame,(8118,8126,8130),[[37,36,47],[37,36,47],[36,37,50]])
            core=''.join(f'{round(v):02x}' for v in rgb)
            p.line(q,'22233180',7.2);p.line(q,core,5.8)
        else:
            width=_frame_path(frame,(8118,8126,8130,8137,8143),[[7.4],[7.4],[7.8],[8.0],[8.0]])[0] if i==0 else 7.4
            p.line(q,'25243475',width+2.4)
            p.line(q,'1b1b29' if i==0 else '1c1d2b',width)


def _trousers(p, frame):
    old_right=_path_at(frame,RIGHT_LEG)
    right=_right_body_path(frame);left=_path_at(frame,LEFT_LEG)
    p.path(right,p.grad((682,201,619,376),['343641','2b2d39','242632']),None)
    _cap_gray_material(p,frame)
    # Only the real outside leg edge is inked. Its hidden upper closing
    # edge no longer crosses the gray cap. Keep lower cuff geometry intact.
    crotch=_pose_value(frame,[(645,242),(651,222),(675,199)])
    # Continue the real outer cap bend down into the leg. Starting at the
    # former leg-top endpoint left an unsupported rounded black dot at8137.
    outline=[*right[4][-2:],*right[5:-1]]
    outline[-1]=(*outline[-1][:-2],*crotch)
    p.line(outline,INK,10)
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
    seat=_seat_path_n(frame)
    p.path(seat,p.grad((420,100,417,318),['414358','30364b','293044']),None)
    _cap_gray_material(p,frame)
    # Draw the actual lower/left outside contour, not the old internal
    # right-side return from the seat top down across the continuous body.
    if frame<8124:p.line([*crotch,*seat[5:-1]],INK,9)
    else:
        p.line([*crotch,*seat[5:8]],INK,9)
        _left_seat_crease_n(p,frame)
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
    cap=_frame_path(frame,(8118,8126,8130,8137,8143),[
        [775,159],[780,159],[793,154],[810,143],[816,132]])
    # The source's continuous cap region has a soft gray light variation,
    # not the saturated-blue gap revealed between G's separate pieces.
    p.path(right,p.grad((cap[0],cap[1],85),
        [(0,'4e4b55f2'),(.5,'3c3b47e0'),(1,'31333d00')]),None)
    _cap_gray_material(p,frame,overlay=True)
    _right_body_folds(p,frame)


ARM_L=[
 [201,94,(240,83,277,61,321,52),(350,43,380,32,400,31),
  (416,34,423,47,430,60),(432,79,433,101,429,116),
  (396,132,354,152,330,156),(324,158,319,152,314,153),
  (279,153,246,158,220,163),(219,145,207,116,201,94),'Z'],
 [145,96,(145,73,145,54,166,46),(208,28,269,9,313,-10),
  (355,-28,389,-38,414,-41),(430,-17,437,16,430,51),
  (400,64,364,80,332,90),(292,96,255,100,228,104),
  (226,114,219,126,214,137),(195,138,174,137,160,137),'Z'],
 [125,91,(111,62,119,15,129,-8),(165,-34,230,-58,300,-78),
  (326,-88,358,-100,384,-103),(403,-84,416,-51,412,-29),
  (382,-17,346.9375,-6.6875,311.875,1.9375),
  (281,10,249,17,226,22),(216,56,202,88,199,109),
  (182,112,160,112,141,111),'Z']]

ARM_L_8137=[132,96,(111,68,125,20,139,-7),(179,-25,239,-48,303,-66),
  (337,-78,369,-88,394,-91),(410,-71,420,-39,417,-16),
  (389,-4,355,16,332,28),(296,36,260,45,235,50),
  (228,72,211,109,203,125),(185,126,166,126,149,125),'Z']
ARM_L_8139=[125,93,(109,66,119,18,131,-8),(172,-34,233,-58,299,-76),
  (331,-88,359,-98,384,-101),(403,-82,416,-50,414,-28),
  (382,-15,347,-4,313,10),(277,20,244,28,221,37),
  (218,67,202,97,198,119),(179,119,157,119,139,118),'Z']


def _left_arm_path(frame):
    return _keyed_path(frame,(8118,8130,8137,8139,8143),
                       [ARM_L[0],ARM_L[1],ARM_L_8137,ARM_L_8139,ARM_L[2]])

HAND_L=[
 [176,46,(163,44,153,52,147,65),(137,69,134,80,139,91),
  (130,99,136,114,146,124),(147,139,158,145,172,142),
  (187,136,202,126,219,120),(222,108,215,96,205,89),
  (193,70,185,52,176,46),'Z'],
 [146,109,(135,109,128,118,129,127),(123,135,130,150,138,158),
  (144,166,151,172,164,175),(178,180,195,177,209,168),
  (222,160,228,148,223,136),(218,126,209,121,197,124),
  (181,129,160,132,146,109),'Z'],
 [119,107,(106,109,99,117,100,124),(92,129,95,141,103,150),
  (108,157,115,164,126,168),(145,177,166,172,184,165),
  (203,158,214,145,217,129),(216,119,210,111,202,109),
  (179,111,145,116,119,107),'Z']]

HAND_EDGE_X=(130.,130.,136.,136.,136.,135.,132.,129.,135.,132.,111.,109.,
             121.,117.5,113.,109.,96.5,94.,98.,96.5,88.,87.,89.,89.,93.,93.)


def _hand_detail_path(frame,paths):
    # Side-on hand keys follow the observed8137/8139 bends; these are not
    # inferred by applying the monotone hip lift to an unchanged round fist.
    return _keyed_path(frame,(8118,8130,8137,8139,8143),[paths[0],paths[1],
        _map_path(paths[2],lambda x,y:(x+5.7,y+7.)),
        _map_path(paths[2],lambda x,y:(x-3.8,y+5.)),
        _map_path(paths[2],lambda x,y:(x+2.2,y))])


def _left_arm_scale(frame):
    if frame==8118:return 1.
    hand_frame=8118 if 8120<=frame<=8123 else frame
    edge=_contour_min_x(_hand_detail_path(hand_frame,HAND_L))-4.5
    # The source has several local left-side compressions between the keys.
    # A projected x deformation preserves the connection atx430 while the
    # visible hand edge follows its measured source trajectory. The complete
    # arm/hand/planes/reflections use the same transform, avoiding separation.
    return (430-_track(frame,HAND_EDGE_X))/(430-edge)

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


def _frame_path(frame,frames,paths):
    """Observed projection keys whose timing is independent of the seat."""
    if frame<=frames[0]:return paths[0]
    for i in range(len(frames)-1):
        if frame<=frames[i+1]:
            return _mix_paths(paths[i],paths[i+1],
                              (frame-frames[i])/(frames[i+1]-frames[i]))
    return paths[-1]


def _right_arm_path_g(frame):
    if frame==8118:return ARM_R[0]
    # Split the last two first-pose cubics without changing their geometry.
    # The later keys need a separate concave elbow landmark: the former
    # straight closing edge incorrectly covered the observed blue opening.
    first=list(ARM_R[0][:2]);start=tuple(first)
    for i,part in enumerate(ARM_R[0][2:-1]):
        a,b,c=tuple(part[:2]),tuple(part[2:4]),tuple(part[4:6])
        if i>=4:
            mid=lambda u,v:((u[0]+v[0])/2.,(u[1]+v[1])/2.)
            ab,bc,cd=mid(start,a),mid(a,b),mid(b,c)
            abc,bcd=mid(ab,bc),mid(bc,cd);m=mid(abc,bcd)
            first.extend([(*ab,*abc,*m),(*bcd,*cd,*c)])
        else:first.append(part)
        start=c
    first.append('Z')
    return _keyed_path(frame,(8118,8130,8133,8137,8139,8143),[
      first,
      [773,30,(815,25,851,45,885,65),(920,84,949,106,970,120),
       (987,142,988,174,968,190),(943,205,907,198,880,191),
       (849,185,825,182,807,181),(811,155,812,130,798,110),
       (781,102,764,83,759,66),(755,50,760,35,773,30),'Z'],
      [776,-6,(817,-13,857,2,892,24),(924,44,950,69,973,85),
       (991,107,993,142,973,167),(947,184,910,183,880,177),
       (854,172,831,170,817,167),(820,140,819,117,804,98),
       (790,90,775,69,768,50),(760,25,764,4,776,-6),'Z'],
      [765,-28,(817,-40,866,-15,907,10),(937,28,958,45,979,58),
       (998,81,998,118,978,145),(954,162,916,163,882,159),
       (866,156,852,156,842,155),(842,131,837,110,824,93),
       (829,86,836,82,841,80),(811,64,779,35,765,-28),'Z'],
      [769,-35,(820,-48,870,-24,912,1),(940,19,962,36,981,49),
       (999,72,1000,109,979,136),(955,152,916,153,882,149),
       (866,147,853,147,842,146),(842,123,837,104,824,87),
       (831,78,840,72,847,68),(817,56,786,25,769,-35),'Z'],
      [775,-49,(823,-61,872,-36,916,-12),(943,5,966,23,983,37),
       (1001,60,1001,97,981,123),(955,140,916,141,882,137),
       (867,136,853,136,842,135),(842,113,835,97,824,85),
       (832,72,842,58,851,49),(820,38,793,13,775,-49),'Z']])


def _right_arm_path(frame):
    old=_right_arm_path_g(frame)
    if frame>=8137:return old
    # Actual dark gray/light gray interface measured on source row runs.
    # The early G straight return crossed x770,y125; the source interface
    # is aroundx800 there and bulges tox811 at8126/y145. Preserve the outer
    # forearm silhouette; replace only its incorrect left closing boundary.
    tail=_frame_path(frame,(8118,8122,8126,8130,8133,8137),[
      [0,0,(847,217,816,204,800,193),(801,179,805,166,806,155),
       (808,145,809,136,802.5,130),(798,117,790,108,780,104),
       (767,99,754,94,744,89)],
      [0,0,(847,216,817,203,801,192),(802,178,806,165,807,154),
       (809,144,810,135,803.5,129),(799,116,791,107,781,103),
       (768,98,755,93,744,89)],
      [0,0,(850,212,823,200,806,184),(807,173,811,160,811,149),
       (813,139,811,132,807,125),(801,114,793,105,785,101),
       (773,93,758,89,748,83)],
      [0,0,(849,185,832,183,818,175),(820,165,824,155,824,145),
       (823,134,820,125,815,118),(807,108,795,96,785,89),
       (768,75,755,50,773,30)],
      [0,0,(854,172,839,170,832,166),(835,155,837,145,835,136),
       (833,124,827,113,820,104),(813,97,807,92,804,98),
       (790,90,775,69,776,-6)],
      [0,0,(866,156,852,156,842,155),(842,131,837,110,824,93),
       (829,86,836,82,841,80),(826,72,810.5,60.75,797,43.625),
       (783.5,26.5,772,3.5,765,-28)]])[2:]
    # The original first4 cubics include the existing observed upper/right
    # arm outline. Finish the final hidden segment at that exact start.
    tail[-1]=(*tail[-1][:-2],*old[:2])
    return old[:6]+tail+['Z']


def _trim_right_edge(q,limit_x):
    """Retain a monotone observed curve through its real merge point."""
    result=q[:2];start=tuple(q[:2])
    for part in q[2:]:
        if part[4]<=limit_x:
            result.append(part);start=tuple(part[4:])
            if abs(part[4]-limit_x)<1.e-8:break
            continue
        low,high=0.,1.
        for _ in range(28):
            t=(low+high)*.5;u=1-t
            x=u*u*u*start[0]+3*u*u*t*part[0]+3*u*t*t*part[2]+t*t*t*part[4]
            if x<limit_x:low=t
            else:high=t
        t=(low+high)*.5
        mix=lambda a,b:tuple(x+(y-x)*t for x,y in zip(a,b))
        a,b,c=tuple(part[:2]),tuple(part[2:4]),tuple(part[4:])
        ab,bc,cd=mix(start,a),mix(a,b),mix(b,c)
        abc,bcd=mix(ab,bc),mix(bc,cd);end=mix(abc,bcd)
        result.append((*ab,*abc,*end));break
    return result


def _right_edge_shadow(p,frame,crease):
    # Source8118 has a connected dark wedge under the warm outer edge. Its
    # black region ends nearx850--860; gray surface is uninterrupted after870.
    # R06 incorrectly continued a round-capped stroke tox906 over that gray.
    if frame<=8123:
        join=_frame_path(frame,(8118,8122,8123),[[864,0],[866,0],[875,0]])[0]
        arm=_right_arm_path(frame)
        top=_trim_right_edge([*arm[:2],arm[2],arm[3]],join)
        lower=_frame_path(frame,(8118,8123),[
          [0,0,(862,128,861,130,858,131),(840,131,814,123,788,111),
           (772,102,758,94,744,89)],
          [0,0,(873,134,871,137,868,138),(846,133,819,122,790,111),
           (775,102,759,94,744,89)]])[2:]
        p.path(top+lower+['Z'],INK,None)
        return
    if frame>=8134:
        # Exact8134--37 source crops show the rounded endpoint emerging on
        # the gray arm. Preserve the genuine late crease, including8139/43.
        p.line(crease,INK,10.)
        return
    # The intervening fold is a narrow connected band. Its far end tapers
    # into the lit outer boundary, rather than leaving an independent cap.
    limit=_frame_path(frame,(8124,8125,8126,8127,8128,8130,8133),[
        [885,20],[894,20],[903,18],[916,16],[932,14],[948,12],[950,10]])
    q=_trim_right_edge(crease,limit[0]);c=p.c;c.new_path();c.move_to(*q[:2])
    for v in q[2:]:c.curve_to(*v)
    inverse=_inverse(c.matrix)
    points=[_affine_point(inverse,v) for v in c._paths[0]['points']]
    c.new_path();upper=[];lower=[];end=points[-1][0]
    for i,(x,y) in enumerate(points):
        a=points[max(0,i-1)];b=points[min(len(points)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];length=max(hypot(dx,dy),1.e-8)
        half=5.*max(0.,min(1.,(end-x)/limit[1]))
        upper.append((x+dy/length*half,y-dx/length*half))
        lower.append((x-dy/length*half,y+dx/length*half))
    polygon=upper+list(reversed(lower[:-1]))
    p.path([*polygon[0],*polygon[1:],'Z'],INK,None)


def _right_arm_details(p,frame):
    # The heavy inner edge joins the concave opening and continues into the
    # right arm. It is visible in the source, not a cap added to the light.
    frames=(8118,8126,8130,8133,8137,8139,8143)
    crease=_frame_path(frame,frames,[
      [786,115,(822,126,852,134,881,144),(890,148,899,153,906,157)],
      [801,116,(837,124,866,120,890,131),(899,136,906,142,913,148)],
      [801,109,(846,112,894,101,925,104),(937,104,947,106,953,110)],
      [814,100,(852,99,889,85,924,82),(935,82,944,84,950,87)],
      [839,81,(870,71,904,54,930,55),(935,55,940,55,942,55)],
      [846,68,(878,57,912,44,933,44),(938,44,942,44,944,45)],
      [849,49,(880,37,913,28,934,29),(938,29,941,29,942,29)]])
    _right_edge_shadow(p,frame,crease)
    # Keep the upper light attached to the same measured lift interpolation
    # as its arm contour; R06 accidentally used a different linear clock.
    # The six authored key states are unchanged.
    upper=_keyed_path(frame,(8118,8130,8133,8137,8139,8143),[
      [755,97,(798,89,825,108,854,124),(904,151,938,170,961,189)],
      [773,34,(814,28,851,48,885,68),(920,89,948,109,970,123)],
      [776,-2,(818,-8,857,7,892,28),(925,48,951,72,973,89)],
      [765,-23,(817,-35,867,-10,908,14),(939,34,959,49,980,62)],
      [769,-30,(821,-43,870,-19,912,5),(941,23,963,40,982,53)],
      [775,-44,(824,-56,873,-31,916,-8),(945,10,967,27,984,41)]])
    _rim(p,upper,4.2)
    p.line(_frame_path(frame,(8118,8130,8137,8143),[
      [841,175,(869,198,904,220,939,225)],
      [869,157,(895,166,923,173,947,168)],
      [880,124,(907,129,937,126,960,116)],
      [880,101,(909,103,936,100,960,86)]]),'6f667f',5)
    p.line(_frame_path(frame,(8118,8130,8137,8143),[
      [812,130,(837,143,851,140,864,137)],
      [875,117,(894,134,914,145,932,150)],
      [889,73,(910,84,928,93,949,99)],
      [895,39,(916,49,930,59,948,64)]]),'776c83',4)


def _align_arm_plane(p,old_a,old_b,new_a,new_b):
    vx,vy=old_b[0]-old_a[0],old_b[1]-old_a[1]
    wx,wy=new_b[0]-new_a[0],new_b[1]-new_a[1]
    p.c.translate(*new_a)
    p.c.rotate(atan2(wy,wx)-atan2(vy,vx))
    scale=hypot(wx,wy)/hypot(vx,vy);p.c.scale(scale,scale)
    p.c.translate(-old_a[0],-old_a[1])


def _arm_planes(p,frame,arm):
    # Source-visible planes stay clipped to the authored arm. R05 replaces
    # the rigidly transferred lower forearm plane with measured late wrist
    # planes; the original8118 plane and its gradient are retained exactly.
    c=p.c;c.save();c.new_path();c.move_to(*arm[:2])
    for item in arm[2:]:
        if item=='Z':c.close_path()
        elif len(item)==6:c.curve_to(*item)
        else:c.line_to(*item)
    c.clip()
    plane=_path_at(frame,[
      [214,149,(239,143,278,146,317,143),(327,143,331,142,335,140),
       (335,148,331,152,325,154),(293,156,252,160,219,159),
       (215,157,213,153,214,149),'Z'],
      [149,94,(157,111,166,124,174,127),(186,128,205,127,218,126),
       (216,132,214,137,212,138),(191,138,174,138,163,136),
       (158,122,152,105,149,94),'Z'],
      [125,51,(131,70,140,90,147,100),(167,102,185,103,201,100),
       (201,106,199,110,198,111),(176,112,161,112,141,111),
       (136,91,128,67,125,51),'Z']])
    gy=_pose_value(frame,[(143,164),(120,140),(96,115)])
    p.path(plane,p.grad((0,gy[0],0,gy[1]),['867e90','777185','69677b']),None)
    p.line(_path_at(frame,[[294,77,(306,83,317,87,327,86)],
        [298,0,(306,4,315,8,326,11)],
        [282,-68,(295,-60,306,-56,317,-53)]]),'766a82',4.1)
    c.save()
    _align_arm_plane(p,(333,100),(425,90),
        _pose_value(frame,[(333,100),(333,53),(322,-30)]),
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
    amount=max(0.,min(1.,_pose_value(hand_frame,[0.,1.,1.])))
    def shade(first,late):
        a=[int(first[i:i+2],16) for i in (0,2,4)]
        b=[int(late[i:i+2],16) for i in (0,2,4)]
        return ''.join(f'{round(x+(y-x)*amount):02x}' for x,y in zip(a,b))
    xy=_pose_value(hand_frame,[(146,53,212,134),(135,112,216,170),(104,112,203,165)])
    hand=_hand_detail_path(hand_frame,HAND_L)
    p.path(hand,p.grad(xy,[shade('a29ca7','777583'),shade('b1a9af','6e6a7a'),
                               shade('8d8898','555467')]),INK,9)
    if amount>.001:
        # The late source shows narrow side-on fingers and a dark returning
        # palm under the wrist, rather than R04's round front-facing fist.
        q=_hand_detail_path(hand_frame,[
          [147,69,(150,68,153,68,156,70),(165,88,170,110,167,128),
           (155,124,144,111,140,94),(138,84,140,74,147,69),'Z'],
          [141,116,(145,115,150,117,153,121),(159,135,163,151,157,165),
           (148,161,136,147,132,135),(129,128,132,121,141,116),'Z'],
          [112,113,(117,110,124,113,128,118),(135,131,137,148,130,160),
           (120,157,107,144,103,133),(99,125,103,118,112,113),'Z']])
        p.path(q,'aaa5af'+f'{round(240*amount):02x}',None)
    for paths in [
      [[155,72,(163,87,176,96,187,104)], [139,126,(146,132,153,141,154,151)], [108,123,(116,130,122,140,124,148)]],
      [[173,61,(182,73,191,83,194,90),(191,103,179,116,163,126)],
       [151,120,(156,130,162,138,158,145),(160,153,155,160,156,165)],
       [126,117,(133,128,138,137,132,144),(134,151,128,157,130,162)]],
      [[142,94,(151,106,158,114,164,123)], [151,151,(155,157,154,162,156,166)], [126,148,(131,155,130,159,130,163)]]]:
        p.line(_hand_detail_path(hand_frame,paths),INK,4.4)
    p.c.restore()


def _underarm_path(frame,paths):
    # Only the real late opening, keyed at8133/8137/8143. Its movement follows
    # measured seat progress, but its blue surface/edges are independently
    # projected; it is not treated as another forearm contour.
    bottom=_track(frame,SEAT_BOTTOM_TRACK)
    if frame<=8137:a,b,t=paths[0],paths[1],(284-bottom)/16.
    else:a,b,t=paths[1],paths[2],(268-bottom)/24.
    return _mix_paths(a,b,max(0.,min(1.,t)))


def _underarm_opening(p,frame):
    if frame<8133:return
    q=_underarm_path(frame,[
      [247,65,(302,55,358,39,405,22),(392,49,370,69,348,77),
       (322,87,283,93,257,96),(241,96,240,82,241,68),'Z'],
      [241,53,(292,44,344,29,391,7),(380,35,359,55,338,64),
       (312,74,273,82,248,87),(231,87,231,73,232,56),'Z'],
      [225,28,(283,17,335,3,379,-17),(368,15,348,36,329,51),
       (305,63,267,72,238,78),(222,80,224,56,225,32),'Z']])
    top=_underarm_path(frame,[[0,48,(0,99)],[0,29,(0,90)],[0,1,(0,80)]])
    p.path(q,p.grad((0,top[1],0,top[2][1]),
        [(0,'29324c'),(.34,'2a3450'),(.48,'3d4967'),(.62,'303c5a'),(1,'28324c')]),INK,10.5)
    # This reflection first becomes visible on exact source8133; it is not
    # extrapolated backward over the earlier upper-forearm reflection.
    rim=_underarm_path(frame,[
      [242,66,(241,84,244,95,257,96),(286,91,326,85,348,74),
       (374,60,393,41,406,22)],
      [233,54,(231,74,233,86,248,87),(278,80,319,75,340,64),
       (365,48,384,30,397,8)],
      [225,34,(223,59,224,76,238,78),(267,69,307,62,330,51),
       (352,36,370,14,384,-11)]])
    _soft_ribbon(p,rim,12.,'e4c08e',.62 if frame==8133 else .96,True)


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
  (727,138,735,126,743,113),(755,103,765,93,774,77),
  (795,38,785,-68,678,27),(583,-26,526,11,477,66),'Z'],
 [478,0,(485,5,499,14,496,22),(489,42,478,60,477,77),
  (475,105,494,132,521,147),(544,159,568,169,588,171),
  (635,166,688,137,713,111),(726,99,737,84,742,76),
  (751,62,761,46,767,35),(779,19,786,2,790,-15),
  (802,-54,790,-120,683,-25),(592,-73,526,-51,478,0),'Z'],
 [477,-92,(484,-87,497,-79,494,-71),(487,-51,475,-35,474,-18),
  (474,7,490,31,511,49),(539,67,568,79,593,80),
  (636,76,682,54,709,30),(723,20,735,9,741,0),
  (750,-14,762,-27,768,-41),(779,-57,786,-74,790,-91),
  (802,-130,790,-212,684,-119),(588,-162,517,-142,477,-92),'Z']]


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


def _chest_fill_outline(frame):
    # Only the exposed early rear return is adjusted. Geometry attribution
    # showed H's point was the actual CHEST outside edge joined to the rear
    # carrier, not a crease that could be hidden with a paint-over polygon.
    # Preserve the front tip, left edge, offscreen closure and all late keys.
    q=_chest_path(frame,CHEST)
    if frame<8123 or frame>=8128:return q
    gain=_frame_path(frame,(8123,8124,8125,8126,8127),
        [[.25,0],[.5,0],[.85,0],[1.,0],[1.,0]])[0]
    a=q[7][-2:];b=q[8][:2];c=q[8][2:4];d=q[8][4:]
    mid=lambda u,v:tuple((x+y)*.5 for x,y in zip(u,v))
    ab=mid(a,b);bc=mid(b,c);cd=mid(c,d)
    abc=mid(ab,bc);bcd=mid(bc,cd);centre=mid(abc,bcd)
    original=[(*ab,*abc,*centre),(*bcd,*cd,*d)]
    dy=a[1]-142.44444444444446
    fitted=[(728,135+dy,730,124+dy,718,121+dy),
            (731,112+dy,739,109+dy,*d)]
    fitted=[tuple(x+(y-x)*gain for x,y in zip(u,v))
            for u,v in zip(original,fitted)]
    return q[:8]+fitted+q[9:]


def _chest(p,frame):
    # The pointed folded surface is the front of the shirt/chest, not a jaw
    # or a newly invented face. Source-visible corners/occlusion are authored.
    low=_chest_value(frame,[226,171,80])
    p.path(_chest_fill_outline(frame),p.grad((502,low-158,622,low),
        ['3d4055','44475d','373d53']),INK,6.5)
    p.path(_chest_path(frame,[
      [525,49,(556,73,594,96,654,103),(649,121,645,133,628,135),
       (602,140,572,127,554,111),(538,95,528,72,525,49),'Z'],
      [530,-19,(561,5,600,31,660,35),(655,51,651,64,634,66),
       (608,70,578,57,560,41),(544,25,533,4,530,-19),'Z'],
      [532,-111,(562,-87,600,-61,660,-57),(655,-41,651,-28,634,-26),
       (608,-22,578,-35,560,-51),(544,-67,534,-88,532,-111),'Z']]),
       '2f334ba8',None)
    # The lower diagonal branches are already present at8118. Source does
    # not show the long vertical folds until8126; R04 wrongly drew them in
    # every early frame. The paired/forked crease is fully visible by8128.
    branches=[
      [[520,166,(542,173,568,175,586,185)],
       [525,100,(547,105,572,110,591,118)],
       [528,4,(550,9,574,15,592,23)]],
      [[619,183,(644,174,673,165,695,157)],
       [626,115,(650,104,680,93,704,85)],
       [632,20,(656,9,686,-2,711,-10)]]]
    for paths in branches:p.line(_chest_path(frame,paths),'2b2e45',5.4)
    if frame<8126:return
    left=_chest_path(frame,[
      [567,70,(572,91,565,115,566,137),(566,151,573,167,585,177)],
      [576,31,(584,47,578,70,576,86),(578,101,585,113,591,118)],
      [579,-63,(587,-47,581,-24,579,-9),(581,6,586,18,592,23)]])
    right=_chest_path(frame,[
      [655,126,(643,139,630,157,611,171)],
      [660,76,(654,88,641,101,625,116)],
      [667,-19,(657,-7,646,8,632,20)]])
    gain=.62 if frame==8126 else .8 if frame==8127 else 1.
    for q in (left,right):
        p.line(q,'2c3045'+f'{round(gain*255):02x}',6.1)
        p.line(_map_path(q,lambda x,y:(x+4.0,y)),'393e53'+f'{round(gain*255):02x}',3.1)
    if frame>=8128:
        for paths in [
          [[583,92,(582,112,580,136,587,156)],
           [592,50,(591,69,589,87,596,104)],
           [594,-45,(593,-26,591,-8,599,10)]],
          [[645,123,(641,139,628,157,617,164)],
           [651,70,(646,87,637,101,628,107)],
           [658,-25,(653,-8,644,6,635,12)]]]:
            p.line(_chest_path(frame,paths),'30344b',3.0)


def _reveal_lower_path(frame):
    # Actual visible contour states, not rigid translations of a hidden part.
    #8131--32 flatten;8133--34 fold down;8135--38 are newly exposed under the
    # diagonal chest edge; the left lobe is revealed again at8139. The right
    # end continues into the arm, beyond the old x805 QA crop boundary.
    frames=(8128,8130,8131,8132,8133,8134,8135,8136,8137,8138,
            8139,8140,8141,8142,8143)
    paths=[
      [654,52,(652,69,660,76,672,75),(686,74,692,63,699,62),
       (710,62,718,70,727,68),(744,68,755,60,765,37),
       (775,29,793,31,813,34)],
      [654,50,(653,62,656,69,669,72),(681,74,688,62,697,61),
       (704,60,712,69,725,70),(741,72,751,65,762,40),
       (774,29,793,31,813,35)],
      [654,44,(653,58,658,65,672,67),(685,69,693,61,701,62),
       (714,62,726,66,738,64),(751,64,759,54,767,34),
       (777,24,794,25,813,29)],
      [655,32,(654,48,657,56,674,59),(688,61,698,59,707,60),
       (720,60,731,63,741,63),(753,62,762,55,769,36),
       (778,17,795,19,813,22)],
      [657,20,(655,39,662,44,681,45),(699,44,714,44,725,48),
       (736,50,741,53,744,59),(748,69,750,79,763,86),
       (777,97,790,98,812,89)],
      [657,10,(655,27,661,34,679,35),(698,34,718,34,733,39),
       (741,45,736,65,748,80),(758,94,776,102,793,100),
       (814,100,832,91,847,83)],
      [732,62,(731,75,737,84,748,90),(760,99,773,103,789,103),
       (801,105,811,102,821,97),(831,93,839,88,845,85),
       (850,82,854,81,859,79)],
      [733,40,(731,57,735,67,748,75),(758,88,773,98,789,100),
       (801,103,812,101,822,96),(832,91,839,85,846,81),
       (850,79,854,77,859,75)],
      [726,50,(726,61,726,68,742,72),(749,76,753,84,757,88),
       (765,96,776,100,790,100),(807,101,823,94,838,86),
       (846,82,852,79,859,76)],
      [719,47,(718,59,724,69,735,71),(745,77,754,87,770,94),
       (784,100,797,101,810,97),(823,94,838,87,848,81),
       (852,79,856,77,860,75)],
      [699,58,(699,70,699,77,711,80),(717,83,724,79,738,64),
       (744,67,749,75,761,83),(776,93,792,97,810,92),
       (830,86,847,76,860,69)],
      [689,51,(689,65,691,73,703,75),(714,75,720,60,729,58),
       (740,58,749,73,768,83),(780,89,797,90,814,84),
       (832,78,847,70,860,64)],
      [689,46,(688,60,691,69,701,74),(713,76,720,60,730,56),
       (741,56,750,73,768,82),(781,88,797,89,814,83),
       (832,77,847,68,860,62)],
      [687,47,(686,60,688,69,699,74),(710,78,719,61,729,58),
       (740,57,749,73,768,82),(780,87,797,88,814,82),
       (831,76,847,67,860,61)],
      [686,47,(685,60,687,69,697,74),(709,79,719,65,728,59),
       (739,58,747,73,767,82),(778,87,795,88,812,82),
       (829,76,846,66,860,59)]]
    return _frame_path(frame,frames,paths)


def _reveal_roof(frame,q):
    # Upper contour of the dark filled surface. The space above it is the
    # actual room, including the late blue triangular opening. No blue patch
    # is painted over an incorrect arm. Gray caps are separate visible planes.
    if 8136<=frame<=8138:
        # The lower roof and side planes share the SAME aperture boundary;
        # separate endpoint guesses in J left a notch and closed its tip.
        left,_=_source_aperture_curves(frame)
        _,right=_late_opening_side_paths(frame)
        bridge=right[4];end=right[3][-2:]
        roof=[(bridge[2],bridge[3],bridge[0],bridge[1],*end)]
        for i in (5,4,3):
            curve=left[i];start=left[i-1][-2:]
            roof.append((curve[2],curve[3],curve[0],curve[1],*start))
        roof.append((q[0],q[1]))
        return roof
    paths=[
      [0,0,(790,23,771,27,758,42),(744,49,722,46,704,49),
       (683,41,663,40,654,50)],
      [0,0,(790,5,772,10,758,40),(736,43,702,42,680,41),
       (665,38,658,32,655,32)],
      [0,0,(792,73,776,50,767,16),(762,6,757,8,751,21),
       (716,23,669,20,657,20)],
      [0,0,(839,80,800,82,780,74),(769,65,762,53,753,51),
       (739,55,734,58,732,62)],
      [0,0,(837,75,815,78,798,75),(776,77,763,62,751,48),
       (736,47,731,48,726,50)],
      [0,0,(837,73,819,76,802,72),(781,74,760,56,747,46),
       (730,48,724,48,719,47)],
      [0,0,(840,68,823,71,811,68),(787,72,758,58,741,48),
       (718,54,704,54,699,58)],
      [0,0,(845,59,833,61,820,60),(790,65,755,48,732,37),
       (714,33,697,38,686,47)]]
    roof=_frame_path(frame,(8128,8132,8133,8135,8137,8138,8139,8143),paths)[2:]
    roof[-1]=(*roof[-1][:-2],q[0],q[1])
    return roof


def _source_aperture_curves(frame):
    # Exact source8136--38 is an actual movement of the same opening. The
    # central key uses the measured blue-support rows, checked against the
    # original native-pixel crop; adjacent observed frames avoid a one-frame
    # geometry jump. These are analytic curves, not a raster mask or texture.
    left=_frame_path(frame,(8136,8137,8138),[
      [757,37,(753,37,750,44,752,48),(753,53,758,60,763,65),
       (768,72,778,77,786,77.5),(793,78,799,77,801,74.5)],
      [763,30.5,(759,30.5,751.5,40,752,46),(752,50,757,52,761,58),
       (766,70,776,77,789,77.5),(796,78,803,77.5,804,75)],
      [762,23,(757,23,746,38,747,45),(748,50,753,55,756,59),
       (763,70,772,76,783,77.5),(793,79,804,75,807,70)]])
    right=_frame_path(frame,(8136,8137,8138),[
      [757,37,(763,38,770,50,777,59),(785,66,795,72,801,74.5)],
      [763,30.5,(769,31,773,44,780,54),(791,64,799,70,804,75)],
      [762,23,(771,23,779,40,785,49),(793,58,803,66,807,70)]])
    return left,right


def _late_opening_side_paths(frame):
    # The source opening is enclosed by an opaque dark surface, not an
    # unbounded triangle of blue room. Native Canvas requires holes to be
    # decomposed into simple contours. These two attached sides join the
    # lower carrier, leaving the observed aperture genuinely open behind it.
    # Visible aperture anchors are source measurements; outer continuations
    # concealed by the arm/chest are construction controls, not observations.
    keys=(8135,8137,8139,8143)
    left=_frame_path(frame,keys,[
      [732,62,(739,45,749,28,761,21),(772,28,778,36,781,43),
       (773,46,765,48,761,49),(758,51,754,56,754,61),
       (745,62,738,63,732,62),'Z'],
      [726,50,(733,30,745,12,760,-4),(772,0,778,6,782,13),
       (771,23,762,27,758,29),(751,31,747,40,747,46),
       (742,49,734,50,726,50),'Z'],
      [699,58,(712,35,741,3,766,-11),(778,-3,782,6,786,13),
       (777,9,770,13,765,15),(757,20,743,40,739,48),
       (727,53,710,55,699,58),'Z'],
      [686,47,(706,22,730,-16,756,-22),(771,-16,778,-4,781,4),
       (769,-1,763,-1,757,0),(747,6,734,28,728,35),
       (711,39,695,42,686,47),'Z']])
    right=_frame_path(frame,keys,[
      [761,49,(768,51,774,65,780,70),(783,73,785,75,786,77),
       (814,84,840,82,859,79),(852,59,825,36,789,24),
       (777,34,766,44,761,49),'Z'],
      [758,29,(765,29,772,44,780,54),(791,65,800,71,801,75),
       (823,79,843,78,859,76),(853,53,825,24,789,-7),
       (775,7,764,22,758,29),'Z'],
      [765,15,(774,14,782,32,795,43),(806,53,815,58,816,64),
       (834,70,849,71,860,69),(854,45,829,14,796,-16),
       (782,-3,771,8,765,15),'Z'],
      [757,0,(772,9,788,24,804,35),(820,49,826,54,827,56),
       (840,61,851,61,860,59),(853,33,827,6,790,-31),
       (776,-18,763,-5,757,0),'Z']])
    if 8136<=frame<=8138:
        aperture_left,aperture_right=_source_aperture_curves(frame)
        apex=aperture_left[:2]
        actual_ridge=_reveal_lower_path(frame)
        left[:2]=actual_ridge[:2]
        right[4]=(*right[4][:-2],*actual_ridge[-1][-2:])
        # The boundary from the front stem to the aperture's left turn is
        # shared with the lower roof; no overlapping blue/black paint patch.
        left=[*left[:4],(*left[4][:-2],*apex),aperture_left[2],
              (left[0],left[1]),'Z']
        right=[*aperture_right,*right[4:6],
               (*right[6][:-2],*apex),'Z']
    return left,right


def _late_opening_side_planes(p,frame):
    if frame<8135:return
    for q in _late_opening_side_paths(frame):p.path(q,'090a18',None)


def _reveal_caps(p,frame):
    if 8128<=frame<=8130:
        amount=(frame-8128)/2.
        caps=[(700,54-2*amount,14.,8.),(740,57-2*amount,15.,7.)]
    elif frame==8131:
        # Source tips flatten at this actual frame; retaining two round caps
        # through the interval created the extra large gray lobe at8143.
        caps=[(702,52,10.,3.),(740,55,11.,3.)]
    elif frame<8133:
        caps=[]
    else:
        values=_frame_path(frame,(8133,8135,8137,8138,8139,8143),[
            [748,69,(19,11)],[745,60,(22,12)],[745,58,(22,11)],
            [740,57,(22,12)],[741,56,(22,12)],[738,50,(23,12)]])
        caps=[(values[0],values[1],values[2][0]*.68,values[2][1]*.73)]
    for x,y,w,h in caps:
        q=[x-w*.5,y+h,(x-w*.43,y+h*.35,x-w*.2,y,x,y),
           (x+w*.32,y-1,x+w*.5,y+h*.4,x+w*.5,y+h*.78),
           (x+w*.2,y+h*.62,x-w*.1,y+h*.85,x-w*.5,y+h),'Z']
        p.path(q,p.grad((x,y,x,y+h),['6c6e7a','505465']),None)
    if frame>=8133:
        # A small triangular sliver is visible to the left of the one round
        # cap. It is not a second large rounded cap or a hidden counterpart.
        tip=_frame_path(frame,(8133,8137,8138,8139,8140,8141,8142,8143),[
          [735,75,(729,83),(744,84),'Z'],[715,71,(707,80),(722,80),'Z'],
          [713,73,(705,79),(720,79),'Z'],[700,69,(692,76),(706,77),'Z'],
          [689,65,(679,72),(696,73),'Z'],[686,61,(677,69),(692,70),'Z'],
          [685,64,(677,71),(692,72),'Z'],[684,64,(677,71),(691,73),'Z']])
        p.path(tip,'626572',None)


def _reveal_material(frame):
    # Local source band measurements and the unoccluded actualD8137 gain.
    # No D layer inversion, hidden stem or global shape offset is retained.
    width,strength,rgb=_frame_path(frame,(8128,8130,8133,8137,8139,8143),[
        [13.5,.91,(228,193,148)],[13.5,.91,(228,193,148)],
        [15.5,.80,(226,195,150)],[13.2,.85,(228,193,146)],
        [13.2,.85,(228,193,146)],[13.2,.85,(228,192,141)]])
    return width,strength,''.join(f'{round(v):02x}' for v in rgb)


def _reveal_boundary(q,roof,below,stem=0.):
    # Keep C's explicit closed contour construction. Only the visible near
    # edge is reduced to the source band's support. A small lateral allowance
    # at the first vertical stem avoids clipping its light against a flat
    # high-alpha wall. No new offset strip, extra stem or anatomical claim.
    base=_map_path(q,lambda x,y:(x,y+below))
    base[0]-=stem
    a,b,c,d,e,f=base[2]
    base[2]=(a-stem,b,c-stem*.5,d,e,f)
    return [*base,*roof,'Z']


def _reveal_tip_taper(p):
    """Source-observed width/pigment falloff on the early left fragment.

    Keep C's support helper byte-identical. The field already owns one copied
    native material. Its along-UV tapers the transverse profile and alpha;
    an additional unsigned guard bounds the narrower tip too. This creates
    no second lit strip, cap, image or cover polygon.
    """
    obj=next(o for o in p.collection.all_objects
             if o.get('canvas_order')==p._draw_count and
             o.get('source')=='authored_surface_scalar_distance_field_no_images')
    mat=obj.data.materials[0];nodes=mat.node_tree.nodes;links=mat.node_tree.links
    profile=next(n for n in nodes if n.bl_idname=='ShaderNodeValToRGB' and
        n.inputs[0].is_linked and n.inputs[0].links[0].from_node.bl_idname=='ShaderNodeVectorMath')
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap' and n.uv_map=='CanvasUV')
    sep=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],sep.inputs[0])
    def along(stops):
        ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='LINEAR'
        for i,(position,value) in enumerate(stops):
            e=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(position)
            e.position=position;e.color=(1,1,1,value)
        links.new(sep.outputs['X'],ramp.inputs[0]);return ramp.outputs['Alpha']
    width=along(((0,1.),(.55,1.),(.68,.80),(.78,.38),(.88,.18),(1.,.12)))
    gain=along(((0,1.),(.60,1.),(.72,.95),(.82,.75),(.88,.32),(.96,.035),(1.,0.)))
    peak=.35/1.35
    across=_math_node(nodes,links,'ADD',peak,_math_node(nodes,links,'DIVIDE',
        _math_node(nodes,links,'SUBTRACT',sep.outputs['Y'],peak),width))
    links.new(across,profile.inputs[0])
    unsigned=nodes.new('ShaderNodeUVMap');unsigned.uv_map='FieldUnsignedDistance'
    us=nodes.new('ShaderNodeSeparateXYZ');links.new(unsigned.outputs['UV'],us.inputs[0])
    distance=_math_node(nodes,links,'DIVIDE',us.outputs['X'],width)
    gate=nodes.new('ShaderNodeMapRange');gate.clamp=True;gate.interpolation_type='SMOOTHERSTEP'
    gate.inputs['From Min'].default_value=.85;gate.inputs['From Max'].default_value=1.
    gate.inputs['To Min'].default_value=1.;gate.inputs['To Max'].default_value=0.
    links.new(distance,gate.inputs['Value'])
    surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    previous=surface.inputs[0].links[0].from_socket
    alpha=_math_node(nodes,links,'MULTIPLY',previous,
        _math_node(nodes,links,'MULTIPLY',gain,gate.outputs['Result']))
    links.new(alpha,surface.inputs[0])
    obj['reveal_tip']='observed_8123_8127_along_width_alpha_falloff_with_unsigned_support'


def _late_reveal_profile(p,frame,strength):
    """Observed one-sided plateau/falloff on the existing guarded field.

    The shared C helper is unchanged. Its symmetric coordinate/support is
    used here so the source's lower reflected tail is not pruned at+.35width.
    This one material has a flatter lit edge and an along-path exposure falloff;
    it adds neither a glowing tube geometry nor another broad blur layer.
    """
    obj=next(o for o in p.collection.all_objects
             if o.get('canvas_order')==p._draw_count and
             o.get('source')=='authored_surface_scalar_distance_field_no_images')
    mat=obj.data.materials[0];nodes=mat.node_tree.nodes;links=mat.node_tree.links
    profile=next(n for n in nodes if n.bl_idname=='ShaderNodeValToRGB' and
        n.inputs[0].is_linked and n.inputs[0].links[0].from_node.bl_idname=='ShaderNodeVectorMath')
    ramp=profile.color_ramp
    rgb=tuple(ramp.elements[0].color[:3])
    while len(ramp.elements)>2:ramp.elements.remove(ramp.elements[-1])
    if frame<=8132:
        stops=((0,0),(.20,0),(.29,.08),(.37,.30),(.44,.85),
               (.50,1.),(.59,.95),(.67,.55),(.725,.16),(.80,0),(1,0))
    else:
        # Source8137/x778 has a near-flat bright part above the nominal
        # contour, followed by a softer lower tail. It is not a uniformly
        # narrower band: source/G half-chroma widths there are11/10.5px.
        stops=((0,0),(.18,0),(.25,.08),(.335,.24),(.41,.59),
               (.485,.90),(.56,1.),(.635,.95),(.71,.90),(.785,.50),(.86,.06),(1,0))
    for i,(position,alpha) in enumerate(stops):
        e=ramp.elements[i] if i<2 else ramp.elements.new(position)
        e.position=position;e.color=(*rgb,alpha*strength)
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap' and n.uv_map=='CanvasUV')
    separate=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],separate.inputs[0])
    if frame<=8132:
        # Actual8130 chroma peaks lie about2px below the left scallop path
        # and about2px above its right scallop. Keep the measured geometry;
        # vary the light position locally instead of shifting the whole form.
        offset=nodes.new('ShaderNodeValToRGB');offset.color_ramp.interpolation='LINEAR'
        for i,(position,value) in enumerate(((0,.58),(.12,.68),(.30,.68),
                                             (.40,.50),(.50,.35),(.56,.30),(1,.50))):
            e=offset.color_ramp.elements[i] if i<2 else offset.color_ramp.elements.new(position)
            e.position=position;e.color=(1,1,1,value)
        links.new(separate.outputs['X'],offset.inputs[0])
        shifted=_math_node(nodes,links,'ADD',separate.outputs['Y'],
            _math_node(nodes,links,'MULTIPLY',.5,
                _math_node(nodes,links,'SUBTRACT',offset.outputs['Alpha'],.5)))
        links.new(shifted,profile.inputs[0])
    along=nodes.new('ShaderNodeValToRGB');along.color_ramp.interpolation='LINEAR'
    stops=((0,.72),(.10,.96),(.25,1.),(.45,.94),(.60,.84),(.78,.80),(1,.66))
    for i,(position,gain) in enumerate(stops):
        e=along.color_ramp.elements[i] if i<2 else along.color_ramp.elements.new(position)
        e.position=position;e.color=(1,1,1,gain)
    links.new(separate.outputs['X'],along.inputs[0])
    surface=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    previous=surface.inputs[0].links[0].from_socket
    links.new(_math_node(nodes,links,'MULTIPLY',previous,along.outputs['Alpha']),surface.inputs[0])
    # Source8137: the fixed thin L is separate from this broad reflection.
    # Fit only the onset distribution; width, lower tail and later return
    # retain K. The first normal peak moves toward the observed light side.
    phase=_frame_path(frame,(8135,8136,8137,8138,8139),[[0.],[.5],[1.],[.5],[0.]])[0]
    if phase>0:
        local=nodes.new('ShaderNodeMapRange');local.clamp=True;local.interpolation_type='LINEAR'
        local.inputs['From Min'].default_value=.025
        local.inputs['From Max'].default_value=.18310415115784
        local.inputs['To Min'].default_value=1.;local.inputs['To Max'].default_value=0.
        links.new(separate.outputs['X'],local.inputs['Value'])
        window=_math_node(nodes,links,'MULTIPLY',local.outputs['Result'],phase)
        offset=_math_node(nodes,links,'MULTIPLY',window,4.046724971484701/(2*13.2))
        shifted=_math_node(nodes,links,'SUBTRACT',separate.outputs['Y'],offset)
        links.new(shifted,profile.inputs[0])
        previous=surface.inputs[0].links[0].from_socket
        gain=_math_node(nodes,links,'SUBTRACT',1.,_math_node(nodes,links,'MULTIPLY',window,1.-.498257126900024))
        links.new(_math_node(nodes,links,'MULTIPLY',previous,gain),surface.inputs[0])
        obj['reveal_onset']='source8137_bounded_normal_distribution_and_gain_width_return_preserved'
    obj['late_reveal_profile']='source_flat_lit_edge_with_longer_lower_reflected_tail_C_unsigned_guard_retained'


def _right_opening_backdrop(p,frame):
    # Source8137/8139 show the same blue horizontal band atscreeny60..70;
    # the moving chest/arm/reveal expose different portions of that surface.
    # It is drawn behind all three occluders, not on top of an incorrect arm.
    # Restore the actual blue room surface in the early crop. Its right
    # boundary follows the wall-panel edge and its lower continuation lies
    # behind the arm; an arbitraryx830 rectangle is not exposed. The early
    # source does not show the late horizontal band, so that separate room
    # detail is limited to the phase where the source reveals it.
    if frame<8133:
        p.path([690,-30,(858,-30),(854,86),(785,97),(690,118),'Z'],
            p.grad((0,-30,0,88),[(0,'1d203b'),(.70,'1d1b31'),(1,'1b172a')]),None)
        return
    p.box(690,-30,190,118,p.grad((0,-30,0,88),
        [(0,'1d203b'),(.70,'1c1e37'),(1,'212a3e')]),None)
    p.box(690,58.3,190,17.7,p.grad((0,58.3,0,76),
        [(0,'24253f'),(.10,'13192f'),(.24,'38364f'),(.36,'373a4e'),
         (.50,'2a2f43'),(.80,'24283a'),(1,'151824')]),None)



def _early_surface_base(frame):
    # Actual early slanted dark surface: its visible lower edge is independent
    # of the front cloth's hidden return. No inferred anatomical identity.
    first=[653,95,(690,94,735,89,768,79),
      (762,92,752,97,747,104),(745,113,745,123,743,130),
      (729,134,715,140,704,145),
      (679,145,651,143,644,134),(639,129,642,119,647,111),
      (650,105,651,99,653,95),'Z']
    mid=[652,80,(682,82,733,69,765,66),
      (775,82,754,96,739,105),(731,111,728,121,728,128),
      (728,137,720,146,714,151),
      (709,141,725,125,711,122),(695,119,659,128,646,118),
      (646,106,648,92,652,80),'Z']
    last=[653,65,(684,67,728,54,758,50),
      (774,69,746,85,731,95),(723,101,720,111,720,108),
      (720,117,712,126,706,131),
      (701,121,717,105,703,102),(687,100,659,111,647,101),
      (647,88,650,75,653,65),'Z']
    return _frame_path(frame,(8118,8122,8126,8127),[first,first,mid,last])


def _early_slanted_surface(p,frame):
    # Measured first-key gray-to-black lower edge: x660/675/690/705 near
    # y133/134.5/136/137. A filled side plane supplies that real edge while
    # the unrelated CHEST closing curve stays hidden/offscreen.
    p.path(_early_surface_base(frame),'080914',None)
    first=[655,116,(683,116,722,106,745,103),
      (745,112,744,122,743,129),(729,134,716,136,702,137),
      (679,135,662,134,653,130),(650,127,650,123,655,116),'Z']
    mid=[675,89,(704,86,738,80,758,84),
      (751,97,736,105,726,111),(718,113,716,113,710,113),
      (704,114,687,118,676,117),(671,111,671,100,675,89),'Z']
    last=[670,77,(696,75,728,68,752,67),
      (750,80,730,94,718,101),(710,103,708,103,702,103),
      (703,101,685,103,674,102),(669,97,668,87,670,77),'Z']
    q=_frame_path(frame,(8118,8122,8126,8127),[first,first,mid,last])
    gy=_frame_path(frame,(8118,8122,8126,8127),[[110,137],[110,137],[87,117],[73,103]])
    p.path(q,p.grad((664,gy[0],737,gy[1]),['293041','2c2d3b','30303e']),None)
    if frame<8124:return
    # The two source-visible gray facets appear as this surface turns.
    # They join the same surface; no free cap or luminous end is introduced.
    amount=min(1.,(frame-8123)/2.)
    facet=_frame_path(frame,(8124,8126,8127),[
      [679,94,(700,92),(713,96),(707,104),(685,108),'Z'],
      [678,89,(700,88),(711,94),(706,102),(684,106),'Z'],
      [672,78,(691,77),(704,83),(708,96),(682,98),'Z']])
    p.path(facet,'60636e'+f'{round(amount*255):02x}',None)
    facet=_frame_path(frame,(8124,8126,8127),[
      [716,96,(730,90),(744,88),(750,99),(731,105),(712,109),'Z'],
      [713,93,(729,87),(742,85),(749,96),(730,101),(710,105),'Z'],
      [708,80,(720,76),(733,72),(740,81),(740,95),(710,98),'Z']])
    p.path(facet,'505969'+f'{round(amount*235):02x}',None)
    if frame==8127:
        p.path([692,77,(696,87,697,91,708,95),(703,88,711,82,716,75),
                (709,76),(702,82),(696,77),'Z'],'252a3a',None)


def _right_reveal_surface(p,frame):
    # Preserve the C drawing order. ActualD8130 disproved inverting the
    # whole reveal behind the current chest upper-inset contour.
    if frame<8128:
        _early_slanted_surface(p,frame)
        q=_frame_path(frame,(8118,8122,8124,8125,8126,8127),[
          [762,83,(762,92,762,96,774,98),(795,97,815,104,840,116)],
          [760,81,(760,91,760,94,773,97),(795,97,815,105,840,115)],
          [746,75,(745,86,748,91,760,92),(776,87,806,89,840,103)],
          [741.5,71,(741,82,743.5,87.5,756,88.5),(771,83.5,804,83,840,96)],
          [742,72,(741.5,83,744,88,756.5,89),(771.5,84,804,83,840,96)],
          [735,64,(735,76,740,80,753,81),(767,69,803,68,840,82)]])
        base=_map_path(q,lambda x,y:(x,y+7))
        base.extend([(824,q[1]-2,789,q[1]-5,q[0]+5,q[1]-8),
                     (q[0]-3,q[1]-5,q[0]-3,q[1],q[0],q[1]+7),'Z'])
        p.path(base,'0a0b19',None)
        if frame<8123:
            _surface_reflection(p,base,q,17.5,'e4c08e',.92)
        else:
            # Keep the actualD gain: no light on the hidden continuation
            # above the upper arm. Source8125/26 explicitly holds this piece.
            visible=_frame_path(frame,(8123,8124,8125,8126,8127),[
              [753,78,(752,89,756,95,765,96),(771,96,775,95,779,96)],
              [746,75,(745,86,748,91,760,92),(765,91,770,88,775,90)],
              [741.5,71,(741,82,744,88,756,89),(762,89,768,86,773,89)],
              [742,72,(741.5,83,744,89,756.5,89),(762.5,89,768,86,773,89)],
              [735,64,(735,76,740,80,753,81),(760,80,765,79,769,82)]])
            x,y=visible[:2];ex,ey=visible[-1][-2:]
            light_base=_reveal_boundary(visible,[(ex-4,ey-10,x+11,y-8,x,y)],4.5,4.5)
            _surface_reflection(p,light_base,visible,12.8,'dbc099',.80)
        if frame>=8123:
            # Source8126 holds a near-vertical lit side until the low
            # corner, then turns along the slanted surface. The former
            # small closed cap made a luminous C above the real onset.
            left=_frame_path(frame,(8123,8124,8125,8126,8127),[
              [650,105,(649,110,649,114,650,117),
               (650,119,655,120,661,120),(671,120,679,117,687,115)],
              [649,104,(648,109,648,115,649,118),
               (649,120,655,121,661,121),(672,121,681,117,689,115)],
              [649,103,(648,109,648,115,649,118),
               (649,120,655,121,661,121),(672,121,681,117,689,115)],
              [649,103,(648,109,648,115,649,118),
               (649,120,655,121,661,121),(672,121,681,117,689,115)],
              [650,84,(649,90,649,96,650,99),
               (650,102,656,103,662,103),(674,103,683,100,693,98)]])
            # One connected dark/gray surface supports the light. Do not
            # paint another rounded opaque cap beneath the scalar field.
            carrier=_early_surface_base(frame)
            strength=_frame_path(frame,(8123,8124,8125,8126,8127),
                [[.60,0],[.94,0],[1.,0],[1.,0],[.94,0]])[0]
            _surface_reflection(p,carrier,left,11.6,'ffdaa3',strength)
            _reveal_tip_taper(p)
        return
    q=_reveal_lower_path(frame)
    width,strength,color=_reveal_material(frame)
    roof=_reveal_roof(frame,q)
    base=_reveal_boundary(q,roof,1.3,width*.35+.7)
    p.path(base,'090a18',None)
    _late_opening_side_planes(p,frame)
    _reveal_caps(p,frame)
    light_base=_reveal_boundary(q,roof,width*.87+.5,width*.55+.7)
    # Restore G's source-supported start exposure. H disabled this taper,
    # turning the thin observed L into a broad flat-ended luminous column.
    _surface_reflection(p,light_base,q,width,color,strength,False,True)
    _late_reveal_profile(p,frame,strength)
    if 8135<=frame<=8138:
        # Preserve the distinct upper-edge phase and carrier from C.
        upper=_frame_path(frame,(8135,8136,8137,8138),[
          [656,-5,(654,12,661,22,680,24),(703,24,722,24,735,31)],
          [655,-13,(654,4,661,11,681,12),(705,12,725,12,738,18)],
          [655,-26,(654,-9,661,-3,681,-2),(705,-2,726,-2,740,4)],
          [655,-38,(654,-22,661,-17,681,-16),(705,-16,726,-16,740,-10)]])
        _surface_reflection(p,_chest_path(frame,CHEST),upper,19.,'e4c08e',.9)



def _reveal_corner_marks(p,frame):
    # Thin observed L marks remain separate from the broader surface light.
    # In particular the final mark is atx660; it is not the warm lobe atx686.
    marks=[]
    if frame in (8118,8119,8122):
        marks.append([652,101,(652,116),(674,116)])
    if frame<=8127:
        marks.append(_frame_path(frame,(8118,8122,8124,8125,8126,8127),[
            [762,83,(762,95),(774,98)],[760,81,(760,94),(773,97)],
            [746,75,(746,89),(764,90)],[741,71,(741,87),(760,88)],
            [742,72,(742,88),(760.5,88.5)],[735,64,(735,79),(752,80)]]))
    if 8125<=frame<=8126:
        marks.append(_frame_path(frame,(8125,8126),[
            [702,81,(702,98),(720,98)],[697,78,(697,94),(716,94)]]))
    if 8128<=frame<=8133:
        marks.append(_frame_path(frame,(8128,8130,8131,8132,8133),[
            [737,72,(737,85),(755,85)],[737,73,(738,83),(756,83)],
            [743,63,(743,88),(769,88)],[745,67,(745,89),(773,89)],
            [743,65,(743,84),(770,91)]]))
    if 8135<=frame<=8137:
        # Thin source-visible stem beside the warm return. This was omitted
        # in G even though the source exposes it during these real poses.
        marks.append(_frame_path(frame,(8135,8136,8137),[
            [732,62,(732,82),(747,89)],
            [734,43,(734,64),(743,66)],
            [723.5,48,(723.5,65),(734,66)]]))
    if frame>=8138:
        marks.append(_frame_path(frame,(8138,8139,8140,8141,8142,8143),[
            [703,59,(703,78),(727,78)],[699,58,(699,78),(717,78)],
            [689,51,(689,72),(712,72)],[689,46,(689,71),(709,71)],
            [687,47,(687,73),(709,73)],[660,62,(660,79),(678,79)]]))
    for q in marks:
        if 8136<=frame<=8137:
            # The source narrow mark is pale/desaturated, independently of
            # the broad warm field. Exact8137 peak isx723.5, RGB154/143/141
            # at y50; the old gold core atx726 was219/190/144. Do not shrink
            # the main band's support to fix a distinct misplaced marker.
            if frame==8136:
                tone=p.grad((0,43,0,66),[(0,'847a6d'),(.35,'958773'),
                    (.70,'a29070'),(1,'a99777')])
            else:
                tone=p.grad((0,48,0,66),[(0,'979092'),(.15,'9a8f8d'),
                    (.42,'9d8b84'),(.70,'9b8c7e'),(1,'978e79')])
            _soft_ribbon(p,q,1.4,'9b8b86',.20,False)
            p.line(q,tone,1.1)
            continue
        _soft_ribbon(p,q,2.2,'efcea0',.80,False)
        p.line(q,'dfc292d9',1.1)


def _split_wrist_reflections(p,frame):
    # Exact8127--32 source separates the small knuckle facet from the warm
    # upper forearm. R05 joined them with a returning curve; its broad ribbon
    # folded over itself at8130 and produced a bright mottled triangle.
    # These source-coordinate anchors are converted back into the existing
    # complete-arm projection, so the measured x deformation is not doubled.
    frames=(8127,8128,8129,8130,8131,8132)
    q=_frame_path(frame,frames,[
      [167,97,(173,88,178,85,190,83),(218,75,251,59,280,47),
       (295,40,304,32,310,28),(337,21,366,14,390,13),
       (404,23,418,39,430,41),(442,41,450,27,460,26),
       (483,23,508,20,524,13)],
      [163,82,(168,72,175,64,190,59),(218,49,250,33,280,20),
       (295,11,304,5,310,1),(337,-8,366,-18,390,-18),
       (404,-8,418,10,430,12),(442,13,450,-2,460,-3),
       (483,-6,508,-11,524,-17)],
      [162,79,(167,69,175,61,190,56),(218,46,250,30,280,16),
       (295,8,304,1,310,-3),(337,-12,366,-22,390,-22),
       (404,-12,418,7,430,9),(442,10,450,-5,460,-6),
       (483,-9,508,-14,524,-20)],
      [163,74,(167,65,175,57,190,52),(218,42,250,26,280,12),
       (295,3,304,-3,310,-7),(337,-16,366,-26,390,-26),
       (404,-16,418,3,430,6),(442,7,450,-9,460,-10),
       (483,-13,508,-18,524,-24)],
      [159,65,(164,57,175,50,190,45),(218,35,250,19,280,5),
       (295,-4,304,-10,310,-14),(337,-23,366,-31,390,-31),
       (404,-21,418,-2,430,1),(442,2,450,-14,460,-15),
       (483,-18,508,-23,524,-29)],
      [154,55,(160,47,175,40,190,35),(218,25,250,9,280,-5),
       (295,-14,304,-20,310,-24),(337,-33,366,-41,390,-41),
       (404,-31,418,-12,430,-9),(442,-8,450,-24,460,-25),
       (483,-28,508,-33,524,-39)]])
    inverse_scale=1./_left_arm_scale(frame)
    local=lambda path:_map_path(path,lambda x,y:(430+(x-430)*inverse_scale,y))
    _surface_reflection(p,_left_arm_path(frame),local(q),12.,'e4c08e',.92,False)
    centers=((157.1,104.8),(134.4,115.6),(132.3,115.1),
             (144.4,119.4),(140.4,120.),(136.1,121.5))
    k=_frame_path(frame,frames,[[x,y] for x,y in centers]);x,y=k
    facet=[x-3.8,y+2.5,(x-1.5,y-2.5,x+2.,y-3.,x+5.,y+.3)]
    _surface_reflection(p,_hand_detail_path(frame,HAND_L),local(facet),5.8,
                        'd6b884',.64,False,False)


# N: source-visible left hand/forearm, authored directly in projection.
# The four-frame8120--23 bulge remains the prior exact branch. From8124 the
# small finger faces are occluded by the forearm: they are not one gray oval.
# These are projected surfaces, not a claim about hidden anatomy or source rig.
N_LEFT_FRAMES=(8124,8126,8130,8137,8143)
N_ARM_KEYS=[
 [204,83,(239,80,284,52,322,44),(350,36,381,26,400,26),
  (414,31,423,44,431,55),(434,73,431,96,425,111),
  (398,125,361,145,333,151),(300,155,266,155,237,152),
  (225,153,213,152,204,151),(186,151,172,145,164,140),
  (159,133,154,126,158,117),(166,98,188,85,204,83),'Z'],
 [198,78,(232,82,280,57,314,31),(337,31,371,23,394,23),
  (407,28,420,46,430,51),(433,68,431,90,426,104),
  (397,116,362,132,332,137),(299,142,265,145,233,143),
  (227,143,222,143,215,142),(198,141,178,138,165,133),
  (167,122,164,111,172,99),(181,88,187,82,198,78),'Z'],
 [166,46,(208,28,269,9,313,-10),(355,-28,389,-38,414,-41),
  (425,-28,433,-8,434,8),(436,23,434,39,430,51),
  (400,64,364,80,332,90),(292,96,255,100,231,101),
  (229,115,225,127,221,137),(201,139,181,139,169,137),
  (163,124,154,109,151,96),(149,74,150,54,166,46),'Z'],
 [152,0,(190,-16,252,-40,305,-66),(339,-78,373,-88,397,-91),
  (408,-78,414,-65,416,-50),(420,-35,422,-23,420,-16),
  (391,-4,355,16,331,28),(289,36,251,43,216,47),
  (218,79,204.3,108,199.5,129.5),(183,130,163,129.5,146,129),
  (145,108,133,81,129,60),(134.5,40,134,20,152,0),'Z'],
 [128,-10,(165,-34,230,-58,299,-77),(326,-88,358,-100,384,-103),
  (397,-91,405,-77,408,-65),(414,-50,416,-38,414,-29),
  (382,-17,347,-7,312,2),(281,10,249,17,226,22),
  (224,56,223,88,219,112),(197,115,165,114,143,112),
  (135,91,126,67,123,50),(118,30,120,10,128,-10),'Z']]


def _n_key(frame,paths):
    # Actual finger occlusion changes8124->26 despite the seat's8125/26 hold.
    if frame<=8126:return _frame_path(frame,(8124,8126),paths[:2])
    return _keyed_path(frame,N_LEFT_FRAMES[1:],paths[1:])


def _left_arm_path_n(frame):
    return _n_key(frame,N_ARM_KEYS)


def _n_smooth_closed(points,tension=.13):
    out=list(points[0]);n=len(points)
    for i,a in enumerate(points):
        prev=points[(i-1)%n];b=points[(i+1)%n];after=points[(i+2)%n]
        out.append((a[0]+(b[0]-prev[0])*tension,a[1]+(b[1]-prev[1])*tension,
                    b[0]-(after[0]-a[0])*tension,b[1]-(after[1]-a[1])*tension,*b))
    return out+['Z']


N_HAND_CARRIER=[
 [(178,57),(160,65),(148,81),(139,100),(134,120),(140,139),
  (150,153),(177,174),(205,169),(219,151),(211,109),(203,78)],
 [(178.5,58),(157,75),(144,90),(138,106),(135,120),(140,138),
  (151,157),(177,176),(204,163),(217,151),(211,108),(198,78)],
 [(147,101),(134,104),(126,114),(122,127),(126,143),(136,158),
  (149,173),(169,180),(205,163),(224,146),(218,126),(185,122)],
 [(127,106),(115,110),(104,120),(99,130),(96.8,145),(102,160),
  (108,177),(145,187),(179,172),(211,151),(216,134),(156,126)],
 [(123,99),(111,103),(100,113),(95,123),(93,138),(99,153),
  (105,170),(142,179),(179,164),(217,143),(222,123),(151,119)]]

# Four visible finger faces plus the returning palm. Equal authored anchors
# preserve correspondence; the forearm itself hides their unobserved portions.
N_HAND_FACES=[
 [ # broad lowest face, narrow by8126, long side face by8137
  [(142,113),(137,109),(137,116),(143,127),(150,137),(153,132),(151,123),(147,117)],
  [(149,112),(145,114),(144.5,118),(147,122),(154,132),(158,132),(161,122),(159,116)],
  [(132,128),(127,128),(130,140),(138,152),(149,164),(152,162),(147,146),(141,135)],
  [(113,135),(107,138),(109,146),(117,156),(127,172),(130,173),(133,157),(124,143)],
  [(107,128),(99,130),(103,142),(115,152),(128,168),(131,167),(128,150),(121,139)]],
 [
  [(152,94),(144,92),(142,99),(146,108),(155,119),(160,115),(159,106),(157,99)],
  [(155,93),(151,95),(150.5,99),(154,106),(158.5,112),(161,112),(165,100),(165.5,94)],
  [(143,117),(136,117),(133,123),(139,132),(148,142),(154,147),(153,135),(149,124)],
  [(117,125),(112,127),(112,130),(117,134),(122,140),(133,151),(134,143),(129,132)],
  [(115,120),(110,120),(108,124),(113,130),(120,136),(130,144),(132,137),(127,124)]],
 [
  [(170,78),(159,77),(154,84),(154,92),(161,102),(169,97),(176,90),(179,84)],
  [(167,80),(164,82),(163.5,88),(162,92),(168,94),(175,90),(178,85),(174,82)],
  [(150,109),(144,109),(140,114),(141,123),(148,130),(154,135),(159,124),(156,114)],
  [(130,116),(125,116),(122,120),(126,126),(132,136),(135,135),(137,124),(134,118)],
  [(128,110),(120,109),(118,114),(121,121),(127,128),(135,131),(140,121),(134,110)]],
 [
  [(179,64),(171,63),(171,71),(179,78),(191,84),(208,83),(201,76),(190,69)],
  [(179,67),(176,70),(176,76),(180,81),(191,84),(208,77),(198,72),(187,68)],
  [(152,105),(149,104),(147,110),(153,115),(160,116),(166,111),(162,107),(158,105)],
  [(134,113),(131,114),(130,116),(132,118),(136,119),(139,116),(139,113),(136,112)],
  [(132,105),(128,105),(126,108),(128,113),(135,115),(140,110),(140,106),(137,104)]],
 [
  [(167,139),(180,140),(196,143),(211,147),(212,157),(197,166),(180,169),(168,159)],
  [(169,147),(186,146),(201,147),(218,153),(212,157),(190,164),(178,169),(167,160)],
  [(166,137),(183,138),(204,140),(218,146),(210,156),(181,173),(164,173),(156,160)],
  [(142,132),(163,132),(184,135),(205,135),(211,142),(204,156),(166,172),(149,182)],
  [(140,121),(162,121),(185,125),(210,126),(216,134),(207,149),(165,166),(145,175)]]]


def _n_hand_paths(frame):
    carrier=_n_smooth_closed(_n_key(frame,N_HAND_CARRIER),.11)
    faces=[_n_smooth_closed(_n_key(frame,keys),.12) for keys in N_HAND_FACES]
    if frame>8130:
        carrier,faces[4]=_n6_late_hand_paths(frame)
    if 8124<frame<8143:faces[:4]=_n7_finger_paths(frame)
    return _n9_hand_domains(frame,carrier,faces)


def _n4_late_hand_paths(frame):
    """Measured8137 return; preserve all other authored key silhouettes.

    Source gray palm continues down/left below the chalk, with a distinct
    angled dark return below its right side. N3 cut this region into a narrow
    diagonal wedge. Only opaque contour geometry changes here; no new mask,
    light field, pigment, hidden-anatomy claim or foreground chalk adjustment.
    """
    carriers=[_n_smooth_closed(N_HAND_CARRIER[i],.11) for i in (2,3,4)]
    palms=[_n_smooth_closed(N_HAND_FACES[4][i],.12) for i in (2,3,4)]
    c=carriers[1]
    # Keep the observed outside finger-side contour through(108,177).
    c[8]=(116,183,135,194,151,193)
    c[9]=(169,192,183,184,193,177)
    c[10]=(204,172,215,169,223,164)
    c[11]=(220,163,214,159,211,151)
    c[12]=(215,145,216,138,212,134)
    c[13]=(177,128,150,111,127,106)
    q=palms[1]
    # Actual gray-to-dark contour; chalk in front remains the same producer.
    q[5]=(208,135,210,139,208.5,145)
    q[6]=(208,154,201,162,194,168)
    q[7]=(184,178,171,183,158,187)
    q[8]=(148,188,141,181,137,175)
    q[9]=(139,168,141,150,142,132)
    return (_keyed_path(frame,(8130,8137,8143),carriers),
            _keyed_path(frame,(8130,8137,8143),palms))



def _n5_late_hand_paths(frame):
    """Source8137 palm/return boundaries, without covering the old carrier.

    The dark return bends inward above the lower chalk shaft. N4 joined that
    return directly to the wrist and filled a source-gray region at210,160.
    The authored outside contour now exposes the existing cloth there.
    """
    if frame>=8143:return _n4_late_hand_paths(frame)
    states=[_n4_late_hand_paths(f) for f in (8130,8137,8143)]
    carriers=[list(pair[0]) for pair in states]
    palms=[]
    # Split the same one cubic in each key, retaining exact endpoint curves.
    # Only the observed8137 control shape is changed below.
    for pair in states:
        q=list(pair[1]);start=q[6][-2:];curve=q[7]
        points=[start,curve[:2],curve[2:4],curve[4:]]
        mids=[tuple((a+b)*.5 for a,b in zip(points[i],points[i+1])) for i in range(3)]
        inner=[tuple((a+b)*.5 for a,b in zip(mids[i],mids[i+1])) for i in range(2)]
        center=tuple((a+b)*.5 for a,b in zip(inner[0],inner[1]))
        q[7:8]=[(*mids[0],*inner[0],*center),(*inner[1],*mids[2],*points[3])]
        palms.append(q)
    c=carriers[1]
    c[11]=(213,164,201,164,203,158.5)
    c[12]=(208.5,155.5,216.5,144,212,134)
    q=palms[1]
    q[7]=(190,172,183,173,180,174.5)
    q[8]=(178,176,173,186,158,187)
    return (_keyed_path(frame,(8130,8137,8143),carriers),
            _keyed_path(frame,(8130,8137,8143),palms))


def _n5_palm_material(p,frame,face):
    """Soft measured tone on this existing opaque palm, never a cover mesh.

    The source palm is brighter in its upper/right visible portion and
    darkens toward the lower return. Two smoothly blended vertical ramps
    reproduce that bounded surface variation; all other fingers retain N4.
    Only8137 is measured here, so neighboring phases blend to the unchanged
    endpoint materials and still require actual motion QA.
    """
    phase=_keyed_path(frame,(8130,8137,8143),[[0.],[1.],[0.]])[0]
    if phase<=0:return
    from native_canvas import _linear
    obj=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
    mat=obj.data.materials[0].copy();obj.data.materials[0]=mat
    mat.name='N5 existing palm soft source-observed tone'
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    previous=emission.inputs['Color'].links[0].from_socket if emission.inputs['Color'].is_linked else None
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    xy=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],xy.inputs[0])
    dx,dy=face[0]-142.,face[1]-132.
    def unit(value,lo,hi):
        node=nodes.new('ShaderNodeMapRange');node.clamp=True;node.interpolation_type='LINEAR'
        node.inputs['From Min'].default_value=lo;node.inputs['From Max'].default_value=hi
        node.inputs['To Min'].default_value=0.;node.inputs['To Max'].default_value=1.
        links.new(value,node.inputs['Value']);return node.outputs['Result']
    x=unit(xy.outputs['X'],145.+dx,202.+dx)
    y=unit(xy.outputs['Y'],137.+dy,187.+dy)
    rows=(137.,147.,152.,157.,167.,177.,187.)
    left=((87,88,106),(85,90,107),(84,88,108),(82,84,105),
          (67,65,89),(64,62,85),(59,58,80))
    right=((100,105,121),(104,107,125),(107,110,128),(99,102,117),
           (75,78,98),(66,64,86),(61,61,82))
    def vertical(colors):
        ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE'
        for i,(row,rgb) in enumerate(zip(rows,colors)):
            t=(row-137.)/50.
            e=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(t)
            e.position=t;e.color=(*(_linear(v/255.) for v in rgb),1.)
        links.new(y,ramp.inputs[0]);return ramp.outputs['Color']
    blend=nodes.new('ShaderNodeMixRGB');blend.blend_type='MIX'
    links.new(x,blend.inputs[0]);links.new(vertical(left),blend.inputs[1]);links.new(vertical(right),blend.inputs[2])
    phase_mix=nodes.new('ShaderNodeMixRGB');phase_mix.blend_type='MIX';phase_mix.inputs[0].default_value=phase
    if previous:links.new(previous,phase_mix.inputs[1])
    else:phase_mix.inputs[1].default_value=emission.inputs['Color'].default_value
    links.new(blend.outputs['Color'],phase_mix.inputs[2]);links.new(phase_mix.outputs['Color'],emission.inputs['Color'])
    obj['palm_tone']='source8137_soft_gray_on_existing_surface_no_overlay_no_images'



def _n6_late_hand_paths(frame):
    """Both visible boundaries of source8137's dark palm-side surface.

    N5 exposed the gray gap at210,160 but turned the outer carrier too early,
    while leaving the inner gray palm too far right. Those two errors squeezed
    a source-wide dark band into a cusp. Correct each contour independently.
    """
    carrier,palm=_n5_late_hand_paths(frame)
    if frame>=8143:return carrier,palm
    phase=_keyed_path(frame,(8130,8137,8143),[[0.],[1.],[0.]])[0]
    def delta(path,index,values):
        path[index]=tuple(a+phase*b for a,b in zip(path[index],values))
    # Targets from two-control cubic fits to separate observed source edges.
    # Outer: x~213.5/y145..150,209.5/y158; gray inner: x~199.5/y158.
    delta(carrier,11,(3.,0.,7.5,-2.,5.5,1.5))
    delta(carrier,12,(3.96,-1.5,-.14,-1.,0.,0.))
    delta(palm,5,(0.,0.,0.,0.,-.5,0.))
    delta(palm,6,(2.41,-1.,-9.43,-2.,0.,0.))
    return carrier,palm


def _n6_dark_band_material(p,frame,face):
    """Observed gray-black side plane on the existing carrier material.

    Source values in this bounded right band are aroundR40 at145..150 and
    R20..30 at158..160, rather than the deep outline ink used by N5. The
    material field is confined to that side of the actual carrier, with no
    extra mesh, image, stroke widening or covering patch. The source's small
    dark mark beside the lower chalk cap is not treated as a silhouette cut.
    """
    phase=_keyed_path(frame,(8130,8137,8143),[[0.],[1.],[0.]])[0]
    if phase<=0:return
    from native_canvas import _linear
    obj=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
    mat=obj.data.materials[0].copy();obj.data.materials[0]=mat
    mat.name='N6 existing carrier source-visible dark side band'
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    previous=emission.inputs['Color'].links[0].from_socket if emission.inputs['Color'].is_linked else None
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    xy=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],xy.inputs[0])
    dx,dy=face[0]-142.,face[1]-132.
    def unit(value,lo,hi,mode='LINEAR'):
        node=nodes.new('ShaderNodeMapRange');node.clamp=True;node.interpolation_type=mode
        node.inputs['From Min'].default_value=lo;node.inputs['From Max'].default_value=hi
        node.inputs['To Min'].default_value=0.;node.inputs['To Max'].default_value=1.
        links.new(value,node.inputs['Value']);return node.outputs['Result']
    x=unit(xy.outputs['X'],198.+dx,214.+dx)
    y=unit(xy.outputs['Y'],132.+dy,176.+dy)
    support=unit(xy.outputs['X'],188.+dx,198.+dx,'SMOOTHERSTEP')
    gain=_math_node(nodes,links,'MULTIPLY',support,phase)
    rows=(132.,136.,142.,150.,152.,156.,160.,166.,170.,176.)
    left=((8,7,18),(25,28,41),(48,51,66),(45,48,63),(42,45,60),
          (39,42,57),(30,33,48),(20,23,40),(15,18,33),(8,7,18))
    right=((8,7,18),(25,28,41),(40,43,56),(37,40,51),(31,34,45),
           (21,26,39),(8,13,26),(22,25,40),(15,18,33),(8,7,18))
    def vertical(colors):
        ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE'
        for i,(row,rgb) in enumerate(zip(rows,colors)):
            t=(row-132.)/44.
            e=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(t)
            e.position=t;e.color=(*(_linear(v/255.) for v in rgb),1.)
        links.new(y,ramp.inputs[0]);return ramp.outputs['Color']
    across=nodes.new('ShaderNodeMixRGB');across.blend_type='MIX'
    links.new(x,across.inputs[0]);links.new(vertical(left),across.inputs[1]);links.new(vertical(right),across.inputs[2])
    blend=nodes.new('ShaderNodeMixRGB');blend.blend_type='MIX';links.new(gain,blend.inputs[0])
    if previous:links.new(previous,blend.inputs[1])
    else:blend.inputs[1].default_value=emission.inputs['Color'].default_value
    links.new(across.outputs['Color'],blend.inputs[2]);links.new(blend.outputs['Color'],emission.inputs['Color'])
    obj['palm_side_tone']='source8137_dark_filled_band_material_not_extra_stroke_no_images'



N7_FINGER_8126=[[149,
  111.8,
  (146.5, 111, 144, 112, 144.5, 114.5),
  (144.2, 117, 145.5, 119.5, 147, 122),
  (149, 124.5, 152, 128, 154.5, 131),
  (155.2, 132, 156, 133, 156.5, 133.4),
  (157.8, 131, 159, 128, 160, 124),
  (160.7, 121, 160, 118.5, 158, 116.5),
  (156.5, 114.7, 153.5, 112, 151.5, 112),
  (150.7, 111.8, 149.8, 111.8, 149, 111.8),
  'Z'],
 [154,
  92,
  (151, 92, 150, 93, 150, 94.5),
  (149.8, 97, 151, 100, 153, 103),
  (155, 106, 158, 110, 160, 112),
  (160.5, 112.5, 161, 111, 161.5, 110),
  (163, 107, 164, 104, 164.5, 101),
  (165.8, 99, 166, 97, 165, 95.5),
  (164, 94, 162, 93, 159, 92.5),
  (157, 92, 155.5, 91.5, 154, 92),
  'Z'],
 [168,
  79.8,
  (165, 78.8, 163, 80.3, 162.5, 82.8),
  (161.8, 84.5, 162.4, 87, 164, 89),
  (164.8, 90.5, 165.7, 92.5, 166.8, 94.3),
  (167.2, 95, 168, 94.5, 170, 93),
  (172, 91.5, 174, 89, 176, 86.5),
  (177.8, 85, 178, 83.3, 176.8, 82),
  (175.8, 81, 173, 80.3, 171.5, 80),
  (170.3, 79.8, 169.2, 79.5, 168, 79.8),
  'Z'],
 [181,
  66.8,
  (177.8, 66.4, 176, 68.7, 176, 72),
  (175.8, 74, 177, 77, 179, 79),
  (181, 81, 185, 82, 190, 83),
  (194, 83, 199, 81, 203, 79),
  (205, 78, 207, 77.7, 207.5, 77),
  (208, 76.5, 205, 74.7, 201, 73.4),
  (195, 71.7, 190, 69.5, 186, 68),
  (183.5, 67, 182, 66.8, 181, 66.8),
  'Z']]
N7_FINGER_8137=[[112.5,
  135,
  (109, 134.5, 107, 136.5, 107, 138.5),
  (106.7, 141, 107, 144, 108.5, 147),
  (110.5, 151, 114, 155, 117, 158),
  (121, 163, 124, 170, 126, 173),
  (128, 175, 130, 176.5, 132, 176.5),
  (132.8, 174, 131.5, 168, 132, 163),
  (132.5, 160, 132.7, 158, 132, 156.5),
  (130, 150, 120, 136, 112.5, 135),
  'Z'],
 [116,
  124.5,
  (113, 124.5, 111, 125.5, 111.5, 128),
  (111.5, 131, 119, 136, 123, 140),
  (126, 143, 130, 149, 132, 151),
  (133, 152, 134, 150, 135, 145),
  (137, 144, 140, 143, 141, 140),
  (142, 138, 142, 135, 139, 134),
  (137, 133, 135, 134, 134, 135),
  (128, 130, 121, 125, 116, 124.5),
  'Z'],
 [130,
  115.8,
  (127, 115.1, 124, 116.3, 122.5, 118.5),
  (121.5, 120, 123.2, 122.3, 125, 124.5),
  (127, 127, 130, 130.5, 132.5, 132.5),
  (133.3, 133.3, 134.2, 133, 135, 131.7),
  (136, 129.5, 137, 126.5, 137, 123.8),
  (137.2, 121.6, 136.2, 119.4, 134.7, 118),
  (133.4, 116.7, 132.1, 116.1, 131.2, 116),
  (130.8, 115.9, 130.5, 115.8, 130, 115.8),
  'Z'],
 [136.8,
  112.5,
  (136.7, 112.7, 136.5, 113.2, 136.4, 113.6),
  (136.2, 114.1, 135.5, 114.8, 135, 115.2),
  (134.7, 115.5, 134.2, 115.8, 133.8, 116),
  (133.4, 116.4, 133.1, 116.9, 132.8, 117.3),
  (133.1, 117.5, 133.7, 117.2, 134.1, 117),
  (134.7, 116.6, 135.8, 115.7, 136.3, 115),
  (136.7, 114.5, 137, 113.8, 137, 113.3),
  (137, 112.9, 136.9, 112.6, 136.8, 112.5),
  'Z']]


def _n7_finger_paths(frame):
    """Only four visible finger surfaces, independent of preserved palm/band."""
    result=[]
    for i in range(4):
        keys=[_n_smooth_closed(points,.12) for points in N_HAND_FACES[i]]
        keys[1]=N7_FINGER_8126[i];keys[3]=N7_FINGER_8137[i]
        result.append(_n_key(frame,keys))
    return result


def _n7_finger_fill(p,frame,index,tone):
    # Measured curved gray transitions, on each real opaque face. Base key
    # materials8124/8130/8143 remain constant; only observed8126/8137 vary.
    old=[('99909b','89818a','797482','555263','555163'),
         ('a79b9d','88808e','817986','545766','525465'),
         ('ada29e','807984','8c8188','524b62','514b61'),
         ('aea5a2','807780','96898d','665e65','635b64')][index]
    early=[((113,110,122),(137,131,140),(109,104,120)),
           ((104,100,113),(122,115,124),(106,102,118)),
           ((108,102,116),(116,108,120),(115,108,123)),
           ((99,93,107),(116,108,117),(124,113,125))][index]
    late=[((89,84,100),(79,79,95),(66,66,84)),
          ((83,74,90),(83,86,101),(97,100,113)),
          ((94,83,99),(82,73,96),(73,71,90)),
          ((60,54,69),(126,118,126),(105,97,109))][index]
    a=[(150,112,156,133),(154,92,160,112),(166,80,169,95),(181,67,199,81)][index]
    b=[(113,135,130,176),(117,125,133,151),(129,116,135,133),(137,112,134,117)][index]
    mid=tuple((x+y)*.5 for x,y in zip(a,b));end=tuple(v-(0 if i%2==0 else 8) for i,v in enumerate(b))
    xy=_n_key(frame,[a,a,mid,b,end])
    colors=[]
    for stop in range(3):
        values=[]
        for key,value in enumerate(old):
            rgb=[int(value[j:j+2],16) for j in (0,2,4)]
            values.append(early[stop] if key==1 else late[stop] if key==3 else rgb)
        rgb=_n_key(frame,values)
        colors.append(''.join(f'{max(0,min(255,round(c))):02x}' for c in rgb))
    return p.grad(tuple(xy),[(0,colors[0]),(.5,colors[1]),(1,colors[2])])


def _n7_early_reflections(p,frame,faces):
    # Three separate observed ridges. Source8126 face0 is a compact spot,
    # face1 slopes up/right, and face2 continues up/right toward the thumb.
    old=[[158,88,(156,85,160,79,168,83)],
         [146,100,(142,96,144,93,150,95)],
         [142,119,(138,115,141,112,146,116)]]
    new=[[166,92,(168,89,173,86,177,83)],
         [156,102,(157.5,100,161,97,164,95)],
         [151,118,(151.5,117.5,152.2,116.5,153,116)]]
    for i,face_index in enumerate((2,1,0)):
        q=_frame_path(frame,(8124,8126),[old[i],new[i]])
        width,gain=_frame_path(frame,(8124,8126),[
            [(7.,6.5,6.)[i],.62],[(7.,6.5,4.8)[i],(.55,.70,.45)[i]]])
        rgb=_frame_path(frame,(8124,8126),[[214,184,132],
                     [214,184,138] if i==1 else [212,195,143] if i==2 else [214,184,132]])
        color=''.join(f'{round(v):02x}' for v in rgb)
        _surface_reflection(p,faces[face_index],q,width,color,gain,False,False)


def _n7_late_reflections(p,frame,faces,old_ridge):
    phase=_keyed_path(frame,(8126,8130,8137,8143),[[0.],[0.],[1.],[0.]])[0]
    target=[115,138,(117,133,120,131,123,129),(126,124,130,121,132,117)]
    anchor=[113,136,(118,131,121,131,124,128),(127,122,132,119,136,115)]
    q=[]
    for current,new,old in zip(old_ridge,target,anchor):
        if isinstance(current,tuple):q.append(tuple(a+phase*(b-c) for a,b,c in zip(current,new,old)))
        else:q.append(current+phase*(new-old))
    for i,face in enumerate(faces[:4]):
        # Source8137 uppermost visible piece is a neutral gray sliver, not
        # N6's isolated gold oval. Its actual face is changed above, not masked.
        width=5.6+phase*((4.2,6.6,5.0,5.6)[i]-5.6)
        gain=.66+phase*((.30,.70,.55,0.)[i]-.66)
        if gain<=.0001:continue
        _surface_reflection(p,face,q,width,'d6b884',gain,False,False)


def _n7_thumb_ridge(frame):
    # Preserve8124's original cubic exactly by deCasteljau subdivision.
    if frame<=8124:return [177,76,(183,77,190,81,203,85)]
    first=[177,76,(180,76.5,183.25,77.75,187.375,79.375),
           (191.5,81,196.5,83,203,85)]
    second=[173,87,(176,84,179,80,184,79),(188,79,195,84,203,86)]
    return _frame_path(frame,(8124,8126),[first,second])


def _n7_thumb_profile(p,frame):
    # Keep the original C unsigned-distance guard. On this one thumb field,
    # the source's upper falloff is narrower than the lower reflected tail.
    phase=max(0.,min(1.,(frame-8124)/2.))
    if phase<=0:return
    obj=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count
             and o.get('source')=='authored_surface_scalar_distance_field_no_images')
    mat=obj.data.materials[0];nodes=mat.node_tree.nodes;links=mat.node_tree.links
    profile=next(n for n in nodes if n.bl_idname=='ShaderNodeValToRGB' and
        n.inputs[0].is_linked and n.inputs[0].links[0].from_node.bl_idname=='ShaderNodeVectorMath')
    uv=next(n for n in nodes if n.bl_idname=='ShaderNodeUVMap' and n.uv_map=='CanvasUV')
    xy=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],xy.inputs[0])
    positive=_math_node(nodes,links,'MAXIMUM',0.,_math_node(nodes,links,'SUBTRACT',xy.outputs['Y'],.5))
    shifted=_math_node(nodes,links,'ADD',xy.outputs['Y'],_math_node(nodes,links,'MULTIPLY',positive,1./(1.-.40*phase)-1.))
    links.new(shifted,profile.inputs[0])
    obj['thumb_profile']='source8126_narrow_upper_gray_transition_lower_reflection_preserved_C_guard'


def _n_color(frame,values):
    rgb=[[int(v[i:i+2],16) for i in (0,2,4)] for v in values]
    return ''.join(f'{max(0,min(255,round(v))):02x}' for v in _n_key(frame,rgb))


def _left_hand_n(p,frame):
    carrier,faces=_n_hand_paths(frame)
    p.path(carrier,INK,None)
    if 8130<frame<8143:_n6_dark_band_material(p,frame,_n6_late_hand_paths(frame)[1])
    palettes=[('99909b','89818a','797482','555263','555163'),
              ('a79b9d','88808e','817986','545766','525465'),
              ('ada29e','807984','8c8188','524b62','514b61'),
              ('aea5a2','807780','96898d','665e65','635b64'),
              ('8a8191','746e82','716c7e','595e72','55586e')]
    for i,(face,colors) in enumerate(zip(faces,palettes)):
        # The early top thumb passes in front of the near forearm edge;
        # the other finger faces and palm remain behind that actual edge.
        if frame<=8126 and i==3:continue
        tone=_n_color(frame,colors)
        fill=_n7_finger_fill(p,frame,i,tone) if i<4 else p.grad((120,100,200,174),[tone,tone])
        p.path(face,fill,None)
        if i==0 and 8124<frame<8130:_n9_strip_return_material(p,frame)
        if i==4 and 8130<frame<8143:_n5_palm_material(p,frame,_n6_late_hand_paths(frame)[1])
    if frame<=8126:
        _n7_early_reflections(p,frame,faces)
    else:
        q=_keyed_path(frame,(8126,8130,8137,8143),[
          [145,99,(147.5,95,152,91.25,157.125,87.75),
           (162.25,84.25,168.5,81,175,78)],
          [141,123,(142.5,120,144.75,117.5,147.375,115.625),
           (150,113.75,153,112.5,156,112)],
          [113,136,(118,131,121,131,124,128),(127,122,132,119,136,115)],
          [111,124,(115.5,120.5,120,116.5,124.125,112.75),
           (128.25,109,132,105.5,135,103)]])
        _n7_late_reflections(p,frame,faces,q)


def _thumb_light_receiver_n3(frame):
    # Source-visible front region after the forearm occluder. The source's
    # near-black gap atx157--172,y76--80 is outside this real exposed surface.
    # N2 used the entire hand carrier and exposed endpoint-field fragments
    # there. This is a field support boundary; no opaque covering mask.
    points=_frame_path(frame,(8124,8126),[
      [(179,62),(195,65),(214,78),(216,83),(213,87),(220,93),
       (216,100),(203,99),(191,92),(179,82),(167,82),(169,75),
       (174,72),(176,67)],
      [(179,67),(194,71),(208,77),(208,80),(204,82),(214,86),
       (212,94),(199,94),(190,90),(181,87),(173,86),(173,82),
       (176,78),(176,74)]])
    return _n_smooth_closed(points,.10)


def _left_thumb_front_n2(p,frame):
    if frame>8126:return
    carrier,faces=_n_hand_paths(frame)
    tone=_n_color(frame,('aea5a2','807780','96898d','665e65','635b64'))
    p.path(faces[3],_n7_finger_fill(p,frame,3,tone),None)
    q=_n7_thumb_ridge(frame)
    # This is light on the same real thumb/hand carrier, after the forearm
    # occluder. It restores the observed warm continuous return at187,84;
    # no solid mask or hidden line cover is introduced.
    _surface_reflection(p,_thumb_light_receiver_n3(frame),q,18.,'e4c08e',.80,False,False)
    _n7_thumb_profile(p,frame)


def _n_arm_planes(p,frame,arm):
    # Same projected sleeve boundary as the arm, not an independently scaled
    # reusable ellipse. Lower forearm plane follows the observed wrist return.
    # The sleeve contour ends at B; close to S along the actual cuff seam.
    sleeve=[*arm[2][-2:],*arm[3:7],
            (arm[2][-2]+18,arm[2][-1]+45,
             arm[2][-2]+8,arm[2][-1]+12,*arm[2][-2:]),'Z']
    colors=[_n_color(frame,v) for v in (
        ('928e94','8d8a91','706d74','6d6a73','66636d'),
        ('837f87','807c85','68656e','5e5d69','595966'),
        ('716e7a','696875','5d5c69','4e5260','4c505e'))]
    sy=arm[2][-1];by=arm[6][-1]
    p.path(sleeve,p.grad((335,sy,425,by),colors),None)
    lower=_n_key(frame,[
      [164,130,(196,142,223,143,237,142),(268,145,305,143,333,140),
       (333,151),(299,157,263,157,237,152),(214,153,183,149,164,140),'Z'],
      [166,122,(189,132,212,134,233,133),(269,135,306,133,332,127),
       (332,137),(299,142,265,145,233,143),(207,143,178,138,165,133),'Z'],
      [153,96,(159,111,167,123,175,128),(190,130,207,129,223,127),
       (221,137),(201,139,181,139,169,137),(163,124,154,109,151,96),'Z'],
      [133,77,(140,95,146,109,151,116),(168,118,185,118,205,116),
       (202,129.5),(183,130,163,129.5,146,129),(145,108,133,81,129,60),'Z'],
      [125,62,(131,80,140,99,147,102),(169,105,196,105,221,100),
       (219,112),(197,115,165,114,143,112),(135,91,126,67,123,50),'Z']])
    c=p.c;c.save();c.new_path();c.move_to(*arm[:2])
    for item in arm[2:]:
        if item=='Z':c.close_path()
        elif len(item)==6:c.curve_to(*item)
        else:c.line_to(*item)
    c.clip()
    col=_n_color(frame,('8c8498','898195','69647b','4c4a5f','4e4c61'))
    p.path(lower,col,None);c.restore()
    seam=_n_key(frame,[
      [326,55,(334,80,340,116,333,151)],
      [319,46,(328,72,335,109,332,137)],
      [313,-10,(328,17,335,48,332,90)],
      [305,-66,(321,-35,333,-3,331,28)],
      [299,-77,(316,-51,327,-16,329,-2)]])
    p.line(seam,INK,7.)
    crease=_n_key(frame,[
      [231,133,(252,130,277,120,298,110)],
      [229,122,(250,119,275,110,294,100)],
      [229,79,(254,75,278,67,298,57)],
      [214,22,(236,17,265,7,289,0)],
      [210,-14,(239,-22,270,-33,301,-42)]])
    p.line(crease,_n_color(frame,('777084','756e82','625c72','565165','514d61')),5.0)
    if frame>=8128:
        elbow=_n_key(frame,[
          [225,119,(229,126,234,133,237,142)],
          [225,119,(229,126,234,133,237,142)],
          [209,89,(219,98,224,101,231,101)],
          [191,32,(206,43,212,46,216,47)],
          [189,1,(201,10,214,19,226,22)]])
        p.line(elbow,INK,6.4)
    if frame>=8142:p.line([159,-4,(149,13,148,34,156,60)],'59546b',5.)


def _underarm_paths_n(frame):
    frames=(8133,8137,8143)
    carrier=_keyed_path(frame,frames,[
      [237,65,(285,58,345,42,405,22),(393,45,373,65,348,77),
       (320,87,280,98,253,99),(241,101,233,89,235,76),
       (235,71,236,68,237,65),'Z'],
      [219,49,(268,42,327,29,399,5),(393,26,371,49,347,64),
       (317,79,273,88,235,94),(221,96,213,85,215,68),
       (216,58,217,52,219,49),'Z'],
      [229,4,(278,-5,333,-17,384,-27),(374,2,353,28,329,49),
       (303,63,266,75,238,82),(225,83,221,71,225,49),
       (226,30,227,14,229,4),'Z']])
    hole=_keyed_path(frame,frames,[
      [267,70,(287,66,313,61,332,56),(340,57,341,61,334,65),
       (313,73,288,78,268,81),(263,79,263,73,267,70),'Z'],
      [239,57,(274,52,300,47,318,44),(327,45,330,49,322,53),
       (300,59,269,64,242,68),(238,67,236,62,239,57),'Z'],
      [230,5,(267,-2,305,-11,343,-17),(334,1,321,20,300,31),
       (278,42,251,53,231,59),(229,47,229,21,230,5),'Z']])
    rim=_keyed_path(frame,frames,[
      [237,66,(236,83,240,97,253,97),(284,91,323,84,348,74),
       (374,60,393,41,406,22)],
      [218,54,(216,75,218,89,233,89),(269,82,317,77,343,63),
       (366,47,388,22,399,8)],
      [225,35,(225,58,225,74,234,79),(268,71,305,61,330,50),
       (352,36,370,14,384,-11)]])
    return carrier,hole,rim


def _underarm_opening_n(p,frame):
    if frame<8133:return
    carrier,hole,rim=_underarm_paths_n(frame)
    p.path(carrier,INK,None)
    # The small source-blue window is behind a filled dark return, not a
    # large blue stand-in for the whole structure. No original pixels enter.
    p.path(hole,p.grad((0,20,0,90),['29324c','3b4765','2b3550']),None)
    _surface_reflection(p,carrier,rim,10.,'d9b989',
                        .62 if frame==8133 else .88,False,False)


def _left_cluster_n(p,frame):
    _underarm_opening_n(p,frame)
    _left_hand_n(p,frame)
    arm=_left_arm_path_n(frame)
    tone=[_n_color(frame,v) for v in (
        ('b0a8ae','aaa2a7','8a828b','6c6870','5e5a65'),
        ('aea6ad','aaa2a9','89818b','6b6871','5b5965'),
        ('a59cac','a198a9','817b8b','5d5d6c','575763'))]
    gy=_n_key(frame,[[83,150],[78,143],[46,137],[0,129.5],[-10,112]])
    _n9_draw_forearm(p,frame,arm,tone,gy)
    _left_thumb_front_n2(p,frame)
    if frame<8127:
        # Preserve M's separate connector reflection beyond the sleeve.
        # Only the near hand/forearm uses N's new independent projection.
        p.c.save();p.c.translate(430,0);p.c.scale(_left_arm_scale(frame),1.);p.c.translate(-430,0)
        _arm_rim(p,_path_at(frame,[
          [430,62,(437,62,443,51,450,49),(474,46,497,45,518,43)],
          [411,-22,(421,-19,429,-8,440,-8),(465,-14,489,-16,512,-17)],
          [384,-103,(394,-98,408,-84,420,-80),(444,-86,469,-89,491,-92)]]),3.8,frame,shift=True)
        p.c.restore()


def _seat_path_n(frame):
    q=_path_at(frame,SEAT)
    if frame<8124:return q
    # The old closing return left real blue background between SEAT and
    # LEFT_LEG, then inked that gap as a loop. Extend this same filled surface
    # into the existing leg and leave its interior return uninked.
    q[8]=_pose_value(frame,[(275,240,263,236,248,229),
                          (264,219,253,221,238,216),
                          (245,192,229,196,217,193)])
    q[9]=_pose_value(frame,[(225,213,198,195,177,186),
                          (218,203,187,187,163,176),
                          (194,180,165,166,143,156)])
    return q


def _left_seat_crease_n(p,frame):
    q=_n_key(frame,[
      [154,180,(175,184,200,188,223,195)],
      [154,180,(175,184,200,188,223,195)],
      [144,176,(165,180,191,186,212,192)],
      [141,185,(154,188,174,191,187,194)],
      [126,166,(147,170,173,177,193,181)]])
    p.line(q,'242334',5.2)


def _upper_crop(p, frame):
    # Only the source-visible cropped torso/arms are authored; no new head pose.
    _chest(p,frame)
    _right_reveal_surface(p,frame)
    _arm_connector(p,frame)
    p.path(_right_arm_path(frame),p.grad((804,58,919,236),
        ['a09aa6','a9a1ab','8b8498']),INK,10)
    _right_arm_details(p,frame)
    if frame>=8124:
        _left_cluster_n(p,frame)
    else:
        p.c.save();p.c.translate(430,0);p.c.scale(_left_arm_scale(frame),1.);p.c.translate(-430,0)
        _underarm_opening(p,frame)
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
            # After the observed four-frame bulge the near wrist lies over the
            # side-on fingers/palm. First-pose foreground fingers stay unchanged.
            hand_behind=frame>=8124
            if hand_behind:_left_hand(p,frame)
            arm=_left_arm_path(frame)
            p.path(arm,p.grad((231,72,392,147),['b1a8ad','ada7ad','777685']),None)
            _arm_planes(p,frame,arm)
            p.path(arm,None,INK,10)
            seams=[
          [323,61,(332,83,338,116,339,144),(338,152,339,160,332,163)],
          [313,-10,(328,17,335,48,333,78),(334,82,330,90,327,94)],
          [299,-77,(316,-51,327,-16,329,-2),(329,-2,329,-2,329,-2)]]
            p.line(_keyed_path(frame,(8118,8130,8137,8139,8143),[seams[0],seams[1],
                _mix_paths(seams[1],seams[2],.7),_mix_paths(seams[1],seams[2],.9),seams[2]]),INK,7)
            p.line(_keyed_path(frame,(8118,8130,8137,8139,8143),[
          [234,141,(255,137,280,130,300,121)],
          [229,79,(254,75,278,67,298,57)],
          [223,24,(246,18,281,7,306,-3)],
          [208,15,(234,9,267,-1,296,-11)],
          [210,-14,(239,-22,270,-33,301,-42)]]),'70697f',5)
            if frame>=8128:
                elbow=_keyed_path(frame,(8130,8137,8139,8143),[
                  [209,89,(219,98,223,101,228,104)],
                  [201,34,(215,44,224,50,235,50)],
                  [196,25,(207,33,215,40,221,43)],
                  [189,1,(201,10,214,19,226,25)]])
                dy=max(0.,_track(frame,SEAT_BOTTOM_TRACK)-293)*.9
                p.line(_map_path(elbow,lambda x,y:(x,y+dy)),INK,6.4)
            # The separate outer crease appears on source8142. It does not morph
            # from the long upper-arm crease, which has already left the crop.
            if frame>=8142:p.line([159,-4,(149,13,148,34,156,60)],'70697f',5)
            if not hand_behind:_left_hand(p,frame)
        if bulge:
            _arm_rim(p,[151,69,(160,59,169,54,177,57),(193,61,207,89,222,94),
                    (267,79,315,54,350,52),(382,47,405,51,427,68),
                    (438,76,444,56,453,53),(476,48,500,47,518,45)],3.8,frame,hand_gain=True)
        elif frame<8127:
            _arm_rim(p,_path_at(frame,[
          [151,69,(160,59,169,53,177,56),(192,61,202,82,217,92),(230,103,249,87,271,78),(321,58,366,44,400,39),(414,43,423,60,430,62)],
          [135,122,(137,114,145,112,149,117),(154,124,156,131,159,134),
           (148,110,151,81,160,65),(203,40,267,16,313,-3),(350,-21,389,-32,414,-33)],
          [103,129,(107,118,116,113,122,116),(136,122,144,131,149,138),(152,119,152,110,148,100),(153,78,150,47,158,25),(189,6,238,-12,277,-23)]]),3.8,frame,shift=True,hand_gain=True)
            _arm_rim(p,_path_at(frame,[
              [430,62,(437,62,443,51,450,49),(474,46,497,45,518,43)],
              [411,-22,(421,-19,429,-8,440,-8),(465,-14,489,-16,512,-17)],
              [384,-103,(394,-98,408,-84,420,-80),(444,-86,469,-89,491,-92)]]),3.8,frame,shift=True)
        elif frame<8133:
            _split_wrist_reflections(p,frame)
        else:
            # Late source retains a small warm knuckle edge while the broad
            # reflection moves to the separate underside opening from8133.
            q=_keyed_path(frame,(8133,8137,8139,8143),[
              [125,127,(127,120,135,116,141,113),(145,109,148,106,150,104)],
              [115,127,(118,120,127,115,134,112),(138,108,141,105,144,103)],
              [103,121,(106,115,115,110,121,108),(125,104,128,101,131,99)],
              [107,125,(109,118,119,113,126,110),(130,105,133,102,136,100)]])
            _soft_ribbon(p,q,8.3,'d6b884',.68,True)
        p.c.restore()
    _reveal_corner_marks(p,frame)
    _round_head(p,frame)


# Source-visible round-head gray-to-ink edge, measured on original1920px
# frames. Its projected circular contour fits14columns at8118 with <=.29px
# residual; this is an authored shape choice, not a claim about the source rig.
# The original10px stroke is preserved, so the path radius210 has inner205.
# Head timing is independent of SEAT_BOTTOM_TRACK. In particular,8120/21
# compress briefly,8122 rises1px, and8127->8128 is a real sharp upward move.
HEAD_CENTER_X_TRACK=(677.5,677.25,677.25,677.25,677.25,678.,677.75,
    678.25,678.5,678.75,678.5,680.,682.,683.25,684.5,686.75,689.,
    689.,689.,689.,689.,689.,689.,689.,689.,689.)
HEAD_GRAY_BOTTOM_TRACK=(97.75,97.5,100.75,100.75,96.75,94.75,88.5,
    80.25,79.25,64.,34.5,32.,29.75,23.25,13.75,4.75,-5.6,
    -17.,-17.,-17.,-17.,-17.,-17.,-17.,-17.,-17.)


# Two source-observed tonal zones. These few analytic coefficients are
# fitted color fields, not sampled images or textures. Their local circular
# division follows the existing head track; observed exposure/contrast changes
# are independent of the outer contour. Values use normalized sRGB.
HEAD_TONE_CIRCLE=(700.3113388,-157.2636573,213.5419757)
HEAD_TONE_COEFFICIENTS={'cool': ((0.169767799, 0.173412253, 0.267460564),
          (0.018160294, 0.009209262, 0.011007208),
          (0.066258848, 0.05043318, 0.048015515),
          (-0.011329177, 0.022935705, 0.052012331),
          (0.020548198, 0.011335798, -0.042748094),
          (0.014187482, 0.033678014, 0.039705049)),
 'light': ((0.202405246, 0.220196215, 0.297569935),
           (0.014369722, 0.013553056, 0.011419557),
           (0.047596739, 0.055649194, 0.054310342),
           (0.003234344, 0.005525617, -0.01165348),
           (0.039223533, 0.005523645, -0.037678374),
           (0.03483661, 0.033039435, 0.044341986))}
HEAD_TONE_FRAMES=(8118, 8119, 8120, 8121, 8122, 8123, 8124, 8125, 8126, 8127, 8128, 8129, 8130, 8131, 8132)
HEAD_TONE_AFFINE=((1.0, 0.0, 0.0, 0.0),
 (0.99856803, 0.00034457, 0.0003277, 0.00046636),
 (0.99094878, 0.00346128, 0.00380308, 0.00499044),
 (0.99067643, 0.00361916, 0.00393545, 0.00517325),
 (1.01583052, -0.0028385, -0.00293822, -0.00442261),
 (1.09609175, -0.01800644, -0.01889047, -0.02701417),
 (1.03847949, -0.01240501, -0.01315195, -0.01796253),
 (0.88418287, 0.00989257, 0.01011478, 0.0164952),
 (0.87083138, 0.01192405, 0.01205228, 0.01939885),
 (0.66802309, 0.04097702, 0.0419619, 0.06344388),
 (0.6707611, 0.02367852, 0.02461835, 0.03867339),
 (0.6289423, 0.02946943, 0.03073113, 0.04879435),
 (0.53972044, 0.04503781, 0.04666334, 0.07343531),
 (0.3684973, 0.07468334, 0.07666078, 0.12),
 (0.3528345, 0.07481564, 0.07597194, 0.12))

def _head_tonal_material(p,frame,zone):
    obj=next(o for o in p.collection.all_objects
             if o.get('canvas_order')==p._draw_count)
    mat=obj.data.materials[0].copy();obj.data.materials[0]=mat
    mat.name='Insert head analytic '+zone
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    xy=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],xy.inputs[0])
    cx,cy,r=HEAD_TONE_CIRCLE
    offset=nodes.new('ShaderNodeVectorMath');offset.operation='SUBTRACT'
    offset.inputs[1].default_value=(cx,cy,0);links.new(uv.outputs['UV'],offset.inputs[0])
    length=nodes.new('ShaderNodeVectorMath');length.operation='LENGTH'
    links.new(offset.outputs['Vector'],length.inputs[0])
    u=_math_node(nodes,links,'DIVIDE',_math_node(nodes,links,'SUBTRACT',xy.outputs['X'],cx),150.)
    v=_math_node(nodes,links,'DIVIDE',_math_node(nodes,links,'SUBTRACT',length.outputs['Value'],r),60.)
    right=_math_node(nodes,links,'MAXIMUM',u,0.)
    basis=(1.,u,v,_math_node(nodes,links,'MULTIPLY',v,v),
           _math_node(nodes,links,'MULTIPLY',right,right),
           _math_node(nodes,links,'MULTIPLY',u,v))
    gain,*tint=_frame_path(frame,HEAD_TONE_FRAMES,HEAD_TONE_AFFINE)
    color=nodes.new('ShaderNodeCombineXYZ')
    for channel in range(3):
        terms=[_math_node(nodes,links,'MULTIPLY',b,c[channel])
               for b,c in zip(basis,HEAD_TONE_COEFFICIENTS[zone])]
        value=terms[0]
        for term in terms[1:]:value=_math_node(nodes,links,'ADD',value,term)
        value=_math_node(nodes,links,'ADD',_math_node(nodes,links,'MULTIPLY',value,gain),tint[channel])
        value=_math_node(nodes,links,'MINIMUM',.8,_math_node(nodes,links,'MAXIMUM',.041,value))
        # All visible fitted channels exceed the sRGB linear-branch cutoff.
        value=_math_node(nodes,links,'POWER',_math_node(nodes,links,'DIVIDE',
            _math_node(nodes,links,'ADD',value,.055),1.055),2.4)
        links.new(value,color.inputs[channel])
    links.new(color.outputs['Vector'],emission.inputs['Color'])
    obj['head_tone']='authored_analytic_circular_tonal_field_no_images'
    obj['head_tone_zone']=zone


def _round_head(p,frame):
    # Keep F's exact circle,10pxstroke and projected x/y track. Source8134
    # has only the small ink arc; from8135 all head geometry stays offscreen.
    dx=_track(frame,HEAD_CENTER_X_TRACK)-677.5
    dy=_track(frame,HEAD_GRAY_BOTTOM_TRACK)-97.75
    p.c.save();p.c.translate(dx,dy)
    p.el(677.5,-107.25,210.,210.,'31334c',None)
    _head_tonal_material(p,frame,'cool')
    p.c.save();p.c.new_path();p.c.arc(677.5,-107.25,210.,0,2*pi)
    p.c.close_path();p.c.clip()
    cx,cy,r=HEAD_TONE_CIRCLE
    p.el(cx,cy,r,r,'35384c',None)
    _head_tonal_material(p,frame,'light')
    p.c.restore()
    p.el(677.5,-107.25,210.,210.,None,INK,10)
    p.c.restore()


LEFT_BONE = [178,135,(181,126,190,128,194,134),(195,141,191,148,196,153),
    (238,167,295,185,337,198),(346,196,352,187,357,192),
    (361,202,359,225,353,233),(346,239,342,221,336,216),
    (292,198,238,181,198,168),(191,172,188,183,178,181),
    (167,180,170,169,177,160),(170,154,173,144,178,135),'Z']

LEFT_BONE_MID=[178,135,(181,127,190,128,194,135),(197,142,194,147,202,148),
    (246,157,293,164,330,171),(339,166,347,156,350,160),
    (353,171,360,194,352,201),(346,206,338,197,330,188),
    (287,181,240,175,199,171),(193,174,191,184,178,184),
    (166,184,166,167,178,157),(172,155,173,143,178,135),'Z']
LEFT_BONE_PRE=[156,129,(157,120,168,120,172,126),(174,133,171,138,180,141),
    (226,141,278,144,325,144),(335,141,343,132,348,130),
    (351,140,361,169,353,178),(347,182,337,167,327,162),
    (279,160,231,162,181,164),(175,167,177,180,165,182),
    (151,184,150,167,158,155),(152,152,152,136,156,129),'Z']
LEFT_BONE_POST=[152,129,(154,121,165,119,169,126),(172,132,169,138,178,140),
    (222,139,278,142,323,140),(333,135,342,125,347,128),
    (355,132,352,150,344,166),(341,175,335,166,327,161),
    (279,158,230,160,178,164),(172,165,175,181,162,183),
    (150,184,150,164,155,153),(149,150,148,135,152,129),'Z']
LEFT_BONE_LAST=[144,126,(146,117,158,117,162,123),(165,130,162,135,172,137),
    (212,131,272,124,319,120),(328,113,337,101,342,104),
    (355,107,351,129,342,145),(340,153,332,145,325,139),
    (274,143,222,152,176,160),(170,163,171,180,160,182),
    (146,183,146,164,152,151),(143,148,140,133,144,126),'Z']
# Exact decoded white-cap left edges in design units. The source has local
# cap shifts at8128/8130 and8138; they do not follow the monotone seat lift.
# These are scalar contour anchors, not image data or a source texture.
LEFT_CAP_EDGE_X=(167.5,167.5,173.,173.,173.5,173.,170.5,169.,176.,175.,
                 158.,156.,170.,166.5,161.5,159.5,148.,146.5,150.5,149.5,
                 141.5,140.5,140.,139.5,142.,142.)
# Source chalk centerline branch at each actual post-flip contact. These are
# attained contour endpoints, not Bézier handles mistaken for extrema. The
# source strokes are irregular; measurement uncertainty is approximately1.5px.
# Neither the circle anchors nor the corrected proximal-cap trajectory moves.
LEFT_DISTAL_CONTACT=((342.60,176.85),(343.50,175.75),(344.25,171.50),
                     (343.62,161.00),(344.50,157.50),(344.62,155.50),
                     (347.27,152.77))


def _left_bone_path(frame):
    bottom=_track(frame,SEAT_BOTTOM_TRACK)
    if frame<=8130:q=_mix_paths(LEFT_BONE,LEFT_BONE_MID,(320-bottom)/27.)
    elif frame<=8136:q=_mix_paths(LEFT_BONE_MID,LEFT_BONE_PRE,(293-bottom)/20.5)
    else:q=_mix_paths(LEFT_BONE_POST,LEFT_BONE_LAST,(268-bottom)/24.)
    if frame>=8137:
        position=max(0.,min(6.,frame-8137));i=int(position);j=min(6,i+1)
        t=position-i
        x,y=(a+(b-a)*t for a,b in zip(LEFT_DISTAL_CONTACT[i],LEFT_DISTAL_CONTACT[j]))
        q[6]=(*q[6][:2],x+6.,y-16.,x,y)
        q[7]=(x-3.,y-3.,*q[7][2:])
    # Source cap deformation is not a similarity transform of the first
    # icon. Use authored observed contour keys, then its independently
    # measured local displacement; shaft/circle anchors remain unaffected.
    minimum=q[0];start=tuple(q[:2])
    for part in q[2:]:
        if isinstance(part,str):continue
        if len(part)==6:
            for i in range(1,25):
                t=i/24.;u=1-t
                minimum=min(minimum,u*u*u*start[0]+3*u*u*t*part[0]+3*u*t*t*part[2]+t*t*t*part[4])
            start=(part[4],part[5])
        else:minimum=min(minimum,part[0]);start=tuple(part)
    displacement=_track(frame,LEFT_CAP_EDGE_X)+1.2-minimum
    return _map_path(q,lambda x,y:(x+displacement*max(0.,min(1.,(240-x)/45.)),y))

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


def _early_chalk_shaft(frame,right):
    """Repair the measured early long lower curve, retaining both end joins.

    Source-band centers place this curve2--5px above the former native curve.
    Only its two y controls change. Distalcap, proximaljoin, circles and all
    other path segments stay identical.8135 interpolates to the known late
    curve; from8136 the existing late diagram is byte-for-byte unchanged.
    """
    if frame>=8136:return right
    dy1,dy2=_frame_path(frame,(8118, 8126, 8130, 8131, 8132, 8133, 8134, 8136),[[-7.544380016033588, -9.269451557279702], [-4.435860828341673, -9.710974188874427], [-7.617154335636663, -4.838922949495531], [-7.413452045060224, -5.43531196263833], [-6.781047683480772, -5.846930516672252], [-6.997405930018408, -5.5500170477101864], [-3.011808813856092, -3.178889354121667], [0.0, 0.0]])
    fixed=list(right);c=list(fixed[10]);c[1]+=dy1;c[3]+=dy2;fixed[10]=tuple(c)
    return fixed


def _chalk(p, frame):
    # Source switches diagram orientation on different exact frames for each
    # thigh. Neither the bone end nor its circle sweeps through the shaft.
    draw_chalk_path(p,_left_bone_path(frame),2.65,seed=81181)
    bottom=_track(frame,SEAT_BOTTOM_TRACK)
    if frame<=8130:
        right=_mix_paths(RIGHT_BONE[0],RIGHT_BONE[1],(320-bottom)/27.)
    elif frame<=8138:
        right=_mix_paths(RIGHT_BONE[1],RIGHT_BONE_PRE_FLIP,(293-bottom)/27.)
    else:
        post=_map_path(RIGHT_BONE[2],lambda x,y:(x+4*max(0,min(1,(800-x)/345.)),
                                              y+19*max(0,min(1,(800-x)/345.))))
        right=_mix_paths(post,RIGHT_BONE[2],(261-bottom)/17.)
    right=_early_chalk_shaft(frame,right)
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
    _right_opening_backdrop(p,frame)
    _contact_pockets(p,frame)
    _feet(p,frame)
    _trousers(p,frame)
    _upper_crop(p,frame)
    _foreground_contact(p,frame)
    _chalk(p,frame)
    return {'source_frame':frame,'design_resolution':[960,540],
            'pose_keys':[8118,8130,8137,8139,8143],'base_pose_keys':list(KEYS),'native_only':True,
            'objects_added':p.stats.get('objects',0)-before if hasattr(p,'stats') else None,
            'quality_status':'R05_NATIVE_SOURCE_REQUIRES_ACTUAL_STATIC_AND_MOTION_GATES'}

def _n9_legacy_forearm(p,frame,arm,tone,gy,components=('surface','field','outline')):
    if 'surface' in components:
        p.path(arm,p.grad((0,gy[0],0,gy[1]),tone),None)
        _n_arm_planes(p,frame,arm)
    if 'field' in components and frame<8133:
        ridge=_map_path([*arm[:2],*arm[2:5]],lambda x,y:(x,y+7.))
        before=p._draw_count
        _surface_reflection(p,arm,ridge,10.5,'e4c08e',.92,False,False)
        if p._draw_count>before:
            obj=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
            obj['n9_role']='preserved_whole_forearm_field'
    if 'outline' in components:p.path(arm,None,INK,10.)


N9_FINGER_8137=[N7_FINGER_8137[0],
 [116,124.5,(113,124.5,111,125.5,111.5,128),
  (111.5,131,119,136,123,140),(126,143,130,149,132.5,152),
  (133.2,153,134.5,150,134.6,145.5),(134.8,142.5,133.8,139.2,132.5,137.5),
  (130,134.2,127.0,130.5,124,128.5),(122.2,127,120.8,126.2,119.5,125.6),
  (118.3,125,117,124.6,116,124.5),'Z'],
 [130,115.8,(127,115.1,124,116.3,122.5,118.5),
  (121.5,120,123.2,122.3,125,124.5),(127,127,130.8,131.5,133.3,134),
  (134.4,135.5,135.1,135,135.5,132.8),(136.2,130,137,126.5,137,123.8),
  (137.2,121.6,136.2,119.4,134.7,118),(133.4,116.7,132.1,116.1,131.2,116),
  (130.8,115.9,130.5,115.8,130,115.8),'Z'],N7_FINGER_8137[3]]


# N9: source-observed long gray strips and independent near-wrist domains.
# A real local drawing partition removes the old near-joint producer; the new
# gray and dark meshes are not patches covering its stroke. Far/upper arm
# retains the original producer, including its shader and cuff geometry.
N9_FINGER_8126=[
 [149,111.8,(145.5,110.8,143.7,114,144.6,117.5),
  (145.5,122,150,128,154.6,134.2),(157,138,159.5,143.5,162.2,146.6),
  (163.4,147.3,164.1,145.6,164.9,143),(166,139.5,166.5,135.5,165,131),
  (163.8,126,161.5,120,158.5,116.5),(156.5,114.7,153.5,112,151.5,112),
  (150.7,111.8,149.8,111.8,149,111.8),'Z'],
 [156.5,92,(153,91.5,151.5,94,150.8,96),
  (150.2,98.4,152,103,154.8,107),(157,111,161,116,164,119.7),
  (166,122,167,122,167.5,120),(166,118,164,114.5,161.7,112.5),
  (163,108,166,101,165.3,95),(163.8,93.5,162,92.5,160,92.3),
  (158.8,92.1,157.7,91.8,156.5,92),'Z'],
 [169,79.8,(166.3,79.3,164.1,81.3,163.7,83.5),
  (163.3,86,163.6,88.4,163.6,90),(163.7,92.7,168,96,173,100),
  (176,102.5,179,104,180,102),(180,100,176,96,172.5,93),
  (174,90.5,178,85,176.8,82),(175.5,81,173.4,80.3,171.8,80),
  (170.7,79.8,169.9,79.6,169,79.8),'Z'],N7_FINGER_8126[3]]


def _n9_cubic_parts(start,curve,count):
    points=[tuple(start),tuple(curve[:2]),tuple(curve[2:4]),tuple(curve[4:])]
    parts=[]
    for remaining in range(count,1,-1):
        t=1./remaining
        a=[tuple(x+(y-x)*t for x,y in zip(points[i],points[i+1])) for i in range(3)]
        b=[tuple(x+(y-x)*t for x,y in zip(a[i],a[i+1])) for i in range(2)]
        mid=tuple(x+(y-x)*t for x,y in zip(b[0],b[1]))
        parts.append((*a[0],*b[0],*mid));points=[mid,b[1],a[2],points[3]]
    return parts+[(*points[1],*points[2],*points[3])]


def _n9_hand_domains(frame,carrier,faces):
    if not 8124<frame<8143:return carrier,faces
    for i in range(4):
        keys=[_n_smooth_closed(points,.12) for points in N_HAND_FACES[i]]
        keys[1]=N9_FINGER_8126[i];keys[3]=N9_FINGER_8137[i]
        faces[i]=_n_key(frame,keys)
    # Early palm remains exactly N7. Its incorrect N8 left extension is gone.
    if frame>8130:
        palms=[]
        for f in (8130,8137,8143):
            palm=_n6_late_hand_paths(f)[1]
            if len(palm)<len(_n6_late_hand_paths(8130)[1]):
                palm=palm[:7]+_n9_cubic_parts(palm[6][-2:],palm[7],2)+palm[8:]
            palms.append(palm[:-2]+_n9_cubic_parts(palm[-3][-2:],palm[-2],5)+['Z'])
        q=palms[1];q[:2]=[149,132];q[2]=(154,132,159,132,163,132)
        q[-6]=(138.5,165,141,150,141.5,144)
        q[-5]=(138.5,144.8,136.5,144,134.6,141)
        q[-4]=(133.3,137.8,135.4,133.2,138.2,133.2)
        q[-3]=(140.3,133.2,141.5,135.8,143.5,135.8)
        q[-2]=(146,135.8,148.5,134.5,149,132)
        faces[4]=_keyed_path(frame,(8130,8137,8143),palms)
    return carrier,faces


def _n9_strip_return_material(p,frame):
    # Only the newly observed return of the lowest gray strip receives this
    # lighter angular-face tone. Old N7 front gray remains untouched above134.
    phase=_n_key(frame,[[0.],[1.],[0.],[0.],[0.]])[0]
    if phase<=0:return
    from native_canvas import _linear
    obj=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
    mat=obj.data.materials[0].copy();obj.data.materials[0]=mat
    mat.name='N9 same lowest gray strip observed lower return'
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    previous=emission.inputs['Color'].links[0].from_socket
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    xy=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],xy.inputs[0])
    support=nodes.new('ShaderNodeMapRange');support.clamp=True;support.interpolation_type='SMOOTHERSTEP'
    support.inputs['From Min'].default_value=134.;support.inputs['From Max'].default_value=140.
    links.new(xy.outputs['Y'],support.inputs['Value'])
    gain=_math_node(nodes,links,'MULTIPLY',support.outputs['Result'],phase)
    blend=nodes.new('ShaderNodeMixRGB');blend.blend_type='MIX'
    links.new(gain,blend.inputs[0]);links.new(previous,blend.inputs[1])
    blend.inputs[2].default_value=(*(_linear(v/255.) for v in (143,136,148)),1.)
    links.new(blend.outputs['Color'],emission.inputs['Color'])
    obj['source_domain']='long_lowest_gray_strip_return_source8124_8127_no_palm_overlay'


def _n9_joint_transform(frame):
    arm=_left_arm_path_n(frame);a=arm[9][-2:];b=arm[8][-2:]
    ux,uy=b[0]-a[0],b[1]-a[1]
    real=(ux*50.+uy*9.)/2581.;imag=(uy*50.-ux*9.)/2581.
    return lambda x,y:(a[0]+real*(x-165.)-imag*(y-133.),
                       a[1]+imag*(x-165.)+real*(y-133.))


def _n9_joint_domains(frame):
    phase=_n_key(frame,[[0.],[1.],[0.],[0.],[0.]])[0]
    # Explicit baseline and measured8126 paths have shared partition edges.
    # Gray and dark controls are independent; neither is a stroke offset.
    gray_old=[170.5,124,(170.4,126,170.8,129,172,130),
      (175,131.5,183,133,190,134),(198,135,207,136,215,136.5),
      (230,120),(170.5,120),'Z']
    gray_target=[170.5,124,(171,127,167.8,132,167,134),
      (169.7,136.3,175,139,180,140),(187,140,200,138.7,215,136.5),
      (230,120),(170.5,120),'Z']
    dark_old=[160.5,124,(160,128,159.8,131.5,159.8,133.5),
      (163,137,167,140,171,141.5),(173,142.5,175,143,177.5,143.5),
      (190,146,202,146.5,215,147),(230,120),(160.5,120),'Z']
    dark_target=[160.5,124,(160.5,128,156.7,132,156.8,135.2),
      (156.9,138.6,160,141.8,164.5,144.5),(168,147,171.5,149.4,177.5,149.5),
      (188,149.3,202,147,215,147),(230,120),(160.5,120),'Z']
    transform=_n9_joint_transform(frame)
    return (_map_path(_mix_paths(dark_old,dark_target,phase),transform),
            _map_path(_mix_paths(gray_old,gray_target,phase),transform))


def _n9_joint_clip(p,frame,points):
    transform=_n9_joint_transform(frame);c=p.c;c.new_path()
    c.move_to(*transform(*points[0]))
    for xy in points[1:]:c.line_to(*transform(*xy))
    c.close_path();c.clip()


def _n9_lower_plane_domain(frame):
    # Same existing upper material boundary; extend its physical lower domain
    # before clipping by the independently authored inner gray silhouette.
    top=_n_key(frame,[
      [164,130,(196,142,223,143,237,142),(268,145,305,143,333,140)],
      [166,122,(189,132,212,134,233,133),(269,135,306,133,332,127)],
      [153,96,(159,111,167,123,175,128),(190,130,207,129,223,127)],
      [133,77,(140,95,146,109,151,116),(168,118,185,118,205,116)],
      [125,62,(131,80,140,99,147,102),(169,105,196,105,221,100)]])
    return top+[(1000,1000),(-1000,1000),'Z']


def _n9_draw_forearm(p,frame,arm,tone,gy):
    phase=_n_key(frame,[[0.],[1.],[0.],[0.],[0.]])[0]
    if phase<=1.e-8:
        _n9_legacy_forearm(p,frame,arm,tone,gy);return
    # Non-overlapping real producer domains; old geometry is absent inside
    # the near lower joint. This is not an opaque repair overlay.
    for region in [((-2000,-2000),(2000,-2000),(2000,124),(-2000,124)),
                   ((215,124),(2000,124),(2000,2000),(215,2000))]:
        p.c.save();_n9_joint_clip(p,frame,region)
        _n9_legacy_forearm(p,frame,arm,tone,gy,('surface',));p.c.restore()
    p.c.save();_n9_joint_clip(p,frame,((-2000,124),(215,124),(215,2000),(-2000,2000)))
    dark,gray=_n9_joint_domains(frame)
    p.path(dark,INK,None)
    p.path(gray,p.grad((0,gy[0],0,gy[1]),tone),None)
    p.c.save();p.c.new_path();p.c.move_to(*gray[:2])
    for item in gray[2:]:
        if item=='Z':p.c.close_path()
        elif len(item)==6:p.c.curve_to(*item)
        else:p.c.line_to(*item)
    p.c.clip()
    col=_n_color(frame,('8c8498','898195','69647b','4c4a5f','4e4c61'))
    p.path(_n9_lower_plane_domain(frame),col,None)
    p.c.restore();p.c.restore()
    # C field explicitly rejects clip masks. Keep that safeguard and render
    # the identical whole-surface field once; its finite support is outside
    # the bounded lower joint. Preflight verifies the actual support vertices.
    _n9_legacy_forearm(p,frame,arm,tone,gy,('field',))
    for region in [((-2000,-2000),(2000,-2000),(2000,124),(-2000,124)),
                   ((215,124),(2000,124),(2000,2000),(215,2000))]:
        p.c.save();_n9_joint_clip(p,frame,region)
        _n9_legacy_forearm(p,frame,arm,tone,gy,('outline',));p.c.restore()
