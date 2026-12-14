"""Isolated R12 V1 neck/head-contact corrective, native geometry.

The first shot is source frames 8058–8117. Coordinates are observed in the
960-wide reference view. Closed silhouettes are authored per visible limb;
there is no generic tube around a sharply bent skeleton and no image input.
R11's exact GitHub output exposed an upper gold crescent and a squared
background notch in the loaded neck. R12 tucks that closed neck fold under
the actual head and preserves the connected far-return fabric at contact.
The reflective pigment has unchanged strength; actual native head/sleeve
geometry owns occlusion. Open poses retain R11's authored section exactly.
R10E hem, finite lower return, head phase and all limb controls remain.
"""
from math import sin, cos, pi, hypot
from tools2 import tx, ease, at
from head_native import draw_head
from rise_head_track import source_head_xy
from native_canvas import _triangles, _area

INK='090817'


# Frozen local reuse of the R06c unsigned-distance guarded field.
# The exact helper AST is recorded in the proposal review; no hidden
# import of the separately versioned insert module enters this wide scene.
def _math_node(nodes,links,operation,a,b=None):
    node=nodes.new('ShaderNodeMath');node.operation=operation
    for value,socket in ((a,node.inputs[0]),(b,node.inputs[1])):
        if value is None:continue
        if isinstance(value,(int,float)):socket.default_value=value
        else:links.new(value,socket)
    return node.outputs[0]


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


def wide_camera(frame):
    # Window/panel landmarks show a small downward drift and final push-in.
    # Separating this from anatomical movement keeps the feet planted.
    cx,cy,width=at(frame,(8058,480,273,960),(8074,480,272,960),
        (8087,480,271.5,960),(8098,480,270,960),(8117,476.5,265,941))
    return cx,cy,width,0,0


def _world(frame,x,y):
    cx,cy,width,*_=wide_camera(frame);scale=960/width
    return cx+(x-480)/scale,cy+(y-270)/scale


# Source8098–8117 screen-y residuals after removing the R07 smooth endpoint
# trend. Channels: head, near shoulder, near fist, far arm, garment hem.
# The fist responds separately; feet/legs must not receive a whole-body shake.
_LATE_LOAD_KEYS=(
    (8098,0,0,0,0,0),
    (8099,5.25,4.5,-1.5,4.5,5),
    (8100,5.5,5,-1,5,4.5),
    (8101,4.25,3.5,-1,3,2.5),
    (8102,3.25,2.5,-0.5,2.5,2.5),
    (8103,3.5,3,-1,2.5,3),
    (8104,4,3.5,-1.5,3,3),
    (8105,3.75,3.5,-1.5,3,2.5),
    (8106,1,1,-1,0.5,1),
    (8107,0.5,0,-1,-0.5,0.5),
    (8108,3.25,3,-2,2.5,2),
    (8109,3,2.5,-2,2,2),
    (8110,1.25,1,-1.5,0.5,1),
    (8111,1,0.5,-1.5,0.5,0.5),
    (8112,0.25,0.5,-1,0,0.5),
    (8113,0,0,-1.5,-0.5,0.5),
    (8114,-1,-1,-0.5,-1,-0.5),
    (8115,-1,-1,-0.5,-1.5,-1),
    (8116,-0.25,0,-1,-0.5,-0.5),
    (8117,0,0,0,0,0),
 )


def late_load_offsets(frame):
    """Observed load/settle beats, not a synthetic periodic shake.

    The table is source2D motion, not hidden anatomical joint measurements.
    Zero endpoints retain the reviewed R07 poses and source camera trajectory.
    """
    values=at(frame,*_LATE_LOAD_KEYS)
    return dict(zip(('head_y','near_shoulder_y','near_fist_y','far_arm_y','hem_y'),values))


def wide_layout(frame):
    """Measured screen landmarks converted to the shared chamber camera."""
    h=at(frame,(8058,526.5,181.5,57),(8074,534.75,198,56.88),(8087,537.5,211.25,56.88),
         (8098,539.5,217.5,57.5),(8117,543.5,221.75,58.12))
    # Shared source-space head phase also drives the volumetric Skull target.
    original_head_xy=h[:2]
    h=(*source_head_xy(frame,original_head_xy),h[2])
    head_motion_delta=(h[0]-original_head_xy[0],h[1]-original_head_xy[1])
    load=late_load_offsets(frame)
    h=(h[0],h[1]+load['head_y'],h[2])
    camera=wide_camera(frame)
    h=(*_world(frame,*h[:2]),h[2]*camera[2]/960)
    # Retain the preexisting torso warp while the whole head/neck advances.
    body_reference_delta=tuple(v*camera[2]/960 for v in head_motion_delta)
    return camera,{'Skull':h,'HeadMotionDelta':body_reference_delta,'Hip':(449,313,1),
        'KneeL':(399,288,1),'KneeR':(531,294,1),
        'FootL':(409,349,1),'FootR':(482,349,1)}


def _deform(q, fn):
    result=list(fn(q[0],q[1]))
    for part in q[2:]:
        if isinstance(part,str):result.append(part)
        else:
            values=[]
            for i in range(0,len(part),2):values.extend(fn(part[i],part[i+1]))
            result.append(tuple(values))
    return result


def _keyshape_delta(current, initial, target, weight):
    """Add an authored first-pose contour correction, without moving anchors.

    Each cubic keeps its own control points. The correction becomes exactly
    zero at the established 8098 pose; it is not a straight limb/skeleton warp.
    """
    if not (len(current)==len(initial)==len(target)):
        raise ValueError('Body key contours must have the same cubic topology')
    result=[]
    for now,before,want in zip(current,initial,target):
        if isinstance(now,str):
            if now!=before or now!=want:raise ValueError('Body key contour command mismatch')
            result.append(now)
        elif isinstance(now,(tuple,list)):
            if not (len(now)==len(before)==len(want)):
                raise ValueError('Body key contour control point mismatch')
            result.append(tuple(n+weight*(b-a) for n,a,b in zip(now,before,want)))
        else:result.append(now+weight*(want-before))
    return result


def _contour_keys(frame, keys):
    """Interpolate observed projected contours with their existing topology."""
    for (a,qa),(b,qb) in zip(keys,keys[1:]):
        if frame<=b:
            return _keyshape_delta(qa,qa,qb,ease((frame-a)/(b-a)))
    return keys[-1][1]


def _connected_neck_bridge(shoulder, head):
    """Join the actual sleeve edge to the same posed head in design space.

    The source upper contour rises gently from the loaded shoulder into the
    head silhouette. One intersection rule is used through every load pose;
    an independently warped neck tip must not leave a background opening.
    The endpoint is slightly inside the head so its existing outline owns
    that occlusion. This changes the authored surface, never the camera.
    """
    sx,sy=shoulder;hx,hy,r=head
    vx,vy=1.,-.22
    dx,dy=sx-hx,sy-hy
    a=vx*vx+vy*vy;b=2.*(dx*vx+dy*vy)
    c=dx*dx+dy*dy-(.975*r)**2
    discriminant=b*b-4.*a*c
    if discriminant<=0:
        raise ValueError('Loaded shoulder contour does not meet its posed head')
    distance=(-b-discriminant**.5)/(2.*a)
    if not 0.<distance<2.*r:
        raise ValueError('Neck bridge would invert or exceed the head support')
    ex,ey=sx+distance*vx,sy+distance*vy
    return [sx,sy,(sx+.32*distance,sy+.32*distance*vy+.25,
                   sx+.72*distance,sy+.72*distance*vy-.10,ex,ey)]


def _mix_point(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _split_cubic(start,curve,t):
    """Exact de Casteljau split; the hem return shares its real boundary."""
    a,b,c=tuple(curve[:2]),tuple(curve[2:4]),tuple(curve[4:])
    ab,bc,cd=_mix_point(start,a,t),_mix_point(a,b,t),_mix_point(b,c,t)
    abc,bcd=_mix_point(ab,bc,t),_mix_point(bc,cd,t)
    point=_mix_point(abc,bcd,t)
    return point,(*ab,*abc,*point),(*bcd,*cd,*c)


def _reverse_cubic(start,curve):
    return [*curve[-2:],(*curve[2:4],*curve[:2],*start)]


def _cubic_point(start,curve,t):
    a=(1-t);weights=(a*a*a,3*a*a*t,3*a*t*t,t*t*t)
    points=(start,curve[:2],curve[2:4],curve[4:6])
    return tuple(sum(w*p[i] for w,p in zip(weights,points)) for i in range(2))


def _visible_hem_join(neck_start,neck_curves,hem_curve):
    """Trim the hidden crossing against the actual monotone neck boundary.

    The authored hem continues under the neck. Different posed curvature
    can place a small part inside that surface. Both visible owners stop
    at their last common intersection; retaining the old detour creates a
    loop. A common geometric intersection replaces any frame-specific fix.
    """
    start=tuple(neck_curves[-1][-2:])
    nx=[neck_start[0],*[q[i] for q in neck_curves for i in (0,2,4)]]
    hx=[start[0],hem_curve[0],hem_curve[2],hem_curve[4]]
    if not all(a<=b for a,b in zip(nx,nx[1:])) or not all(a>=b for a,b in zip(hx,hx[1:])):
        raise ValueError('Shared neck/hem section lost monotone x ordering')
    def neck_at_x(x):
        beginning=neck_start;index=0
        for index,q in enumerate(neck_curves):
            if x<=q[4]+1.e-9:break
            beginning=q[-2:]
        lo,hi=0.,1.
        for _ in range(38):
            u=(lo+hi)*.5
            if _cubic_point(beginning,q,u)[0]<x:lo=u
            else:hi=u
        u=(lo+hi)*.5
        return u,_cubic_point(beginning,q,u),index,beginning
    lo,hi=0.,1.
    for _ in range(38):
        t=(lo+hi)*.5
        if _cubic_point(start,hem_curve,t)[0]>neck_start[0]:lo=t
        else:hi=t
    limit=(lo+hi)*.5
    def separation(t):
        point=_cubic_point(start,hem_curve,t)
        return point[1]-neck_at_x(point[0])[1][1]
    previous=1.e-7;value=separation(previous);roots=[]
    for i in range(1,65):
        t=limit*i/64;current=separation(t)
        if value*current<0:
            a,b=previous,t;sign=value
            for _ in range(38):
                mid=(a+b)*.5;v=separation(mid)
                if sign*v<=0:b=mid
                else:a=mid;sign=v
            roots.append((a+b)*.5)
        previous=t;value=current
    if not roots:
        if value < -1.e-5:raise ValueError('Authored hem never exits the neck surface')
        return start,neck_curves,hem_curve,{'hem_t':0.,'neck_t':1.,'neck_segment':len(neck_curves)-1,'intersection_error':0.}
    t=max(roots);point,_,tail=_split_cubic(start,hem_curve,t)
    u,on_neck,index,beginning=neck_at_x(point[0]);_,part,_=_split_cubic(beginning,neck_curves[index],u)
    error=hypot(point[0]-on_neck[0],point[1]-on_neck[1])
    if error>1.e-6:raise ValueError('Neck/hem intersection did not converge')
    prefix=[*neck_curves[:index],(*part[:4],*point)]
    return point,prefix,tail,{'hem_t':t,'neck_t':u,'neck_segment':index,'intersection_error':error}


def _shared_shoulder_section(neck,neck_ink,overlap):
    """Use actual surface boundaries for both glints and the front-hem join.

    The source has two visible returns, so neither highlight is deleted by
    counting arcs. One follows the neck's existing inward edge; the second
    follows the lower dark shoulder overlap. Their later sleeve occlusion
    remains genuine painter/depth ownership. No new pose or time controls.
    """
    hem_anchor,hem_neck_curve,_=_split_cubic(neck_ink[-2][-2:],neck_ink[-1],.72)
    # Neck right-side boundary, traversed inward from the head into sleeve.
    # Partial upper segment avoids drawing an unnecessary hidden tail.
    _,upper,_=_split_cubic(neck[7][-2:],neck[8],.85)
    neck_rim=_reverse_cubic(neck[7][-2:],upper)
    reverse_turn=_reverse_cubic(neck[6][-2:],neck[7])
    neck_rim.append(reverse_turn[2])
    # The small lower glint belongs to the existing dark shoulder return.
    lower_start,_,lower_tail=_split_cubic(overlap[2][-2:],overlap[3],.25)
    _,lower_end,_=_split_cubic(overlap[3][-2:],overlap[4],.35)
    lower_rim=[*lower_start,lower_tail,lower_end]
    return {'hem_anchor':hem_anchor,'hem_neck_start':tuple(neck_ink[-3][-2:]),
            'hem_neck_curves':[neck_ink[-2],hem_neck_curve],'neck_glint':neck_rim,
            'shoulder_glint':lower_rim,'neck_surface':neck,
            'shoulder_surface':overlap,
            'neck_owner':'existing_neck_front_boundary',
            'shoulder_owner':'existing_dark_far_shoulder_overlap',
            'hem_owner':'lower_neck_contour_at_shared_section',
            'glint_count_preserved':2}


def _pose_owned_shoulder(neck,overlap,head,head_delta):
    """A single neck/front/return section in the existing posed art chart.

    Source8058 has a separated, lit lower return. As the head lowers, that
    same return compresses under the neck and far sleeve; it does not move
    down with every point of the far-arm affine warp. The 3D pose controls
    are untouched. These are view-aware cloth correctives on their support,
    not measurements of hidden anatomy and not timestamp brightness keys.

    The right neck boundary includes the previously omitted dark outer
    border. Its inside warm field is drawn by the same curve. The lower
    return shortens from its material-side rest length when compressed.
    """
    neck=list(neck);overlap=list(overlap)
    # R10D's faster head phase was deliberately excluded from the body
    # warp. Only the local head-owned neck inset receives that same delta;
    # its shoulder endpoint and the hem-owning lower contour stay fixed.
    dx=-1.15+.20*head_delta[0]
    dy=2.2+head_delta[1]
    q=neck[7]
    neck[7]=(q[0]+dx*.35,q[1]+dy*.35,
             q[2]+dx,q[3]+dy,q[4]+dx,q[5]+dy)
    q=neck[8]
    neck[8]=tuple(v+(dx if i%2==0 else dy) for i,v in enumerate(q))
    # A lower-neck fold chart anchored at the first retained crouch pose.
    # Head clearance, not frame number, drives its finite compression.
    # Both sampled control points and the return path use the same warp.
    head_bottom=head[1]+head[2]
    load=max(0.,head_bottom-241.5)
    lift=6.0*(1.-1./(1.+(load/5.0)**2))
    top=overlap[1]
    bottom=max(q[i] for q in overlap[2:] if isinstance(q,tuple)
               for i in range(1,len(q),2))
    depth=max(1.,bottom-top)
    def compress(x,y):
        u=max(0.,min(1.,(y-top)/depth))
        return x,y-lift*u*u*(3.-2.*u)
    uncompressed_overlap=list(overlap)
    overlap=_deform(overlap,compress)
    # A head/neck/sleeve contact chart has a finite free height. A compressed
    # fold faces away from the chamber key. The normal and curve clipping
    # are common for every pose; there is no per-frame intensity table.
    low=tuple(overlap[3][-2:]);neck_turn=tuple(neck[7][-2:])
    gap=max(0.,low[1]-neck_turn[1])
    free=max(0.,min(1.,(gap-5.0)/10.8))
    normal_gain=free*free*(3.-2.*free)
    # R12: the source's warm inner return remains exposed at8077/8080/8087,
    # then disappears as the loaded head meets the fold. R11 still drew
    # the same inward U below the head, and shortened the entire dark
    # support without closing its gap to the unchanged sleeve. The actual
    # saved8098 scene confirms missing fabric, not a depth-order inversion.
    #
    # A fixed cloth-clearance interval controls ONE geometric contact
    # corrective. This never reads a frame number or changes light gain.
    # The closed fold's control hull lies within the native head, so the
    # existing head geometry truly occludes its constant-strength pigment.
    # At contact the dark return unfolds into the former gap; the real
    # unchanged far sleeve still owns its visible outer edge.
    clearance=neck_turn[1]-head_bottom
    # The retained local neck warp follows the body and slightly lags the
    # already corrected head phase. Its gap alone falsely reopens at8114
    # and8117, while the exact source still has a closed dark junction.
    # Use the head's compression against this cloth chart's fixed contact
    # band. The measured gap remains a diagnostic, never a light driver.
    # 269.75 is the last open chart height; 273.50 is its closed stop.
    closure=max(0.,min(1.,(head_bottom-269.75)/3.75))
    closure=closure*closure*(3.-2.*closure)
    tucked_radius=max(1.,head[2]-6.0)
    def tuck(x,y):
        vx,vy=x-head[0],y-head[1]
        distance=hypot(vx,vy)
        gain=min(1.,tucked_radius/max(distance,1.e-9))
        return (x+closure*vx*(gain-1.),y+closure*vy*(gain-1.))
    if closure>0.:
        q=neck[6]
        neck[6]=(*q[:4],*tuck(*q[-2:]))
        for index in (7,8):
            q=neck[index]
            neck[index]=tuple(v for i in range(0,len(q),2)
                              for v in tuck(q[i],q[i+1]))
        restored=[]
        for compressed,rest in zip(overlap,uncompressed_overlap):
            if isinstance(compressed,tuple):
                restored.append(tuple(a+closure*(b-a)
                                      for a,b in zip(compressed,rest)))
            elif isinstance(compressed,(int,float)):
                restored.append(compressed+closure*(rest-compressed))
            else:restored.append(compressed)
        overlap=restored
    return neck,overlap,{'head_bottom_design_y':head_bottom,
        'return_compression_design_px':lift,'exposed_fold_height_design_px':gap,
        'key_facing_normal':normal_gain,
        'neck_head_clearance_design_px':clearance,
        'native_head_contact_closure':closure,
        'hidden_fold_control_radius_design_px':tucked_radius,
        'restored_dark_return_at_contact':closure,
        'upper_reflection_strength_unchanged':True,
        'upper_reflection_occluder':'actual_retained_head_geometry',
        'owner':'shared_front_neck_shoulder_body_support',
        'drivers':'retained_head_pose_and_shared_section_clearance',
        'per_frame_light_keys':False}


def _section_warm_field(p,section,field,fold):
    """Finite native surface pigment; its support and outline have one owner."""
    if field=='neck':
        curve=section['neck_glint'];base=section['neck_surface']
        # The source has a substantial dark outer neck border. Keeping it
        # outside the filled neck lets the inside warm field own one edge.
        p.path(curve,None,INK,6.3)
        _surface_reflection(p,base,curve,3.8,'f0d1a1',
                            strength=.96,surface_profile=False,start_gain=True)
        return
    if field!='shoulder':raise ValueError('Unknown owned warm field')
    base=section['shoulder_surface'];curve=section['shoulder_glint']
    gain=fold['key_facing_normal']
    # A short, cool cloth seam remains when the warm return faces away.
    # Its last bend is shared with the warm field, never a floating line.
    start,_,tail=_split_cubic(tuple(curve[:2]),curve[2],.55*(1.-gain))
    shortened=[*start,tail,curve[3]]
    _surface_reflection(p,base,shortened,1.25,'8b8590',
                        strength=.30,surface_profile=False,start_gain=True)
    _surface_reflection(p,base,shortened,1.1+2.6*gain,'e8cba2',
                        strength=.90*gain,surface_profile=False,start_gain=True)


def _visible_return_region(hem_start,hem_curve,lower_curve):
    """Keep only the return before its fixed tip passes under the front."""
    turn=tuple(hem_curve[-2:])
    forward_hem=_reverse_cubic(hem_start,hem_curve)[2]
    def at_x(curve,x):
        lo,hi=0.,1.
        for _ in range(38):
            t=(lo+hi)*.5
            if _cubic_point(turn,curve,t)[0]<x:lo=t
            else:hi=t
        t=(lo+hi)*.5
        return t,_cubic_point(turn,curve,t)
    limit=at_x(lower_curve,min(hem_start[0],lower_curve[4]))[0]
    def separation(t):
        point=_cubic_point(turn,lower_curve,t)
        return point[1]-at_x(forward_hem,point[0])[1][1]
    previous=1.e-7;value=separation(previous);root=None
    for i in range(1,65):
        t=limit*i/64;current=separation(t)
        if value>0 and current<0:
            a,b=previous,t
            for _ in range(38):
                mid=(a+b)*.5
                if separation(mid)>0:a=mid
                else:b=mid
            root=(a+b)*.5;break
        previous=t;value=current
    if root is None:
        return tuple(hem_start),hem_curve,lower_curve,{'return_t':1.,'trimmed_by_front':False,'intersection_error':0.}
    point,lower_prefix,_=_split_cubic(turn,lower_curve,root)
    u,on_hem=at_x(forward_hem,point[0]);_,hem_prefix,_=_split_cubic(turn,forward_hem,u)
    error=hypot(point[0]-on_hem[0],point[1]-on_hem[1])
    if error>1.e-6:raise ValueError('Return/hem intersection did not converge')
    hem_back=_reverse_cubic(turn,hem_prefix)[2]
    return point,hem_back,lower_prefix,{'return_t':root,'trimmed_by_front':True,'intersection_error':error}


def _shared_garment_guides(sleeve,front,section,upper_trouser):
    """One posed front curve, its finite return and cuff-to-knee marks.

    R10D's front joined below the far sleeve and covered the fold area.
    The hem now joins the real lower-neck section. Two common curvature
    depths were constrained by clean8058/8070 edges;8066 is check-only.
    The return's tip uses the unchanged upper-trouser entry, allowing the
    moving front to occlude it naturally during compression. No frame keys.
    """
    front=list(front)
    upper=tuple(section['hem_anchor']);design_upper=upper;turn=tuple(front[5][-2:])
    span=tuple(a-b for a,b in zip(upper,turn));length=hypot(*span)
    if length<20:raise ValueError('Collapsed shared neck-to-hem section')
    tangent=tuple(q/length for q in span);normal=(-tangent[1],tangent[0])
    # Fixed source-supported shape proportions, never fitted per frame.
    c1=tuple(upper[i]+(turn[i]-upper[i])/3-normal[i]*(-.4) for i in range(2))
    c2=tuple(upper[i]+2*(turn[i]-upper[i])/3-normal[i]*16.5 for i in range(2))
    # Replace the obsolete far-sleeve detour with the same lower-neck
    # boundary. Merely pulling its old endpoint back makes a crossing loop.
    neck_start=section['hem_neck_start']
    upper,neck_curves,hem_curve,intersection=_visible_hem_join(
        neck_start,section['hem_neck_curves'],(*c1,*c2,*turn))
    section['visible_hem_join']=upper
    section['hem_intersection']=intersection
    # The hidden fill cap overlaps inside the opaque neck by less than one
    # design pixel. This prevents near-tangent tessellation slivers while
    # the visible hem endpoint and the owning neck ink remain exact.
    inset=.75
    cap_start=(neck_start[0],neck_start[1]-inset)
    delta=tuple(cap_start[i]-front[2][-2:][i] for i in range(2))
    front[2]=(*front[2][:2],*tuple(front[2][i+2]+delta[i]*.65 for i in range(2)),*cap_start)
    if len(neck_curves)==2:front[3],front[4]=neck_curves
    elif len(neck_curves)==1:_,front[3],front[4]=_split_cubic(neck_start,neck_curves[0],.5)
    else:raise ValueError('Unexpected visible lower-neck section topology')
    front[3]=tuple(v-inset if i%2 else v for i,v in enumerate(front[3]))
    front[4]=(*tuple(v-inset if i%2 else v for i,v in enumerate(front[4][:4])),*upper)
    front[5]=hem_curve
    shoulder=tuple(sleeve[3][-2:]);armpit=tuple(sleeve[4][-2:])
    low=tuple(front[6][-2:]);span=tuple(a-b for a,b in zip(design_upper,turn))
    length=hypot(*span)
    if length<20:raise ValueError('Collapsed posed garment guide')
    tangent=tuple(q/length for q in span);normal=(-tangent[1],tangent[0])
    def offset(point,along=0.,across=0.):
        return tuple(point[i]+tangent[i]*along+normal[i]*across for i in range(2))
    attach,_,hem_tail=_split_cubic(upper,front[5],.72)
    leg_entry=tuple(upper_trouser[:2])
    # This compact lip remains on the retained upper-trouser support; when
    # the body compresses, the front itself hides the formerly free tip.
    tip=(leg_entry[0]+10.5,leg_entry[1]-2.)
    c1=offset(_mix_point(turn,tip,.32),0.,.55)
    c2=offset(_mix_point(turn,tip,.78),0.,.30)
    return_start,return_top,return_lower,return_intersection=_visible_return_region(
        upper,front[5],(*c1,*c2,*tip))
    return_edge=[*turn,return_lower]
    # The hidden upper boundary is exactly the existing hem, not a second
    # fitted line. Only the open underside return owns a visible stroke.
    # Its full upper boundary is the actual hem. The R10D .72-only closure
    # becomes exposed after raising the front and would leave a false seam.
    # A small hidden overlap under the front protects the near-tangent
    # shared edge from independent flattening. Its visible outline is
    # still owned by the unmodified exact front hem, never by this cap.
    return_cap=tuple(v-.75 if i in (1,3) else v for i,v in enumerate(return_top))
    return_fill=[*return_start,return_cap,return_lower,return_start,'Z']
    # A finite dark lip sits inside the grey return plane. Its endpoints
    # taper into the owning surfaces; it is not an extended offset stroke.
    return_band=[*turn,return_lower,
        (*tuple(return_lower[i+2]-normal[i]*2.6 for i in range(2)),
         *tuple(return_lower[i]-normal[i]*2.6 for i in range(2)),*turn),'Z']
    crease_start=_mix_point(armpit,low,.20)
    crease_end=_mix_point(armpit,turn,.55)
    crease=[*crease_start,(crease_start[0]-.8,
            crease_start[1]+.40*(crease_end[1]-crease_start[1]),
            crease_end[0]-2.3,crease_end[1]-3.,*crease_end)]
    center=offset(turn,.365*length,-15.5)
    marks=[]
    for along,across,half,width in ((-2.,0.,5.3,1.10),(0.,1.45,5.5,1.10),
                                   (3.,2.0,4.5,.95)):
        middle=offset(center,along,across)
        start=offset(middle,-half,.4);end=offset(middle,half,-.4)
        a=offset(middle,-half*.35,-.2);b=offset(middle,half*.35,-.45)
        marks.append({'path':[*start,(*a,*b,*end)],'width':width})
    visible_front=[*upper,*front[5:-1]]
    return {'front_surface':front,'front_visible_ink':visible_front,
            'shoulder':shoulder,'armpit':armpit,'hem_upper':upper,
            'hem_turn':turn,'hem_low':low,'hem_attach':attach,
            'hem_tail':hem_tail,'hem_return_fill':return_fill,
            'hem_return_edge':return_edge,'hem_return_band':return_band,'force_crease':crease,
            'tension_marks':marks,'length':length,
            'retained_upper_trouser_entry':leg_entry,'return_tip':tip,
            'design_hem_upper':design_upper,'hem_intersection':intersection,
            'return_intersection':return_intersection,'visible_return_endpoint':return_lower[-2:],
            'hidden_front_cap_inset_design_px':inset,
            'boundary_owners':{'upper_shoulder':'neck_bridge',
                               'cuff':'near_sleeve',
                               'hanging_U':'open_U_contour',
                               'neck_front':'open_neck_contour',
                               'front_hem':'front_current',
                               'underside_return':'open_return_contour'}}


def _owned_cuff_neck_contours(sleeve,neck,U):
    """Join the two visible cloth returns beneath one cuff-owned junction.

    The closed U fill is retained, but its hidden closing edge is not inked.
    Both visible curves begin at the actual cuff endpoint and are covered by
    the later sleeve fill. A monotone U departure removes the old protruding
    loop/cap; the neck curve remains a distinct source-visible branch.
    """
    s=tuple(sleeve[3][-2:]);u_end=tuple(U[2][-2:])
    uc1=_mix_point(s,u_end,.28);uc2=_mix_point(s,u_end,.76)
    u_curve=(*uc1,*uc2,*u_end)
    u_fill=[*s,u_curve,*U[3:]]
    u_ink=[*s,u_curve,*U[3:6]]
    n_end=tuple(neck[2][-2:])
    nc1=(s[0]+.62*(n_end[0]-s[0]),s[1]+.12*(n_end[1]-s[1]))
    nc2=(n_end[0]+1.6,n_end[1]-5.0)
    neck_ink=[*s,(*nc1,*nc2,*n_end),*neck[3:]]
    return {'junction':s,'U_fill':u_fill,'U_ink':u_ink,'neck_ink':neck_ink,
            'hidden_U_closure_inked':False,'cuff_owns_shared_junction':True}


def draw_character(p,frame,controls):
    if not 8058<=frame<=8117:
        raise ValueError('This repaired crouch drawing is scoped to source 8058–8117')
    hx,hy,r=controls['Skull']
    head_motion_delta=controls.get('HeadMotionDelta',(0.,0.))
    dx=hx-539.5-head_motion_delta[0];dy=hy-217.5-head_motion_delta[1]
    load=late_load_offsets(frame)
    # Observed silhouette anchors: the loaded fist moves differently from the
    # descending shoulder. Hidden anatomical joint positions are not assumed.
    left=at(frame,(8058,459,228),(8074,459,238.5),(8087,461,250),
            (8098,463,255.5),(8117,465,260.5))
    hand=at(frame,(8058,396.25,278.75),(8074,396,273.25),(8087,396.75,272.25),
            (8098,398,271),(8117,397,276.5))
    right=at(frame,(8058,531,245,596,291),(8074,533,255,594,302),
             (8087,535,267,592,308.5),(8098,538,273,590,313),(8117,541,279,595,319))
    # Source load impacts couple the front/shoulders but change the near
    # elbow bend around a separately responding fist. Both far-arm endpoints
    # share their measured translation. Lower legs and feet below stay fixed.
    left=(left[0],left[1]+load['near_shoulder_y'])
    hand=(hand[0],hand[1]+load['near_fist_y'])
    right=(right[0],right[1]+load['far_arm_y'],right[2],right[3]+load['far_arm_y'])
    left=_world(frame,*left);hand=_world(frame,*hand)
    right=(*_world(frame,*right[:2]),*_world(frame,*right[2:]))
    hip_screen=at(frame,(8058,449,321),(8074,450,328.5),(8087,450,330.5),
                  (8098,450,332),(8117,451,337.5))
    hip_screen=(hip_screen[0],hip_screen[1]+load['hem_y'])
    hipdy=_world(frame,*hip_screen)[1]-332
    # The first frame has a visibly bent elbow and a broad loose shirt front.
    # Keep the already established late pose instead of straightening the
    # early arm by interpolating only hand and shoulder translations.
    early_weight=at(frame,(8058,1),(8074,.6),(8087,.18),(8098,0),(8117,0))[0]
    warp_group='torso'
    def upper(x,y):
        if warp_group=='left':
            t=max(0,min(1,(x-406)/55))
            return (x+(hand[0]-398)*(1-t)+(left[0]-463)*t,
                    y+(hand[1]-271)*(1-t)+(left[1]-255.5)*t)
        if warp_group=='right':
            return (right[0]+(x-538)*(right[2]-right[0])/52,
                    right[1]+(y-273)*(right[3]-right[1])/40)
        t=max(0,min(1,(329-y)/71));mix=max(0,min(1,(x-475)/55))
        sx=(left[0]-463)*(1-mix)+dx*.75*mix
        sy=(left[1]-255.5)*(1-mix)+dy*.75*mix
        body=(x+sx*t,y+sy*t+hipdy*(1-t))
        if warp_group=='junction':
            # The visible front surface and the far shoulder share a real
            # contour point. Couple their right edge to the same pose warp;
            # a height-damped torso warp separated them during the crouch.
            j=max(0,min(1,(x-510)/25))
            arm=(right[0]+(x-538)*(right[2]-right[0])/52,
                 right[1]+(y-273)*(right[3]-right[1])/40)
            return body[0]*(1-j)+arm[0]*j,body[1]*(1-j)+arm[1]*j
        return body
    def initial_upper(x,y):
        # R03's exact 8058 mapping, including camera offset, is the reference
        # for the correction. Targets below are observed SCREEN coordinates.
        if warp_group=='left':
            t=max(0,min(1,(x-406)/55))
            return x-1.75*(1-t)-4*t,y+10.75*(1-t)-24.5*t
        if warp_group=='right':
            return 531+(x-538)*65/52,248+(y-273)*46/40
        t=max(0,min(1,(329-y)/71));mix=max(0,min(1,(x-475)/55))
        body=(x+(-4*(1-mix)-9.75*mix)*t,
              y+(-24.5*(1-mix)-24.75*mix)*t-8*(1-t))
        if warp_group=='junction':
            j=max(0,min(1,(x-510)/25))
            arm=(531+(x-538)*65/52,248+(y-273)*46/40)
            return body[0]*(1-j)+arm[0]*j,body[1]*(1-j)+arm[1]*j
        return body
    def grad(xy,cols,early=None):
        a=(*upper(*xy[:2]),*upper(*xy[2:]))
        if early is not None and early_weight>0:
            b=(*initial_upper(*xy[:2]),*initial_upper(*xy[2:]))
            target=(*_world(8058,*early[:2]),*_world(8058,*early[2:]))
            a=_keyshape_delta(a,b,target,early_weight)
        return p.grad(a,cols)
    def path(q,fill=None,stroke=INK,width=2.2,warp=False,early=None):
        current=_deform(q,upper) if warp else q
        if early is not None and early_weight>0:
            before=_deform(q,initial_upper) if warp else q
            target=_deform(early,lambda x,y:_world(8058,x,y))
            current=_keyshape_delta(current,before,target,early_weight)
        p.path(current,fill,stroke,width)
    def line(q,col,w=1.2,warp=False,early=None):
        path(q,None,col,w,warp,early)
    def posed(q,early=None):
        current=_deform(q,upper)
        if early is not None and early_weight>0:
            current=_keyshape_delta(current,_deform(q,initial_upper),
                _deform(early,lambda x,y:_world(8058,x,y)),early_weight)
        return current
    def arm_world(x,y):
        t=max(0,min(1,(x-406)/55))
        return _world(frame,x,y+load['near_fist_y']*(1-t)
                      +load['near_shoulder_y']*t)
    def arm_shape(keys):
        return _deform(_contour_keys(frame,keys),arm_world)

    # Shared sleeve contour: the neck fill and the eventual covering sleeve
    # take their joining point from this identical posed boundary.
    near_sleeve_outline=[440,257,(448,258,450,254,457,255),
        (463,256,469,255,475,261),(474,268,473,275,467,279),
        (459,281,450,283,444,282),(446,276,445,264,440,257),'Z']
    near_sleeve_early=[439,232,(448,231,451,230,458,228),
        (464,228,467,234,471,233),(471,238,472,245,465,249),
        (459,252,452,254,448,254),(450,246,447,237,439,232),'Z']

    # The far foot is observed between the trouser cuff and foreground bank.
    # Preserve its planted toe anchor (472,350); the wide dark left edge is
    # authored separately from the gray interior so the warm rim cannot
    # replace that silhouette. Hidden sole anatomy is not reconstructed.
    path([493,329,(488,329,484.5,331.5,484.0,334.7),
          (484.0,337.3,480.1,339.9,476.5,342.2),
          (474.2,344.2,472.9,347.0,472,350),
          (480,350,489,350,497.8,349.5),
          (497.8,347.0,497.1,344.4,501,337),
          (498,333,496,330,493,329),'Z'],INK,INK,2.3)
    # Source8098 dark-band inner edge: roughly x485 at y338, x481 at
    # y342, x477 at y345 and x475 at y348. The gray surface remains visibly
    # narrow beneath the cuff; the bank still performs the sole occlusion.
    path([486.3,335.6,(486.1,338.9,484.3,340.4,480.6,342.6),
          (478.2,343.8,476.0,346.2,474.9,349.1),
          (474.8,350.0),(481,350.2,490,350.1,497.0,349.6),
          (496.3,347.5,495.9,345.8,497.4,342.4),
          (493.9,339.5,490.4,336.7,486.3,335.6),'Z'],
         p.grad((486,336,489,349),['59566b','5a586e','656379']),None,0)
    # The pale interior highlight is confined to the descending middle
    # section, not a golden line running from the cuff to the floor.
    rim=[484.2,340.5,(484.0,341.8,481.7,343.5,480.0,344.2),
         (478.7,344.9,477.6,346.2,476.8,347.4)]
    line(rim,p.grad((484.2,340.5,476.8,347.4),
         [(0,'b9aaa500'),(.20,'b9aaa521'),(.52,'c5b6ab54'),
          (.78,'c6bcb45c'),(1,'bbb2b000')]),3.7)
    line(rim,p.grad((484.2,340.5,476.8,347.4),
         [(0,'bdb1ab00'),(.20,'bcb0ab55'),(.50,'c2b3a8d0'),
          (.78,'c5b9b0fa'),(1,'b9b0af00')]),1.85)
    # A separate short warm return is visible at the right arch beside the
    # dark cuff. It brightens downward and is partly buried by the bank.
    return_rim=[495.4,343.9,(494.9,345.5,495.0,347.0,496.2,348.6)]
    line(return_rim,p.grad((495.4,343.9,496.2,348.6),
         [(0,'b4a38a00'),(.42,'b9a88e3b'),(.78,'d1bfa965'),
          (1,'ddd0c75c')]),3.4)
    line(return_rim,p.grad((495.4,343.9,496.2,348.6),
         [(0,'baaa9200'),(.40,'b6a28b8c'),(.75,'d8c8b9eb'),
          (1,'e1d6cde6')]),1.9)
    # Near cuff/ankle A: the source has a shaded, almost upright low
    # return, not the old two opaque strokes diverging into a bright fork.
    # Only its upper visible contour bends; the planted lower curve/toe
    # (419,350)..(428,349), floor patch and all camera keys remain exact F.
    cuff_dx=at(frame,(8058,0),(8098,0),(8117,-2.3))[0]
    ankle_dx=at(frame,(8058,0),(8098,0),(8117,-2.5))[0]
    ankle_outer=[420.2+ankle_dx,338,
        (419.0+ankle_dx,341.5,417.9+ankle_dx,347.8,419,350),
        (423,351,427,351,428,349),
        (421.6+ankle_dx,347.2,421.8+ankle_dx,341.5,423.2+ankle_dx,338),'Z']

    def near_clip(q):
        # Existing Canvas native polygon clipping; no raster or hidden mask.
        p.c.save();p.c.new_path();p.c.move_to(*q[:2])
        for item in q[2:]:
            if item=='Z':p.c.close_path()
            elif len(item)==6:p.c.curve_to(*item)
            else:p.c.line_to(*item)
        p.c.clip()

    def draw_near_ankle():
        path(ankle_outer,p.grad((419,342,424,349),['24212e','302a38','211d2a']),None,0)
        near_clip(ankle_outer)
        ankle_ridge=[419.6+ankle_dx,342.8,
            (419.0+ankle_dx,345.1,419.6+ankle_dx,347.3,420.4+ankle_dx,349.4)]
        ar,ag,ab=at(frame,(8058,241/255,220/255,187/255),
            (8098,222/255,201/255,174/255),(8117,239/255,222/255,209/255))
        ankle_stops=[(0,0),(.16,.08),(.36,.42),(.58,.76),(.78,.98),(1,.90)]
        for width,gain in ((4.5,.18),(3.15,.30),(2.05,.98)):
            line(ankle_ridge,p.grad((420,343,420,349.4),
                [(t,(ar,ag,ab,a*gain)) for t,a in ankle_stops]),width)
        p.c.restore()
        path(ankle_outer,None,INK,1.9)

    # Source-visible far trouser cuff: its outer edge turns downward earlier
    # and its lower opening is left of the old long, pointed wedge. Keep the
    # upper knee anchor and planted foot; only the observed cloth changes.
    far_trouser_outline=[488,305,(504,296,522,289,539,291),(541,292,541,294,538,298),
          (528,314,515,333,506,344),(503,347,500,348,498,345),
          (491,339,485,334,481,330),(485,322,491,313,488,305),'Z']
    path(far_trouser_outline,
         p.grad((503,305,511,345),['434252','3b3b49','292a39']),INK,2.5)
    # A low-contrast lit plane replaces the old hard diagonal slab and the
    # long interior cuff stroke that is not evident in the source frames.
    path([530,301,(522,314,514,327,501,339),(502,342,504,344,505,344),
          (516,329,528,312,536,298),'Z'],
         p.grad((521,311,505,340),[(0,'655c6810'),(.5,'6b626b50'),
                                      (1,'8d7a7a35')]),None)

    # The source cuff's right shaded boundary is wider than F's around
    # y330..340. Reauthor that filled return, not a light outside its surface.
    # E retains the left leg/hem and planted lower return.  The observed
    # upper cuff edge/ridge length responds to the same hem load as the
    # overlying shirt; the B surface was too short/narrow in the early pose.
    near_leg=[389,275,(386,279,388,299,390,312),(391,328,393,341,396,346),
        (400,349,410,351,416,347),
        (421.8+cuff_dx,346.4,425.3+cuff_dx,342.1,426.0+cuff_dx,336.8),
        (426.7+cuff_dx,331.7,424.6+cuff_dx*.6,325.6,419.30669744,320.0),
        (417.71200429,306.04811599,416.51296114,295.295364,413,283),
        (406,276,396,273,389,275),'Z']
    # Move only the upper-right support (y300..336.8).  The lower cubic,
    # opening, ankle and ground anchors remain B.  No new pose/alpha keys.
    def cuff_support(q):
        result=[]
        for x,y in zip(q[::2],q[1::2]):
            weight=max(0,min((y-300)/20,(336.8-y)/16.8,1))
            result.extend((x,y+hipdy*weight))
        return tuple(result)
    near_leg[6]=cuff_support(near_leg[6])
    near_leg[7]=cuff_support(near_leg[7])
    # B separates the common dark silhouette from the gray cuff opening.
    # Sourcey344..346 exposes the low ankle; A's whole gray return covered
    # it. The existing sole/ground contour is retained behind both surfaces.
    path(near_leg,'151321',INK,2.8)
    draw_near_ankle()
    near_surface=list(near_leg)
    near_surface[3]=(391,328,393,340.5,396,344.6)
    near_surface[4]=(400,346.6,410,347.4,416,344.6)
    near_surface[5]=(421.8+cuff_dx,343.6,425.3+cuff_dx,341.4,426.0+cuff_dx,336.8)
    path(near_surface,p.grad((389,285,418,326),['4a4857','393743','2c2c39']),None,0)
    near_clip(near_surface)
    path([390,287,(390,309,394,337,398,343),(401,346,409,347,414,344),
          (409,345,402,339,401,328),(398,311,399,299,401,291)],'292a38',None)
    p.c.restore()
    cuff_edge=[416,344.6,near_surface[5],near_surface[6]]
    _surface_reflection(p,near_surface,cuff_edge,3.8,'1c1a27',
        strength=.62,surface_profile=False,start_gain=False)
    _surface_reflection(p,near_surface,[396,344.6,near_surface[4]],1.6,'151321',
        strength=.85,surface_profile=False,start_gain=False)
    # Native softly layered paint follows one observed ridge. Its alpha
    # fades before the low ankle glint, retaining the source dark interruption.
    near_clip(near_surface)
    # The source top moves with the loaded shirt while the dark lower
    # interruption stays above the fixed ankle glint.  Length/placement
    # change on the same filled surface; the shirt still occludes it.
    # F fits the visible ridge distribution to the measured source
    # profiles.  Continuous load controls shift its upper peak right under
    # compression and slightly left while extended.  Filled contours,
    # the lower ankle/sole and the existing load/pose controls are unchanged.
    ridge_extend=min(0.,hipdy)
    ridge_compress=max(0.,hipdy)
    cuff_ridge=[423.0+cuff_dx+.15*ridge_extend+.20*ridge_compress,324.8+hipdy,
        (423.1+cuff_dx+.15*ridge_extend+.15*ridge_compress,328.8+.75*hipdy,
         423.1+cuff_dx+.05*ridge_extend+.10*ridge_compress,334.1+.18*hipdy,
         422.8+cuff_dx+.025*ridge_extend,337.2),
        (423.0+cuff_dx,339.5,422.3+cuff_dx,341.4,421.0+cuff_dx,343.1)]
    cr,cg,cb=at(frame,(8058,241/255,212/255,173/255),
        (8098,222/255,203/255,176/255),(8117,227/255,208/255,189/255))
    # Retain the source-coupled light length, then refine its onset and
    # shorter lower taper using the measured E/source profile differences.
    # Source onset is less saturated than its middle; its compressed
    # field is narrower and ends sooner.  These are material coordinates,
    # not per-frame visibility keys or changes to the supporting surface.
    ridge_delay=.15+.10*ridge_compress+.01875*ridge_extend
    ridge_tail=.60+.10*ridge_compress
    ridge_width=.75-.01*hipdy
    cuff_top=325+hipdy+ridge_delay
    cuff_bottom=343-ridge_tail
    cuff_peak=max(333.64,cuff_top+4.93)
    cuff_stops_world=[(cuff_top,0),(cuff_top+2.16,.38),
        (cuff_top+4.68,.87),(cuff_peak,.98),(336.88-ridge_tail,.85),
        (339.58-ridge_tail,.52),(341.56-ridge_tail,.15),(cuff_bottom,0)]
    for width,gain in ((4.6,.18),(2.7,.35),(1.65,.98)):
        stops=[]
        for y,a in cuff_stops_world:
            cool=max(0.,1.-(y-cuff_top)/4.8)**3
            stops.append(((y-cuff_top)/(cuff_bottom-cuff_top),
                (cr,cg+(cr*.94-cg)*cool,cb+(cr*.98-cb)*cool,a*gain)))
        line(cuff_ridge,p.grad((422,cuff_top,422,cuff_bottom),stops),width*ridge_width)
    p.c.restore()
    # Retain the old left/ground and upper ink; do not draw A's low
    # diagonal cuff stroke over the now-visible ankle surface again.
    line([*near_leg[:2],near_leg[2],near_leg[3],near_leg[4]],INK,2.8)
    line([*near_leg[6][-2:],near_leg[7],near_leg[8]],INK,2.8)
    line([399,342,(405,344),(412,343)],'171822',1.05)

    # One broad folded shirt front bridges the visible legs. A separately
    # outlined pelvis band is not present in the source; it created the R04
    # bag-like seam. Keep both trouser contours/contact positions above intact.
    warp_group='left'
    near_sleeve_current=posed(near_sleeve_outline,near_sleeve_early)
    # Geometry shared by the later neck, shoulder and front draw calls.
    bridge=_connected_neck_bridge(near_sleeve_current[3][-2:],(hx,hy,r))
    warp_group='junction'
    neck_front=posed([478,261,(484,262,486,267,483,274),(480,281,481,291,486,298),
          (491,305,497,309,505,306),(519,304,532,296,538,287),
          (540,282,544,277,547,273),(543,277,538,278,535,276),
          (536,270,539,265,542,259),(523,257,500,251,488,251),
          (484,254,480,258,478,261),'Z'],
         [475,233,(481,234,483,240,479,248),(477,255,478,265,484,272),
          (490,277,498,281,506,277),(514,275,522,272,526,267),
          (531,263,534,255,535,250),(532,253,524,253,521,251),
          (518,249,521,239,524,234),(511,235,491,227,484,224),
          (481,228,478,231,475,233),'Z'])
    # Replace the upper closing edge of the existing fill, rather than put
    # an unrelated patch across the opening. Its reverse cubic is exactly
    # the visible bridge contour, and the sleeve covers the shared start.
    c1x,c1y,c2x,c2y,ex,ey=bridge[2]
    neck_front[-3]=(*neck_front[-3][:4],ex,ey)
    neck_front[-2]=(c2x,c2y,c1x,c1y,*bridge[:2])
    neck_ink=posed([480,266,(483,268,484,270,483,274),(480,281,481,291,486,298),
          (491,305,497,309,505,306),(519,304,532,296,538,287)],
         early=[477,237,(480,239,481,242,479,248),(477,255,478,265,484,272),
          (490,277,498,281,506,277),(514,275,522,272,526,267)])
    warp_group='right'
    far_overlap=posed([543,270,(543,274,540,277,540,280),(540,284,542,287,546,288),
          (548,289,546,284,546,281),(545,277,547,274,548,272),
          (547,271,545,270,543,270),'Z'],
         [535,254,(533,257,533,260,531,263),(529,266,530,268,536,269),
          (541,270,541,267,539,264),(537,261,536,257,535,254),
          (535,254,535,254,535,254),'Z'])
    neck_front,far_overlap,shoulder_fold=_pose_owned_shoulder(
        neck_front,far_overlap,(hx,hy,r),head_motion_delta)
    shoulder_section=_shared_shoulder_section(neck_front,neck_ink,far_overlap)
    shoulder_section['pose_owned_fold']=shoulder_fold
    warp_group='torso'
    front_outline=[477,264,(484,270,494,286,510,294),(523,295,536,290,542,289),
          (542,296,536,301,527,305),(505,313,482,321,462,329),
          (450,334,439,334,428,326),(419,319,414,310,412,299),
          (417,281,450,270,477,264),'Z']
    front_early=[475,238,(478,254,486,274,505,276),(517,275,529,269,537,268),
          (543,272,541,278,532,284),(508,294,484,305,464,315),
          (456,321,449,323,441,321),(428,319,419,313,416,305),
          (408,291,432,267,475,238),'Z']
    front_current=posed(front_outline,front_early)
    if frame<8098:
        # The source warm return bounds the adjacent dark front surface.
        # Its former recessed contour made an unsupported triangular blue
        # opening. Change only this joining edge; lower body/controls stay.
        # The8098 row is an exact three-way subdivision of the original edge.
        edge=at(frame,
            (8058,409,296,413,280,417.5,269.5,
                  417,272,421,271.8,424,271.6,433,268.7,451,252,475,238),
            (8070,408,297,413,283,418,274.2,
                  418,276.5,423,276.7,426,276.5,436,274.1,451,259.4,475,246),
            (8077,408,297,412,286,418,279.5,
                  420,276.9,424,276.7,427,275.3,438,271.9,452,263.5,476,253),
            (8080,408,297,413,288,419,282.3,
                  424,279.4,429,278,435,276.7,444,272.8,456,268,476,257),
            (8087,409,297,415,288.8,423,284.8,
                  430,281.4,439,278.5,447,275.7,457,271.4,468,267,477,261),
            (8098,413.666667,293,418.444444,287.777778,425.074074,283.259259,
                  431.703704,278.740741,440.185185,274.925926,449.259259,271.740741,
                  458.333333,268.555556,468,266,477,264))
        edge_world=[]
        for i in range(0,len(edge),2):edge_world.extend(_world(frame,edge[i],edge[i+1]))
        edge_world[-2:]=front_current[:2]
        front_current=front_current[:8]+[tuple(edge_world[i:i+6]) for i in (0,6,12)]+['Z']
    garment_guide=_shared_garment_guides(near_sleeve_current,front_current,
                                         shoulder_section,far_trouser_outline)
    front_current=garment_guide['front_surface']
    # This dark return belongs behind the neck/front, on the same body
    # support. Drawing it later with the arm domain made an exposed bright
    # U survive the front's descent in R10E. The actual sleeve remains an
    # arm-domain surface and covers this shared section at its real edge.
    warp_group='junction'
    p.path(far_overlap,'111020',None)
    _section_warm_field(p,shoulder_section,'shoulder',shoulder_fold)
    warp_group='torso'
    # Source-visible underside return: the main front owns the common hem
    # and covers its upper edge. The return owns only its lower open stroke.
    p.path(garment_guide['hem_return_fill'],'303247',None)
    near_clip(garment_guide['hem_return_fill'])
    p.path(garment_guide['hem_return_band'],'111223',None)
    p.c.restore()
    p.path(garment_guide['hem_return_edge'],None,INK,2.0)
    p.path(front_current,
         grad((468,272,457,330),['646173','42465e','2d3446'],early=(469,242,454,321)),None)
    p.path(garment_guide['front_visible_ink'],None,INK,2.5)
    path([425,286,(418,294,418,310,425,321),(432,327,440,330,449,329),
          (434,326,429,317,429,306),(424,298,422,291,425,286)],'292d43',None,warp=True,
         early=[430,268,(421,275,416,289,418,301),(421,311,435,316,446,319),
          (430,315,426,309,425,299),(422,288,426,276,430,268)])
    # Actual8077..8087 source inspection: a warm glint remains at8077,
    # is very weak8078 and is absent from8079. No invented hidden return.
    return_gain=at(frame,(8058,1),(8070,.98),(8077,.83),(8078,.10),(8079,0),(8117,0))[0]
    if return_gain>0:
        return_ridge=_deform(_contour_keys(frame,[
            (8058,[419.5,272.2,(420.2,273.8,422.4,274,425.5,273.2),
                    (429.9,272,434.5,268.2,438.5,265)]),
            (8070,[420,277.1,(420.6,278.8,423.5,279.1,427.3,278.6),
                    (431.6,277.2,436,274,438.6,272.4)]),
            (8077,[422.4,277.1,(423.2,278,425.6,278.5,427.3,277.5),
                    (427.5,277.4,427.8,277.2,428,277.1)]),
            (8079,[423,277.7,(424,278.6,425.8,279,427.6,278.2),
                    (427.8,278,428,277.8,428.2,277.7)])]),
                lambda x,y:_world(frame,x,y))
        return_width=at(frame,(8058,3.8),(8070,4),(8077,2.7),(8079,2))[0]
        _surface_reflection(p,front_current,return_ridge,return_width,'ffd8a3',
                            strength=return_gain,surface_profile=False,start_gain=True)
    # All force marks now use the actual posed cuff/hem guide that also
    # owns the underside return. The same front surface clips every mark;
    # no separate per-frame fold translation can detach from the cloth.
    near_clip(front_current)
    force=garment_guide['force_crease']
    p.path(force,None,p.grad((*force[:2],*force[2][-2:]),
         [(0,'292e4400'),(.25,'292e446e'),(.70,'292e44a4'),(1,'292e4400')]),1.15)
    for mark in garment_guide['tension_marks']:
        p.path(mark['path'],None,'292d43bc',mark['width'])
    p.c.restore()

    # Observed U-shaped front below the head. Its exact anatomical label is
    # uncertain; the source outline, contact and occlusion are the evidence.
    # R06's small isolated neck oval ended too high. The source front reaches
    # y278 at 8058 and about y306 at 8098, then joins a shaded shoulder fold.
    warp_group='junction'
    p.path(neck_front,grad((492,270,527,302),['44475e','55596f','777384'],
           early=(489,242,519,274)),None)
    p.path(bridge,None,INK,2.4)
    bridge_rim=_deform(bridge,lambda x,y:(x,y+1.75))
    p.path(bridge_rim,None,'e7cdab50',3.6)
    p.path(bridge_rim,None,'e7cdab',1.9)
    # The neck and hanging cloth inherit one actual cuff junction. Their
    # hidden closure/caps are not separate black loops behind the sleeve.
    warp_group='left'
    hanging_U=posed([471,264,(478,268,480,271,478,277),(476,286,473,291,466,292),
          (459,293,453,287,454,282),(459,279,462,272,464,266),
          (467,266,469,265,471,264),'Z'],
         early=[468,239,(474,240,477,243,474,250),(472,261,470,265,464,265),
          (458,266,454,263,454,257),(458,254,461,246,462,240),
          (465,241,466,240,468,239),'Z'])
    cuff_ownership=_owned_cuff_neck_contours(near_sleeve_current,neck_ink,hanging_U)
    warp_group='junction'
    p.path(cuff_ownership['neck_ink'],None,INK,2.1)
    # Two short folds remain visible in the relaxed front. The extra long
    # strain branches appear in the exact source at8070, persist through8115,
    # and disappear at8116. This changes surface marks, not the body motion.
    strained=8070<=frame<=8115
    fold_color='2c3048' if strained else '3b3d53'
    fold_left=[496,289,(500,289.7,504,292,508,293.5)]
    fold_left_early=[491.8,260.5,(497,261.2,502,264.5,506.4,266.0)]
    fold_right=[519,293,(523,290,527,286,531,284)]
    fold_right_early=[513.5,266,(518,263,523,258,528,255.5)]
    line(fold_left,'30364d30',3.5,True,early=fold_left_early)
    line(fold_left,fold_color,1.5,True,early=fold_left_early)
    line(fold_right,'30364d30',3.5,True,early=fold_right_early)
    line(fold_right,fold_color,1.5,True,early=fold_right_early)
    if strained:
        # Early targets are interpolation controls for the observed8070+
        # branch, not a claim of a visible crease in the hidden8058 state.
        long_fold=[509.5,273.5,(509.5,280,506.7,288.5,508,293.5)]
        long_early=[503.916,239.271,(504.031,244.494,500.284,257.228,506.4,266.0)]
        line(long_fold,grad((509.5,273.5,508,293.5),
             [(0,'242a4000'),(.18,'242a4050'),(.8,'242a4068'),
              (1,'30364c38')],early=(503.916,239.271,506.4,266.0)),
             4.5,True,early=long_early)
        line(long_fold,grad((509.5,273.5,508,293.5),
             [(0,'25283f00'),(.15,'25283fa0'),(.45,'20253df0'),
              (.8,'242a42ee'),(1,'30364cb0')],
             early=(503.916,239.271,506.4,266.0)),1.85,True,early=long_early)
        right_branch=[528,279,(527,284,524,290,519,293)]
        right_early=[519.697,251.469,(518.647,257.613,515.417,262.621,513.5,266.0)]
        line(right_branch,'252b4140',4.0,True,early=right_early)
        line(right_branch,'2e324ac9',1.5,True,early=right_early)
    # The warm rim turns from below the head into the shoulder. Its source
    # path is an inward turn, not a straight segment closing a neck capsule.
    # The highlight follows the existing inward neck boundary. Clipping
    # assigns its visible half to that surface instead of a floating arc.
    _section_warm_field(p,shoulder_section,'neck',shoulder_fold)

    # Loose U-shaped cloth below the loaded sleeve, observed in both exact
    # source poses. Draw before the arm/cuff so its upper part is occluded.
    warp_group='left'
    p.path(cuff_ownership['U_fill'],
         grad((465,266,465,292),['86818c','777584','686c80'],early=(467,240,464,265)),None)
    p.path(cuff_ownership['U_ink'],None,INK,2.0)

    # The far sleeve still owns the occluding edge. Its shared dark return
    # was drawn once behind the front/neck above, with the body support.
    warp_group='right'

    # The far sleeve has a rounded lit upper plane and a bent lower fold.
    # Retain its shared shoulder start and the established overlap surfaces;
    # only the source-visible outer/lower contour is stroked.
    far_outline=[547,273,(549,268.0,556,268.5,562,275.5),
          (571,282,580,291,585,298),(589,303,589,308,584,311.5),
          (575,312.5,562,306.2,553,300.5),(548,297,544,292,542,288.5)]
    far_early=[535,250,(539,245,547,243,556,247),
          (566,252,578,261.7,587.8,270),(594.1,275,596.4,283.6,590.2,287.8),
          (581.1,291,565.9,288.8,553.8,284.6),(546.9,282,541.1,278.8,540,273)]
    path(far_outline+[(544,288.5,547,285,546,281),(545,278,546,275,547,273),'Z'],
         grad((546,282,582,297),['7b798d','c9bec4','b8a7af'],early=(539,264,580,266)),None,warp=True,
         early=far_early+[(541,270,540,269,538,267),(540,262,536,256,535,250),'Z'])
    # The alpha ramp runs across the shadow leading edge, not along the
    # sleeve. Its zero-alpha edge removes the hard cut seen in actual065c.
    # This local material refinement leaves the shared shoulder unchanged.
    path([546.5,283,(552,287,564,292,574,298),(579,301,584,301,586,302),
          (587,306,583,309,577,310),(565,307,552,302,545,293),'Z'],
         grad((546.5,283,541.8,292.75),
              [(0,'625f7600'),(.15,'625f7612'),(.45,'6b627965'),
               (.8,'71637baa'),(1,'71637bb8')],early=(541,271,538.5,284.3)),None,warp=True,
         early=[541,271,(550,272.5,562,275,578,278),(586,277,592,279,594,281),
          (593,286,585,289,579,289),(563,287,548,282,542,276),'Z'])
    line(far_outline,INK,2.6,True,early=far_early)
    sleeve_rim=[550,270,(556,270.5,562,274,568,280),(574,286,579,290,583,296)]
    sleeve_rim_early=[539,247,(546,244.5,555,247,562,251.5),
                      (574,258,584,267,590,274)]
    line(sleeve_rim,'e2c8ab42',4.1,True,early=sleeve_rim_early)
    line(sleeve_rim,'f1d8b2',2.35,True,early=sleeve_rim_early)
    line([544,275,(551,276,560,279,568,281)],'211d31',1.95,True,
         early=[539,266,(550,264,565,262,576,264.5)])
    bent_fold=[550,290,(556,294,563,297,570,299),(565,297,562,294,560,291)]
    bent_fold_early=[550,277,(557,280.5,566,282,578,278),
                    (573,275,568,271,564,268)]
    line(bent_fold,'675b753e',3.8,True,early=bent_fold_early)
    line(bent_fold,'746879',1.45,True,early=bent_fold_early)

    # Loaded near hand / forearm, with explicit knuckle and finger lines.
    warp_group='left'
    # Source-specific hand cap and angular lower block. The upper forearm
    # and motion controls stay fixed. The observed lower return below is
    # authored at intermediate poses so the wrist band meets its surface.
    hand_outline=[388.2,262.9,(389.8,260.8,391.8,259.3,394.0,259.5),
          (395.5,257.9),(398.0,258.0,401.0,262.0,404,267),
          (412,270,425,262,436,259),(441,257,446,257,449,260),
          (454,266,454,274,450,278),(439,282,425,286,411,288),
          (404,290,400,286,399,283),(393.0,284.7),
          (390.5,281.6,387.6,276.6,386.4,272.2),
          (385.9,268.4,386.9,265.4,388.2,262.9),'Z']
    hand_early=[386.25,269.75,(387.7,267.7,389.0,266.1,389.9,265.8),
          (396.6,265.7),(398.2,266.2,399.0,270.8,402.25,274.75),
          (399,268,399.5,252,407,247),(418,242,432,236,443,234.5),
          (448,238,451,248,447,254),(437,256,427,257,420,260),
          (416,268,408,286,397.25,290.75),(390.3,287.6),
          (386.6,284.5,384.5,279.4,384.0,275.7),
          (384.1,273.7,385.2,271.5,386.25,269.75),'Z']
    hand_current=_deform(hand_outline,upper)
    if early_weight>0:
        hand_current=_keyshape_delta(hand_current,
            _deform(hand_outline,initial_upper),
            _deform(hand_early,lambda x,y:_world(8058,x,y)),early_weight)
    if frame<8098:
        # Source-visible lower-edge landmarks constrain these fitted cubics.
        # Rows: lower elbow return under the cuff, first lower cubic, second
        # lower cubic. This is a projected contour, not an anatomical joint.
        # The two controls before the cuff endpoint remain exactly as before.
        # At8087 chalk hides part of the lower hand; retain its old controls.
        lower=at(frame,
            (8058,447,254,437,256,427,257,420,260,
                  416,270,408,288,397.25,290.75),
            (8070,446.772,264.6,436.544,267.1236,425.334,265.3504,
                  422.3,267.6,418.7,275.022,407.8,288.0255,397.039,287.6),
            (8074,446.73,267.6,436.46,270.3047,425.025,269.4691,
                  423.2,270.4,419.5,280.4653,407,281.1858,397,286.4),
            (8077,446.935,270.5,436.6,271.8088,424.928,274.5629,
                  423,273.3,419.7,285.5582,407,278.5501,397.101,286.6),
            (8080,447.402,273,436.919,275.3008,424.707,275.3833,
                  423,277.8,419.7,285.5782,407.5,280.9712,397.332,284.808),
            (8087,448.249,280.7,437.498,283.5201,424.306,281.7796,
                  417,287.8,405.225,285.895,400.505,285.855,397.75,284.25),
            (8098,450,278,439,282,425,286,411,288,
                  404,290,400,286,399,283))
        lower_world=[]
        for i in range(0,len(lower),2):
            lower_world.extend(_world(frame,lower[i],lower[i+1]))
        hand_current[7]=(*hand_current[7][:4],*lower_world[:2])
        hand_current[8]=tuple(lower_world[2:8])
        hand_current[9]=tuple(lower_world[8:14])
    # F: source8082/84 has a lower gray-to-ink boundary at x414..418,
    # not merely a darker material. Correct the existing return's controls
    # and its shared start, preserving cuff and wrist endpoints. The narrow
    # temporal bulge is measured within the actual turn, not an extra patch.
    lower_turn=at(frame,(8058,0,0,0,0,0),(8080,0,0,0,0,0),
        (8082,0,-2.819825,6.401772,3.101633,-4.300809),
        (8084,1.6,1.539359,1.871619,.127347,-2.726140),
        (8086,0,0,0,0,0),(8117,0,0,0,0,0))
    if any(lower_turn):
        scale=wide_camera(frame)[2]/960
        q8=hand_current[8];q9=hand_current[9]
        hand_current[8]=(*q8[:5],q8[5]+lower_turn[0]*scale)
        hand_current[9]=(q9[0]+lower_turn[1]*scale,q9[1]+lower_turn[2]*scale,
            q9[2]+lower_turn[3]*scale,q9[3]+lower_turn[4]*scale,*q9[4:])
    # The same actual frames reveal a shallow, prematurely flattened upper
    # contour. Merely moving the light into that wrong gray area would hide
    # the error. Correct the wrist return and two upper cubics, keeping the
    # hand/shoulder controls and the covered cuff endpoint unchanged.
    upper_edge=at(frame,
        (8058,400.5,269.2,399,264,400.2,254.2,407.8,248.8,
              411.5,245.55569,433.5,230.30707,443,234.5),
        (8070,403.7,266.4,405,261,409,255.6,415,251.5,
              424.5,247.37437,436,237.38181,443.7947,242.3346),
        (8077,405,264.5,406,261,410.5,259,416,256.75,
              425,254.41674,437,245.74166,444.3167,245.2945),
        (8087,404.5,262,408,262.8,413.5,268.3,420,266.5,
              430,261.53621,439,256.64215,446.7153,254.9484),
        (8098,405,263,410,272.2,416,273,420,270.5,
              430,267.81382,440,260.64455,449,260),
        (8117,404.2,268.2,410.8,277.8,416.8,278.2,420,275.25,
              430,272.02814,441,262.6011,450.3491,265.1317))
    upper_world=[]
    for i in range(0,len(upper_edge),2):
        upper_world.extend(arm_world(upper_edge[i],upper_edge[i+1]))
    upper_world[-2:]=hand_current[6][-2:]
    hand_current[4]=(*hand_current[4][:4],*upper_world[:2])
    hand_current[5]=tuple(upper_world[2:8])
    hand_current[6]=tuple(upper_world[8:14])
    # Actual C/source dark-edge probes show missing lower forearm area at
    # 8058/8098/8117. Move only these two cubic control-Y values. Both
    # endpoints, the following wrist return and every motion control stay.
    # Numbers are screen-space control offsets, not joint displacement.
    lower_sag=at(frame,(8058,4.49018,1.11214),(8070,0,0),
        (8077,0,0),(8087,0,0),(8098,6.07418,4.17097),
        (8117,4.91250,2.64965))
    lower_scale=wide_camera(frame)[2]/960
    q8=hand_current[8]
    hand_current[8]=(q8[0],q8[1]+lower_sag[0]*lower_scale,
        q8[2],q8[3]+lower_sag[1]*lower_scale,q8[4],q8[5])
    # Actual source medians show a gray face, not the old pale gold field
    # plus an opaque diagonal9d94a6 polygon. Pose-keyed material coordinates
    # follow the existing arm response; they do not change its silhouette.
    face_xy=at(frame,(8058,440,245,403,276),(8070,438,247,411,277),
        (8077,438,250,412,281),(8087,428,262,435,285),
        (8098,428,267,435,290),(8117,428,273,435,296))
    face_rgb=at(frame,(8058,180,170,172,128,123,140),
        (8070,183,174,174,144,136,151),(8077,184,174,169,144,135,151),
        (8087,184,174,176,155,147,162),(8098,187,176,176,158,150,164),
        (8117,182,173,176,162,154,164))
    face_gradient=p.grad((*arm_world(*face_xy[:2]),*arm_world(*face_xy[2:])),
        [tuple(v/255 for v in face_rgb[:3]),tuple(v/255 for v in face_rgb[3:])])
    p.path(hand_current,face_gradient,None,0)
    lower_edge=[*hand_current[7][-2:],hand_current[8],hand_current[9]]
    # These existing native scalar fields are evaluated only on the filled
    # surface. There are no overlapping offset ribbons or out-of-fill strokes.
    _surface_reflection(p,hand_current,lower_edge,4.2,'655e73',strength=.34,
                        surface_profile=False,start_gain=False)
    # The source has a second soft gray plane just above the ink return,
    # separated from the main crease by a lighter narrow transition. Its
    # guide is an inset of the actual lower cubic, restricted to this fill;
    # it never paints missing area or an independent shadow polygon.
    plane_offset,plane_width,plane_gain=at(frame,
        (8058,3.1,3.0,.72),(8070,2.6,4.8,.95),
        (8077,3.2,4.2,.88),(8087,2.5,4.8,.93),
        (8098,2.6,4.8,.82),(8117,2.6,4.8,.82))
    lower_plane=[*hand_current[7][-2:],hand_current[8]]
    lower_plane=_deform(lower_plane,
        lambda x,y:(x,y-plane_offset*lower_scale))
    _surface_reflection(p,hand_current,lower_plane,plane_width*lower_scale,
        '61586d',strength=plane_gain,surface_profile=False,start_gain=False)
    forearm_crease=arm_shape([
        (8058,[425.1,253.4,(430,252.5,434.5,250.5,437.8,248)]),
        (8070,[425.4,261.2,(430,260.4,434.5,258.4,438.2,255.4)]),
        (8077,[426.4,266.7,(432,265.5,436.2,263.8,439.8,261.5)]),
        (8087,[425.8,277.6,(432,276.3,438.1,273.5,441,271.3)]),
        (8098,[426.1,282.3,(431.6,281.1,437.6,278.8,441.8,275.8)]),
        (8117,[425.2,287.1,(431.7,285.9,437.4,283.7,440.4,280.8)])])
    # C's actual gray minimum is about one design pixel above the source
    # minimum. Correct material coordinates before deepening it; merely
    # increasing opacity at the old position would darken the wrong row.
    crease_dy=at(frame,(8058,1.0),(8070,.7),(8077,1.25),
                 (8087,1.0),(8098,1.2),(8117,1.0))[0]
    forearm_crease=_deform(forearm_crease,
        lambda x,y:(x,y+crease_dy*lower_scale))
    crease_gain=at(frame,(8058,.82),(8070,.84),(8077,.85),
                    (8087,.84),(8098,.82),(8117,.86))[0]
    _surface_reflection(p,hand_current,forearm_crease,2.8*lower_scale,'5c526b',
                        strength=crease_gain,surface_profile=False,start_gain=True)
    elbow_crease_gain=at(frame,(8058,.86),(8070,.84),(8074,.40),(8077,0),(8117,0))[0]
    if elbow_crease_gain>0:
        elbow_crease=arm_shape([
            (8058,[418.2,254.7,(419.5,256.2,420.8,258,422.4,258.8)]),
            (8070,[418.8,262,(420.2,264,421.2,265.5,423,266.4)]),
            (8077,[421.7,271.8,(422.1,272.4,422.7,273.1,423.3,273.3)])])
        _surface_reflection(p,hand_current,elbow_crease,1.9,'302a40',
            strength=elbow_crease_gain,surface_profile=False,start_gain=False)
    # Only source-visible warm ridges are included. The old generic line
    # crossed the wrist notch in early poses where no such light is observed.
    forearm_rim=arm_shape([
        (8058,[408,251.5,(411,248,417,246,424,242.5),(430,239.5,435,236,439,234.5)]),
        (8070,[415,254.1,(421,251,429,247.3,434,244.8),(438,243,440,241.5,442,240.8)]),
        (8077,[411.5,261.5,(419,260,428,255,433,252.7),(437,250.8,439,249.4,441,248)]),
        (8087,[405.5,265.5,(411,269,417,270.5,423,268.3),(430,265.1,437,261.2,443,258.3)]),
        (8098,[408,269.5,(412,273.6,416,275.6,422,274.1),(429,270.5,437,267,443,264.1)]),
        (8117,[407,274.5,(411.5,279.8,416,280.4,422,278.3),(429,274.2,436.6,271.3,443,267.5)])])
    _surface_reflection(p,hand_current,forearm_rim,3.2,'f0d2a6',strength=.95,
                        surface_profile=False,start_gain=True)
    # Ink is drawn once after the surface fields, retaining a dark outer edge.
    p.path(hand_current,None,INK,2.3)
    # The reviewed hand-only light remains inset inside its knuckle silhouette.
    hand_rim=[388.8,265.2,(391.0,263.5,392.4,264.0,394.8,261.4),
              (396.5,260.0,398.6,261.6,400,263)]
    hand_rim_early=[386.4,275.5,(389.1,274.3,389.2,268.8,392.0,268.8),
                    (394.7,268.9,397.0,270.0,398.25,270.75)]
    line(hand_rim,'dfc4a64d',3.7,True,early=hand_rim_early)
    line(hand_rim,'e9d1b1',1.8,True,early=hand_rim_early)

    # Internal folded marks receive their own observed8058 target, matching
    # the outer hand's pose correction rather than only its generic arm warp.
    middle_fingers=posed([391.3,263.8,(392.6,264.8,394.0,268.5,396.2,270.7),
          (398.6,272.4),(397.3,275.0),
          (394.1,273.2,391.9,269.4,390.3,266.1)],
         early=[388.8,275.5,(389.8,276.8,391.2,279.0,392.6,280.1),
          (394.1,281.1),(393.0,282.7),
          (390.7,281.8,388.8,279.7,387.4,277.1)])
    # Retain E's corrected outside crease through the mid-shot turn. F
    # brings all three internal strokes into that same wrist coordinate
    # system; late source poses retain this correction instead of reverting
    # to D's narrow, left-shifted marks. This is visible projected ink only.
    outer_finger=posed([396.1,262.8,(398.0,264.0,400.0,267.3,401.5,270.0),
          (400.4,272.2)],
         early=[391.6,271.6,(393.1,272.9,396.0,275.1,397.0,276.7),
          (395.7,279.2)])
    inner_finger=posed([387.8,267.5,(389.0,271.3,390.9,275.6,393.9,277.2),
          (395.8,276.4)],
         early=[386.3,277.4,(387.8,280.5,390.0,283.2,392.6,284.6),
          (393.6,282.8)])
    # One existing folded return joins the common finger controls. No new
    # bridging line or inferred hidden finger geometry is introduced.
    folded_return=posed([397.5,275.0,(400.0,274.6),(401.5,271.5),(403.0,270.2)],
         early=[393.0,281.7,(395.0,279.9),(396.0,277.7),(397.2,275.8)])

    # Visible hand/forearm surface boundary, measured in the source screen.
    # Its oblique8058/8077 band rotates nearly vertical at8082; explicit
    # source8078..8086 keys retain that turn rather than a visibility switch.
    # The lower late endpoint is where chalk occludes it, not hidden anatomy.
    sx,sy,txw,tyw,ex,ey=at(frame,
        (8058,400.5,269.0,398.8,273.7,410.0,280.0),
        (8070,403.0,267.0,400.5,273.0,410.4,280.6),
        (8074,403.7,266.4,400.7,271.6,409.2,280.7),
        (8077,404.0,266.7,401.0,271.4,408.5,281.5),
        (8078,404.0,266.7,401.0,271.5,407.8,281.3),
        (8079,404.2,266.8,401.2,271.5,407.4,281.3),
        (8080,404.4,267.0,401.5,271.6,406.8,281.0),
        (8081,404.7,267.6,401.7,271.6,406.5,280.6),
        (8082,405.3,268.5,402.9,272.0,404.8,279.8),
        (8083,405.7,269.1,403.2,271.8,404.4,279.3),
        (8084,407.0,269.7,405.1,272.4,406.7,280.8),
        (8085,407.5,270.0,405.3,272.5,406.5,280.3),
        (8086,407.0,269.9,405.1,272.5,406.0,279.0),
        (8087,406.5,271.4,405.1,272.2,405.8,279.5),
        (8098,407.8,272.5,406.4,273.3,405.8,279.5),
        (8117,407.0,277.6,405.6,278.6,404.8,285.7))
    cap_mix=at(frame,(8058,0),(8081,0),(8087,1),(8117,1))[0]
    wrist_band=[sx,sy,(sx-.35-.25*cap_mix,sy+.75-.55*cap_mix,
        txw-.25+.35*cap_mix,tyw-1.3+.75*cap_mix,txw,tyw),
        (txw+(ex-txw)*.2,tyw+(ey-tyw)*.25,
         txw+(ex-txw)*.75,tyw+(ey-tyw)*.85,ex,ey)]
    def wrist_world(x,y):
        # Use the existing independently responding fist/forearm load,
        # without altering either joint trajectory or the planted contacts.
        bend=max(0,min(1,(x-406)/55))
        return _world(frame,x,y+load['near_fist_y']*(1-bend)
                      +load['near_shoulder_y']*bend)
    wrist_band=_deform(wrist_band,wrist_world)
    wrist_scale=wide_camera(frame)[2]/960
    wrist_width=at(frame,(8058,2.7),(8077,2.6),(8083,2.4),
                   (8098,2.9),(8117,2.8))[0]*wrist_scale
    join_weight=at(frame,(8058,0),(8077,0),(8081,1),(8086,1),
                   (8098,0),(8117,0))[0]
    finger_weight=at(frame,(8058,0),(8077,0),(8081,1),(8117,1))[0]
    if finger_weight>0:
        # Existing E outer-crease controls remain exact at8081/82/84/86.
        # Source8098/8117 also needs the wider curved finger edge, but its
        # gray gap before the mature wrist band must remain visible.
        offsets=_contour_keys(frame,[
          (8077,[-5.2,-6.3,(-2.9,-5.5,.4,-3.4,-.1,-1.2),(-1.1,.8)]),
          (8081,[-7.7,-8.6,(-5.1,-7.4,-.5,-5.2,-.7,-3.8),(-1.9,-1.5)]),
          (8082,[-7.8,-8.5,(-5.0,-7.5,-1.2,-5.5,-1.6,-3.0),(-2.4,-1.2)]),
          (8084,[-7.8,-9.4,(-5.0,-8.0,-.8,-5.5,-1.2,-3.3),(-2.5,-1.0)]),
          (8086,[-7.6,-9.0,(-5.2,-7.4,-1.0,-5.0,-1.1,-2.8),(-2.4,-1.0)]),
          (8098,[-9.0,-10.1,(-6.0,-9.3,-1.9,-6.6,-2.2,-3.9),(-3.7,-1.0)]),
          (8117,[-9.2,-10.2,(-6.2,-9.4,-2.1,-6.7,-2.4,-4.0),(-3.9,-1.1)])])
        outer_target=_deform(offsets,lambda x,y:wrist_world(txw+x,tyw+y))
        # Source-visible centerlines constrained by the dark runs at rows
        # 265..277 (and late270..282). Coordinates are offsets from txw/tyw;
        # they share the independently responding near-fist load.
        middle_offsets=_contour_keys(frame,[
          (8077,[-8.1, -5.8, (-7.3, -3.2, -4.9, -0.1, -2.2, 2.5), (-3.35, 3.85), (-4.5, 5.2), (-7, 2.9, -9.7, -0.8, -11.3, -4.0)]),
          (8080,[-8.0, -7.1, (-7.2, -4.1, -4.5, -0.6, -1.9, 1.4), (-3.2, 2.7), (-4.5, 4.0), (-7.2, 1.6, -9.9, -1.8, -11.7, -5.2)]),
          (8082,[-9.4, -8.1, (-8.8, -5.2, -5.2, -1.7, -3.6, 0.1), (-4.95, 1.55), (-6.3, 3), (-8.5, 1.1, -11.7, -3.2, -13.1, -6.9)]),
          (8084,[-8.3, -8.6, (-8.0, -5.9, -4.9, -2.3, -2.8, -0.2), (-4.2, 1.2), (-5.6, 2.6), (-8.3, 0.6, -11.4, -3.6, -12.5, -7.3)]),
          (8086,[-8.5, -8.8, (-8.1, -6.0, -5.2, -2.4, -3.0, -0.4), (-4.45, 1.05), (-5.9, 2.5), (-8.5, 0.4, -11.5, -3.8, -12.7, -7.6)]),
          (8098,[-9.7, -9.6, (-9.0, -6.6, -5.9, -3.2, -3.8, -1.0), (-5.35, 0.35), (-6.9, 1.7), (-9.5, -0.2, -12.7, -4.8, -13.9, -8.9)]),
          (8117,[-9.9, -9.7, (-9.2, -6.7, -6.1, -3.3, -4.0, -1.1), (-5.55, 0.25), (-7.1, 1.6), (-9.7, -0.3, -12.9, -4.9, -14.1, -9.0)])])
        inner_offsets=_contour_keys(frame,[
          (8077,[-13.6, -0.4, (-11.3, 1.6, -9.9, 6.1, -6.6, 7.6), (-4.5, 5.2)]),
          (8080,[-13.4, -1.6, (-11.8, 0.6, -10.5, 5.3, -7.4, 6.7), (-4.5, 4.0)]),
          (8082,[-14.2, -2.8, (-13.3, -0.7, -12.0, 3.0, -9.4, 5.5), (-6.3, 3)]),
          (8084,[-13.8, -3.3, (-12.9, -1.0, -11.4, 2.8, -9.0, 5.1), (-5.6, 2.6)]),
          (8086,[-14.2, -3.7, (-13.3, -1.4, -11.7, 2.5, -9.3, 4.7), (-5.9, 2.5)]),
          (8098,[-15.6, -4.5, (-14.5, -2.1, -12.8, 2.0, -10.3, 4.3), (-6.9, 1.7)]),
          (8117,[-15.8, -4.6, (-14.7, -2.2, -13.0, 1.9, -10.5, 4.2), (-7.1, 1.6)])])
        middle_target=_deform(middle_offsets,lambda x,y:wrist_world(txw+x,tyw+y))
        inner_target=_deform(inner_offsets,lambda x,y:wrist_world(txw+x,tyw+y))
        # Shared diagonal return: the lower finger junction, the end of the
        # middle U and E's outside end are single common controls. At late
        # poses the source has a small gray gap before the separate cap.
        inner_target[-1]=middle_target[4]
        outer_end=outer_target[-1]
        wrist_join=wrist_world(txw-.35,tyw-.65)
        return_end=tuple(outer_end[i]+join_weight*(wrist_join[i]-outer_end[i]) for i in (0,1))
        return_target=[*middle_target[4],middle_target[2][-2:],outer_end,return_end]
        middle_fingers=_keyshape_delta(middle_fingers,middle_fingers,middle_target,finger_weight)
        inner_finger=_keyshape_delta(inner_finger,inner_finger,inner_target,finger_weight)
        outer_finger=_keyshape_delta(outer_finger,outer_finger,outer_target,finger_weight)
        folded_return=_keyshape_delta(folded_return,folded_return,return_target,finger_weight)
    # Preserve the original emission order, ink widths and materials.
    line(middle_fingers,'292638',1.35)
    line(outer_finger,'292638',1.3)
    line(inner_finger,'292638',1.4)
    line(folded_return,'302a3d',1.25)
    if cap_mix==0:
        line(wrist_band,'18132270',wrist_width+.75*wrist_scale)
        line(wrist_band,INK,wrist_width)
    else:
        # Retain C's shortened thin turn and the unchanged source shaft.
        # Actual C over-faded this small cap; restore its ink darkness
        # without the old wide/high projecting geometry or broad halo.
        turn=[*wrist_band[:2],wrist_band[2]]
        shaft=[*wrist_band[2][-2:],wrist_band[3]]
        line(shaft,'18132270',wrist_width+.75*wrist_scale)
        line(shaft,INK,wrist_width)
        if cap_mix<1:
            line(turn,(24/255,19/255,34/255,.44*(1-cap_mix)),wrist_width+.75*wrist_scale)
            line(turn,(9/255,8/255,23/255,1-cap_mix),wrist_width)
        line(turn,(30/255,24/255,39/255,.98*cap_mix),1.4*wrist_scale)

    # Near short sleeve, deliberately layered over the arm at its correct seam.
    p.path(near_sleeve_current,
         grad((448,256,467,279),['8a8388','706d78','565a6e'],early=(447,231,462,254)),INK,2.2)
    # Keep the cuff silhouette/arm seam, but inset the warm ridge. In the
    # source it follows a dark rolled edge; it does not paint over that edge.
    cuff_rim=[443,263,(448,261,454,260,460,259),(465,256.5,467,260,472,260.5)]
    cuff_rim_early=[442,233.2,(448,231.8,452,230.6,456,230.5),
                    (461,229.8,464,234,469,235.2)]
    cuff_shadow=_deform(cuff_rim,lambda x,y:(x,y+2.35))
    cuff_shadow_early=_deform(cuff_rim_early,lambda x,y:(x,y+2.35))
    line(cuff_shadow,'34273736',5.0,True,early=cuff_shadow_early)
    line(cuff_shadow,'352b3b74',2.8,True,early=cuff_shadow_early)
    line(cuff_rim,'d9b99145',4.2,True,early=cuff_rim_early)
    line(cuff_rim,'f0d6b5',2.1,True,early=cuff_rim_early)
    line([442,259,(447,266,447,277,445,280)],'3f3a4d',1.5,True,
         early=[441,234,(448,238,450,248,447,253)])

    draw_head(p,hx,hy,r,source_frame=frame)
