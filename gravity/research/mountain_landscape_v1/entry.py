"""Source-closed Gravity V1 mountain family; Blender imagery is GitHub only.

Build once, key all 97 in-scope source states, save, reopen with scripts
disabled and compare every state plus native geometry/attributes. A successful
build is not a graphics, motion, similarity or final-video approval.
"""
from __future__ import annotations
from array import array
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
VERSION='GRAVITY_V1_MOUNTAIN_LANDSCAPE_NATIVE_1'
FRAMES=tuple(range(21646,21714))+tuple(range(21716,21745))


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_identity():
    closure=json.loads((HERE/'source_closure.json').read_text());digest=hashlib.sha256()
    for relative,expected in sorted(closure['files'].items()):
        path=ROOT/relative;raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:raise RuntimeError('Frozen mountain source changed: '+relative)
        digest.update(relative.encode()+b'\0'+raw)
    return digest.hexdigest(),closure


def capture(scene):
    import bpy
    objects={}
    for obj in sorted(scene.objects,key=lambda o:o.name):
        row={'matrix':[list(r) for r in obj.matrix_world],'hidden':bool(obj.hide_render)}
        if obj.type=='CAMERA':row['lens_mm']=obj.data.lens
        if obj.type=='LIGHT':row['energy']=obj.data.energy
        if obj.type in {'MESH','CURVE'} and obj.data.shape_keys:
            row['shape_values']={k.name:k.value for k in obj.data.shape_keys.key_blocks}
        objects[obj.name]=row
    field=bpy.data.node_groups['MOUNTAIN native world illumination and clearance']
    values={n.name:n.outputs[0].default_value for n in field.nodes if n.bl_idname=='ShaderNodeValue'}
    values['native_exposure_wash']=scene.node_tree.nodes['Source event exposure wash'].inputs[0].default_value
    return {'objects':objects,'field_and_effect_values':values}


def capture_scope(scene):
    import bpy
    result={}
    for f in FRAMES:
        scene.frame_set(f);bpy.context.view_layer.update();result[str(f)]=capture(scene)
    return result


def difference(a,b):
    if type(a)!=type(b):raise RuntimeError('Saved native type mismatch')
    if isinstance(a,dict):
        if a.keys()!=b.keys():raise RuntimeError('Saved native object/field mismatch')
        return max((difference(a[k],b[k]) for k in a),default=0.)
    if isinstance(a,list):
        if len(a)!=len(b):raise RuntimeError('Saved native array mismatch')
        return max((difference(x,y) for x,y in zip(a,b)),default=0.)
    if isinstance(a,(str,bool)):
        if a!=b:raise RuntimeError('Saved native visibility mismatch')
        return 0.
    return abs(a-b)


def mesh_digest():
    import bpy
    h=hashlib.sha256()
    for mesh in sorted(bpy.data.meshes,key=lambda m:m.name):
        h.update(mesh.name.encode()+b'\0')
        coords=array('f',[0.])* (len(mesh.vertices)*3);mesh.vertices.foreach_get('co',coords);h.update(coords.tobytes())
        ids=array('i',[0])*len(mesh.loops);mesh.loops.foreach_get('vertex_index',ids);h.update(ids.tobytes())
        mids=array('i',[0])*len(mesh.polygons);mesh.polygons.foreach_get('material_index',mids);h.update(mids.tobytes())
        if mesh.shape_keys:
            for key in mesh.shape_keys.key_blocks:
                h.update(key.name.encode()+b'\0');key.data.foreach_get('co',coords);h.update(coords.tobytes())
        if 'TreePigment' in mesh.color_attributes:
            colors=array('f',[0.])* (len(mesh.vertices)*4);mesh.color_attributes['TreePigment'].data.foreach_get('color',colors);h.update(colors.tobytes())
        if 'TreeRadius' in mesh.attributes:
            radius=array('f',[0.])*len(mesh.vertices);mesh.attributes['TreeRadius'].data.foreach_get('value',radius);h.update(radius.tobytes())
    for curve in sorted(bpy.data.curves,key=lambda c:c.name):
        h.update(curve.name.encode()+b'\0')
        for spline in curve.splines:
            values=array('f',[0.])* (len(spline.points)*4);spline.points.foreach_get('co',values);h.update(values.tobytes())
    return h.hexdigest()


def build_scene():
    import bpy
    from research.mountain_landscape_v1 import environment
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    scene.name='MountainLandscapeNative';cfg=json.loads((ROOT/'render_config.json').read_text())
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=cfg['samples'];scene.cycles.seed=cfg['seed']
    scene.cycles.use_animated_seed=False;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
    scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2;scene.cycles.transparent_max_bounces=128
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1.;scene.render.use_motion_blur=False;scene.render.film_transparent=False
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform=cfg['view_transform'];scene.view_settings.look=cfg['look'];scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
    scene.frame_start=FRAMES[0];scene.frame_end=FRAMES[-1]
    world=bpy.data.worlds.new('MOUNTAIN diffuse sky fill');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.18,.25,.44,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35;scene.world=world
    scene.use_nodes=True;t=scene.node_tree;t.nodes.clear()
    layer=t.nodes.new('CompositorNodeRLayers');layer.name='Genuine native mountain render'
    glow=t.nodes.new('CompositorNodeGlare');glow.name='Native luminous point and fracture optical glow';glow.glare_type='FOG_GLOW';glow.quality='HIGH';glow.threshold=1.5;glow.size=9;glow.mix=0
    wash=t.nodes.new('CompositorNodeMixRGB');wash.name='Source event exposure wash';wash.blend_type='MIX';wash.inputs[0].default_value=0;wash.inputs[2].default_value=(.91,.90,1.,1.)
    out=t.nodes.new('CompositorNodeComposite');t.links.new(layer.outputs['Image'],glow.inputs['Image']);t.links.new(glow.outputs['Image'],wash.inputs[1]);t.links.new(wash.outputs[0],out.inputs['Image'])
    state=environment.build(scene)
    return scene,state,environment


def main():
    if '--source-id' in sys.argv:print(source_identity()[0]);return
    parser=argparse.ArgumentParser();parser.add_argument('--start',required=True,type=int);parser.add_argument('--end',required=True,type=int)
    parser.add_argument('--out',required=True,type=Path);parser.add_argument('--save-scene',action='store_true');parser.add_argument('--build-only',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if args.start>args.end or any(f not in FRAMES for f in range(args.start,args.end+1)):
        raise ValueError('Only 21646–21713 or 21716–21744; source21714/21715 have an independent frozen entry')
    if not args.build_only and os.environ.get('GITHUB_ACTIONS')!='true':raise RuntimeError('All Blender imagery must render on GitHub Actions')
    sid,closure=source_identity();started=time.perf_counter()
    import bpy
    scene,state,environment=build_scene();structural=environment.validate(state);expected=capture_scope(scene);geometry=mesh_digest()
    scene['pipeline']=VERSION;scene['source_dependency_sha256']=sid;scene['candidate_status']='FIRST_NATIVE_LANDSCAPE_ACTUAL_VISUAL_QA_OPEN'
    scene['source_shots']='PART11_013,PART11_015';scene['excluded_source_frames']='21714,21715'
    durable=ROOT/'outputs'/('volume-'+sid[:16]);durable.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    scene.frame_set(args.start);blend=durable/f'mountain_landscape_{args.start}_{args.end}_animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),compress=True);scene_sha=sha(blend)
    del state
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()),use_scripts=False);scene=bpy.context.scene
    replay=capture_scope(scene);error=difference(expected,replay);replay_geometry=mesh_digest()
    if error>=3e-5 or geometry!=replay_geometry:raise RuntimeError('Saved native mountain replay/mesh equality failed')
    contract=json.loads((HERE/'shot_contract.json').read_text())
    common={'version':VERSION,'source_sha256':sid,'commit':os.environ.get('GITHUB_SHA','local-build-only'),'run_id':os.environ.get('GITHUB_RUN_ID'),
            'source_reference_sha256':environment.REFERENCE_SHA256,'source_closure_file_count':len(closure['files']),
            'runtime':bpy.app.version_string,'renderer':'CYCLES','device':'CPU','samples':scene.cycles.samples,'size':[1920,1080],'picture_fps':30,
            'implemented_animation_scopes':[[21646,21713],[21716,21744]],'excluded_source_frames':[21714,21715],
            'native_baked_frames':len(FRAMES),'saved_scene_sha256':scene_sha,'native_mesh_attributes_sha256':geometry,
            'saved_scene_replay_maximum_error':error,'build_seconds':time.perf_counter()-started,
            'source_image_inputs':0,'external_reference_images':0,'local_render_calls':0,'runtime_private_reference_reads':0,
            'full_scene_animation_complete':True,'actual_native_render_viewed':False,'continuous_motion_compared':False,
            'G1':False,'G2':False,'G3':False,'structural':structural,'known_open':contract['open_risks']}
    for frame in range(args.start,args.end+1):
        scene.frame_set(frame);bpy.context.view_layer.update();receipt=dict(common,frame=frame,source_seconds=frame/30.,visual_status='FIRST_NATIVE_CONSTRUCTION_UNAPPROVED')
        if not args.build_only:
            path=args.out.resolve()/f'frame_{frame:06d}.png';scene.render.filepath=str(path);t=time.perf_counter()
            bpy.ops.render.render(write_still=True,scene=scene.name)
            if not path.is_file():raise RuntimeError('Missing actual native mountain image')
            receipt.update(render_seconds=time.perf_counter()-t,png_sha256=sha(path),bytes=path.stat().st_size)
        (durable/f'F{frame:06d}.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('MOUNTAIN_LANDSCAPE_RECEIPT',json.dumps({k:receipt.get(k) for k in ('frame','source_sha256','build_seconds','render_seconds','saved_scene_replay_maximum_error','G1','G2','G3')}),flush=True)
    if args.build_only:(HERE/'native_build_receipt.json').write_text(json.dumps(common,indent=2)+'\n')


if __name__=='__main__':main()
