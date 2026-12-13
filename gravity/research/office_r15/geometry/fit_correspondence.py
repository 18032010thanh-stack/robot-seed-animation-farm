"""Source-only OFFICE R15 geometry study. No scene edits or render calls.

Retains R14 source identities and adds the first central corridor bank and
near chair. Source pixels are measurements only; no raster is saved here.
The fixed-camera trial is preserved before the joint solve.
"""
from pathlib import Path
import json, math, hashlib
import numpy as np
from scipy.optimize import least_squares

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
CONTRACT=ROOT/'data/office_309_354.json'
c=json.loads(CONTRACT.read_text())
cams={r['frame']:r for r in c['camera_keys']}
FRAMES=[326,330,335]

def camera(frame):
    a=cams[frame]
    return np.array([*a['position'][:2],a['position'][2]+4.5,a['yaw'],a['pitch'],a['roll'],1920*a['lens_mm']/36])

def project(cam,points):
    x,y,z,yaw,pitch,roll,fp=cam
    R=np.array([math.cos(yaw),math.sin(yaw),0.])
    F=np.array([-math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)])
    U=np.cross(R,F)
    R,U=R*math.cos(roll)+U*math.sin(roll),U*math.cos(roll)-R*math.sin(roll)
    d=np.asarray(points)-np.array([x,y,z]);depth=d@F
    return np.c_[960+(d@R)*fp/depth,540-(d@U)*fp/depth]

original=json.loads((ROOT/'research/office_r14/floor40_bundle_r14/candidate_floor40_bundle_r14.json').read_text())
SOURCE={v['frame']:v['source'] for v in original['views']}
MID={326:{'mid_back':[[887,616],[1108,616],[1109,680],[887,680]],'mid_div_far':[[996,629]],'mid_div_near':[[1018,680]],'near_chair':[[332,806],[390,770]]},
     330:{'mid_back':[[883,616],[1122,614],[1125,682],[885,681]],'mid_div_far':[[998,630]],'mid_div_near':[[1019,681]],'near_chair':[[255,827],[328,791]]},
     335:{'mid_back':[[847,597],[1183,594],[1185,694],[849,697]],'mid_div_far':[[1013,616]],'mid_div_near':[[1038,710]],'mid_near_table':[[709,839],[1361,836]]}}
for f in FRAMES:SOURCE[f].update(MID[f])

l=c['r14_layout']['corridor']
p0=np.r_[np.concatenate([camera(f)[:6] for f in FRAMES]),camera(330)[6],
         [l[k] for k in ('column_x','column_y','column_width','column_depth','column_pitch','room_left_x','room_right_x','room_front_y','room_depth','sign_x','sign_z','sign_width','sign_height','foreground_x','foreground_back_y','foreground_width','foreground_top','foreground_worktop')],
         [4.17,1.3,4.4,2.1,.8,1.3,1.15], [1.918,-1.685,1.19,.440]]
lo=np.r_[[1.,-16.,1.,-.15,-.15,-.06]*3,850., .1,-.5,.3,.3,3.5,3.5,7.,3.,3.,4.5,1.3,1.3,1.,2.,-3.,.8,1.,.6, 3.,-.8,2.,1.,.65,1.1,.95, .5,-4.,.8,.25]
hi=np.r_[[9.,4.,3.,.15,.15,.06]*3,2000., 3.5,9.,1.5,1.8,14.,8.,13.,18.,15.,11.,2.6,4.,2.3,7.,5.,3.,1.9,1.3, 5.5,4.,9.,3.5,1.15,1.8,1.7, 3.6,3.,1.7,1.2]

def geometry(p,frame):
    cam=np.r_[p[6*FRAMES.index(frame):6*FRAMES.index(frame)+6],p[18]]
    x,y,w,d,pitch=p[19:24]
    def column(cy):return [[x-w/2,cy-d/2,3.7],[x+w/2,cy-d/2,3.7],[x+w/2,cy+d/2,3.7],[x-w/2,cy-d/2,0]]
    first=column(y)
    second=column(y+pitch)
    if frame==326:first=[first[0],first[3]]
    if frame==335:first=[]
    xl,xr,yf,depth=p[24:28]
    room=[[xl,yf,3.4],[xr,yf,3.4],[xl,yf+depth,3.4],[xl,yf,0]]
    sx,sz,sw,sh=p[28:32]
    sign=[[sx-sw/2,yf-.03,sz+sh/2],[sx+sw/2,yf-.03,sz+sh/2],[sx+sw/2,yf-.03,sz-sh/2],[sx-sw/2,yf-.03,sz-sh/2]]
    bx,by,bw,bt,bz=p[32:37]
    board=[[bx-bw/2,by,bt],[bx+bw/2,by,bt],[bx-bw/2,by,bz],[bx+bw/2,by,bz]]
    if frame==335:board=board[:1]
    x,y,L,w,top,back,div=p[37:44];Y=y+L
    g={'first_column':first,'second_column':second,'room':room,'sign':sign,'board':board,
       'mid_back':[[x-w/2,Y,back],[x+w/2,Y,back],[x+w/2,Y,top],[x-w/2,Y,top]],
       'mid_div_far':[[x,Y-.1,div]],'mid_div_near':[[x,y,div]],'mid_near_table':[[x-w/2,y,top],[x+w/2,y,top]]}
    x,y,z,w=p[44:48];g['near_chair']=[[x,y-w/2,z],[x,y+w/2,z]]
    return cam,g

def residual(p):
    a=[]
    for f in FRAMES:
        cam,g=geometry(p,f)
        for name,obs in SOURCE[f].items():
            if not len(obs):continue
            sigma=5. if name=='mid_near_table' else (4. if name in ('near_chair','sign') else 3.)
            a.extend(((project(cam,g[name])-np.array(obs))/sigma).ravel())
    # Prevent a furniture-only fit from choosing an unobservably tiny table.
    # These loose scale priors do not substitute for image evidence.
    for i,target,spread in ((21,.8,.3),(22,.9,.4),(23,10.,4.),(27,8.,4.),(30,2.7,1.),(31,1.8,.5),(34,1.8,.8),(35,1.36,.3),(36,.82,.25),(40,2.1,.7),(41,.82,.22),(42,1.35,.3),(43,1.2,.3)):
        a.append((p[i]-target)/spread)
    for i in range(3):
        a.append(p[i*6+5]/.025)
    return np.array(a)

def evidence(p):
    rows=[]
    for f in FRAMES:
        cam,g=geometry(p,f);obs={k:v for k,v in SOURCE[f].items() if len(v)}
        pred={k:project(cam,g[k]).tolist() for k in obs}
        errors={k:np.linalg.norm(np.array(pred[k])-np.array(obs[k]),axis=1).tolist() for k in obs}
        rows.append({'frame':f,'camera':cam.tolist(),'observed':obs,'projected':pred,'errors_px':errors})
    return rows

if __name__=='__main__':
    fit=least_squares(residual,p0,bounds=(lo,hi),loss='soft_l1',f_scale=2.,x_scale='jac',max_nfev=1500)
    out={'schema':'gravity.office-r15-correspondence-joint-study.v1','status':'isolated source geometry fit, not promoted or rendered','source_reference_sha256':c['source_sha256'],'baseline_contract_sha256':hashlib.sha256(CONTRACT.read_bytes()).hexdigest(),'parameters':fit.x.tolist(),'parameter_groups':{'0:18':'three camera XYZ/yaw/pitch/roll','18':'focal pixels','19:24':'column x/y/width/depth/pitch','24:28':'room left/right/front/depth','28:32':'sign x/z/width/height','32:37':'foreground board x/y/width/top/bottom','37:44':'central bank x/near_y/length/width/worktop/back_top/divider_top','44:48':'nearest chair back plane x/y/top/width'},'evaluations':fit.nfev,'cost':float(np.linalg.norm(fit.fun)),'baseline':evidence(p0),'candidate':evidence(fit.x),'limits':['Mid near-table corners at335 meet the foreground board occluder; their interpretation has lower confidence and sigma5px.','Near-chair evidence is the same first chair at326/330; the visible chair at335 is a farther chair and is not treated as the same object.','Rendered native visibility and image comparison are still required; a fit cannot approve furniture identity.'],'render_calls':0,'production_files_changed':False}
    (OUT/'corridor_joint_correspondence_candidate.json').write_text(json.dumps(out,indent=2)+'\n')
    for phase in ('baseline','candidate'):
        e=[q for v in out[phase] for vals in v['errors_px'].values() for q in vals]
        print(phase,'median',float(np.median(e)),'max',max(e),'rms',float(np.sqrt(np.mean(np.square(e)))))
    print('params',fit.x.tolist())
