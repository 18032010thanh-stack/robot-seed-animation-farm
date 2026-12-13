import os,subprocess,sys,shutil
def run(*args):subprocess.run([sys.executable,'-u',*args],check=True)
if __name__=='__main__':
    assert os.getenv('GITHUB_ACTIONS')=='true','Run the production pipeline on Actions only.'
    os.makedirs('export',exist_ok=True)
    if not os.path.isfile('plates/shutter.png'):
        run('stage.py')
        shutil.copytree('export','plates',dirs_exist_ok=True)
    run('study.py')
