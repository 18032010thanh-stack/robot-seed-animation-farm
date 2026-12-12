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
B=R/'qa/reproposals/rise_r11l2.py';C=R/'qa/reproposals/rise_r11m.py'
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

def capture_profile_batch(p,tris,uvs,gradient,ids):
 assert len(tris)==len(uvs)==len(ids)*6
 assert all(math.isfinite(x) for tri in tris for v in tri for x in v)
 assert all(math.isfinite(x) for tri in uvs for v in tri for x in v)
 assert all(0<=c[-1]<=1 for _,c in gradient[2])
 assert gradient[2][-1][1][-1]==0
 for j,ident in enumerate(ids):
  assert ident not in p.islands
  tri=tris[j*6:(j+1)*6];uv=uvs[j*6:(j+1)*6]
  assert len({tuple(t[0]) for t in tri})==1
  assert all(abs(sum(t[k][0]*t[(k+1)%3][1]-t[(k+1)%3][0]*t[k][1] for k in range(3)))>1e-10 for t in tri)
  p.islands[ident]=(tri,uv,gradient)
 layers,edges=candidate._particle_depth_layers(tris,ids)
 assert all(layers[b]>layers[a] and ids[b]>ids[a] for a,b in edges)
 p.depth_plans.append({'islands':len(ids),'overlap_pairs':len(edges),'max_layer':max(layers,default=0)})
 p._emit(tris,gradient,p.c.matrix,[],'chalk_dust')
base._emit_particle_batch=capture_profile_batch
candidate._emit_particle_batch=capture_profile_batch

def other(p):return [c for c in p.commands if not(c[0]=='mesh' and c[1]=='chalk_dust')]
def centre(island):return tuple(island[0][0][0])
def bbox(frame,items):
 cx,cy,w,*_=ns['wide_camera'](frame);scale=960/w
 pts=[(2*(480+(x-cx)*scale),2*(270+(y-cy)*scale)) for item in items for tri in item[0] for x,y in tri]
 return [min(p[k] for p in pts) for k in (0,1)]+[max(p[k] for p in pts) for k in (0,1)] if pts else None

bt=ast.parse(B.read_text());ct=ast.parse(C.read_text())
bf={n.name:n for n in bt.body if isinstance(n,ast.FunctionDef)}
cf={n.name:n for n in ct.body if isinstance(n,ast.FunctionDef)}
added={'_m_plume_weight','_m_plume_profile','_m_plume_offset'}
assert set(cf)-set(bf)==added
changed={'_particles','_l_window_child_support','_window_subfragments','_k_window_subfragments'}
for name,fn in bf.items():
 if name not in changed:assert ast.dump(fn)==ast.dump(cf[name]),name
# Parent RNG/birth/death/arrival/centre trajectory is before contour creation.
def parent_prefix(fn):
 loop=next(n for n in fn.body if isinstance(n,ast.For))
 stop=next(i for i,n in enumerate(loop.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='contour' for t in n.targets))
 return ast.dump(ast.Module(body=loop.body[:stop],type_ignores=[]))
assert parent_prefix(bf['_particles'])==parent_prefix(cf['_particles'])
for n in bt.body:
 if isinstance(n,ast.Assign):
  for target in n.targets:
   if isinstance(target,ast.Name):assert getattr(base,target.id)==getattr(candidate,target.id),target.id
rows=[];same=[];known=set();seen=set();protected=set(base._I_MONITOR_IDS+base._I_HEAD_IDS)
for frame in range(8058,8118):
 a,b=Pad(),Pad();a.depth_plans=[];b.depth_plans=[]
 base.draw_rise_fx(a,frame);candidate.draw_rise_fx(b,frame)
 assert other(a)==other(b),('nonparticle change',frame)
 known.update(a.islands);seen.update(b.islands)
 ap={i for i in a.islands if i[1]==0};bp={i for i in b.islands if i[1]==0}
 assert ap==bp,('parent presence',frame)
 for ident in ap:
  assert centre(a.islands[ident])==centre(b.islands[ident]),('parent centre',frame,ident)
  assert a.islands[ident][1]==b.islands[ident][1],('parent UV',frame,ident)
  if not (146<=ident[0]<188 and 8090<=frame<=8097):
   assert a.islands[ident]==b.islands[ident],('protected parent',frame,ident)
 for ident in b.islands:
  if ident[1]>0:assert (ident[0],0) in bp,('orphan child',frame,ident)
 for ident in set(a.islands)|set(b.islands):
  if ident[1]>0 and not (frame in (8094,8095) and ident[0] not in protected):
   assert a.islands.get(ident)==b.islands.get(ident),('protected child',frame,ident)
 if frame<=8089 or frame>=8098:
  assert a.commands==b.commands,('outside phase commands',frame);same.append(frame)
 diffs={i for i in set(a.islands)|set(b.islands) if a.islands.get(i)!=b.islands.get(i)}
 assert all((146<=i<188 and part==0 and 8090<=frame<=8097) or (i>=188 and i not in protected and part>0 and frame in (8094,8095)) for i,part in diffs)
 if diffs:
  plume=[i for i in diffs if i[0]<188];window=[i for i in diffs if i[0]>=188]
  for family,ids in [('plume',plume),('window',window)]:
   items=[p.islands[i] for p in (a,b) for i in ids if i in p.islands]
   if family=='plume':plume_box=bbox(frame,items)
   else:window_box=bbox(frame,items)
  rows.append({'frame':frame,'plume_changed_parent_ids':[i for i,_ in sorted(plume)],
    'window_changed_child_ids':sorted(window),'plume_union_bbox_native_px':plume_box,'window_union_bbox_native_px':window_box,
    'base_material_batches':len(a.depth_plans),'candidate_material_batches':len(b.depth_plans),
    'base_islands':len(a.islands),'candidate_islands':len(b.islands),
    'base_children':sum(p>0 for i,p in a.islands),'candidate_children':sum(p>0 for i,p in b.islands),
    'candidate_max_depth_layer':max((p['max_layer'] for p in b.depth_plans),default=0),
    'candidate_overlap_pairs':sum(p['overlap_pairs'] for p in b.depth_plans),
    'plume_profile_weight':candidate._m_plume_weight(frame),
    'middle_child_support':candidate._l_window_child_support(frame,200)})
assert seen<=known,('new semantic identity',seen-known)
report={'status':'ACTUAL_SOURCE_FRAME_COMMAND_GEOMETRY_PROOF_ONLY_NOT_VISUAL_PASS',
 'frame_range_inclusive':[8058,8117],'frames_checked':60,'base_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),
 'candidate_sha256':hashlib.sha256(C.read_bytes()).hexdigest(),
 'parent_rng_birth_arrival_end_and_centres_preserved':True,'all_parent_ID_presence_and_UV_preserved':True,
 'body_and_window_parent_geometry_material_preserved':True,'monitor_head_child_preserved':True,
 'all_nonparticle_including_x50_reveal_commands_preserved':True,'L2_overlap_plan_and_emitter_AST_identical':True,
 'no_new_parent_or_semantic_child_identity':True,'no_child_after_parent_death':True,
 'exact_complete_command_equal_frames':same,'changed_frame_rows':rows,
 'material_batch_change':'Late plume separated only when phase weight is positive; old(tone,level,kind) ordering retained, profile flag appended.',
 'limits':['Actual native alpha compositing and source visual judgement still required.',
 'The existing zero arc-length reveal mismatch at8094-8096 is deliberately not disguised as extra cloud; separate scoped reveal fix follows M actual gates.',
 'No render, normal-speed playback, global pass, source raster geometry or image input follows from this proof.']}
p=R/'qa/reproposals/rise_r11m_geometry.json';p.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':report['candidate_sha256'],'equal_frames':len(same),'changed_frames':[v['frame'] for v in rows],'rows':rows},indent=2))
