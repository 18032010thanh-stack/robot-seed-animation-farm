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
B=R/'qa/reproposals/rise_r11l.py';C=R/'qa/reproposals/rise_r11l2.py'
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

def capture_profile_batch(p,tris,uvs,gradient,identity_input=None):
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
  if identity_input is not None:
   assert identity_input==ids
   layers,edges=candidate._particle_depth_layers(tris,identity_input)
   for u,v in edges:
    assert identity_input[u]<identity_input[v] and layers[v]>layers[u]
   p.depth_plans.append({'islands':len(ids),'overlap_pairs':len(edges),
      'max_layer':max(layers,default=0),'layered_islands':sum(z>0 for z in layers)})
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
assert set(cf)-set(bf)=={'_particle_depth_layers'}
for name,fn in bf.items():
 if name not in {'_emit_particle_batch','_particles'}:assert ast.dump(fn)==ast.dump(cf[name]),name
normal=copy.deepcopy(cf['_particles'])
for n in ast.walk(normal):
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_emit_particle_batch':
  assert len(n.args)==5;n.args=n.args[:4]
assert ast.dump(normal)==ast.dump(bf['_particles']),'XY/UV/color/identity/lifecycle or RNG code changed'
for n in base_tree.body:
 if isinstance(n,ast.Assign):
  for t in n.targets:
   if isinstance(t,ast.Name):assert getattr(base,t.id)==getattr(candidate,t.id),t.id
rows=[];max_layer=0
for frame in range(8058,8118):
 a,b=Pad(),Pad();a.depth_plans=[];b.depth_plans=[]
 base.draw_rise_fx(a,frame);candidate.draw_rise_fx(b,frame)
 assert a.commands==b.commands,('source XY/material/UV commands changed',frame)
 assert a.islands==b.islands,('island identity changed',frame)
 if b.depth_plans:
  ml=max(p['max_layer'] for p in b.depth_plans);max_layer=max(max_layer,ml)
  rows.append({'frame':frame,'material_batches':len(b.depth_plans),'particle_islands':sum(p['islands'] for p in b.depth_plans),
   'same_batch_overlap_pairs':sum(p['overlap_pairs'] for p in b.depth_plans),
   'max_layer':ml,'islands_offset_in_Z':sum(p['layered_islands'] for p in b.depth_plans),
   'object_and_triangle_count_increase':0})
assert max_layer<8
report={'status':'ACTUAL_FRAME_COMMAND_AST_AND_DEPTH_BUDGET_ONLY_NOT_VISUAL_PASS',
 'frame_range_inclusive':[8058,8117],'frames_checked':60,
 'base_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),
 'candidate_sha256':hashlib.sha256(C.read_bytes()).hexdigest(),
 'all_L_XY_UV_color_material_commands_equal':True,
 'all_identities_rng_trajectories_birth_arrival_death_equal_L':True,
 'all_nonparticle_commands_equal_L':True,
 'no_object_or_triangle_count_increase':True,
 'overlap_detection':'Strict triangle separating-axis test after float32 XY storage conversion',
 'ordering':'Stable(parent,fragment) ID DAG: every later overlapping ID is in front of its earlier neighbour',
 'layers_reserved_per_canvas_gap':8,'canvas_layer_step_world':.003,
 'depth_step_world':.003/8,'max_observed_layer':max_layer,
 'max_observed_Z_offset_world':max_layer*.003/8,
 'minimum_gap_to_next_batch_world':.003-max_layer*.003/8,
 'batch_rows':rows,
 'limits':['Only stored-Z positions change in native emission; actual saved-blend inspection and rendering are still required.',
 'Old overlap pixels may change because L/K sampled coplanar different-UV faces ambiguously.',
 'No visual pass, no normal-speed claim, no unrelated fixture or render.']}
out=R/'qa/reproposals/rise_r11l2_geometry.json';out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'path':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'candidate_sha256':report['candidate_sha256'],'max_observed_layer':max_layer,'max_Z_offset':report['max_observed_Z_offset_world'],'rows':rows},indent=2))
