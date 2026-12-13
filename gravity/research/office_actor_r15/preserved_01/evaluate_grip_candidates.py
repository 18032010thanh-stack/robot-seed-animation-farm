"""Read saved R14 cameras; rebuild V1 actors for anatomical contact diagnostics.
No image creation, render calls, camera edits or production source changes.
The fitted image anchor is a candidate only; actual evaluated hand surfaces,
fixed arm lengths and ray visibility determine whether it is feasible.
"""
import bpy,sys,json,math,hashlib,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

P=Path(__file__).resolve().parent;ROOT=P.parents[1];WORK=ROOT.parents[1]
sys.path.insert(0,str(ROOT))
candidate='--candidate' in sys.argv
if candidate:sys.path.insert(0,str(P))
import office_actors
start=time.perf_counter();scene=bpy.context.scene
actual=Path(bpy.data.filepath);actual_sha=hashlib.sha256(actual.read_bytes()).hexdigest()
for obj in list(bpy.data.objects):
    if obj.name.startswith(('OFFICE HERO','OFFICE PROTAGONIST','OFFICE native impact star')):
        bpy.data.objects.remove(obj,do_unlink=True)
scene.frame_set(309)
env={'camera':scene.camera,'contract':{'source_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'}}
pair=office_actors.build(scene,env)
fit=json.loads((P/'grip_surface_fit.json').read_text())
targets={'r15_surface_constraint':fit['candidate']} if candidate else {'r14':fit['old'],'r15_image_fitted':fit['candidate']}
results={}
def px(p):
    q=world_to_camera_view(scene,scene.camera,p);return [q.x*1920,(1-q.y)*1080]

def evaluated_points(obj,deps):
    e=obj.evaluated_get(deps);mesh=e.to_mesh()
    points=[e.matrix_world@v.co for v in mesh.vertices]
    mesh.calc_loop_triangles();faces=[tuple(p.vertices) for p in mesh.loop_triangles]
    e.to_mesh_clear();return points,faces

for label,target in targets.items():
    office_actors.NECK_GRIP_LOCAL=Vector(target);rows=[]
    for frame in (309,311,316,319,321,330,335,346,350,354):
        scene.frame_set(frame);state=office_actors.set_frame(pair,frame)
        deps=bpy.context.evaluated_depsgraph_get();head=pair['protagonist']['head']
        invhead=head.matrix_world.inverted();hero=pair['hero'];rig=hero['rig']
        hand_rows=[];arm_bvhs=[]
        for o in hero['objects']:
            if o.type!='MESH':continue
            ishand=any(s in o.name for s in ('neck-grip palm','grip finger','opposing grip thumb'))
            isarm='anatomical arm L' in o.name or ishand
            if not isarm:continue
            points,faces=evaluated_points(o,deps)
            arm_bvhs.append((o.name,BVHTree.FromPolygons(points,faces,all_triangles=False)))
            if ishand:
                localpoints=[invhead@p for p in points]
                signed=[p.length-office_actors.RADIUS for p in localpoints]
                nearest=BVHTree.FromPolygons(localpoints,faces,all_triangles=True).find_nearest(Vector())
                screen=[px(p) for p in points]
                hand_rows.append({'object':o.name,'vertices':len(points),
                  'min_signed_to_head_sphere_m':min(signed),'nearest_abs_surface_m':min(abs(s) for s in signed),
                  'exact_triangle_minimum_signed_m':nearest[3]-office_actors.RADIUS,'physical_skin':not o.name.endswith('_outline'),
                  'inside_head_count':sum(s<0 for s in signed),'within_5mm_surface_count':sum(abs(s)<.005 for s in signed),
                  'screen_bounds':[min(q[0] for q in screen),min(q[1] for q in screen),max(q[0] for q in screen),max(q[1] for q in screen)]})
        camera=scene.camera.matrix_world.translation;face_rays=[]
        for o in pair['protagonist']['objects']:
            if not any(s in o.name for s in ('small calm mouth','relaxed pupil','calm brow')):continue
            pts,_=evaluated_points(o,deps)
            center=sum(pts,Vector())/len(pts);samples=[center]
            if 'mouth' in o.name:samples+=pts[::max(1,len(pts)//5)][:5]
            for index,point in enumerate(samples):
                delta=point-camera;distance=delta.length;direction=delta.normalized();hits=[]
                for name,bvh in arm_bvhs:
                    hit=bvh.ray_cast(camera,direction,distance-.0001)
                    if hit[0] is not None:hits.append({'object':name,'distance_before_feature_m':distance-hit[3]})
                face_rays.append({'feature':o.name,'sample':index,'pixel':px(point),'hero_arm_blocks':hits})
        rows.append({'frame':frame,'grip_target':target,'head_center_px':px(head.matrix_world.translation),
          'point_gap_m':state['native_grip_neck_gap_m'],'hero_pose':state['pose_residuals']['hero'],
          'hand_surface':hand_rows,'face_visibility_rays':face_rays})
        print(label,frame,'point_gap',state['native_grip_neck_gap_m'],
          'hand_min',round(min(r['min_signed_to_head_sphere_m'] for r in hand_rows),5),
          'face_blocks',sum(bool(r['hero_arm_blocks']) for r in face_rays),flush=True)
    results[label]=rows
receipt={'schema':'gravity.office.r15.anatomical-grip-candidate-diagnostic.v1',
 'actual_scene_sha256':actual_sha,'source_run':49098244508,'runtime_modified':False,'render_calls':0,
 'method':'Same saved R14 cameras and environment. Rebuilt V1 actors with one fixed anatomical target per candidate. Evaluated actual hand meshes and fixed-length arm IK. Signed head-sphere distances in unscaled protagonist head-local meters; ray tests only for hero hand/left arm occlusion, not global visibility.',
 'results':results,'elapsed_seconds':time.perf_counter()-start,'visual_pass':False}
out=P/('grip_constraint_native_diagnostic.json' if candidate else 'grip_candidate_native_diagnostic.json')
out.write_text(json.dumps(receipt,indent=2)+'\n')
print('WROTE',out,flush=True)
