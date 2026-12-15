"""Native geometry and shader helpers; no image or raster input."""
import math,random,re
import bpy
from mathutils import Vector
from native import path_points,rgba,mix

INK='28233D'
def clamp(x,a=0,b=1):return max(a,min(b,x))
def lerp(a,b,t):return a+(b-a)*t
def ease(t):t=clamp(t);return t*t*(3-2*t)
def keyed(f,keys):
    if f<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:return lerp(x,y,(f-a)/(b-a))
    return keys[-1][1]

class Draw:
    """Small transform adapter for authored semantic paths, not pixels."""
    def __init__(self,c,x=0,y=0,sx=1,sy=None,angle=0):
        self.c=c;self.x=x;self.y=y;self.sx=sx;self.sy=sx if sy is None else sy;self.angle=angle
    def points(self,p):
        ca,sa=math.cos(self.angle),math.sin(self.angle)
        return [(self.x+x*self.sx*ca-y*self.sy*sa,self.y+x*self.sx*sa+y*self.sy*ca) for x,y in path_points(p)]
    def path(self,p,fill=None,stroke=INK,width=1,closed=True):
        return self.c.path(self.points(p),fill,stroke,width*(abs(self.sx)+abs(self.sy))/2,closed=closed)
    def line(self,p,color=INK,width=1):
        parts=re.findall(r'[Mm][^Mm]*',p) if isinstance(p,str) else [p]
        for s in parts:self.path(s,None,color,width,False)
    def ellipse(self,x,y,rx,ry,fill=None,stroke=None,width=1,angle=0,n=72):
        ca,sa=math.cos(angle),math.sin(angle)
        p=[]
        for i in range(n):
            a=math.tau*i/n;xx=rx*math.cos(a);yy=ry*math.sin(a)
            p.append((x+xx*ca-yy*sa,y+xx*sa+yy*ca))
        self.path(p,fill,stroke,width)

def arc(d,x,y,rx,ry,a,b,color,width=1,steps=60):
    d.line([(x+rx*math.cos(lerp(a,b,i/steps)),y+ry*math.sin(lerp(a,b,i/steps))) for i in range(steps+1)],color,width)

def chip(d,x,y,r,color,rng,stretch=1):
    n=rng.randrange(6,10)
    d.path([(x+math.cos(math.tau*i/n)*r*rng.uniform(.55,1)*stretch,y+math.sin(math.tau*i/n)*r*rng.uniform(.5,1)) for i in range(n)],color,None)

def gradient(d,top,bottom,bounds=(-300,-300,1260,840),steps=40):
    x,y,xx,yy=bounds
    for i in range(steps):
        a=lerp(y,yy,i/steps);b=lerp(y,yy,(i+1)/steps)
        d.path([(x,a),(xx,a),(xx,b+.2),(x,b+.2)],mix(top,bottom,i/(steps-1)),None)

def emission_socket(obj):
    nt=obj.data.materials[0].node_tree
    em=next(n for n in nt.nodes if n.type=='EMISSION')
    return nt,em,em.inputs['Color'].links[0].from_socket

def floor_illumination(obj):
    """Broad world-anchored floor light, cooler circular shoulder and edge falloff."""
    nt,em,base=emission_socket(obj);n=nt.nodes;l=nt.links
    co=n.new('ShaderNodeTexCoord');dist=n.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(450,-210,0)
    l.new(co.outputs['Object'],dist.inputs[0])
    r=n.new('ShaderNodeMapRange');r.clamp=True;r.inputs['From Min'].default_value=40;r.inputs['From Max'].default_value=570;r.inputs['To Min'].default_value=1;r.inputs['To Max'].default_value=0;l.new(dist.outputs['Value'],r.inputs['Value'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    stops=[(0,(.24,.24,.45,1)),(.27,(.59,.48,.54,1)),(.39,(.82,.73,.81,1)),(.52,(.92,.88,.94,1)),(.63,(1.10,.84,.72,1)),(1,(1.12,.94,.84,1))]
    for i,(v,c) in enumerate(stops):
        el=ramp.color_ramp.elements[0] if i==0 else ramp.color_ramp.elements.new(v);el.position=v;el.color=c
    l.new(r.outputs[0],ramp.inputs[0])
    mult=n.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.use_clamp=False;mult.inputs[0].default_value=1;l.new(base,mult.inputs[1]);l.new(ramp.outputs[0],mult.inputs[2]);l.new(mult.outputs[0],em.inputs['Color'])

def tint_object(obj,amount,color):
    """Tint opaque authored geometry; masking happens once in the compositor."""
    nt,em,base=emission_socket(obj);n=nt.nodes;l=nt.links
    col=n.new('ShaderNodeMixRGB');col.blend_type='MIX';col.inputs[0].default_value=amount;col.inputs[2].default_value=rgba(color)
    l.new(base,col.inputs[1]);l.new(col.outputs[0],em.inputs['Color'])

def screen_object(obj,camera,depth=100):
    """Exact screen projection for a native view drawing, with stable depth gaps.

    The world floor/wall stay fixed. Each authored mark has a distinct camera
    depth; X/Y compensate that depth under perspective, preserving the drawing.
    """
    if not obj.data.vertices:return
    zmin=min(v.co.z for v in obj.data.vertices)
    scale=camera.data.ortho_scale/960
    focal=960*camera.data.lens/camera.data.sensor_width
    for v in obj.data.vertices:
        x,y,z=v.co
        d=depth-(z-zmin)*32
        assert d>1,'Native view drawing spans camera near plane'
        k=d/focal if camera.data.type=='PERSP' else scale
        v.co=((x-480)*k,(y+270)*k,-d)
    obj.data.update();obj.matrix_world=camera.matrix_world.copy()

def project(camera,p):
    from bpy_extras.object_utils import world_to_camera_view
    v=world_to_camera_view(bpy.context.scene,camera,Vector(p))
    return (v.x*960,(1-v.y)*540)
