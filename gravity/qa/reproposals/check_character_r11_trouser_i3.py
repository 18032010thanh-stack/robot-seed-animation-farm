"""I3 all60 exact-record scope: split only the near left outline/hem width."""
from pathlib import Path
import ast,hashlib,json
from check_character_r11_cloth_g import load,record
H=Path(__file__).resolve().parent
old=H/'character_r11_trouser_i2.py';new=H/'character_r11_trouser_i3.py'
O,N=load(old),load(new);rows=[]
for f in range(8058,8118):
    a,b=record(O,f),record(N,f);ar,br=a.records,b.records
    i=next(i for i,z in enumerate(ar) if z[0]=='path' and z[1][0][:2]==[389,275] and z[1][2:] == ('090817',4.0))
    assert ar[:i]==br[:i] and ar[i+1:]==br[i+2:],(f,'unrelated draw changed')
    q=ar[i][1][0];u,v=br[i:i+2]
    assert u==('path',(q[:4],None,'090817',4.0),{})
    assert v==('path',([*q[3][-2:],q[4]],None,'090817',2.8),{})
    assert u[1][0][-1][-2:]==tuple(v[1][0][:2])
    assert v[1][0][-1][-2:]==(416,347)
    assert a.c.all==b.c.all and not b.c.stack and not b.c.clips
    assert O['wide_layout'](f)==N['wide_layout'](f)
    rows.append({'frame':f,'only_left_outline_draw_split':True,'shaft_width':4.0,'terminal_hem_width':2.8,
      'shared_join':list(v[1][0][:2]),'fixed_end':[416,347],
      'all_other_geometry_material_controls_and_clips_exact_I2':True,
      'ankle_not_repainted':True,'opaque_ink_only':True})
def funcs(p):return {n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(old),funcs(new);assert [k for k in a if a[k]!=b[k]]==['draw_character']
j={'status':'EXACT_ALL60_SCOPE_ONLY_BEFORE_ACTUAL8117','candidate_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),
 'parent_I2_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'frames':rows,'existing_helpers_AST_exact':True,
 'native_implementation':'Two adjoining opaque strokes follow the identical existing cubics; the wider round cap stays at the left corner, and the terminal return uses previousF width2.8.',
 'limits':['Record equality and shared endpoints do not prove rasterized join quality or glint recovery.','Source glint is brighter/wider than oldF; restoringF is only regression repair.'],
 'actual_gate_order':[8117,8058]}
p=H/'character_r11_trouser_i3_geometry.json';data=json.dumps(j,indent=2)+'\n'
if p.exists():assert p.read_text()==data,'Frozen I3 proof differs.'
else:p.write_text(data)
print('60states: one near outline draw split; exact I2 shapes/material/ankle/other controls, no glint overlay.')
print(hashlib.sha256(p.read_bytes()).hexdigest())
