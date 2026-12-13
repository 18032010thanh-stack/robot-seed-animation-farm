"""Bounded R12b ownership/ink preflight. No Blender render or visual PASS."""
from pathlib import Path
import ast,hashlib,json,math
from check_character_r11_cloth_g import load,record,find,flatten,crossing

H=Path(__file__).resolve().parent
old=H/'character_r12a.py';new=H/'character_r12b.py'
O,N=load(old),load(new)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def inside(point,poly):
    x,y=point;yes=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:yes=not yes
    return yes

def distance_to_edges(point,poly):
    x,y=point;best=float('inf')
    for a,b in zip(poly,poly[1:]+poly[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy))) if dx*dx+dy*dy else 0
        best=min(best,math.hypot(x-a[0]-t*dx,y-a[1]-t*dy))
    return best

rows=[]
for f in range(8058,8118):
    a,b=record(O,f),record(N,f);ar,br=a.records,b.records
    ai,bi=find(ar,'535464'),find(br,'535464');ae,be=find(ar,'777384'),find(br,'777384')
    assert ar[:ai]==br[:bi],(f,'trousers/ankle/pre-front changed')
    assert ar[ai][1][:2]==br[bi][1][:2],(f,'closed fill or palette changed')
    assert br[bi][1][2:]==(None,0)
    front=br[bi][1][0]
    assert br[bi+1]==('path',(front[:7],None,'090817',2.5),{})
    upper=br[bi+2]
    assert upper[0]=='path' and upper[1][1:]==(None,'090817',2.5)
    if len(front)>10:
        assert upper[1][0]==[*front[8][-2:],*front[9:-1]],(f,'upper return ink changed')
    else:
        def value(a,q,t):return tuple((1-t)**3*a[k]+3*(1-t)**2*t*q[k]+3*(1-t)*t*t*q[k+2]+t**3*q[k+4] for k in (0,1))
        for i in range(41):
            v=i/40;original=value(front[7][-2:],front[8],1/3+v*2/3)
            retained=value(upper[1][0][:2],upper[1][0][2],v)
            assert math.dist(original,retained)<1e-9,(f,'late de Casteljau upper border mismatch')
    assert ar[ai+1:ae]==br[bi+3:be-6],(f,'G2 paint/warm return/hatches changed')
    assert ar[ae:]==br[be:],(f,'H4/HandF/head or remaining body changed')
    added=br[be-6:be];stem,notch=added[:2]
    assert stem[0]=='path' and stem[1][0][:2]==list(front[6][-2:])
    assert stem[1][1:]==(None,'090817',2.5)
    assert notch[0]=='path' and notch[1][1:]==('090817',None,0)
    assert not crossing(flatten(stem[1][0])) and not crossing(flatten(notch[1][0]))
    # All four new paint records are the identical I3 feature/material. Only
    # receiver/depth differs; this is not a second independent crease shape.
    cuff_dx=O['at'](f,(8058,0),(8098,0),(8117,-2.3))[0]
    source_crease=[z for z in ar[:ai] if z[0]=='path' and isinstance(z[1][1],tuple)
        and z[1][1][0]=='grad' and any(abs(z[1][0][0]-(x+cuff_dx))<1e-8 for x in (399.4,400.8))]
    assert len(source_crease)==4,(f,'crease identification',len(source_crease))
    assert added[2:]==source_crease,(f,'crease data changed')
    assert all(b.clips_at_record[i]==[front] for i in range(be-4,be))
    assert b.c.all[:-1]==a.c.all and b.c.all[-1]==front
    assert not b.c.stack and not b.c.clips
    assert O['wide_layout'](f)==N['wide_layout'](f) and O['wide_camera'](f)==N['wide_camera'](f)
    near=next(z[1][0] for z in br if z[0]=='path' and z[1][0][:2]==[389,275] and z[1][1]=='151321')
    polys=[flatten(near),flatten(front)]
    pts=flatten(stem[1][0])+flatten(notch[1][0])
    external=[pt for pt in pts if not any(inside(pt,q) for q in polys)]
    # A source ink border can extend by its halfwidth beyond a filled cloth
    # edge. Record the actual amount rather than widening a raster ROI.
    maximum=max((min(distance_to_edges(pt,q) for q in polys) for pt in external),default=0.)
    assert maximum<1.26,(f,'new fold exceeds cloth/ink-edge support',maximum)
    rows.append({'frame':f,'all_existing_closed_fill_contours_and_G2_palette_exact':True,
        'trousers_ankle_HandF_H4_controls_camera_exact':True,'new_crease_geometry_material_exact_I3':True,
        'only_center_receiver_addition_for_shared_crease':True,'source_opaque_center_fill_prevents_double_paint':True,
        'upper_return_ink_exact_geometry':True,
        'new_stem_anchor':list(stem[1][0][:2]),'notch_tips_world':[list(notch[1][0][:2]),list(stem[1][0][-1][-2:])],
        'max_new_fold_centerline_outside_cloth_union_designpx':maximum,
        'clip_scopes_balanced':True,'sampled_self_crossing':False,'old_records':len(ar),'new_records':len(br)})

def rest_ast(p):
    t=ast.parse(p.read_text());t.body=[n for n in t.body if not isinstance(n,ast.FunctionDef) or n.name!='draw_character'];return ast.dump(t)
assert rest_ast(old)==rest_ast(new)
proof={'schema':1,'status':'ALL60_SOURCE_OWNERSHIP_AND_SCOPE_PREFLIGHT_ONLY_NO_RENDER',
 'candidate_sha256':sha(new),'parent_R12a_sha256':sha(old),'frames':rows,
 'non_draw_module_AST_unchanged':True,'native_canvas_and_guard_helper_unchanged':True,
 'limits':['40samples per cubic. Source ownership is a projected visual interpretation; exact garment/anatomical labels remain uncertain.',
           'Draw/clip equality does not prove native raster/alpha output.',
           'Late source chalk covers the upper V; preserved continuation is not a hidden-line observation.',
           'Lower fold pose offsets are measured at8058/8070/8098/8117 and attached to existing cloth controls; impact raster timing still needs the normal scene motion review.'],
 'first_actual_gate':8058,'followup_risk_keys_if_gain':[8070,8098,8117],
 'rendered':False,'quality_pass':False}
p=H/'character_r12b_preflight.json';data=json.dumps(proof,indent=2)+'\n'
if p.exists():assert p.read_text()==data,'Frozen R12b proof differs.'
else:p.write_text(data)
print(json.dumps({'candidate_sha256':sha(new),'proof_sha256':sha(p),'frames':len(rows),
 'max_fold_support_distance':max(r['max_new_fold_centerline_outside_cloth_union_designpx'] for r in rows)}))
