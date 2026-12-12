"""Authored vector contours -> native Blender meshes/materials, never raster art.

Canvas units are x-right/y-down; Blender coordinates are (x, -y, depth).
Use a camera looking down -Z, centred at (480, -270), with a 960-wide
orthographic view for a 1920 x 1080 frame. Call finalize() after drawing.

This deliberately implements only the vector subset needed by the reference
poses. Raster surfaces, compound fill holes, and clipped FONT objects raise an
explicit error. Self-intersections use native constrained triangulation and the
nonzero winding rule. No custom RenderEngine is registered.
"""
import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from math import sin, cos, pi

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

TAU = 2 * math.pi
EPS = 1e-8
ink = '171329'


class cairo:
    """Only the font-enumeration constants consumed by authored contour helpers.

    This is not a Cairo renderer; all drawing below emits Blender geometry.
    """
    FONT_SLANT_NORMAL=0
    FONT_WEIGHT_NORMAL=0
    FONT_WEIGHT_BOLD=1


class UnsupportedVectorOperation(RuntimeError):
    pass


def rgba(color):
    if isinstance(color, str):
        raw = bytes.fromhex(color.lstrip('#'))
        if len(raw) not in (3, 4):
            raise ValueError('Colors require RRGGBB or RRGGBBAA')
        return tuple(v / 255 for v in raw) + ((1.0,) if len(raw) == 3 else ())
    value = tuple(float(x) for x in color)
    if len(value) == 3:
        value += (1.0,)
    if len(value) != 4:
        raise ValueError('Color requires three or four components')
    return value


def _linear(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def _lc(color):
    c = rgba(color)
    return (*(_linear(x) for x in c[:3]), c[3])


def _cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def _clean(points):
    out = []
    for p in points:
        p = (float(p[0]), float(p[1]))
        if not out or math.dist(out[-1], p) > EPS:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) <= EPS:
        out.pop()
    return out


def _area(p):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))*.5


def _triangles(points, check=True):
    p = _clean(points)
    if len(p) < 3:
        return []
    intersects=False
    if check:
        for i, (a,b) in enumerate(zip(p,p[1:]+p[:1])):
            for j in range(i+2,len(p)):
                if i == 0 and j == len(p)-1:
                    continue
                c,d = p[j],p[(j+1)%len(p)]
                if _cross(a,b,c)*_cross(a,b,d) < -EPS and _cross(c,d,a)*_cross(c,d,b) < -EPS:
                    intersects=True;break
            if intersects:break
    if intersects:
        verts,edges,faces,*unused=delaunay_2d_cdt(
            [Vector(v) for v in p],[(i,(i+1)%len(p)) for i in range(len(p))],[],0,1e-6,False)
        def winding(point):
            number=0
            for a,b in zip(p,p[1:]+p[:1]):
                if a[1]<=point[1]<b[1] and _cross(a,b,point)>0:number+=1
                elif b[1]<=point[1]<a[1] and _cross(a,b,point)<0:number-=1
            return number
        result=[]
        for face in faces:
            if len(face)!=3:raise RuntimeError('Native constrained triangulation returned a non-triangle')
            tri=tuple((verts[i].x,verts[i].y) for i in face)
            centre=(sum(v[0] for v in tri)/3,sum(v[1] for v in tri)/3)
            if winding(centre)!=0:result.append(tri)
        return result
    if abs(_area(p))<EPS:return []
    vectors = [Vector((x,y,0)) for x,y in p]
    # The available mathutils build returns flattened input indices; other
    # Blender builds return Vector references. Resolve both documented shapes.
    return [tuple(p[v] if isinstance(v,int) else (v.x,v.y) for v in tri)
            for tri in tessellate_polygon([vectors])]


def _inside(point, polygon):
    x,y=point; yes=False
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        if (a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            yes=not yes
    return yes


def _clip_convex(subject, clip):
    """Sutherland-Hodgman; clip is a triangle, arbitrary winding."""
    output=list(subject); orientation=1 if _area(list(clip))>0 else -1
    for a,b in zip(clip,clip[1:]+clip[:1]):
        old=output; output=[]
        if not old:
            break
        previous=old[-1]; dp=orientation*_cross(a,b,previous)
        for current in old:
            dc=orientation*_cross(a,b,current)
            if (dc>=-EPS)!=(dp>=-EPS):
                den=dp-dc
                if abs(den)>EPS:
                    t=dp/den
                    output.append((previous[0]+t*(current[0]-previous[0]),previous[1]+t*(current[1]-previous[1])))
            if dc>=-EPS:
                output.append(current)
            previous,dp=current,dc
    return _clean(output)


def _bounds(poly):
    return min(x for x,y in poly),min(y for x,y in poly),max(x for x,y in poly),max(y for x,y in poly)


def _overlap(a,b):
    return not (a[2]<b[0]-EPS or a[0]>b[2]+EPS or a[3]<b[1]-EPS or a[1]>b[3]+EPS)


def _clipped(triangles, clips):
    polygons=[list(t) for t in triangles]
    for mask in clips:
        new=[]; masks=[(t,_bounds(t)) for t in mask]
        for p in polygons:
            bb=_bounds(p)
            for t,tb in masks:
                if _overlap(bb,tb):
                    q=_clip_convex(p,t)
                    if len(q)>=3 and abs(_area(q))>EPS:
                        new.append(q)
        polygons=new
    return [tuple((p[0],p[i],p[i+1])) for p in polygons for i in range(1,len(p)-1)]


def _affine_point(m,p):
    a,b,c,d,e,f=m; x,y=p
    return a*x+c*y+e,b*x+d*y+f


def _inverse(m):
    a,b,c,d,e,f=m; det=a*d-b*c
    if abs(det)<EPS:
        raise ValueError('Singular vector transform')
    return d/det,-b/det,-c/det,a/det,(c*f-d*e)/det,(b*e-a*f)/det


def _multiply(m,n):
    a,b,c,d,e,f=m;g,h,i,j,k,l=n
    return a*g+c*h,b*g+d*h,a*i+c*j,b*i+d*j,a*k+c*l+e,b*k+d*l+f


@dataclass(frozen=True)
class Gradient:
    xy: tuple
    stops: tuple


@dataclass
class _Group:
    items: list = field(default_factory=list)
    opacity: float = 1.0


class VectorContext:
    def __init__(self,pad):
        self.pad=pad; self.matrix=(1,0,0,1,0,0); self.clips=[]
        self.source=ink; self.width=2.; self.font_size=12.; self.font_family='DejaVu Sans'; self.font_bold=False
        self._stack=[]; self._paths=[]; self._current=None; self._text=None; self._pen=None

    def save(self):
        self._stack.append((self.matrix,self.clips[:],self.source,self.width,self.font_size,self.font_family,self.font_bold))

    def restore(self):
        if not self._stack:
            raise RuntimeError('Unbalanced vector restore')
        self.matrix,self.clips,self.source,self.width,self.font_size,self.font_family,self.font_bold=self._stack.pop()

    def translate(self,x,y): self.matrix=_multiply(self.matrix,(1,0,0,1,x,y))
    def rotate(self,r):
        c,s=math.cos(r),math.sin(r);self.matrix=_multiply(self.matrix,(c,s,-s,c,0,0))
    def scale(self,x,y): self.matrix=_multiply(self.matrix,(x,0,0,y,0,0))

    def new_path(self): self._paths=[];self._current=None;self._text=None;self._pen=None
    def move_to(self,x,y):
        p=_affine_point(self.matrix,(x,y));self._current={'points':[p],'closed':False};self._paths.append(self._current);self._pen=p
    def line_to(self,x,y):
        if self._current is None:
            self.move_to(x,y);return
        p=_affine_point(self.matrix,(x,y));self._current['points'].append(p);self._pen=p
    def close_path(self):
        if self._current is not None:
            self._current['closed']=True;self._pen=self._current['points'][0]

    def curve_to(self,x1,y1,x2,y2,x3,y3):
        if self._pen is None:
            raise ValueError('curve_to requires move_to')
        a=self._pen;b=_affine_point(self.matrix,(x1,y1));c=_affine_point(self.matrix,(x2,y2));d=_affine_point(self.matrix,(x3,y3))
        def flatten(a,b,c,d,depth=0):
            chord=math.dist(a,d)
            distance=max(abs(_cross(a,d,b)),abs(_cross(a,d,c)))/max(chord,EPS)
            if (distance<=self.pad.tolerance and math.dist(a,b)+math.dist(b,c)+math.dist(c,d)-chord<=self.pad.tolerance*2) or depth>=14:
                self._current['points'].append(d);return
            ab=tuple((x+y)/2 for x,y in zip(a,b));bc=tuple((x+y)/2 for x,y in zip(b,c));cd=tuple((x+y)/2 for x,y in zip(c,d))
            abc=tuple((x+y)/2 for x,y in zip(ab,bc));bcd=tuple((x+y)/2 for x,y in zip(bc,cd));mid=tuple((x+y)/2 for x,y in zip(abc,bcd))
            flatten(a,ab,abc,mid,depth+1);flatten(mid,bcd,cd,d,depth+1)
        flatten(a,b,c,d);self._pen=d

    def arc(self,x,y,r,a,b):
        while b<a:b+=TAU
        self._arc(x,y,r,a,b)
    def arc_negative(self,x,y,r,a,b):
        while b>a:b-=TAU
        self._arc(x,y,r,a,b)
    def _arc(self,x,y,r,a,b):
        if r<0: raise ValueError('Negative arc radius')
        m=self.matrix;scale=max(math.hypot(m[0],m[1]),math.hypot(m[2],m[3]))
        step=2*math.acos(max(-1,min(1,1-self.pad.tolerance/max(r*scale,self.pad.tolerance))))
        n=max(4,math.ceil(abs(b-a)/max(.015,min(.4,step))))
        for i in range(n+1):
            t=a+(b-a)*i/n;v=(x+r*math.cos(t),y+r*math.sin(t))
            if self._current is None:self.move_to(*v)
            else:self.line_to(*v)
    def rectangle(self,x,y,w,h):
        self.move_to(x,y)
        for v in ((x+w,y),(x+w,y+h),(x,y+h)):self.line_to(*v)
        self.close_path()

    def clip(self):
        paths=[_clean(p['points']) for p in self._paths if len(p['points'])>=3]
        for i,p in enumerate(paths):
            if any(_inside(p[0],q) for j,q in enumerate(paths) if i!=j):
                raise UnsupportedVectorOperation('Clip holes require explicit simple contour decomposition')
        self.clips.append([t for p in paths for t in _triangles(p)])
        self.new_path()
    def reset_clip(self): self.clips=[]
    def set_source(self,source): self.source=source
    def set_source_rgba(self,*color): self.source=rgba(color)
    def set_source_rgb(self,*color): self.source=rgba(color)
    def set_line_width(self,width): self.width=float(width)
    def set_line_join(self,value):
        if value not in (1,'round'):raise UnsupportedVectorOperation('Only round line joins are implemented')
    def set_line_cap(self,value):
        if value not in (1,'round'):raise UnsupportedVectorOperation('Only round line caps are implemented')
    def fill_preserve(self): self.pad._fill(self._paths,self.source,self.matrix,self.clips)
    def fill(self): self.fill_preserve();self.new_path()
    def stroke(self): self.pad._stroke(self._paths,self.source,self.width,self.matrix,self.clips);self.new_path()

    def select_font_face(self,family,slant=0,weight=0):
        if slant not in (0,'normal'):
            raise UnsupportedVectorOperation('Italic font selection is not implemented')
        self.font_family=family;self.font_bold=weight in (1,'bold')
    def set_font_size(self,size): self.font_size=float(size)
    def text_path(self,text):
        if self._pen is None:raise ValueError('text_path requires move_to')
        self._text=(str(text),self._pen,self.matrix,self.font_size,self.font_family,self.font_bold)
        self._paths=[];self._current=None

    def push_group(self): self.pad._push_group()
    def pop_group_to_source(self): self.pad._pop_group()
    def paint_with_alpha(self,opacity): self.pad._paint_group(opacity)
    def paint(self): self.paint_with_alpha(1)
    def set_source_surface(self,*args):
        raise UnsupportedVectorOperation('Raster surface reuse is forbidden; re-emit authored geometry or link a native collection')


class Canvas:
    """Native geometry emitter. Uses only bpy meshes, FONT and shader nodes."""
    def __init__(self,b=(0,0,960,540),scale=2,*,name='NativeCanvas',scene=None,tolerance=.16,depth=1.,layer_step=.002):
        self.b=tuple(b);self.z=scale;self.scene=scene or bpy.context.scene
        self.tolerance=float(tolerance);self.depth=float(depth);self.layer_step=float(layer_step)
        self.collection=bpy.data.collections.new(name);self.scene.collection.children.link(self.collection)
        self.c=VectorContext(self);self._root=_Group();self._group=self._root;self._groups=[];self._pending=None
        self._materials={};self._segments=[];self._draw_count=0;self._finalized=False
        self.stats={'objects':0,'triangles':0,'opacity_groups':0,'render_layers':0}

    @property
    def s(self):
        raise UnsupportedVectorOperation('Native Canvas has no raster surface')

    def grad(self,xy,colors):
        if len(xy) not in (3,4):raise ValueError('Gradient requires (cx,cy,r) or (x1,y1,x2,y2)')
        if len(colors)<2:raise ValueError('Gradient requires at least two stops')
        stops=[]
        for i,color in enumerate(colors):
            t=i/(len(colors)-1)
            if isinstance(color,(tuple,list)) and len(color)==2 and isinstance(color[0],(int,float)):
                t,color=color
            stops.append((float(t),rgba(color)))
        return Gradient(tuple(float(x) for x in xy),tuple(sorted(stops)))

    def col(self,color):self.c.source=color
    def path(self,q,f=None,k=ink,w=2):
        self.c.new_path();self.c.move_to(*q[:2])
        for a in q[2:]:
            if a=='Z':self.c.close_path()
            elif len(a)==6:self.c.curve_to(*a)
            elif len(a)==2:self.c.line_to(*a)
            else:raise ValueError('Path command must be a point, cubic control tuple, or Z')
        self.end(f,k,w)
    def line(self,q,k=ink,w=2):self.path(q,None,k,w)
    def el(self,x,y,a,b,f=None,k=None,w=2,ang=0):
        self.c.new_path();self.c.save();self.c.translate(x,y);self.c.rotate(ang);self.c.scale(a,b)
        self.c.arc(0,0,1,0,TAU);self.c.close_path();self.c.restore();self.end(f,k,w)
    def box(self,x,y,w,h,f,k=None,d=1):
        self.c.new_path();self.c.rectangle(x,y,w,h);self.end(f,k,d)
    def glow(self,x,y,a,b,color):
        c=rgba(color);self.c.save();self.c.translate(x,y);self.c.scale(a,b)
        self.el(0,0,1,1,self.grad((0,0,1),[c,(*c[:3],0)]));self.c.restore()
    def end(self,f,k,w):
        c=self.c
        if c._text is not None:
            self._font(c._text,f,k,w,c.clips);c.new_path();return
        if f is not None:self._fill(c._paths,f,c.matrix,c.clips)
        if k is not None and w>0:self._stroke(c._paths,k,w,c.matrix,c.clips)
        c.new_path()

    def _segment(self):
        if self._group.items and isinstance(self._group.items[-1],bpy.types.Collection):
            return self._group.items[-1]
        col=bpy.data.collections.new(f'{self.collection.name}_part_{len(self._segments):03d}')
        self.collection.children.link(col);self._segments.append(col);self._group.items.append(col);return col
    def _push_group(self):
        if self._pending is not None:raise RuntimeError('Paint the pending group before push_group')
        child=_Group();self._groups.append(self._group);self._group=child
    def _pop_group(self):
        if not self._groups:raise RuntimeError('Unbalanced pop_group')
        if self._pending is not None:raise RuntimeError('An unpainted group is pending')
        self._pending=self._group;self._group=self._groups.pop()
    def _paint_group(self,opacity):
        if self._pending is None:raise UnsupportedVectorOperation('paint requires a native pending group; solid/raster paint is unsupported')
        if not 0<=opacity<=1:raise ValueError('Opacity must be between zero and one')
        self._pending.opacity=float(opacity);self._group.items.append(self._pending);self._pending=None

    def _material(self,color):
        key=color if isinstance(color,Gradient) else rgba(color)
        if key in self._materials:return self._materials[key]
        mat=bpy.data.materials.new(f'{self.collection.name}_mat_{len(self._materials):03d}');mat.use_nodes=True
        if hasattr(mat,'surface_render_method'):mat.surface_render_method='BLENDED'
        elif hasattr(mat,'blend_method'):mat.blend_method='BLEND'
        if hasattr(mat,'use_transparency_overlap'):mat.use_transparency_overlap=False
        if hasattr(mat,'show_transparent_back'):mat.show_transparent_back=False
        nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links
        out=nodes.new('ShaderNodeOutputMaterial');em=nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1
        trans=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader')
        links.new(trans.outputs[0],mix.inputs[1]);links.new(em.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs['Surface'])
        if isinstance(color,Gradient):
            uv=nodes.new('ShaderNodeUVMap');uv.uv_map='CanvasUV'
            sub=nodes.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=(*color.xy[:2],0);links.new(uv.outputs['UV'],sub.inputs[0])
            if len(color.xy)==4:
                dx,dy=color.xy[2]-color.xy[0],color.xy[3]-color.xy[1];den=dx*dx+dy*dy
                if den<EPS:raise ValueError('Zero-length linear gradient')
                t=nodes.new('ShaderNodeVectorMath');t.operation='DOT_PRODUCT';t.inputs[1].default_value=(dx/den,dy/den,0);links.new(sub.outputs['Vector'],t.inputs[0]);socket=t.outputs['Value']
            else:
                if color.xy[2]<=0:raise ValueError('Radial gradient radius must be positive')
                length=nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';links.new(sub.outputs['Vector'],length.inputs[0])
                div=nodes.new('ShaderNodeMath');div.operation='DIVIDE';div.inputs[1].default_value=color.xy[2];links.new(length.outputs['Value'],div.inputs[0]);socket=div.outputs[0]
            ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='LINEAR'
            for i,(pos,c) in enumerate(color.stops):
                el=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(pos)
                el.position=pos;el.color=(*(_linear(x) for x in c[:3]),c[3])
            links.new(socket,ramp.inputs[0]);links.new(ramp.outputs['Color'],em.inputs['Color']);links.new(ramp.outputs['Alpha'],mix.inputs[0])
        else:
            c=rgba(color);em.inputs['Color'].default_value=_lc(c);mix.inputs[0].default_value=c[3];mat.diffuse_color=_lc(c)
        mat['native_canvas_material']=True;self._materials[key]=mat;return mat

    def _emit(self,triangles,color,matrix,clips,name):
        if self._finalized:raise RuntimeError('Cannot draw after finalize')
        if not isinstance(color,Gradient) and rgba(color)[3]<=0:return
        if clips:triangles=_clipped(triangles,clips)
        if not triangles:return
        inverse=_inverse(matrix);vertices=[];faces=[];uv=[]
        z=self.depth+self._draw_count*self.layer_step;self._draw_count+=1
        for tri in triangles:
            if abs(_area(list(tri)))<EPS:continue
            base=len(vertices)
            # Reversal gives +Z normals after y-down -> y-up conversion.
            tri=tuple(reversed(tri)) if _area(list(tri))>0 else tri
            for x,y in tri:
                vertices.append((x,-y,0));uv.append(_affine_point(inverse,(x,y)))
            faces.append((base,base+1,base+2))
        if not faces:return
        mesh=bpy.data.meshes.new(f'{name}_{self._draw_count:05d}');mesh.from_pydata(vertices,[],faces);mesh.update()
        layer=mesh.uv_layers.new(name='CanvasUV')
        for poly in mesh.polygons:
            for i in poly.loop_indices:layer.data[i].uv=uv[mesh.loops[i].vertex_index]
        obj=bpy.data.objects.new(mesh.name,mesh);obj.location.z=z
        self._segment().objects.link(obj);mesh.materials.append(self._material(color))
        obj['source']='authored_vector_contour';obj['canvas_order']=self._draw_count
        self.stats['objects']+=1;self.stats['triangles']+=len(faces)
        return obj

    def _fill(self,paths,color,matrix,clips):
        polygons=[_clean(p['points']) for p in paths if len(p['points'])>=3]
        for i,p in enumerate(polygons):
            if any(_inside(p[0],q) for j,q in enumerate(polygons) if i!=j):
                raise UnsupportedVectorOperation('Fill holes require simple contour decomposition or native FONT')
        tris=[t for p in polygons for t in _triangles(p)]
        return self._emit(tris,color,matrix,clips,'fill')

    def _stroke(self,paths,color,width,matrix,clips):
        # Stroke in current user space, then transform. This also preserves
        # anisotropic pen transforms, unlike scaling a screen-space line width.
        inv=_inverse(matrix);triangles=[];r=width/2
        if r<=0:return
        def arc_points(center,a,b):
            n=max(2,math.ceil(abs(b-a)/.18))
            return [(center[0]+r*math.cos(a+(b-a)*i/n),center[1]+r*math.sin(a+(b-a)*i/n)) for i in range(n+1)]
        def line_inter(a,d,b,e):
            den=d[0]*e[1]-d[1]*e[0]
            if abs(den)<EPS:return ((a[0]+b[0])/2,(a[1]+b[1])/2)
            t=((b[0]-a[0])*e[1]-(b[1]-a[1])*e[0])/den
            return a[0]+d[0]*t,a[1]+d[1]*t
        def add(poly):
            for tri in _triangles(poly,check=False):triangles.append(tuple(_affine_point(matrix,v) for v in tri))
        for sub in paths:
            raw=sub['points'];closed=sub['closed'] or (len(raw)>2 and math.dist(raw[0],raw[-1])<EPS)
            p=_clean([_affine_point(inv,x) for x in raw]);n=len(p)
            if n<2:continue
            directions=[]
            for a,b in zip(p,p[1:]+(p[:1] if closed else [])):
                d=math.dist(a,b);directions.append(((b[0]-a[0])/d,(b[1]-a[1])/d))
            starts=[];ends=[]
            for i,point in enumerate(p):
                prev=directions[(i-1)%len(directions)];nxt=directions[i%len(directions)]
                if not closed and i==0:prev=nxt
                if not closed and i==n-1:nxt=prev
                np=(-prev[1]*r,prev[0]*r);nn=(-nxt[1]*r,nxt[0]*r)
                a=(point[0]+np[0],point[1]+np[1]);b=(point[0]-np[0],point[1]-np[1]);c=(point[0]+nn[0],point[1]+nn[1]);d=(point[0]-nn[0],point[1]-nn[1])
                cross=prev[0]*nxt[1]-prev[1]*nxt[0];dot=prev[0]*nxt[0]+prev[1]*nxt[1]
                if abs(cross)<EPS:
                    if dot<0:raise UnsupportedVectorOperation('Exact path reversal needs an explicitly split stroke')
                    starts.append((c,d));ends.append((a,b));continue
                if cross>0:
                    inner=line_inter(a,prev,c,nxt);a=c=inner;outer0=b;outer1=d
                else:
                    inner=line_inter(b,prev,d,nxt);b=d=inner;outer0=a;outer1=c
                if math.dist(inner,point)>max(r*40,1000):
                    raise UnsupportedVectorOperation('Nearly reversed stroke corner; split its authored contour')
                angle0=math.atan2(outer0[1]-point[1],outer0[0]-point[0]);angle1=math.atan2(outer1[1]-point[1],outer1[0]-point[0])
                if cross>0:
                    while angle1<angle0:angle1+=TAU
                else:
                    while angle1>angle0:angle1-=TAU
                add([inner]+arc_points(point,angle0,angle1))
                starts.append((c,d));ends.append((a,b))
            for i in range(n if closed else n-1):
                j=(i+1)%n;add([starts[i][0],starts[i][1],ends[j][1],ends[j][0]])
            if not closed:
                angle=math.atan2(directions[0][1],directions[0][0]);add([p[0]]+arc_points(p[0],angle+math.pi/2,angle+3*math.pi/2))
                angle=math.atan2(directions[-1][1],directions[-1][0]);add([p[-1]]+arc_points(p[-1],angle-math.pi/2,angle+math.pi/2))
        return self._emit(triangles,color,matrix,clips,'stroke')

    def _font(self,spec,fill,stroke,width,clips):
        if clips:raise UnsupportedVectorOperation('Clipped native FONT objects need mesh conversion before clipping')
        if fill is None:raise UnsupportedVectorOperation('Stroke-only native FONT is not supported')
        if isinstance(fill,Gradient) or isinstance(stroke,Gradient):raise UnsupportedVectorOperation('Gradient FONT requires explicit native UV generation')
        text,pen,matrix,size,family,bold=spec
        if family!='DejaVu Sans':raise UnsupportedVectorOperation('Only explicitly resolved DejaVu Sans is supported')
        fontpath=Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
        if not fontpath.is_file():raise FileNotFoundError(f'Native font dependency missing: {fontpath}')
        font=bpy.data.fonts.load(str(fontpath),check_existing=True);a,b,c,d,e,f=matrix
        localpen=_affine_point(_inverse(matrix),pen);px,py=_affine_point(matrix,localpen)
        for color,offset in ([(stroke,width/2)] if stroke is not None and width>0 else [])+[(fill,0)]:
            curve=bpy.data.curves.new('native_text','FONT');curve.body=text;curve.size=size;curve.font=font;curve.offset=offset;curve.resolution_u=12
            obj=bpy.data.objects.new('native_text',curve);self._segment().objects.link(obj);curve.materials.append(self._material(color))
            z=self.depth+self._draw_count*self.layer_step;self._draw_count+=1
            obj.matrix_world=Matrix(((a,-c,0,px),(-b,d,0,-py),(0,0,1,z),(0,0,0,1)))
            obj['source']='native_font_geometry';self.stats['objects']+=1

    def finalize(self):
        """Finish geometry; exact opacity groups use native render-layer alpha-over.

        When fractional groups exist, a background mesh is required (film becomes
        transparent for isolated group passes). Existing compositor nodes are not
        overwritten: a non-empty custom compositor raises for explicit integration.
        """
        if self._groups or self._pending is not None or self.c._stack:
            raise RuntimeError('Unbalanced transform or opacity group')
        if self._finalized:return dict(self.stats)
        def groups(g):
            return [x for x in g.items if isinstance(x,_Group)]+[y for x in g.items if isinstance(x,_Group) for y in groups(x)]
        allgroups=groups(self._root)
        def hide(g):
            for x in g.items:
                if isinstance(x,_Group):hide(x)
                else:x.hide_render=True
        for g in allgroups:
            if g.opacity==0:hide(g)
        fractional=[g for g in allgroups if 0<g.opacity<1]
        self.stats['opacity_groups']=len(fractional)
        if fractional:self._composite_groups()
        self._finalized=True;return dict(self.stats)

    def _composite_groups(self):
        scene=self.scene
        if scene.use_nodes and scene.node_tree and any(n.bl_idname not in ('CompositorNodeRLayers','CompositorNodeComposite') for n in scene.node_tree.nodes):
            raise UnsupportedVectorOperation('Existing custom compositor: integrate opacity groups explicitly before finalize')
        scene.render.film_transparent=True;scene.use_nodes=True;tree=scene.node_tree;tree.nodes.clear();nodes=tree.nodes;links=tree.links
        base=scene.view_layers[0];base.layer_collection.children[self.collection.name].exclude=True
        background=nodes.new('CompositorNodeRLayers');background.layer=base.name
        transparent=nodes.new('CompositorNodeRGB');transparent.outputs[0].default_value=(0,0,0,0)
        def over(back,front,opacity=1):
            node=nodes.new('CompositorNodeAlphaOver');node.inputs[0].default_value=opacity;node.use_premultiply=False
            links.new(back,node.inputs[1]);links.new(front,node.inputs[2]);return node.outputs[0]
        passes={}
        for index,col in enumerate(self._segments):
            if col.hide_render:continue
            layer=scene.view_layers.new(f'{self.collection.name}_{index:03d}')
            for child in layer.layer_collection.children:child.exclude=child.collection!=self.collection
            root=layer.layer_collection.children[self.collection.name]
            for child in root.children:child.exclude=child.collection!=col
            for obj in scene.collection.objects:
                if obj.type not in ('CAMERA','LIGHT'):obj.hide_set(True,view_layer=layer)
            node=nodes.new('CompositorNodeRLayers');node.layer=layer.name;passes[col.name]=node.outputs['Image']
        def composite(group):
            image=transparent.outputs[0]
            for child in group.items:
                if isinstance(child,_Group):
                    if child.opacity>0:image=over(image,composite(child),child.opacity)
                elif child.name in passes:image=over(image,passes[child.name])
            return image
        result=over(background.outputs['Image'],composite(self._root));output=nodes.new('CompositorNodeComposite');links.new(result,output.inputs['Image'])
        self.stats['render_layers']=1+len(passes)

    def save(self,*args,**kwargs):
        raise UnsupportedVectorOperation('Canvas.save would bypass native rendering; use bpy.ops.render with EEVEE or Cycles')


Pad=Canvas
