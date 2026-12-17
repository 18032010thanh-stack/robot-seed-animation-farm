"""Composite native Blender layers and original-style UI; stream directly into FFmpeg."""
import argparse,json,subprocess,os,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path.cwd()))
from src.ep05_r06_video import state, prop_state, CAPTIONS, FINAL
p=argparse.ArgumentParser();p.add_argument('--in',dest='inp',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
m=json.loads((a.inp/'atlas.json').read_text());font_path='assets/fonts/Oswald_700Bold.ttf'
cache={};plates={};atlas=None;current=None
def label(st,size,width,color,exact=False):
 key=(st,size,width,color,exact)
 if key in cache:return cache[key]
 font=ImageFont.truetype(font_path,150);bbox=font.getbbox(st)
 im=Image.new('RGBA',(bbox[2]-bbox[0]+3,bbox[3]-bbox[1]+3));d=ImageDraw.Draw(im);d.text((1-bbox[0],1-bbox[1]),st,font=font,fill=color+(255,))
 w=round(im.width*size/im.height);w=width if exact else min(width,w)
 im=im.resize((max(1,w),size),Image.Resampling.LANCZOS);cache[key]=im;return im
def paste_text(im,st,x,y,size,width,color,exact=False):
 l=label(st,size,width,color,exact);im.alpha_composite(l,(round(x-l.width/2),round(y-l.height/2)))
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','540x960','-framerate','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','4',str(a.out/'chunk.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for r in m['frames']:
 f=state(r['n']);day=f['day'];t=f['t'];ps=prop_state(day,t);k=(day,ps)
 if k not in plates:plates[k]=Image.open(a.inp/f'plate_{day}_{ps}.png').convert('RGBA')
 im=plates[k].copy()
 if current!=r['atlas']:
  if atlas:atlas.close()
  atlas=Image.open(a.inp/r['atlas']).convert('RGBA');current=r['atlas']
 im.alpha_composite(atlas.crop(r['box']),(0,m['top']))
 paste_text(im,'W I L L F O R G E',270,62.5,12,129,(185,185,187),True)
 paste_text(im,f'DAY {day}',270,126,48,{1:155,30:200,100:238,365:239}[day],(244,242,238),True)
 for i,name in enumerate(('motivation','discipline','obsession')):
  x=90+i*180;color=(224,79,89) if i==2 else (208,210,216)
  paste_text(im,name.upper(),x,202,16,[122,116,113][i],color,True)
  paste_text(im,f"{f['counters'][name]:,}",x,241,30,147,(255,215,216) if i==2 else (241,241,239))
  aa=next((v for v in f['actors'] if v['name']==name),None)
  skill=('QUIT' if aa is None or aa['state'] in ('LEAVE','TURN') else 'REGRET' if aa['state']=='REGRET' else 'RETURNED' if day==365 else 'BOXING') if i==0 else ('HEAVY BAG' if day==30 else 'CONCRETE' if day==100 else 'PILLAR' if day==365 else 'JAB / CROSS') if i==1 else ('FAST COMBO' if day==1 else 'STEEL' if day==30 else 'SHOCKWAVE' if day==100 else 'BEYOND LIMIT')
  paste_text(im,skill,x,276.5,12,150,color)
 for t0,t1,who,st in CAPTIONS:
  if t0<=t<t1:
   aa=next((v for v in f['actors'] if v['name']==who),None)
   if aa:paste_text(im,st,max(90,min(450,aa['points']['head'][0]/2)),420,21 if who=='obsession' else 18,168,(255,142,128) if who=='obsession' else (240,239,233))
   break
 proc.stdin.write(im.convert('RGB').tobytes())
proc.stdin.close();assert proc.wait()==0
(a.out/'manifest.json').write_text(json.dumps(dict(first_frame=m['frames'][0]['n'],last_frame=m['frames'][-1]['n'],width=540,height=960,fps=60,git_sha=os.environ.get('GITHUB_SHA','local'),frames=[{'frame':r['n']} for r in m['frames']])))

