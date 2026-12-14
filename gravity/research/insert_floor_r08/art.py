import importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
retained=load('insert_floor_r08_retained',ROOT/'research/insert_r07/art.py')
correction=load('insert_floor_r08_fields',Path(__file__).with_name('floor.py'))
correction.install(retained.BASE)
draw_closeup=retained.BASE.draw_closeup
