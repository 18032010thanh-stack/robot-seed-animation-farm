"""Native geometry batching and an observed screen-corner camera path.

The only UV values are original authored coordinates for scalar clipping.
No image, texture, source frame or raster mask is used.
"""
import bpy
import numpy as np

QUADS={
6687:[(446,251),(518,233),(519,295),(446,305)],
6689:[(445,250),(518,233),(519,295),(445,306)],
6691:[(441,247),(523,228),(524,301),(441,310)],
6693:[(427,239),(539,211),(540,306),(427,323)],
6695:[(393,217),(583,168),(585,331),(392,358)],
6699:[(340,188),(658,91),(665,376),(334,414)],
6705:[(328,181),(678,74),(685,389),(322,428)],
6720:[(317,176),(694,56),(704,402),(309,440)],
6740:[(307,169),(706,42),(719,409),(299,451)]}

def matrix(q):
    a=[];b=[]
    for (u,v),(x,y) in zip([(0,0),(960,0),(960,540),(0,540)],q):
        a.extend([[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]]);b.extend([x,y])
    c=np.linalg.solve(np.array(a,dtype=float),np.array(b,dtype=float));return np.array([*c,1.0]).reshape(3,3)

def scalar_clip(material,tag):
    ma=material.copy();ma.name=tag+'_'+material.name;n=ma.node_tree.nodes;l=ma.node_tree.links
    out=next(x for x in n if x.type=='OUTPUT_MATERIAL');source=out.inputs['Surface'].links[0].from_socket
    uv=n.new('ShaderNodeUVMap');uv.uv_map='NativePlateCoordinates';sep=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['UV'],sep.inputs[0]);factor=None
    for sock,op,bound in [(sep.outputs['X'],'GREATER_THAN',-.0001),(sep.outputs['X'],'LESS_THAN',1.0001),(sep.outputs['Y'],'GREATER_THAN',-.0001),(sep.outputs['Y'],'LESS_THAN',1.0001)]:
        nd=n.new('ShaderNodeMath');nd.operation=op;l.new(sock,nd.inputs[0]);nd.inputs[1].default_value=bound
        if factor is None:factor=nd.outputs[0]
        else:
            mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(factor,mul.inputs[0]);l.new(nd.outputs[0],mul.inputs[1]);factor=mul.outputs[0]
    tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(factor,mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(source,mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface']);return ma

def batch_project(objects,tag,zoffset=300,clip=True,drift_y=0):
    """Evaluate authored native drawings once, batch by material, key vertices.

    Converting existing native curves to native triangle meshes reduces object
    overhead while preserving their geometry. This is not raster vectorization.
    """
    scene=bpy.context.scene;scene.frame_set(6687);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();bins={}
    for ob in list(objects):
        if ob.type not in ('CURVE','MESH','FONT') or ob.hide_render:continue
        ev=ob.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
        if not me:continue
        me.calc_loop_triangles()
        coords=[]
        for v in me.vertices:
            w=ob.matrix_world@v.co;coords.append(((w.x+960)/2,(540-w.y)/2,w.z+zoffset))
        for tri in me.loop_triangles:
            ma=me.materials[tri.material_index]
            if ma is None:continue
            bucket=bins.setdefault(ma.name,{'material':ma,'coords':[]})
            bucket['coords'].extend(coords[i] for i in tri.vertices)
        bpy.data.meshes.remove(me)
    for ob in list(objects):bpy.data.objects.remove(ob,do_unlink=True)
    frames=sorted(QUADS);matrices={f:matrix(QUADS[f]) for f in frames};created=[]
    for number,(key,bucket) in enumerate(sorted(bins.items())):
        xy=np.array(bucket['coords'],dtype=float)
        if not len(xy):continue
        def vertices(frame):
            source=xy[:,:2].copy();source[:,1]+=(frame-6687)*drift_y
            q=(matrices[frame]@np.column_stack((source,np.ones(len(source)))).T).T
            q[:,:2]/=q[:,2,None]
            return np.column_stack((q[:,0]*2-960,540-q[:,1]*2,xy[:,2]))
        initial=vertices(frames[0]);me=bpy.data.meshes.new(tag+'_mesh_'+str(number));me.from_pydata(initial.tolist(),[],[(i,i+1,i+2) for i in range(0,len(xy),3)]);me.update()
        ob=bpy.data.objects.new(tag+'_batch_'+str(number),me);bpy.context.collection.objects.link(ob)
        ma=scalar_clip(bucket['material'],tag) if clip else bucket['material'];me.materials.append(ma)
        uv=me.uv_layers.new(name='NativePlateCoordinates');uv.active_render=True
        for loop in me.loops:
            x,y,z=xy[loop.vertex_index];uv.data[loop.index].uv=(x/960,1-y/540)
        ob.shape_key_add(name='Basis')
        for f in frames[1:]:
            sk=ob.shape_key_add(name='ObservedQuad_'+str(f));sk.data.foreach_set('co',vertices(f).ravel().tolist())
            for ff in frames:sk.value=1.0 if f==ff else 0.0;sk.keyframe_insert('value',frame=ff)
        created.append(ob)
    return created
