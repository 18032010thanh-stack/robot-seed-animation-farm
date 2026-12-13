"""One native, rest-space thumb loft repair on the preserved R06 hand cage.

The existing 58 bones, all skin weights, polygon indices and eight palm-port
vertices are retained. Only the newly appended thumb-ring/tip coordinates
change. This uses a monotone port correspondence, a smooth bone-led spine
and transported cross-sections; it never reads a camera, image or frame.
"""
import math
from collections import defaultdict
from mathutils import Vector,Matrix

VERSION='R06_PRIVATE_THUMB_PORT_TRANSPORT_LOFT_1'

def _unit(v):
    v=Vector(v)
    if v.length<1e-9:raise ValueError('Degenerate thumb loft direction')
    return v.normalized()

def _frame(axis,preferred):
    y=_unit(axis);x=Vector(preferred)-y*Vector(preferred).dot(y);x=_unit(x);z=_unit(x.cross(y))
    return Matrix(((x.x,y.x,z.x),(x.y,y.y,z.y),(x.z,y.z,z.z)))

def _ease(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)

def _hermite(a,b,ta,tb,t):
    length=(b-a).length;m0=ta*length;m1=tb*length
    p=a*(2*t**3-3*t*t+1)+m0*(t**3-2*t*t+t)+b*(-2*t**3+3*t*t)+m1*(t**3-t*t)
    d=a*(6*t*t-6*t)+m0*(3*t*t-4*t+1)+b*(-6*t*t+6*t)+m1*(3*t*t-2*t)
    d2=a*(12*t-6)+m0*(6*t-4)+b*(-12*t+6)+m1*(6*t-2)
    return p,d,d2

def _layers(obj):
    names=list(obj['gravity_surface_region_names']);attribute=obj.data.attributes['gravity_surface_region']
    thumb=[];nonthumb=set()
    for polygon in obj.data.polygons:
        role=names[attribute.data[polygon.index].value]
        if role.startswith('thumb'):thumb.append(polygon)
        else:nonthumb.update(polygon.vertices)
    allthumb={i for p in thumb for i in p.vertices};portset=allthumb.intersection(nonthumb)
    if len(portset)!=8:raise ValueError('Expected exactly the preserved eight-vertex thumb port')
    adjacent=defaultdict(set)
    for p in thumb:
        ids=list(p.vertices)
        for a,b in zip(ids,ids[1:]+ids[:1]):
            if a in portset and b in portset:adjacent[a].add(b);adjacent[b].add(a)
    if any(len(adjacent[i])!=2 for i in portset):raise ValueError('Thumb port is not one simple closed cycle')
    first=min(portset);port=[first,sorted(adjacent[first])[0]]
    while len(port)<8:
        following=adjacent[port[-1]]-{port[-2]}
        value=next(iter(following))
        if value in port:raise ValueError('Repeated thumb port vertex')
        port.append(value)
    if first not in adjacent[port[-1]]:raise ValueError('Open thumb port')
    rings=[port];used_faces=set()
    for _ in range(15):
        oldset=set(rings[-1]);mapping=defaultdict(set);selected=[]
        for p in thumb:
            if p.index in used_faces:continue
            ids=list(p.vertices)
            if len(oldset.intersection(ids))!=2:continue
            selected.append(p.index)
            for a,b in zip(ids,ids[1:]+ids[:1]):
                if a in oldset and b not in oldset:mapping[a].add(b)
                if b in oldset and a not in oldset:mapping[b].add(a)
        if len(selected)!=8 or any(len(mapping[i])!=1 for i in oldset):
            raise ValueError('Thumb mesh does not have the expected fixed 15-ring loft topology')
        following=[next(iter(mapping[i])) for i in rings[-1]]
        if len(set(following))!=8:raise ValueError('Nonbijective thumb ring correspondence')
        rings.append(following);used_faces.update(selected)
    tip=allthumb-set().union(*(set(r) for r in rings))
    if len(tip)!=1:raise ValueError('Expected one preserved thumb tip centre')
    return rings,next(iter(tip))

def repair_existing_thumb(obj,rig,hand_basis):
    suffix=obj.name.rsplit('.',1)[-1]
    if suffix not in ('L','R'):raise ValueError('Explicit anatomical side is required')
    B=Matrix(hand_basis);before=[v.co.copy() for v in obj.data.vertices]
    faces_before=[tuple(p.vertices) for p in obj.data.polygons]
    rings,tip=_layers(obj);port=rings[0]
    center=sum((before[i] for i in port),Vector())/8
    thumb_bones=[rig.data.bones[f'thumb.{i}.{suffix}'] for i in (1,2,3)]
    anchors=[center]+[b.tail_local.copy() for b in thumb_bones]
    normal=Vector()
    for a,b in zip(port,port[1:]+port[:1]):normal+=(before[a]-center).cross(before[b]-center)
    normal=_unit(normal)
    if normal.dot(anchors[1]-center)<0:normal=-normal
    tangents=[normal]
    chords=[_unit(b-a) for a,b in zip(anchors,anchors[1:])]
    tangents.extend([_unit(chords[0]+chords[1]),_unit(chords[1]+chords[2]),chords[2]])
    initial=_frame(tangents[0],B.col[1])
    def port_xy(indices):
        return [((before[i]-center).dot(initial.col[0]),(before[i]-center).dot(initial.col[2])) for i in indices]
    xy=port_xy(port);area=sum(xy[j][0]*xy[(j+1)%8][1]-xy[(j+1)%8][0]*xy[j][1] for j in range(8))
    if area<0:
        rings=[list(reversed(r)) for r in rings];port=rings[0];xy=port_xy(port)
    raw=[math.atan2(z,x) for x,z in xy];angles=[raw[0]]
    for angle in raw[1:]:
        while angle<=angles[-1]:angle+=math.tau
        angles.append(angle)
    gaps=[b-a for a,b in zip(angles,angles[1:])]+[angles[0]+math.tau-angles[-1]]
    if min(gaps)<=1e-4 or max(gaps)>=math.pi:
        raise ValueError('Projected port is not star-shaped with a monotone cyclic correspondence')
    phase=sum(a-j*math.pi/4 for j,a in enumerate(angles))/8
    regular=[phase+j*math.pi/4 for j in range(8)]
    radii=[math.hypot(x,z) for x,z in xy]
    longitudinal=[(before[i]-center).dot(initial.col[1]) for i in port]
    frame=initial.copy();ring_no=0;records=[]
    for segment in range(3):
        fractions=(.12,.34,.64,.85,1.) if segment==0 else (.12,.32,.60,.84,1.)
        if segment==2:fractions=(.12,.32,.60,.84,.94)
        for t in fractions:
            ring_no+=1;p,d,d2=_hermite(anchors[segment],anchors[segment+1],tangents[segment],tangents[segment+1],t)
            axis=_unit(d);dot=max(-1.,min(1.,frame.col[1].dot(axis)))
            if dot<-.95:raise ValueError('Antiparallel thumb tangent requires a different continuous spine')
            rotation=frame.col[1].rotation_difference(axis)
            transverse=rotation@frame.col[0];frame=_frame(axis,transverse)
            progress=(segment+t)/3;radius=.026*(1-.35*progress)
            if segment==2 and t>.60:radius*=1-.48*((t-.60)/.34)
            curvature=d.cross(d2).length/max(d.length**3,1e-12)
            # Local tubular injectivity margin, applied as one construction
            # rule. No frame-specific vertex displacement or contact fitting.
            curvature_limit=.68/max(curvature,1e-9)
            radius=min(radius,curvature_limit)
            blend=_ease(t/.80) if segment==0 else 1.
            for j,index in enumerate(rings[ring_no]):
                theta=angles[j]*(1-blend)+regular[j]*blend
                target_radius=radius*.92
                radial=radii[j]*(1-blend)+target_radius*blend
                point=(p+frame.col[0]*(radial*math.cos(theta))+frame.col[2]*(radial*math.sin(theta))
                         +frame.col[1]*(longitudinal[j]*(1-blend)))
                obj.data.vertices[index].co=point
            records.append({'segment':segment,'fraction':t,'centre':list(p),'radius_m':radius,
                'curvature_per_m':curvature,'transport_step_degrees':math.degrees(math.acos(dot)),
                'root_loft_blend':blend})
    obj.data.vertices[tip].co=anchors[-1];obj.data.update()
    changed=set().union(*(set(r) for r in rings[1:]));changed.add(tip)
    nonthumb=[i for i in range(len(before)) if i not in changed]
    max_changed=max((obj.data.vertices[i].co-before[i]).length for i in changed)
    max_unchanged=max((obj.data.vertices[i].co-before[i]).length for i in nonthumb)
    if max_unchanged>0 or [tuple(p.vertices) for p in obj.data.polygons]!=faces_before:
        raise RuntimeError('Thumb-only construction changed retained geometry or topology')
    obj['gravity_private_thumb_repair']=VERSION
    obj['gravity_visual_status']='PRIVATE_REST_GATE_ONLY_NOT_RENDERED'
    return {'version':VERSION,'side':suffix,'changed_thumb_vertices':sorted(changed),'preserved_port_vertices':port,
        'max_thumb_displacement_m':max_changed,'max_non_thumb_displacement_m':max_unchanged,
        'polygon_indices_identical':True,'deform_weights_unchanged':True,
        'thumb_bone_lengths_m':[b.length for b in thumb_bones],
        'port_angular_gaps_degrees':[math.degrees(x) for x in gaps],
        'retained_port_longitudinal_offsets_m':longitudinal,'rings':records,
        'semantic_pad_limit':'Existing diagnostic thumb-pad group retained; pose contact identity must still be validated on actual surface normals.',
        'candidate_only':True,'image_inputs':0,'frame_inputs':0}
