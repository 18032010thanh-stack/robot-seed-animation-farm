from pathlib import Path
import json,numpy as np
from scipy.optimize import least_squares
ROOT=Path('/workspace/scratch/0caf86e1af75');OUT=ROOT/'office_research/floor0_bundle_r14'
exec((ROOT/'office_research/refit_source340_consistent.py').read_text().split('# Same rail center')[0])
source={
309:{'top':[[315,242],[635,338],[845,400],[994,447],[1102,481],[1186,506],[1252,527]],'sill':[[258,806],[612,776],[836,755],[992,744],[1100,736],[1184,731],[1253,726]],'column':[[1249,463],[1330,449],[1363,466]],'partition':[[1271,817],[1639,737],[821,1016],[1646,841]],'chair':[[725,764],[828,755]]},
316:{'top':[[229,218],[629,321],[871,388],[1009,447],[1102,480],[1196,508],[1268,530]],'sill':[[163,872],[586,826],[843,804],[1001,782],[1104,771],[1210,754],[1285,748]],'column':[[1272,465],[1357,446],[1389,464]],'partition':[[1445,954],[1746,752],[1760,881]],'chair':[[669,810],[810,795]]},
321:{'top':[[379,265],[682,329],[904,370],[1048,412]],'sill':[[668,727],[882,712],[1037,701]],'column':[[1218,431],[1295,417],[1324,430]],'partition':[[1125,679],[1515,656],[851,846],[1523,747]],'chair':[[757,689],[839,686]]}}
# Manually inspected visible points only. Hidden near tableworktop316 and lower first mullion321 omitted.
frames=[309,316,321]
contract=json.loads((ROOT/'gravity_repo/gravity/data/office_309_354.json').read_text());keys={q['frame']:q for q in contract['camera_keys']}
p0=np.r_[*[keys[f]['position']+[keys[f]['yaw'],keys[f]['pitch'],keys[f]['roll']] for f in frames],1419,2.4,1.35,10.6,.78,.90,5.65,-1.50,6.5,1.435,2.75,.76,3.275,.40,.70,1.224]
lo=np.r_[[1.,-20.,.6,.25,-.1,-.12]*3,700,1.,.3,4.,.35,.30,3.,-6.,2.,1.05,1.3,.65,1.2,-4.,.4,.8]
hi=np.r_[[15.,5.,3.5,1.25,.5,.12]*3,2200,3.8,3.5,22.,1.6,1.8,9.,6.,12.,2.,4.5,1.25,6.,8.,1.7,2.2]
def setup(p,frame):
 i=frames.index(frame);cam=np.r_[p[6*i:6*i+6],p[18]];wp=p[19]
 top=np.array([[0,j*wp,3.555] for j in range(len(source[frame]['top']))]);sidx=range(1,4) if frame==321 else range(7)
 sill=np.array([[0,j*wp,1.01] for j in sidx])
 x,y,w,d=p[20:24];col=np.array([[x-w/2,y-d/2,3.7],[x+w/2,y-d/2,3.7],[x+w/2,y+d/2,3.7]])
 x,y,L,zt,w,zb=p[24:30];part=np.array([[x,y,zt],[x,y+L,zt],[x-w/2,y,zb],[x,y+L,zb]])
 if frame==316:part=part[[0,1,3]]
 x,y,w,z=p[30:34];chair=np.array([[x,y-w/2,z],[x,y+w/2,z]])
 return cam,dict(top=top,sill=sill,column=col,partition=part,chair=chair)
def fun(p):
 arr=[]
 for frame in frames:
  cam,groups=setup(p,frame)
  for name,w in groups.items():
   sigma=6 if name in ['top','sill'] else 3
   arr.extend(((project(cam,w)-np.array(source[frame][name]))/sigma).ravel())
 for i,v,s in [(19,2.4,.65),(22,.8,.3),(23,.9,.35),(27,1.45,.25),(28,2.75,.6),(29,.85,.2),(32,.72,.3),(33,1.5,.3)]:arr.append((p[i]-v)/s)
 return np.array(arr)
best=None
for focal in [1050,1419,1800]:
 start=p0.copy();start[18]=focal
 fit=least_squares(fun,start,bounds=(lo,hi),loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=3000)
 score=float(np.linalg.norm(fit.fun));print('trial',focal,score,flush=True)
 if best is None or score<best[0]:best=(score,fit)
p=best[1].x
out={'status':'isolated scratch candidate; production unchanged; manually picked landmarks are not recovered original metric geometry','source_video_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b','version':'floor0_multiframe_room_bundle_research_r14','frames':frames,'parameters':p.tolist(),'variables':['three_camera_x_y_z_yaw_pitch_roll','focal_px','window_pitch','column_x_y_width_depth','table_x_y_length_divider_top_width_worktop','chair_front_x_y_width_top'],'native_render_invoked':False,'reference_rasters_in_scene':False,'score':best[0],'views':[],'limits':['Source ceiling/window frame ink is stylized and not perfectly projective; top and sill picks have six-pixel fit weights.','Hidden source landmarks are omitted, not extrapolated into observations.','Source321 contains an additional near foreground chair or partition slab not yet represented in this bundle.','Scene-depth and source actor visibility must be re-solved jointly before any production adoption.']}
for f in frames:
 cam,g=setup(p,f);pro={n:project(cam,w).tolist() for n,w in g.items()};err={n:np.linalg.norm(np.array(pro[n])-np.array(source[f][n]),axis=1).tolist() for n in g}
 out['views'].append({'frame':f,'camera':cam.tolist(),'source':source[f],'world':{n:w.tolist() for n,w in g.items()},'projected':pro,'errors_px':err})
 print(f,err,flush=True)
(OUT/'candidate_floor0_bundle_r14.json').write_text(json.dumps(out,indent=2)+'\n')
from PIL import Image,ImageDraw
for v in out['views']:
 im=Image.open(ROOT/'office_source'/f"F{v['frame']:06d}.png").convert('RGB');d=ImageDraw.Draw(im)
 for n,pts in v['source'].items():
  for i,(x,y) in enumerate(pts):
   px,py=v['projected'][n][i];d.ellipse((x-5,y-5,x+5,y+5),outline=(80,255,100),width=2);d.line((x,y,px,py),fill=(255,110,100),width=2);d.ellipse((px-3,py-3,px+3,py+3),outline=(255,110,100),width=2);d.text((x+7,y+2),n+str(i),fill=(80,255,100))
 im.save(OUT/f"SOURCE_FIT_F{v['frame']:06d}.png")
print('saved',OUT/'candidate_floor0_bundle_r14.json',flush=True)
