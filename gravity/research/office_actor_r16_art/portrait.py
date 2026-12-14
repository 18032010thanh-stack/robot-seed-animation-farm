"""Source-directed adult portrait on the retained V1 nonplanar head chart.

The native_canvas construction and inverse chart clipping are inherited from
V1. Only the authored facial art is revised; no reference pixels are read.
"""
import math
import bpy
from mathutils import Matrix,Vector
from volumetric.materials import linear_rgba

def build_portrait(actor, original_head_objects, mode):
    """Reuse V1 curved-chart construction for revised source facial art.

    The nonplanar support, triangulation/clip transfer and head-bone binding
    are retained. New manually authored short-crop portrait controls address
    the actual F332/F350/F354 reference; no raster is read by this module.
    """
    import native_canvas
    p=native_canvas.Canvas((-60,-60,60,60),scale=1,scene=bpy.context.scene,
                          name='OFFICE HERO R16 source portrait '+mode,
                          tolerance=.12,depth=0.,layer_step=.00002)
    K='3a3035'
    # Source-directed short-cropped crown, broad adult jaw and restrained
    # expression. These are editable hand-authored vectors, lifted onto the
    # same nonplanar head-bone chart used by the proven V1 portrait.
    if mode=='side':
        p.path([-28,28,(-36,14,-38,-7,-29,-27),(-18,-43,7,-43,25,-35),
                (32,-30,33,-20,30,-12),(32,-4),(40,4),(34,8),(34,18),
                (29,29,17,34,5,33),(-6,28),(-17,23),(-22,32),'Z'],
                'bca180',K,2.2)
        p.path([-31,7,(-23,3,-17,6,-16,13),(-4,19,11,23,28,25),
                (24,33,13,35,4,32),(-10,27),(-22,30),(-29,26),'Z'],
                '7f6961',None)
        p.path([3,-30,(18,-32,27,-28,29,-19),(25,-9),(32,0),
                (36,5),(29,8),(31,17),(22,25),(9,23),(3,11),(-2,-6),'Z'],
                'd3b78e',None)
        p.path([-33,16,(-40,-3,-31,-31,-14,-38),(1,-45,23,-39,29,-31),
                (29,-23,26,-18,21,-18),(9,-26,-1,-22,-6,-9),
                (-11,-8),(-17,-2),(-22,-8),(-27,7),(-27,19),'Z'],
                '9b8c68',K,1.7)
        p.path([-31,-8,(-25,-28,-11,-35,3,-36),(15,-37,24,-32,27,-28),
                (14,-33,1,-30,-7,-23),(-20,-10),(-26,7),'Z'],
                'b7a778',None)
        p.line([-17,-29,(-4,-37,14,-34,23,-28)],'a09472',1.1)
        p.el(-17,1,5.8,9.0,'b39a7c','725950',1.25,.08)
        p.line([-19,5,(-24,-5,-14,-8,-14,1),(-18,2)],'74584e',1.35)
        p.path([12,-7,(26,-7),(29,-1),(20,1),'Z'],'e0d4bc','594640',1.15)
        p.el(24,-2,2.1,3.5,'302b31')
        p.line([10,-12,(19,-15,25,-12,29,-10)],'66503d',2.15)
        p.line([24,0,(27,7),(35,8)],'8e7054',1.1)
        p.line([14,16,(21,19,28,17,32,16)],'5e4541',1.65)
        p.line([17,24,(24,25,29,23,30,21)],'92715b',1.1)
    elif mode=='rear':
        p.path([-25,28,(-39,10,-37,-13,-24,-32),(-13,-44,13,-45,29,-29),
                (37,-18,34,3,27,17),(23,31),(8,35),(-11,31),'Z'],
                '95835f',K,2.15)
        p.path([-25,25,(-34,11,-34,-11,-23,-29),(-11,-39,7,-42,24,-31),
                (17,-28,2,-28,-7,-20),(-16,-6,-18,11,-15,28),'Z'],
                'b8a97c',None)
        p.path([18,-31,(32,-19,31,0,25,17),(21,30),(8,32),
                (3,23,8,15,10,5),(15,-8),'Z'],'77634f',None)
        p.el(24,6,4.0,7.8,'b59c78','75604d',1.0,-.10)
        p.line([24,9,(21,5,24,-1,26,2)],'76604c',.95)
        p.line([-22,-25,(-7,-37,10,-35,22,-29)],'c5b986',1.0)
    else:raise ValueError('Unsupported source portrait mode '+mode)
    p.finalize()
    # Retain the exact source impact insert palette through the same keyed
    # native material control used by the adult support. Ink stays dark.
    for i,mat in enumerate(p._materials.values()):
        actor['materials']['v1_portrait_'+mode+'_'+str(i)]=mat
        if sum(mat.diffuse_color[:3])/3<.065:continue
        tree=mat.node_tree
        emit=next(n for n in tree.nodes if n.bl_idname=='ShaderNodeEmission')
        impact=tree.nodes.new('ShaderNodeMixRGB');impact.name='Source graphic impact mode'
        impact.inputs[0].default_value=0;impact.inputs[1].default_value=emit.inputs['Color'].default_value
        impact.inputs[2].default_value=linear_rgba('f3e3be')
        tree.links.new(impact.outputs[0],emit.inputs['Color'])
    # Suppress only the superseded primitive portrait's camera appearance.
    # Keep the native support volume and its shadows; all room occlusion and
    # body geometry remain active. The replaced halo stays genuinely 3D.
    for obj in original_head_objects:
        if 'halo' not in obj.name:
            obj.visible_camera=False
            obj['gravity_role']='native_head_support_replaced_by_v1_curved_art'
    scale=.00430
    objects=list(p.collection.all_objects)
    step=7.5
    def support_vertex(u,v):
        sx=u*scale;sz=v*scale
        relief=.018*max(0.,1.-(sx/.21)**2-(sz/.25)**2)
        return Vector((sx,.147+relief,sz+.012)) if mode=='rear' else Vector((-.147-relief,-sx,sz+.012))
    def weights(point,tri):
        a,b,c=tri;x,y=point
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        wa=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
        wb=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
        return wa,wb,1-wa-wb
    for obj in objects:
        order=int(obj.get('canvas_order',0));vertices=[];faces=[]
        old=obj.data
        for polygon in old.polygons:
            tri=[(old.vertices[i].co.x,old.vertices[i].co.y) for i in polygon.vertices]
            x0,y0,x1,y1=native_canvas._bounds(tri)
            for ix in range(math.floor(x0/step),math.floor(x1/step)+1):
                for iy in range(math.floor(y0/step),math.floor(y1/step)+1):
                    a=(ix*step,iy*step);b=((ix+1)*step,iy*step)
                    c=((ix+1)*step,(iy+1)*step);d=(ix*step,(iy+1)*step)
                    for support in ((a,b,c),(a,c,d)):
                        clipped=native_canvas._clip_convex(tri,support)
                        if len(clipped)<3:continue
                        base=len(vertices);world=[support_vertex(*v) for v in support]
                        for point in clipped:
                            w=weights(point,support)
                            v=sum((q*t for q,t in zip(world,w)),Vector())
                            if mode=='rear':v.y+=order*.000008
                            else:v.x-=order*.000008
                            vertices.append(tuple(v))
                        for i in range(1,len(clipped)-1):faces.append((base,base+i,base+i+1))
        mesh=bpy.data.meshes.new(old.name+' shared curved support')
        mesh.from_pydata(vertices,[],faces);mesh.update()
        for mat in old.materials:mesh.materials.append(mat)
        obj.data=mesh
        if old.users==0:bpy.data.meshes.remove(old)
        obj.parent=actor['head'];obj.matrix_parent_inverse=Matrix.Identity(4)
        obj.location=(0,0,0);obj.rotation_euler=(0,0,0);obj.scale=(1,1,1)
        obj.name='OFFICE HERO R16 source portrait '+mode+' '+obj.name
        obj['gravity_reference_pixels']=0
        obj['gravity_native_geometry']=True
        obj['gravity_art_provenance']='R16 source F332/F350/F354 portrait; reused V1 curved chart construction'
        obj['gravity_graphic_detail']=order>1
        obj['gravity_head_view']=mode
        obj['gravity_art_support']='curved anatomical head surface, head bone'
        obj['gravity_art_nonplanar_depth_m']=.018
        obj['gravity_art_shared_support_grid_units']=step
        actor['objects'].append(obj)
    actor['native_v1_portrait_objects']=actor.get('native_v1_portrait_objects',0)+len(objects)

