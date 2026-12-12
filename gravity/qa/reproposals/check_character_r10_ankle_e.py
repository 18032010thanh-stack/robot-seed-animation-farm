"""Bounded 60-state geometry/scope audit; does not render or imply visual PASS."""
from pathlib import Path
import ast
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent


def load(path):
    tree = ast.parse(path.read_text())
    tree.body = [n for n in tree.body if not isinstance(n, (ast.Import, ast.ImportFrom))]
    env = {k: getattr(math, k) for k in ('sin', 'cos', 'pi', 'hypot')}
    def ease(t):
        t = max(0, min(1, t))
        return t*t*(3-2*t)
    def at(f, *keys):
        for (a, *u), (b, *v) in zip(keys, keys[1:]):
            if f <= b:
                t = ease((f-a)/(b-a))
                return tuple(x+t*(y-x) for x, y in zip(u, v))
        return keys[-1][1:]
    env.update(ease=ease, at=at)
    exec(compile(tree, str(path), 'exec'), env)
    env['draw_head'] = lambda *a, **k: None
    env['_surface_reflection'] = lambda p, *a, **k: p.records.append(('field', a, k))
    return env


class ClipRecorder:
    def __init__(self):
        self.stack=[]; self.clips=[]; self.q=[]; self.all=[]
    def save(self): self.stack.append(self.clips[:])
    def restore(self): self.clips=self.stack.pop()
    def new_path(self): self.q=[]
    def move_to(self, x, y): self.q=[x, y]
    def curve_to(self, *a): self.q.append(tuple(a))
    def line_to(self, *a): self.q.append(tuple(a))
    def close_path(self): self.q.append('Z')
    def clip(self): self.clips.append(self.q[:]); self.all.append(self.q[:])


class Recorder:
    def __init__(self): self.records=[]; self.c=ClipRecorder()
    def grad(self, *a, **k): return ('grad', a, k)
    def path(self, *a, **k): self.records.append(('path', a, k))
    def line(self, *a, **k): self.records.append(('line', a, k))
    def el(self, *a, **k): self.records.append(('el', a, k))
    def box(self, *a, **k): self.records.append(('box', a, k))
    def glow(self, *a, **k): self.records.append(('glow', a, k))


def record(env, frame):
    p=Recorder()
    env['draw_character'](p, frame, env['wide_layout'](frame)[1])
    assert not p.c.stack and not p.c.clips
    return p


def flatten(q):
    out=[tuple(q[:2])]; a=out[0]
    for p in q[2:]:
        if p == 'Z': out.append(out[0]); continue
        if len(p) == 2: out.append(tuple(p)); a=out[-1]; continue
        c,d,e=p[:2],p[2:4],p[4:]
        for i in range(1,41):
            t=i/40
            out.append(tuple((1-t)**3*a[k]+3*(1-t)**2*t*c[k]
                +3*(1-t)*t*t*d[k]+t**3*e[k] for k in (0,1)))
        a=tuple(e)
    return out


def crossing(pts):
    def cr(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        for j in range(i+2,len(pts)-1):
            c,d=pts[j:j+2]
            if cr(a,b,c)*cr(a,b,d)<-1e-8 and cr(c,d,a)*cr(c,d,b)<-1e-8:
                return True
    return False


def close(a,b):
    if isinstance(a,(float,int)) and isinstance(b,(float,int)):
        return abs(a-b)<1e-10
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):
        return len(a)==len(b) and all(close(u,v) for u,v in zip(a,b))
    if isinstance(a,dict) and isinstance(b,dict):
        return a.keys()==b.keys() and all(close(a[k],b[k]) for k in a)
    return a==b


def main():
    old=HERE/'character_r10_ankle_b.py'; new=HERE/'character_r10_ankle_e.py'
    O,N=load(old),load(new)
    result={'status':'GEOMETRY_SCOPE_ONLY_NOT_VISUAL_PASS','frames':[]}
    for f in range(8058,8118):
        op,np=record(O,f),record(N,f); a,b=op.records,np.records
        assert len(a)==len(b)
        start=next(i for i,r in enumerate(a) if r[0]=='path' and r[1][0][:2]==[389,275] and r[1][1]=='151321')
        end=next(i for i,r in enumerate(a) if r[0]=='path' and r[1][0][:2]==[399,342] and r[1][2]=='171822')
        assert a[:start]==b[:start] and a[end:]==b[end:], (f,'non-owned body/HandF changed')
        legs=[]
        for records in (a,b):
            legs.append(next(r[1][0] for r in records if r[0]=='path' and r[1][0][:2]==[389,275] and r[1][1]=='151321'))
        assert legs[0][:6]==legs[1][:6] and legs[0][8:]==legs[1][8:]
        assert len(op.c.all)==len(np.c.all)==3
        assert op.c.all[0]==np.c.all[0], (f,'ankle/contact changed')
        assert np.c.all[1]==np.c.all[2]
        assert op.c.all[1][:6]==np.c.all[1][:6] and op.c.all[1][8:]==np.c.all[1][8:]
        for q in (legs[1],np.c.all[1],np.c.all[0]):
            assert not crossing(flatten(q)), (f,'self-crossing')
        changed=[]
        for i,(u,v) in enumerate(zip(a,b)):
            if close(u,v): continue
            assert start<=i<end
            if v[0]=='field':
                assert v[1][0][:2]==[389,275] and u[1][2:]==v[1][2:] and u[2]==v[2]
            else:
                q=v[1][0]
                allowed=(q[:2]==[389,275] or (len(q)==4 and len(q[2])==6 and q[-1][-2:]==(419.7+N['at'](f,(8058,0),(8098,0),(8117,-2.3))[0],343.1))
                         or (len(q)==4 and v[1][2]=='090817' and v[1][3]==2.8))
                assert allowed, (f,i,'unexpected draw change',v)
            changed.append(i)
        ridge=[r for r in b if r[0]=='path' and len(r[1][0])==4 and isinstance(r[1][2],tuple)
               and r[1][2][0]=='grad' and r[1][3]==1.65]
        assert len(ridge)==1
        stops=ridge[0][1][2][1][1]
        assert all(0<=x[0]<=1 for x in stops)
        assert all(u[0]<v[0] for u,v in zip(stops,stops[1:])), (f,'unordered material stops')
        oldridge=next(r for r in a if r[0]=='path' and len(r[1][0])==4 and isinstance(r[1][2],tuple)
                     and r[1][2][0]=='grad' and r[1][3]==1.65)
        assert oldridge[1][0][-1]==ridge[0][1][0][-1], (f,'lower ridge changed')
        if f==8098: assert all(close(u,v) for u,v in zip(a,b))
        result['frames'].append({'frame':f,'changed_draw_indices':changed,'fixed_ankle_and_lower_cuff':True,
            'body_camera_HandF_and_contact_controls_unchanged':True,'clips_balanced':True,'self_crossing':False})
    for path in (old,new):
        assert ast.parse(path.read_text())
    def funcs(path):
        return {n.name:ast.dump(n) for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef)}
    of,nf=funcs(old),funcs(new)
    assert [name for name in of if of[name]!=nf[name]]==['draw_character']
    result.update(candidate_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),
        parent_B_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),
        reviewed_geometry_frame_indices=list(range(8058,8118)),
        unchanged_8098_draws_within_tolerance=1e-10,
        changed_scope='Only upper-right near cuff support cubics, their existing dark field/upper ink, and ridge top/paint length coupled to existing hipdy.',
        limits=['Cubic self-crossings sampled40points per segment.','Native triangulation/material output and motion require actual renders.','No source-image inputs; no image comparison in this script.'])
    dest=HERE/'character_r10_ankle_e_geometry.json'
    data=json.dumps(result,indent=2)+'\n'
    if dest.exists(): assert dest.read_text()==data, 'Frozen geometry proof differs.'
    else: dest.write_text(data)
    print('60 states: bounded cuff support/paint, fixed lower cuff/ankle, unchanged other body and controls; no sampled self-crossings.')
    print(hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__=='__main__': main()
