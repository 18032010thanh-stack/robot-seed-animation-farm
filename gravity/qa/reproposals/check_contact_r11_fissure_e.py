"""Check only the authored source8098 fissure and D preservation; no render."""
import argparse,ast,hashlib,json,math
from pathlib import Path


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--report',type=Path);a=ap.parse_args()
    r=a.project_root.resolve();base=r/'qa/reproposals/contact_r10_ankle_d.py';p=r/'qa/reproposals/contact_r11_fissure_e.py'
    before=base.read_text();after=p.read_text();start=after.index('# Fissure E is a foreground-only native contour replacement.');end=after.index('def draw_contact_foreground(p):',start)
    recovered=(after[:start]+after[end:]).replace('    _draw_bank_with_fissure_e(p)\n    # Retain','    _draw_bank_with_near_ankle_opening(p)\n    # Retain')
    assert recovered==before,'Unexpected edits outside the bounded fissure adapter'
    tree=ast.parse(after);names={'_FISSURE_E_ROWS','_LEGACY_FISSURE_M','_fissure_e_contour'}
    nodes=[n for n in tree.body if (isinstance(n,ast.FunctionDef) and n.name in names) or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in n.targets))]
    env={};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
    row=env['_FISSURE_E_ROWS'];assert all(math.isfinite(x) for rr in row for x in rr)
    assert all(lo<hi for y,lo,hi in row);assert all(b[0]>a[0] for a,b in zip(row,row[1:]))
    room=ast.parse((r/'room_native.py').read_text());bank=next(n for n in room.body if isinstance(n,ast.FunctionDef) and n.name=='_basin_rim')
    legacy=next(ast.literal_eval(n.value) for n in ast.walk(bank) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='crack' for t in n.targets));assert legacy==env['_LEGACY_FISSURE_M']
    results=[]
    for edge in (0.,.36):
        q=env['_fissure_e_contour'](edge);pts=[tuple(q[:2])]+q[2:-1];assert q[-1]=='Z';assert all(math.isfinite(x) for pt in pts for x in pt)
        assert len(set(pts))==len(pts)
        for i,(u,v) in enumerate(zip(pts,pts[1:]+pts[:1])):
            for j in range(i+2,len(pts)):
                if i==0 and j==len(pts)-1:continue
                z,w=pts[j],pts[(j+1)%len(pts)]
                assert not (cross(u,v,z)*cross(u,v,w)<0 and cross(z,w,u)*cross(z,w,v)<0),(i,j)
        area=abs(sum(x*v-u*y for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1])))*.5;assert area>0
        results.append({'edge_expansion':edge,'boundary_vertices':len(pts),'simple_closed_polygon':True,'finite':True,'area_design_units_squared':area,'bbox_design':[min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts)]})
    result={'status':'AUTHORED_FISSURE_GEOMETRY_FINITE_NONCROSSING_NO_VISUAL_PASS','candidate_sha256':sha(p),'base_D_sha256':sha(base),'room_W5_sha256':sha(r/'room_native.py'),'all_D_source_bytes_preserved_except_one_call_and_added_helpers':True,'legacy_M_curve_contract_matches':True,'ribbons':results,'camera_scope':[8058,8117],'preserved':'Near-ankle D function, all bank geometry and patches, room background and RNG unchanged. Native adapter must replace exactly2strokes at runtime or raises.','limits':'Geometric rejection checks only; source matching and native edge appearance require the actual8098 render.'}
    if a.report:
        if a.report.exists():raise FileExistsError(a.report)
        a.report.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
