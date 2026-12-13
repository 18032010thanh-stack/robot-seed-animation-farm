"""Compose an isolated native candidate from frozen R14; never edits runtime.

Candidate is eligible for structural evaluation only until root promotes its
reviewed source and a new GitHub canary compares the actual frames.
"""
from pathlib import Path
import json, hashlib, math
import numpy as np
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'runtime_candidate';OUT.mkdir(exist_ok=True)
BASE=ROOT/'illustrated_office.py';DATA=ROOT/'data/office_309_354.json'
assert hashlib.sha256(BASE.read_bytes()).hexdigest()=='672ea1d0cffeb388f0b56eaf0b74069fae233668b930822fe4db1944fc1d83e5'
c=json.loads(DATA.read_text());original=json.loads(DATA.read_text())
fit=json.loads((HERE/'geometry/corridor_joint_correspondence_candidate.json').read_text());p=fit['parameters']
old={k['frame']:k for k in original['camera_keys']};new={}
for i,frame in enumerate((326,330,335)):
    q=p[i*6:i*6+6];new[frame]={'position':[q[0],q[1],q[2]-4.5],'yaw':q[3],'pitch':q[4],'roll':q[5],'lens_mm':p[18]*36/1920}
def difference(f,key):
    a,b=new[f][key],old[f][key]
    return [x-y for x,y in zip(a,b)] if key=='position' else a-b
for key in c['camera_keys']:
    f=key['frame']
    if not 323<=f<=338:continue
    if f<326:a=b=326;w=(f-322)/4;u=0.
    elif f<=330:a,b=326,330;w=1.;u=(f-a)/(b-a)
    elif f<=335:
        a,b=330,335;w=1.;u=(old[f]['position'][1]-old[a]['position'][1])/(old[b]['position'][1]-old[a]['position'][1])
    else:a=b=335;w=(339-f)/4;u=0.
    for name in ('position','yaw','pitch','roll','lens_mm'):
        da,db=difference(a,name),difference(b,name)
        if name=='position':key[name]=[x+w*(v+(q-v)*u) for x,v,q in zip(key[name],da,db)]
        else:key[name]+=w*(da+(db-da)*u)

l=c['r14_layout']['corridor']
for key,value in zip(('column_x','column_y','column_width','column_depth','column_pitch','room_left_x','room_right_x','room_front_y','room_depth','sign_x','sign_z','sign_width','sign_height','foreground_x','foreground_back_y','foreground_width','foreground_top','foreground_worktop'),p[19:37]):l[key]=value
for key,value in zip(('central_bank_x','central_near_y','central_length','central_width','central_worktop','central_back_top','central_divider_top'),p[37:44]):l[key]=value
l.update(central_row_pitch=6.5,foreground_divider_top=1.20,chair_scale_y=p[47]/.7,chair_scale_z=p[46]/1.53,near_chair_x=p[44]+.255,near_chair_y=p[45])
c['r15_geometry']={'previous_floor0_bank_end':{'end_y':-1.83888598+.04770139/2,'observed_near_face_y':-1.83888598,'back_top':1.57486239,'thickness':.04770139,'observed_source321_top_corners':[[509,364],[655,392]],'fit_max_px':1.3821,'source320_clipped_left':True},'corridor_joint_geometry':{'source_frames':[326,330,335],'fit_source':'research/office_r15/geometry/corridor_joint_correspondence_candidate.json','status':'candidate_not_actual_validated'}}
c['version']='office_native_r15_candidate_1'
c['review_status']='ISOLATED_CANDIDATE_NOT_PROMOTED_NOT_RENDERED'

def project(cam,points):
    y,p,r=[cam[k] for k in ('yaw','pitch','roll')];R=np.array([math.cos(y),math.sin(y),0.]);F=np.array([-math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]);U=np.cross(R,F);R,U=R*math.cos(r)+U*math.sin(r),U*math.cos(r)-R*math.sin(r)
    d=np.asarray(points)-cam['position'];z=d@F;fp=1920*cam['lens_mm']/36;return np.c_[960+d@R*fp/z,540-d@U*fp/z]
# Refit the same native rectangular fixtures because the shared camera moved.
cam=next(k for k in c['camera_keys'] if k['frame']==330);z=-.8-.0365
full=np.array([[837,330],[758,331],[729,302],[820,301]]);near=np.array([[700,102],[527,104]])
def rectangle(q,y):
    x,cy,w,h,angle,pitch=q;cc,ss=math.cos(angle),math.sin(angle)
    return [[x+cc*xx-ss*yy,y+ss*xx+cc*yy,z] for xx,yy in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]
def fixture_error(q,target):
    far=project(cam,rectangle(q,q[1]));prev=project(cam,rectangle(q,q[1]-q[5]));chosen=prev[np.argsort(prev[:,1])[-2:]];n=near if np.linalg.norm(chosen-near)<np.linalg.norm(chosen-near[::-1]) else near[::-1]
    return np.r_[(far-target).ravel(),(chosen-n).ravel()]
best=None
for rev in (False,True):
    for shift in range(4):
        target=np.roll(full[::-1] if rev else full,shift,axis=0)
        f=least_squares(lambda q:fixture_error(q,target),[3.,5.,.7,1.5,0.,5.5],bounds=([.1,-1.,.2,.35,-.4,2.],[8.,18.,2.5,4.,.4,14.]),loss='soft_l1',f_scale=2.,x_scale='jac',max_nfev=700)
        score=float(np.linalg.norm(f.fun))
        if best is None or score<best[0]:best=(score,f.x)
score,q=best
f=least_squares(lambda x:project(cam,[[float(x[0]),q[1],z]])[0]-np.array([1400.5,311.1]),[9.],bounds=([q[0]+2.],[16.]))
xs=[float(q[0]),float(f.x[0]),float(2*f.x[0]-q[0])]
c['r14_fixtures']['1'].update(x_rows=xs,first_y=float(q[1]-q[5]),row_pitch=float(q[5]),size=[float(q[2]),float(q[3])],angle=float(q[4]),fit_l2_px=score,full_projected=project(cam,rectangle(q,q[1])).tolist(),near_projected=project(cam,rectangle(q,q[1]-q[5])).tolist())
for event in c['fx_events']:
    event['light_start']={0:316,1:329,2:350}[event['floor']]
    event['light_authored_frame']={0:316,1:330,2:350}[event['floor']]
c['r15_lighting']={'method':'Separate baseline, angular event boundaries, receiver palette contrast, local surface pools and fixture pigment appearance; no global exposure or reference textures.','peak_risk_frame':332,'source_palette_samples':'research/office_r15/source_receiver_palette_samples.json','known_limits':['Source fracture topology and cloud/city art still need further native refinement.','Sparse source controls do not identify a sole physical emitter.']}
(OUT/'office_contract.json').write_text(json.dumps(c,indent=2)+'\n')

s=BASE.read_text()
def rep(a,b):
    global s
    assert a in s,a[:100]
    s=s.replace(a,b,1)
rep('ROOT = Path(__file__).resolve().parent','ROOT = Path(__file__).resolve().parents[3]')
rep('CONTRACT_PATH = ROOT / "data" / "office_309_354.json"','CONTRACT_PATH = Path(__file__).resolve().parent / "office_contract.json"')
rep('VERSION = "office_native_r14_1"','VERSION = "office_native_r15_candidate_1"')
rep('divider_top=1.435,back_top=None,warmth=False):','divider_top=1.435,back_top=None,warmth=False,back_material=7,back_thickness=.055):')
rep('(width,.055,back-divider_low),7,edge=0)','(width,back_thickness,back-divider_low),back_material,edge=0)')
rep('(.15,front-near_y,height),10,edge=0,width=.009)','(.15,front-near_y,height),34,edge=0,width=.009)')
rep('(sw,.05,sh),11,edge=0,width=.012)','(sw,.05,sh),35,edge=0,width=.012)')
rep('face_mats=[1,1,21,1,22,1])','face_mats=[1,33,21,1,22,1])')
rep("centers=(4.80,12.0,18.0) if corridor", "centers=(corridor_layout['central_bank_x'],12.0,18.0) if corridor")
rep("first_y=.60+corridor_layout.get('gauge_y_offset',0) if corridor", "first_y=corridor_layout['central_near_y'] if corridor")
rep("corridor_layout.get('row_pitch',8.4) if corridor", "corridor_layout['central_row_pitch'] if corridor")
old="""            _table_bank(b,x,yy,z,length=layout.get('table_length',4.37554) if calibrated else 6.5,
                        width=layout.get('table_width',2.51855) if calibrated else 2.75,top=layout.get('table_top',.84759) if calibrated else .76,
                        divider_top=layout.get('divider_top',1.41501) if calibrated else 1.435,warmth=(bank%2==0))"""
new="""            _table_bank(b,x,yy,z,length=layout.get('table_length',4.37554) if calibrated else corridor_layout['central_length'],
                        width=layout.get('table_width',2.51855) if calibrated else corridor_layout['central_width'],top=layout.get('table_top',.84759) if calibrated else corridor_layout['central_worktop'],
                        divider_top=layout.get('divider_top',1.41501) if calibrated else corridor_layout['central_divider_top'],
                        back_top=None if calibrated else corridor_layout['central_back_top'],warmth=(bank%2==0))"""
rep(old,new)
rep("if calibrated else (1.0,3.65,5.75)","if calibrated else (1.15,3.30)")
rep("chair.scale.z=layout.get('chair_scale_z',.95) if calibrated else 1.","chair.scale.z=layout.get('chair_scale_z',.95) if calibrated else corridor_layout['chair_scale_z']\n                    if corridor:chair.scale.y=corridor_layout['chair_scale_y']")
rep("if calibrated else (2.0,5.2)","if calibrated else (corridor_layout['central_length']-.50,)")
rep("if calibrated else .802)","if calibrated else corridor_layout['central_worktop']+.042)")
rep("top=front.get('foreground_worktop',.76),divider_top=front.get('foreground_top',1.56),back_top=front.get('foreground_top',1.56),warmth=True)","top=front.get('foreground_worktop',.76),divider_top=front['foreground_divider_top'],back_top=front.get('foreground_top',1.56),warmth=True,back_material=36)")
old="""                objects.append(_instance(collection,state['chair_mesh'],
                    f'OFFICE Floor1 foreground chair {step}-{side}',
                    (fx+side*2.12,step+front.get('gauge_y_offset',0),z),0 if side<0 else math.pi))"""
new="""                chair=_instance(collection,state['chair_mesh'],
                    f'OFFICE Floor1 foreground chair {step}-{side}',
                    (front['near_chair_x'] if side<0 else 2*fx-front['near_chair_x'],front['near_chair_y']+(step+1.25),z),0 if side<0 else math.pi)
                chair.scale.y=front['chair_scale_y'];chair.scale.z=front['chair_scale_z'];objects.append(chair)"""
rep(old,new)
rep("_floor40_room(b,z,front,state['contract']);_plant(b,z,front.get('gauge_y_offset',0))","_floor40_room(b,z,front,state['contract']);_source_corridor_plant(b,z,state['contract'])")
rep("    objects.append(b.object(collection,f'OFFICE Floor{level} architecture and desks'))","""    if level==0:
        previous=state['contract']['r15_geometry']['previous_floor0_bank_end']
        _table_bank(b,layout['table_x'],previous['end_y']-layout['table_length'],z,length=layout['table_length'],width=layout['table_width'],top=layout['table_top'],divider_top=layout['divider_top'],back_top=previous['back_top'],warmth=True,back_thickness=previous['thickness'])
    objects.append(b.object(collection,f'OFFICE Floor{level} architecture and desks'))""")
rep("    b.box((0,0,0), (*size,.035), 9 if lit else 25, edge=0, width=.007)","""    face_index=9 if lit else 25
    if lit and name.startswith('OFFICE Floor0 ') and name.rsplit('-',1)[-1] in ('0','1'):
        appearance=mats[9].copy();appearance.name=name+' source appearance';appearance['gravity_fixture_pigment_track']='floor0_near';b.materials.append(appearance);face_index=len(b.materials)-1
    b.box((0,0,0), (*size,.035), face_index, edge=0, width=.007)""")
rep('depth=5.60','depth=3.20')
rep("depth/(1920*values['lens_mm']/36)*2.8","depth/(1920*values['lens_mm']/36)*(5.2 if i%2 else 3.6)")
rep("paths=[[_native_point(values,*p,z=floor_z+ceiling-.012) for p in path]","light_values=_camera_values(state['contract'],event.get('light_authored_frame',event['start']))\n    paths=[[_native_point(light_values,*p,z=floor_z+ceiling-.012) for p in path]")
rep("2:(354,(990,250),(1810,250),(990,80))","2:(354,(900,340),(1640,390),(880,150))")
rep("('underdesk blue shadow','29304f')]","('underdesk blue shadow','29304f'),('column observed front','625a63'),('floor40 return wall','656079'),('floor40 sign front','5b5148'),('foreground observed board','ae8c7c')]")
rep("    state['objects'].append(_build_city(state))","    bpy.context.view_layer.update()\n    _attach_light_receivers(state)\n    state['objects'].append(_build_city(state))")
rep("fx['cracks'].hide_render=not active;fx['slashes'].hide_render=not active","fx['cracks'].hide_render=not active;fx['slashes'].hide_render=not(event.get('light_start',event['start'])<=frame<=event['end'] and not insert)")
rep("2:[(339,0.),(346,.02),(350,.34),(352,.58),(354,.88)]","2:[(339,0.),(346,.0),(350,.10),(352,.68),(354,.98)]")
rep("    pair=_interpolated_pair(state['contract'],frame)","    light_state=_update_source_lighting(state,frame,keyframe)\n    pair=_interpolated_pair(state['contract'],frame)")
rep("'camera':values,'fx':fx_receipts,'actor_contact_anchors':anchors,","'camera':values,'fx':fx_receipts,'actor_contact_anchors':anchors,'native_light_state':light_state,")
s+='\n\n'+(HERE/'event_fields.py').read_text()
(OUT/'illustrated_office_candidate.py').write_text(s)
compile(s,str(OUT/'illustrated_office_candidate.py'),'exec')
files=[BASE,DATA,HERE/'event_fields.py',HERE/'prepare_candidate.py',OUT/'office_contract.json',OUT/'illustrated_office_candidate.py']
manifest={'status':'isolated_native_candidate_no_render_no_promotion','source_sha256':c['source_sha256'],'files':[{'path':str(q.relative_to(ROOT)),'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size} for q in files],'native_fixture_fit_px':score,'known_limits':c['r15_lighting']['known_limits']}
(OUT/'candidate_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
