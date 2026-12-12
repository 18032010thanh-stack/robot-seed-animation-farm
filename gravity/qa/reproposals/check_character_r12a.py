"""Source/record preflight of exact G2/H4/I3 composition; never a visual gate."""
from pathlib import Path
import ast,difflib,hashlib,json
from build_character_r12a import BASE,VARIANTS,source_edits
from check_character_r11_cloth_g import load,record,find

H=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
candidate=H/'character_r12a.py'
envs={'BASE':load(H/BASE[0]),'R12A':load(candidate)}
envs.update({tag:load(H/spec[0]) for tag,spec in VARIANTS.items()})

def annotated(p):
    return [(z,p.clips_at_record.get(i)) for i,z in enumerate(p.records)]

def expected_records(base,variants):
    serial=lambda seq:[json.dumps(x,sort_keys=True,separators=(',',':')) for x in seq]
    base_keys=serial(base);edits=[]
    for tag,seq in variants.items():
        for op,a,b,c,d in difflib.SequenceMatcher(None,base_keys,serial(seq),autojunk=False).get_opcodes():
            if op!='equal':edits.append((a,b,seq[c:d],tag))
    edits.sort(key=lambda e:(e[0],e[1]))
    for a,b in zip(edits,edits[1:]):
        assert a[1]<=b[0],('record-scope overlap',a[3],b[3])
        assert not (a[0]==a[1]==b[0]),('ambiguous insertion',a[3],b[3])
    result=base[:]
    for a,b,seq,tag in reversed(edits):result[a:b]=seq
    return result,edits

trees={name:ast.parse((H/file).read_text()) for name,file in
       [('BASE',BASE[0]),('R12A','character_r12a.py')]+[(tag,spec[0]) for tag,spec in VARIANTS.items()]}
def non_draw_ast(tree):
    return ast.dump(ast.Module(body=[n for n in tree.body if not isinstance(n,ast.FunctionDef) or n.name!='draw_character'],type_ignores=[]))
assert all(non_draw_ast(t)==non_draw_ast(trees['BASE']) for t in trees.values())
rows=[]
for frame in range(8058,8118):
    rp={name:record(env,frame) for name,env in envs.items()}
    expected,edits=expected_records(annotated(rp['BASE']),{tag:annotated(rp[tag]) for tag in VARIANTS})
    assert annotated(rp['R12A'])==expected,(frame,'combined draw/material/clip record differs from isolated proposals')
    expected_clips,_=expected_records(rp['BASE'].c.all,{tag:rp[tag].c.all for tag in VARIANTS})
    assert rp['R12A'].c.all==expected_clips,(frame,'unexpected new clipping surface')
    for name,env in envs.items():
        assert env['wide_layout'](frame)==envs['BASE']['wide_layout'](frame)
        assert env['wide_camera'](frame)==envs['BASE']['wide_camera'](frame)
        assert not rp[name].c.stack and not rp[name].c.clips
    a,b=rp['BASE'].records,rp['R12A'].records
    ia,ib=find(a,'24212e'),find(b,'24212e')
    assert a[ia:ia+5]==b[ib:ib+5],(frame,'bare near ankle changed')
    assert a[0]==b[0],(frame,'first far barefoot fill changed')
    gi,ci=find(rp['G2'].records,'535464'),find(b,'535464')
    ge,ce=find(rp['G2'].records,'777384'),find(b,'777384')
    assert annotated(rp['G2'])[gi:ge]==annotated(rp['R12A'])[ci:ce]
    rows.append({'frame':frame,'combined_records_exact_isolated_G2_H4_I3_composition':True,
                 'unowned_records_and_clip_assignments_exact_base':True,'front_G2_records_exact':True,
                 'near_bare_ankle_F_records_exact':True,'far_barefoot_first_fill_exact':True,
                 'controls_and_camera_exact_base':True,'clip_scopes_balanced':True,
                 'record_counts':{name:len(p.records) for name,p in rp.items()},
                 'record_edit_counts':{tag:sum(e[3]==tag for e in edits) for tag in VARIANTS}})

base,source_changes=source_edits()
proof={'schema':1,'status':'ALL60_SOURCE_AND_DRAW_RECORD_PREFLIGHT_ONLY_NO_RENDER',
 'candidate_sha256':sha(candidate),'source_merge_manifest_sha256':sha(H/'character_r12a_merge.json'),
 'frames':rows,'conflicting_source_hunks':0,
 'all_non_draw_module_AST_exact_R11':True,
 'guarded_surface_reflection_AST_exact_R11':True,
 'no_new_imports_or_hidden_closeup_dependency':True,
 'no_active_source_write':True,'rendered':False,
 'limits':['Mocked draw records check source composition and clip state, not Blender triangulation, transparency ordering or raster output.',
           'Adding draw calls shifts native canvas depths. Isolated pixel preservation does not guarantee combined pixel preservation.',
           'Head C and FX N are not included; root owns their integration and final dependency fingerprint.',
           'G2 front coverage of the I3 crease tip remains unresolved by this exact composition.']}
p=H/'character_r12a_preflight.json';data=json.dumps(proof,indent=2)+'\n'
if p.exists():assert p.read_text()==data,'Frozen R12a preflight differs.'
else:p.write_text(data)
print(json.dumps({'candidate_sha256':sha(candidate),'proof_sha256':sha(p),'frames':len(rows),
                 'first_record_counts':rows[0]['record_counts'],'last_record_counts':rows[-1]['record_counts']}))
