"""Command/AST preservation on actual8058–8117; no Blender render or visual PASS."""
import ast,copy,hashlib,importlib.util,json,math,statistics,sys,types
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R))
ns={}
for path,names in [(R/'legacy_contours/tools2.py',{'clip','ease','ler','V','at'}),(R/'character_native.py',{'wide_camera','_world'})]:
 tree=ast.parse(path.read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];exec(compile(tree,str(path),'exec'),ns)
stub=types.ModuleType('character_native');stub._world=ns['_world'];sys.modules['character_native']=stub

def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
B=R/'qa/reproposals/rise_r10k.py';C=R/'qa/reproposals/rise_r11l.py'
base=load('r09cbase',B);candidate=load('r09d',C)
class Context:
 def __init__(self):self.matrix=(1,0,0,1,0,0);self.clips=[];self.stack=[]
 def save(self):self.stack.append(self.matrix)
 def restore(self):self.matrix=self.stack.pop()
 def translate(self,x,y):
  a,b,c,d,e,f=self.matrix;self.matrix=a,b,c,d,e+a*x+c*y,f+b*x+d*y
 def scale(self,x,y):
  a,b,c,d,e,f=self.matrix;self.matrix=a*x,b*x,c*y,d*y,e,f
class Pad:
 def __init__(self):self.c=Context();self.commands=[];self.parent_particles=[];self.child_ids=[];self.islands={}
 def grad(self,xy,stops):return ('RADIAL_UV',tuple(xy),tuple((x,tuple(c)) for x,c in stops))
 def _emit(self,tris,color,matrix,clips,name):
  assert all(math.isfinite(x) for t in tris for v in t for x in v)
  self.commands.append(('mesh',name,color,tris,matrix,copy.deepcopy(clips)))
 def line(self,q,col,w):
  assert math.isfinite(w) and w>0
  for part in q:
   if part=='Z':continue
   for v in part if isinstance(part,tuple) else (part,):assert math.isfinite(v)
  self.commands.append(('line',q,col,w,self.c.matrix))

def capture_profile_batch(p,tris,uvs,gradient):
 # Records actual source-frame geometry/material intent only. This does NOT
 # emulate bpy, build shader nodes, or establish rendered UV/material output.
 assert len(tris)==len(uvs) and len(tris)%6==0
 assert all(len(uv)==3 for uv in uvs)
 assert all(math.isfinite(x) for t in uvs for v in t for x in v)
 assert all(math.hypot(*v)<=1.000000001 for t in uvs for v in t)
 assert all(0<=c[-1]<=1 for _,c in gradient[2])
 assert gradient[2][-1][1][-1]==0
 p._emit(tris,gradient,p.c.matrix,[], 'chalk_dust')
 caller=sys._getframe(1).f_locals
 identities=caller.get('identities')
 if identities is None:p.parent_particles.append(p.commands[-1])
 else:
  key=(caller['tone'],caller['level'],caller['kind']);ids=identities[key]
  assert len(ids)*6==len(tris)
  keep=[]
  for j,(parent,part) in enumerate(ids):
   p.islands[(parent,part)]=(tris[j*6:(j+1)*6],gradient)
   if part==0:keep.extend(tris[j*6:(j+1)*6])
   else:
    assert 188<=parent<=217 and part in (1,2,3,4)
    p.child_ids.append((parent,part))
  if keep:
   item=list(p.commands[-1]);item[3]=keep;p.parent_particles.append(tuple(item))
base._emit_particle_batch=capture_profile_batch
candidate._emit_particle_batch=capture_profile_batch

def particle_commands(p):return [c for c in p.commands if c[0]=='mesh' and c[1]=='chalk_dust']
def other_commands(p):return [c for c in p.commands if not(c[0]=='mesh' and c[1]=='chalk_dust')]
def centres(p):return sorted((round(c[3][i][0][0],8),round(c[3][i][0][1],8)) for c in particle_commands(p) for i in range(0,len(c[3]),6))
def counts(p,frame):
 grains=[];meshes=0;alphas=[]
 for c in particle_commands(p):
  meshes+=1
  alpha=int(c[2][6:],16)/255 if isinstance(c[2],str) else max(v[-1] for _,v in c[2][2])
  for i in range(0,len(c[3]),6):
   poly=c[3][i:i+6];assert len(poly)==6
   centre=poly[0][0];coords=[v for tri in poly for v in tri]
   cx,cy,width,*_=ns['wide_camera'](frame);sc=960/width
   sx,sy=480+(centre[0]-cx)*sc,270+(centre[1]-cy)*sc
   grains.append((sx,sy,alpha,(max(v[0] for v in coords)-min(v[0] for v in coords))*2*sc,(max(v[1] for v in coords)-min(v[1] for v in coords))*2*sc))
 return {'active_grains':len(grains),'mesh_batches':meshes,'above_design_y250':sum(g[1]<250 for g in grains),'above_design_y215':sum(g[1]<215 for g in grains),'median_geometry_bbox_native_px':[round(statistics.median(g[k] for g in grains),3) for k in (3,4)] if grains else None,'peak_alpha_range_and_median':[round(fun(g[2] for g in grains),3) for fun in (min,statistics.median,max)] if grains else None}


base_tree=ast.parse(B.read_text());cand_tree=ast.parse(C.read_text())
bf={n.name:n for n in base_tree.body if isinstance(n,ast.FunctionDef)}
cf={n.name:n for n in cand_tree.body if isinstance(n,ast.FunctionDef)}
changed={'_window_subfragments','_j_window_fragment','_k_window_subfragments'}
assert set(cf)-set(bf)=={'_l_window_child_support'}
for name,fn in bf.items():
 if name not in changed:assert ast.dump(fn)==ast.dump(cf[name]),name
for n in base_tree.body:
 if isinstance(n,ast.Assign):
  for t in n.targets:
   if isinstance(t,ast.Name):assert getattr(base,t.id)==getattr(candidate,t.id),t.id
protected=set(base._I_MONITOR_IDS+base._I_HEAD_IDS)
rows=[];same=[];known=set();observed=set();changed_ids=set()
for frame in range(8058,8118):
 a,b=Pad(),Pad();base.draw_rise_fx(a,frame);candidate.draw_rise_fx(b,frame)
 assert other_commands(a)==other_commands(b),('nonparticle change',frame)
 known.update(a.islands);observed.update(b.islands)
 assert set(a.islands)<=set(b.islands),('old identity omitted',frame)
 for ident in a.islands:
  if ident[1]==0 or ident[0]<188 or ident[0] in protected:
   assert a.islands[ident]==b.islands[ident],('protected identity changed',frame,ident)
 differences={ident for ident in b.islands if a.islands.get(ident)!=b.islands[ident]}
 assert all(i>=188 and i not in protected and part>0 for i,part in differences)
 changed_ids.update(differences)
 if not 8091<=frame<=8094:assert a.commands==b.commands,('outside frame changed',frame)
 if a.commands==b.commands:same.append(frame)
 if differences:
  cx,cy,w,*_=ns['wide_camera'](frame);sc=960/w;points=[]
  for ident in differences:
   tri,gradient=b.islands[ident]
   for triangle in tri:
    for x,y in triangle:points.append((480+(x-cx)*sc,270+(y-cy)*sc))
  bounds=[min(x for x,y in points),min(y for x,y in points),max(x for x,y in points),max(y for x,y in points)]
  assert 425<bounds[0]<bounds[2]<505 and 165<bounds[1]<bounds[3]<220,(frame,bounds)
  rows.append({'frame':frame,'base_child_count':sum(part>0 for i,part in a.islands),
    'candidate_child_count':sum(part>0 for i,part in b.islands),
    'changed_child_ids':sorted(differences),'screen_geometry_bbox_design':bounds,
    'support':candidate._l_window_child_support(frame,200)})
assert observed<=known,('new identities',observed-known)
report={
 'status':'ACTUAL_FRAME_COMMAND_AST_PRESERVATION_ONLY_NOT_VISUAL_PASS',
 'frames_checked':list(range(8058,8118)),
 'base_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),
 'candidate_sha256':hashlib.sha256(C.read_bytes()).hexdigest(),
 'all218_parent_geometry_material_equal_K':True,
 'all_body_plume_monitor_head_islands_equal_K':True,
 'all_nonparticle_commands_equal_K':True,
 'particle_rng_birth_end_arrival_parent_code_AST_equal_K':True,
 'no_new_identity_beyond_K_existing_semantic_children':True,
 'only_changed_functions':sorted(changed),
 'added_support_helper':'_l_window_child_support',
 'exact_complete_command_equal_frames':same,
 'actual_changed_frame_rows':rows,
 'changed_middle_wall_child_ids':sorted(changed_ids),
 'limits':['No native visual approval follows from command equality.',
           'L extends existing middle-wall child support only during8091–8094; actual8093 is the first gate.',
           'Return to exact K at8095 needs sequence judgement; no normal-speed claim.',
           'Changed batches may alter pixels beyond the edited island; inspect actual deltas.']}
out=R/'qa/reproposals/rise_r11l_geometry.json';out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'path':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'changed_frames':[v['frame'] for v in rows],'equal_frames':len(same),'rows':rows},indent=2))
