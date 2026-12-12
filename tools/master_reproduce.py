"""Clean-takeover proof from actual archived scenes. No new episode/demo.
Runs on GitHub Linux with pinned dependencies, compares exact pixel hashes when
identical. Private package also permits RGB comparison to archived PNGs.
"""
import argparse,json,subprocess,sys,hashlib,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from master import prepare,verify_source,LOCK
from PIL import Image
import numpy as np

def run(cmd,cwd):subprocess.run(cmd,cwd=cwd,check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--episode',choices=['EP01','EP02','EP03_R07','EP03_R08'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
 key=a.episode;gold=next(x for x in json.loads((ROOT/'qa/GOLDEN_FRAMES.json').read_text()) if x['episode']==key);spec=LOCK[key];verify_source(key)
 with tempfile.TemporaryDirectory(prefix='willforge-clean-') as tmp:
  workspace=Path(tmp)/'source';prepare(key,workspace,candidate=key=='EP03_R08')
  # actual workspace builder and manual runner, not hand-authored proof art.
  run([sys.executable,'tools/fetch_fonts.py'],workspace)
  run([sys.executable,'tools/episode_runner.py','check'],workspace)
  if key.startswith('EP03'):
   run([sys.executable,'-m','tools.ep03_r06_audit'],workspace)
  run([sys.executable,'tools/episode_runner.py','proof','--output',str(out)],workspace)
  png=out/f"{gold['frame']:06d}.png";digest=hashlib.sha256(png.read_bytes()).hexdigest();assert Image.open(png).size==(1080,1920)
  report={'episode':key,'commit':spec['commit'],'frame':gold['frame'],'source_lock':'PASS','clean_workspace_runner':'PASS','rendered_sha256':digest,'golden_sha256':gold['sha256'],'byte_identical':digest==gold['sha256'],'actual_renderer':spec['renderer'],'comparison':'HASH_MATCH' if digest==gold['sha256'] else 'NEEDS_PRIVATE_RGB_COMPARISON'}
  ref=ROOT/gold['path']
  if ref.is_file():
   x=np.asarray(Image.open(png).convert('RGB'),dtype=np.int16);y=np.asarray(Image.open(ref).convert('RGB'),dtype=np.int16);err=np.abs(x-y);report.update(rgb_mae=float(err.mean()),fraction_exact=float(np.mean(np.all(x==y,axis=2))))
   assert report['rgb_mae']<3.0,report
   report['comparison']='RGB_PASS'
  (out/'master_reproduce.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
