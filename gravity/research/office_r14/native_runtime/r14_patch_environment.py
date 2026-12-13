from pathlib import Path
ROOT=Path('/workspace/scratch/0caf86e1af75/gravity_repo/gravity')
p=ROOT/'illustrated_office.py';s=p.read_text().replace('VERSION = "office_native_r13_1"','VERSION = "office_native_r14_1"')
start=s.index("    if name in {'neutral architecture'")
end=s.index("    if ceiling:\n        noise=",start)
soft='''    if name in {'neutral architecture','chair cool','chair ochre','desk cool','desk warm',
                'partition cool','partition warm','floor40 wall','column cool return',
                'column warm face','carpet'}:
        # R14: one soft illumination field attached to actual surfaces. The
        # former LESS_THAN/fract stencil made every face a hard yellow cut.
        # Aperture transport is a smooth finite-width band; spatial falloff
        # and surface orientation control its restrained shared pigment.
        direction=_node(t,'ShaderNodeVectorMath','Window aperture world coordinate')
        direction.operation='DOT_PRODUCT';direction.inputs[1].default_value=(-.48,1.,.50)
        t.links.new(geometry.outputs['Position'],direction.inputs[0])
        phase=_node(t,'ShaderNodeMath','Window aperture spatial frequency');phase.operation='MULTIPLY';phase.inputs[1].default_value=2*math.pi/4.8
        t.links.new(direction.outputs['Value'],phase.inputs[0])
        wave=_node(t,'ShaderNodeMath','Continuous aperture falloff');wave.operation='COSINE';t.links.new(phase.outputs[0],wave.inputs[0])
        norm=_node(t,'ShaderNodeMath','Unit aperture irradiance');norm.operation='MULTIPLY_ADD';norm.inputs[1].default_value=.5;norm.inputs[2].default_value=.5
        t.links.new(wave.outputs[0],norm.inputs[0])
        aperture=_node(t,'ShaderNodeMath','Soft window penumbra');aperture.operation='POWER';aperture.inputs[1].default_value=7.
        t.links.new(norm.outputs[0],aperture.inputs[0])
        falloff=_node(t,'ShaderNodeMapRange','Window light spatial reach');falloff.clamp=True;falloff.interpolation_type='SMOOTHSTEP'
        falloff.inputs['From Min'].default_value=.5;falloff.inputs['From Max'].default_value=10.
        falloff.inputs['To Min'].default_value=.64;falloff.inputs['To Max'].default_value=.06
        t.links.new(sep.outputs['X'],falloff.inputs['Value'])
        nsep=_node(t,'ShaderNodeSeparateXYZ','Surface light orientation');t.links.new(geometry.outputs['Normal'],nsep.inputs[0])
        face=_node(t,'ShaderNodeMath','Upward light reception');face.operation='MAXIMUM';face.inputs[1].default_value=0.
        t.links.new(nsep.outputs['Z'],face.inputs[0])
        orient=_node(t,'ShaderNodeMath','Surface illumination weight');orient.operation='MULTIPLY_ADD';orient.inputs[1].default_value=.42;orient.inputs[2].default_value=.40
        t.links.new(face.outputs[0],orient.inputs[0])
        mask=_node(t,'ShaderNodeMath','Aperture distance product');mask.operation='MULTIPLY';t.links.new(aperture.outputs[0],mask.inputs[0]);t.links.new(falloff.outputs['Result'],mask.inputs[1])
        strength=_node(t,'ShaderNodeMath','Shared soft surface illumination');strength.operation='MULTIPLY';t.links.new(mask.outputs[0],strength.inputs[0]);t.links.new(orient.outputs[0],strength.inputs[1])
        wash=_node(t,'ShaderNodeMixRGB','World attached window pigment wash')
        t.links.new(strength.outputs[0],wash.inputs[0]);t.links.new(pigment,wash.inputs[1]);wash.inputs[2].default_value=linear_rgba('ead4a7')
        pigment=wash.outputs[0]
'''
s=s[:start]+soft+s[end:]
# A semantic under-desk material, not a dark patch covering incorrect geometry.
s=s.replace("(.055,length-.12,top-.07),6,edge=0)","(.055,length-.12,top-.07),32,edge=0)")
# All observed primary columns remain; the near architectural face has an
# independent observed floor contact instead of an invented periodic index.
s=s.replace('for i in range(-1 if lower else 0,9):','for i in range(0,9):')
needle='    # Three furniture banks, using shared chair/lamp meshes rather than copies\n'
near='''    if lower:
        near=state['contract'].get('r14_layout',{}).get('lower_near_architectural_face',{})
        corner=near.get('observed_right_back_floor_corner',[1.3159585881388232,-.6789651831627882,z])
        width,depth=near.get('width',.82),near.get('depth',.80)
        b.box((corner[0]-width/2,corner[1]-depth/2,z+ceiling_height/2),
              (width,depth,ceiling_height),31,edge=0,width=.009)
        # Sparse real architectural joints seen on the near dark face.
        for zz in (.17,1.42,2.78):
            b.line((corner[0]-.002,corner[1]-depth,z+zz),(corner[0]-.002,corner[1],z+zz),.004,18)
'''
assert needle in s;s=s.replace(needle,near+needle)
start=s.index('    # Native diagonal amber pigment on physical surfaces.')
end=s.index('    objects.append(b.object(collection,',start)
s=s[:start]+'''    # R14 uses the common native surface irradiance field. Opaque yellow
    # floor/window strip meshes were duplicate hard stencils and are removed.
'''+s[end:]
# Better separation between source shadow furniture and lit working planes.
s=s.replace("('floor40 wall','828298')","('floor40 wall','706b80')")
s=s.replace("('floor40 number','a7a8c7')","('floor40 number','9b99b4')")
s=s.replace("('opaque window return','6f6757')]","('opaque window return','6f6757'),('near structural blue face','141b43'),('underdesk blue shadow','29304f')]")
# Restore a clearly visible soft neutral fixture glow.
s=s.replace("'To Min'].default_value = .52","'To Min'].default_value = .68")
s=s.replace("_transparent_glow('ceiling soft halo','a6a5b5',.85)","_transparent_glow('ceiling soft halo','b9b7c4',1.)")
p.write_text(s)
print('patched',p)
