"""Load only the preserved F7975 construction into this isolated process."""
from pathlib import Path
import importlib
import importlib.util
import sys

HERE=Path(__file__).resolve().parent


def load():
    package='research.cup_rigid_constraints_r10e'
    parent=importlib.import_module(package)
    if getattr(parent,'__file__',None) is not None:
        raise RuntimeError('Unexpected mutable package initializer in isolated snapshot namespace')
    modules={}
    # Absolute and relative imports in the preserved source resolve to the
    # same byte-exact snapshot. Mutable research files are never executed.
    for name in ('cage','buffers','kinematics','surfaces','context','native'):
        full=package+'.'+name;path=HERE/'snapshot'/f'{name}.py'
        spec=importlib.util.spec_from_file_location(full,path);module=importlib.util.module_from_spec(spec)
        sys.modules[full]=module;setattr(parent,name,module);spec.loader.exec_module(module);modules[name]=module
    return modules
