"""Sparse exact-source support for R12b ownership; no scene image input."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from check_character_r11_cloth_g import load,record,find,flatten

H=Path(__file__).resolve().parent;R=H.parents[1]
E=load(H/'character_r12a.py')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((R/'private_reference/qa/r08_motion_independent/manifest.json').read_text())
rows=[]
def inside(pt,poly):
    x,y=pt;v=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:v=not v
    return v
for f in (8058,8070,8098,8117):
    sp=R/f'private_reference/qa/r08_motion/SOURCE_F{f:06d}.png'
    assert sha(sp)==manifest['source_frame_sha256'][str(f)]
    a=np.asarray(Image.open(sp).convert('RGB'))
    folder='github-r11/frames' if f==8070 else 'local-r11-cloth-g2'
    npth=R/f'outputs/{folder}/frame_{f:06d}.png';n=np.asarray(Image.open(npth).convert('RGB'))
    cx,cy,width,*_=E['wide_camera'](f);scale=960/width
    native=lambda x,y:(round((480+(x-cx)*scale)*2),round((270+(y-cy)*scale)*2))
    world=lambda x,y:(cx+(x/2-480)/scale,cy+(y/2-270)/scale)
    rec=record(E,f).records;front=rec[find(rec,'535464')][1][0]
    near=next(z[1][0] for z in rec if z[0]=='path' and z[1][0][:2]==[389,275] and z[1][1]=='151321')
    points=[]
    for xy in ((414,292),(412.5,300),(414,304),(416,307),(419,309)):
        x,y=native(*xy)
        points.append({'world_xy':list(xy),'sample_native_xy':[x,y],
            'source_rgb':a[y,x].tolist(),'existing_native_rgb':n[y,x].tolist(),
            'inside_R12a_near_closed_surface':inside(xy,flatten(near)),
            'inside_R12a_center_closed_surface':inside(xy,flatten(front)),
            'late_chalk_may_occlude':f>=8098})
    dark_rows=[]
    for wy in np.arange(303,316,.5):
        x0,y=native(410,wy);x1,_=native(423,wy)
        core=np.flatnonzero(a[y,x0:x1+1].mean(axis=1)<24)
        if len(core):dark_rows.append({'sample_world_y':round(world(x0,y)[1],3),
             'luma_lt24_span_x':[round(world(x0+int(core.min()),y)[0],3),round(world(x0+int(core.max()),y)[0],3)]})
    rows.append({'frame':f,'source_png_sha256':sha(sp),'camera':list(E['wide_camera'](f)),
      'existing_native':{'path':str(npth.relative_to(R)),'sha256':sha(npth),
                         'label':'R11 actual' if f==8070 else 'isolated G2 actual; not R12a'},
      'probes':points,'low_fold_dark_rows':dark_rows})
j={'schema':1,'status':'OBSERVED_SOURCE_AND_EXISTING_NATIVE_SUPPORT_NOT_R12B_ACTUAL',
 'source_mp4_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
 'script_sha256':sha(Path(__file__)),'frames':rows,
 'observed_source_landmarks_world':{
   '8058':{'low_fold_upper_tip':[418.8,307.2],'low_fold_left_return':[416.8,310.3]},
   '8070':{'low_fold_upper_tip':[415.6,308.5],'low_fold_left_return':[412.6,312.1]},
   '8098':{'low_fold_upper_tip':[414.9,310.7],'low_fold_left_return':[413.0,312.6]},
   '8117':{'low_fold_upper_tip':[413.9,309.7],'low_fold_left_return':[410.8,312.4]}},
 'observations':['8058 and8070 show one visually continuous gray near-knee/center cloth region under the hand. The V crease is not interrupted by a rising black divider.',
   'The visible dark low fold starts below the V and widens toward its lower return. The current native closed front outline rises much farther upward.',
   '8098/8117 chalk obscures the upper branch; the lower branch and low-fold notch remain partially visible.'],
 'interpretation':['Near-knee and center cloth are projected paint receivers of a visually continuous fabric region. Exact shirt/trouser ownership cannot be proven from these frames.',
   'Retain shared crease geometry and paint it on the actual visible receiver; do not lengthen it through a supposed occluder.',
   'Internal closed paint boundaries need not have visible ink. The source supports a low fold instead of the old full rising closure.'],
 'limits':['Source landmark uncertainty roughly0.5–1designpx due H264 softness/ink width. Control points between landmarks are authored interpolation, not measured hidden anatomy.',
           'Dark-row spans are support only; chalk specks and adjacent ink can enter the threshold. They do not alone define a silhouette or PASS.',
           'Existing native columns are isolated G2 or R11, not an unrendered R12a/R12b composite.'],
 'source_images_private_only':True,'render_asset_use':False}
p=R/'qa/near_knee_r12b_source_support.json';data=json.dumps(j,indent=2)+'\n'
if p.exists():assert p.read_text()==data,'Frozen source support differs.'
else:p.write_text(data)
print(json.dumps({'path':str(p.relative_to(R)),'sha256':sha(p),
 '8058_probe':rows[0]['probes'][0]}))
