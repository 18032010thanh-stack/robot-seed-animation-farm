"""Offline rendering, recovery and assembly for the cel library. Execute from project root."""
import sys,os,subprocess as sp,json,argparse,shutil,platform
from pathlib import Path
import renderctl as ctl
P=Path(__file__).resolve().parents[1]
def create(args):
 os.chdir(P)
 for name in ('ffmpeg','ffprobe','blender'):
  if not shutil.which(name):raise RuntimeError('Missing '+name)
 probe=sp.check_output(['blender','-b','--factory-startup','--python-exit-code','1','--python-expr','import bpy,cairo,numpy,PIL;print("CEL_RUNTIME",bpy.app.version_string,cairo.version,cairo.cairo_version_string(),numpy.__version__,PIL.__version__)'],text=True)
 identity=next(a for a in probe.splitlines() if a.startswith('CEL_RUNTIME'))+' '+platform.machine()+' '+ctl.sha(shutil.which('blender'))
 base=['BLENDER/*.py','ASSETS/*.py','CHARACTERS/*.py','ANIMATIONS/*.py']
 if args.config: base.append(args.config)
 if args.shot=='episode':
  data=ctl.read(args.config or 'STORY_SYSTEM/story.json')
  cuts=data['cut'];base+=['STORY_SYSTEM/story.json']
 else:cuts=[[args.shot,args.count]]
 req={'schema':'renderctl/1','authorized':True,'stage':'motion','fps':30,'size':[1920,1080],
 'runtime':{'kind':'external','identity':identity},'quality_identity':'cycles4_cpu' if args.cycles else 'cel_camera_ortho_1080_srgb',
 'shared_dependencies':base,'shots':[], 'limits':{'matrix_cap':32,'runners':1,'batch_seconds':540,'job_timeout_seconds':900,'chunk_timeout_seconds':530,'reserve':.25,'runner_setup_seconds':80,'upload_seconds':60},'encoding':{'crf':14,'preset':'fast'}}
 if args.reject:req['rejected_sha256']=ctl.read(args.reject)
 for sid,count in cuts:
  assert type(count)==int and 1<=count<=600
  start=args.start if args.shot!='episode' else 1
  cmd=['blender','-b','--factory-startup','--python-exit-code','1','-P','BLENDER/build.py','--','--shot',sid,'--start','{start}','--end','{end}','--out','{out}']
  if not args.cycles:cmd+=['--fast']
  if args.config:cmd+=['--config',args.config]
  deps=['STORY_SYSTEM/voice/04.wav'] if sid=='reaction' else ['STORY_SYSTEM/story.json'] if sid not in ('impact','portrait','load') else []
  req['shots'].append(dict(id=sid,frames=[start,start+count-1],range_mode='whole',command=cmd,dependencies=deps,seconds_per_frame=5 if args.cycles else 1.5,startup_seconds=20))
 run=P/'build';run.mkdir(exist_ok=True);m=P/'render-project.json'
 if args.shot=='episode':
  sp.run([sys.executable,'STORY_SYSTEM/mix.py','build/mix.wav',args.config or 'STORY_SYSTEM/story.json'],check=True)
  req['audio']='build/mix.wav'
 size=(30*1024**2+sum(n for _,n in cuts)*8*1024**2)
 if shutil.disk_usage(P).free<size:raise RuntimeError('Insufficient disk for verified PNG caches')
 ctl.write(m,req);lock=ctl.freeze(m);ctl.write(run/'lock.json',lock)
 cache=run/'cache';plan=ctl.make_plan(lock,[cache]);ctl.validate_plan(lock,plan);ctl.write(run/'plan.json',plan)
 print('Plan:',plan['missing_frames'],'new,',plan['reused_frames'],'cached,',plan['estimated_wall_seconds'],'estimated seconds',flush=True)
 if args.plan:return
 for b in plan['batches']:
  d=cache/plan['plan_id'][:16]/b['id']
  if not ctl.run_batch(m,lock,plan,b['id'],d):raise RuntimeError('Check '+str(d/'batch_receipt.json'))
 if not ctl.assemble(m,lock,[cache],run/'cut'):raise RuntimeError('Missing or rejected frames')
 print('Open build/cut/proof.mp4 for visual review')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('shot');ap.add_argument('--config');ap.add_argument('--count',type=int,default=1);ap.add_argument('--start',type=int,default=1);ap.add_argument('--cycles',action='store_true');ap.add_argument('--plan',action='store_true');ap.add_argument('--reject');create(ap.parse_args())
