"""Read the fixed support geometry and report source/native ray ordering."""
from pathlib import Path
import sys,json,argparse
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]))
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.kinematics import upgrade_parameters,hand,project,source_ray,FINGER_RADII
from research.cup_rigid_constraints_r10e.surfaces import Surface


def first_hit(surface,origin,ray):
    hit,normal,index,distance=surface.tree.ray_cast(Vector(origin),Vector(ray),10.)
    return float(distance) if hit is not None else None


def main():
    p=argparse.ArgumentParser();p.add_argument('--parameters',required=True);p.add_argument('--output',required=True)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);saved=json.loads(Path(args.parameters).read_text());allq=upgrade_parameters(saved['parameters']);rows=[]
    env=build_contexts(saved['frames'])
    for fi,c in enumerate(env['contexts']):
        fixed={name:Surface(**c[name+'_geometry']) for name in ('head','bowl')};C=np.asarray(c['camera_actor']);forward=np.asarray(c['camera_forward_actor']);hands={}
        bounds={name:{'minimum_camera_depth_m':float(min((s.points-C)@forward)),'maximum_camera_depth_m':float(max((s.points-C)@forward))} for name,s in fixed.items()}
        for si,side in enumerate(('l','r')):
            H=hand(c,side,allq[fi,si]);obs=c['source'][side];markers=np.array(H['markers'][obs['kind']]);order=np.argsort(project(c,markers)[:,0]);markers=markers[order];points=[]
            for j,(marker,source) in enumerate(zip(markers,obs['points'])):
                vector=marker-C;length=float(np.linalg.norm(vector));ray=vector/length
                hits={name:first_hit(s,C,ray) for name,s in fixed.items()};source_direction=source_ray(c,source['point_px'])
                original_hits={name:first_hit(s,C,source_direction) for name,s in fixed.items()}
                sep=(original_hits['bowl']-original_hits['head']) if all(v is not None for v in original_hits.values()) else None
                points.append({'ordered_marker':j,'kind':obs['kind'],'source_px':source['point_px'],
                    'native_projection_px':project(c,[marker])[0].tolist(),'native_camera_distance_m':length,
                    'native_first_surface_hits_m':hits,'native_point_behind_head_m':max(0.,length-hits['head']) if hits['head'] is not None else 0.,
                    'source_ray_first_surface_hits_m':original_hits,'source_ray_bowl_behind_head_m':sep})
            hands[side]=points
        rows.append({'frame':c['frame'],'fixed_geometry_depth_bounds':bounds,'hands':hands})
        print('SOURCE_ORDERING',c['frame'],{side:[round(p['native_point_behind_head_m']*1000,2) for p in points] for side,points in hands.items()},flush=True)
    result={'status':'FIXED_SUPPORT_LAYER_ORDERING_AUDIT_NOT_FEASIBILITY_PROOF','rows':rows,
        'interpretation_limits':'Nail/cap and contact patch may occupy different rays. Ray separation is not alone a proof of impossible articulated grasp. Fixed shape/order hypothesis must be assessed with proper crossings and actual GitHub images.',
        'geometry_changed':False,'source_camera_changed':False,'local_render_calls':0,'G1':False,'G2':False,'G3':False}
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
