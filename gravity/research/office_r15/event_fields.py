"""Functions inlined into the isolated native R15 candidate by prepare_candidate.

All fields live on real native surfaces. Measurements below are editable
scalar/path controls; no source image or raster result is read by Blender.
"""

def _source_signal(keys,frame):
    if frame<=keys[0][0]:return keys[0][1]
    for a,b in zip(keys,keys[1:]):
        if a[0]<=frame<=b[0]:
            u=(frame-a[0])/max(1,b[0]-a[0]);return a[1]+(b[1]-a[1])*u
    return keys[-1][1]


def _surface_ellipse(mat,name,center,a,b,color,amount=1.):
    """Analytic pigment on a native horizontal receiver, with real depth."""
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];old=emit.inputs['Color'].links[0].from_socket
    pos=t.nodes['World surface geometry'].outputs['Position']
    det=a.x*b.y-a.y*b.x
    if abs(det)<1e-9:raise ValueError('Degenerate native receiver ellipse')
    u=Vector((b.y/det,-b.x/det,0));v=Vector((-a.y/det,a.x/det,0))
    relative=_node(t,'ShaderNodeVectorMath',name+' origin');relative.operation='SUBTRACT';relative.inputs[1].default_value=center;t.links.new(pos,relative.inputs[0])
    terms=[]
    for axis,label in ((u,'long'),(v,'short')):
        dot=_node(t,'ShaderNodeVectorMath',name+' '+label);dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=axis;t.links.new(relative.outputs[0],dot.inputs[0])
        sq=_node(t,'ShaderNodeMath',name+' '+label+' square');sq.operation='MULTIPLY';t.links.new(dot.outputs['Value'],sq.inputs[0]);t.links.new(dot.outputs['Value'],sq.inputs[1]);terms.append(sq.outputs[0])
    radius=_node(t,'ShaderNodeMath',name+' squared radius');radius.operation='ADD';t.links.new(terms[0],radius.inputs[0]);t.links.new(terms[1],radius.inputs[1])
    fade=_node(t,'ShaderNodeMapRange',name+' penumbra');fade.clamp=True;fade.interpolation_type='SMOOTHSTEP';fade.inputs['From Min'].default_value=.2;fade.inputs['From Max'].default_value=1.5;fade.inputs['To Min'].default_value=1.;fade.inputs['To Max'].default_value=0.;t.links.new(radius.outputs[0],fade.inputs['Value'])
    sep=_node(t,'ShaderNodeSeparateXYZ',name+' support plane');t.links.new(relative.outputs[0],sep.inputs[0])
    absz=_node(t,'ShaderNodeMath',name+' support distance');absz.operation='ABSOLUTE';t.links.new(sep.outputs['Z'],absz.inputs[0])
    gate=_node(t,'ShaderNodeMath',name+' only receiver height');gate.operation='LESS_THAN';gate.inputs[1].default_value=.12;t.links.new(absz.outputs[0],gate.inputs[0])
    mask=_node(t,'ShaderNodeMath',name+' receiver mask');mask.operation='MULTIPLY';t.links.new(gate.outputs[0],mask.inputs[0]);t.links.new(fade.outputs['Result'],mask.inputs[1])
    control=_node(t,'ShaderNodeValue',name+' amount');control.outputs[0].default_value=amount
    weight=_node(t,'ShaderNodeMath',name+' timed weight');weight.operation='MULTIPLY';t.links.new(mask.outputs[0],weight.inputs[0]);t.links.new(control.outputs[0],weight.inputs[1])
    mix=_node(t,'ShaderNodeMixRGB',name+' receiver pigment');t.links.new(weight.outputs[0],mix.inputs[0]);t.links.new(old,mix.inputs[1]);mix.inputs[2].default_value=linear_rgba(color)
    t.links.new(mix.outputs[0],emit.inputs['Color'])
    return control


def _attach_foreground_shadow(mat,contract):
    # This is the observed light boundary on an already solved real panel.
    # It does not replace, hide or change that panel's geometry.
    values=_camera_values(contract,330);y=contract['r14_layout']['corridor']['foreground_back_y']-.029
    a=_native_point(values,902,713,y=y);b=_native_point(values,1038,748,y=y)
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];old=emit.inputs['Color'].links[0].from_socket
    pos=t.nodes['World surface geometry'].outputs['Position'];delta=_node(t,'ShaderNodeVectorMath','Foreground shadow origin');delta.operation='SUBTRACT';delta.inputs[1].default_value=a;t.links.new(pos,delta.inputs[0])
    direction=b-a;normal=Vector((direction.z,0,-direction.x)).normalized()
    distance=_node(t,'ShaderNodeVectorMath','Foreground observed shadow boundary');distance.operation='DOT_PRODUCT';distance.inputs[1].default_value=normal;t.links.new(delta.outputs[0],distance.inputs[0])
    mask=_node(t,'ShaderNodeMapRange','Foreground edge softness');mask.clamp=True;mask.interpolation_type='SMOOTHSTEP';mask.inputs['From Min'].default_value=-.025;mask.inputs['From Max'].default_value=.025;t.links.new(distance.outputs['Value'],mask.inputs[0])
    tint=_node(t,'ShaderNodeRGB','Foreground source cool shade');tint.outputs[0].default_value=linear_rgba('727f99')
    mix=_node(t,'ShaderNodeMixRGB','Actual foreground panel shaded pigment');t.links.new(mask.outputs['Result'],mix.inputs[0]);t.links.new(old,mix.inputs[1]);t.links.new(tint.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],emit.inputs['Color'])


def _attach_light_receivers(state):
    mats=state['materials'];contract=state['contract'];state['receiver_controls']=[]
    _attach_foreground_shadow(mats[36],contract)
    values=_camera_values(contract,354);z=-9.
    p=_native_point(values,440,975,z=z);a=_native_point(values,850,975,z=z)-p;b=_native_point(values,440,850,z=z)-p
    state['receiver_controls'].append(('lower_floor',_surface_ellipse(mats[16],'Lower event floor spill',p,a,b,'fbe4aa',0.)))
    # Native lamp pools derive from the actual shade transform and worktop.
    # They therefore follow the prop and keep parallax without a screen card.
    count=0
    for obj in state['objects']:
        if 'angle lamp 0-0-' not in obj.name and obj.name!='OFFICE Floor1 foreground lamp':continue
        base=obj.matrix_world@Vector((-.29,0,0));base.z=obj.location.z-.042*obj.scale.z
        for index in (4,5):
            _surface_ellipse(mats[index],'Lamp '+str(count)+' on worktop',base,Vector((.23,0,0)),Vector((0,.23,0)),'f4dfad',.62)
        count+=1
    state['native_lamp_pool_count']=count


def _update_source_lighting(state,frame,keyframe):
    mats=state['materials']
    peak=_source_signal([(309,0.),(330,0.),(331,1.),(333,1.),(334,0.),(354,0.)],frame)
    def rgb(index,first,second=None,amount=0.):
        a=linear_rgba(first);b=linear_rgba(second or first);node=mats[index].node_tree.nodes['sRGB palette converted once']
        node.outputs[0].default_value=tuple(x+(y-x)*amount for x,y in zip(a,b))
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    # Receiver colors are source samples; the event is not global exposure.
    rgb(10,'68647a','2a3469',peak)
    rgb(34,'656079','cdbaa1',peak)
    rgb(35,'5b5148','01072f',peak)
    rgb(12,'9b99b4','485382',peak)
    if frame<=325:rgb(33,'857b7b')
    elif frame<=338:rgb(33,'625a63','172154',peak)
    else:
        warmth=_source_signal([(339,0.),(346,0.),(350,1.),(354,.92)],frame)
        rgb(33,'776a70','f4d98f',warmth)
    foreground=mats[36].node_tree.nodes['Foreground source cool shade']
    a=linear_rgba('727f99');b=linear_rgba('182957');foreground.outputs[0].default_value=tuple(x+(y-x)*peak for x,y in zip(a,b))
    if keyframe:foreground.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    for mat in bpy.data.materials:
        if mat.get('gravity_fixture_pigment_track')!='floor0_near':continue
        node=mat.node_tree.nodes['sRGB palette converted once']
        node.outputs[0].default_value=linear_rgba('f2f1f5' if frame<=317 or frame>=323 else '7d799a')
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    for fx in state['fx']:
        level=fx['event']['floor'];keys={0:[(309,0.),(315,0.),(316,.72),(319,.83),(321,.80),(325,0.)],1:[(325,0.),(328,0.),(329,.34),(330,.72),(331,.12),(333,.10),(334,.60),(335,.72),(339,0.)],2:[(339,0.),(349,0.),(350,.76),(351,.40),(352,.15),(354,0.)]}[level]
        node=fx['slashes'].data.materials[0].node_tree.nodes['Native pigment opacity'];node.outputs[0].default_value=_source_signal(keys,frame)
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    for name,node in state['receiver_controls']:
        node.outputs[0].default_value=_source_signal([(309,0.),(346,0.),(350,.25),(352,.75),(354,.92)],frame)
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    return {'corridor_peak_contrast':peak,'near_fixture_dark':318<=frame<=321,'native_lamp_pool_count':state['native_lamp_pool_count']}


def _source_corridor_plant(b,z,contract):
    # Native planar leaves at distinct actual depths, on a real pot. The
    # observed art is not a camera-parented reference plane or texture.
    values=_camera_values(contract,330)
    leaves=[[(355,930),(449,830),(473,841),(398,943)],[(445,874),(470,817),(506,821),(527,932)],[(516,934),(543,818),(573,819),(567,981)],[(573,947),(614,824),(645,833),(613,976)],[(612,938),(664,874),(688,884),(655,963)],[(646,891),(696,906),(735,981),(675,951)],[(392,930),(447,920),(473,979),(420,967)],[(484,948),(524,929),(548,1035),(513,1048)],[(548,934),(583,930),(567,1085),(539,1058)],[(603,935),(627,943),(621,1024),(587,998)]]
    for i,path in enumerate(leaves):
        pts=[_native_point(values,*q,y=-1.30+(i%4-1.5)*.09) for q in path]
        b.face(pts,14 if i%3 else 15);b.polyline(pts,.0045,0,True)
    base=_native_point(values,555,1060,y=-1.30)
    b.box((base.x,-1.30,z+.20),(.48,.44,.40),6,edge=0,width=.004)
