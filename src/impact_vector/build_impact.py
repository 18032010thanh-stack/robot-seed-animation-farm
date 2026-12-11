"""Native traced-vector reconstruction of the reference graphic flash."""
import argparse,base64,json,sys,zlib
from pathlib import Path
import bpy

def rgba(h):
    v=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1,)

def build(frame,output,blend=None,resolution=(1920,1080),samples=16):
    assert 192<=frame<195
    asset=json.loads(zlib.decompress(base64.b85decode(Path(__file__).with_name('impact_geometry.z85').read_bytes().strip())))
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples
    sc.cycles.seed=192194;sc.cycles.use_denoising=False;sc.cycles.max_bounces=1
    sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x,sc.render.resolution_y=resolution;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.fps=30
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    cam=bpy.data.objects.new('Source graphic camera',bpy.data.cameras.new('Source graphic camera'));bpy.context.collection.objects.link(cam)
    cam.location=(480,270,1200);cam.data.type='ORTHO';cam.data.ortho_scale=960;cam.data.clip_end=2400;sc.camera=cam
    for i,g in enumerate(asset['groups']):
        mesh=bpy.data.meshes.new(f'Impact vector colour group {i:02}')
        mesh.from_pydata([(x/16,540-y/16,0) for x,y in g['coordinates16']],[],g['triangles']);mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(obj)
        material=bpy.data.materials.new(f'Source polarity pair {i:02}');material.use_nodes=True
        n=material.node_tree.nodes;n.clear();em=n.new('ShaderNodeEmission');out=n.new('ShaderNodeOutputMaterial');material.node_tree.links.new(em.outputs[0],out.inputs[0])
        for f,colour in [(193,g['colours'][0]),(194,g['colours'][0]),(195,g['colours'][1])]:
            em.inputs[0].default_value=rgba(colour);em.inputs[0].keyframe_insert(data_path='default_value',frame=f)
        mesh.materials.append(material);obj['source_components']=g['components'];obj['asset_method']=asset['method']
    for action in bpy.data.actions:
        curves=list(action.fcurves) if hasattr(action,'fcurves') else [f for la in action.layers for st in la.strips for bag in st.channelbags for f in bag.fcurves]
        for c in curves:
            for k in c.keyframe_points:k.interpolation='CONSTANT'
    sc.frame_start=193;sc.frame_end=195;sc.frame_set(frame+1)
    sc['source_sha256']=asset['source_sha256'];sc['source_range_exclusive']=[192,195]
    sc['authorship']=asset['method'];sc['visual_approved']=False;sc['source_geometry_vertices']=asset['vertices']
    sc.render.filepath=str(Path(output).resolve());Path(output).parent.mkdir(parents=True,exist_ok=True)
    if blend:Path(blend).parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(Path(blend).resolve()))
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--frame',type=int,required=True);p.add_argument('--output',required=True);p.add_argument('--blend');p.add_argument('--resolution',default='1920x1080');p.add_argument('--samples',type=int,default=16)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);build(a.frame,a.output,a.blend,tuple(map(int,a.resolution.split('x'))),a.samples)
