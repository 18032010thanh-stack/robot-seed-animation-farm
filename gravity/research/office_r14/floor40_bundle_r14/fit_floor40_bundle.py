from pathlib import Path
import json,numpy as np
from scipy.optimize import least_squares
ROOT=Path('/workspace/scratch/0caf86e1af75');OUT=ROOT/'office_research/floor40_bundle_r14'
exec((ROOT/'office_research/refit_source340_consistent.py').read_text().split('# Same rail center')[0])
frames=[326,330,335]
source={
326:{'first_column':[[390,231],[390,912]],'second_column':[[742,420],[799,421],[807,430],[742,681]],'room':[[1148,395],[1549,395],[1073,455],[1149,703]],'sign':[[1219,465],[1480,465],[1481,627],[1218,625]],'board':[[795,706],[1285,706],[795,850],[1285,855]]},
330:{'first_column':[[350,211],[508,209],[560,248],[350,933]],'second_column':[[735,416],[795,416],[803,425],[735,686]],'room':[[1155,385],[1573,383],[1081,447],[1156,711]],'sign':[[1229,456],[1501,454],[1501,624],[1230,626]],'board':[[779,711],[1315,711],[779,871],[1315,872]]},
335:{'first_column':[],'second_column':[[694,360],[767,361],[781,371],[694,695]],'room':[[1222,299],[1778,293],[1115,385],[1229,725]],'sign':[[1325,388],[1662,383],[1674,621],[1331,625]],'board':[[225,850]]}}
p0=np.r_[[4.1,-5.064,2.05,.029,.004,0],[4.1,-4.6,2.05,.029,.004,0],[4.1,-1.3,1.95,.027,.003,0],1419,1.35,2.5,.78,.90,8.4,5.725,9.425,8.,8.,7.46,2.08,2.30,1.52,4.20,-.30,1.65,1.56,.765]
lo=np.r_[[1.,-16.,.8,-.2,-.2,-.08]*3,700.,.1,-.5,.3,.3,3.5,3.5,7.,3.,3.,4.5,1.3,1.3,1.,2.,-3.,.8,1.,.6]
hi=np.r_[[9.,4.,3.2,.25,.25,.08]*3,2200.,3.5,9.,1.5,1.8,14.,8.,13.,18.,15.,11.,2.6,4.,2.3,7.,5.,3.,1.9,1.3]
def setup(p,frame):
 i=frames.index(frame);cam=np.r_[p[i*6:i*6+6],p[18]]
 x,y,w,d,pitch=p[19:24]
 def column(cy):return np.array([[x-w/2,cy-d/2,3.7],[x+w/2,cy-d/2,3.7],[x+w/2,cy+d/2,3.7],[x-w/2,cy-d/2,0]])
 first=column(y)
 if frame==326:first=first[[0,3]]
 if frame==335:first=first[:0]
 second=column(y+pitch)
 xl,xr,yf,depth=p[24:28];room=np.array([[xl,yf,3.4],[xr,yf,3.4],[xl,yf+depth,3.4],[xl,yf,0]])
 x,z,w,h=p[28:32];sign=np.array([[x-w/2,yf-.03,z+h/2],[x+w/2,yf-.03,z+h/2],[x+w/2,yf-.03,z-h/2],[x-w/2,yf-.03,z-h/2]])
 x,y,w,zt,zb=p[32:37];board=np.array([[x-w/2,y,zt],[x+w/2,y,zt],[x-w/2,y,zb],[x+w/2,y,zb]])
 if frame==335:board=board[:1]
 return cam,dict(first_column=first,second_column=second,room=room,sign=sign,board=board)
def fun(p):
 arr=[]
 for frame in frames:
  cam,g=setup(p,frame)
  for n,w in g.items():
   if not len(w):continue
   sigma=3 if n not in ['sign'] else 4
   arr.extend(((project(cam,w)-np.array(source[frame][n]))/sigma).ravel())
 for i,v,s in [(21,.8,.3),(22,.9,.4),(23,8.4,3.),(27,8.,4.),(30,2.3,1.),(31,1.52,.5),(34,1.65,.8),(35,1.56,.3),(36,.8,.25)]:arr.append((p[i]-v)/s)
 return np.array(arr)
best=None
for focal in [1000,1419,1800]:
 p=p0.copy();p[18]=focal
 fit=least_squares(fun,p,bounds=(lo,hi),loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=3500)
 score=float(np.linalg.norm(fit.fun));print('trial',focal,score,flush=True)
 if best is None or score<best[0]:best=(score,fit)
p=best[1].x
out={'version':'floor40_multiframe_room_bundle_research_r14','status':'isolated research candidate, no production change or visual pass','source_video_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b','frames':frames,'parameters':p.tolist(),'variables':['three_camera_x_y_z_yaw_pitch_roll','focal_px','column_x_y_width_depth_pitch','room_left_right_fronty_depth','sign_x_z_width_height','foreground_board_x_y_width_top_bottom'],'score':best[0],'native_render_invoked':False,'reference_rasters_in_scene':False,'views':[],'limits':['Source-visible right return wall toward camera is missing from existing native scene; add real wall at room right x before any candidate render.','Source first column top326 is partly occluded by actor: only left visible corner and base are included.','Source335 foreground board right and lower corners are outside frame and are omitted.','Window layout, far glass wall, plant and actual actor collision still require shared validation.']}
for f in frames:
 cam,g=setup(p,f);pro={n:project(cam,w).tolist() for n,w in g.items() if len(w)};err={n:np.linalg.norm(np.array(pro[n])-np.array(source[f][n]),axis=1).tolist() for n in pro}
 out['views'].append({'frame':f,'camera':cam.tolist(),'source':source[f],'world':{n:w.tolist() for n,w in g.items()},'projected':pro,'errors_px':err});print(f,err,flush=True)
(OUT/'candidate_floor40_bundle_r14.json').write_text(json.dumps(out,indent=2)+'\n')
from PIL import Image,ImageDraw
for v in out['views']:
 im=Image.open(ROOT/'office_source'/f"F{v['frame']:06d}.png").convert('RGB');d=ImageDraw.Draw(im)
 for n,pts in v['source'].items():
  for i,(x,y) in enumerate(pts):
   px,py=v['projected'][n][i];d.ellipse((x-5,y-5,x+5,y+5),outline=(80,255,100),width=2);d.line((x,y,px,py),fill=(255,110,100),width=2);d.ellipse((px-3,py-3,px+3,py+3),outline=(255,110,100),width=2);d.text((x+7,y+2),n+str(i),fill=(80,255,100))
 im.save(OUT/f"SOURCE_FIT_F{v['frame']:06d}.png")
print('saved',OUT/'candidate_floor40_bundle_r14.json',flush=True)
