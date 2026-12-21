from pathlib import Path
import json
import subprocess as sp
from zipfile import ZipFile
from scene import DURATION, FPS, FRAMES, SAMPLES

def ff(*args,**kw):
    sp.run(['ffmpeg','-nostdin','-hide_banner','-v','error','-y',*map(str,args)],check=True,**kw)

sfx=next(Path('.').glob('kenney*/addons/*'))
metal='impact_metal_heavy_000.ogg'
click='impact_metal_light_001.ogg'
plate='impact_plate_heavy_001.ogg'
soft='impact_soft_heavy_000.ogg'
bell='impact_bell_heavy_001.ogg'
step='footstep_concrete_001.ogg'
cues=[(.78,soft,.16),(1.52,click,.22),(2.65,metal,.71),(3.03,plate,.34),
      (5.22,click,.16),(7.14,plate,.24),(8.45,metal,.70),(8.87,soft,.48),
      (12.14,click,.18),(15.4,step,.46),(17.58,click,.29),(19.8,plate,.21),
      (21.9,plate,.26),(23.77,click,.31),(24.25,metal,.58),(24.34,bell,.36),
      (26.13,soft,.26),(27.05,step,.31),(29.93,step,.30),(31.53,step,.22)]
sources=['-ss','22.25','-i','song.mp3']
filters=[f"[0:a]atrim=duration={DURATION},asetpts=N/SR/TB,aresample=48000,volume='0.54-0.21*between(t,9,16.85)':eval=frame,afade=t=in:d=0.15,afade=t=out:st=37.0:d=1.0[bed]"]
outs=['[bed]']
for index,(time,name,gain) in enumerate(cues,1):
    sources.extend(['-i',sfx/name])
    stamp=round(time*1000)
    filters.append(f'[{index}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain},adelay={stamp}:all=1[c{index}]')
    outs.append(f'[c{index}]')
filters.append(''.join(outs)+f'amix=inputs={len(outs)}:normalize=0:duration=first,alimiter=limit=0.74:level=0:latency=1,volume=0.63[out]')
ff(*sources,'-filter_complex',';'.join(filters),'-map','[out]','-c:a','aac','-b:a','224k','sound.m4a')
directory=Path('publish')
directory.mkdir(exist_ok=True)
title='They Kept Pulling. Then One Looked Up. #Shorts'
tags='#WILLFORGE #StickmanAnimation #Shorts'
description='The door falls every time they let go. One worker spots a latch on the other side. Then he has to get someone to see it too.\n\nBelow the Wall • A WILLFORGE short\n\n'+tags+'''

Song: LXNGVX, Maestro Chives - Royalty Funk
Music provided by NoCopyrightSounds
Free Download/Stream: https://ncs.io/royaltyfunk

Sound effects: Impact Sounds by Kenney (CC0)
https://kenney.nl/assets/impact-sounds
Edited and mixed for this short.'''
for name,value in {'title':title,'description':description,'hashtags':tags,
    'tags':'below the wall, stickman animation, perseverance, change your approach, winged stickman, willforge',
    'pinned-comment':'When did you spot the latch on the other side?', 'cover-time':'22.88 seconds'}.items():
    (directory/(name+'.txt')).write_text(value+'\n',encoding='utf-8')
output=directory/'Below-the-Wall.mp4'
ff('-i','picture.mp4','-i','sound.m4a','-map','0:v','-map','1:a','-c','copy',
   '-metadata','title='+title,'-metadata','comment='+description,'-movflags','+faststart',output)
ff('-ss','22.88','-i',output,'-frames:v',1,'-q:v',2,directory/'cover.jpg')
probe=sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',output],text=True)
Path('probe.json').write_text(probe)
v,a=json.loads(probe)['streams']
assert (v['codec_name'],v['pix_fmt'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('h264','yuv420p',540,960,'60/1',FRAMES)
assert a['codec_name']=='aac' and abs(float(a['duration'])-DURATION)<.035 and float(v['duration'])==DURATION
with open('quality.log','w') as log:
    sp.run(['ffmpeg','-nostdin','-hide_banner','-xerror','-i',output,
            '-vf','blackdetect=d=0.23:pix_th=0.045,freezedetect=n=-62dB:d=0.5',
            '-af','volumedetect','-f','null','-'],check=True,stderr=log)
peak=next((l.rsplit('max_volume:',1)[1].split()[0] for l in Path('quality.log').read_text().splitlines() if 'max_volume:' in l),None)
assert peak is not None and float(peak)<-1,peak
select='+'.join(f'eq(n,{round(t*FPS)})' for t in SAMPLES)
ff('-i',output,'-vf',f"select='{select}',scale=142:252,tile=5x4",'-frames:v',1,'-q:v',2,'review.jpg')
with ZipFile('posting.zip','w') as z:
    for p in sorted(directory.iterdir()):z.write(p,p.name)
with ZipFile('posting.zip') as z:assert z.testzip() is None
