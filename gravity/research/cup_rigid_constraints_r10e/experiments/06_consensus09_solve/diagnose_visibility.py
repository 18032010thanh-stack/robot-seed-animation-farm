"""Compare float BVH stepping with double-precision segment intersections."""
from pathlib import Path
import sys,json,argparse
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]))
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.solve import FrameModel,N
from research.cup_rigid_constraints_r10e.kinematics import upgrade_parameters,project


def double_hits(solid,origin,point):
    origin=np.asarray(origin,dtype=float);point=np.asarray(point,dtype=float)
    ray=point-origin;length=np.linalg.norm(ray);ray/=length
    tri=solid.points[solid.indices];e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0]
    h=np.cross(ray,e2);det=np.einsum('ij,ij->i',e1,h)
    active=np.abs(det)>1.e-14;indices=np.nonzero(active)[0]
    offset=origin-tri[active,0];inverse=1./det[active]
    u=np.einsum('ij,ij->i',offset,h[active])*inverse
    q=np.cross(offset,e1[active]);v=np.einsum('ij,j->i',q,ray)*inverse
    t=np.einsum('ij,ij->i',q,e2[active])*inverse
    valid=(u>=-1.e-10)&(v>=-1.e-10)&(u+v<=1.+1.e-10)&(t>1.e-9)&(t<=length)
    rows=sorted((float(a),int(b)) for a,b in zip(t[valid],indices[valid]));unique=[]
    for item in rows:
        if not unique or item[0]-unique[-1][0]>1.e-7:unique.append(item)
    return unique,length


def float_hits(solid,origin,point):
    origin=Vector(origin);point=Vector(point);ray=point-origin;length=ray.length;ray.normalize()
    cursor=origin.copy();travel=0.;rows=[]
    for _ in range(40):
        hit,normal,index,distance=solid.tree.ray_cast(cursor,ray,max(0.,length-travel))
        if hit is None:break
        travel=(hit-origin).dot(ray);rows.append((float(travel),int(index)))
        travel+=2.e-6
        if travel>=length:break
        cursor=origin+ray*travel
    return rows,length


def penalty(rows,length):
    if not rows:return {'value_m':0.,'chord_m':0.}
    hits=[t for t,_ in rows];chord=sum(hits[i+1]-hits[i] if i+1<len(hits) else length-hits[i] for i in range(0,len(hits),2))
    t=min(1.,max(0.,chord)/.010);weight=t*t*(3.-2.*t)
    return {'value_m':max(0.,length-hits[0])*weight,'chord_m':chord}


def main():
    p=argparse.ArgumentParser();p.add_argument('--parameters',required=True);p.add_argument('--output',required=True)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);saved=json.loads(Path(args.parameters).read_text());q=upgrade_parameters(saved['parameters'])[saved['frames'].index(7962)].ravel()
    c=build_contexts([7962])['contexts'][0];m=FrameModel(c);rows=[]
    for control,step in ((None,0.),(0,3.e-5),(32,2.e-4),(46,2.e-4)):
        value=q.copy()
        if control is not None:value[control]+=step
        models,raw,skin,samples=m.geometry(value);source=c['source']['r'];points=np.asarray(models['r']['markers'][source['kind']],dtype=float)
        points=points[np.argsort(project(c,points)[:,0])]
        cache=m.component_cache[('l',tuple(value[:N]))]
        far_length=8+4+(8 if 'caps_px' in c['source']['l'] else 0)+len(cache[5])+3*len(cache[3])+2+2+N+3
        marker_index=8219-far_length-8
        assert 0<=marker_index<4,(marker_index,far_length)
        point=points[marker_index];parts={}
        for label,solid in (*m.fixed.items(),('other_hand',skin['l'])):
            floating,length=float_hits(solid,c['camera_actor'],point);exact,_=double_hits(solid,c['camera_actor'],point)
            parts[label]={'float':penalty(floating,length),'double':penalty(exact,length),'float_hits':floating,'double_hits':exact,
                'runtime_penalty_m':solid.visibility(c['camera_actor'],point)}
        rows.append({'control':control,'step':step,'marker':point.tolist(),'surfaces':parts})
    result={'status':'INDEPENDENT_VISIBILITY_SEGMENT_DIAGNOSIS','frame':7962,'side':'R','ordered_marker':marker_index,'rows':rows,'geometry_changed':False,'local_render_calls':0}
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n');print('VISIBILITY_DIAGNOSIS',json.dumps(result),flush=True)


if __name__=='__main__':main()
