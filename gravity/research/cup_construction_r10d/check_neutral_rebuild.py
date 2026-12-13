"""Freshly reconstruct fixed neutral controls at every source root frame."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]))
from research.cup_construction_r10d.profile import build_connected_hand
from research.cup_construction_r10d.sweep import arm_loft
from research.cup_contact_reassessment_r10d.inspect_construction_stages import raw_geometry
from research.cup_contact_reassessment_r10d.inspect_native import check_pairs
from volumetric.cup_stage import cup_state


def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',required=True);p.add_argument('--output',required=True)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    inputs=json.loads(Path(args.inputs).read_text())
    charts={r['side'].upper():r for r in inputs if r['mode']=='all_controls_baseline' and r['frame']==7969}
    scene=bpy.context.scene;rig=bpy.data.objects['GravityV1Rig']
    material=bpy.data.objects['GravityArmHand.L'].data.materials[0]
    collection=bpy.data.collections.new('Neutral construction diagnostic');scene.collection.children.link(collection)
    reference={};rows=[]
    for frame in range(7954,7995):
        scene.frame_set(frame);stage=cup_state(frame)
        rig.location=stage['actor_offset'];rig.rotation_euler=(0.,0.,stage['actor_yaw']);bpy.context.view_layer.update()
        for side,data in charts.items():
            basis=Matrix(data['basis']);wrist=Vector(data['wrist']);elbow=Vector(data['elbow'])
            specs=[(names,[Vector(q) for q in points],radius) for names,points,radius in data['specs']]
            arm=arm_loft('NeutralTemporaryArm.'+side,[Vector(data['shoulder']),elbow,wrist],
                ['upper_arm.'+side,'forearm.'+side],[(.112,.115),(.080,.085),(.048,.023)],
                material,rig,collection,wrist_basis=basis,sides=20)
            skin=build_connected_hand(arm,rig,collection,material,side,wrist,elbow,basis,specs,palm_length=.030)
            points=[v.co.copy() for v in skin.data.vertices];faces=[tuple(p.vertices) for p in skin.data.polygons]
            names={g.index:g.name for g in skin.vertex_groups}
            weights=[{names[g.group]:g.weight for g in v.groups} for v in skin.data.vertices]
            local_hash=hashlib.sha256(json.dumps({'points':[tuple(p) for p in points],'faces':faces}).encode()).hexdigest()
            if side not in reference:reference[side]=local_hash
            geo=raw_geometry(points,faces,weights,rig.matrix_world)
            crossed=check_pairs(geo,geo,same=True)['proper_crossing_pairs']
            rows.append({'frame':frame,'side':side,'fresh_local_geometry_identical':local_hash==reference[side],
                         'self_crossing_pairs':crossed,'topology':geo['topology']})
            mesh=skin.data;bpy.data.objects.remove(skin,do_unlink=True)
            if mesh.users==0:bpy.data.meshes.remove(mesh)
        if frame%10==0:print('NEUTRAL_FRESH_BUILD',frame,flush=True)
    result={'status':'FRESH_FIXED_ANATOMY_CONSTRUCTION_INVARIANCE',
        'frames':list(range(7954,7995)),'fresh_hand_builds':len(rows),'rows':rows,
        'pass':all(r['fresh_local_geometry_identical'] and r['self_crossing_pairs']==0 for r in rows),
        'definition':'Exactly the valid F7969 anatomy control chart is freshly reconstructed for both arms/hands at each source frame. Only the original actor root rigid transform changes. Animated native grasp, local joint deformation and contact controls are off.',
        'source_control_file_sha256':hashlib.sha256(Path(args.inputs).read_bytes()).hexdigest(),
        'constructor_sha256':hashlib.sha256((HERE/'profile.py').read_bytes()).hexdigest(),
        'sweep_sha256':hashlib.sha256((HERE/'sweep.py').read_bytes()).hexdigest(),
        'local_geometry_hashes':reference,'local_render_calls':0,'saved_scene_mutated':False,
        'not_a_full41_animated_pose_or_contact_pass':True,'G1':False,'G2':False}
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
    print('NEUTRAL_FRESH_RESULT',result['pass'],len(rows),flush=True)


if __name__=='__main__':main()
