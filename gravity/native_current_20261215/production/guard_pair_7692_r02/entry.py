"""R03 body/shoulder correction over immutable six-file R02 canary source."""
from pathlib import Path
import importlib.util

HERE=Path(__file__).resolve()
ROOT=HERE.parent

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value

E=module('guard_pair_frozen_r02_entry',ROOT.parent/'guard_pair_7692_r01/entry.py')
A=module('guard_pair_body_r03',ROOT/'art.py')
old_dependencies=E.deps()
E.A=A
E.deps=lambda:old_dependencies+[HERE,ROOT/'art.py']
old_build=E.build

def build(frame,args):
    scene,stats=old_build(frame,args)
    scene['guard_body_revision']='R03 broader torso and continuous curved sleeve cap; immutable R02 head/camera/timing'
    stats['body_revision']='R03'
    return scene,stats

E.build=build
if __name__=='__main__':E.main()
