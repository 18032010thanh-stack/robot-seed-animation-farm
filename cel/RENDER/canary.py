import json,subprocess,hashlib,os,time,pathlib
from PIL import Image
P=pathlib.Path
req=json.load(open('request.json')); shots=req['shots']
assert req['canary'] is True and len(shots) in range(1,5)
# Includes setup/upload reserve. Never split a stateful take to fit.
sec=0
for shot,frame,cost in shots:
 assert shot in ['portrait','impact','load','reaction','still','touch','conduct','wilt','release','bloom','walk'] and type(frame)==int and 0<frame<1000 and 0<cost*1.35<120
 sec+=cost
assert 350+sec*1.35<900
p=P('result');p.mkdir(exist_ok=True);proof=[]
for shot,frame,cost in shots:
 d=p/shot
 t=time.monotonic()
 subprocess.run(['blender','-b','--factory-startup','--python-exit-code','1','-P','BLENDER/build.py','--','--out',str(d),'--start',str(frame),'--end',str(frame),'--shot',shot],timeout=120,check=True)
 png=d/('frame_%06d.png'%frame)
 with Image.open(png) as im:
  assert im.size==(1920,1080);im.load()
 assert png.stat().st_size<20*1024**2
 proof.append([shot,frame,round(time.monotonic()-t,3),hashlib.sha256(png.read_bytes()).hexdigest()])
 (p/'receipt.json').write_text(json.dumps(dict(sha=os.getenv('GITHUB_SHA'),frames=proof,visual='NOT_REVIEWED')))
