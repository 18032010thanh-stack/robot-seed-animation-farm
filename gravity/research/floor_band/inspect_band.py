"""Read exact saved R06 scene; bounded rays, no rendering or saving blend."""
import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
root=Path('/workspace/scratch/21938aeb3c20');folder=root/'private_qa/r06_floor_band'
frame=int(sys.argv[-1]);scene=bpy.context.scene;scene.frame_set(frame)
bpy.context.view_layer.update();camera=scene.camera;dg=bpy.context.evaluated_depsgraph_get()
pixels={8058:[('black_rear_bar',900,672),('black_left_bank',738,682),('black_right_bank',1044,685),('front_bank_pigment',901,700),('foot_glint',850,692),('front_crack',879,724),('ordinary_floor',1150,760)],
        8117:[('black_rear_bar',910,692),('black_left_bank',738,704),('black_right_bank',1053,705),('front_bank_pigment',909,720),('foot_glint',855,712),('front_crack',891,742),('ordinary_floor',1150,780)]}[frame]
fr=camera.data.view_frame(scene=scene);x0,x1=min(v.x for v in fr),max(v.x for v in fr);y0,y1=min(v.y for v in fr),max(v.y for v in fr);z=fr[0].z
summaries={};rays=[]
def material_summary(mat):
    if mat is None:return None
    expected=[];links=[]
    for n in mat.node_tree.nodes:
        if n.bl_idname=='ShaderNodeVertexColor':expected.append({'node':n.name,'type':'vertex_color','attribute':n.layer_name})
        if n.bl_idname=='ShaderNodeAttribute':expected.append({'node':n.name,'type':'attribute','attribute':n.attribute_name})
    for l in mat.node_tree.links:
        if l.from_node.bl_idname in ('ShaderNodeVertexColor','ShaderNodeMixRGB','ShaderNodeEmission') or l.to_node.bl_idname in ('ShaderNodeEmission','ShaderNodeOutputMaterial'):
            links.append([l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name])
    return {'name':mat.name,'expected_attributes':expected,'critical_links':links,
            'mix_shader_factors':[{'name':n.name,'linked':n.inputs[0].is_linked,'default':n.inputs[0].default_value} for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeMixShader']}
for label,x,y in pixels:
    u=(x+.5)/1920.;v=1.-(y+.5)/1080.
    direction=(camera.matrix_world.to_quaternion()@Vector((x0+(x1-x0)*u,y0+(y1-y0)*v,z))).normalized()
    origin=camera.matrix_world.translation.copy();start=origin.copy();hits=[]
    for _ in range(40):
        hit,loc,normal,index,obj,matrix=scene.ray_cast(dg,start,direction,distance=100.)
        if not hit:break
        start=loc+direction*.000002
        if obj.hide_render or not obj.visible_camera:continue
        original=obj.original;mesh=original.data
        materials=[material_summary(m) for m in mesh.materials]
        attrs=[{'name':a.name,'type':a.data_type,'domain':a.domain} for a in mesh.attributes]
        if obj.name not in summaries:
            summaries[obj.name]={'name':obj.name,'canvas_order':obj.get('canvas_order'),
              'source_role':obj.get('source_role'),'source':obj.get('source'),
              'outline_of':obj.get('gravity_outline_source'),'materials':materials,
              'mesh':mesh.name,'attributes':attrs,
              'bounds_world':[list(obj.matrix_world@Vector(q)) for q in obj.bound_box]}
        hits.append({'object':obj.name,'depth':(loc-origin).length,'world':list(loc),
                     'normal_dot_ray':normal.dot(direction),'face':index})
        if len(hits)>=10:break
    rays.append({'label':label,'pixel':[x,y],'hits':hits})
bank=[]
for obj in scene.objects:
    if obj.type=='MESH' and ('basin_' in obj.name.lower() or any(m and m.get('native_basin_opaque') for m in obj.data.materials)):
        bank.append({'name':obj.name,'source_role':obj.get('source_role'),
          'material_names':[m.name for m in obj.data.materials],
          'color_attributes':[a.name for a in obj.data.color_attributes],
          'attribute_names':[a.name for a in obj.data.attributes],
          'z_min_max':[min((obj.matrix_world@v.co).z for v in obj.data.vertices),max((obj.matrix_world@v.co).z for v in obj.data.vertices)]})
out={'status':'READONLY_ACTUAL_R06_BOUNDED_RAY_DIAGNOSIS','frame':frame,
     'blend':bpy.data.filepath,'blend_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
     'method':'Seven fixed pixel rays in saved actual scene. Record first camera-visible geometric intersections; transparent native layers and outline frontfaces may appear in stack, so material contract must qualify visibility. No render, no save, no actor/scene modification.',
     'rays':rays,'objects':summaries,'bank_objects':bank}
(folder/f'actual_band_{frame}.json').write_text(json.dumps(out,indent=2)+'\n')
print('BAND_RAYS',json.dumps({'frame':frame,'rays':[{'label':r['label'],'pixel':r['pixel'],'first':r['hits'][:3]} for r in rays],'banks':bank}),flush=True)
