"""Restore immutable upstream builds when the media folder is not on the branch."""
import json,os,sys,subprocess,time,pathlib,shutil
from pathlib import Path
assert os.environ.get('GITHUB_ACTIONS')=='true'
links=json.load(open('upstream.json'))
os.makedirs('plates',exist_ok=True)
def load(run,name):
    for delay in range(40):
        p=subprocess.run(['gh','api',f'repos/{os.environ["GITHUB_REPOSITORY"]}/actions/runs/{run}/artifacts'],capture_output=True)
        if not p.returncode and any(a['name']==name for a in json.loads(p.stdout)['artifacts']):
            subprocess.run(['gh','run','download',str(run),'--name',name,'--dir','cache/'+name],check=True)
            for x in Path('cache/'+name).rglob('*'):
                if x.suffix in ('.png','.wav'):
                    f=Path('plates')/x.relative_to('cache/'+name)
                    f.parent.mkdir(exist_ok=True,parents=True);shutil.copy(x,f)
            return
        if subprocess.getoutput('gh run view '+str(run)+' --json status --jq .status')=='completed':break
        print('Awaiting',run,name,flush=True);time.sleep(15)
    raise RuntimeError(name+' did not arrive')
for name,(run,check) in links.items():
    if not Path('plates/'+check).exists():load(run,name)
