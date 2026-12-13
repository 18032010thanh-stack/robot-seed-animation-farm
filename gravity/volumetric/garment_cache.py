"""Attach the preserved R08c full-shot native garment cache; never simulate.

Call immediately after build_actor and before outlines, contours or face.
All picture frames already exist as absolute shape keys, so a chunk's frame
range or FX scope cannot alter the cloth history. This is an unapproved
research garment, not a contact or source-silhouette acceptance.
"""
from __future__ import annotations
import hashlib,json
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

VERSION='gravity_r08c_preserved_garment_cache_attachment_1'
OBJECTS=('GravityShirt','GravityNeckBinding','GravityCuffBinding.L','GravityCuffBinding.R')

def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def attach_cached_garment(actor,shot,cache_root,expected_source_sha256,expected_commit,source_dir=None):
    """Return receipt, replace four garment objects, keep current actor/rig.

    cache_root contains manifest.json and exactly four rise/cup native blends.
    source_dir defaults to the package containing the current character.py;
    its geometry/pose dependency hashes must match the once-baked artifact.
    Material, lighting, face and FX changes are deliberately outside that
    compatibility check because they do not change collision trajectories.
    """
    if shot not in ('rise','cup'):raise ValueError('No R08c garment cache for '+str(shot))
    cache_root=Path(cache_root);manifest_path=cache_root/'manifest.json'
    manifest=json.loads(manifest_path.read_text())
    if manifest.get('schema')!='gravity_r08c_preserved_native_cache_1':
        raise ValueError('Unrecognized garment cache manifest')
    if not expected_source_sha256 or manifest.get('source_sha256')!=expected_source_sha256:
        raise ValueError('Garment cache source identity mismatch')
    if not expected_commit or manifest.get('commit')!=expected_commit:
        raise ValueError('Garment cache commit mismatch')
    if bpy.app.version[:3]!=(4,3,2) or manifest.get('blender_version')!='4.3.2':
        raise ValueError('Garment cache requires Blender4.3.2')
    if manifest.get('external_reference_images')!=0:
        raise ValueError('Reference image input is forbidden')
    expected_files={s+'/'+s+'_'+suffix+'.blend' for s in ('rise','cup') for suffix in ('native_prebake','cached_absolute')}
    if {r['path'] for r in manifest['files']}!=expected_files:
        raise ValueError('Unexpected cache artifact file inventory')
    if source_dir is None:
        from volumetric import character
        source_dir=Path(character.__file__).resolve().parent
    source_dir=Path(source_dir)
    for name,expected in manifest['geometry_pose_dependencies'].items():
        if _sha(source_dir/name)!=expected:
            raise ValueError('Garment cache geometry/pose dependency mismatch: '+name)
    spec=manifest['shots'][shot];path=cache_root/spec['path']
    if _sha(path)!=spec['sha256']:raise ValueError('Garment cache blend SHA mismatch')
    rig=actor['rig'];collection=actor['collection'];mats=actor['materials']
    if len(rig.data.bones)!=58:raise ValueError('R08c requires the retained58-bone rig')
    rest={b.name:{'head':list(b.head_local),'tail':list(b.tail_local),'parent':b.parent.name if b.parent else None,'matrix':[list(r) for r in b.matrix_local]} for b in rig.data.bones}
    rest_sha=hashlib.sha256(json.dumps(rest,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if rest_sha!=manifest['rig_rest_sha256']:
        raise ValueError('Garment cache rest skeleton mismatch')
    target_error=max((rig.pose.bones[name].head-Vector(point)).length for name,point in manifest['actor_build_targets'].items())
    if target_error>1.e-5:raise ValueError('Attach immediately after build_actor: current rig targets mismatch')
    expected_range={'rise':[8058,8117],'cup':[7954,7994]}[shot]
    if spec['range']!=expected_range or spec['frames']!=expected_range[1]-expected_range[0]+1:
        raise ValueError('Garment cache is not the complete supported shot')
    for name in OBJECTS:
        old=bpy.data.objects.get(name)
        if old is None:raise ValueError('Expected original garment missing: '+name)
        if any(o.get('gravity_outline_source')==name for o in bpy.data.objects):
            raise ValueError('Attach garment before any garment outline is created')
    # Validate the external object list before replacing the current garment.
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        if any(name not in src.objects for name in OBJECTS):
            raise ValueError('Incomplete preserved garment objects')
        dst.objects=list(OBJECTS)
    imported=list(dst.objects)
    if any(i.source in ('FILE','MOVIE','SEQUENCE') for i in bpy.data.images):
        raise ValueError('Appended garment cache contains an external image input')
    for obj in imported:
        if obj is None or obj.type!='MESH':raise ValueError('Invalid garment cache object')
        if any(m.type in ('CLOTH','ARMATURE') for m in obj.modifiers):
            raise ValueError('Preserved garment must contain no live simulation/skin')
        keys=obj.data.shape_keys
        if keys is None or keys.use_relative or len(keys.key_blocks)!=spec['frames']+1:
            raise ValueError('Missing full-shot absolute shape cache')
        if keys.animation_data is None or keys.animation_data.action is None:
            raise ValueError('Absolute cache has no source-frame playback action')
        keyed=[int(round(p.co.x)) for c in keys.animation_data.action.fcurves if c.data_path=='eval_time' for p in c.keyframe_points]
        if keyed!=list(range(*[spec['range'][0],spec['range'][1]+1])):
            raise ValueError('Absolute cache frame keys are incomplete or out of range')
        if json.loads(obj['gravity_cloth_cache_source_range'])!=spec['range']:
            raise ValueError('Cache object source-range metadata mismatch')
    for name in OBJECTS:
        old=bpy.data.objects[name]
        actor['objects'].remove(old)
        if old in actor.get('outline_objects',[]):actor['outline_objects'].remove(old)
        bpy.data.objects.remove(old,do_unlink=True)
    parents=set()
    for name,obj in zip(OBJECTS,imported):
        if obj.parent is not None:parents.add(obj.parent)
        obj.name=name
        if collection not in obj.users_collection:collection.objects.link(obj)
        obj.parent=rig;obj.parent_type='OBJECT';obj.parent_bone=''
        obj.matrix_parent_inverse=Matrix.Identity(4);obj.matrix_basis=Matrix.Identity(4)
        obj.data.materials.clear();obj.data.materials.append(mats['shirt' if name=='GravityShirt' else 'ink'])
        obj['gravity_cache_manifest_sha256']=_sha(manifest_path)
        obj['gravity_cache_blend_sha256']=spec['sha256']
        obj['gravity_cache_status']='RESEARCH_CACHE_NOT_VISUAL_OR_CONTACT_PASS'
        actor['objects'].append(obj)
    # The appended source rig is only a library parent dependency. It must
    # not drive the new actor or leave an additional visible skeleton.
    for parent in parents:
        if parent!=rig and parent.users==0:bpy.data.objects.remove(parent)
    actor['outline_objects'].append(imported[0])
    actor['mesh_topology']={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in actor['objects']}
    receipt={'version':VERSION,'shot':shot,'source_range':spec['range'],
             'embedded_frames':spec['frames'],'blend_sha256':spec['sha256'],
             'manifest_sha256':_sha(manifest_path),'adapter_sha256':_sha(__file__),
             'geometry_pose_dependencies':manifest['geometry_pose_dependencies'],
             'source_sha256':expected_source_sha256,'commit':expected_commit,
             'blender_version':manifest['blender_version'],'external_reference_images':0,
             'rig_rest_sha256':rest_sha,'actor_build_target_error_m':target_error,
             'objects':list(OBJECTS),'full_shot_cache_independent_of_fx_scope':True,
             'runtime_cloth_modifiers':0,'runtime_garment_armature_modifiers':0,
             'status':'REVIEWED_LOCAL_CLEARANCE_EXCEPTION_NOT_VISUAL_PASS',
             'contact_status':'UNAPPROVED_NEAREST_NORMAL_PROBES_ARE_NOT_POSITIVE_CONTACT_PASS',
             'source_visual_status':'ACTUAL_GITHUB_SOURCE_COMPARISON_REQUIRED'}
    receipts=actor.setdefault('surface_receipts',{})
    if 'neckline_anchor' in receipts:
        receipts['previous_replaced_garment_neckline_anchor']=receipts.pop('neckline_anchor')
    receipts['garment_cache']=receipt
    metrics=actor.setdefault('structure_metrics',{})
    metrics.update(mesh_objects=len(actor['objects']),
        vertices=sum(len(o.data.vertices) for o in actor['objects']),
        faces=sum(len(o.data.polygons) for o in actor['objects']),
        armature_deformed_meshes=sum(any(m.type=='ARMATURE' for m in o.modifiers) for o in actor['objects']),
        garment_topology='R08c410vertex372quad_sewn_pattern_with_embedded_native_cloth')
    revision=metrics.setdefault('surface_revision',{})
    if 'neckline_anchor' in revision:
        revision['previous_replaced_garment_neckline_anchor']=revision.pop('neckline_anchor')
    revision['garment_cache']=receipt
    actor['garment_cache']=receipt
    bpy.context.view_layer.update()
    return receipt
