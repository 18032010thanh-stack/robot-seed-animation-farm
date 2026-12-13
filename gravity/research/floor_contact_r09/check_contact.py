"""Read one actual R08 native scene and check the bounded private graph change."""
import sys,json,hashlib
from pathlib import Path
import bpy
BASE=Path('/workspace/scratch/21938aeb3c20');OUT=BASE/'private_qa/floor_contact_r09'
sys.path.insert(0,str(OUT))
from contact_ao_candidate import configure
path=BASE/'private_qa/volume_r08_b001/outputs/volume-25eb0c7f5e3bea66/rise_8058_8058_animated.blend'
bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene
def snapshot():
 return {'camera':(scene.camera.name,[list(r) for r in scene.camera.matrix_world],scene.camera.data.lens),
         'geometry':{o.name:(len(o.data.vertices),len(o.data.polygons)) for o in scene.objects if o.type=='MESH'},
         'rigs':{o.name:{b.name:[list(b.head),list(b.tail)] for b in o.pose.bones} for o in scene.objects if o.type=='ARMATURE'},
         'lights':{o.name:{'type':o.data.type,'location':list(o.location),'energy':o.data.energy} for o in scene.objects if o.type=='LIGHT'}}
before=snapshot();receipt=configure(scene);after=snapshot();assert before==after
chains=[]
for row in receipt['materials']:
 mat=bpy.data.materials[row['candidate_material']];nodes=mat.node_tree.nodes
 ao=next(n for n in nodes if n.bl_idname=='ShaderNodeAmbientOcclusion')
 range_node=next(l.to_node for l in ao.outputs['AO'].links if l.to_node.bl_idname=='ShaderNodeMapRange')
 multiply=next(l.to_node for l in range_node.outputs['Result'].links if l.to_node.bl_idname=='ShaderNodeMixRGB')
 emission=next(l.to_node for l in multiply.outputs[0].links if l.to_node.bl_idname=='ShaderNodeEmission')
 basin=[n.node_tree.name for n in nodes if n.bl_idname=='ShaderNodeGroup' and n.node_tree and n.node_tree.name.startswith('GravityBasinFloorShadow')]
 assert basin and float(ao.inputs['Distance'].default_value)<.081
 chains.append({'material':mat.name,'authored_basin_group':basin,'additional_ao_distance':float(ao.inputs['Distance'].default_value),
                'additional_factor_min':float(range_node.inputs['To Min'].default_value),'emission_target':emission.name,
                'pigment_source_node':multiply.inputs[1].links[0].from_node.name})
outlines=[o for o in scene.objects if o.get('gravity_outline_source')]
ink={o.name:{'visible_shadow':o.visible_shadow,'visible_diffuse':o.visible_diffuse,'visible_glossy':o.visible_glossy} for o in outlines}
assert all(not v['visible_shadow'] and not v['visible_diffuse'] for v in ink.values())
feet=[]
for o in scene.objects:
 if o.type=='MESH' and ('Foot' in o.name or 'Toes' in o.name) and not o.get('gravity_outline_source'):
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear()
  feet.append({'name':o.name,'world_min_z':min(v.z for v in vs),'world_max_z':max(v.z for v in vs)})
receipt.update(source_blend_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
               unchanged_camera_geometry_rig_lights=True,material_chains=chains,
               physical_lights=before['lights'],outline_ray_visibility=ink,feet=feet,
               renders=0,new_simulations=0,source_image_inputs=0,
               limitation='No pixel output produced. Short-range contact appearance and remaining source mismatch require an actual GitHub comparison; no directional-shadow pipeline justified yet.')
(OUT/'native_contact_build_check.json').write_text(json.dumps(receipt,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'rise_8058_local_contact_candidate.blend'),compress=True)
print('FLOOR_CONTACT_CHECK',json.dumps({'materials':len(chains),'outline_objects':len(ink),'scene_unchanged_except_material_ao_distance':True,'renders':0}),flush=True)
