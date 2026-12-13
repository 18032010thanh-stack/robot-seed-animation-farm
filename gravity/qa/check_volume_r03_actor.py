"""Bounded R03 check: three rise poses and the cup end, no render/save."""
import sys,json,hashlib,math
from pathlib import Path
from collections import Counter,defaultdict
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'legacy_contours'))
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.character import build_actor,set_pose,VERSION
from volumetric.materials import make_materials
from volumetric.camera import make_camera,set_camera,projected_pixel
from volumetric.cup_stage import cup_state
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
actor=build_actor(make_materials());rig=actor['rig'];camera=make_camera(scene)
garment=bpy.data.objects['GravityShirt'];edge_count=Counter()
for poly in garment.data.polygons:
    vs=list(poly.vertices)
    for a,b in zip(vs,vs[1:]+vs[:1]):edge_count[tuple(sorted((a,b)))]+=1
adj=defaultdict(set)
for (a,b),n in edge_count.items():
    if n==1:adj[a].add(b);adj[b].add(a)
seen=set();loops=[]
for start in adj:
    if start in seen:continue
    stack=[start];part=[]
    while stack:
        q=stack.pop()
        if q in seen:continue
        seen.add(q);part.append(q);stack.extend(adj[q]-seen)
    loops.append(len(part))
rows=[]
for shot,frame in [('rise',8058),('rise',8098),('rise',8117),('cup',7994)]:
    scene.frame_set(frame)
    if shot=='cup':
        stage=cup_state(frame);rig.location=stage['actor_transform']['translation']
        rig.rotation_euler=(0,0,stage['actor_transform']['yaw_z'])
    else:rig.location=(0,0,0);rig.rotation_euler=(0,0,0)
    receipt=set_pose(actor,frame,shot);set_camera(camera,frame,shot)
    bpy.context.view_layer.update()
    row={'shot':shot,'frame':frame,'head_projected':projected_pixel(scene,camera,actor['head'].matrix_world.translation),
         'pose_target_max':receipt['evaluated_bone_head_max'],
         'arm_clamp':{k:receipt['goal_clamp_residuals'][k] for k in ('arm_l','arm_r')},'meshes':[]}
    if shot=='cup':row['head_world_stage_error']=(actor['head'].matrix_world.translation-Vector(stage['head_world_center'])).length
    for name in ('GravityShirt','GravityTorsoSkin','GravityNeck','GravityArm.L','GravityArm.R'):
        obj=bpy.data.objects[name];disabled=[]
        for mod in obj.modifiers:
            if mod.type!='ARMATURE':disabled.append((mod,mod.show_viewport));mod.show_viewport=False
        bpy.context.view_layer.update();e=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.to_mesh()
        minarea=1.e9;mindot=1.;inverted=[];zero=[]
        for poly in mesh.polygons:
            rest=obj.data.polygons[poly.index]
            if poly.area<1.e-10:zero.append(poly.index)
            if rest.area>1.e-10:minarea=min(minarea,poly.area/rest.area)
            expected=Vector((0,0,0))
            for vi in rest.vertices:
                for g in obj.data.vertices[vi].groups:
                    bn=obj.vertex_groups[g.group].name
                    deform=rig.pose.bones[bn].matrix@rig.data.bones[bn].matrix_local.inverted()
                    expected+=(deform.to_3x3()@rest.normal)*g.weight
            if expected.length>1.e-8:
                dot=expected.normalized().dot(poly.normal);mindot=min(mindot,dot)
                if dot<-.1:inverted.append(poly.index)
        record={'name':name,'area_ratio_min':minarea,'normal_dot_min':mindot,'possible_fold_faces':inverted,'zero_area_faces':zero}
        if name=='GravityShirt':
            points=[projected_pixel(scene,camera,e.matrix_world@v.co) for v in mesh.vertices]
            record['projected_bbox']=[min(p[0] for p in points),min(p[1] for p in points),max(p[0] for p in points),max(p[1] for p in points)]
            hem_group=obj.vertex_groups['garment.hem'].index
            hem_ids=[v.index for v in obj.data.vertices if any(g.group==hem_group and g.weight>.99 for g in v.groups)]
            hp=[points[i] for i in hem_ids]
            record['hem_projected_bbox']=[min(p[0] for p in hp),min(p[1] for p in hp),max(p[0] for p in hp),max(p[1] for p in hp)]
        row['meshes'].append(record);e.to_mesh_clear()
        for mod,state in disabled:mod.show_viewport=state
    rows.append(row)
source=ROOT/'volumetric/character.py'
report={'status':'STRUCTURAL_CANDIDATE_REQUIRES_ACTUAL_GITHUB_VISUAL_QA','version':VERSION,'blender':bpy.app.version_string,
        'bone_count':len(rig.data.bones),'mesh_count':len(actor['objects']),
        'character_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'garment_boundary_loops':loops,'nonmanifold_edges':sum(n>2 for n in edge_count.values()),
        'frames':rows,'method':'Fresh actual Blender actor, four bounded poses; evaluated mesh and native camera projection only. No local render and no save.'}
path=ROOT/'outputs/validation/r03_actor_bounded_check.json'
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
