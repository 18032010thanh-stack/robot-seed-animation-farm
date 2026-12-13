"""Native-command and geometry proof on actual8058-8117 only; no render/PASS."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,math,sys,types
R=Path(__file__).resolve().parents[2];S=R/'outputs/source-snapshots/wide-r11m-fx';sys.path.insert(0,str(S))
ns={}
for path,names in [(S/'legacy_contours/tools2.py',{'clip','ease','ler','V','at'}),(S/'character_native.py',{'wide_camera','_world'})]:
 tree=ast.parse(path.read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];exec(compile(tree,str(path),'exec'),ns)
stub=types.ModuleType('character_native');stub._world=ns['_world'];sys.modules['character_native']=stub
B=R/'qa/reproposals/rise_r11m.py';C=R/'qa/reproposals/rise_r11o2.py'
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
base=load('M_base',B);cand=load('O2_candidate',C)
helper=R/'qa/reproposals/inspect_r11l_plume_overlap.py';tree=ast.parse(helper.read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'cross','intersection'}];exec(compile(tree,str(helper),'exec'),globals())
class Context:
 def __init__(self):self.matrix=(1,0,0,1,0,0);self.clips=[];self.stack=[]
 def save(self):self.stack.append(self.matrix)
 def restore(self):self.matrix=self.stack.pop()
 def translate(self,x,y):
  a,b,c,d,e,f=self.matrix;self.matrix=a,b,c,d,e+a*x+c*y,f+b*x+d*y
 def scale(self,x,y):
  a,b,c,d,e,f=self.matrix;self.matrix=a*x,b*x,c*y,d*y,e,f
class Pad:
 def __init__(self):self.c=Context();self.commands=[];self.islands={};self.depth=[];self.scope=None
 def grad(self,xy,stops):return ('RADIAL_UV',tuple(xy),tuple((x,tuple(c)) for x,c in stops))
 def _emit(self,tris,color,matrix,clips,name):
  assert all(math.isfinite(x) for tri in tris for v in tri for x in v)
  self.commands.append((self.scope,'mesh',name,color,copy.deepcopy(tris),matrix,copy.deepcopy(clips)))
 def line(self,q,col,w):
  assert math.isfinite(w) and w>0
  self.commands.append((self.scope,'line',copy.deepcopy(q),col,w,self.c.matrix))
def wrap(module):
 real=module.draw_chalk_path;force=module.draw_force_label
 def chalk(p,q,width=1.4,seed=8058,**kwargs):
  old=p.scope;p.scope='chalk_'+str(seed);result=real(p,q,width,seed=seed,**kwargs);p.scope=old;return result
 def label(p,*args,**kwargs):
  old=p.scope;p.scope='force_label';result=force(p,*args,**kwargs);p.scope=old;return result
 module.draw_chalk_path=chalk;module.draw_force_label=label
wrap(base);wrap(cand)
def capture(p,tris,uv,gradient,ids):
 assert len(tris)==len(uv)==len(ids)*6
 assert all(math.isfinite(x) for tri in tris for pt in tri for x in pt)
 assert all(0<=rgba[-1]<=1 for _,rgba in gradient[2])
 for j,ident in enumerate(ids):
  assert ident not in p.islands
  p.islands[ident]=(tris[j*6:(j+1)*6],uv[j*6:(j+1)*6],gradient)
 layers,edges=cand._particle_depth_layers(tris,ids)
 assert all(layers[b]>layers[a] and ids[b]>ids[a] for a,b in edges)
 p.depth.append({'islands':len(ids),'overlap_pairs':len(edges),'max_layer':max(layers,default=0)})
 p._emit(tris,gradient,p.c.matrix,[],'chalk_dust')
base._emit_particle_batch=capture;cand._emit_particle_batch=capture
bt,ct=ast.parse(B.read_text()),ast.parse(C.read_text());bf={n.name:n for n in bt.body if isinstance(n,ast.FunctionDef)};cf={n.name:n for n in ct.body if isinstance(n,ast.FunctionDef)}
changed={'_m_plume_profile','_particles','draw_rise_fx'}
for name,fn in bf.items():
 if name not in changed:assert ast.dump(fn)==ast.dump(cf[name]),name
for n in bt.body:
 if isinstance(n,ast.Assign):
  for t in n.targets:
   if isinstance(t,ast.Name) and t.id!='_ARROW_SHAFT_REVEAL':assert getattr(base,t.id)==getattr(cand,t.id),t.id
# Every original random draw is in the same sequence; identity and authored
# birth/end/arrival variables are not silently resampled. Visible retirement
# into a shaft and endpoint reassignments are deliberate new O behavior.
def rngcalls(fn):return [ast.dump(n) for n in ast.walk(fn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='rng']
assert rngcalls(bf['_particles'])==rngcalls(cf['_particles'])
def protected(p):
 return [c for c in p.commands if not(c[0] in {'chalk_125','chalk_126'} or c[1]=='mesh' and c[2] in {'chalk_dust','arrow_native_core'})]
def core_checks(p):
 meshes=[c[4] for c in p.commands if c[1]=='mesh' and c[2]=='arrow_native_core'];count=0
 for tris in meshes:
  boxes=[(min(v[0] for v in t),min(v[1] for v in t),max(v[0] for v in t),max(v[1] for v in t)) for t in tris]
  for i,t in enumerate(tris):
   assert abs(cross(*t))>1e-10
   a=boxes[i]
   for j,u in enumerate(tris[:i]):
    b=boxes[j]
    if a[2]<=b[0]+1e-8 or b[2]<=a[0]+1e-8 or a[3]<=b[1]+1e-8 or b[3]<=a[1]+1e-8:continue
    assert intersection(t,u)<1e-7,('core selfoverlap',i,j)
  count+=len(tris)
 return len(meshes),count
trajectory_calls=[];capture_history={};trajectory_max_error=0.
real_handoff=cand._o_plume_handoff
def verified_handoff(frame,i,ci,start,birth,arrival,target,phase,kind,x,y,r,visibility):
 global trajectory_max_error
 xy=cand._o_baseline_plume_xy(frame,i,ci,start,birth,arrival,target,phase)
 error=math.dist(xy,(x,y));trajectory_max_error=max(trajectory_max_error,error)
 assert error<1e-9,('baseline trajectory mismatch',frame,i,error)
 result=real_handoff(frame,i,ci,start,birth,arrival,target,phase,kind,x,y,r,visibility)
 side=0 if (i-146)%3!=2 else 1;tail=i in cand._O_TAIL_IDS[side]
 if not tail:
  assert result[:2]==(x,y),('ordinary particle centre moved',frame,i)
  capture=cand._o_capture_history(frame,i,ci,start,birth,arrival,target,phase) if frame>=8090 else 0.
  prior=capture_history.get(i,0.);assert capture+1e-12>=prior,('capture regressed',frame,i,prior,capture)
  capture_history[i]=capture
 else:capture=None
 trajectory_calls.append({'frame':frame,'id':i,'tail':tail,'centre_before':(x,y),'centre_after':result[:2],
                          'visibility_before':visibility,'visibility_after':result[3],'capture':capture})
 return result
cand._o_plume_handoff=verified_handoff
rows=[];same=[];seen={};oldknown=set();newknown=set()
for frame in range(8058,8118):
 a,b=Pad(),Pad();base.draw_rise_fx(a,frame);cand.draw_rise_fx(b,frame)
 assert protected(a)==protected(b),('body/bones/circle/label/heads/pressure changed',frame)
 oldknown.update(a.islands);newknown.update(b.islands)
 for ident in set(a.islands)|set(b.islands):
  if not 146<=ident[0]<188:assert a.islands.get(ident)==b.islands.get(ident),('body/window island',frame,ident)
 for ident in b.islands:
  if ident[1]==5:assert ident[0] in cand._O_TAIL_CHILD_IDS and (ident[0],0) in b.islands
  seen.setdefault(ident,[]).append(frame)
 if frame<=8089:assert a.commands==b.commands;assert a.islands==b.islands;same.append(frame)
 cores,tri=core_checks(b)
 if frame>=8098:
  for side in (0,1):assert math.dist(cand._o_shaft_screen(frame,side)[2][-2:],cand._ARROW_TIPS[frame][side])<1e-10
 if frame>=8090:
  rows.append({'frame':frame,'base_plume_parents':sum(146<=i<188 and part==0 for i,part in a.islands),
    'ordinary_capture_calls':[{'id':v['id'],'capture':v['capture']} for v in trajectory_calls if v['frame']==frame and not v['tail'] and v['capture']>0],
    'candidate_plume_parents':sum(146<=i<188 and part==0 for i,part in b.islands),
    'new_tail_child_IDs':[list(i) for i in sorted(b.islands) if i[1]==5],
    'base_particle_batches':len(a.depth),'candidate_particle_batches':len(b.depth),
    'particle_max_layer':max((v['max_layer'] for v in b.depth),default=0),
    'particle_overlap_pairs':sum(v['overlap_pairs'] for v in b.depth),
    'shaft_core_meshes':cores,'shaft_core_triangles':tri})
for ident,frames in seen.items():
 if 146<=ident[0]<188:
  assert frames==list(range(frames[0],frames[-1]+1)),('plume identity reappears',ident,frames)
assert newknown-oldknown=={(i,5) for i in cand._O_TAIL_CHILD_IDS}
report={'status':'ACTUAL_FRAME_COMMAND_GEOMETRY_SCOPE_PROOF_ONLY_NOT_VISUAL_PASS','frame_range_inclusive':[8058,8117],'frames_checked':60,
 'base_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(C.read_bytes()).hexdigest(),
 'body_window_bone_circle_label_arrowhead_pressure_commands_equal_M':True,
 'all_original_RNG_calls_in_same_order':True,'visible_plume_retirement_and_endpoint_motion_intentionally_changed':True,
 'plume_IDs_have_no_disappear_then_reappear':True,
 'live_pre_handoff_trajectory_calls_verified':len(trajectory_calls),'trajectory_max_error_design_units':trajectory_max_error,
 'ordinary_plume_XY_exact_M_at_every_live_call':True,'actual_capture_fraction_monotonic':True,'new_semantic_children':sorted(newknown-oldknown),
 'L2_particle_depth_plan_and_emitter_AST_unchanged':True,'core_ribbons_finite_nonzero_and_no_positive_area_selfoverlap':True,
 'mature_arrow_tip_anchors_exact_all8098_8117':True,'exact_complete_command_equal_frames':same,
 'changed_existing_functions':sorted(changed),'added_functions':sorted(set(cf)-set(bf)),
 'changed_existing_constant':'_ARROW_SHAFT_REVEAL','rows':rows,
 'limits':['Core narrowed to68percent of outerwidth and alpha179/255; actual edge, pores and taper require8093 visual gate.',
 'Source proof does not establish visual quality, normal-speed behavior or all60motion.',
 'Only rise_fx changes in an independent M snapshot; headN/rootN2 remains disjoint and the W5cache identity is unchanged.']}
p=R/'qa/reproposals/rise_r11o2_geometry.json';p.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':report['candidate_sha256'],'trajectory_calls':len(trajectory_calls),'trajectory_max_error':trajectory_max_error,'key_rows':[v for v in rows if v['frame'] in (8093,8095,8098)]},indent=2))
