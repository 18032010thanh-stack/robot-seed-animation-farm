from pathlib import Path
import json,math,numpy as np
BASE=Path('/workspace/scratch/0caf86e1af75');ROOT=BASE/'gravity_repo/gravity'
p=ROOT/'data/office_309_354.json';d=json.loads(p.read_text())
f0=json.loads((BASE/'office_research/floor0_bundle_r14/candidate_floor0_bundle_r14.json').read_text());a=f0['parameters']
f40=json.loads((BASE/'office_research/floor40_bundle_r14/candidate_floor40_bundle_r14.json').read_text());b=f40['parameters'];offset=-1.
lf={'window_pitch':a[19],'column_x':a[20],'column_y':a[21],'column_width':a[22],'column_depth':a[23],'column_pitch':6.0,
    'table_x':a[24],'table_y':a[25],'table_length':a[26],'divider_top':a[27],'table_width':a[28],'table_top':a[29],
    'chair_front_x':a[30],'chair_y':a[31],'chair_width':a[32],'chair_top':a[33],
    'chair_side_offset':a[24]-(a[30]+.255),'chair_first_step':a[31]-a[25],'chair_scale_y':a[32]/.7,'chair_scale_z':a[33]/1.53,'row_pitch':6.0}
cf={'gauge_y_offset':offset,'column_x':b[19],'column_y':b[20]+offset,'column_width':b[21],'column_depth':b[22],'column_pitch':b[23],
    'room_left_x':b[24],'room_right_x':b[25],'room_front_y':b[26]+offset,'room_depth':b[27],
    'sign_x':b[28],'sign_z':b[29],'sign_width':b[30],'sign_height':b[31],
    'foreground_x':b[32],'foreground_back_y':b[33]+offset,'foreground_width':b[34],'foreground_top':b[35],'foreground_worktop':b[36],
    'row_pitch':b[23]}
d['r14_layout']={'floor0':lf,'corridor':cf,'lower_near_architectural_face':{'semantic':'near opaque architectural face; exact column/slab identity uncertain','observed_right_back_floor_corner':[1.3159585881388232,-.6789651831627882,-9.0],'height':3.94,'width':.82,'depth':.80,'source_base_right_edge_px':[69,1020],'source_frame':354,'clipping_constraint':'Entire vertical right edge outside left of340/346/350; source354 right edge69,1020 to219.9,-7.9','evidence':'r14_lower_near_column_corner.json'}}
old={k['frame']:k for k in d['camera_keys']}
def cam(fr,v,f):return {'frame':fr,'position':list(v[:3]),'yaw':float(v[3]),'pitch':float(v[4]),'roll':float(v[5]),'lens_mm':float(f)*36/1920}
new=[]
for f in range(309,313):
 t=(f-309)/3;v=np.array(a[:6])*(1-t)+np.array(a[6:12])*t;new.append(cam(f,v,a[18]))
for f in range(313,316):
 k=cam(f,a[6:12],1419.0320612867167);new.append(k)
for f in range(316,322):
 t=(f-316)/5;v=np.array(a[6:12])*(1-t)+np.array(a[12:18])*t;new.append(cam(f,v,a[18]))
# Preserve the established floor0 slab transition until its own actual gate.
new.extend(k for f,k in old.items() if 322<=f<=324)
cv=[np.array(b[i*6:i*6+6],float) for i in range(3)]
for q in cv:q[1]+=offset;q[2]-=4.5
for f in range(325,336):
 if f<=330:
  t=(f-326)/4;v=cv[0]*(1-t)+cv[1]*t
 else:
  t=((f-330)/5)**2.;v=cv[1]*(1-t)+cv[2]*t
 new.append(cam(f,v,b[18]))
# Reach the same cutaway edge from the corrected approach; do not jump back
# to the obsolete source335 camera at336.
q=cv[2].copy();q[1]+=.10;q[2]-=.275;new.append(cam(336,q,b[18]))
new.extend(k for f,k in old.items() if f>=337)
d['camera_keys']=sorted(new,key=lambda x:x['frame']);d['version']='office_native_r14_1';d['review_status']='R13_8KEY_G1_G2_FAIL_R14_SYSTEMIC_C_D_CANDIDATE'
d['r14_evidence']={'source':'Actual GitHub R13 d7938d run49094344014, compared to exact source8keys','scene_topology':'False periodic prior column replaced by observed near opaque architectural face; corridor gets real return wall','illumination':'Soft native shared surface field, feathered accent beams and shader-space broad ceiling irradiance; no hard strip cover geometry','city':'Stable sparse facade-only window occupancy; horizontal roofs cannot emit facade windows','limits':['Floor0 window residual321 remains unresolved; candidate is not visual PASS.','Source321 near foreground structure is not yet confidently identified.','Floor transition geometry requires continuous actual review.']}
p.write_text(json.dumps(d,indent=2)+'\n')
# Runtime room/calibration parameters.
p=ROOT/'illustrated_office.py';s=p.read_text()
s=s.replace("layout=state['contract'].get('r13_layout',{}).get('lower_floor',{})","layout=(state['contract'].get('r13_layout',{}).get('lower_floor',{}) if lower else state['contract'].get('r14_layout',{}).get('floor0',{}))\n    corridor_layout=state['contract'].get('r14_layout',{}).get('corridor',{})\n    calibrated=not corridor")
s=s.replace("window_pitch=float(layout.get('window_pitch',1.7028142104)) if lower else 2.4","window_pitch=float(layout.get('window_pitch',1.7028142104)) if calibrated else 2.4")
s=s.replace("first_col=2.5 if corridor else (layout.get('column_y',9.50765) if lower else 10.6)","first_col=corridor_layout.get('column_y',2.5) if corridor else layout.get('column_y',9.50765)")
s=s.replace("yy=first_col+i*(5.96 if lower else 8.4)","yy=first_col+i*(corridor_layout.get('column_pitch',8.4) if corridor else layout.get('column_pitch',5.96))")
s=s.replace("b.box((layout.get('column_x',1.40368) if lower else 1.35,yy,z+ceiling_height/2),\n              (layout.get('column_width',.89746) if lower else .78,layout.get('column_depth',.69108) if lower else .90,ceiling_height)","b.box((corridor_layout.get('column_x',1.35) if corridor else layout.get('column_x',1.40368),yy,z+ceiling_height/2),\n              (corridor_layout.get('column_width',.78) if corridor else layout.get('column_width',.89746),corridor_layout.get('column_depth',.90) if corridor else layout.get('column_depth',.69108),ceiling_height)")
s=s.replace("centers=(4.80,12.0,18.0) if corridor else ((layout.get('table_x',4.47895),10.9,17.2) if lower else (5.65,12.0,18.0))","centers=(4.80,12.0,18.0) if corridor else (layout.get('table_x',4.47895),10.9,17.2)")
s=s.replace("first_y=.60 if corridor else (layout.get('table_y',.68923) if lower else -1.50)","first_y=.60+corridor_layout.get('gauge_y_offset',0) if corridor else layout.get('table_y',.68923)")
s=s.replace("yy=first_y+row*(6.17554 if lower else 8.4)","yy=first_y+row*(corridor_layout.get('row_pitch',8.4) if corridor else layout.get('row_pitch',6.17554))")
s=s.replace("layout.get('table_length',4.37554) if lower else 6.5","layout.get('table_length',4.37554) if calibrated else 6.5")
s=s.replace("layout.get('table_width',2.51855) if lower else 2.75","layout.get('table_width',2.51855) if calibrated else 2.75")
s=s.replace("layout.get('table_top',.84759) if lower else .76","layout.get('table_top',.84759) if calibrated else .76")
s=s.replace("layout.get('divider_top',1.41501) if lower else 1.435","layout.get('divider_top',1.41501) if calibrated else 1.435")
s=s.replace("for step in ((layout.get('chair_first_step',.9),layout.get('chair_first_step',.9)+1.8) if lower else (1.0,3.65,5.75)):","for step in ((layout.get('chair_first_step',.9),layout.get('chair_first_step',.9)+1.8) if calibrated else (1.0,3.65,5.75)):")
s=s.replace("layout.get('chair_side_offset',2.12) if lower else 2.12","layout.get('chair_side_offset',2.12) if calibrated else 2.12")
s=s.replace("yy+step+(.90 if level==0 else 0)","yy+step")
s=s.replace("chair.scale.z=.80 if level==0 else (layout.get('chair_scale_z',.95) if lower else 1.)\n                    if lower:chair.scale.y=layout.get('chair_scale_y',1.)","chair.scale.z=layout.get('chair_scale_z',.95) if calibrated else 1.\n                    if calibrated:chair.scale.y=layout.get('chair_scale_y',1.)")
s=s.replace("for step in ((1.9,) if lower else (2.0,5.2)):","for step in ((layout.get('table_length',3.5)*.54,) if calibrated else (2.0,5.2)):")
s=s.replace("layout.get('table_top',.84759)+.04241 if lower else .802","layout.get('table_top',.84759)+.04241 if calibrated else .802")
s=s.replace("if lower:lamp.scale=(.82,)*3","if calibrated:lamp.scale=(.82,)*3")
# Replace the foreground bank as one shared real dimensional layout.
start=s.index('    if corridor:\n        # Source has a cropped foreground bank')
end=s.index('    # R14 uses the common native surface irradiance field.',start)
block='''    if corridor:
        front=corridor_layout;fx=front.get('foreground_x',4.2);by=front.get('foreground_back_y',-.3)
        _table_bank(b,fx,by-4.70,z,length=4.70,width=front.get('foreground_width',1.65),
                    top=front.get('foreground_worktop',.76),divider_top=front.get('foreground_top',1.56),back_top=front.get('foreground_top',1.56),warmth=True)
        for step in (-3.2,-1.25):
            for side in (-1,1):
                objects.append(_instance(collection,state['chair_mesh'],
                    f'OFFICE Floor1 foreground chair {step}-{side}',
                    (fx+side*2.12,step+front.get('gauge_y_offset',0),z),0 if side<0 else math.pi))
        lamp=_instance(collection,state['lamp_mesh'],'OFFICE Floor1 foreground lamp',
                       (fx+.52,by-.40,z+front.get('foreground_worktop',.76)+.042),math.pi)
        lamp.scale.z=.85;objects.append(lamp)
        _floor40_room(b,z,front);_plant(b,z,front.get('gauge_y_offset',0))
'''
s=s[:start]+block+s[end:]
s=s.replace('def _plant(b,z):','def _plant(b,z,y_shift=0.):').replace("b.box((2.75,.0,z+.25)","b.box((2.75,y_shift,z+.25)").replace("root=Vector((2.75,0,z+.50))","root=Vector((2.75,y_shift,z+.50))")
p.write_text(s)
print('updated shared layouts and camera keys')
