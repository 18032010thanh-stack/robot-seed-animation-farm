"""A shared piecewise-affine native hand chart and conforming tessellation.

Clip authored native triangles to fixed chart cells before any pose. This is
mesh construction, not an image mask. Every cell maps affinely to the observed
cap/crease and inferred wrist guides, so finite fill and ink triangles cannot
straddle different mapping pieces. Original silhouette coordinates are retained.
"""
from __future__ import annotations
import numpy as np

_CACHE={}


def cage(side):
    if side in _CACHE:return _CACHE[side]
    from . import hands
    columns=np.array(sorted(set([-8.,0.,14.,26.,38.,44.,50.,56.,*hands.CAPS[side][:,0],*hands.crease_u(side)])))
    rows=[]
    for u in columns:
        rows.append([-20.,float(np.interp(u,hands.CAPS[side][:,0],hands.CAPS[side][:,1])),26.,42.,60.,80.,92.,110.,116.])
    vertices=np.array([(u,y) for u,ys in zip(columns,rows) for y in ys]);height=len(rows[0]);faces=[]
    for i in range(len(columns)-1):
        for j in range(height-1):
            a=i*height+j;b=(i+1)*height+j;c=b+1;d=a+1
            faces.extend(((a,b,c),(a,c,d)))
    faces=np.array(faces,dtype=int);tri=vertices[faces]
    result={'columns':columns,'rows':np.array(rows),'vertices':vertices,'faces':faces,
            'triangles':tri,'bounds_min':tri.min(axis=1),'bounds_max':tri.max(axis=1),
            'height':height,'clipped_input_triangles':0,'emitted_cell_triangles':0,'zero_area_fragments':0}
    _CACHE[side]=result;return result


def barycentric(points,triangles):
    a=triangles[:,0];v0=triangles[:,1]-a;v1=triangles[:,2]-a;v=points-a
    den=v0[:,0]*v1[:,1]-v0[:,1]*v1[:,0]
    b=(v[:,0]*v1[:,1]-v[:,1]*v1[:,0])/den
    c=(v0[:,0]*v[:,1]-v0[:,1]*v[:,0])/den
    return np.column_stack((1-b-c,b,c))


def binding(uv,side):
    c=cage(side);uv=np.asarray(uv);columns=c['columns'];height=c['height']
    i=np.clip(np.searchsorted(columns,uv[:,0],side='right')-1,0,len(columns)-2)
    amount=(uv[:,0]-columns[i])/(columns[i+1]-columns[i])
    lines=(1-amount[:,None])*c['rows'][i]+amount[:,None]*c['rows'][i+1]
    j=np.clip(np.sum(uv[:,1,None]>=lines,axis=1)-1,0,height-2)
    face=(i*(height-1)+j)*2
    weights=barycentric(uv,c['triangles'][face]);second=np.any(weights<-1e-7,axis=1)
    face[second]+=1;weights[second]=barycentric(uv[second],c['triangles'][face[second]])
    if np.min(weights)<-2e-5:raise RuntimeError('Native point escaped its fixed hand chart cell')
    return face,weights


def map_points(uv,side,frame,guide_function):
    c=cage(side);face,weights=binding(uv,side)
    targets=guide_function(c['vertices'],side,frame)
    # Check the actual target cell orientation instead of relying only on a
    # local analytic derivative. A true fold rejects the entire chart.
    t=targets[c['faces']];e=t[:,1]-t[:,0];f=t[:,2]-t[:,0]
    areas=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    if np.any(areas<=0):
        raise RuntimeError('Nonpositive target hand chart cell '+str(np.flatnonzero(areas<=0).tolist()))
    return np.einsum('ni,nij->nj',weights,targets[c['faces'][face]])


def signed(a,b,p):return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])


def clip(poly,triangle):
    result=poly
    for a,b in zip(triangle,np.roll(triangle,-1,axis=0)):
        incoming=result;result=[]
        if not incoming:break
        p=incoming[-1];dp=signed(a,b,p)
        for q in incoming:
            dq=signed(a,b,q);pin=dp>=-1e-10;qin=dq>=-1e-10
            if pin!=qin:
                t=dp/(dp-dq);result.append(p+(q-p)*t)
            if qin:result.append(q)
            p,dp=q,dq
    compact=[]
    for p in result:
        if not compact or np.linalg.norm(p-compact[-1])>1e-8:compact.append(p)
    if len(compact)>1 and np.linalg.norm(compact[-1]-compact[0])<1e-8:compact.pop()
    return compact


def conform(triangles,side,origin,scale):
    c=cage(side);out=[]
    for triangle in triangles:
        original=(np.asarray(triangle,dtype=float)-origin)/scale
        if signed(original[0],original[1],original[2])<0:original=original[::-1]
        low,high=original.min(axis=0),original.max(axis=0)
        candidates=np.flatnonzero(np.all(c['bounds_max']>=low-1e-9,axis=1)&np.all(c['bounds_min']<=high+1e-9,axis=1))
        c['clipped_input_triangles']+=1
        for index in candidates:
            polygon=clip(list(original),c['triangles'][index])
            for j in range(1,len(polygon)-1):
                points=[polygon[0],polygon[j],polygon[j+1]]
                area=signed(*points)
                if abs(area)<1e-9:c['zero_area_fragments']+=1;continue
                if area<0:raise RuntimeError('Conforming native polygon triangulation reversed')
                out.append(tuple(tuple(origin+point*scale) for point in points))
    c['emitted_cell_triangles']+=len(out);return out


def receipt():
    return {side:{'shared_cells':len(c['faces']),'shared_vertices':len(c['vertices']),
        'input_native_triangles':c['clipped_input_triangles'],'emitted_cell_triangles':c['emitted_cell_triangles'],
        'zero_area_clip_fragments_discarded':c['zero_area_fragments'],
        'zero_area_cutoff_design_area2':1e-9,'image_masks':0,'new_target_landmarks':0}
        for side,c in _CACHE.items()}
