"""Checks all 3,000 analytic frames; not a substitute for full video QA."""
import argparse,importlib,json
from math import hypot
def run(ep,output=None):
    mod=importlib.import_module('src.ep'+ep)
    last_count=None;maxbone=0;maxfloor=0;maxcontact=0;move=0;states=set();last={};prevday=0
    for n in range(3000):
        f=mod.evaluate_frame(n)
        if last_count is not None:assert all(v>=last_count[k] for k,v in f['counters'].items()),(n,last_count,f['counters'])
        last_count=f['counters'];new={}
        for a in f['actors']:
            p=a['world'];states.add(a['state'])
            if a['state']!='WALK AWAY':
                for k in ('l','r'):
                    for u,v,l in [('shoulder','elbow',77),('elbow','wrist',78),('hip','knee',84),('knee','ankle',84)]:
                        x,y=p[u+'_'+k];xx,yy=p[v+'_'+k];err=abs(hypot(x-xx,y-yy)-l);maxbone=max(maxbone,err)
                        if err>1e-5:raise AssertionError((n,a['name'],u,v,err))
                maxfloor=max(maxfloor,max(y-1559 for x,y in p.values()))
                for k in a['contacts']:maxcontact=max(maxcontact,abs(p[k][1]-1559))
            new[a['name']]=a['points']
            if prevday==f['day'] and a['name'] in last:
                move=max(move,max(hypot(p[0]-last[a['name']][k][0],p[1]-last[a['name']][k][1]) for k,p in new[a['name']].items()))
        prevday=f['day'];last=new
    r=dict(episode=ep,frames_evaluated=3000,source_status='RECONSTRUCTION',max_joint_length_error=maxbone,max_floor_penetration=maxfloor,max_contact_error=maxcontact,max_frame_joint_delta=move,states=sorted(states),last_counters=last_count,scope='analytic motion only; turn is projected; not full audiovisual QA')
    print(json.dumps(r,indent=2))
    if output:
        from pathlib import Path
        Path(output).write_text(json.dumps(r,indent=2))
    return r
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('episode',choices=['05','06']);p.add_argument('--output');a=p.parse_args();run(a.episode,a.output)
