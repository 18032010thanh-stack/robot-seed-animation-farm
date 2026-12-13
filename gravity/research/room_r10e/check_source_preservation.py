"""Read-only source/command proof of isolated R10E seam material ownership."""
import ast,hashlib,importlib.util,json,math,random,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


class Pad:
    def __init__(self):self.commands=[]
    def path(self,*args):self.commands.append(args)


def main():
    base=HERE/'baseline_room_native.py';candidate=HERE/'room_native.py'
    a,b=(p.read_text() for p in (base,candidate))
    at,bt=map(ast.parse,(a,b))
    af={n.name:n for n in at.body if isinstance(n,ast.FunctionDef)}
    bf={n.name:n for n in bt.body if isinstance(n,ast.FunctionDef)}
    changed=[n for n in af if ast.get_source_segment(a,af[n])!=ast.get_source_segment(b,bf[n])]
    added=sorted(set(bf)-set(af))
    assert changed==['_seam_paint_loss']
    assert added==['_seam_cluster_envelope_r10e','_seam_wear_strength_r10e']
    assert a[a.index('    # Skirting starts'):]==b[b.index('    # Skirting starts'):]
    assert ast.get_source_segment(a,af['draw_room'])==ast.get_source_segment(b,bf['draw_room'])
    paths=ast.literal_eval(next(n for n in ast.walk(af['draw_room'])
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_seam_paint_loss').args[1])
    states=[];pads=[]
    for name,path in (('room_r10e_baseline',base),('room_r10e_candidate',candidate)):
        module=load(name,path);rngs=[]
        def factory(seed):
            result=random.Random(seed);rngs.append(result);return result
        module.random=types.SimpleNamespace(Random=factory)
        pad=Pad();module._seam_paint_loss(pad,paths)
        pads.append(pad);states.append(rngs[0].getstate())
    assert states[0]==states[1]
    assert len(pads[0].commands)==len(pads[1].commands)==531
    colors={};unchanged=0;geometry=[]
    for index,(old,new) in enumerate(zip(pads[0].commands,pads[1].commands)):
        assert old[0]==new[0] and old[2:]==new[2:]
        assert old[1][:6]==new[1][:6]
        original_alpha=int(old[1][6:8],16);new_alpha=int(new[1][6:8],16)
        assert 0<new_alpha<=original_alpha
        unchanged+=old[1]==new[1]
        colors[new[1]]=colors.get(new[1],0)+1
        points=[old[0][:2],*old[0][2:-1]]
        assert all(math.isfinite(v) for point in points for v in point)
        geometry.append({'draw_index':index,'vertices':len(points),
                         'alpha_scale':new_alpha/original_alpha})
    # Separate cup-return paths do not match the authored RISE seam contract.
    candidate_module=load('room_r10e_contract',candidate)
    unrelated=[((0.,1.),(10.,1.)),((0.,0.),(0.,10.)),((1.9,-8.),(1.9,12.))]
    assert all(candidate_module._seam_wear_strength_r10e(a,b,*a)==1 for a,b in unrelated)
    baseline_sha=sha(HERE.parents[1]/'room_native.py')
    assert baseline_sha==sha(base)
    report={'schema':'gravity.room.r10e-source-preservation.v1',
      'status':'SOURCE_COMMAND_PRESERVATION_NOT_VISUAL_APPROVAL',
      'baseline_sha256':sha(base),'candidate_sha256':sha(candidate),
      'changed_existing_functions':changed,'added_functions':added,
      'all_other_function_sources_identical':True,'draw_room_byte_identical':True,
      'all_source_after_skirting_byte_identical':True,
      'original_seam_geometry_and_emit_order_equal':True,'seam_contour_count':531,
      'unchanged_pigment_commands':unchanged,'changed_pigment_commands':531-unchanged,
      'material_colors':colors,'all_nonzero_alpha':True,'no_peak_alpha_increase':True,
      'original_seam_RNG_final_state_equal':True,'new_RNG_calls':0,
      'unrelated_seam_contracts_preserved':True,'runtime_room_sha256':baseline_sha,
      'runtime_modified':False,'render_calls':0,'source_image_inputs':0,
      'limits':['This proves exact geometry/order and bounded material response, not improved appearance.',
        'The RISE room itself is shared by other shots, so integration requires an explicit affected-shot review.',
        'Panel abrasions, broad light, floor and contact are preserved; their unresolved differences remain open.']}
    (HERE/'source_preservation_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','seam_contour_count','unchanged_pigment_commands','changed_pigment_commands','original_seam_RNG_final_state_equal')},indent=2))


if __name__=='__main__':main()
