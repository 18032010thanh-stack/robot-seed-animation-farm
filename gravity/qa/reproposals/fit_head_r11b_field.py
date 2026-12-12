"""Fit a few analytical light-field parameters to sparse QA color probes.

Reads reference/render images only for measurements. Produces numeric JSON,
never a texture, pixel mesh, backplate or final image.
"""
import importlib.util
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('head_candidate',ROOT/'qa/reproposals/head_r11a.py')
head=importlib.util.module_from_spec(spec);spec.loader.exec_module(head)


def lin(v):
    v=np.asarray(v,dtype=float)
    return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)


def srgb(v):
    v=np.maximum(v,0)
    return np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055)*255


def ramp(t,stops):
    ts=np.array([p[0] for p in stops]);cols=np.array([list(bytes.fromhex(p[1])) for p in stops],dtype=float)/255
    cols[:,:3]=lin(cols[:,:3])
    return np.array([np.interp(t,ts,cols[:,j]) for j in range(cols.shape[1])]).T


TOP=[(0,'d3c4b4'),(.10,'c8b5b0'),(.20,'d0c3bf'),(.24,'b8adb4'),(.29,'a49da7'),(.34,'8c8796'),(.37,'787583'),(.44,'575d73'),(.56,'4a4e67'),(.72,'41455e'),(1,'41455e')]
SIDE=[(0,'c9bbc4c0'),(.25,'d0c3bfcd'),(.40,'c0b3b5c4'),(.55,'b9acb29a'),(.70,'b9acb24a'),(.85,'b7aab224'),(.95,'b7aab20d'),(1,'b7aab200')]
BAND=[-58,3,(-49,20,-28,35.5,-1.5,43.5),(25,46.4,46,29,58,8),(65,65),(-65,65),'Z']
POLYGON=head._flatten(BAND)[0]


def inside(x,y):
    crossings=0
    for (ax,ay),(bx,by) in zip(POLYGON,POLYGON[1:]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:crossings+=1
    return crossings%2==1


def predict(points,parameters):
    cx,cy,rx,ry,angle,opacity=parameters
    x,y=points.T
    t=((x-18)*(-34)+(y+60)*113)/(34**2+113**2)
    colors=ramp(t,TOP)
    band=np.array([inside(a,b) for a,b in points])
    bt=((x+35)*60+(y-40)*10)/(60**2+10**2)
    colors[band]=ramp(bt,[(0,'353752'),(.5,'373954'),(1,'373954')])[band]
    a=np.deg2rad(angle);dx=x-cx;dy=y-cy
    xx=(np.cos(a)*dx+np.sin(a)*dy)/rx
    yy=(-np.sin(a)*dx+np.cos(a)*dy)/ry
    side=ramp(np.sqrt(xx**2+yy**2),SIDE)
    alpha=np.clip(side[:,3:4]*opacity,0,1)
    return srgb(colors*(1-alpha)+side[:,:3]*alpha)


def feature(x,y):
    return ((-36<x<-16 and -42<y<-25) or (-50<x<-35 and -38<y<-15)
            or (-12<x<49 and -28<y<8) or (7<x<36 and 7<y<30)
            or (-22<x<8 and 7<y<21) or (33<x<54 and 1<y<25))


def main():
    poses=[(8058,526.5,181.5,57),(8098,539.5,217.5,57.5),(8117,543.5,221.75,58.12)]
    points=np.array([(x,y) for x in range(-40,41,10) for y in [-40,-30,-20,-10,0,10,20,30,35,40,45]
                     if x*x+y*y<49**2 and not feature(x,y)],dtype=float)
    colors=[];measurements=[]
    for frame,cx,cy,r in poses:
        pixels=np.asarray(Image.open(ROOT/f'private_reference/qa/r08_motion/SOURCE_F{frame:06d}.png').convert('RGB'))
        values=[]
        for x,y in points:
            px=round(2*(cx+x*r/56.5));py=round(2*(cy+y*r/56.5))
            values.append(np.median(pixels[py-1:py+2,px-1:px+2].reshape(-1,3),axis=0))
        colors.append(values);measurements.append({'frame':frame,'canonical_points':points.tolist(),'median_rgb':np.asarray(values).tolist()})
    target=np.median(np.asarray(colors),axis=0)
    start=np.array([58,-6,45,80,0,1.0])
    scales=np.array([10,15,10,25,20,.5])
    def residual(p):return np.r_[(predict(points,p)-target).ravel(),(p-start)/scales*2]
    fit=least_squares(residual,start,bounds=([45,-20,40,65,-30,.65],[70,20,66,120,30,1.35]),loss='soft_l1',f_scale=5,max_nfev=500)
    rec={'status':'SPARSE_ANALYTICAL_FIT_NOT_ACTUAL_RENDER_OR_PASS','parameters_order':['cx','cy','rx','ry','rotation_degrees','opacity'],
         'baseline_parameters':start.tolist(),'fitted_parameters':fit.x.tolist(),'point_count_per_frame':len(points),
         'source_measurements':measurements,'new_crescent_path':BAND,
         'baseline_analytic_mae_rgb':np.abs(predict(points,start)-target).mean(axis=0).tolist(),
         'fitted_analytic_mae_rgb':np.abs(predict(points,fit.x)-target).mean(axis=0).tolist(),
         'limits':'Six geometry/opacity parameters of one analytical native light, with unchanged original stops. Feature/edge points excluded by coarse authored regions. Source landmarks/median probes are approximate; real Blender render and visual review required. No image enters the renderer.'}
    (ROOT/'qa/reproposals/head_r11b_field_fit.json').write_text(json.dumps(rec,indent=2)+'\n')
    print(json.dumps({k:rec[k] for k in ['point_count_per_frame','fitted_parameters','baseline_analytic_mae_rgb','fitted_analytic_mae_rgb']}))


if __name__=='__main__':main()
