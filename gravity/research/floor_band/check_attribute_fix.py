"""One bounded native build and exact old geometry comparison; no render."""
import bpy,sys,json,hashlib,importlib.util,struct,time
from pathlib import Path
root=Path('/workspace/scratch/21938aeb3c20');repo=root/'gravity_repo';folder=root/'private_qa/r06_floor_band'
sys.path[:0]=[str(repo),str(repo/'gravity'),str(repo/'gravity/legacy_contours')]
import native_canvas
sys.modules['ink']=native_canvas
from gravity.volumetric.camera import make_camera
from gravity.volumetric import environment
spec=importlib.util.spec_from_file_location('gravity.volumetric.environment_band_candidate',folder/'environment_candidate.py')
candidate=importlib.util.module_from_spec(spec);spec.loader.exec_module(candidate)
started=time.perf_counter();bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
cam=make_camera(scene);room=candidate.build_chamber(scene,cam)
bank=next(o for o in room['objects'] if o.name.startswith('basin_rear_connected'))
attr=bank.data.color_attributes.get('BasinPigment')
assert attr is not None and attr.domain=='CORNER' and attr.data_type=='FLOAT_COLOR'
colors=[tuple(c.color) for c in attr.data]
assert len(colors)==len(bank.data.loops) and all(sum(c[:3])>0. for c in colors)
missing=[]
for obj in room['objects']:
    if obj.type!='MESH':continue
    for mat in obj.data.materials:
        for node in mat.node_tree.nodes:
            if node.bl_idname=='ShaderNodeVertexColor' and node.layer_name not in obj.data.color_attributes:
                missing.append([obj.name,mat.name,node.layer_name])
assert not missing

def mesh_digest(mesh):
    h=hashlib.sha256()
    for v in mesh.vertices:h.update(struct.pack('<3f',*v.co))
    for p in mesh.polygons:h.update(struct.pack('<I',len(p.vertices)));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
    for layer in mesh.uv_layers:
        h.update(layer.name.encode())
        for d in layer.data:h.update(struct.pack('<2f',*d.uv))
    depth=mesh.attributes.get('ChamberDesignDepth')
    if depth:
        for d in depth.data:h.update(struct.pack('<f',d.value))
    return h.hexdigest()

names=('basin_rear_connected_01267','fill_01266','fill_01265')
new={name:bpy.data.objects[name] for name in names}
saved=root/'private_qa/volume_r06_b001/outputs/volume-ffd5074c7a3f2b8b/rise_8058_8058_animated.blend'
with bpy.data.libraries.load(str(saved),link=False) as (data_from,data_to):
    assert all(n in data_from.objects for n in names)
    data_to.objects=list(names)
old={name:obj for name,obj in zip(names,data_to.objects)}
comparisons=[]
for name in names:
    a,b=mesh_digest(new[name].data),mesh_digest(old[name].data)
    comparisons.append({'object':name,'candidate_geometry_uv_depth_sha256':a,'saved_actual_geometry_uv_depth_sha256':b,'exact_match':a==b})
assert all(x['exact_match'] for x in comparisons)

# The native source mesh remains a data-block after transfer. At this bank
# no room seam clips a triangle, so source corner pigments should copy exactly.
native=[m for m in bpy.data.meshes if m!=bank.data and m.color_attributes.get('BasinPigment') and len(m.loops)==len(bank.data.loops)]
native_match=[]
for mesh in native:
    original=[tuple(c.color) for c in mesh.color_attributes['BasinPigment'].data]
    error=max(abs(a-b) for ca,cb in zip(colors,original) for a,b in zip(ca,cb))
    native_match.append({'mesh':mesh.name,'maximum_corner_color_error':error})
assert any(x['maximum_corner_color_error']==0. for x in native_match)
report={'status':'BOUNDED_ATTRIBUTE_PRESERVATION_PASS_NOT_RENDERED',
        'source_hashes':json.loads((folder/'patch_identity.json').read_text()),
        'actual_blend':str(saved),'actual_blend_sha256':hashlib.sha256(saved.read_bytes()).hexdigest(),
        'bank':{'object':bank.name,'material':bank.data.materials[0].name,'attribute':attr.name,'type':attr.data_type,'domain':attr.domain,'corners':len(colors),
                'linear_rgb_min':[min(c[i] for c in colors) for i in range(3)],'linear_rgb_max':[max(c[i] for c in colors) for i in range(3)]},
        'missing_required_vertex_color_attributes':missing,'exact_geometry_comparisons':comparisons,'native_pigment_comparisons':native_match,
        'scope':'One full native chamber build, missing material color-attribute checks, exact native bank pigment equality and exact geometry/UV/depth comparison against three saved actual R06 meshes. No actor or camera fitting, no source pixels, no rendering.',
        'limits':['Observed black pixels require actual GitHub canary confirmation after repair.','Front lip remains at inferred6.5cm and rear bank at floor plane; this patch deliberately does not redesign contact geometry.','Foot glint width, contact depth, directional shadow and floor texture fidelity remain separate.'],
        'seconds':time.perf_counter()-started}
(folder/'attribute_fix_build_only.json').write_text(json.dumps(report,indent=2)+'\n')
print('BANK_ATTRIBUTE_FIX',json.dumps(report),flush=True)
