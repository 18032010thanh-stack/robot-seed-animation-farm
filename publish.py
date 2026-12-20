"""GitHub runner entry point for mix, stream verification and posting files."""
from pathlib import Path
import json
import subprocess as sp
import sys
from zipfile import ZipFile
from episodes.data import EPISODES

E=int(sys.argv[1]);D=EPISODES[E];LEN=D['duration']
def ff(*args,**kw):
    sp.run(['ffmpeg','-nostdin','-hide_banner','-v','error','-y',*map(str,args)],check=True,**kw)
sounds=next(Path('.').glob('kenney*/addons/*'))
types={'hit':'impact_metal_heavy_000.ogg','click':'impact_metal_light_001.ogg',
       'step':'footstep_concrete_001.ogg','drop':'impact_metal_medium_003.ogg',
       'finish':'impact_bell_heavy_001.ogg'}
cues={
    1: [(1.05,'click'),(7.95,'hit'),(9.35,'hit'),(11,'drop'),(22.2,'finish'),(24.45,'step')],
    2: [(1.2,'click'),(7.5,'drop'),(9.1,'hit'),(15.1,'click'),(18.2,'drop'),(21.9,'step'),(25.5,'finish')],
    3: [(1.1,'hit'),(5.1,'step'),(8.85,'hit'),(12.05,'drop'),(16,'click'),(22.35,'finish'),(25.8,'click')],
    4: [(.6,'click'),(4.9,'click'),(8.5,'drop'),(11.48,'hit'),(14.45,'click'),(19.65,'finish'),(25.1,'click')],
    5: [(.95,'step'),(3.66,'click'),(7.4,'click'),(10.1,'drop'),(13.9,'click'),(18.9,'hit'),(21,'finish'),(24.1,'step'),(26.5,'step')],
}[E]
inputs=['-ss',str(D['offset']),'-i','song.mp3']
filters=[f'[0:a]atrim=duration={LEN},asetpts=N/SR/TB,aresample=48000,volume=0.52,afade=t=in:d=0.17,afade=t=out:st={LEN-.85:.3f}:d=0.85[bed]']
labels=['[bed]']
for j,(at,kind) in enumerate(cues,1):
    inputs.extend(['-i',sounds/types[kind]])
    delay=round(at*1000)
    gain=.56 if kind in ('hit','finish') else .41
    filters.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain},adelay={delay}:all=1[s{j}]')
    labels.append(f'[s{j}]')
filters.append(''.join(labels)+f'amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.74:latency=1:level=0,volume=0.63[mix]')
ff(*inputs,'-filter_complex',';'.join(filters),'-map','[mix]','-c:a','aac','-b:a','192k','track.m4a')
folder=Path('publish')
folder.mkdir(exist_ok=True)
output=folder/(D['name']+'.mp4')
tags='#WILLFORGE #StickmanAnimation #Shorts'
credits='''Song: LXNGVX, Maestro Chives - Royalty Funk
Music provided by NoCopyrightSounds
Free Download/Stream: https://ncs.io/royaltyfunk

Sound effects: Impact Sounds by Kenney (CC0)
https://kenney.nl/assets/impact-sounds
Edited for timing and mixed for this short.'''
files={'title.txt':D['title'],'description.txt':f"{D['description']}\n\n{tags}\n\n{credits}",
       'hashtags.txt':tags,'tags.txt':D['tags'],'pinned-comment.txt':D['comment'],
       'cover-time.txt':f"{D['cover']} seconds"}
for name,content in files.items():(folder/name).write_text(content+'\n',encoding='utf-8')
ff('-i','picture.mp4','-i','track.m4a','-map','0:v','-map','1:a','-c','copy',
   '-metadata','title='+D['title'],'-metadata','comment='+files['description.txt'],
   '-movflags','+faststart',output)
ff('-ss',D['cover'],'-i',output,'-frames:v',1,'-q:v',2,folder/'cover.jpg')
probe=sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',output],text=True)
Path('probe.json').write_text(probe)
v,a=json.loads(probe)['streams']
assert (v['codec_name'],v['pix_fmt'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('h264','yuv420p',540,960,'60/1',LEN*60)
assert a['codec_name']=='aac' and abs(float(a['duration'])-LEN)<.035 and float(v['duration'])==LEN
with open('quality.log','w') as log:
    sp.run(['ffmpeg','-nostdin','-hide_banner','-xerror','-i',output,
            '-vf','blackdetect=d=0.23:pix_th=0.045,freezedetect=n=-62dB:d=0.5',
            '-af','volumedetect','-f','null','-'],check=True,stderr=log)
peak=next((line.rsplit('max_volume:',1)[1].strip().split()[0] for line in Path('quality.log').read_text().splitlines() if 'max_volume:' in line),None)
assert peak is not None and float(peak) < -1.0, f'insufficient output headroom: {peak}'
select='+'.join(f'eq(n,{round(t*60)})' for t in D['samples'])
ff('-i',output,'-vf',f"select='{select}',scale=136:242,tile=4x3",'-frames:v',1,'-q:v',2,'review.jpg')
with ZipFile('posting.zip','w') as z:
    for p in sorted(folder.iterdir()):z.write(p,p.name)
with ZipFile('posting.zip') as z:assert z.testzip() is None
