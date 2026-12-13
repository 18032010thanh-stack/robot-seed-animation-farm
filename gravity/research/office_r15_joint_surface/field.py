"""Isolated V1 arm section field. Fixed joints/radii, bounded common envelope."""
import math
from mathutils import Matrix,Vector,Quaternion
from research.office_r15_joint_surface.construction import tangents,transport

VERSION='V1_OFFICE_C1_TRANSPORT_ENVELOPE_PILOT_1'
STATIONS=((0,0.),(0,.15),(0,.4),(0,.72),(0,1.),(1,.14),(1,.4),(1,.7),(1,1.))
ENVELOPE_LIMIT=.85
TENSION_BOUNDS=(.5,1.35)


def _profile(radii,segment,t):
    knots=[(u,radii[i]) for i,(s,u) in enumerate(STATIONS) if s==segment]
    if segment:knots=[(0.,radii[4])]+knots
    for (a,ra),(b,rb) in zip(knots,knots[1:]):
        if t<=b+1.e-12:
            u=(t-a)/(b-a)
            return tuple(x+(y-x)*u for x,y in zip(ra,rb))
    return tuple(knots[-1][1])


def _raw(points,radii,start_frame,end_frame,tension):
    points=[Vector(p) for p in points]
    # The retained endpoint sections are slightly oblique to the bone
    # chords. Their actual posed normals own the boundary; forcing the
    # chord tangent would move the unchanged shoulder/cuff silhouette.
    axes=tangents(points,first=start_frame.col[1],last=end_frame.col[1])
    rows=[]
    for s in range(2):
        a,b=points[s:s+2];length=(b-a).length
        before=(a-points[s-1]).length if s else length
        after=(points[s+2]-b).length if s+2<len(points) else length
        ma=axes[s]*min(before,length)*tension;mb=axes[s+1]*min(after,length)*tension
        for j in range(101):
            t=j/100.;t2=t*t;t3=t2*t
            p=(2*t3-3*t2+1)*a+(t3-2*t2+t)*ma+(-2*t3+3*t2)*b+(t3-t2)*mb
            d=(6*t2-6*t)*a+(3*t2-4*t+1)*ma+(-6*t2+6*t)*b+(3*t2-2*t)*mb
            dd=(12*t-6)*a+(6*t-4)*ma+(-12*t+6)*b+(6*t-2)*mb
            axis=d.normalized();normal=dd-axis*dd.dot(axis)
            curvature=normal.length/max(d.length_squared,1.e-16)
            if normal.length:normal.normalize()
            rows.append({'segment':s,'t':t,'point':p,'axis':axis,'normal':normal,
                         'curvature':curvature,'radii':_profile(radii,s,t)})
    frames=list(reversed(transport([r['axis'] for r in reversed(rows)],end_frame)))
    axis=rows[0]['axis'];first=frames[0].col[0]
    wanted=start_frame.col[0]-axis*start_frame.col[0].dot(axis);wanted.normalize()
    correction=math.atan2(axis.dot(first.cross(wanted)),first.dot(wanted))
    lengths=[0.]
    for a,b in zip(rows,rows[1:]):lengths.append(lengths[-1]+(b['point']-a['point']).length)
    for r,F,length in zip(rows,frames,lengths):
        u=length/lengths[-1];weight=1.-u*u*(3.-2.*u)
        F=Quaternion(r['axis'],correction*weight).to_matrix()@F
        nx=r['normal'].dot(F.col[0]);nz=r['normal'].dot(F.col[2])
        ax,bx,bz=r['radii']
        support=math.hypot(ax*nx,bx*nx+bz*nz)
        r['frame']=F;r['envelope_product']=r['curvature']*support
    return rows,correction


def field(points,radii,start_frame,end_frame,sides=24):
    """Choose the first continuous handle solution satisfying one margin.

    The scan brackets a scalar root; bisection determines its value. There
    are no frame IDs, screen coordinates, per-vertex pushes or radius edits.
    End roll is retained; a smooth distributed twist retains start roll too.
    """
    low,high=TENSION_BOUNDS;previous=low
    rows,twist=_raw(points,radii,start_frame,end_frame,low)
    if max(r['envelope_product'] for r in rows)>ENVELOPE_LIMIT:
        found=None
        for i in range(1,18):
            trial=low+(high-low)*i/17.
            rows,twist=_raw(points,radii,start_frame,end_frame,trial)
            if max(r['envelope_product'] for r in rows)<=ENVELOPE_LIMIT:
                found=(previous,trial);break
            previous=trial
        if found is None:raise ValueError('No bounded C1 arm envelope at preserved joints/radii')
        a,b=found
        for _ in range(24):
            mid=(a+b)*.5;rows,twist=_raw(points,radii,start_frame,end_frame,mid)
            if max(r['envelope_product'] for r in rows)>ENVELOPE_LIMIT:a=mid
            else:b=mid
        tension=b;rows,twist=_raw(points,radii,start_frame,end_frame,tension)
    else:tension=low
    vertices=[];sections=[]
    for index,(s,t) in enumerate(STATIONS):
        row=rows[s*101+round(t*100)]
        ax,bx,bz=radii[index];F=row['frame'];center=row['point']
        for j in range(sides):
            angle=j*math.tau/sides
            vertices.append(center+F@Vector((ax*math.cos(angle)+bx*math.sin(angle),0.,bz*math.sin(angle))))
        sections.append({'segment':s,'t':t,'center':list(center),'section_chart_ax_bx_bz':list(radii[index]),
                         'frame':[list(r) for r in F]})
    maximum=max(rows,key=lambda r:r['envelope_product'])
    return vertices,{'version':VERSION,'tension_from_geometry':tension,
        'envelope_limit':ENVELOPE_LIMIT,'sample_count':len(rows),
        'maximum_sampled_envelope_product':maximum['envelope_product'],
        'maximum_location':[maximum['segment'],maximum['t']],
        'distributed_endpoint_roll_rad':twist,'sections':sections,
        'limits':['Sampled envelope margin is not a formal continuous bound or global self-intersection proof.',
                  'The explicit mesh and head/attachment contacts require independent native gates.']}
