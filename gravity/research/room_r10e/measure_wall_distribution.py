"""Private exact-frame QA of existing native/source paint distribution.

This script does not build/render art or create shader inputs. It measures
unchanged surface-space regions at all three retained source keys.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,map_coordinates

HERE=Path(__file__).resolve().parent
FRAMES={8058:(480.,273.,960.),8087:(480.,271.5,960.),8117:(476.5,265.,941.)}
PANELS={
 'left_upper':(243.,44.,343.,137.),
 'right_upper':(626.,103.,708.,170.),
 'right_lower':(789.,219.,859.,280.),
 'right_far_lower':(881.,219.,949.,279.),
}
SEAMS={
 'left_top':((310.,5.07),(504.,74.22)),
 'left_mid':((234.,143.71),(342.,161.89)),
 'right_mid':((608.,179.75),(705.,165.72)),
 'right_far_mid':((742.,160.37),(858.,143.59)),
 'left_vertical':((355.,34.),(355.,102.)),
 'inner_left_vertical':((454.,68.),(454.,111.)),
 'inner_right_vertical':((598.,76.),(598.,169.)),
 'far_right_vertical':((867.,218.),(867.,282.)),
}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def sample(array,frame,x,y):
    cx,cy,width=FRAMES[frame];scale=960./width
    xx=(np.asarray(x)-cx)*2*scale+960.-.5
    yy=(np.asarray(y)-cy)*2*scale+540.-.5
    return map_coordinates(array,[yy,xx],order=1,mode='nearest')


def read(path):
    rgb=np.asarray(Image.open(path).convert('RGB'),dtype=float)
    return rgb,np.dot(rgb,[.2126,.7152,.0722])


def panel(array,frame,rect):
    x0,y0,x1,y1=rect
    yy,xx=np.meshgrid(np.arange(y0,y1,.5),np.arange(x0,x1,.5),indexing='ij')
    return sample(array,frame,xx,yy)


def panel_stats(array):
    medium=gaussian_filter(array,1.5)-gaussian_filter(array,12.)
    fine=array-gaussian_filter(array,1.5)
    return {'median_luma':float(np.median(array)),
      'medium_rms':float(np.sqrt(np.mean(medium**2))),
      'medium_positive_p95':float(np.percentile(medium,95)),
      'medium_negative_p05':float(np.percentile(medium,5)),
      'positive_medium_area_over3':float(np.mean(medium>3)),
      'negative_medium_area_below_minus3':float(np.mean(medium<-3)),
      'fine_rms':float(np.sqrt(np.mean(fine**2)))}


def seam_stats(array,frame,points):
    a,b=map(np.asarray,points);length=np.linalg.norm(b-a);tangent=(b-a)/length
    normal=np.array([-tangent[1],tangent[0]])
    along=np.arange(0,length,.5);centers=a+along[:,None]*tangent
    cross=np.arange(-7.,7.01,.5)
    xy=centers[:,None,:]+cross[None,:,None]*normal
    values=sample(array,frame,xy[:,:,0],xy[:,:,1])
    margins=[]
    for side in (-1,1):
        offsets=side*np.arange(10.,14.01,1.)
        xy=centers[:,None,:]+offsets[None,:,None]*normal
        margins.append(np.median(sample(array,frame,xy[:,:,0],xy[:,:,1]),axis=1))
    bg=margins[0][:,None]+(margins[1]-margins[0])[:,None]*(cross[None,:]+12.)/24.
    positive=np.maximum(values-bg,0)
    profile=np.percentile(positive,90,axis=1)
    bins=[float(np.mean(profile[(along>=s)&(along<s+12)])) for s in np.arange(0,length,12.)]
    return {'length_design':float(length),'pale_profile_p90':float(np.percentile(profile,90)),
      'pale_profile_mean':float(np.mean(profile)),
      'fraction_along_over3':float(np.mean(profile>3)),
      'fraction_along_over5':float(np.mean(profile>5)),
      'bin12_mean_coefficient_of_variation':float(np.std(bins)/max(np.mean(bins),1e-8)),
      'minimum_bin12_mean':float(min(bins)),'maximum_bin12_mean':float(max(bins)),
      'positive_integral_per_length':float(np.mean(positive))}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,required=True)
    args=ap.parse_args();w=args.workspace
    out=w/'private_qa/room_r10e';out.mkdir(parents=True,exist_ok=True)
    rows=[];hashes=[]
    for frame in FRAMES:
        paths={'reference':w/f'private_qa/r10_pairs/REFERENCE_F{frame:06}.png',
               'native':w/f'artifacts/r10m/R10M_FRAME_{frame:06}.png'}
        images={};lumas={}
        for kind,path in paths.items():
            images[kind],lumas[kind]=read(path)
            hashes.append({'frame':frame,'kind':kind,'sha256':sha(path)})
        for label,rect in PANELS.items():
            measured={kind:panel_stats(panel(luma,frame,rect)) for kind,luma in lumas.items()}
            rows.append({'frame':frame,'kind':'panel','region':label,'design_rectangle':rect,'measured':measured})
        for label,points in SEAMS.items():
            measured={kind:seam_stats(luma,frame,points) for kind,luma in lumas.items()}
            rows.append({'frame':frame,'kind':'seam','region':label,'design_endpoints':points,'measured':measured})
            a,b=map(np.asarray,points);length=np.linalg.norm(b-a);t=(b-a)/length
            n=np.array([-t[1],t[0]])
            xx,yy=np.meshgrid(np.arange(0,length,.5),np.arange(-14.,14.,.5))
            xy=a+xx[:,:,None]*t+yy[:,:,None]*n
            board=Image.new('RGB',(int(xx.shape[1]),int(2*xx.shape[0])+56),(16,18,27))
            draw=ImageDraw.Draw(board)
            for index,kind in enumerate(('reference','native')):
                patch=np.stack([sample(images[kind][:,:,k],frame,xy[:,:,0],xy[:,:,1]) for k in range(3)],axis=-1)
                im=Image.fromarray(np.uint8(np.clip(patch,0,255)));y=index*(im.height+28)
                draw.text((2,y+3),f'PRIVATE {kind.upper()} F{frame}',fill='white');board.paste(im,(0,y+28))
            board.save(out/f'SEAM_{label}_F{frame:06}.png')
        for label,rect in PANELS.items():
            tiles=[]
            for kind in ('reference','native'):
                channels=[panel(images[kind][:,:,i],frame,rect) for i in range(3)]
                tiles.append(Image.fromarray(np.uint8(np.clip(np.stack(channels,axis=-1),0,255))))
            height=max(im.height for im in tiles)+28
            board=Image.new('RGB',(sum(im.width for im in tiles)+12,height),(16,18,27))
            draw=ImageDraw.Draw(board);x=0
            for kind,im in zip(('PRIVATE SOURCE','GITHUB NATIVE'),tiles):
                draw.text((x+2,4),f'{kind} F{frame}',fill='white');board.paste(im,(x,28));x+=im.width+12
            board.save(out/f'WALL_{label}_F{frame:06}.png')
    result={'schema':'gravity.room.r10e-wall-distribution-diagnostic.v1',
      'status':'FIXED_SURFACE_REGIONS_THREE_KEY_DIAGNOSTIC_NOT_VISUAL_PASS',
      'native_run':49092440361,'input_hashes':hashes,
      'coordinates':'Retained design-camera transform, no alignment optimized against source; same surface regions all3 keys.',
      'method':{'panel_medium_band':'Gaussian sigma1.5 minus12 full-resolution pixels after design-grid resampling.',
        'seam_profile':'p90 positive luma residual across +-7design px; background interpolated from separate10..14design px sidebands.',
        'clustering':'Coefficient of variation of12design-pixel longitudinal bin means.',
        'thresholds_luma_levels':[3,5]},
      'rows':rows,
      'limits':['These regions can include rust, neighboring pigment or calibration residual; statistics do not identify ground-truth flakes.',
        'Source compression and shader grain affect high-frequency values; medium-band and across-frame agreement are emphasized.',
        'No source-derived array, mask or fitted centroid is a runtime input.','Statistical similarity is not a visual pass.'],
      'local_render_calls':0,'runtime_modified':False}
    (HERE/'distribution_diagnostic.json').write_text(json.dumps(result,indent=2)+'\n')
    for label in PANELS:
        values=[r for r in rows if r['kind']=='panel' and r['region']==label]
        print(label,json.dumps({kind:{k:round(float(np.mean([r['measured'][kind][k] for r in values])),4)
               for k in ('median_luma','medium_rms','medium_positive_p95','medium_negative_p05','positive_medium_area_over3','negative_medium_area_below_minus3')}
               for kind in ('reference','native')}))
    for label in SEAMS:
        values=[r for r in rows if r['kind']=='seam' and r['region']==label]
        print(label,json.dumps({kind:{k:round(float(np.mean([r['measured'][kind][k] for r in values])),4)
              for k in ('pale_profile_mean','fraction_along_over5','bin12_mean_coefficient_of_variation')}
              for kind in ('reference','native')}))


if __name__=='__main__':main()
