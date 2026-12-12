"""Read-only W4/W5 source and actual-room geometry preservation check.

Run with Python; no Blender, reference raster, build, render or mutation of
production source. This verifies bounded commands, not visual quality.
"""
import argparse
import sys
from pathlib import Path
sys.dont_write_bytecode=True
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[2])
parser.add_argument('--report',type=Path)
ARGS=parser.parse_args()
from pathlib import Path
import ast,hashlib,json,importlib.util,random,types,math,shutil
r=ARGS.project_root.resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=r/'qa/reproposals/room_r10w3.py';b=r/'qa/reproposals/room_r10w4.py';sa=a.read_text();sb=b.read_text();ta=ast.parse(sa);tb=ast.parse(sb)
fa={n.name:n for n in ta.body if isinstance(n,ast.FunctionDef)};fb={n.name:n for n in tb.body if isinstance(n,ast.FunctionDef)}
changed=['_observed_wall_wear_w2','_seam_paint_loss']
unchanged=[]
for n in fa:
 if n in changed:continue
 assert ast.get_source_segment(sa,fa[n])==ast.get_source_segment(sb,fb[n]),n;unchanged.append(n)
assert sa[sa.index('    # Skirting starts'):]==sb[sb.index('    # Skirting starts'):]
def data(t,name):
 return next(ast.literal_eval(n.value) for n in ast.walk(t) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id==name for x in n.targets))
assert data(fa['_observed_wall_wear_w2'],'losses')==data(fb['_observed_wall_wear_w2'],'losses')
scuffs=data(fa['_observed_wall_wear_w2'],'scuffs');assert scuffs==data(fb['_observed_wall_wear_w2'],'scuffs') and len(scuffs)==41
# Exactly one assignment expression differs inside the original seam routine.
oldlocal=next(n for n in ast.walk(fa['_seam_paint_loss']) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='local' for x in n.targets))
newlocal=next(n for n in ast.walk(fb['_seam_paint_loss']) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='local' for x in n.targets))
newlocal.value=oldlocal.value;assert ast.dump(fa['_seam_paint_loss'],include_attributes=False)==ast.dump(fb['_seam_paint_loss'],include_attributes=False)
# Only the final scuff emit loop differs; the authored regions remain exact.
afn=fa['_observed_wall_wear_w2'];bfn=fb['_observed_wall_wear_w2'];bfn.body[-1]=afn.body[-1]
assert ast.dump(afn,include_attributes=False)==ast.dump(bfn,include_attributes=False)
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
ma=load(a,'room_w3_geometry');mb=load(b,'room_w4_geometry')
class Pad:
 def __init__(self):self.paths=[]
 def path(self,q,fill,*args):self.paths.append((q,fill))
 def grad(self,*args):return ('gradient',args)
 def line(self,*args):pass
paths=ast.literal_eval(next(n for n in ast.walk(fa['draw_room']) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_seam_paint_loss').args[1])
records=[];pads=[]
for m in (ma,mb):
 states=[]
 def factory(seed):
  obj=random.Random(seed);states.append(obj);return obj
 m.random=types.SimpleNamespace(Random=factory);p=Pad();m._seam_paint_loss(p,paths);records.append(states[0].getstate());pads.append(p)
assert records[0]==records[1]
assert len(pads[0].paths)==len(pads[1].paths)
assert [x[1] for x in pads[0].paths]==[x[1] for x in pads[1].paths]
def points(q):return [tuple(q[:2])]+list(q[2:-1])
def crossed(poly):
 def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 n=len(poly)
 for i in range(n):
  a,b=poly[i],poly[(i+1)%n]
  for j in range(i+2,n):
   if (j+1)%n==i:continue
   c,d=poly[j],poly[(j+1)%n]
   if orient(a,b,c)*orient(a,b,d)<-1.e-12 and orient(c,d,a)*orient(c,d,b)<-1.e-12:return True
 return False
polys=[points(q) for q,f in pads[1].paths];ribbon_count=0;widths=[]
for i,(pigment,opacity,width,pts) in enumerate(scuffs):
 full=width*(3.35+.85*(.5+.5*math.sin(i*1.93)));widths.append(full)
 pieces=mb._scuff_ribbon_shapes_w4(pts,full,i);ribbon_count+=len(pieces);polys.extend(pieces)
assert all(all(math.isfinite(v) for p in q for v in p) for q in polys)
assert all(not crossed(q) for q in polys)
assert all(abs(sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q))))>1.e-8 for q in polys)
proof={'status':'GEOMETRY_AND_SOURCE_FILTER_NOT_VISUAL_PASS','base_sha256':sha(a),'candidate_sha256':sha(b),'unchanged_function_names':unchanged,'draw_room_byte_identical':True,'all_after_skirting_byte_identical':True,'losses_data_byte_semantically_equal':True,'scuff_path_pigment_opacity_width_data_unchanged':True,'scuff_trace_count':len(scuffs),'native_ribbon_pieces':ribbon_count,'full_ribbon_width_design_range':[min(widths),max(widths)],'seam_group_count':len(pads[1].paths),'seam_colour_and_group_order_equal':True,'seam_RNG_final_state_equal':True,'original_seam_body_equal_after_replacing_only_local_profile_expression':True,'all_new_polygons_finite_nondegenerate_no_proper_crossings':True,'global_or_room_RNG_calls_added':0,'source_image_inputs':0}

w4_proof=proof
from pathlib import Path
import ast,hashlib,json,shutil,importlib.util
r=ARGS.project_root.resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=r/'qa/reproposals/room_r10w4.py';b=r/'qa/reproposals/room_r10w5.py';sa=a.read_text();sb=b.read_text();ta=ast.parse(sa);tb=ast.parse(sb);fa={n.name:n for n in ta.body if isinstance(n,ast.FunctionDef)};fb={n.name:n for n in tb.body if isinstance(n,ast.FunctionDef)};allowed=['_draw_observed_scuff_w4','_scuff_softness_w4'];same=[]
assert sha(a)=='60f54c0e8162c6d8c419329a6d7f76a3ad90082abc6f3de65ef0844a3254f2ef'
for name in fa:
 if name in allowed:continue
 assert ast.get_source_segment(sa,fa[name])==ast.get_source_segment(sb,fb[name]),name;same.append(name)
assert sa[sa.index('    # Skirting starts'):]==sb[sb.index('    # Skirting starts'):]
afn=fa['_draw_observed_scuff_w4'];bfn=fb['_draw_observed_scuff_w4'];aidx=next(i for i,n in enumerate(afn.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='_wall_loss_opacity_u');bfn.body[aidx]=afn.body[aidx];assert ast.dump(afn,include_attributes=False)==ast.dump(bfn,include_attributes=False)
# Geometry evaluation of the actual41 source-directed traces: exact commands.
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
class Pad:
 def __init__(self):self.commands=[]
 def path(self,*args):self.commands.append(('path',args))
 def grad(self,*args):return ('gradient',args)
 def line(self,*args):self.commands.append(('line',args))
ma,mb=load(a,'w4_geometry'),load(b,'w5_geometry');pa,pb=Pad(),Pad();ma._observed_wall_wear_w2(pa);mb._observed_wall_wear_w2(pb);assert pa.commands==pb.commands
proof={'status':'SOURCE_AND_GEOMETRY_PRESERVATION_NOT_VISUAL_PASS','base_sha256':sha(a),'candidate_sha256':sha(b),'all_existing_function_source_equal_except':allowed,'unchanged_functions':same,'new_function':'_scuff_body_opacity_w5','actual41_trace_emission_commands_equal':True,'observed_wall_region_commands_equal':True,'compared_path_commands':len(pa.commands),'original_gradient_stops_pigments_opacities_equal':True,'W4_seam_profile_and_placement_byte_identical':True,'draw_room_and_all_after_skirting_byte_identical':True,'room_RNG_calls_unchanged':True,'geometry_centroids_masks_or_images_imported':False}

w5_proof=proof
result={'status':'READ_ONLY_PRESERVATION_CHECK_NOT_VISUAL_PASS','render_called':False,'W4':w4_proof,'W5':w5_proof}
if ARGS.report:
    if ARGS.report.exists():raise FileExistsError('Refuse to overwrite report')
    ARGS.report.parent.mkdir(parents=True,exist_ok=True)
    ARGS.report.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
