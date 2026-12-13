"""Distinguish control geometry changes from residual-classifier jumps."""
from pathlib import Path
import sys,json,argparse
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[1]))
from research.cup_rigid_constraints_r10e.context import build_contexts
from research.cup_rigid_constraints_r10e.solve import FrameModel,N
from research.cup_rigid_constraints_r10e.kinematics import upgrade_parameters

p=argparse.ArgumentParser();p.add_argument('--parameters',required=True);p.add_argument('--output',required=True)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);saved=json.loads(Path(args.parameters).read_text());env=build_contexts(saved['frames'][:2]);q=upgrade_parameters(saved['parameters']);rows=[]
for i,c in enumerate(env['contexts']):
    model=FrameModel(c);value=q[i].ravel();base=model.evaluate(value);labels=[]
    for j,side in enumerate(('l','r')):
        key=(side,tuple(value[j*N:(j+1)*N]));cache=model.component_cache[key]
        labels += [side+'/source']*8+[side+'/visibility']*4
        if 'caps_px' in c['source'][side]:labels += [side+'/caps']*8
        labels += [side+'/self']*len(cache[5])
        for kind in ('head','bowl','other_hand'):labels += [side+'/'+kind]*len(cache[3])
        labels += [side+'/contact']*2+[side+'/elbow',side+'/reach']+[side+'/prior']*N+[side+'/order']*3
    assert len(labels)==len(base),(len(labels),len(base))
    extrema=[]
    for k in range(len(value)):
        step=3.e-5 if k%N<3 else 2.e-4;test=value.copy();test[k]+=step;after=model.evaluate(test);delta=after-base
        ids=np.argsort(np.abs(delta))[-3:][::-1]
        extrema.extend({'parameter':k,'step':step,'residual':int(t),'section':labels[t],
            'before':float(base[t]),'after':float(after[t]),'absolute_change':float(abs(delta[t]))} for t in ids)
    extrema.sort(key=lambda r:r['absolute_change'],reverse=True);row={'frame':c['frame'],'largest_changes':extrema[:24]};rows.append(row)
    print('RESIDUAL_CONTINUITY',c['frame'],json.dumps(extrema[:6]),flush=True)
Path(args.output).write_text(json.dumps({'status':'FINITE_STEP_RESIDUAL_DIAGNOSIS_NO_FITTING','rows':rows,'local_render_calls':0},indent=2)+'\n')
