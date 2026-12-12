"""Diagnostic pixels for already-viewed R11/source frames, never a visual gate."""
from pathlib import Path
from PIL import Image
import hashlib
import json
import numpy as np

B=Path(__file__).resolve().parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def warmtop(a,x0,x1,y0,y1):
    crop=a[int(y0*2):int(y1*2),int(x0*2):int(x1*2)]
    r,g,bl=np.moveaxis(crop,2,0)
    mask=(r>140)&(g>115)&(r-bl>23)&(r-g>3);ys=[]
    for col in range(mask.shape[1]):
        ids=np.flatnonzero(mask[:,col])
        if len(ids):ys.append(y0+ids[0]/2)
    return float(np.median(ys)) if len(ys)>=(x1-x0) else None


def hem(a):
    col=a[600:686,860];ids=np.flatnonzero(col.max(1)<55)
    return (600+int(ids[-1]))/2 if len(ids) else None


def runs(mask,x0):
    result=[];start=None
    for i,on in enumerate(mask.tolist()+[False]):
        if on and start is None:start=i
        if not on and start is not None:
            result.append([x0+start/2,x0+(i-1)/2]);start=None
    return result


def main():
    techpath=B/'outputs/github-r11/TECHNICAL_VERIFICATION.json'
    tech=json.loads(techpath.read_text());assert tech['source_sha256']=='b1947dd45b1cce4630e62ef5575a32a6948f73d1a2fa1d57cbaa9d87cba0f4d3'
    oldpath=B/'qa/near_ankle_r10fd_material_probes.json';old=json.loads(oldpath.read_text())
    frows={x['frame']:{r['screen_y']:r['F'] for r in x['rows']} for x in old['frames']}
    sourcem=json.loads((B/'private_reference/qa/r08_motion_independent/manifest.json').read_text())
    impacts=[8097,8098,8099,8100,8101,8102,8107,8108,8109,8110]
    early=list(range(8058,8066))
    hand=[8081,8082,8083,8084,8085,8086,8098]
    ankle_rows={8058:[315,316,318,320,322,326,330,334,338],
        8098:[326,328,330,332,334,336,338,340],
        8099:[330,332,334,336,338,340,342],
        8108:[330,332,334,336,338,340,342,344],
        8117:[332,334,336,338,340,342,344,346]}
    report={'status':'NUMERIC_SUPPORT_ONLY_AFTER_ALL60_VISUAL_SHEETS',
        'source_sha256':tech['source_sha256'],'source_commit':tech['source_commit'],'run_id':tech['run_id'],
        'technical_record_sha256':sha(techpath),'old_local_F_profile':str(oldpath.relative_to(B)),
        'old_local_F_profile_sha256':sha(oldpath),
        'methods':{'impact':'Visible warm top median: R>140,G>115,R-B>23,R-G>3; hem last maxRGB<55 at designx430 in y300–343.',
            'hand':'Dark runs maxRGB<85, designx397–408 at rows270–272. These support upper cap/return only; lower wrist is partly chalk-occluded.',
            'ankle':'Warm peak maximizes (R-B)*R inside designx418–428. Width counts R>130 andR-B>20, divided by2. Values are not precise anatomical/material boundaries.',
            'early':'Small early motion check uses same source/R11 shoulder, fist and hem probes; no time shift or camera compensation.'},
        'edge_uncertainty_design_px':[.5,1.0],
        'impact':[],'early':[],'hand':[],'ankle':[]}
    for f in sorted(set(impacts+early+hand+list(ankle_rows))):
        sp=B/f'private_reference/qa/r08_motion/SOURCE_F{f:06}.png'
        npth=B/f'outputs/github-r11/frames/frame_{f:06}.png'
        assert sha(sp)==sourcem['source_frame_sha256'][str(f)]
        assert sha(npth)==tech['frame_png_sha256'][str(f)]
        arrays={'source':np.array(Image.open(sp).convert('RGB')).astype(int),
                'R11':np.array(Image.open(npth).convert('RGB')).astype(int)}
        if f in impacts or f in early:
            row={'frame':f}
            for key,a in arrays.items():
                row[key]={'near_shoulder_warm_top':warmtop(a,458,463,220 if f in early else 245,280),
                    'near_fist_warm_top':warmtop(a,391,398,245,280),'hem_bottom_x430':hem(a)}
            report['early' if f in early else 'impact'].append(row)
        if f in hand:
            report['hand'].append({'frame':f,'rows':[{'design_y':y,**{
                key:runs(a[round(y*2),794:816].max(1)<85,397) for key,a in arrays.items()}}
                for y in [270,271,272]]})
        if f in ankle_rows:
            rows=[]
            for y in ankle_rows[f]:
                row={'screen_y':y}
                for key,a in arrays.items():
                    line=a[y*2,836:856];i=int(((line[:,0]-line[:,2])*line[:,0]).argmax())
                    support=np.nonzero((line[:,0]>130)&((line[:,0]-line[:,2])>20))[0]
                    row[key]={'peak_x':418+i/2,'peak_RGB':line[i].tolist(),'threshold_width_designpx':len(support)/2}
                if y in frows.get(f,{}):row['prior_local_F']=frows[f][y]
                rows.append(row)
            report['ankle'].append({'frame':f,'source_png_sha256':sha(sp),'R11_png_sha256':sha(npth),'rows':rows})
    p=B/'qa/wide_r11_body_numeric_support.json';data=json.dumps(report,indent=2)+'\n'
    if p.exists():assert p.read_text()==data,'Preserve frozen diagnostic; use a new record.'
    else:p.write_text(data)
    print('support',sha(p))
    print('early',json.dumps(report['early']))
    print('impacts',json.dumps(report['impact']))
    for row in report['ankle']:
        print('ankle',row['frame'],json.dumps(row['rows']))


if __name__=='__main__':main()
