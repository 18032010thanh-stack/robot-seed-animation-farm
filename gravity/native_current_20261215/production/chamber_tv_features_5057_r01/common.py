"""Native TV plate utilities; no image input, no external font dependency."""
import math
import bpy
from native import Canvas,rgba,path_points,mix
from support import Draw,keyed,gradient,clamp

INK='303046'
GLOWS=[]

def rounded_line(d,p,c=INK,w=1):
    ps=path_points(p);d.line(ps,c,w)
    for x,y in (ps[0],ps[-1]):d.ellipse(x,y,w/2,w/2,c,None,n=16)

def subdraw(d,x=0,y=0,scale=1,angle=0):
    ca,sa=math.cos(d.angle),math.sin(d.angle)
    return Draw(d.c,d.x+x*d.sx*ca-y*d.sy*sa,d.y+x*d.sx*sa+y*d.sy*ca,d.sx*scale,d.sy*scale,d.angle+angle)

def transparent(obj,alpha):
    if alpha>=.999:return
    mat=obj.data.materials[0];nt=mat.node_tree;n,l=nt.nodes,nt.links
    out=next(q for q in n if q.type=='OUTPUT_MATERIAL');em=out.inputs['Surface'].links[0].from_socket
    trans=n.new('ShaderNodeBsdfTransparent');m=n.new('ShaderNodeMixShader');m.inputs[0].default_value=alpha
    l.new(trans.outputs[0],m.inputs[1]);l.new(em,m.inputs[2]);l.new(m.outputs[0],out.inputs[0])

def native_text(collection,text,x,y,size,color='17243D',width=None,scale=1,offset=0,z=80,name='NATIVE_TV_TEXT'):
    cv=bpy.data.curves.new(name,'FONT');cv.body=text;cv.size=size;cv.offset=offset;cv.extrude=0;cv.resolution_u=8
    ob=bpy.data.objects.new(name,cv);collection.objects.link(ob);ob.location=(x,-y,z)
    mat=bpy.data.materials.new(name+'_ink');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=rgba(color);o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);cv.materials.append(mat)
    bpy.context.view_layer.update();sx=width/ob.dimensions.x if width and ob.dimensions.x else scale;ob.scale=(sx,scale,1)
    ob['font_provenance']='Blender built-in Bfont, no external font file';return ob

def logo(d,collection,tx=0,ty=0,scale=1):
    p=subdraw(d,tx,ty,scale)
    p.path('M44 22 L145 22 Q163 22 163 40 Q163 58 145 58 L44 58 Q26 58 26 40 Q26 22 44 22 Z','536F8C',None)
    p.ellipse(44,40,16,16,'334A62','DBE4EA',1.3)
    p.path('M30 43 L58 43 Q55 54 44 55 Q33 54 30 43 Z','45918B',None)
    p.ellipse(49,35,2.4,2.4,'D6E1E5',None,n=20)
    # Text uses native curves; positions compose the same affine plate transform.
    x,y=p.points([(68,46)])[0]
    native_text(collection,'PANORA',x,y,18,'DDE4E8',width=84*abs(p.sx),scale=abs(p.sy),offset=.30,z=82)

def lowerthird(d,collection,f,first,name,x=60,y=435,tx=0,ty=0,scale=1):
    if f<first:return
    p=subdraw(d,tx,ty,scale);w=keyed(f,[(first,135),(first+1,245),(first+2,345),(first+3,420)])
    p.path([(x,y),(x+w,y),(x+w,y+37),(x,y+37)],'E8EFF0',None)
    p.path([(x-6,y),(x,y),(x,y+55),(x-6,y+55)],'16243A',None)
    p.path([(x,y+37),(x+min(w,258),y+37),(x+min(w,258),y+55),(x,y+55)],'101D35',None)
    if f>=first+3:
        xx,yy=p.points([(x+14,y+27)])[0];native_text(collection,'THE UNDEFEATED FOUR',xx,yy,24,'17243D',width=390*abs(p.sx),scale=abs(p.sy),offset=.70,z=84)
    xx,yy=p.points([(x+8,y+51)])[0];native_text(collection,name,xx,yy,15,'D7DEE6',width=None,scale=abs(p.sy),offset=.05,z=84)

def star(d,x,y,r,points=4,color=(3.5,3.3,5.0,1),width=.5):
    if isinstance(color,tuple) and max(color[:3])>2:
        xx,yy=d.points([(x,y)])[0];GLOWS.append((xx,yy,r*abs(d.sx)))
    ps=[]
    for i in range(points*2):
        a=-math.pi/2+math.pi*i/points;k=r if i%2==0 else r*.25
        ps.append((x+k*math.cos(a),y+k*math.sin(a)))
    d.path(ps,color,'9A89BD',width)

def apply_tv_materials():
    """World-coordinate scanline/vignette math stays consistent on every mesh."""
    for mat in bpy.data.materials:
        if not mat.use_nodes or mat.get('native_tv_filter'):continue
        nt=mat.node_tree;n,l=nt.nodes,nt.links
        for em in [v for v in n if v.type=='EMISSION']:
            if not em.inputs['Color'].is_linked:
                rgb=n.new('ShaderNodeRGB');rgb.outputs[0].default_value=em.inputs['Color'].default_value;base=rgb.outputs[0]
            else:base=em.inputs['Color'].links[0].from_socket
            co=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(co.outputs['Position'],sep.inputs[0])
            def m(op,a,b=None):
                q=n.new('ShaderNodeMath');q.operation=op
                if isinstance(a,(int,float)):q.inputs[0].default_value=a
                else:l.new(a,q.inputs[0])
                if b is not None:
                    if isinstance(b,(int,float)):q.inputs[1].default_value=b
                    else:l.new(b,q.inputs[1])
                return q.outputs[0]
            xx=m('DIVIDE',m('SUBTRACT',sep.outputs['X'],480),550);yy=m('DIVIDE',m('ADD',sep.outputs['Y'],270),400)
            vig=m('SUBTRACT',.98,m('ADD',m('MULTIPLY',m('MULTIPLY',xx,xx),.13),m('MULTIPLY',m('MULTIPLY',yy,yy),.14)))
            scan=m('MULTIPLY',m('SINE',m('MULTIPLY',sep.outputs['Y'],math.pi*1.45)),.017)
            factor=m('ADD',vig,scan);mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;l.new(base,mul.inputs[1]);l.new(factor,mul.inputs[2]);l.new(mul.outputs[0],em.inputs['Color'])
        mat['native_tv_filter']=True

def cloud(d,x,y,s=1):
    p=subdraw(d,x,y,s);p.path('M-55 8 Q-43 1 -32 -4 Q-20 -10 -6 -6 Q8 -18 25 -14 Q43 -10 62 3 Q74 10 45 11 L-38 12 Q-64 12 -55 8 Z','E7EEF5',None)

def building(d,x,y,w,h,cols=6,rows=7):
    d.path([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'A3B3D0','63749C',1)
    d.path([(x,y),(x+14,y-7),(x+w+14,y-7),(x+w,y)],'C0CDE1','63749C',1)
    d.path([(x+w,y),(x+w+14,y-7),(x+w+14,y+h-8),(x+w,y+h)],'8498BD','63749C',1)
    for j in range(rows):
        for i in range(cols):
            xx=x+7+(w-13)*i/cols;yy=y+8+(h-13)*j/rows;ww=(w-16)/cols*.58;hh=(h-16)/rows*.50
            d.path([(xx,yy),(xx+ww,yy),(xx+ww,yy+hh),(xx,yy+hh)],'91A8CC','7186AF',.6)



def render_glows(collection):
    """Analytic soft light fields over native stars, without raster masks."""
    for i,(x,y,r) in enumerate(GLOWS):
        radius=max(18,r*4.3)
        mesh=bpy.data.meshes.new('TV_STAR_GLOW_NATIVE_MESH');mesh.from_pydata([(x-radius,-y-radius,36),(x+radius,-y-radius,36),(x+radius,-y+radius,36),(x-radius,-y+radius,36)],[],[(0,1,2,3)]);mesh.update()
        ob=bpy.data.objects.new('TV_STAR_GLOW_NATIVE_'+str(i),mesh);collection.objects.link(ob)
        ma=bpy.data.materials.new('TV_STAR_ANALYTIC_GLOW_'+str(i));ma.use_nodes=True;n=ma.node_tree.nodes;l=ma.node_tree.links;n.clear()
        co=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(co.outputs['Generated'],sep.inputs[0])
        def mathnode(op,a,b=None):
            q=n.new('ShaderNodeMath');q.operation=op
            if isinstance(a,(float,int)):q.inputs[0].default_value=a
            else:l.new(a,q.inputs[0])
            if b is not None:
                if isinstance(b,(float,int)):q.inputs[1].default_value=b
                else:l.new(b,q.inputs[1])
            return q.outputs[0]
        dx=mathnode('SUBTRACT',sep.outputs['X'],.5);dy=mathnode('SUBTRACT',sep.outputs['Y'],.5)
        dist=mathnode('ADD',mathnode('MULTIPLY',dx,dx),mathnode('MULTIPLY',dy,dy));fac=mathnode('MULTIPLY',mathnode('EXPONENT',mathnode('MULTIPLY',dist,-30)),.57)
        em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.60,.39,1.15,1);em.inputs[1].default_value=1.3
        tr=n.new('ShaderNodeBsdfTransparent');mi=n.new('ShaderNodeMixShader');l.new(fac,mi.inputs[0]);l.new(tr.outputs[0],mi.inputs[1]);l.new(em.outputs[0],mi.inputs[2]);o=n.new('ShaderNodeOutputMaterial');l.new(mi.outputs[0],o.inputs[0]);mesh.materials.append(ma)
        ob['native_analytic_light_field']=True

def clip_objects_x(objects,left,right):
    """A native world-coordinate aperture for sliding television plates."""
    cache={}
    for ob in objects:
        if ob.type not in ('MESH','CURVE','FONT'):continue
        for slot in ob.material_slots:
            old=slot.material
            if not old or not old.use_nodes:continue
            if old.name in cache:slot.material=cache[old.name];continue
            ma=old.copy();ma.name=old.name+'_native_slide_aperture';n=ma.node_tree.nodes;l=ma.node_tree.links
            out=next(q for q in n if q.type=='OUTPUT_MATERIAL');original=out.inputs['Surface'].links[0].from_socket
            co=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(co.outputs['Position'],sep.inputs[0])
            lo=n.new('ShaderNodeMath');lo.operation='GREATER_THAN';lo.inputs[1].default_value=left-.0001;l.new(sep.outputs['X'],lo.inputs[0])
            hi=n.new('ShaderNodeMath');hi.operation='LESS_THAN';hi.inputs[1].default_value=right+.0001;l.new(sep.outputs['X'],hi.inputs[0])
            both=n.new('ShaderNodeMath');both.operation='MULTIPLY';l.new(lo.outputs[0],both.inputs[0]);l.new(hi.outputs[0],both.inputs[1])
            tr=n.new('ShaderNodeBsdfTransparent');mi=n.new('ShaderNodeMixShader');l.new(both.outputs[0],mi.inputs[0]);l.new(tr.outputs[0],mi.inputs[1]);l.new(original,mi.inputs[2]);l.new(mi.outputs[0],out.inputs['Surface']);slot.material=ma;cache[old.name]=ma
