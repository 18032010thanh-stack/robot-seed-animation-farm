"""Offline physical corridor fit from sparse manually observed landmarks.

No image is loaded. The unknowns are common world dimensions and ordinary
perspective cameras. The output contains the actual residuals; it is not an
image homography, an independently moving wall, or a recovered source camera.
SciPy is used only by this calibration utility, never by the Blender entry.
"""
from pathlib import Path
import json
import math
import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
OBS={
    '8316':{'floor_left':[548,285],'floor_right':[643,285],'ceiling_left':[551.5,179],'ceiling_right':[645,179],
            'rail_left':[548,248.5],'rail_right':[644,249],
            'vault_bbox':[398,484,61.5,462.5],'window_far_top':[301.5,60],
            'floor_edge_left_x_at_540':375,'floor_edge_right_x_at_540':1006,
            'ceiling_edge_left_x_at_0':450,'ceiling_edge_right_x_at_0':862},
    '8341':{'floor_left':[714,303],'ceiling_left':[718.5,174.5],'rail_left':[715.5,256.5],
            'vault_bbox':[542.5,638.5,47,507],'window_far_top':[435,54],
            'window_near_x_at_270':20},
    '8356':{'floor_left':[914,319],'ceiling_left':[914,172.5],'rail_left':[913,267],
            'vault_bbox':[691,806,29.5,None],'window_far_top':[567.5,47.5],
            'window_near_x_at_270':123},
    '8371':{'floor_left':[926,319],'ceiling_left':[926,172.5],'rail_left':[925,267],
            'vault_bbox':[703,818,27.5,None],'window_far_top':[577,47.5],
            'window_near_x_at_270':132}
}


def camera_project(points,camera):
    xyz=np.asarray(points,dtype=float);c=np.array(camera['location']);yaw=camera['yaw'];pitch=camera['pitch'];f=camera['focal_design_px']
    forward=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)])
    right=np.array([math.cos(yaw),-math.sin(yaw),0]);up=np.cross(right,forward)
    q=xyz-c;depth=q@forward
    return np.stack((480+f*(q@right)/depth,270-f*(q@up)/depth),axis=-1)


def decode(v):
    width,ceiling,end,vault_y,vault_floor_clearance,radius,far,near,top,rail=v[:10]
    vault_z=radius+vault_floor_clearance
    x0,yaw0,pitch0=v[10:13]
    x1,y1,z1,yaw1,pitch1,f1=v[13:19];yaw_delta=v[19];middle=v[20]
    world={'width':width,'ceiling':ceiling,'end_y':end,'vault_y':vault_y,'vault_z':vault_z,'vault_radius':radius,
           'window_y_far':far,'window_y_near':near,'window_z_top':top,'window_z_bottom':1.02,'rail_z':rail,
           'window_reveal_depth':.26,'room_depth':2.0,'camera_height_gauge':1.6}
    cams={'8316':{'location':[x0,0,1.6],'yaw':yaw0,'pitch':pitch0,'focal_design_px':750.},
          '8356':{'location':[x1,y1,z1],'yaw':yaw1,'pitch':pitch1,'focal_design_px':f1},
          '8371':{'location':[x1,y1,z1],'yaw':yaw1+yaw_delta,'pitch':pitch1,'focal_design_px':f1}}
    a=cams['8316'];b=cams['8356'];cams['8341']={key:([x+(y-x)*middle for x,y in zip(a[key],b[key])] if key=='location' else a[key]+(b[key]-a[key])*middle) for key in a}
    for c in cams.values():c['lens_mm']=c['focal_design_px']*36/960
    return world,cams


def predicted(world,cam):
    w=world['width'];h=world['ceiling'];end=world['end_y'];z=world['rail_z']
    pts={'floor_left':(0,end,0),'floor_right':(w,end,0),'ceiling_left':(0,end,h),'ceiling_right':(w,end,h),
         'rail_left':(0,end,z),'rail_right':(w,end,z),'window_far_top':(0,world['window_y_far'],world['window_z_top'])}
    out={key:camera_project([point],cam)[0].tolist() for key,point in pts.items()}
    a=np.linspace(0,math.tau,257)[:-1];r=world['vault_radius']
    circle=np.column_stack([np.zeros_like(a),world['vault_y']+np.cos(a)*r,world['vault_z']+np.sin(a)*r])
    uv=camera_project(circle,cam);out['vault_bbox']=[float(uv[:,0].min()),float(uv[:,0].max()),float(uv[:,1].min()),float(uv[:,1].max())]
    def line_x(points,y):
        p,q=camera_project(points,cam);return float(p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1]))
    out['floor_edge_left_x_at_540']=line_x([(0,2,0),(0,end,0)],540)
    out['floor_edge_right_x_at_540']=line_x([(w,2,0),(w,end,0)],540)
    out['ceiling_edge_left_x_at_0']=line_x([(0,2,h),(0,end,h)],0)
    out['ceiling_edge_right_x_at_0']=line_x([(w,2,h),(w,end,h)],0)
    out['window_near_x_at_270']=line_x([(0,world['window_y_near'],1),(0,world['window_y_near'],2)],270)
    return out


def data_residual(v,rows=False):
    world,cams=decode(v);values=[];detail=[]
    for frame,targets in OBS.items():
        got=predicted(world,cams[frame])
        for name,target in targets.items():
            target=target if isinstance(target,list) else [target];actual=got[name] if isinstance(got[name],list) else [got[name]]
            for i,(a,b) in enumerate(zip(actual,target)):
                if b is None:continue
                # Window near-edge is occluded at some heights and its
                # manually observed x receives less fit authority.
                weight=.75 if name.startswith('window_near') else 1.
                values.append((a-b)*weight)
                detail.append({'frame':int(frame),'landmark':name,'component':i,'source_design':b,'native_design':a,'error_design_px':a-b,'fit_weight':weight})
    if rows:return detail
    return values


INITIAL=np.array([3.4,3.5,26.,5.5,.12,1.45,2.9,.6,2.35,1.20,1.10,-.14,-.04,1.25,-1.5,1.6,-.40,-.04,1000.,-.013,.53])
LOWER=np.array([2.8,2.8,14.,3.0,.015,1.0,1.5,.05,1.9,.85,.60,-.32,-.15,.50,-3.,1.40,-1.,-.18,550.,-.04,.2])
UPPER=np.array([4.4,4.5,42.,10.,.5,1.85,5.5,1.4,3.0,1.5,1.8,.05,.10,2.8,.7,1.90,-.10,.12,1500.,.005,.8])


def objective(v):
    world,cams=decode(v);data=data_residual(v)
    # Identifiability/physical priors are weak and explicit. Circular vault
    # diameter, floor clearance and stable camera height constrain the space.
    data.extend([(world['vault_radius']-1.45)*4,(world['vault_z']-world['vault_radius']-.12)*10,
                 (world['width']-3.4)*2,(world['ceiling']-3.5)*2,
                 (cams['8356']['location'][2]-1.6)*10,(cams['8356']['location'][0]-cams['8316']['location'][0])*3,
                 cams['8356']['location'][1]*2,(cams['8356']['focal_design_px']-750)/100,
                 max(0.,world['window_y_near']-world['window_y_far']+.7)*100])
    return data


def main():
    result=least_squares(objective,INITIAL,bounds=(LOWER,UPPER),loss='soft_l1',f_scale=5.,max_nfev=3000,xtol=1e-11,ftol=1e-11,gtol=1e-11)
    world,cameras=decode(result.x);rows=data_residual(result.x,True);errors=[r['error_design_px'] for r in rows]
    summary={}
    for frame in OBS:
        e=[r['error_design_px']*2 for r in rows if r['frame']==int(frame)]
        summary[frame]={'scalar_constraint_count':len(e),'rms_1080p_px':float(np.sqrt(np.mean(np.square(e)))),'maximum_absolute_1080p_px':float(max(abs(x) for x in e))}
    # The reverse setup looks from the same connected room through X=0 to
    # the opposite corridor wall. Its sparse support remains explicitly less
    # certain than the primary fit; no wall is translated per frame.
    reverse_obs={8398:{'warm_left_bottom':[540,204],'warm_right_bottom':[770,226],'panel_rail_joint':[261,201],'aperture_far_x':120,'aperture_near_x':870},
                 8416:{'warm_left_bottom':[546,203],'warm_right_bottom':[822,222],'panel_rail_joint':[235,195],'aperture_far_x':75,'aperture_near_x':940},
                 8436:{'warm_left_bottom':[547,205],'warm_right_bottom':[831,220],'panel_rail_joint':[230,187],'aperture_far_x':68}}
    reverse_world={'warm_window_y_near':-.35,'warm_window_y_far':1.52,'warm_window_z_bottom':world['rail_z']+.02,'warm_window_z_top':2.78,'panel_joint_y':3.50}
    reverse={};reverse_rows=[]
    for frame,targets in reverse_obs.items():
        def unpack(v):return {'location':list(v[:3]),'yaw':v[3],'pitch':v[4],'focal_design_px':v[5],'lens_mm':v[5]*36/960}
        def residual(v,detail=False):
            c=unpack(v);w=world['width'];rail=world['rail_z'];values=[];details=[]
            anchors={'warm_left_bottom':(w,reverse_world['warm_window_y_far'],reverse_world['warm_window_z_bottom']),
                     'warm_right_bottom':(w,reverse_world['warm_window_y_near'],reverse_world['warm_window_z_bottom']),
                     'panel_rail_joint':(w,reverse_world['panel_joint_y'],rail)}
            out={key:camera_project([point],c)[0].tolist() for key,point in anchors.items()}
            for key,y in [('aperture_far_x',world['window_y_far']),('aperture_near_x',world['window_y_near'])]:
                a,b=camera_project([(0,y,1),(0,y,2)],c);out[key]=float(a[0]+(b[0]-a[0])*(270-a[1])/(b[1]-a[1]))
            for key,target in targets.items():
                tv=target if isinstance(target,list) else [target];av=out[key] if isinstance(out[key],list) else [out[key]]
                for i,(a,b) in enumerate(zip(av,tv)):
                    values.append(a-b);details.append({'frame':frame,'landmark':key,'component':i,'source_design':b,'native_design':a,'error_design_px':a-b})
            if detail:return details
            values.extend([(v[2]-1.6)*12,(v[1]-1.8)*3,(v[0]+1.27)*4,(v[3]-1.53)*8])
            return values
        first=[-1.27,1.8,1.6,1.53,-.19,600 if frame==8398 else 720]
        r=least_squares(residual,first,bounds=([-2.0,.9,1.25,1.2,-.34,400],[-.70,2.7,2.0,1.85,-.04,1100]),loss='soft_l1',f_scale=4,max_nfev=800)
        reverse[str(frame)]=unpack(r.x);reverse_rows.extend(residual(r.x,True))
    reverse_summary={}
    for frame in reverse_obs:
        errors=[row['error_design_px']*2 for row in reverse_rows if row['frame']==frame]
        reverse_summary[str(frame)]={'scalar_constraint_count':len(errors),'rms_1080p_px':float(np.sqrt(np.mean(np.square(errors)))),'maximum_absolute_1080p_px':float(max(abs(x) for x in errors))}
    output={'method':'joint_common_world_geometry_and_perspective_cameras_no_image_warp','source_resolution':[1920,1080],
            'design_coordinate_resolution':[960,540],'manual_observations':OBS,'gauge':'first camera Z=1.6; first lens=28.125 mm; monocular scale is not recovered source truth',
            'world':world,'cameras':cameras,'fit_summary':summary,'scalar_residuals':rows,
            'reverse_world':reverse_world,'reverse_cameras':reverse,'reverse_manual_observations':reverse_obs,'reverse_fit_summary':reverse_summary,'reverse_scalar_residuals':reverse_rows,
            'optimizer':{'success':bool(result.success),'cost':float(result.cost),'evaluations':result.nfev},
            'source_images_read':0,'actual_native_render_viewed':False,'visual_pass':False,
            'limits':['Manual sparse anchors have observation uncertainty.','The vault bbox is sampled from one actual common circle, not independently fitted screen ellipses.','The first camera focal length and world height are scale gauges.','Reverse camera has sparse approximate constraints and no actor/contact fit.','Later reverse right aperture edge is clipped and was not assigned an invented target.']}
    (HERE/'camera_fit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({'world':world,'cameras':cameras,'fit_summary':summary,'reverse_cameras':reverse,'reverse_fit_summary':reverse_summary,'optimizer':output['optimizer']},indent=2))


if __name__=='__main__':main()
