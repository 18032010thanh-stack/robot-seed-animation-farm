"""Private source-edge measurements and vector overlays; no runtime images."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq

HERE=Path(__file__).resolve().parent


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def bez(p,t):
    return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,required=True)
    ap.add_argument('--native-receipt',type=Path)
    args=ap.parse_args();ws=args.workspace
    retained=HERE.parent/'rise_art_r10d/native_geometry_receipt.json'
    native=json.loads(retained.read_text())
    params=json.loads((HERE/'design_parameters.json').read_text())
    inputs={r['frame']:r for r in json.loads((ws/'private_qa/r10d_pairs/INPUTS.json').read_text())['rows']}
    seeds={8058:[(934,614),(940,609),(950,600),(960,592),(970,585),(980,579),(990,573),(1000,568)],
           8070:[(934,628),(940,623),(950,614),(960,607),(970,600),(980,594),(990,589),(1000,584)],
           8066:[(934,626),(940,622),(950,613),(960,605),(970,599),(980,592),(990,587),(1000,582)]}
    final_native=json.loads(args.native_receipt.read_text()) if args.native_receipt else None
    if final_native:
        assert final_native['candidate_sha256']==sha(HERE/'character_native.py')
        assert final_native['frame_count']==60 and final_native['runtime_unchanged']
    rows=[];private=ws/'private_qa/r10e_art';private.mkdir(exist_ok=True)
    for f,strip in seeds.items():
        path=Path(inputs[f]['source_path']);assert sha(path)==inputs[f]['source_sha256']
        im=Image.open(path).convert('RGB');lum=np.asarray(im,dtype=float)@np.array([.2126,.7152,.0722])
        points=[]
        for x,seed in strip:
            yy=np.arange(seed-6,seed+7)
            values=gaussian_filter1d(np.array([lum[y,x-1:x+2].mean() for y in yy]),.7)
            grad=np.gradient(values);i=int(np.argmin(grad[2:-2]))+2
            assert grad[i]<-3
            points.append({'x':x,'strip_seed_y':seed,'edge_y':float(yy[i]),
                           'center_y_estimate':float(yy[i])+2.5,'gradient':float(grad[i])})
        g=native['guides'][str(f)];own=native['ownership'][str(f)]
        p0=np.array(g['hem_upper']);p3=np.array(g['hem_turn'])
        q1,q2=np.array(g['hem_tail'][:2]),np.array(g['hem_tail'][2:4])
        p2=(q2-.72*p3)/.28;p1=(q1-2*.72*.28*p2-.72**2*p3)/.28**2
        baseline=np.array([p0,p1,p2,p3])
        neck=own['neck_ink'];neckcurve=np.vstack([neck[-2][-2:],np.array(neck[-1]).reshape(3,2)])
        anchor=bez(neckcurve,params['hem_section_fraction']);span=anchor-p3
        normal=np.array([-span[1],span[0]])/np.linalg.norm(span)
        d1,d2=params['hem_control_normal_depth_design_px']
        candidate=np.array([anchor,anchor+(p3-anchor)/3-normal*d1,
                            anchor+2*(p3-anchor)/3-normal*d2,p3])
        def predicted(curve,x):
            t=brentq(lambda t:bez(curve,t)[0]*2-x,0,1)
            return float(bez(curve,t)[1]*2)
        for p in points:
            for name,c in [('R10D',baseline),('R10E_design',candidate)]:
                p[name+'_y']=predicted(c,p['x'])
                p[name+'_error_px']=p[name+'_y']-p['center_y_estimate']
        row={'frame':f,'role':'parameter_fit' if f in (8058,8070) else 'check_only_not_blind',
             'source_png_sha256':sha(path),'points':points,
             'R10D_curve_design':baseline.tolist(),'R10E_curve_design':candidate.tolist(),
             'R10D_RMS_px':float(np.sqrt(np.mean([p['R10D_error_px']**2 for p in points]))),
             'R10E_design_RMS_px':float(np.sqrt(np.mean([p['R10E_design_error_px']**2 for p in points])))}
        if final_native:
            front=final_native['garment_guides'][str(f)]['front_surface']
            built_curve=np.vstack([front[4][-2:],np.array(front[5]).reshape(3,2)])
            for p in points:
                p['R10E_native_curve_y']=predicted(built_curve,p['x'])
                p['R10E_native_curve_error_px']=p['R10E_native_curve_y']-p['center_y_estimate']
            row['R10E_native_curve_design']=built_curve.tolist()
            row['R10E_native_curve_RMS_px']=float(np.sqrt(np.mean([p['R10E_native_curve_error_px']**2 for p in points])))
            row['native_vs_design_max_fullres_px']=max(abs(p['R10E_native_curve_y']-p['R10E_design_y']) for p in points)
            assert row['native_vs_design_max_fullres_px']<.01
        rows.append(row)
        crop=(900,535,1070,670);scale=3
        view=im.crop(crop).resize(((crop[2]-crop[0])*scale,(crop[3]-crop[1])*scale),Image.Resampling.NEAREST)
        draw=ImageDraw.Draw(view)
        for c,color in [(baseline,(240,70,80)),(candidate,(50,240,230))]:
            xy=[((p[0]*2-crop[0])*scale,(p[1]*2-crop[1])*scale) for p in [bez(c,t) for t in np.linspace(0,1,121)]]
            draw.line(xy,fill=color,width=2)
        for p in points:
            x=(p['x']-crop[0])*scale;y=(p['center_y_estimate']-crop[1])*scale
            draw.ellipse((x-2,y-2,x+2,y+2),fill=(255,230,80))
        panel=Image.new('RGB',(view.width,view.height+38),(16,20,30));panel.paste(view,(0,38))
        ImageDraw.Draw(panel).text((8,5),f'PRIVATE SOURCE + VECTOR CONSTRAINTS F{f}\nRED R10D | CYAN R10E DESIGN | YELLOW edge estimate',fill='white')
        panel.save(private/f'HEM_VECTOR_CONSTRAINT_F{f:06d}.png')
    # Source profiles show a grey interior plus a dark lower lip. They do
    # not support replacing the entire returned plane by solid black.
    profiles=[]
    for f,ys in [(8058,[598,603,607,610,613,616,619,622,625,628]),
                 (8070,[612,617,621,624,627,630,633,636,639,642])]:
        im=Image.open(inputs[f]['source_path']).convert('RGB')
        profiles.append({'frame':f,'x':950,'samples':[{'y':y,'RGB':im.getpixel((950,y))} for y in ys]})
    report={'schema':'gravity.rise.r10e.source-design-constraints.v1',
      'status':'PRIVATE_SOURCE_MEASUREMENT_AND_GEOMETRIC_PREDICTION_NOT_RENDERED',
      'canonical_video_sha256':'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b',
      'retained_guide_receipt_sha256':sha(retained),'parameters_sha256':sha(HERE/'design_parameters.json'),
      'measurement_script_sha256':sha(Path(__file__)),'parameters_optimized_in_this_run':False,
      'final_native_receipt_sha256':sha(args.native_receipt) if args.native_receipt else None,
      'final_candidate_sha256':final_native['candidate_sha256'] if final_native else None,
      'selected_unrounded_common_depths':[-.41759542,16.49854721],
      'source_strip_uncertainty_fullres_px':3.,'rows':rows,'return_plane_profiles':profiles,
      'private_overlay_directory':str(private),
      'limits':['The two control depths were selected on8058/8070;8066 does not affect the parameters but was previously viewed.',
        'Measurements follow manually bounded visible upper-edge strips; the2.5px edge-to-centre offset is an authored stroke-centre estimate.',
        '8117 chalk/pose overlap obscures relevant edge sections. No hidden contour is invented or counted as a measured holdout.',
        'Remaining8066 error is retained rather than adding a local timing or contour key; this candidate preserves body motion.',
        'Private source/vector overlays are analytical images, never Blender render results or runtime textures.'],
      'runtime_image_inputs':0,'render_calls':0,'G1':False,'G2':False,'G3':False}
    out=HERE/'source_design_constraints.json';out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'receipt':str(out),'sha256':sha(out),'rows':[{'frame':r['frame'],'old':r['R10D_RMS_px'],'new':r['R10E_design_RMS_px']} for r in rows]},indent=2))


if __name__=='__main__':main()
