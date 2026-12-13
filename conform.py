import subprocess,os,shutil
from pathlib import Path
import imageio_ffmpeg as ff
from action import markers
from timeline import conform
import bpy
os.makedirs('master',exist_ok=True)
subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-y','-i','export/picture.mp4','-i','export/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=Per Floor | Guy’s Dream Garage','master/Per-Floor.mp4'],check=True)
shutil.copy('export/mix.wav','master/')
os.makedirs('audio',exist_ok=True)
for x in Path('export').iterdir():
    if x.suffix in ('.wav','.json'):shutil.copy(x,'audio/')
conform('master','Edit.blend',0,648,[('movie','Picture',1,0,'Per-Floor.mp4'),('sound','Master • 48 kHz',2,0,'mix.wav')],markers)
sc=bpy.context.scene
for name,f in markers[1:]:
    sc.frame_set(f+1)
    for strip in sc.sequence_editor.sequences_all:strip.select=strip.type=='MOVIE' and strip.frame_final_start<=f<strip.frame_final_end
    # Native VSE strips are split in time while sharing one source
    for strip in sc.sequence_editor.sequences_all:
        if strip.type=='MOVIE' and strip.select:strip.frame_final_end=f+1
    strip=sc.sequence_editor.sequences.new_movie(name,os.path.abspath('master/Per-Floor.mp4'),1,1)
    strip.filepath='//Per-Floor.mp4';strip.frame_offset_start=f
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('master/Edit.blend'),compress=True,relative_remap=False)
for strip in sc.sequence_editor.sequences_all:
    print(strip.name,strip.channel,strip.frame_final_start,strip.frame_final_end)
