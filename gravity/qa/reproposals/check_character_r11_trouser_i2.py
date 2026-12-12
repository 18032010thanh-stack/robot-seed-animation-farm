"""I2 all60 scope/layer check against frozen I; actual8058 still required."""
from pathlib import Path
import ast,hashlib,json
from check_character_r11_cloth_g import load,record,find,flatten,crossing
H=Path(__file__).resolve().parent
Ofile=H/'character_r11_trouser_i.py';Nfile=H/'character_r11_trouser_i2.py'
O,N=load(Ofile),load(Nfile);rows=[]
for f in range(8058,8118):
    a,b=record(O,f),record(N,f);ar,br=a.records,b.records
    oi,ni=find(ar,'343443'),find(br,'343443');oe,ne=find(ar,'646173'),find(br,'646173')
    assert ar[:oi]==br[:ni] and ar[oe:]==br[ne:],(f,'nontrouser change')
    assert ar[oi][1][:2]==br[ni][1][:2],(f,'far contour or base palette changed')
    far=br[ni][1][0]
    ink=next(i for i,z in enumerate(br) if z[0]=='path' and z[1]==(far,None,'090817',3.5))
    far_fields=[i for i,z in enumerate(br) if z[0]=='field' and z[1][0]==far]
    assert len(far_fields)==2 and all(ni<i<ink for i in far_fields)
    for needle in ('151321','464452','24212e'):
        ia,ib=find(ar,needle),find(br,needle)
        assert ar[ia]==br[ib],(f,'near silhouette/base/ankle changed',needle)
    ia,ib=find(ar,'24212e'),find(br,'24212e')
    assert ar[ia:ia+5]==br[ib:ib+5],(f,'bare ankle changed')
    oldf=[z for z in ar[oi:oe] if z[0]=='field' and z[1][1][:2]==[416,344.6]]
    newf=[z for z in br[ni:ne] if z[0]=='field' and z[1][1][:2]==[416,344.6]]
    assert oldf==newf
    def ridge(rs):return [z for z in rs if z[0]=='path' and isinstance(z[1][2],tuple) and z[1][2][0]=='grad' and len(z[1][0])==4 and len(z[1][0][2])==6 and 323<z[1][0][1]<335]
    assert ridge(ar)==ridge(br)
    for i,z in enumerate(br[ni:ne],ni):
        if z[0]=='path':assert not crossing(flatten(z[1][0])),(f,i,'self-cross')
        elif z[0]=='field':assert not crossing(flatten(z[1][0])),(f,i,'field self-cross')
    assert not b.c.clips and not b.c.stack
    assert O['wide_layout'](f)==N['wide_layout'](f)
    rows.append({'frame':f,'far_outline_after_all_far_paint':True,'I_trouser_contours_and_base_palette_exact':True,
      'ankle_F_and_other_body_records_exact':True,'right_cuff_field_and_F_ridge_exact':True,
      'pose_camera_load_exact':True,'clips_balanced':True,'sampled_self_crossing':False,
      'old_draw_records':len(ar),'new_draw_records':len(br)})
def funcs(p):return {n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(Ofile),funcs(Nfile);assert [k for k in a if a[k]!=b[k]]==['draw_character']
result={'status':'GEOMETRY_SCOPE_LAYER_ONLY_BEFORE_I2_ACTUAL8058','candidate_sha256':hashlib.sha256(Nfile.read_bytes()).hexdigest(),
 'parent_I_sha256':hashlib.sha256(Ofile.read_bytes()).hexdigest(),'frames':rows,'existing_helpers_AST_exact':True,
 'expected_delta_mask':'Same predeclared oldR11/newI contour union plus authored ink and3nativepixelAA; I2 does not change contours or enlarge it.',
 'scope':'Far ink after paint; cooler measured far reflection tint; source-specific filled narrow crease shapes and wider/repositioned short hem markings.',
 'front_occlusion_dependency':'Tip at world414,292 in8058 remains behind current front; no front overlay or alteration.',
 'limitations':['Geometry and draw ordering do not approve native material/triangulation output.','Thin fill visual softness and contact require actual source/frame comparison.'],
 'actual_gate_order':[8058,8098,8117]}
p=H/'character_r11_trouser_i2_geometry.json';data=json.dumps(result,indent=2)+'\n'
if p.exists():assert p.read_text()==data,'Frozen I2 proof differs.'
else:p.write_text(data)
print('60states exact I contour/base/ankle/other body; corrected far ink order, bounded crease/hatch shapes.')
print(hashlib.sha256(p.read_bytes()).hexdigest())
