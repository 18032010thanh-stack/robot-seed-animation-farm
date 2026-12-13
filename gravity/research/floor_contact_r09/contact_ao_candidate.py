"""Private bounded contact-AO isolation; no directional-shadow claim.

The retained floor already contains an authored broad basin falloff. Limit
the additional native AO to local anatomical contact instead of stacking
a second body-sized dark region over that pigment. No camera/source-image
input, added geometry, compositor layer, or image mask is involved.
"""
import bpy
VERSION='gravity_private_floor_local_contact_ao_candidate_1'

def configure(scene,contact_distance=.08):
    if bpy.app.version[:3]!=(4,3,2):raise RuntimeError('Pinned Blender4.3.2 required')
    if not 0.<contact_distance<=.10:raise ValueError('This candidate only tests local contact AO')
    used={mat for obj in scene.objects if obj.type=='MESH' for mat in obj.data.materials if mat}
    copies={};rows=[]
    for material in used:
        if not (material.get('analytic_floor_field') and material.get('volume_contact_ao') and material.get('native_basin_floor_shadow')):
            continue
        ao=[n for n in material.node_tree.nodes if n.bl_idname=='ShaderNodeAmbientOcclusion']
        if len(ao)!=1:raise RuntimeError('Expected exactly one additional floor AO node')
        source=ao[0];copy=material.copy();copy.name=material.name+'_local_contact_research'
        target=copy.node_tree.nodes[source.name]
        old=float(target.inputs['Distance'].default_value)
        target.inputs['Distance'].default_value=contact_distance
        copy['gravity_contact_ao_candidate']=VERSION
        copy['gravity_contact_ao_visual_status']='UNRENDERED_REQUIRES_SOURCE_COMPARISON'
        copy['gravity_contact_ao_scope']='local_contact_only_authored_broad_basin_pigment_retained'
        copies[material]=copy
        rows.append({'original_material':material.name,'candidate_material':copy.name,
                     'old_distance_m':old,'new_distance_m':contact_distance,
                     'authored_basin_shadow_preserved':True,'ao_strength_unchanged':True})
    if not rows:raise RuntimeError('No expected overlapping basin-pigment/AO material found')
    affected=[]
    for obj in scene.objects:
        if obj.type!='MESH':continue
        changed=False
        for slot in obj.material_slots:
            if slot.material in copies:slot.material=copies[slot.material];changed=True
        if changed:affected.append(obj.name)
    return {'version':VERSION,'status':'PRIVATE_NATIVE_CONTACT_ISOLATION_NOT_VISUAL_PASS',
            'materials':rows,'affected_objects':affected,'added_geometry':0,
            'camera_or_image_inputs':0,'added_view_layers':0,'added_lights':0,
            'directional_cast_shadow_implemented':False,
            'reason':'Actual under-foot area is too dark while far foreground is close; isolate existing body-sized AO before adding directional shadow.'}
