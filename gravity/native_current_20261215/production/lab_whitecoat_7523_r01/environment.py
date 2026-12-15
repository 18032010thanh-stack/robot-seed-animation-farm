"""Native tiled laboratory observed in original F7523..7631.

Screen landmarks and native vector meshes reconstruct the authored illustration.
No file texture or original image is loaded into a Blender scene.
"""
import importlib.util,math,random
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('lab_native_painter',ROOT/'origin_home_r01/environment.py')
E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
INK='#282c3e'

def camera(frame,x,y):
    t=max(0,min(1,(frame-7523)/108));scale=1+.10*t
    return 480+(x-480)*scale-23*t,220+(y-220)*scale

class Painter:
    def __init__(self,p,frame,project=True):self.p=p;self.frame=frame;self.project=project
    def points(self,path):
        points=E.lib.path(path) if isinstance(path,str) else path
        return [camera(self.frame,x,y) for x,y in points] if self.project else points
    def shape(self,path,fill,z,stroke=INK,width=1.2,alpha=1):
        q=self.points(path)
        if fill:self.p.poly(q,fill,z,alpha=alpha)
        if stroke:self.p.stroke(q,stroke,width,z+.015,closed=True,alpha=alpha)
    def line(self,path,color,width,z,alpha=1):
        if isinstance(path,str) and path.count('M')>1:
            for part in path.split('M'):
                if part.strip():self.line('M'+part,color,width,z,alpha)
            return
        self.p.stroke(self.points(path),color,width,z,alpha=alpha)
    def ellipse(self,x,y,rx,ry,color,z,stroke=None,width=1,alpha=1,n=80):
        self.shape([(x+rx*math.cos(i*math.tau/n),y+ry*math.sin(i*math.tau/n)) for i in range(n)],color,z,stroke,width,alpha)

def color_gradient(p,color,stops,axis='Y',noise=.025):
    for key,ma in p.materials.items():
        if key[0]!=color:continue
        nt=ma.node_tree;n=nt.nodes;l=nt.links;em=next(v for v in n if v.type=='EMISSION')
        tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['Generated'],sep.inputs[0])
        ramp=n.new('ShaderNodeValToRGB')
        for i,(pos,hexcolor) in enumerate(stops):
            el=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(pos)
            el.position=pos;el.color=E.lib.rgba(hexcolor)
        l.new(sep.outputs[axis],ramp.inputs[0]);l.new(ramp.outputs[0],em.inputs['Color'])
        if noise:
            texnoise=n.new('ShaderNodeTexNoise');texnoise.inputs['Scale'].default_value=95;texnoise.inputs['Detail'].default_value=2;l.new(tex.outputs['Generated'],texnoise.inputs[0])
            remap=n.new('ShaderNodeMapRange');remap.inputs['To Min'].default_value=1-noise;remap.inputs['To Max'].default_value=1+noise;l.new(texnoise.outputs['Fac'],remap.inputs[0])
            mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;l.new(ramp.outputs[0],mul.inputs[1]);l.new(remap.outputs[0],mul.inputs[2]);l.new(mul.outputs[0],em.inputs[0])

def build(frame):
    p=E.Draw('LAB_NATIVE_ROOM');d=Painter(p,frame)
    d.shape([(-250,-150),(1250,-150),(1250,650),(-250,650)],'#40576c',-110,None)
    # Large upper panels sit above a narrow violet tiled-wall cap.
    for x in [-60,263,621,1033]:d.line([(x,-100),(x+3,91)],'#283c51',1.8,-109)
    d.line([(-200,44),(1100,13)],'#273d51',2.1,-108.9)
    d.shape([(-200,96),(1110,81),(1110,405),(-200,369)],'#4b6877',-105,None)
    d.line([(-150,96),(1100,82)],'#373b59',5,-104.9)
    d.line([(-150,98),(1100,85)],'#65758a',1.1,-104.8)
    # Mesh grout is continuous across the full visible wall, not a bitmap.
    for i in range(-10,61):
        x=i*21.4;d.line([(x,94-x*.013),(x-1.8,375+x*.026)],'#2e4659',1.15,-104.4)
        d.line([(x+1.1,94-x*.013),(x-.7,375+x*.026)],'#69818a',.45,-104.3,alpha=.45)
    for row in range(1,15):
        u=row/14;d.line([(-180,96*(1-u)+369*u),(1110,81*(1-u)+405*u)],'#2c4357',1.2,-104.4)
    rng=random.Random(7523)
    for i in range(135):
        x=rng.uniform(-150,1090);y=rng.uniform(100,386);h=rng.uniform(2,27);w=rng.uniform(.4,3)
        d.shape([(x,y),(x+w,y-2),(x+w*.7,y+h),(x-.5,y+h*.85)],rng.choice(['#263d50','#759093','#47636f']),-104.1,None,alpha=rng.uniform(.06,.18))
    # Floor: oblique grid and the visible stool/cable shadows.
    d.shape([(-250,369),(1200,407),(1200,680),(-250,680)],'#4a6571',-102,None)
    for x in range(-900,1800,104):
        d.line([(x,375+x*.026),(480+(x-480)*2.3,680)],'#2c4756',1.5,-101.8)
        d.line([(x+1.5,375+x*.026),(483+(x-480)*2.3,680)],'#738b91',.6,-101.7,alpha=.4)
    for y in [386,403,425,453,487,531,585,652]:d.line([(-250,y-11),(1200,y+17)],'#2a4555',1.4,-101.8)
    for i in range(30):
        x=rng.uniform(-200,1150);y=rng.uniform(382,620)
        d.shape([(x,y),(x+8,y-2),(x+18,y+1),(x+23,y+8),(x+13,y+6),(x+3,y+3)],'#273f52',-101.5,None,alpha=.25)
    d.shape('M254 537 L288 477 L492 480 L579 590 L267 590 Z','#1d2e4b',-100,None,alpha=.63)
    d.ellipse(192,479,69,22,'#1b304c',-99.9,alpha=.68)
    d.shape('M95 528 L142 483 L206 474 L189 540 Z','#1e304a',-99.8,None,alpha=.75)
    d.ellipse(99,511,74,34,'#222338',-55,n=100)
    d.shape([(25,512),(173,507),(172,570),(31,570)],'#222338',-54.9,None)
    # Three wall sockets and their distinct colored cables.
    d.shape([(654,150),(794,150),(794,204),(654,204)],'#4a4d70',-97,INK,1.5)
    for i,(x,col) in enumerate([(681,'#a08b4f'),(725,'#316499'),(768,'#a1a4c6')]):
        d.shape([(x-6,172),(x+6,172),(x+6,184),(x-6,184)],col,-96.8,INK,1.6)
        path=f'M{x} 183 C{x+2} 251 {x-2} 331 {x+13} 392 C{x+22} 443 853 487 1051 551'
        d.line(path,'#252840',6,-96.4+i*.1);d.line(path,['#9a7950','#484b7a','#777490'][i],3.1,-96.35+i*.1)
        d.line(path,'#8b8ca0',.6,-96.3+i*.1,alpha=.6)
    d.line('M862 241 L1010 244','#312c48',7,-96.1)
    d.line('M860 240 L1010 243','#535075',2.2,-96)
    for x in [889,931]:
        d.shape([(x-11,203),(x+10,204),(x+18,234),(x-1,235)],'#a8bcc5',-95.9,INK,1.1)
        d.shape([(x-11,203),(x-1,235),(x+18,234),(x+9,220)],'#6a889c',-95.8,None)
        d.line(f'M{x-7} 200 Q{x+4} 163 {x+14} 202 Q{x+19} 248 {x+13} 293','#40344f',3.6,-95.5)
        d.shape([(x-12,197),(x+12,198),(x+12,204),(x-12,203)],'#7c6557',-95.3,INK,.9)
        for j in range(7):d.line([(x-10+j*3,198),(x-10+j*3,203)],'#b59a62',.7,-95.2)
    p.flush()
    color_gradient(p,'#4b6877',[(0,'#718f93'),(.14,'#557885'),(.43,'#3b566a'),(.52,'#334d62'),(1,'#425d70')])
    color_gradient(p,'#4a6571',[(0,'#33495e'),(1,'#5c7b83')],noise=.04)
    E.material_grain(p,['#40576c','#4a4d70'],110,.025)
    return p.objects
