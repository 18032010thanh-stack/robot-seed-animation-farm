"""Actual R12b component protection and revealed joint-defect measurements."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw
from check_character_r11_cloth_g import load,record,flatten,find

H=Path(__file__).resolve().parent;R=H.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(H/'character_r12b.py')=='71ac6c052ccf32b310f9bc944ec36b62cd142f7502d39601cf22db3c32cec4db'
E=load(H/'character_r12b.py');rows=[]
def inside(point,path):
    x,y=point;v=False;p=flatten(path)
    for a,b in zip(p,p[1:]+p[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:v=not v
    return v
def min_distance(point,path):
    p=flatten(path);x,y=point;d=float('inf')
    for a,b in zip(p,p[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1];dd=dx*dx+dy*dy;t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/dd)) if dd else 0
        d=min(d,math.hypot(x-a[0]-t*dx,y-a[1]-t*dy))
    return d
for f in (8058,8070,8098,8117):
    source=R/f'private_reference/qa/r08_motion/SOURCE_F{f:06d}.png';actual=R/f'outputs/local-r12b-knee/frame_{f:06d}.png'
    paths={'source':source,'R12b':actual}
    for tag,folder in [('I3','local-r11-trouser-i3'),('G2','local-r11-cloth-g2'),('H4','local-r11-sleeve-h4')]:
        p=R/f'outputs/{folder}/frame_{f:06d}.png'
        if p.exists():paths[tag]=p
    arrays={k:np.asarray(Image.open(p).convert('RGB')).astype(int) for k,p in paths.items()}
    rp=record(E,f);rs=rp.records;cx,cy,width,*_=E['wide_camera'](f);s=960/width
    pixel=lambda x,y:(round((480+(x-cx)*s)*2),round((270+(y-cy)*s)*2))
    project=lambda q:[((480+(x-cx)*s)*2,(270+(y-cy)*s)*2) for x,y in flatten(q)]
    near=next(z[1][0] for z in rs if z[0]=='path' and z[1][0][:2]==[389,275] and z[1][1]=='151321')
    front=rs[find(rs,'535464')][1][0]
    upper_line=next(z[1][0] for z in rs if z[0]=='path' and len(z[1][0])==4 and z[1][2:] == ('090817',2.8)
                    and abs(z[1][0][0]-419.30669744)<1e-6)
    probes=[]
    for pt in ((414,292),(417.5,314.5),(417.5,315.5),(418,316),(424,325),(425,326)):
        x,y=pixel(*pt)
        probes.append({'world_xy':list(pt),'native_xy':[x,y],
          'rgb':{k:v[y,x].tolist() for k,v in arrays.items()},
          'inside_near_closed_fill':inside(pt,near),'inside_center_closed_fill':inside(pt,front),
          'distance_to_retained_near_upper_ink_centerline':min_distance(pt,upper_line)})
    protection={}
    regions=[]
    if 'I3' in arrays:
        regions += [('near_bare','I3',next(z[1][0] for z in rs if z[0]=='path' and '24212e' in str(z[1][1]))),('far_bare','I3',rs[0][1][0])]
    if 'H4' in arrays:
        needle='7b798d' if f==8058 else '5a596e'
        regions.append(('H4_sleeve','H4',next(z[1][0] for z in rs if z[0]=='path' and needle in str(z[1][1]))))
    for name,baseline,q in regions:
        mask=Image.new('L',(1920,1080));ImageDraw.Draw(mask).polygon(project(q),fill=255);inside_mask=np.asarray(mask)>0
        delta=np.abs(arrays['R12b']-arrays[baseline]);changed=inside_mask&(delta.max(axis=2)>0);yy,xx=np.where(changed)
        protection[name]={'baseline':baseline,'changed_pixels':int(changed.sum()),'max_RGB_delta':int(delta[changed].max()) if changed.any() else 0,
                          'bbox_native_xyxy':None if not len(xx) else [int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1]}
    rows.append({'frame':f,'image_sha256':{k:sha(p) for k,p in paths.items()},'probes':probes,'component_protection':protection})
j={'schema':1,'status':'FOUR_ACTUAL_KEYS_JOINT_DEFECT_MEASUREMENTS_NOT_PASS','candidate_sha256':sha(H/'character_r12b.py'),
 'script_sha256':sha(Path(__file__)),'frames':rows,
 'conclusion':'The8117 extra dark spur intersects the retained near-leg upper/right ink. The425/326 opening is outside both existing near/center closed fills and is already present in I3/G2. Ownership/ink separation alone is insufficient; actual joint fill/outline must be corrected.',
 'limits':['Numeric probes support the inspected source/actual crops; they do not constitute visual approval.',
  'Missing isolated8070 priors are not replaced with an equivalence claim.',
  'A native source-preserved foot/sleeve mask does not certify the adjacent upper-cuff/center-cloth joint.']}
p=R/'qa/near_knee_r12b_actual_support.json';data=json.dumps(j,indent=2)+'\n'
if p.exists():assert p.read_text()==data,'Frozen actual support differs.'
else:p.write_text(data)
print(json.dumps({'path':str(p.relative_to(R)),'sha256':sha(p),'protection':[{'frame':r['frame'],'regions':r['component_protection']} for r in rows],
 '8117_spur':rows[-1]['probes'][2],'8117_gap':rows[-1]['probes'][-1]}))
