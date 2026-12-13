from pathlib import Path
p=Path('/workspace/scratch/0caf86e1af75/gravity_repo/gravity/illustrated_office.py');s=p.read_text();a=s.index('def _city_material():');b=s.index('\ndef _build_city(state):',a)
func='''def _city_material():
    mat=_paint('night building native window grid','11162e',far=False)
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];geom=t.nodes['World surface geometry'];sep=t.nodes['World coordinates']
    for link in list(emit.inputs['Color'].links):t.links.remove(link)
    normals=_node(t,'ShaderNodeSeparateXYZ','City facade orientation');t.links.new(geom.outputs['Normal'],normals.inputs[0])
    absn=[]
    for axis in ('X','Y','Z'):
        absolute=_node(t,'ShaderNodeMath','Facade absolute '+axis);absolute.operation='ABSOLUTE';t.links.new(normals.outputs[axis],absolute.inputs[0]);absn.append(absolute.outputs[0])
    # The former X+Y pattern also lit every horizontal rooftop. A real
    # facade-local grid gives dark roofs, distinct walls and no lit carpet.
    xx=_node(t,'ShaderNodeMath','East facade horizontal coordinate');xx.operation='MULTIPLY';t.links.new(sep.outputs['Y'],xx.inputs[0]);t.links.new(absn[0],xx.inputs[1])
    yy=_node(t,'ShaderNodeMath','South facade horizontal coordinate');yy.operation='MULTIPLY';t.links.new(sep.outputs['X'],yy.inputs[0]);t.links.new(absn[1],yy.inputs[1])
    horizontal=_node(t,'ShaderNodeMath','Actual facade horizontal coordinate');horizontal.operation='ADD';t.links.new(xx.outputs[0],horizontal.inputs[0]);t.links.new(yy.outputs[0],horizontal.inputs[1])
    openings=[];cells=[]
    for socket,scale,threshold,label in ((horizontal.outputs[0],.90,.31,'columns'),(sep.outputs['Z'],.88,.22,'floors')):
        mult=_node(t,'ShaderNodeMath','Window '+label+' pitch');mult.operation='MULTIPLY';mult.inputs[1].default_value=scale;t.links.new(socket,mult.inputs[0])
        fract=_node(t,'ShaderNodeMath','Window '+label+' fraction');fract.operation='FRACT';t.links.new(mult.outputs[0],fract.inputs[0])
        cell=_node(t,'ShaderNodeMath','Stable window '+label+' identity');cell.operation='FLOOR';t.links.new(mult.outputs[0],cell.inputs[0]);cells.append(cell.outputs[0])
        less=_node(t,'ShaderNodeMath','Window '+label+' opening');less.operation='LESS_THAN';less.inputs[1].default_value=threshold;t.links.new(fract.outputs[0],less.inputs[0]);openings.append(less.outputs[0])
    ident=_node(t,'ShaderNodeCombineXYZ','Stable native window cell');t.links.new(cells[0],ident.inputs[0]);t.links.new(cells[1],ident.inputs[1])
    occupancy=_node(t,'ShaderNodeTexWhiteNoise','Per-cell occupancy and color');occupancy.noise_dimensions='3D';t.links.new(ident.outputs[0],occupancy.inputs['Vector'])
    select=_node(t,'ShaderNodeMath','Sparse illuminated windows');select.operation='GREATER_THAN';select.inputs[1].default_value=.71;t.links.new(occupancy.outputs['Value'],select.inputs[0])
    opening=_node(t,'ShaderNodeMath','Facade window shape');opening.operation='MULTIPLY';t.links.new(openings[0],opening.inputs[0]);t.links.new(openings[1],opening.inputs[1])
    dots=_node(t,'ShaderNodeMath','Selected facade windows');dots.operation='MULTIPLY';t.links.new(opening.outputs[0],dots.inputs[0]);t.links.new(select.outputs[0],dots.inputs[1])
    wall=_node(t,'ShaderNodeMath','Exclude every horizontal rooftop');wall.operation='SUBTRACT';wall.inputs[0].default_value=1.;t.links.new(absn[2],wall.inputs[1])
    mask=_node(t,'ShaderNodeMath','Vertical facade light mask');mask.operation='MULTIPLY';t.links.new(dots.outputs[0],mask.inputs[0]);t.links.new(wall.outputs[0],mask.inputs[1])
    tint=_node(t,'ShaderNodeValToRGB','Restrained blue warm city lights');tint.color_ramp.elements[0].position=.35;tint.color_ramp.elements[0].color=linear_rgba('64798e');tint.color_ramp.elements[1].position=.85;tint.color_ramp.elements[1].color=linear_rgba('b4a48d');t.links.new(occupancy.outputs['Value'],tint.inputs[0])
    fill=_node(t,'ShaderNodeMixRGB','Windows on dark native city mass');fill.inputs[1].default_value=linear_rgba('171b34');t.links.new(mask.outputs[0],fill.inputs[0]);t.links.new(tint.outputs['Color'],fill.inputs[2])
    haze=_node(t,'ShaderNodeMapRange','City aerial depth');haze.clamp=True;haze.inputs['From Min'].default_value=-30;haze.inputs['From Max'].default_value=-420;haze.inputs['To Min'].default_value=0.;haze.inputs['To Max'].default_value=.45;t.links.new(sep.outputs['X'],haze.inputs['Value'])
    distant=_node(t,'ShaderNodeMixRGB','Blue distant building recession');distant.inputs[2].default_value=linear_rgba('354354');t.links.new(haze.outputs['Result'],distant.inputs[0]);t.links.new(fill.outputs[0],distant.inputs[1]);t.links.new(distant.outputs[0],emit.inputs['Color'])
    return mat

'''
s=s[:a]+func+s[b:]
s=s.replace("_paint('cloud blue','35485b',far=False),\n        _paint('cloud muted light','41546a',far=False),_paint('cloud lower wash','304359',far=False)","_soft_alpha_paint('cloud broad blue wash','495a6d',.35),\n        _soft_alpha_paint('cloud restrained upper wash','697283',.19),_soft_alpha_paint('cloud lower pigment','34485d',.35)")
# Structured broad connected washes replace the repeated small leaf-like spots.
a=s.index('        for patch in range(16):');b=s.index("    return b.object(collection,'OFFICE native night skyline and clouds')",a)
s=s[:a]+'''        washes=[(-190,72,160,37,.15),(-4,88,178,28,1.9),(167,66,126,32,3.2),
                (-85,13,92,39,2.1),(82,31,109,31,.7)]
        for patch,(u,v,rx,ry,phase) in enumerate(washes):
            points=[]
            for i in range(90):
                angle=i*2*math.pi/90
                edge=1+.09*math.sin(3*angle+phase)+.04*math.sin(7*angle-phase)
                points.append(cloud_point(u+rx*math.cos(angle)*edge,v+ry*math.sin(angle)*edge,1+patch*.05))
            b.face(points,3 if patch<3 else 4)
'''+s[b:]
p.write_text(s);print('patched city and cloud hierarchy')
