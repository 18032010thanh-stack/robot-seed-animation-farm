"""Actual-timeline zero-reveal proof only; no render or visual approval."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,math
R=Path(__file__).resolve().parents[2]
B=R/'outputs/source-snapshots/wide-r11m-fx/head_native.py'
C=R/'qa/reproposals/head_r11n.py'
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
base=load('head_r11_n_base',B);candidate=load('head_r11_n_candidate',C)
bt,ct=ast.parse(B.read_text()),ast.parse(C.read_text())
bf={n.name:n for n in bt.body if isinstance(n,ast.FunctionDef)};cf={n.name:n for n in ct.body if isinstance(n,ast.FunctionDef)}
assert set(cf)-set(bf)=={'_label_reveal_windows'}
for name,fn in bf.items():
 if name!='draw_force_label':assert ast.dump(fn)==ast.dump(cf[name]),name
for n in bt.body:
 if isinstance(n,ast.Assign):
  for t in n.targets:
   if isinstance(t,ast.Name):assert getattr(base,t.id)==getattr(candidate,t.id),t.id
class Context:
 def __init__(self):self.matrix=(1,0,0,1,0,0);self.clips=[];self.stack=[]
 def save(self):self.stack.append(self.matrix)
 def restore(self):self.matrix=self.stack.pop()
 def translate(self,x,y):
  a,b,c,d,e,f=self.matrix;self.matrix=a,b,c,d,e+a*x+c*y,f+b*x+d*y
 def scale(self,x,y):
  a,b,c,d,e,f=self.matrix;self.matrix=a*x,b*x,c*y,d*y,e,f
class Pad:
 def __init__(self):self.c=Context();self.commands=[];self.seed=None
 def _emit(self,tris,color,matrix,clips,name):
  assert all(math.isfinite(v) for tri in tris for point in tri for v in point)
  self.commands.append((self.seed,name,color,copy.deepcopy(tris),matrix,copy.deepcopy(clips)))
def wrap(module):
 real=module.draw_chalk_path
 def run(p,q,width=1.4,seed=8058,**kwargs):
  p.seed=seed
  return real(p,q,width,seed=seed,**kwargs)
 module.draw_chalk_path=run
wrap(base);wrap(candidate)
rows=[];same=[]
for frame in range(8058,8118):
 a,b=Pad(),Pad();base.draw_force_label(a,432,202,'x50',34,source_frame=frame);candidate.draw_force_label(b,432,202,'x50',34,source_frame=frame)
 # draw_force_label defaultseed8050 means zero8256, x8050/8069,5 8153.
 assert [c for c in a.commands if c[0]!=8256]==[c for c in b.commands if c[0]!=8256],('x/5 changed',frame)
 if frame not in (8095,8096,8097):assert a.commands==b.commands,('outside frame',frame)
 if a.commands==b.commands:same.append(frame)
 else:
  window=candidate._label_reveal_windows('0',frame)
  assert all(0<=lo<hi<=1 for lo,hi in window)
  assert all(a[1]<b[0] for a,b in zip(window,window[1:]))
  zero=[c for c in b.commands if c[0]==8256];pts=[v for c in zero for tri in c[3] for v in tri]
  bounds=[min(p[k] for p in pts) for k in (0,1)]+[max(p[k] for p in pts) for k in (0,1)]
  assert 466<bounds[0]<bounds[2]<492 and 172<bounds[1]<bounds[3]<207
  rows.append({'frame':frame,'reveal_windows':window,'arc_fraction_covered':sum(hi-lo for lo,hi in window),
  'zero_batches':len(zero),'zero_triangles':sum(len(c[3]) for c in zero),'design_bounds':bounds})
report={'status':'SOURCE_FRAME_COMMAND_AST_PROOF_ONLY_NOT_VISUAL_PASS','frames_checked':60,'frame_range_inclusive':[8058,8117],
 'base_head_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(C.read_bytes()).hexdigest(),
 'only_changed_existing_function':'draw_force_label','added_helper':'_label_reveal_windows',
 'all_face_functions_and_draw_chalk_path_AST_unchanged':True,'all_glyph_final_paths_and_seeds_unchanged':True,
 'x_and_5_all60_commands_exact':True,'zero_pre8095_and_mature8098onward_exact':True,
 'exact_complete_label_command_equal_frames':same,'changed_rows':rows,
 'producer_dependency_consequence':'head_native.py is a strict native room producer dependency. Actual gate must be DIRECT native without existing cache; no guard override.',
 'limits':['Only source8095-8097 zero reveal windows changed. Mature contour/size residual remains outside this edit.',
 'No native render, material result, playback or final pass follows from the proof.',
 'Merge helper+draw_force_label delta only; another agent owns independent draw_head/curl work.']}
p=R/'qa/reproposals/head_r11n_geometry.json';p.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':report['candidate_sha256'],'exact_equal_frames':len(same),'changed_rows':rows},indent=2))
