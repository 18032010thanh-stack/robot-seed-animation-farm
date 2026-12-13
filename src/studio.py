"""Build a standalone Blender 4.3 project using the saved lossless layers."""
import bpy,os,sys,csv
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from blend import make
s,ims=make()
s.render.use_sequencer=False
s.render.filepath='//renders/'
for p,im in ims.items():
 tex=bpy.data.objects['02 | Exposure gate'].data.materials[0].node_tree.nodes[p]
 a=bpy.data.images.load(str(root/'Cels'/p/'0001.png'))
 a.name='Sequence • '+p;a.source='SEQUENCE';a.alpha_mode='CHANNEL_PACKED';a.colorspace_settings.name='Non-Color'
 tex.image=a
 user=tex.image_user;user.frame_start=1;user.frame_duration=1800;user.frame_offset=0;user.use_auto_refresh=True;user.use_cyclic=False
 bpy.data.images.remove(im)
for path in sorted(src.glob('*.py')):
 bpy.data.texts.load(str(path),internal=True)
for name in ['shots.tsv','README.md','audio.md']:
 if (root/name).exists():bpy.data.texts.load(str(root/name),internal=True)
def marks(sc):
 for i,row in enumerate(csv.reader(open(root/'shots.tsv'),delimiter='\t')):
  sc.timeline_markers.new('%02d %s'%(i+1,row[1]),frame=int(row[0])+1)
marks(s)
s['Exposure']='f = Blender frame - 1'
s['Source']='Procedural 2D cel animation. Back, actors and front are independent animated PNG sequences.'
s['Edit']='Use the Shader Editor to adjust the layer mix. Source motion controls are saved in text blocks and src/.'
s.frame_set(193)
if (root/'Gravity_60s.mp4').exists():
 cut=bpy.data.scenes.new('01 | Watch 60 seconds')
 cut.frame_start=1;cut.frame_end=1800;cut.render.resolution_x=1920;cut.render.resolution_y=1080;cut.render.resolution_percentage=100;cut.render.fps=30
 cut.view_settings.view_transform='Standard';cut.render.filepath='//review/'
 vs=cut.sequence_editor_create().sequences
 vs.new_movie('Blender | 1800 frames',str(root/'Gravity_60s.mp4'),1,1)
 vs.new_sound('Original AAC',str(root/'audio'/'mix.m4a'),2,1)
 marks(cut);cut.frame_set(193)
 s.name='02 | Editable layers'
 bpy.context.window.scene=cut
 area=max(bpy.context.screen.areas,key=lambda a:a.width*a.height);area.type='SEQUENCE_EDITOR';area.spaces.active.view_type='SEQUENCER_PREVIEW'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Gravity.blend'),compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Gravity.blend'),compress=True)
