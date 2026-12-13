"""Deterministic pigment composition on the retained native floor strokes.

This is an isolated renderer experiment. Authoring curves, geometry, UVs,
camera, illumination and contact field remain fixed. Layer alpha is composed
in the floor's RGB shader rather than sampled through many transparent
surfaces. No images, raster masks or additional geometry are used.
"""
import math
import bpy

VERSION='V1_floor_mark_pigment_isolated_r10e_1'

DIAGONAL=[626.,337.,(614.,357.,604.,372.,596.,389.),(583.,413.,562.,446.,550.,466.),(545.,477.)]
FRONT_ARC=[210.,383.,(248.,411.,425.,448.,609.,456.),(765.,467.,889.,472.,1070.,466.)]
LONG_DIAGONAL=[-120.,443.,(148.,419.,376.,381.,574.,344.)]
UNDERLAY_DIVISIONS=[
    [-250.,348.,(311.,324.),(744.,334.),(1240.,351.)],
    [-250.,380.,(300.,338.),(711.,348.),(1240.,363.)],
    [-250.,454.,(233.,390.),(576.,344.),(812.,322.)],
    [299.,323.,(87.,353.),(-180.,396.)],
    [761.,322.,(893.,349.),(1093.,394.)],
]

def _point(a,b,c,d,t):
    q=1-t
    return tuple(q*q*q*a[i]+3*q*q*t*b[i]+3*q*t*t*c[i]+t*t*t*d[i] for i in range(2))

def polyline(path,tolerance=.06):
    points=[tuple(path[:2])]
    def flatten(a,b,c,d):
        chord=math.dist(a,d)
        cross=lambda p:abs((d[0]-a[0])*(p[1]-a[1])-(d[1]-a[1])*(p[0]-a[0]))/max(chord,1e-9)
        if max(cross(b),cross(c))<=tolerance:
            points.append(d);return
        ab=tuple((a[i]+b[i])*.5 for i in range(2));bc=tuple((b[i]+c[i])*.5 for i in range(2));cd=tuple((c[i]+d[i])*.5 for i in range(2))
        abc=tuple((ab[i]+bc[i])*.5 for i in range(2));bcd=tuple((bc[i]+cd[i])*.5 for i in range(2));m=tuple((abc[i]+bcd[i])*.5 for i in range(2))
        flatten(a,ab,abc,m);flatten(m,bcd,cd,d)
    for seg in path[2:]:
        if len(seg)==2: points.append(tuple(seg))
        else:flatten(points[-1],tuple(seg[:2]),tuple(seg[2:4]),tuple(seg[4:6]))
    return points

def _linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4

def make_group():
    name='GravityFloorMarkPigmentR10E'
    if name in bpy.data.node_groups:return bpy.data.node_groups[name]
    group=bpy.data.node_groups.new(name,'ShaderNodeTree')
    group.interface.new_socket(name='Ground',in_out='INPUT',socket_type='NodeSocketColor')
    group.interface.new_socket(name='Color',in_out='OUTPUT',socket_type='NodeSocketColor')
    n,l=group.nodes,group.links
    inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
    uv=n.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
    sep=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['UV'],sep.inputs[0]);x,y=sep.outputs['X'],sep.outputs['Y']
    def mathnode(op,*args):
        node=n.new('ShaderNodeMath');node.operation=op
        for i,v in enumerate(args):
            if isinstance(v,(float,int)):node.inputs[i].default_value=v
            else:l.new(v,node.inputs[i])
        return node.outputs[0]
    def line_distance(path):
        pts=polyline(path);minimum=None
        for a,b in zip(pts,pts[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1];den=dx*dx+dy*dy
            xx=mathnode('SUBTRACT',x,a[0]);yy=mathnode('SUBTRACT',y,a[1])
            t=mathnode('DIVIDE',mathnode('ADD',mathnode('MULTIPLY',xx,dx),mathnode('MULTIPLY',yy,dy)),den)
            t=mathnode('MINIMUM',mathnode('MAXIMUM',t,0.),1.)
            rx=mathnode('SUBTRACT',xx,mathnode('MULTIPLY',t,dx));ry=mathnode('SUBTRACT',yy,mathnode('MULTIPLY',t,dy))
            d2=mathnode('ADD',mathnode('MULTIPLY',rx,rx),mathnode('MULTIPLY',ry,ry))
            minimum=d2 if minimum is None else mathnode('MINIMUM',minimum,d2)
        return mathnode('SQRT',minimum)
    def ellipse_distance(cx,cy,a,b,angle):
        dx=mathnode('SUBTRACT',x,cx);dy=mathnode('SUBTRACT',y,cy);c,s=math.cos(angle),math.sin(angle)
        xx=mathnode('ADD',mathnode('MULTIPLY',dx,c),mathnode('MULTIPLY',dy,s))
        yy=mathnode('ADD',mathnode('MULTIPLY',dx,-s),mathnode('MULTIPLY',dy,c))
        xx=mathnode('ABSOLUTE',xx);yy=mathnode('ABSOLUTE',yy)
        theta=mathnode('ARCTAN2',mathnode('MULTIPLY',yy,a),mathnode('MULTIPLY',xx,b))
        # Solve the nearest ellipse point within the narrow existing ribbon.
        # The previous first-order implicit distance lost ~0.4 design pixels
        # near the high-curvature tips. No per-frame correction is involved.
        for _ in range(4):
            sn=mathnode('SINE',theta);cs=mathnode('COSINE',theta)
            first=mathnode('ADD',mathnode('MULTIPLY',mathnode('MULTIPLY',sn,cs),b*b-a*a),
                mathnode('SUBTRACT',mathnode('MULTIPLY',mathnode('MULTIPLY',xx,sn),a),mathnode('MULTIPLY',mathnode('MULTIPLY',yy,cs),b)))
            second=mathnode('ADD',mathnode('MULTIPLY',mathnode('SUBTRACT',mathnode('MULTIPLY',cs,cs),mathnode('MULTIPLY',sn,sn)),b*b-a*a),
                mathnode('ADD',mathnode('MULTIPLY',mathnode('MULTIPLY',xx,cs),a),mathnode('MULTIPLY',mathnode('MULTIPLY',yy,sn),b)))
            theta=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('SUBTRACT',theta,mathnode('DIVIDE',first,mathnode('MAXIMUM',second,1e-7))),0.),math.pi*.5)
        rx=mathnode('SUBTRACT',xx,mathnode('MULTIPLY',mathnode('COSINE',theta),a))
        ry=mathnode('SUBTRACT',yy,mathnode('MULTIPLY',mathnode('SINE',theta),b))
        return mathnode('SQRT',mathnode('ADD',mathnode('MULTIPLY',rx,rx),mathnode('MULTIPLY',ry,ry)))
    def ramp(socket,stops):
        node=n.new('ShaderNodeValToRGB');node.color_ramp.interpolation='LINEAR'
        for i,(pos,value) in enumerate(stops):
            e=node.color_ramp.elements[i] if i<2 else node.color_ramp.elements.new(pos)
            e.position=pos;e.color=(value,value,value,1.)
        l.new(socket,node.inputs[0]);return node.outputs['Color']
    def pigment(color,distance,width,alpha,under):
        # A quarter-design-pixel shoulder only regularizes the field boundary;
        # retained stroke mesh silhouettes provide actual camera antialiasing.
        profile=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('DIVIDE',mathnode('SUBTRACT',width*.5+.12,distance),.24),0.),1.)
        fac=mathnode('MULTIPLY',profile,alpha)
        node=n.new('ShaderNodeMixRGB');node.blend_type='MIX';l.new(fac,node.inputs[0]);l.new(under,node.inputs[1]);node.inputs[2].default_value=tuple(_linear(int(color[i:i+2],16)/255.) for i in (0,2,4))+(1.,)
        return node.outputs[0]
    diagonal=line_distance(DIAGONAL);front=line_distance(FRONT_ARC);long=line_distance(LONG_DIAGONAL)
    color=inp.outputs['Ground']
    # Retain the faint divisions underneath these opaque strips at crossings.
    # Their original geometry remains visible outside the primary marks.
    for path in UNDERLAY_DIVISIONS:
        color=pigment('a6b1cb',line_distance(path),.7,7/255.,color)
    t=mathnode('DIVIDE',mathnode('SUBTRACT',y,337.),143.)
    # Preserve the exact existing width/opacity family and paint order.
    for width,byte in [(8.,2),(6.,3),(4.4,4),(2.9,5),(1.5,5)]:
        a=ramp(t,[(0.,0.),(.24,byte/255.),(.68,byte/255.),(.86,3/255.),(1.,0.)])
        color=pigment('aebdda',diagonal,width,a,color)
        color=pigment('bbc7dd',front,width,byte/255.,color)
    for width,byte in [(5.5,2),(3.5,4),(1.7,5)]:color=pigment('a3b2ce',long,width,byte/255.,color)
    outer=ellipse_distance(638.,363.,286.,37.,.05)
    for width,byte in [(6.,2),(4.2,3),(2.5,4),(1.1,4)]:color=pigment('b5c1dc',outer,width,byte/255.,color)
    inner=ellipse_distance(642.,354.,107.,17.,.045)
    for width,byte in [(3.7,2),(2.1,3),(.8,4)]:color=pigment('b7b0c5',inner,width,byte/255.,color)
    l.new(color,out.inputs['Color'])
    group['gravity_version']=VERSION;group['reference_images']=0
    group['polyline_segment_counts']=[len(polyline(p))-1 for p in (DIAGONAL,FRONT_ARC,LONG_DIAGONAL)]
    return group

def apply(p, floor_fill, first_order, last_order):
    base=p._material(floor_fill)
    material=base.copy();material.name='GravityFloorMarksOpaquePigmentR10E'
    nodes,links=material.node_tree.nodes,material.node_tree.links
    emission=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    before=emission.inputs['Color'].links[0].from_socket
    links.remove(emission.inputs['Color'].links[0])
    pigment=nodes.new('ShaderNodeGroup');pigment.node_tree=make_group()
    links.new(before,pigment.inputs['Ground']);links.new(pigment.outputs['Color'],emission.inputs['Color'])
    output=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial')
    for link in list(output.inputs['Surface'].links):links.remove(link)
    links.new(emission.outputs[0],output.inputs['Surface'])
    material['gravity_floor_mark_pigment']=VERSION
    changed=[]
    for obj in p.collection.all_objects:
        if obj.type=='MESH' and first_order<int(obj.get('canvas_order',0))<=last_order:
            obj.data.materials.clear();obj.data.materials.append(material)
            obj['gravity_floor_mark_pigment']=VERSION;changed.append(obj.name)
    return {'version':VERSION,'objects':changed,'group_nodes':len(pigment.node_tree.nodes),'reference_images':0,'local_renders':0}
