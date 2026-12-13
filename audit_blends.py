"""Validate saved media paths and edit boundaries on a fresh runner, without drawing frames."""
import bpy,os,json,sys
from pathlib import Path
root=Path.cwd()
rows=[]
for p in [*sorted(Path('plates').glob('*.blend')),Path('Actors.blend'),Path('delivery/Edit.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(root/p),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    record={'file':str(p),'objects':len(sc.objects),'fps':sc.render.fps,'camera':sc.camera.name if sc.camera else None}
    missing=set()
    for x in [*bpy.data.images,*bpy.data.fonts,*bpy.data.sounds]:
        if x.filepath and x.filepath!='<builtin>' and not getattr(x,'packed_file',None) and not os.path.isfile(bpy.path.abspath(x.filepath)) and getattr(x,'users',0)>0:
            missing.add(x.filepath)
    record['missing']=sorted(missing)
    if p.name=='Edit.blend':
        seq=sc.sequence_editor.sequences_all
        movies=sorted((q.frame_final_start,q.frame_final_end,q.filepath) for q in seq if q.type=='MOVIE')
        assert movies[0][0]==1 and movies[-1][1]==649 and all(a[1]==b[0] for a,b in zip(movies,movies[1:]))
        for q in movies:assert Path(bpy.path.abspath(q[2])).exists(),q
        record['picture']=movies
        record['audio']=[(s.name,s.frame_final_start,s.frame_final_end) for s in seq if s.type=='SOUND']
        assert record['audio'][0][1:]==(1,649)
    elif p.name=='Actors.blend':
        gp=next(q for q in sc.objects if q.type=='GREASEPENCIL')
        record['keys']=len(gp.data.layers[0].frames)
        assert record['keys']==128
    else:assert sc.camera
    rows.append(record);print(record,flush=True)
Path('blender-audit.json').write_text(json.dumps(rows,indent=2))
assert not any(q['missing'] for q in rows)
