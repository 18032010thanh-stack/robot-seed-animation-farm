from pathlib import Path
import json
ROOT=Path('/workspace/scratch/0caf86e1af75/gravity_repo/gravity')
p=ROOT/'data/office_309_354.json';d=json.loads(p.read_text())
for e in d['fx_events']:
 if e['floor']==0:
  e['wire_late_frame']=321;e['wire_late_depth_m']=1.77
  e['wire_late_triangles_px']=[[[927,1038],[1110,1110],[1017,1220]],[[1004,1090],[1250,1080],[1174,1240]],[[365,1100],[560,1021],[520,1170]],[[1160,1060],[1340,1130],[1215,1250]],[[1108,1090],[1290,1054],[1260,1210]],[[1598,1044],[1688,1055],[1612,1090]],[[1390,1150],[1510,1095],[1490,1220]]]
 if e['floor']==2:
  e['wire_late_frame']=354;e['wire_late_depth_m']=1.75
  e['wire_late_triangles_px']=[[[809,505],[1027,472],[974,576]],[[1029,525],[1138,486],[1103,597]],[[737,612],[870,626],[805,686]],[[909,603],[1034,658],[932,677]],[[972,663],[1051,615],[1173,668]],[[1082,523],[1206,509],[1161,549]]]
d['r14_window_rupture']={'source_observation':'Exact source319 confirms that the hit window assembly is not a rigid camera landmark after impact. Large thick-edged pane fragments are distinct from the thin wire fragments near the actors.','start':316,'late_frame':321,'window_knots':[{'index':2,'top_px':[904,370],'sill_px':[882,712]},{'index':3,'top_px':[1048,412],'sill_px':[1037,701]}],
 'pieces_first_frame':319,'pieces_onset':318,'pieces_end':324,
 'pieces_first_px':[[[612,525],[716,544],[783,610],[770,749],[650,720]],[[689,462],[756,296],[908,366],[915,535],[839,535]],[[837,619],[863,517],[885,513],[881,638],[866,665]],[[938,568],[1013,652],[940,750]],[[1073,688],[1177,580],[1145,634]],[[1032,475],[1065,450],[1105,493]]],
 'pieces_late_px':[[[662,577],[805,531],[866,691],[800,718],[757,742]],[[829,485],[913,297],[1029,392],[1043,458],[940,461]],[[878,570],[915,472],[936,535],[926,583],[916,601]],[[1039,551],[1176,599],[1014,727]],[[1195,636],[1274,660],[1155,722]],[[1073,420],[1123,423],[1137,471]]],
 'filled_piece_indices':[3,4,5], 'identity_limit':'Native illustrated rupture tracks based on visible contour states; individual source fragment IDs and original simulation are not claimed.'}
d['r14_wire_semantics']='Thin wire fragments have keyed 3D start/late geometry and source-visible dispersion; they are separate from the large native window rupture pieces. No reference images are present.'
p.write_text(json.dumps(d,indent=2)+'\n')
p=ROOT/'illustrated_office.py';s=p.read_text()
# Separate editable window assembly from the rigid architecture/furniture.
s=s.replace("    # Window wall: repeated real mullions and sill/lintel rails.\n    for i", "    # Window wall has its own native topology so impact deformation cannot\n    # be mistaken for a camera/furniture fit.\n    window=_Mesh(mats)\n    for i")
s=s.replace("        b.box((0,yy,z+ceiling_height/2),(.18,.13,ceiling_height),1,edge=0,width=.006)","        window.box((0,yy,z+ceiling_height/2),(.18,.13,ceiling_height),1,edge=0,width=.006)")
s=s.replace("        b.box((0,38.25,z+zz),(.19,79.5,thick),1,edge=0,width=.006)","        # Segment rails at bay boundaries to carry the same native window\n        # deformation as their posts, rather than shearing an unsplit quad.\n        for j in range(-1,34):window.box((0,(j+.5)*window_pitch,z+zz),(.19,window_pitch,thick),1,edge=0,width=.006)")
s=s.replace("    objects=[]\n    for row in range(8):", "    window_obj=window.object(collection,f'OFFICE Floor{level} native window assembly')\n    objects=[window_obj]\n    if level==0:_window_rupture_deformation(state,window_obj,window_pitch)\n    for row in range(8):")
insert=s.index('\ndef _fx_network(state,event):')
helpers='''
def _morph_mesh(collection,name,first,last,frame0,frame1):
    if len(first.vertices)!=len(last.vertices) or first.faces!=last.faces:
        raise ValueError('Native illustrated art morph topology differs')
    obj=first.object(collection,name);obj.shape_key_add(name='Basis')
    target=obj.shape_key_add(name='Authored source late geometry')
    for datum,value in zip(target.data,last.vertices):datum.co=value
    target.value=0.;target.keyframe_insert(data_path='value',frame=frame0)
    target.value=1.;target.keyframe_insert(data_path='value',frame=frame1)
    obj['gravity_native_geometry']=True;obj['gravity_reference_pixels']=0;obj['gravity_expected_foreground_fx']=True
    return obj,target


def _window_rupture_deformation(state,obj,pitch):
    data=state['contract'].get('r14_window_rupture',{})
    if not data:return
    values=_camera_values(state['contract'],data['late_frame'])
    knots={j:(Vector(),Vector()) for j in range(-1,7)}
    for row in data['window_knots']:
        j=row['index'];top=_native_point(values,*row['top_px'],x=0.)
        sill=_native_point(values,*row['sill_px'],x=0.)
        knots[j]=(top-Vector((0,j*pitch,3.555)),sill-Vector((0,j*pitch,1.01)))
    obj.shape_key_add(name='Basis');key=obj.shape_key_add(name='Source window rupture displacement')
    for original,datum in zip(obj.data.vertices,key.data):
        point=original.co.copy();u=point.y/pitch;j=math.floor(u);v=u-j
        if j not in knots or j+1 not in knots:datum.co=point;continue
        top=knots[j][0].lerp(knots[j+1][0],v);sill=knots[j][1].lerp(knots[j+1][1],v)
        if point.z<1.01:delta=sill*max(0.,point.z/1.01)
        else:delta=sill.lerp(top,min(1.,(point.z-1.01)/(3.555-1.01)))
        datum.co=point+delta
    key.value=0.;key.keyframe_insert(data_path='value',frame=data['start'])
    key.value=1.;key.keyframe_insert(data_path='value',frame=data['late_frame'])
    obj['gravity_window_rupture_native']=True
    state.setdefault('window_deformations',[]).append(key)


def _window_rupture_pieces(state):
    data=state['contract'].get('r14_window_rupture',{});objects=[]
    if not data:return objects
    first_values=_camera_values(state['contract'],data['pieces_first_frame']);late_values=_camera_values(state['contract'],data['late_frame'])
    for i,(a,b) in enumerate(zip(data['pieces_first_px'],data['pieces_late_px'])):
        first=[_native_point(first_values,*q,x=.24+i*.055) for q in a]
        late=[_native_point(late_values,*q,x=.38+i*.075) for q in b]
        fill=_soft_alpha_paint('source pane fragment tone'+str(i),'827653' if i%2 else '5b6371',.87)
        mats=state['materials']+[fill];near=_Mesh(mats);far=_Mesh(mats)
        for mesh,points,values in ((near,first,first_values),(far,late,late_values)):
            center=sum(points,Vector())/len(points);forward=_camera_basis(values)[2]
            depth=(center-Vector(values['position'])).dot(forward);width=depth/(1920*values['lens_mm']/36)*2.8
            if i in data['filled_piece_indices']:mesh.face(points,len(mats)-1)
            mesh.polyline(points,width,24,True)
        obj,key=_morph_mesh(state['collection'],'OFFICE large native broken pane '+str(i),near,far,data['pieces_first_frame'],data['late_frame'])
        obj['gravity_fx_semantics']='large source window rupture piece, distinct from thin wire fragments'
        objects.append({'object':obj,'key':key,'onset':data['pieces_onset'],'end':data['pieces_end']})
    return objects


def _entry_trails(state):
    values=_camera_values(state['contract'],309);focal=1920*values['lens_mm']/36;depth=5.60
    glow=_soft_alpha_paint('entry air trail soft pigment','dddbea',.20)
    inner=_soft_alpha_paint('entry air trail highlight','f2eeee',.70)
    b=_Mesh([glow,inner]);paths=[((-80,123),(58,96),(174,126),(273,179)),((-80,242),(58,260),(185,221),(272,187))]
    for control in paths:
        pts=[];a,c,d,e=[Vector(q) for q in control]
        for i in range(65):
            t=i/64;p=(1-t)**3*a+3*(1-t)**2*t*c+3*(1-t)*t*t*d+t**3*e
            pts.append(_native_point(values,p.x,p.y,depth=depth))
        b.polyline(pts,depth/focal*4.,0);b.polyline(pts,depth/focal*.65,1)
    obj=b.object(state['collection'],'OFFICE source309 incoming native curved trails');obj['gravity_expected_foreground_fx']=True
    return obj

'''
s=s[:insert]+helpers+s[insert:]
# Replace weak common particle velocity by explicit true native geometry key states.
a=s.index('    debris=[];depth=float(event.get(\'wire_depth_m\',3.0));');b=s.index('    paths=[[_native_point(values,*p,z=',a)
new='''    debris=[];depth=float(event.get('wire_depth_m',3.0))
    late_frame=event.get('wire_late_frame',event['end']);late_values=_camera_values(state['contract'],late_frame)
    late_forward=_camera_basis(late_values)[2];late_focal=1920*late_values['lens_mm']/36
    late_depth=event.get('wire_late_depth_m',depth)
    for i,points in enumerate(event.get('wire_triangles_px',[])):
        last=event.get('wire_late_triangles_px',[points]*len(event.get('wire_triangles_px',[])))[i]
        world=[_native_point(values,*p,depth=depth*(1+.012*i)) for p in points]
        target=[_native_point(late_values,*p,depth=late_depth*(1+.018*i)) for p in last]
        shape=_Mesh(mats);late_shape=_Mesh(mats)
        for mesh,positions,forward_axis,linewidth in ((shape,world,forward,depth/focal),(late_shape,target,late_forward,late_depth/late_focal)):
            mesh.polyline(positions,linewidth*.95,0,True)
            mesh.polyline([p-forward_axis*linewidth*1.03 for p in positions],linewidth*.48,26,True)
        shard,key=_morph_mesh(state['collection'],f'OFFICE floor{level} source wire fragment{i}',shape,late_shape,event['start'],late_frame)
        shard.parent=root;shard['gravity_fx_semantics']='authored native wire-fragment start/late states, source-matched dispersion'
        debris.append({'object':shard,'shape_key':key,'late_frame':late_frame})
'''
s=s[:a]+new+s[b:]
# Existing frame setter must only key visibility; key shapes are saved native animation.
a=s.index("        for shard in fx['debris']:\n");b=s.index('        fx_receipts.append(',a)
s=s[:a]+'''        for shard in fx['debris']:
            obj=shard['object'];obj.hide_render=not active
            # Native shape keys interpolate in world space independently of
            # any live setter or camera-parented image surface.
            amount=max(0.,min(1.,(frame-event['start'])/max(1,shard['late_frame']-event['start'])))
            shard['shape_key'].value=amount
            if keyframe:shard['shape_key'].keyframe_insert(data_path='value',frame=frame)
            animated.append(obj)
'''+s[b:]
s=s.replace("state['fx']=[_fx_network(state,event) for event in contract['fx_events']]", "state['fx']=[_fx_network(state,event) for event in contract['fx_events']]\n    state['rupture_pieces']=_window_rupture_pieces(state)\n    state['entry_trails']=_entry_trails(state)")
marker='    pair=_interpolated_pair(state[\'contract\'],frame)\n'
add='''    for part in state.get('rupture_pieces',[]):
        part['object'].hide_render=not(part['onset']<=frame<=part['end']);animated.append(part['object'])
    if state.get('entry_trails'):
        state['entry_trails'].hide_render=frame!=309;animated.append(state['entry_trails'])
'''
assert marker in s;s=s.replace(marker,add+marker)
s=s.replace('ramp.inputs["To Min"].default_value = .52','ramp.inputs["To Min"].default_value = .68')
p.write_text(s);print('native wire dispersion, independent pane rupture, editable window assembly and entry trails added')
