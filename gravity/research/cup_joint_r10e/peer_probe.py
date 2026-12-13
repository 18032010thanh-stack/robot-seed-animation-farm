"""Read-only elbow sweep peer: fixed controls/radii, no render or runtime edit."""
from pathlib import Path
import hashlib,json,math,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORK=ROOT.parents[1]
sys.path.insert(0,str(ROOT))
import bpy
from mathutils import Vector
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.kinematics import hand
from research.cup_rigid_constraints_r10e.buffers import arm_buffer
from research.cup_rigid_constraints_r10e.surfaces import Surface
from research.cup_construction_r10d.sweep import tangents,transport

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def curvature(model,tension):
    p=[Vector(model[k]) for k in ('shoulder','elbow','wrist')]
    axes=tangents(p,last=model['basis'].col[1]);samples=[]
    keys=((.112,.115),(.080,.085),(.048,.023))
    for s in range(2):
        a,b=p[s:s+2];length=(b-a).length
        before=(a-p[s-1]).length if s else length
        after=(p[s+2]-b).length if s+2<len(p) else length
        ma=axes[s]*min(before,length)*tension;mb=axes[s+1]*min(after,length)*tension
        for t in np.linspace(0.,1.,101):
            t=float(t)
            d=(6*t*t-6*t)*a+(3*t*t-4*t+1)*ma+(-6*t*t+6*t)*b+(3*t*t-2*t)*mb
            dd=(12*t-6)*a+(6*t-4)*ma+(-12*t+6)*b+(6*t-2)*mb
            tangent=d.normalized();normal=dd-tangent*dd.dot(tangent)
            kappa=normal.length/(d.length*d.length)
            if normal.length:normal.normalize()
            full=1.+(.08 if s==0 else .14)*math.sin(math.pi*t)
            radii=[(x+(y-x)*t)*full for x,y in zip(keys[s],keys[s+1])]
            if s:
                u=max(0.,min(1.,(t-.55)/.45));e=u*u*(3.-2.*u)
                radii[0]*=1.-.0625*e;radii[1]*=1.-.442857142857*e
            samples.append({'segment':s,'t':float(t),'axis':tangent,'normal':normal,'kappa':kappa,'radii':radii})
    frames=list(reversed(transport([x['axis'] for x in reversed(samples)],model['basis'])))
    values=[]
    for q,F in zip(samples,frames):
        radius=math.hypot(q['radii'][0]*q['normal'].dot(F.col[0]),q['radii'][1]*q['normal'].dot(F.col[2]))
        values.append({'segment':q['segment'],'t':q['t'],'curvature_per_m':q['kappa'],
                       'normal_support_radius_m':radius,'kappa_times_radius':q['kappa']*radius})
    return {'maximum':max(values,key=lambda r:r['kappa_times_radius']),
            'elbow_end_upper':values[100],'elbow_start_forearm':values[101],
            'sample_count_kappa_r_ge_1':sum(r['kappa_times_radius']>=1 for r in values),
            'limits':'Local offset Jacobian diagnostic. Not sufficient for global nonintersection or native subdivision approval.'}

def witnesses(surface,gate,sides):
    rows=[]
    for w in gate['witnesses']:
        ids=[surface.triangles[i] for i in w['triangles']]
        rows.append({'triangles':w['triangles'],'vertex_ids':ids,
                     'rings':[[int(v)//sides for v in tri] for tri in ids],'points':w['points']})
    return rows

def main():
    start=time.monotonic();params=WORK/'cup_rigid_constraints_r10e_check/solve_02_self/solve_receipt.json'
    saved=json.loads(params.read_text());frames=saved['frames'];env=build_contexts(frames);rows=[]
    protected=[ROOT/'character_native.py',ROOT/'room_native.py',ROOT/'volumetric/illustration.py']
    before={str(p.relative_to(ROOT)):sha(p) for p in protected}
    paths=[ROOT/'research/cup_rigid_constraints_r10e'/n for n in ('context.py','kinematics.py','buffers.py','surfaces.py')]+[ROOT/'research/cup_construction_r10d/sweep.py']
    modules={str(p.relative_to(ROOT)):sha(p) for p in paths}
    for index,c in enumerate(env['contexts']):
        for side_index,side in enumerate(('l','r')):
            model=hand(c,side,np.array(saved['parameters'][index][side_index]))
            for tension in (.72,.9,1.,1.1):
                arm=arm_buffer(model,side,tension);points=[tuple(v.co) for v in arm.data.vertices]
                faces=[tuple(p.vertices) for p in arm.data.polygons]
                regions=['arm' if len(face)==4 else 'diagnostic_cap' for face in faces]
                surface=Surface(points,faces,regions)
                gate=surface.crossing_gate()
                row={'frame':c['frame'],'side':side,'tension':tension,
                     'elbow_turn_degrees':model['elbow_turn_degrees'],'wrist_turn_degrees':model['wrist_turn_degrees'],
                     'proper_arm_self_pairs':gate['proper_crossing_pairs'],
                     'side_surface_pairs':gate['region_pairs'].get('arm/arm',0),
                     'region_pairs':gate['region_pairs'],
                     'witnesses':witnesses(surface,gate,20),'curvature':curvature(model,tension)}
                rows.append(row)
                print('CUP_ELBOW_PEER',row['frame'],side,tension,row['proper_arm_self_pairs'],
                      row['curvature']['maximum']['kappa_times_radius'],flush=True)
    office=WORK/'office_research/office_actor_r15_candidate.blend';office_sha=sha(office)
    bpy.ops.wm.open_mainfile(filepath=str(office),use_scripts=False);scene=bpy.context.scene
    office_rows=[];obj=bpy.data.objects['OFFICE HERO anatomical arm L']
    for f in (309,311,312,313,346,347,348):
        scene.frame_set(f);bpy.context.view_layer.update()
        ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();mesh.calc_loop_triangles()
        points=[tuple(ev.matrix_world@v.co) for v in mesh.vertices];triangles=[tuple(t.vertices) for t in mesh.loop_triangles]
        surface=Surface(points,triangles,orient=False);gate=surface.crossing_gate()
        office_rows.append({'frame':f,'vertices':len(points),'proper_arm_self_pairs':gate['proper_crossing_pairs'],
                            'witnesses':witnesses(surface,gate,24)})
        ev.to_mesh_clear()
    assert sha(office)==office_sha
    assert {str(p.relative_to(ROOT)):sha(p) for p in protected}==before
    assert {str(p.relative_to(ROOT)):sha(p) for p in paths}==modules
    result={'status':'READ_ONLY_COMMON_ELBOW_SWEEP_PEER_NO_NATIVE_OR_VISUAL_PASS',
      'parameters_sha256':sha(params),'source_modules':modules,'office_blend_sha256':office_sha,
      'cup_rows':rows,'office_rows':office_rows,'controls_lengths_radii_camera_changed':False,
      'tension_trials_are_isolated_geometry_only':True,'runtime_before_after':before,
      'local_render_calls':0,'G1':False,'G2':False,'G3':False,'elapsed_seconds':time.monotonic()-start}
    out=HERE/'peer_receipt.json';out.write_text(json.dumps(result,indent=2)+'\n')
    print('ELBOW_PEER_COMPLETE',str(out),sha(out),flush=True)

if __name__=='__main__':main()
