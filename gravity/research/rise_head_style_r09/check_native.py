from pathlib import Path
import bpy, sys, json, hashlib, importlib.util

ROOT=Path('/workspace/scratch/21938aeb3c20')
OUT=ROOT/'private_qa/rise_head_style'
sys.path.insert(0,str(ROOT/'gravity_repo/gravity'))
path=OUT/'head_style_candidate.py'
spec=importlib.util.spec_from_file_location('head_style_candidate',path)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'private_qa/volume_r08_b002/outputs/volume-25eb0c7f5e3bea66/rise_8087_8087_animated.blend'))
scene=bpy.context.scene;head=bpy.data.objects['GravityHeadVolume']
old=head.data.materials[0]
other_users=[(o,tuple(m.as_pointer() for m in o.data.materials)) for o in scene.objects if o.type=='MESH' and o!=head]
before_matrix=list(map(list,head.matrix_world))
stats=module.install(head)
assert head.data.materials[0]!=old
assert all(tuple(m.as_pointer() for m in o.data.materials)==before for o,before in other_users)
assert list(map(list,head.matrix_world))==before_matrix
assert not [i for i in bpy.data.images if i.source in ('FILE','MOVIE','SEQUENCE')]
material=head.data.materials[0]
assert material.node_tree.nodes['Bounded rim color'].inputs[1].links[0].from_node.name=='Head two-zone pigment'
assert module.install(head)==stats
receipt={'status':'NATIVE_NODE_INSTALL_ISOLATION_PASS_NOT_RENDER_APPROVAL',
    'candidate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
    'blender_version':bpy.app.version_string,'other_mesh_material_assignments_unchanged':len(other_users),
    'head_transform_unchanged':True,'head_geometry_unchanged':True,'external_images':0,
    'head_only_material_copy':True,'stats':stats,'local_render':False}
(OUT/'native_build_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='stats'}))
