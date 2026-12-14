"""Build-only native preservation proof; never renders an image."""
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path
import sys
import time

import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
OUT=Path(sys.argv[sys.argv.index('--')+1])
OUT.mkdir(parents=True,exist_ok=True)


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def digest_geometry(objects):
    values=[]
    for obj in objects:
        if obj.type!='MESH':continue
        matrix=obj.matrix_world
        vertices=[tuple(round(float(x),6) for x in (matrix@v.co)[:2])
                  for v in obj.data.vertices]
        polygons=[tuple(p.vertices) for p in obj.data.polygons]
        uvs={layer.name:[tuple(round(float(x),6) for x in v.uv)
                         for v in layer.data] for layer in obj.data.uv_layers}
        values.append(hashlib.sha256(json.dumps([vertices,polygons,uvs],
                      sort_keys=True,separators=(',',':')).encode()).hexdigest())
    return sorted(values)


def protect(base):
    for name in ('_right_opening_backdrop','_contact_pockets','_feet',
                 '_trousers','_upper_crop','_chalk'):
        original=getattr(base,name)
        def wrapped(p,frame,_original=original,_name=name):
            before=p._draw_count
            result=_original(p,frame)
            for o in p.collection.all_objects:
                if o.get('canvas_order',-1)>before:
                    o['native_proof_protected_component']=_name
            return result
        setattr(base,name,wrapped)


def protected(scene):
    return digest_geometry([o for o in scene.objects
                            if o.get('native_proof_protected_component')])


def camera(scene):
    return {'matrix':[list(row) for row in scene.camera.matrix_world],
            'orthographic_scale':scene.camera.data.ortho_scale,
            'resolution':[scene.render.resolution_x,scene.render.resolution_y]}


started=time.perf_counter()
baseline=load('insert_r09_baseline_proof',ROOT/'research/insert_r07/art.py')
protect(baseline.BASE)
sys.modules['closeup_native']=baseline
import build_closeup as driver
cfg=json.loads((ROOT/'render_config.json').read_text())
base_states={}
for f in (8118,8130,8137,8143):
    scene,_=driver.build(f,cfg)
    base_states[f]=(protected(scene),camera(scene))

candidate=load('insert_r09_candidate_proof',HERE/'art.py')
protect(candidate.retained.BASE)
driver.draw_closeup=candidate.draw_closeup
rows=[]
for f in range(8118,8144):
    scene,_=driver.build(f,cfg)
    assert not any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images)
    components=Counter(o.get('gravity_component') for o in scene.objects
                       if o.get('gravity_component'))
    expected_rings=2 if candidate.correction.pressure_state(f)[1]>0 else 0
    assert components.get('insert_transient_foot_pressure_ellipse',0)==expected_rings
    assert components['insert_floor_owned_pressure_bank']==1
    assert components['insert_rear_soft_impression']==1
    assert components['insert_front_irregular_impression']==2
    row={'frame':f,'components':dict(components),
         'pressure_state':candidate.correction.pressure_state(f),
         'external_images':0,'local_render_calls':0}
    if f in base_states:
        same=protected(scene)==base_states[f][0]
        same_camera=camera(scene)==base_states[f][1]
        assert same and same_camera,(f,same,same_camera)
        row.update(protected_actor_contact_chalk_xy_and_uv_exact=True,
                   protected_mesh_count=len(base_states[f][0]),camera_exact=True)
    if f==8137:
        path=OUT/'INSERT_FLOOR_R09_F008137_BUILD_ONLY.blend'
        before=digest_geometry(scene.objects)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
        assert before==digest_geometry(bpy.context.scene.objects)
        row['saved_scene_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        row['saved_xy_geometry_uv_equal']=True
    rows.append(row)
    print('R09_NATIVE_STATE',f,'rings',expected_rings,flush=True)

report={'schema':'gravity-native-build-proof/1',
        'source_sha256':json.loads((HERE/'source_closure.json').read_text())['source_sha256'],
        'status':'BUILD_ONLY_NOT_VISUALLY_APPROVED','frames':rows,
        'frame_count':len(rows),'seconds':time.perf_counter()-started,
        'floor_chart_anchor_frame':8130,
        'bank_to_floor_affine':candidate.correction.bank_to_floor_chart(),
        'local_render_calls':0,'G1':False,'G2':False,'G3':False,
        'limits':['All26 states independently rebuilt; the saved scene is one8137 snapshot, not animated26-frame proof.',
                  'The preserved actor/contact/chalk proof covers XY geometry, topology,UV and camera at4keys; no rendered-pixel equality is asserted.',
                  'New pressure timing and worn shapes are authored approximations requiring actual stills and continuous motion.',
                  'Whole basin shape, fill and actor foot silhouettes remain unapproved.']}
(HERE/'native_build_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print('R09_NATIVE_PROOF',report['source_sha256'],report['seconds'],flush=True)
