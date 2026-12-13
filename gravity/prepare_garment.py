"""Prepare exactly one native cloth cache for each complete supported shot.

Install beside build_volume.py; install the four helper modules in volumetric.
Run Blender4.3.2 -b --python prepare_garment.py -- --cache-root PATH
    --source-sha256 SID --commit COMMIT
This command does not render images. Frame jobs must consume its artifact and
must never invoke cloth physics as a missing-cache fallback.
"""
from __future__ import annotations
import argparse,hashlib,json,math,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for path in (ROOT,ROOT/'legacy_contours',ROOT/'volumetric'):
    sys.path.insert(0,str(path))
import bpy
from mathutils.bvhtree import BVHTree
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.character import build_actor,set_pose
from volumetric.materials import make_materials
from volumetric.camera import make_camera,set_camera
from volumetric.cup_stage import cup_state
from volumetric.garment_cage import replace_garment
from volumetric.garment_bake import bake_shot,coords
from build_volume import source_id

DEPENDENCIES=('character.py','hand_cage.py','torso_neck.py','neckline_anchor.py','pants_cage.py','cup_stage.py')

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def mesh_hash(obj):
    return hashlib.sha256(json.dumps([list(v.co) for v in obj.data.vertices]).encode()).hexdigest()

def rest_spec(rig):
    return {b.name:{'head':list(b.head_local),'tail':list(b.tail_local),
            'parent':b.parent.name if b.parent else None,
            'matrix':[list(r) for r in b.matrix_local]} for b in rig.data.bones}

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def world_tree(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
    tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons])
    ev.to_mesh_clear();return tree

def prepare(output_root,expected_source_sha256,expected_commit):
    if bpy.app.version[:3]!=(4,3,2):raise RuntimeError('Native garment cache requires Blender4.3.2')
    actual_sid=source_id()
    if actual_sid!=expected_source_sha256:raise RuntimeError('Prepare source identity mismatch')
    github_commit=os.environ.get('GITHUB_SHA')
    if not expected_commit or (github_commit and expected_commit!=github_commit):raise RuntimeError('Prepare commit mismatch')
    output_root=Path(output_root)
    if output_root.exists() and any(output_root.iterdir()):raise RuntimeError('Cache output must be empty; refuse a repeated bake/overwrite')
    output_root.mkdir(parents=True,exist_ok=True)
    manifest={'schema':'gravity_r08c_preserved_native_cache_1','source_sha256':actual_sid,
              'commit':expected_commit,'blender_version':'4.3.2','external_reference_images':0,
              'status':'REVIEWED_LOCAL_CLEARANCE_EXCEPTION_NOT_VISUAL_PASS',
              'contact_status':'UNAPPROVED_NEAREST_NORMAL_PROBES_ARE_NOT_POSITIVE_CONTACT_PASS',
              'geometry_pose_dependencies':{n:sha(ROOT/'volumetric'/n) for n in DEPENDENCIES},
              'research_exception':{'old_guard_m':.035,'reviewed_guard_m':.045,
                 'cumulative_guard_m':.045,'clearance_m':.012,'true_inside_qualification_required':True,
                 'original_35mm_failure_preserved':True,'source_visual_pass':False},
              'shots':{},'files':[]}
    started=time.monotonic()
    for shot,first,last,risks in (('rise',8058,8117,(8058,8064,8117)),('cup',7954,7994,(7954,7969,7994))):
        bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
        scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
        actor=build_actor(make_materials());rig=actor['rig'];camera=make_camera(scene)
        rest=rest_spec(rig);rest_sha=digest(rest)
        targets={p.name:list(p.head) for p in rig.pose.bones}
        if 'rig_rest_sha256' not in manifest:
            manifest['rig_rest_sha256']=rest_sha;manifest['actor_build_targets']=targets
        elif manifest['rig_rest_sha256']!=rest_sha:raise RuntimeError('Actor rest skeleton differs between shots')
        unchanged={o.name:mesh_hash(o) for o in actor['objects'] if o.name not in ('GravityShirt','GravityNeckBinding') and not o.name.startswith('GravityCuffBinding.')}
        state=replace_garment(actor,profile='cloth_cache');shirt=state['shirt']
        if state['neutral_clearance']['status']!='REVIEWED_LOCAL_CLEARANCE_EXCEPTION_NOT_VISUAL_PASS':
            raise RuntimeError('Reviewed45mm canonical clearance gate failed')
        baked=bake_shot(actor,state,shot,first,last,set_pose,cup_state,output_root/shot)
        deferred=[(m,m.show_viewport) for m in shirt.modifiers]
        for m,_ in deferred:m.show_viewport=False
        replay=[]
        for frame in reversed(risks):
            scene.frame_set(frame);bpy.context.view_layer.update()
            error=max((a-b).length for a,b in zip(coords(shirt),state['baked_samples'][frame-first]))
            if error>1.e-6:raise RuntimeError('Embedded garment cache replay mismatch')
            replay.append({'frame':frame,'max_local_cache_error_m':error})
        for m,value in deferred:m.show_viewport=value
        pose_rows=[]
        for frame in risks:
            scene.frame_set(frame);set_camera(camera,frame,shot);bpy.context.view_layer.update()
            ev=shirt.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
            finite=all(math.isfinite(x) for v in mesh.vertices for x in v.co)
            zero=sum(p.area<1.e-10 for p in mesh.polygons);count=len(mesh.vertices);ev.to_mesh_clear()
            if not finite or zero:raise RuntimeError('Invalid evaluated cached garment geometry')
            trees=[world_tree(bpy.data.objects[n]) for n in ('GravityConnectedPants','GravityTorsoNeck')]
            probes=flags=0
            for index,pin in enumerate(state['pins']):
                if pin!=0 or index>=17*6:continue
                probes+=1;point=shirt.matrix_world@state['baked_samples'][frame-first][index]
                gaps=[]
                for tree in trees:
                    nearest,normal,_,distance=tree.find_nearest(point)
                    if nearest is not None:gaps.append((point-nearest).dot(normal))
                flags+=any(gap<-.004 for gap in gaps)
            pose_rows.append({'frame':frame,'evaluated_vertices':count,'all_finite':finite,
                'zero_area_faces':zero,'nearest_normal_probe_count':probes,'negative_gap_flags':flags,
                'positive_contact_pass':False,'qualification':'Bounded signs do not establish collision-free or source-matching drape.'})
        if rest_spec(rig)!=rest:raise RuntimeError('Garment preparation changed the skeleton')
        if unchanged!={o.name:mesh_hash(o) for o in actor['objects'] if o.name in unchanged}:
            raise RuntimeError('Garment preparation changed another actor mesh')
        if any(i.source in ('FILE','MOVIE','SEQUENCE') for i in bpy.data.images):raise RuntimeError('Unexpected external image input')
        cached=output_root/shot/(shot+'_cached_absolute.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(cached),compress=True)
        manifest['shots'][shot]={'range':[first,last],'frames':last-first+1,
            'path':cached.relative_to(output_root).as_posix(),'sha256':sha(cached),
            'garment_objects':['GravityShirt','GravityNeckBinding','GravityCuffBinding.L','GravityCuffBinding.R'],
            'base_vertices':len(shirt.data.vertices),'base_faces':len(shirt.data.polygons),
            'shape_key_count':len(shirt.data.shape_keys.key_blocks),'native_bake_count':1,
            'native_cloth_modifiers_after_embedding':sum(m.type=='CLOTH' for m in shirt.modifiers),
            'armature_modifiers_after_embedding':sum(m.type=='ARMATURE' for m in shirt.modifiers),
            'reviewed_clearance':state['neutral_clearance'],'bake':baked,
            'qa':{'risk_poses':pose_rows,'reverse_replay':replay,'retained_bone_count':58,
                  'rest_unchanged':True,'other_actor_geometry_unchanged':True,'positive_contact_pass':False}}
    expected={s+'/'+s+'_'+suffix+'.blend' for s in ('rise','cup') for suffix in ('native_prebake','cached_absolute')}
    actual={p.relative_to(output_root).as_posix() for p in output_root.rglob('*') if p.is_file()}
    if actual!=expected:raise RuntimeError('Unexpected file in garment cache artifact')
    manifest['files']=[{'path':name,'sha256':sha(output_root/name),'bytes':(output_root/name).stat().st_size} for name in sorted(expected)]
    manifest['prepare_seconds']=time.monotonic()-started
    (output_root/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('GARMENT_CACHE_PREPARED',json.dumps({'source_sha256':actual_sid,'commit':expected_commit,'shots':['rise','cup'],'frames':101,'status':manifest['status']}),flush=True)
    return manifest

if __name__=='__main__':
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache-root',required=True)
    parser.add_argument('--source-sha256',required=True)
    parser.add_argument('--commit',required=True)
    args=parser.parse_args(argv)
    prepare(args.cache_root,args.source_sha256,args.commit)
