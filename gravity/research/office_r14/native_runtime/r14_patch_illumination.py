from pathlib import Path
p=Path('/workspace/scratch/0caf86e1af75/gravity_repo/gravity/illustrated_office.py');s=p.read_text()
insert=s.index('\ndef _sky_material():')
helpers='''
def _soft_alpha_paint(name,color,alpha=.4,*,attribute=False):
    mat=bpy.data.materials.new('OFFICE '+name);mat.use_nodes=True
    t=mat.node_tree;t.nodes.clear()
    out=_node(t,'ShaderNodeOutputMaterial','Surface')
    transparent=_node(t,'ShaderNodeBsdfTransparent','Native transparent pigment')
    emit=_node(t,'ShaderNodeEmission','Native painted light');emit.inputs['Color'].default_value=linear_rgba(color)
    factor=_node(t,'ShaderNodeValue','Native pigment opacity');factor.outputs[0].default_value=alpha
    opacity=factor.outputs[0]
    if attribute:
        attrib=_node(t,'ShaderNodeAttribute','Native light penumbra vertex weight');attrib.attribute_name='OfficeLightWeight'
        strength=_node(t,'ShaderNodeMath','Feathered light opacity');strength.operation='MULTIPLY'
        t.links.new(attrib.outputs['Fac'],strength.inputs[0]);t.links.new(factor.outputs[0],strength.inputs[1]);opacity=strength.outputs[0]
    mix=_node(t,'ShaderNodeMixShader','Native pigment alpha')
    t.links.new(opacity,mix.inputs[0]);t.links.new(transparent.outputs[0],mix.inputs[1]);t.links.new(emit.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
    mat.diffuse_color=linear_rgba(color);mat['gravity_image_inputs']=0;mat['gravity_native_light_field']=True
    return mat


def _feathered_polygon_object(collection,name,paths,material,feather=.12):
    # A real ceiling-supported finite beam with a penumbra. Vertex pigment
    # lives on the same support surface; no camera image or shadow-cover card.
    verts=[];faces=[];weights=[]
    for path in paths:
        pts=[Vector(p) for p in path];center=sum(pts,Vector())/len(pts);start=len(verts);n=len(pts)
        for ring,weight in ((0.,0.),(feather,.60),(min(.45,feather*2),1.)):
            for p in pts:verts.append(tuple(p.lerp(center,ring)));weights.append(weight)
        for ring in range(2):
            for i in range(n):
                j=(i+1)%n;faces.append((start+ring*n+i,start+ring*n+j,start+(ring+1)*n+j,start+(ring+1)*n+i))
        faces.append(tuple(start+2*n+i for i in range(n)))
    mesh=bpy.data.meshes.new(name+' Mesh');mesh.from_pydata(verts,[],faces);mesh.materials.append(material);mesh.update()
    attr=mesh.color_attributes.new(name='OfficeLightWeight',type='FLOAT_COLOR',domain='POINT')
    for datum,value in zip(attr.data,weights):datum.color=(value,value,value,1.)
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    obj['gravity_native_geometry']=True;obj['gravity_reference_pixels']=0;obj['gravity_expected_foreground_fx']=True
    return obj


def _attach_ceiling_field(mat,contract,level):
    # Elliptical source light footprint reconstructed on the actual ceiling.
    # Its pigment is evaluated by world position in the architectural shader.
    # It is not a separate image plane, and cannot hide incorrect geometry.
    guides={0:(321,(1110,180),(1950,180),(1110,30)),
            1:(330,(1150,190),(2050,190),(1150,35)),
            2:(354,(990,250),(1810,250),(990,80))}
    frame,mid,edge,top=guides[level];values=_camera_values(contract,frame)
    ceiling=-4.5*level+(3.94 if level==2 else 3.7)
    c=_native_point(values,*mid,z=ceiling);a=_native_point(values,*edge,z=ceiling)-c;b=_native_point(values,*top,z=ceiling)-c
    det=a.x*b.y-a.y*b.x
    if abs(det)<1e-8:raise ValueError('Degenerate native ceiling light support')
    u=Vector((b.y/det,-b.x/det,0));v=Vector((-a.y/det,a.x/det,0))
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];old=emit.inputs['Color'].links[0].from_socket
    for link in list(emit.inputs['Color'].links):t.links.remove(link)
    pos=t.nodes['World surface geometry'].outputs['Position']
    relative=_node(t,'ShaderNodeVectorMath','Ceiling light support origin');relative.operation='SUBTRACT';relative.inputs[1].default_value=c;t.links.new(pos,relative.inputs[0])
    terms=[]
    for axis,name in ((u,'long'),(v,'short')):
        dot=_node(t,'ShaderNodeVectorMath','Ceiling light '+name+' coordinate');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=axis;t.links.new(relative.outputs[0],dot.inputs[0])
        square=_node(t,'ShaderNodeMath','Ceiling light '+name+' square');square.operation='MULTIPLY';t.links.new(dot.outputs['Value'],square.inputs[0]);t.links.new(dot.outputs['Value'],square.inputs[1]);terms.append(square.outputs[0])
    sumsq=_node(t,'ShaderNodeMath','Ceiling elliptical irradiance radius');sumsq.operation='ADD';t.links.new(terms[0],sumsq.inputs[0]);t.links.new(terms[1],sumsq.inputs[1])
    fade=_node(t,'ShaderNodeMapRange','Ceiling broad soft penumbra');fade.clamp=True;fade.interpolation_type='SMOOTHSTEP'
    fade.inputs['From Min'].default_value=.40;fade.inputs['From Max'].default_value=1.55;fade.inputs['To Min'].default_value=1.;fade.inputs['To Max'].default_value=0.
    t.links.new(sumsq.outputs[0],fade.inputs['Value'])
    temporal=_node(t,'ShaderNodeValue','Office event ceiling amount');temporal.outputs[0].default_value=0.
    mask=_node(t,'ShaderNodeMath','Source timed broad ceiling light');mask.operation='MULTIPLY';t.links.new(fade.outputs['Result'],mask.inputs[0]);t.links.new(temporal.outputs[0],mask.inputs[1])
    mix=_node(t,'ShaderNodeMixRGB','Native ceiling irradiance and pigment');t.links.new(mask.outputs[0],mix.inputs[0]);t.links.new(old,mix.inputs[1]);mix.inputs[2].default_value=linear_rgba('ffe8b0' if level==2 else 'ded0ac')
    t.links.new(mix.outputs[0],emit.inputs['Color']);mat['gravity_light_field_floor']=level
    return temporal

'''
s=s[:insert]+helpers+s[insert:]
s=s.replace("('ceiling','797278')","('ceiling','7c7683')").replace("('lower ceiling','6a6573')","('lower ceiling','76707c')").replace("('corridor ceiling','807675')","('corridor ceiling','7b7481')")
s=s.replace("edge.inputs[1].default_value = .014","edge.inputs[1].default_value = .011")
s=s.replace("seam.inputs[2].default_value=(.87,.84,.68,1)","seam.inputs[2].default_value=(.93,.91,.85,1)")
s=s.replace('def _make_materials():','def _make_materials(contract):')
old="""    return [_paint(name,color,far=(i not in (18,19,20,24)),ao=.22 if i in (4,5,16) else 0,
                   checker=i==16,ceiling=i in (17,27,28)) for i,(name,color) in enumerate(colors)]
"""
new="""    materials=[_paint(name,color,far=(i not in (18,19,20,24,31)),ao=.22 if i in (4,5,16) else 0,
                   checker=i==16,ceiling=i in (17,27,28)) for i,(name,color) in enumerate(colors)]
    for level,index in ((0,17),(1,28),(2,27)):_attach_ceiling_field(materials[index],contract,level)
    return materials
"""
assert old in s;s=s.replace(old,new).replace('mats=_make_materials()','mats=_make_materials(contract)')
old="""    slash=_Mesh(mats)
    for path in event.get('ceiling_light_polygons_px',[]):
        points=[_native_point(values,*p,z=floor_z+ceiling-.012) for p in path]
        slash.face(points,23)
    slashobj=slash.object(state['collection'],f'OFFICE floor{level} source ceiling light polygons')
    slashobj['gravity_expected_foreground_fx']=True
"""
new="""    paths=[[_native_point(values,*p,z=floor_z+ceiling-.012) for p in path]
           for path in event.get('ceiling_light_polygons_px',[])]
    accent=_soft_alpha_paint(f'floor{level} feathered ceiling accent','f4dfac',.37 if level!=2 else .24,attribute=True)
    slashobj=_feathered_polygon_object(state['collection'],f'OFFICE floor{level} source ceiling light penumbra',paths,accent,.14)
"""
assert old in s;s=s.replace(old,new)
marker='    fx_receipts=[]\n'
phase="""    # Source event light timing is keyed on each real ceiling material.
    ceiling_keys={0:[(309,0.),(315,0.),(316,.10),(321,.20),(322,0.)],
                  1:[(325,0.),(326,0.),(329,.14),(330,.22),(335,.28),(337,0.)],
                  2:[(339,0.),(346,.02),(350,.34),(352,.58),(354,.88)]}
    for level,index in ((0,17),(1,28),(2,27)):
        keys=ceiling_keys[level];amount=keys[0][1]
        if frame>=keys[-1][0]:amount=keys[-1][1]
        for a,b in zip(keys,keys[1:]):
            if a[0]<=frame<=b[0]:
                u=(frame-a[0])/max(1,b[0]-a[0]);amount=a[1]+(b[1]-a[1])*u;break
        node=state['materials'][index].node_tree.nodes['Office event ceiling amount'];node.outputs[0].default_value=amount
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
"""
assert marker in s;s=s.replace(marker,phase+marker)
p.write_text(s)
print('patched illumination')
