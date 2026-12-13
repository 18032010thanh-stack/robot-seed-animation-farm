"""Verified contiguous shot batch. Pack rendered Blender frames only."""
import json,sys,hashlib,subprocess,os
from pathlib import Path
from PIL import Image
import imageio_ffmpeg
idx=int(sys.argv[1])
cfg=json.load(open('batch.json'))
frames=cfg['sets'][idx]
assert frames==sorted(set(frames))
folder=Path('rendered');info=json.loads((folder/'log.json').read_text())
for f in frames:
 p=folder/f'{f:04d}.png'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==info[str(f)]['sha256']
 with Image.open(p) as im:
  assert im.size==(1920,1080);im.verify()
# Map noncontiguous correction exposures into a compact spool, retaining the original IDs in the manifest.
spool=Path('spool');spool.mkdir(exist_ok=True)
for i,f in enumerate(frames):
 dest_file=spool/f'{i:04d}.png'
 if dest_file.exists():dest_file.unlink()
 os.link(folder/f'{f:04d}.png',dest_file)
dest=Path('delivery');dest.mkdir(exist_ok=True)
out=dest/f'part{idx:02d}.mp4';exe=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([exe,'-y','-v','error','-framerate','30','-start_number','0','-i','spool/%04d.png','-frames:v',str(len(frames)),'-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','4','-preset','fast','-crf','9','-maxrate','30M','-bufsize','32M','-movflags','+faststart','-an',str(out)],check=True)
subprocess.run([exe,'-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
(dest/f'part{idx:02d}.json').write_text(json.dumps(dict(sha256=hashlib.sha256(out.read_bytes()).hexdigest(),commit=os.environ.get('GITHUB_SHA'),frames=info),indent=1))
