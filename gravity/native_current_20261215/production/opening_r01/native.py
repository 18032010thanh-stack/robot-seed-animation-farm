"""Native Blender illustration primitives. No image inputs or raster conversion.

Authored coordinates use a 960 x 540 design plane, rendered at 1920 x 1080.
Curves are sampled into native mesh surfaces and ink ribbons. Geometry is batched
per collection, rather than creating an object for every mark or window.
"""
import math
import re
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

PALETTE = {
    'ink':'211C29', 'fine':'54464F', 'suit':'F2F0E8',
    'lavender':'ABA5C2', 'deep':'625568', 'gold':'D5A136',
    'gold_light':'FFE084', 'gold_dark':'79531E',
    'cape':'C18827', 'cape_dark':'4D341A',
    'skin':'E9C69D', 'skin_shadow':'7B5E6C', 'hair':'DEDCC3',
}

def linear(v):
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4

def rgba(c):
    if isinstance(c, str):
        c = PALETTE.get(c,c).lstrip('#')
        return tuple(linear(int(c[i:i+2],16)/255) for i in (0,2,4)) + (1,)
    c=tuple(c)
    return c if len(c)==4 else c+(1,)

def mix(a,b,t):
    a,b=rgba(a),rgba(b)
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def path_points(s, steps=12):
    if not isinstance(s, str):
        return [tuple(p) for p in s]
    tokens = re.findall(r'[MLCQZmlcqz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?',s)
    pts=[]; i=0; p=(0,0); cmd='M'; start=None
    while i<len(tokens):
        if tokens[i].isalpha():
            cmd=tokens[i].upper(); i+=1
        if cmd=='Z':
            break
        n={'M':2,'L':2,'C':6,'Q':4}[cmd]
        v=list(map(float,tokens[i:i+n])); i+=n
        if cmd in ('M','L'):
            p=(v[0],v[1]); pts.append(p)
            if start is None: start=p
            if cmd=='M': cmd='L'
        elif cmd=='C':
            p0=p; p1=v[0:2]; p2=v[2:4]; p3=v[4:6]
            for j in range(1,steps+1):
                t=j/steps; u=1-t
                pts.append(tuple(u*u*u*p0[k]+3*u*u*t*p1[k]+3*u*t*t*p2[k]+t*t*t*p3[k] for k in (0,1)))
            p=tuple(p3)
        elif cmd=='Q':
            p0=p; p1=v[:2]; p2=v[2:]
            for j in range(1,steps+1):
                t=j/steps; u=1-t
                pts.append(tuple(u*u*p0[k]+2*u*t*p1[k]+t*t*p2[k] for k in (0,1)))
            p=tuple(p2)
    if len(pts)>1 and math.dist(pts[0],pts[-1])<1e-6: pts.pop()
    return pts

def affine(points, matrix=None):
    if matrix is None: return points
    a,b,c,d,tx,ty=matrix
    return [(a*x+b*y+tx,c*x+d*y+ty) for x,y in points]

def transform_between(src,dst):
    from mathutils import Matrix
    m=Matrix([[x,y,1] for x,y in src]).inverted()
    u=m @ Vector([x for x,y in dst]); v=m @ Vector([y for x,y in dst])
    return (u[0],u[1],v[0],v[1],u[2],v[2])

class Canvas:
    def __init__(self,name,collection,z=0,pigment=.0):
        self.name=name; self.collection=collection; self.base=z; self.z=0
        self.verts=[]; self.faces=[]; self.colors=[]; self.matrix=None
        self.pigment=pigment; self.path_count=0

    def polygon(self, pts, color, z=None):
        pts=affine(list(pts),self.matrix)
        if len(pts)<3:return
        z=self.base+self.z if z is None else z
        vs=[Vector((x,-y,z)) for x,y in pts]
        tris=tessellate_polygon([vs])
        if not tris:return
        base=len(self.verts)
        self.verts.extend(vs)
        index={id(v):base+i for i,v in enumerate(vs)}
        # mathutils returns the original vector identities in normal operation.
        for tri in tris:
            ids=[]
            for v in tri:
                if isinstance(v,int):ids.append(base+v)
                else:ids.append(index[id(v)] if id(v) in index else base+min(range(len(vs)),key=lambda i:(vs[i]-v).length_squared))
            self.faces.append(ids); self.colors.append(rgba(color))

    def quad(self,pts,color):
        self.polygon(pts,color)

    def stroke(self,pts,color='ink',width=2,closed=False):
        pts=affine(list(pts),self.matrix)
        if len(pts)<2:return
        # Width is in screen design pixels; broad contour strokes remain steady.
        z=self.base+self.z+.00004
        n=len(pts); offset=[]
        for i,(x,y) in enumerate(pts):
            before=pts[(i-1)%n] if i>0 or closed else pts[i]
            after=pts[(i+1)%n] if i+1<n or closed else pts[i]
            dx=after[0]-before[0];dy=after[1]-before[1]
            l=math.hypot(dx,dy) or 1
            offset.append((-dy/l*width/2,dx/l*width/2))
        base=len(self.verts)
        for (x,y),(nx,ny) in zip(pts,offset):
            self.verts.extend([(x+nx,-y-ny,z),(x-nx,-y+ny,z)])
        for i in range(n if closed else n-1):
            j=(i+1)%n
            self.faces.append((base+2*i,base+2*j,base+2*j+1,base+2*i+1))
            self.colors.append(rgba(color))

    def path(self,s,fill=None,stroke='ink',width=2,steps=12,closed=True):
        self.z+=.00012;self.path_count+=1
        pts=path_points(s,steps)
        if fill is not None:self.polygon(pts,fill)
        if stroke is not None and width>0:self.stroke(pts,stroke,width,closed)
        return pts

    def line(self,s,color='fine',width=.8,steps=12):
        return self.path(s,None,color,width,steps,False)

    def ellipse(self,cx,cy,rx,ry,fill=None,stroke=None,width=1,angle=0,n=72):
        ca,sa=math.cos(angle),math.sin(angle)
        pts=[]
        for j in range(n):
            u=2*math.pi*j/n
            x,y=rx*math.cos(u),ry*math.sin(u)
            pts.append((cx+x*ca-y*sa,cy+x*sa+y*ca))
        return self.path(pts,fill,stroke,width)

    def mesh(self):
        mesh=bpy.data.meshes.new(self.name+'_native_mesh')
        mesh.from_pydata(self.verts,[],self.faces);mesh.update()
        ca=mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
        values=[]
        for poly,c in zip(mesh.polygons,self.colors):
            values.extend(c*len(poly.loop_indices))
        ca.data.foreach_set('color',values)
        mat=bpy.data.materials.new(self.name+'_native_pigment');mat.use_nodes=True
        nt=mat.node_tree;nt.nodes.clear()
        attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Pigment'
        out=nt.nodes.new('ShaderNodeOutputMaterial')
        emission=nt.nodes.new('ShaderNodeEmission');emission.inputs['Strength'].default_value=1
        if self.pigment:
            tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=.085
            tex.inputs['Detail'].default_value=3.0;tex.inputs['Roughness'].default_value=.7
            coord=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coord.outputs['Object'],tex.inputs['Vector'])
            ramp=nt.nodes.new('ShaderNodeMapRange')
            ramp.inputs['To Min'].default_value=1-self.pigment
            ramp.inputs['To Max'].default_value=1+self.pigment*.25
            nt.links.new(tex.outputs['Fac'],ramp.inputs['Value'])
            mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
            nt.links.new(attr.outputs['Color'],mult.inputs[1]);nt.links.new(ramp.outputs['Result'],mult.inputs[2])
            nt.links.new(mult.outputs[0],emission.inputs['Color'])
        else:nt.links.new(attr.outputs['Color'],emission.inputs['Color'])
        nt.links.new(emission.outputs[0],out.inputs[0]);mesh.materials.append(mat)
        obj=bpy.data.objects.new(self.name,mesh);self.collection.objects.link(obj)
        obj['native_authored_paths']=self.path_count
        obj['no_image_inputs']=True
        return obj

def new_collection(name):
    c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c

def initialize_scene(frame=0,resolution=100,samples=16):
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name!='Collection':bpy.data.collections.remove(c)
    # A continuous sequence reuses the same small scene, with no orphan buildup.
    for datablocks in (bpy.data.meshes,bpy.data.materials,bpy.data.cameras):
        for block in list(datablocks):
            if block.users==0:datablocks.remove(block)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=1;scene.cycles.diffuse_bounces=0;scene.cycles.glossy_bounces=0
    scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.resolution_percentage=resolution;scene.render.fps=30
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.frame_start=0;scene.frame_end=59;scene.frame_set(frame)
    camera=bpy.data.cameras.new('OPENING_DESIGN_CAMERA');obj=bpy.data.objects.new('OPENING_DESIGN_CAMERA',camera)
    scene.collection.objects.link(obj);obj.location=(480,-270,100)
    camera.type='ORTHO';camera.ortho_scale=960;camera.lens=50;camera.clip_end=500
    scene.camera=obj
    scene.world.color=(0,0,0)
    scene['global_source_frame']=frame
    scene['production_method']='Manually authored native contour geometry; procedural native city; no image textures'
    scene['quality_status']='CANDIDATE_NOT_FINAL'
    return scene

def compositor(scene,bg_collection,fg_collection,frame,background_blur=True):
    while len(scene.view_layers)>1:scene.view_layers.remove(scene.view_layers[-1])
    bg=scene.view_layers[0];bg.name='ENVIRONMENT'
    fg=scene.view_layers.new('CHARACTERS')
    bg.layer_collection.children[fg_collection.name].exclude=True
    fg.layer_collection.children[bg_collection.name].exclude=True
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear()
    bg_node=nt.nodes.new('CompositorNodeRLayers');bg_node.layer=bg.name
    fg_node=nt.nodes.new('CompositorNodeRLayers');fg_node.layer=fg.name
    output=bg_node.outputs['Image']
    if background_blur:
        blur=nt.nodes.new('CompositorNodeDBlur');blur.iterations=5
        blur.distance=(.018+.018*math.exp(-((frame-13)/5)**2)) if frame<48 else (.012 if frame<51 else .004)
        blur.angle=-.9 if frame<20 else .85
        blur.zoom=.018 if frame<50 else 0
        blur.center_x=.5;blur.center_y=.5
        nt.links.new(output,blur.inputs['Image']);output=blur.outputs['Image']
    over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1
    nt.links.new(output,over.inputs[1]);nt.links.new(fg_node.outputs['Image'],over.inputs[2])
    glow=nt.nodes.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='MEDIUM'
    glow.threshold=1;glow.size=7;glow.mix=0
    nt.links.new(over.outputs[0],glow.inputs[0])
    comp=nt.nodes.new('CompositorNodeComposite');nt.links.new(glow.outputs[0],comp.inputs[0])

def halo(canvas,cx,cy,rx,ry,angle,width=1.4):
    # Nested geometry gives a soft colored skirt; native compositor provides bloom.
    for w,c in ((width+5,'A88C3F'),(width+2.5,'E9C267'),(width,(2.7,1.93,.54,1))):
        canvas.ellipse(cx,cy,rx,ry,None,c,w,angle)
