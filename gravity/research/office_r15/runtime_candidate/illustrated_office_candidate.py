"""Native illustrated OFFICE environment for exact Gravity source frames309–354.

A+B+C+D contract: actual 3D architecture/furniture, material-tinted world-space
contours, procedural pigment and editable native impact geometry. No image,
reference texture, raster backdrop, or AI V2 dependency is used.

Public API::
    state = build(scene, 309)              # no rendering and no factory reset
    receipt = set_frame(state, 330)        # global source frame, not local time
    set_frame(state, 330, keyframe=True)   # editable animation checkpoint
    metrics = validate(state)             # structural evidence only

Actors are deliberately an explicit integration dependency. The two contact
Empty objects preserve the window-wall placement contract; they are NOT a
substitute for hero/protagonist geometry and cannot satisfy a final gate.
Render this module only through the project's GitHub Actions driver.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from volumetric.materials import linear_rgba

ROOT = Path(__file__).resolve().parents[3]
CONTRACT_PATH = Path(__file__).resolve().parent / "office_contract.json"
VERSION = "office_native_r15_candidate_1"
FRAME_SCOPE = (309, 354)
REFERENCE_SHA256 = "b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b"
INK = "3d354f"


def _contract():
    value = json.loads(CONTRACT_PATH.read_text())
    if value["source_sha256"] != REFERENCE_SHA256 or tuple(value["scope"]) != FRAME_SCOPE:
        raise ValueError("Office contract has an unrecognized source identity or scope")
    return value


def source_id():
    digest = hashlib.sha256()
    for path in (Path(__file__), CONTRACT_PATH, ROOT / "volumetric" / "materials.py"):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        digest.update(path.read_bytes())
    return digest.hexdigest()


def _node(tree, kind, name):
    node = tree.nodes.new(kind)
    node.name = name
    node.label = name
    return node


def _paint(name, color, *, far=True, ao=0.0, checker=False, ceiling=False):
    """Camera pigment with real AO and non-camera diffuse shadow surfaces.

    The floor/ceiling grid and distant blue are analytic world-position fields.
    They are attached to geometry and therefore retain parallax and occlusion.
    No view-facing pigment layer or image input is present.
    """
    mat = bpy.data.materials.new("OFFICE " + name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    mat["gravity_material_version"] = VERSION
    mat["gravity_image_inputs"] = 0
    mat["gravity_color_input"] = "sRGB_converted_once_to_scene_linear"
    mat["gravity_visual_status"] = "UNREVIEWED_NATIVE_CANDIDATE"
    mat.diffuse_color = linear_rgba(color)
    t = mat.node_tree
    out = _node(t, "ShaderNodeOutputMaterial", "Surface")
    emit = _node(t, "ShaderNodeEmission", "Illustrated camera pigment")
    emit.inputs["Color"].default_value = linear_rgba(color)
    emit.inputs["Strength"].default_value = 1.0
    rgb = _node(t, "ShaderNodeRGB", "sRGB palette converted once")
    rgb.outputs[0].default_value = linear_rgba(color)
    pigment = rgb.outputs[0]
    geometry = _node(t, "ShaderNodeNewGeometry", "World surface geometry")
    sep = _node(t, "ShaderNodeSeparateXYZ", "World coordinates")
    t.links.new(geometry.outputs["Position"], sep.inputs[0])
    if checker:
        tex = _node(t, "ShaderNodeTexChecker", "Native carpet tiles")
        tex.inputs["Color1"].default_value = linear_rgba("858392")
        tex.inputs["Color2"].default_value = linear_rgba("777785")
        tex.inputs["Scale"].default_value = .85
        t.links.new(geometry.outputs["Position"], tex.inputs["Vector"])
        pigment = tex.outputs["Color"]
    if ceiling:
        masks = []
        for component in ("X", "Y"):
            scale = _node(t, "ShaderNodeMath", component + " tile pitch")
            scale.operation = "DIVIDE"
            scale.inputs[1].default_value = 1.2
            t.links.new(sep.outputs[component], scale.inputs[0])
            fract = _node(t, "ShaderNodeMath", component + " tile fraction")
            fract.operation = "FRACT"
            t.links.new(scale.outputs[0], fract.inputs[0])
            edge = _node(t, "ShaderNodeMath", component + " fine tile seam")
            edge.operation = "LESS_THAN"
            edge.inputs[1].default_value = .011
            t.links.new(fract.outputs[0], edge.inputs[0])
            masks.append(edge.outputs[0])
        maximum = _node(t, "ShaderNodeMath", "Ceiling seam union")
        maximum.operation = "MAXIMUM"
        t.links.new(masks[0], maximum.inputs[0]); t.links.new(masks[1], maximum.inputs[1])
        mix = _node(t, "ShaderNodeMixRGB", "Subordinate ceiling grid")
        t.links.new(maximum.outputs[0], mix.inputs[0])
        t.links.new(pigment, mix.inputs[1])
        mix.inputs[2].default_value = linear_rgba("7d735e")
        pigment = mix.outputs[0]
    if name in {'neutral architecture','chair cool','chair ochre','desk cool','desk warm',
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
    if ceiling:
        noise=_node(t,'ShaderNodeTexNoise','Native ceiling pigment variation')
        noise.inputs['Scale'].default_value=1.9;noise.inputs['Detail'].default_value=2.2
        noise.inputs['Roughness'].default_value=.65
        t.links.new(geometry.outputs['Position'],noise.inputs['Vector'])
        amount=_node(t,'ShaderNodeMapRange','Subtle painted ceiling modulation')
        amount.inputs['To Min'].default_value=.91;amount.inputs['To Max'].default_value=1.06
        t.links.new(noise.outputs['Fac'],amount.inputs['Value'])
        mottled=_node(t,'ShaderNodeMixRGB','Native pigment on real ceiling')
        mottled.blend_type='MULTIPLY';mottled.inputs[0].default_value=1.
        t.links.new(pigment,mottled.inputs[1]);t.links.new(amount.outputs['Result'],mottled.inputs[2]);pigment=mottled.outputs[0]
        seam=_node(t,'ShaderNodeMixRGB','Ceiling grid retained above broad illumination')
        seam.blend_type='MULTIPLY';t.links.new(maximum.outputs[0],seam.inputs[0])
        t.links.new(pigment,seam.inputs[1]);seam.inputs[2].default_value=(.93,.91,.85,1)
        pigment=seam.outputs[0]
    if ao:
        occ = _node(t, "ShaderNodeAmbientOcclusion", "Geometry contact occlusion")
        occ.inputs["Distance"].default_value = .35
        occ.samples = 8
        remap = _node(t, "ShaderNodeMapRange", "Restrained illustrated contact shade")
        remap.inputs["From Min"].default_value = 0
        remap.inputs["From Max"].default_value = 1
        remap.inputs["To Min"].default_value = 1.0 - ao
        remap.inputs["To Max"].default_value = 1.0
        t.links.new(occ.outputs["AO"], remap.inputs["Value"])
        mul = _node(t, "ShaderNodeMixRGB", "Pigment contact modulation")
        mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1
        t.links.new(pigment, mul.inputs[1]); t.links.new(remap.outputs["Result"], mul.inputs[2])
        pigment = mul.outputs[0]
    if far:
        distance = _node(t, "ShaderNodeMapRange", "World depth blue recession")
        distance.clamp = True
        distance.inputs["From Min"].default_value = 8
        distance.inputs["From Max"].default_value = 42
        distance.inputs["To Min"].default_value = 0
        distance.inputs["To Max"].default_value = .91
        t.links.new(sep.outputs["Y"], distance.inputs["Value"])
        haze = _node(t, "ShaderNodeMixRGB", "Distant office pigment")
        t.links.new(distance.outputs["Result"], haze.inputs[0]); t.links.new(pigment, haze.inputs[1])
        haze.inputs[2].default_value = linear_rgba("131b43")
        pigment = haze.outputs[0]
    t.links.new(pigment, emit.inputs["Color"])
    diffuse = _node(t, "ShaderNodeBsdfDiffuse", "Real diffuse shadow surface")
    diffuse.inputs["Color"].default_value = linear_rgba(color)
    diffuse.inputs["Roughness"].default_value = .9
    path = _node(t, "ShaderNodeLightPath", "Separate illustration from illumination")
    switch = _node(t, "ShaderNodeMixShader", "Camera only art")
    t.links.new(path.outputs["Is Camera Ray"], switch.inputs[0])
    t.links.new(diffuse.outputs[0], switch.inputs[1]); t.links.new(emit.outputs[0], switch.inputs[2])
    t.links.new(switch.outputs[0], out.inputs["Surface"])
    return mat


def _transparent_glow(name, color, strength=1.0):
    mat = bpy.data.materials.new("OFFICE " + name)
    mat.use_nodes = True
    t = mat.node_tree; t.nodes.clear()
    out = _node(t, "ShaderNodeOutputMaterial", "Surface")
    transparent = _node(t, "ShaderNodeBsdfTransparent", "Invisible outside halo")
    emit = _node(t, "ShaderNodeEmission", "Native fixture halo")
    emit.inputs["Color"].default_value = linear_rgba(color)
    emit.inputs["Strength"].default_value = strength
    uv = _node(t, "ShaderNodeTexCoord", "Native geometric UV")
    distance = _node(t, "ShaderNodeVectorMath", "Circular light falloff")
    distance.operation = "DISTANCE"; distance.inputs[1].default_value = (.5, .5, 0)
    t.links.new(uv.outputs["UV"], distance.inputs[0])
    ramp = _node(t, "ShaderNodeMapRange", "Soft illustrated light pool")
    ramp.clamp = True; ramp.interpolation_type = "SMOOTHSTEP"
    ramp.inputs["From Min"].default_value = .15; ramp.inputs["From Max"].default_value = .5
    ramp.inputs["To Min"].default_value = .68; ramp.inputs["To Max"].default_value = 0
    t.links.new(distance.outputs["Value"], ramp.inputs["Value"])
    mix = _node(t, "ShaderNodeMixShader", "Halo alpha")
    t.links.new(ramp.outputs["Result"], mix.inputs[0])
    t.links.new(transparent.outputs[0], mix.inputs[1]); t.links.new(emit.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs["Surface"])
    mat["gravity_image_inputs"] = 0
    return mat


class _Mesh:
    """Batched world geometry and material-tinted cylindrical edge strokes."""
    def __init__(self, materials):
        self.materials = list(materials)
        self.vertices = []
        self.faces = []
        self.indices = []

    def face(self, points, mat=0):
        start = len(self.vertices)
        self.vertices.extend(tuple(float(c) for c in p) for p in points)
        self.faces.append(tuple(range(start, start + len(points))))
        self.indices.append(mat)

    def line(self, a, b, width=.006, mat=0, sides=5):
        a, b = Vector(a), Vector(b)
        axis = b - a
        if axis.length < 1e-7:
            return
        axis.normalize()
        seed = Vector((0, 0, 1)) if abs(axis.z) < .9 else Vector((0, 1, 0))
        u = axis.cross(seed).normalized(); v = axis.cross(u).normalized()
        ring_a = [a + width * (u * math.cos(2*math.pi*i/sides) + v * math.sin(2*math.pi*i/sides)) for i in range(sides)]
        ring_b = [p + (b-a) for p in ring_a]
        for i in range(sides):
            j = (i+1) % sides
            self.face([ring_a[i], ring_a[j], ring_b[j], ring_b[i]], mat)

    def polyline(self, points, width=.006, mat=0, cyclic=False):
        for a, b in zip(points, points[1:]):
            self.line(a, b, width, mat)
        if cyclic and len(points) > 2:
            self.line(points[-1], points[0], width, mat)

    def box(self, center, size, mat=0, *, edge=None, width=.006, face_mats=None):
        x, y, z = center; a, b, c = (s/2 for s in size)
        p = [(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c),
             (x-a,y-b,z+c),(x+a,y-b,z+c),(x+a,y+b,z+c),(x-a,y+b,z+c)]
        faces = [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
        for i, face in enumerate(faces):
            self.face([p[j] for j in face], face_mats[i] if face_mats else mat)
        if edge is not None:
            for a, b in ((0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)):
                self.line(p[a], p[b], width, edge)

    def object(self, collection, name):
        mesh = bpy.data.meshes.new(name + " Geometry")
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.materials.clear()
        for mat in self.materials:
            mesh.materials.append(mat)
        for polygon, idx in zip(mesh.polygons, self.indices):
            polygon.material_index = idx
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        obj["gravity_native_geometry"] = True
        obj["gravity_reference_pixels"] = 0
        obj["gravity_no_outline"] = True  # this module already owns its edge hierarchy
        return obj


def _quad_uv(obj):
    uv = obj.data.uv_layers.new(name="NativeHaloUV")
    for polygon in obj.data.polygons:
        for loop_index, coord in zip(polygon.loop_indices, ((0,0),(1,0),(1,1),(0,1))):
            uv.data[loop_index].uv = coord


def _instance(collection, mesh, name, location=(0,0,0), angle=0):
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location; obj.rotation_euler.z = angle
    obj["gravity_native_geometry"] = True; obj["gravity_no_outline"] = True
    return obj


def _chair_mesh(mats):
    # Local +X points into a desk; a tall rectangular back is source-specific.
    b = _Mesh(mats)
    b.box((0,0,.12),(.73,.72,.09),3,edge=0)
    b.box((0,0,.31),(.095,.095,.34),2,edge=0)
    b.box((.04,0,.50),(.70,.70,.10),3,edge=0)
    b.box((-.30,0,1.02),(.09,.70,1.02),2,edge=0,face_mats=[2,2,3,2,3,2])
    b.box((-.241,0,.79),(.012,.61,.028),0)
    for y in (-.41,.41):
        b.box((.05,y,.73),(.66,.085,.065),3,edge=0)
        b.box((-.12,y,.61),(.06,.06,.25),2,edge=0)
    # The joined topology is reusable; no image billboards or unrelated asset.
    return b


def _lamp_mesh(mats):
    b = _Mesh(mats)
    b.box((0,0,.025),(.34,.30,.05),3,edge=0,width=.004)
    b.box((.11,0,.34),(.045,.045,.64),3,edge=0,width=.004)
    b.box((-.08,0,.66),(.42,.045,.045),3,edge=0,width=.004)
    # Angular four-panel trapezoid shade, matching the drawn office design.
    bottom = [(-.47,-.18,.40),(-.12,-.18,.40),(-.12,.18,.40),(-.47,.18,.40)]
    top = [(-.37,-.075,.64),(-.22,-.075,.64),(-.22,.075,.64),(-.37,.075,.64)]
    for i in range(4):
        j = (i+1)%4
        b.face([bottom[i],bottom[j],top[j],top[i]],3 if i in (0,3) else 2)
        b.polyline([bottom[i],top[i]],.004,0)
    b.polyline(bottom,.004,0,True); b.polyline(top,.004,0,True)
    return b


def _fixture(collection, mats, name, center, halo_material, *, lit=True, size=(.71,1.66), angle=0.):
    b = _Mesh(mats)
    face_index=9 if lit else 25
    if lit and name.startswith('OFFICE Floor0 ') and name.rsplit('-',1)[-1] in ('0','1'):
        appearance=mats[9].copy();appearance.name=name+' source appearance';appearance['gravity_fixture_pigment_track']='floor0_near';b.materials.append(appearance);face_index=len(b.materials)-1
    b.box((0,0,0), (*size,.035), face_index, edge=0, width=.007)
    obj = b.object(collection,name)
    obj.location=center;obj.rotation_euler.z=angle
    if not lit:return [obj]
    halo = _Mesh([halo_material])
    halo.face([(-1.15,-1.9,.012),(1.15,-1.9,.012),
               (1.15,1.9,.012),(-1.15,1.9,.012)])
    h = halo.object(collection,name+" ceiling glow")
    _quad_uv(h);h.location=center;h.rotation_euler.z=angle
    return [obj,h]


def _table_bank(b, x, y, z, *, length=6.5, width=2.75, top=.76,
                divider_top=1.435,back_top=None,warmth=False,back_material=7,back_thickness=.055):
    # The two sides have distinct source pigments; a whole tan table erased
    # the source's cool left worktop and warm right worktop separation.
    b.box((x-width/4,y+length/2,z+top),(width/2,length,.075),4,edge=0)
    b.box((x+width/4,y+length/2,z+top),(width/2,length,.075),5 if warmth else 4,edge=0)
    # Opposing under-desk panels and metal runners are actual depth geometry.
    for side in (-1,1):
        b.box((x+side*(width/2-.195),y+length/2,z+top/2),(.055,length-.12,top-.07),32,edge=0)
        for yy in (y+.18,y+length-.18):
            b.box((x+side*(width/2-.275),yy,z+.10),(.12,.52,.07),2,edge=0)
    divider_low=top+.005;divider_height=divider_top-divider_low
    b.box((x,y+length/2,z+(divider_top+divider_low)/2),(.055,length,divider_height),6,edge=0)
    for yy in (y+length,):
        back=divider_top if back_top is None else back_top
        b.box((x,yy,z+(back+divider_low)/2),(width,back_thickness,back-divider_low),back_material,edge=0)
    # Small attached paper rectangles have thinner colored edges than props.
    for i in range(max(3,int(length/.85))):
        yy = y+.45+i*.77
        zz = z+divider_low+divider_height*.5+(.10 if i%2 else -.09)
        sx = x-.030
        w,h = (.11,.20) if i%3 else (.16,.23)
        points=[(sx,yy-w/2,zz-h/2),(sx,yy+w/2,zz-h/2),
                (sx,yy+w/2,zz+h/2),(sx,yy-w/2,zz+h/2)]
        b.face(points,8); b.polyline(points,.003,0,True)


def _floor40_room(b,z,layout,contract):
    xl=layout.get('room_left_x',5.725);xr=layout.get('room_right_x',9.425)
    front=layout.get('room_front_y',8.);depth=layout.get('room_depth',8.);height=3.4
    b.box(((xl+xr)/2,front+depth/2,z+height/2),(xr-xl,depth,height),10,edge=0,width=.009,
          face_mats=[10,10,6,10,10,10])
    # Confirmed source topology: the right wall runs FORWARD from the40
    # facade toward the camera. It is actual opaque architecture and carries
    # the circular plaque on its interior face, not a floating sign in sky.
    near_y=-7.0
    b.box((xr+.075,(near_y+front)/2,z+height/2),(.15,front-near_y,height),34,edge=0,width=.009)
    sx=layout.get('sign_x',7.46);sz=z+layout.get('sign_z',2.08)
    sw=layout.get('sign_width',2.3);sh=layout.get('sign_height',1.52)
    b.box((sx,front-.038,sz),(sw,.05,sh),35,edge=0,width=.012)
    face_y=front-.068;base_z=sz-sh*.32
    scale_x=sw*.38/.88;scale_z=sh*.69/1.04;origin_x=sx-sw*.37
    def digit(points):b.face([(origin_x+x*scale_x,face_y,base_z+h*scale_z) for x,h in points],12)
    digit([(0,.42),(.51,1.04),(.78,1.04),(.30,.43)])
    digit([(0,.42),(.88,.42),(.88,.22),(0,.22)])
    digit([(.54,.72),(.77,.72),(.77,0),(.54,0)])
    outer=[];inner=[];cx=sx+sw*.22;cz=sz+sh*.014
    for i in range(48):
        angle=2*math.pi*i/48
        outer.append((cx+sw*.17*math.cos(angle),face_y,cz+sh*.35*math.sin(angle)))
        inner.append((cx+sw*.087*math.cos(angle),face_y-.001,cz+sh*.204*math.sin(angle)))
    for i in range(48):j=(i+1)%48;b.face([outer[i],outer[j],inner[j],inner[i]],12)
    values=_camera_values(contract,330)
    def wall_plaque(points,support,ring=False):
        pts=[_native_point(values,*q,**support) for q in points]
        b.face(pts,11);b.polyline(pts,.009,0,True)
        if ring:
            center=sum(pts,Vector())/4;horizontal=((pts[1]-pts[0])+(pts[2]-pts[3]))*.25
            vertical=((pts[0]-pts[3])+(pts[1]-pts[2]))*.25
            contour=[center+horizontal*.62*math.cos(i*2*math.pi/64)+vertical*.65*math.sin(i*2*math.pi/64) for i in range(65)]
            b.polyline(contour,.012,13)
    wall_plaque([[1772,454],[1876,447],[1876,659],[1772,647]],{'x':xr-.014},True)
    wall_plaque([[1104,486],[1122,481],[1122,618],[1104,624]],{'x':xl-.014},True)
    wall_plaque([[869,767],[993,764],[992,873],[871,872]],{'y':layout.get('foreground_back_y',-.3)-.035},True)


def _plant(b,z,y_shift=0.):
    # A narrow native polygon-leaf plant seen by the first floor40 column.
    b.box((2.75,y_shift,z+.25),(.50,.50,.48),6,edge=0,width=.005)
    for i in range(13):
        a=2*math.pi*i/13
        length=.75+.25*math.sin(i*2.7)
        root=Vector((2.75,y_shift,z+.50))
        mid=root+Vector((.28*math.cos(a),.28*math.sin(a),length*.9))
        tip=root+Vector((.72*math.cos(a),.72*math.sin(a),length*.55))
        cross=Vector((-.10*math.sin(a),.10*math.cos(a),0))
        pts=[root-cross*.3,mid-cross,tip,mid+cross]
        b.face(pts,14 if i%3 else 15);b.polyline(pts,.006,0,True)
        b.line(root,tip,.003,15)


def _build_floor(state, level):
    collection,mats=state['collection'],state['materials']
    z=-4.5*level
    corridor=level==1
    lower=level==2
    layout=(state['contract'].get('r13_layout',{}).get('lower_floor',{}) if lower else state['contract'].get('r14_layout',{}).get('floor0',{}))
    corridor_layout=state['contract'].get('r14_layout',{}).get('corridor',{})
    calibrated=not corridor
    ceiling_height=3.94 if lower else 3.7
    window_pitch=float(layout.get('window_pitch',1.7028142104)) if calibrated else 2.4
    b=_Mesh(mats)
    # Open front edge is a deliberate cutaway needed to see the lower storey
    # through the source slab transition. It never uses a reference plate.
    b.box((10.75,38.25,z-.12),(21.5,79.5,.24),16)
    b.box((10.75,38.25,z+ceiling_height+.04),(21.5,79.5,.08),27 if lower else (28 if corridor else 17))
    # Dark structural section crosses the image during each downward wipe.
    # Its depth, seams and light ticks are actual editable 3D geometry.
    if level in (0,1):
        b.box((8,-1.51,z-.40),(56,.12,.80),18,edge=0,width=.006)
        for x in range(-20,37):
            b.line((x,-1.578,z-.77),(x,-1.578,z-.04),.004,19)
        for x in range(-20,37,2):
            b.box((x+.55,-1.585,z-.68),(1.05,.018,.075),20)
    # Window wall has its own native topology so impact deformation cannot
    # be mistaken for a camera/furniture fit.
    window=_Mesh(mats)
    for i in range(-1,34):
        yy=i*window_pitch
        window.box((0,yy,z+ceiling_height/2),(.18,.13,ceiling_height),1,edge=0,width=.006)
    for zz,thick in ((.09,.17),(1.15 if lower else .91,.20),(ceiling_height-.07,.15)):
        # Segment rails at bay boundaries to carry the same native window
        # deformation as their posts, rather than shearing an unsplit quad.
        for j in range(-1,34):window.box((0,(j+.5)*window_pitch,z+zz),(.19,window_pitch,thick),1,edge=0,width=.006)
    first_col=corridor_layout.get('column_y',2.5) if corridor else layout.get('column_y',9.50765)
    for i in range(0,9):
        yy=first_col+i*(corridor_layout.get('column_pitch',8.4) if corridor else layout.get('column_pitch',5.96))
        b.box((corridor_layout.get('column_x',1.35) if corridor else layout.get('column_x',1.40368),yy,z+ceiling_height/2),
              (corridor_layout.get('column_width',.78) if corridor else layout.get('column_width',.89746),corridor_layout.get('column_depth',.90) if corridor else layout.get('column_depth',.69108),ceiling_height),1,edge=0,width=.009,
              face_mats=[1,33,21,1,22,1])
    if lower:
        near=state['contract'].get('r14_layout',{}).get('lower_near_architectural_face',{})
        corner=near.get('observed_right_back_floor_corner',[1.3159585881388232,-.6789651831627882,z])
        width,depth=near.get('width',.82),near.get('depth',.80)
        b.box((corner[0]-width/2,corner[1]-depth/2,z+ceiling_height/2),
              (width,depth,ceiling_height),31,edge=0,width=.009)
        # Sparse real architectural joints seen on the near dark face.
        for zz in (.17,1.42,2.78):
            b.line((corner[0]-.002,corner[1]-depth,z+zz),(corner[0]-.002,corner[1],z+zz),.004,18)
    # Three furniture banks, using shared chair/lamp meshes rather than copies
    # of source appearance. Only source-visible layout families are built.
    centers=(corridor_layout['central_bank_x'],12.0,18.0) if corridor else (layout.get('table_x',4.47895),10.9,17.2)
    first_y=corridor_layout['central_near_y'] if corridor else layout.get('table_y',.68923)
    window_obj=window.object(collection,f'OFFICE Floor{level} native window assembly')
    objects=[window_obj]
    if level==0:_window_rupture_deformation(state,window_obj,window_pitch)
    for row in range(8):
        yy=first_y+row*(corridor_layout['central_row_pitch'] if corridor else layout.get('row_pitch',6.17554))
        for bank,x in enumerate(centers):
            if corridor and bank==1 and row<2:
                continue  # occupied by the source floor40 wall block
            _table_bank(b,x,yy,z,length=layout.get('table_length',4.37554) if calibrated else corridor_layout['central_length'],
                        width=layout.get('table_width',2.51855) if calibrated else corridor_layout['central_width'],top=layout.get('table_top',.84759) if calibrated else corridor_layout['central_worktop'],
                        divider_top=layout.get('divider_top',1.41501) if calibrated else corridor_layout['central_divider_top'],
                        back_top=None if calibrated else corridor_layout['central_back_top'],warmth=(bank%2==0))
            for step in ((layout.get('chair_first_step',.9),layout.get('chair_first_step',.9)+1.8) if calibrated else (1.15,3.30)):
                for side in (-1,1):
                    angle=0 if side<0 else math.pi
                    chair=_instance(collection,state['chair_mesh'],
                        f'OFFICE Floor{level} chair {row}-{bank}-{step}-{side}',
                        (x+side*(layout.get('chair_side_offset',2.12) if calibrated else 2.12),yy+step,z),angle)
                    chair.scale.z=layout.get('chair_scale_z',.95) if calibrated else corridor_layout['chair_scale_z']
                    if corridor:chair.scale.y=corridor_layout['chair_scale_y']
                    if calibrated:chair.scale.y=layout.get('chair_scale_y',1.)
                    objects.append(chair)
            for step in ((layout.get('table_length',3.5)*.54,) if calibrated else (corridor_layout['central_length']-.50,)):
                for side in (-1,1):
                    lamp=_instance(collection,state['lamp_mesh'],
                        f'OFFICE Floor{level} angle lamp {row}-{bank}-{step}-{side}',
                        (x+side*.85,yy+step,z+(layout.get('table_top',.84759)+.04241 if calibrated else corridor_layout['central_worktop']+.042)),0 if side<0 else math.pi)
                    if calibrated:lamp.scale=(.82,)*3
                    objects.append(lamp)
    if lower:
        # Source-visible opaque facade return behind two glazing bays. This
        # is actual thickness behind the mullions, not a painted window plate.
        b.box((-.31,5.90,z+ceiling_height/2),(.44,2.30,ceiling_height),29,edge=0,width=.006)
        b.box((-.31,8.10,z+ceiling_height/2),(.44,2.10,ceiling_height),30,edge=0,width=.006)
    if corridor:
        front=corridor_layout;fx=front.get('foreground_x',4.2);by=front.get('foreground_back_y',-.3)
        _table_bank(b,fx,by-4.70,z,length=4.70,width=front.get('foreground_width',1.65),
                    top=front.get('foreground_worktop',.76),divider_top=front['foreground_divider_top'],back_top=front.get('foreground_top',1.56),warmth=True,back_material=36)
        for step in (-3.2,-1.25):
            for side in (-1,1):
                chair=_instance(collection,state['chair_mesh'],
                    f'OFFICE Floor1 foreground chair {step}-{side}',
                    (front['near_chair_x'] if side<0 else 2*fx-front['near_chair_x'],front['near_chair_y']+(step+1.25),z),0 if side<0 else math.pi)
                chair.scale.y=front['chair_scale_y'];chair.scale.z=front['chair_scale_z'];objects.append(chair)
        lamp=_instance(collection,state['lamp_mesh'],'OFFICE Floor1 foreground lamp',
                       (fx+.52,by-.40,z+front.get('foreground_worktop',.76)+.042),math.pi)
        lamp.scale.z=.85;objects.append(lamp)
        _floor40_room(b,z,front,state['contract']);_source_corridor_plant(b,z,state['contract'])
    # R14 uses the common native surface irradiance field. Opaque yellow
    # floor/window strip meshes were duplicate hard stencils and are removed.
    if level==0:
        previous=state['contract']['r15_geometry']['previous_floor0_bank_end']
        _table_bank(b,layout['table_x'],previous['end_y']-layout['table_length'],z,length=layout['table_length'],width=layout['table_width'],top=layout['table_top'],divider_top=layout['divider_top'],back_top=previous['back_top'],warmth=True,back_thickness=previous['thickness'])
    objects.append(b.object(collection,f'OFFICE Floor{level} architecture and desks'))
    fixtures=state['contract']['r14_fixtures'][str(level)]
    light_x=fixtures['x_rows'];light_y=fixtures['first_y']
    sizes=fixtures['size'];angle=fixtures['angle']
    lit_rows={0,1,2,3,8,9,10} if corridor else {0,1,6,7,8,9,10}
    for row in range(11):
        for x in light_x:
            objects.extend(_fixture(collection,mats,f'OFFICE Floor{level} ceiling panel {x}-{row}',
                                    (x,light_y+row*fixtures['row_pitch'],z+ceiling_height-.019),state['halo_material'],
                                    lit=row in lit_rows,size=sizes,angle=angle))
    return objects


def _soft_alpha_paint(name,color,alpha=.4,*,attribute=False):
    mat=bpy.data.materials.new('OFFICE '+name);mat.use_nodes=True
    t=mat.node_tree;t.nodes.clear()
    out=_node(t,'ShaderNodeOutputMaterial','Surface')
    transparent=_node(t,'ShaderNodeBsdfTransparent','Native transparent pigment')
    emit=_node(t,'ShaderNodeEmission','Native painted light');emit.inputs['Color'].default_value=linear_rgba(color)
    factor=_node(t,'ShaderNodeValue','Native pigment opacity');factor.outputs[0].default_value=alpha
    opacity=factor.outputs[0]
    if attribute:
        attrib=_node(t,'ShaderNodeAttribute','Native light penumbra vertex weight');attrib.attribute_name='OfficeLightWeight'
        strength=_node(t,'ShaderNodeMath','Feathered light opacity');strength.operation='MULTIPLY'
        t.links.new(attrib.outputs['Fac'],strength.inputs[0]);t.links.new(factor.outputs[0],strength.inputs[1]);opacity=strength.outputs[0]
    mix=_node(t,'ShaderNodeMixShader','Native pigment alpha')
    t.links.new(opacity,mix.inputs[0]);t.links.new(transparent.outputs[0],mix.inputs[1]);t.links.new(emit.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
    mat.diffuse_color=linear_rgba(color);mat['gravity_image_inputs']=0;mat['gravity_native_light_field']=True
    return mat


def _feathered_polygon_object(collection,name,paths,material,feather=.12):
    # A real ceiling-supported finite beam with a penumbra. Vertex pigment
    # lives on the same support surface; no camera image or shadow-cover card.
    verts=[];faces=[];weights=[]
    for path in paths:
        pts=[Vector(p) for p in path];center=sum(pts,Vector())/len(pts);start=len(verts);n=len(pts)
        for ring,weight in ((0.,0.),(feather,.60),(min(.45,feather*2),1.)):
            for p in pts:verts.append(tuple(p.lerp(center,ring)));weights.append(weight)
        for ring in range(2):
            for i in range(n):
                j=(i+1)%n;faces.append((start+ring*n+i,start+ring*n+j,start+(ring+1)*n+j,start+(ring+1)*n+i))
        faces.append(tuple(start+2*n+i for i in range(n)))
    mesh=bpy.data.meshes.new(name+' Mesh');mesh.from_pydata(verts,[],faces);mesh.materials.append(material);mesh.update()
    attr=mesh.color_attributes.new(name='OfficeLightWeight',type='FLOAT_COLOR',domain='POINT')
    for datum,value in zip(attr.data,weights):datum.color=(value,value,value,1.)
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    obj['gravity_native_geometry']=True;obj['gravity_reference_pixels']=0;obj['gravity_expected_foreground_fx']=True
    return obj


def _attach_ceiling_field(mat,contract,level):
    # Elliptical source light footprint reconstructed on the actual ceiling.
    # Its pigment is evaluated by world position in the architectural shader.
    # It is not a separate image plane, and cannot hide incorrect geometry.
    guides={0:(321,(1110,180),(1950,180),(1110,30)),
            1:(330,(1150,190),(2050,190),(1150,35)),
            2:(354,(900,340),(1640,390),(880,150))}
    frame,mid,edge,top=guides[level];values=_camera_values(contract,frame)
    ceiling=-4.5*level+(3.94 if level==2 else 3.7)
    c=_native_point(values,*mid,z=ceiling);a=_native_point(values,*edge,z=ceiling)-c;b=_native_point(values,*top,z=ceiling)-c
    det=a.x*b.y-a.y*b.x
    if abs(det)<1e-8:raise ValueError('Degenerate native ceiling light support')
    u=Vector((b.y/det,-b.x/det,0));v=Vector((-a.y/det,a.x/det,0))
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];old=emit.inputs['Color'].links[0].from_socket
    for link in list(emit.inputs['Color'].links):t.links.remove(link)
    pos=t.nodes['World surface geometry'].outputs['Position']
    relative=_node(t,'ShaderNodeVectorMath','Ceiling light support origin');relative.operation='SUBTRACT';relative.inputs[1].default_value=c;t.links.new(pos,relative.inputs[0])
    terms=[]
    for axis,name in ((u,'long'),(v,'short')):
        dot=_node(t,'ShaderNodeVectorMath','Ceiling light '+name+' coordinate');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=axis;t.links.new(relative.outputs[0],dot.inputs[0])
        square=_node(t,'ShaderNodeMath','Ceiling light '+name+' square');square.operation='MULTIPLY';t.links.new(dot.outputs['Value'],square.inputs[0]);t.links.new(dot.outputs['Value'],square.inputs[1]);terms.append(square.outputs[0])
    sumsq=_node(t,'ShaderNodeMath','Ceiling elliptical irradiance radius');sumsq.operation='ADD';t.links.new(terms[0],sumsq.inputs[0]);t.links.new(terms[1],sumsq.inputs[1])
    fade=_node(t,'ShaderNodeMapRange','Ceiling broad soft penumbra');fade.clamp=True;fade.interpolation_type='SMOOTHSTEP'
    fade.inputs['From Min'].default_value=.40;fade.inputs['From Max'].default_value=1.55;fade.inputs['To Min'].default_value=1.;fade.inputs['To Max'].default_value=0.
    t.links.new(sumsq.outputs[0],fade.inputs['Value'])
    temporal=_node(t,'ShaderNodeValue','Office event ceiling amount');temporal.outputs[0].default_value=0.
    mask=_node(t,'ShaderNodeMath','Source timed broad ceiling light');mask.operation='MULTIPLY';t.links.new(fade.outputs['Result'],mask.inputs[0]);t.links.new(temporal.outputs[0],mask.inputs[1])
    mix=_node(t,'ShaderNodeMixRGB','Native ceiling irradiance and pigment');t.links.new(mask.outputs[0],mix.inputs[0]);t.links.new(old,mix.inputs[1]);mix.inputs[2].default_value=linear_rgba('ffe8b0' if level==2 else 'ded0ac')
    t.links.new(mix.outputs[0],emit.inputs['Color']);mat['gravity_light_field_floor']=level
    return temporal


def _sky_material():
    mat=_paint('night sky native height field','283a54',far=False)
    t=mat.node_tree
    emit=t.nodes['Illustrated camera pigment']
    for link in list(emit.inputs['Color'].links):t.links.remove(link)
    geom=t.nodes['World surface geometry'];sep=_node(t,'ShaderNodeSeparateXYZ','Sky height')
    t.links.new(geom.outputs['Position'],sep.inputs[0])
    remap=_node(t,'ShaderNodeMapRange','Horizon to high sky');remap.clamp=True
    remap.inputs['From Min'].default_value=-165;remap.inputs['From Max'].default_value=330
    t.links.new(sep.outputs['Z'],remap.inputs['Value'])
    mix=_node(t,'ShaderNodeMixRGB','Blue dusk gradient')
    mix.inputs[1].default_value=linear_rgba('46505f');mix.inputs[2].default_value=linear_rgba('283850')
    t.links.new(remap.outputs['Result'],mix.inputs[0]);t.links.new(mix.outputs[0],emit.inputs['Color'])
    return mat


def _city_material():
    mat=_paint('night building native window grid','11162e',far=False)
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];geom=t.nodes['World surface geometry'];sep=t.nodes['World coordinates']
    for link in list(emit.inputs['Color'].links):t.links.remove(link)
    normals=_node(t,'ShaderNodeSeparateXYZ','City facade orientation');t.links.new(geom.outputs['Normal'],normals.inputs[0])
    absn=[]
    for axis in ('X','Y','Z'):
        absolute=_node(t,'ShaderNodeMath','Facade absolute '+axis);absolute.operation='ABSOLUTE';t.links.new(normals.outputs[axis],absolute.inputs[0]);absn.append(absolute.outputs[0])
    # The former X+Y pattern also lit every horizontal rooftop. A real
    # facade-local grid gives dark roofs, distinct walls and no lit carpet.
    xx=_node(t,'ShaderNodeMath','East facade horizontal coordinate');xx.operation='MULTIPLY';t.links.new(sep.outputs['Y'],xx.inputs[0]);t.links.new(absn[0],xx.inputs[1])
    yy=_node(t,'ShaderNodeMath','South facade horizontal coordinate');yy.operation='MULTIPLY';t.links.new(sep.outputs['X'],yy.inputs[0]);t.links.new(absn[1],yy.inputs[1])
    horizontal=_node(t,'ShaderNodeMath','Actual facade horizontal coordinate');horizontal.operation='ADD';t.links.new(xx.outputs[0],horizontal.inputs[0]);t.links.new(yy.outputs[0],horizontal.inputs[1])
    openings=[];cells=[]
    for socket,scale,threshold,label in ((horizontal.outputs[0],.90,.31,'columns'),(sep.outputs['Z'],.88,.22,'floors')):
        mult=_node(t,'ShaderNodeMath','Window '+label+' pitch');mult.operation='MULTIPLY';mult.inputs[1].default_value=scale;t.links.new(socket,mult.inputs[0])
        fract=_node(t,'ShaderNodeMath','Window '+label+' fraction');fract.operation='FRACT';t.links.new(mult.outputs[0],fract.inputs[0])
        cell=_node(t,'ShaderNodeMath','Stable window '+label+' identity');cell.operation='FLOOR';t.links.new(mult.outputs[0],cell.inputs[0]);cells.append(cell.outputs[0])
        less=_node(t,'ShaderNodeMath','Window '+label+' opening');less.operation='LESS_THAN';less.inputs[1].default_value=threshold;t.links.new(fract.outputs[0],less.inputs[0]);openings.append(less.outputs[0])
    ident=_node(t,'ShaderNodeCombineXYZ','Stable native window cell');t.links.new(cells[0],ident.inputs[0]);t.links.new(cells[1],ident.inputs[1])
    occupancy=_node(t,'ShaderNodeTexWhiteNoise','Per-cell occupancy and color');occupancy.noise_dimensions='3D';t.links.new(ident.outputs[0],occupancy.inputs['Vector'])
    select=_node(t,'ShaderNodeMath','Sparse illuminated windows');select.operation='GREATER_THAN';select.inputs[1].default_value=.71;t.links.new(occupancy.outputs['Value'],select.inputs[0])
    opening=_node(t,'ShaderNodeMath','Facade window shape');opening.operation='MULTIPLY';t.links.new(openings[0],opening.inputs[0]);t.links.new(openings[1],opening.inputs[1])
    dots=_node(t,'ShaderNodeMath','Selected facade windows');dots.operation='MULTIPLY';t.links.new(opening.outputs[0],dots.inputs[0]);t.links.new(select.outputs[0],dots.inputs[1])
    wall=_node(t,'ShaderNodeMath','Exclude every horizontal rooftop');wall.operation='SUBTRACT';wall.inputs[0].default_value=1.;t.links.new(absn[2],wall.inputs[1])
    mask=_node(t,'ShaderNodeMath','Vertical facade light mask');mask.operation='MULTIPLY';t.links.new(dots.outputs[0],mask.inputs[0]);t.links.new(wall.outputs[0],mask.inputs[1])
    tint=_node(t,'ShaderNodeValToRGB','Restrained blue warm city lights');tint.color_ramp.elements[0].position=.35;tint.color_ramp.elements[0].color=linear_rgba('64798e');tint.color_ramp.elements[1].position=.85;tint.color_ramp.elements[1].color=linear_rgba('b4a48d');t.links.new(occupancy.outputs['Value'],tint.inputs[0])
    fill=_node(t,'ShaderNodeMixRGB','Windows on dark native city mass');fill.inputs[1].default_value=linear_rgba('171b34');t.links.new(mask.outputs[0],fill.inputs[0]);t.links.new(tint.outputs['Color'],fill.inputs[2])
    haze=_node(t,'ShaderNodeMapRange','City aerial depth');haze.clamp=True;haze.inputs['From Min'].default_value=-30;haze.inputs['From Max'].default_value=-420;haze.inputs['To Min'].default_value=0.;haze.inputs['To Max'].default_value=.45;t.links.new(sep.outputs['X'],haze.inputs['Value'])
    distant=_node(t,'ShaderNodeMixRGB','Blue distant building recession');distant.inputs[2].default_value=linear_rgba('354354');t.links.new(haze.outputs['Result'],distant.inputs[0]);t.links.new(fill.outputs[0],distant.inputs[1]);t.links.new(distant.outputs[0],emit.inputs['Color'])
    return mat


def _build_city(state):
    collection=state['collection'];mats=[_sky_material(),_city_material(),
        _paint('cloud ink','1c2d44',far=False),_soft_alpha_paint('cloud broad blue wash','495a6d',.35),
        _soft_alpha_paint('cloud restrained upper wash','697283',.19),_soft_alpha_paint('cloud lower pigment','34485d',.35)]
    b=_Mesh(mats)
    b.face([(-1200,-1800,-700),(-1200,2600,-700),(-1200,2600,1500),(-1200,-1800,1500)],0)
    rng=random.Random(100309)
    # The office is high above a continuous dense city, not above a sparse
    # row of miniature blocks. Actual roof/side geometry fills the lower
    # glazing with several depth layers and native surface window pigment.
    b.box((-170,180,-60),(340,1050,.6),1)
    for ix in range(29):
        x=-8-ix*11.5
        for iy in range(96):
            y=-180+iy*8.2+rng.uniform(-1.0,1.0)
            h=rng.uniform(37,53)-min(ix,14)*.12
            b.box((x,y,-60+h/2),(rng.uniform(6.5,9.7),rng.uniform(5.5,7.5),h),1)
    # Reuse the curved massing vocabulary recovered from V1 boards.clouds.
    # These are native sampled Bezier contours on fixed distant world sky
    # planes. Camera-space landmark authoring places the asset once; it is
    # never attached to the camera or read from a source image.
    segments=[(-362,77,-336,25,-300,45),(-262,19,-248,48,-225,23),
        (-212,-39,-173,-22,-143,-32),(-132,-72,-102,-68,-78,-52),
        (-42,-146,36,-118,48,-73),(70,-95,104,-75,117,-62),
        (151,-73,178,-60,194,-25),(236,-46,265,-29,277,10),
        (312,-13,366,36,371,113),
        (346,125,331,98,301,106),(278,113,287,145,250,143),
        (225,155,210,132,188,145),(150,169,114,155,85,147),
        (59,138,39,151,12,146),(-42,152,-66,132,-98,149),
        (-157,159,-172,121,-203,130),(-252,137,-281,111,-306,122),
        (-339,133,-356,130,-364,113)]
    curve=[(-364.,113.)];last=Vector(curve[0])
    for seg in segments:
        a=last.copy();c=Vector(seg[:2]);d=Vector(seg[2:4]);end=Vector(seg[4:])
        for step in range(1,13):
            t=step/12;curve.append(tuple((1-t)**3*a+3*(1-t)**2*t*c+3*(1-t)*t*t*d+t**3*end))
        last=end
    values=_camera_values(state['contract'],309);right,up,forward=_camera_basis(values)
    origin=Vector(values['position']);focal=1920*values['lens_mm']/36
    def sky_point(px,py,x=-245):
        ray=forward+right*((px-960)/focal)+up*((540-py)/focal)
        return origin+ray*((x-origin.x)/ray.x)
    for cx,cy,width,height in ((-62,433,620,410),(1015,504,550,245),(1430,470,300,180)):
        def cloud_point(u,v,layer=0):
            return sky_point(cx+u*width/735,cy+v*height/260,-245+layer*.10)
        b.face([cloud_point(u,v) for u,v in curve],2)
        washes=[(-190,72,160,37,.15),(-4,88,178,28,1.9),(167,66,126,32,3.2),
                (-85,13,92,39,2.1),(82,31,109,31,.7)]
        for patch,(u,v,rx,ry,phase) in enumerate(washes):
            points=[]
            for i in range(90):
                angle=i*2*math.pi/90
                edge=1+.09*math.sin(3*angle+phase)+.04*math.sin(7*angle-phase)
                points.append(cloud_point(u+rx*math.cos(angle)*edge,v+ry*math.sin(angle)*edge,1+patch*.05))
            b.face(points,3 if patch<3 else 4)
    return b.object(collection,'OFFICE native night skyline and clouds')


def _camera_values(contract,frame):
    keys=contract['camera_keys']
    if frame<=keys[0]['frame']:return dict(keys[0])
    for a,b in zip(keys,keys[1:]):
        if a['frame']<=frame<=b['frame']:
            t=(frame-a['frame'])/(b['frame']-a['frame'])
            result={'frame':frame,'position':[x+(y-x)*t for x,y in zip(a['position'],b['position'])]}
            for key in ('yaw','pitch','roll','lens_mm'):result[key]=a[key]+(b[key]-a[key])*t
            return result
    return dict(keys[-1])


def _camera_basis(values):
    yaw,pitch,roll=(values[k] for k in ('yaw','pitch','roll'))
    right=Vector((math.cos(yaw),math.sin(yaw),0))
    forward=Vector((-math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    up=right.cross(forward)
    return (right*math.cos(roll)+up*math.sin(roll),
            up*math.cos(roll)-right*math.sin(roll),forward)


def _ray_window(camera,px,py,x=.18):
    rotation=camera.rotation_euler.to_matrix()
    right,up,forward=rotation@Vector((1,0,0)),rotation@Vector((0,1,0)),rotation@Vector((0,0,-1))
    focal=1920*camera.data.lens/camera.data.sensor_width
    d=forward+right*((px-960)/focal)+up*((540-py)/focal)
    if abs(d.x)<1e-7:return None
    t=(x-camera.location.x)/d.x
    return camera.location+t*d if t>0 else None


def _native_point(values,px,py,*,depth=None,x=None,y=None,z=None):
    right,up,forward=_camera_basis(values);origin=Vector(values['position'])
    focal=1920*values['lens_mm']/36
    ray=forward+right*((px-960)/focal)+up*((540-py)/focal)
    if depth is not None:t=depth
    elif x is not None:t=(x-origin.x)/ray.x
    elif y is not None:t=(y-origin.y)/ray.y
    elif z is not None:t=(z-origin.z)/ray.z
    else:raise ValueError('A real native support plane or depth is required')
    if t<=0:raise ValueError('Authored office art is behind the construction camera')
    return origin+ray*t


def _morph_mesh(collection,name,first,last,frame0,frame1):
    if len(first.vertices)!=len(last.vertices) or first.faces!=last.faces:
        raise ValueError('Native illustrated art morph topology differs')
    obj=first.object(collection,name);obj.shape_key_add(name='Basis')
    target=obj.shape_key_add(name='Authored source late geometry')
    for datum,value in zip(target.data,last.vertices):datum.co=value
    target.value=0.;target.keyframe_insert(data_path='value',frame=frame0)
    target.value=1.;target.keyframe_insert(data_path='value',frame=frame1)
    obj['gravity_native_geometry']=True;obj['gravity_reference_pixels']=0;obj['gravity_expected_foreground_fx']=True
    return obj,target


def _window_rupture_deformation(state,obj,pitch):
    data=state['contract'].get('r14_window_rupture',{})
    if not data:return
    obj.shape_key_add(name='Basis')
    for state_index,observation in enumerate(data['window_states']):
        values=_camera_values(state['contract'],observation['frame'])
        knots={j:(Vector(),Vector()) for j in range(-1,7)}
        for row in observation['knots']:
            j=row['index'];top=_native_point(values,*row['top_px'],x=0.)
            sill=_native_point(values,*row['sill_px'],x=0.)
            knots[j]=(top-Vector((0,j*pitch,3.555)),sill-Vector((0,j*pitch,1.01)))
        key=obj.shape_key_add(name='Source window rupture state '+str(observation['frame']))
        for original,datum in zip(obj.data.vertices,key.data):
            point=original.co.copy();u=point.y/pitch;j=math.floor(u);v=u-j
            if j not in knots or j+1 not in knots:datum.co=point;continue
            top=knots[j][0].lerp(knots[j+1][0],v);sill=knots[j][1].lerp(knots[j+1][1],v)
            if point.z<1.01:delta=sill*max(0.,point.z/1.01)
            else:delta=sill.lerp(top,min(1.,(point.z-1.01)/(3.555-1.01)))
            datum.co=point+delta
        timings=((312,0.),(316,1.),(321,0.)) if state_index==0 else ((316,0.),(321,1.))
        for frame,value in timings:key.value=value;key.keyframe_insert(data_path='value',frame=frame)
        state.setdefault('window_deformations',[]).append(key)
    obj['gravity_window_rupture_native']=True


def _window_rupture_pieces(state):
    data=state['contract'].get('r14_window_rupture',{});objects=[]
    if not data:return objects
    first_values=_camera_values(state['contract'],data['pieces_first_frame']);late_values=_camera_values(state['contract'],data['late_frame'])
    for i,(a,b) in enumerate(zip(data['pieces_first_px'],data['pieces_late_px'])):
        first=[_native_point(first_values,*q,x=.24+i*.055) for q in a]
        late=[_native_point(late_values,*q,x=.38+i*.075) for q in b]
        fill=_soft_alpha_paint('source pane fragment tone'+str(i),'827653' if i%2 else '5b6371',.87)
        mats=state['materials']+[fill];near=_Mesh(mats);far=_Mesh(mats)
        for mesh,points,values in ((near,first,first_values),(far,late,late_values)):
            center=sum(points,Vector())/len(points);forward=_camera_basis(values)[2]
            depth=(center-Vector(values['position'])).dot(forward);width=depth/(1920*values['lens_mm']/36)*(5.2 if i%2 else 3.6)
            if i in data['filled_piece_indices']:mesh.face(points,len(mats)-1)
            mesh.polyline(points,width,24,True)
        obj,key=_morph_mesh(state['collection'],'OFFICE large native broken pane '+str(i),near,far,data['pieces_first_frame'],data['late_frame'])
        obj['gravity_fx_semantics']='large source window rupture piece, distinct from thin wire fragments'
        objects.append({'object':obj,'key':key,'onset':data['pieces_onset'],'end':data['pieces_end']})
    return objects


def _entry_trails(state):
    values=_camera_values(state['contract'],309);focal=1920*values['lens_mm']/36;depth=3.20
    glow=_soft_alpha_paint('entry air trail soft pigment','dddbea',.20)
    inner=_soft_alpha_paint('entry air trail highlight','f2eeee',.70)
    b=_Mesh([glow,inner]);paths=[((-80,123),(58,96),(174,126),(273,179)),((-80,242),(58,260),(185,221),(272,187))]
    for control in paths:
        pts=[];a,c,d,e=[Vector(q) for q in control]
        for i in range(65):
            t=i/64;p=(1-t)**3*a+3*(1-t)**2*t*c+3*(1-t)*t*t*d+t**3*e
            pts.append(_native_point(values,p.x,p.y,depth=depth))
        b.polyline(pts,depth/focal*4.,0);b.polyline(pts,depth/focal*.65,1)
    obj=b.object(state['collection'],'OFFICE source309 incoming native curved trails');obj['gravity_expected_foreground_fx']=True
    return obj


def _fx_network(state,event):
    mats=state['materials'];level=event['floor'];floor_z=-4.5*level
    ceiling=3.94 if level==2 else 3.7
    root=bpy.data.objects.new(f'OFFICE impact floor{level}',None)
    state['collection'].objects.link(root)
    values=_camera_values(state['contract'],event['start'])
    right,up,forward=_camera_basis(values);focal=1920*values['lens_mm']/36
    root.location=(0,0,0)
    # Each connected edge is authored in the source pane, then reconstructed
    # once on its real wall plane. It stays in world space through all camera
    # motion. No random radial branch pattern or source image is rendered.
    graph=_Mesh(mats)
    for i,path in enumerate(event.get('fracture_paths_px',[])):
        points=[_native_point(values,*p,x=.16) for p in path]
        for point in points:point.z=min(floor_z+ceiling-.08,max(floor_z+.10,point.z))
        width=.014 if i%4 else .008
        graph.polyline(points,width,24)
    crack=graph.object(state['collection'],f'OFFICE floor{level} luminous pane fracture graph')
    crack.parent=root
    expanded=None
    if event.get('expanded_paths_px'):
        other=_Mesh(mats);iv=_camera_values(state['contract'],event['expanded_paths_frame'])
        for i,path in enumerate(event['expanded_paths_px']):
            points=[_native_point(iv,*p,x=.163) for p in path]
            for point in points:point.z=min(floor_z+ceiling-.08,max(floor_z+.10,point.z))
            other.polyline(points,.014 if i%4 else .008,24)
        expanded=other.object(state['collection'],f'OFFICE floor{level} propagated glazing branches')
        expanded.parent=root
    # Source first collision frames already contain open wire triangles.
    # Their actual 3D edge tubes remain transparent in the interior; warm
    # opaque triangular faces were a different object than source glass.
    debris=[];depth=float(event.get('wire_depth_m',3.0))
    late_frame=event.get('wire_late_frame',event['end']);late_values=_camera_values(state['contract'],late_frame)
    late_forward=_camera_basis(late_values)[2];late_focal=1920*late_values['lens_mm']/36
    late_depth=event.get('wire_late_depth_m',depth)
    for i,points in enumerate(event.get('wire_triangles_px',[])):
        last=event.get('wire_late_triangles_px',[points]*len(event.get('wire_triangles_px',[])))[i]
        world=[_native_point(values,*p,depth=depth*(1+.012*i)) for p in points]
        target=[_native_point(late_values,*p,depth=late_depth*(1+.018*i)) for p in last]
        shape=_Mesh(mats);late_shape=_Mesh(mats)
        for mesh,positions,forward_axis,linewidth in ((shape,world,forward,depth/focal),(late_shape,target,late_forward,late_depth/late_focal)):
            mesh.polyline(positions,linewidth*.95,0,True)
            mesh.polyline([p-forward_axis*linewidth*1.03 for p in positions],linewidth*.48,26,True)
        shard,key=_morph_mesh(state['collection'],f'OFFICE floor{level} source wire fragment{i}',shape,late_shape,event['start'],late_frame)
        shard.parent=root;shard['gravity_fx_semantics']='authored native wire-fragment start/late states, source-matched dispersion'
        debris.append({'object':shard,'shape_key':key,'late_frame':late_frame})
    light_values=_camera_values(state['contract'],event.get('light_authored_frame',event['start']))
    paths=[[_native_point(light_values,*p,z=floor_z+ceiling-.012) for p in path]
           for path in event.get('ceiling_light_polygons_px',[])]
    accent=_soft_alpha_paint(f'floor{level} feathered ceiling accent','f4dfac',.37 if level!=2 else .24,attribute=True)
    slashobj=_feathered_polygon_object(state['collection'],f'OFFICE floor{level} source ceiling light penumbra',paths,accent,.14)
    return {'root':root,'cracks':crack,'expanded':expanded,'debris':debris,
            'slashes':slashobj,'event':event}


def _impact_graphic(state):
    # A source-authorized 2D illustration mode, rendered as native Blender
    # mesh geometry parented to the camera. Actors remain a declared gap.
    mats=[_paint('impact midnight','1c1e2c',far=False),_paint('impact pale','f3e3be',far=False),
          _paint('impact steel','30374a',far=False)]
    b=_Mesh(mats);depth=.6
    f=1920*26.60685115/36
    def p(x,y):return ((x-960)/f*depth,(540-y)/f*depth,-depth)
    background=[p(-800,-600),p(2800,-600),p(2800,1600),p(-800,1600)]
    b.face([(x,y,z-.002) for x,y,z in background],0)
    rng=random.Random(313)
    origin=(826,275)
    for i in range(78):
        a=2*math.pi*i/78+rng.uniform(-.02,.02)
        r0=rng.uniform(22,60);r1=rng.uniform(420,2000);width=rng.uniform(2,25)
        dx,dy=math.cos(a),math.sin(a);nx,ny=-dy,dx
        pts=[p(origin[0]+dx*r0,origin[1]+dy*r0),
             p(origin[0]+dx*r1+nx*width,origin[1]+dy*r1+ny*width),
             p(origin[0]+dx*(r1*.66),origin[1]+dy*(r1*.66)),
             p(origin[0]+dx*r1-nx*width*.55,origin[1]+dy*r1-ny*width*.55)]
        b.face(pts,1 if i%4 else 2)
    obj=b.object(state['collection'],'OFFICE native radial collision insert')
    obj.parent=state['camera'];obj.location=(0,0,0)
    return obj,mats


def _make_materials(contract):
    # Material indices are local to this environment and never mutate V1 actor
    # materials. Muted environment strokes remain subordinate to actor lines.
    colors=[('tinted contour',INK),('neutral architecture','776c6b'),('chair cool','a499a3'),
            ('chair ochre','bba27b'),('desk cool','d9d3da'),('desk warm','c8a18e'),
            ('partition cool','93838d'),('partition warm','b48e7b'),('attached paper','b2a7bc'),
            ('white ceiling fixture','fffefa'),('floor40 wall','706b80'),('floor40 sign','756b5b'),
            ('floor40 number','9b99b4'),('sign ring','d0bc63'),('plant light','91b987'),
            ('plant shadow','456963'),('carpet','8c929f'),('ceiling','7c7683'),
            ('structural slab','12121f'),('slab fine joints','1c1b29'),('slab light ticks','bbb9a8'),
            ('column cool return','565466'),('column warm face','a79378'),
            ('warm light shape','ead1a3'),('luminous crack','fff0a7'),('unlit ceiling panel','8b8aa6'),
            ('wire glass pale edge','e7dec6'),('lower ceiling','76707c'),('corridor ceiling','7b7481'),
            ('opaque window amber','b6a477'),('opaque window return','6f6757'),('near structural blue face','141b43'),('underdesk blue shadow','29304f'),('column observed front','625a63'),('floor40 return wall','656079'),('floor40 sign front','5b5148'),('foreground observed board','ae8c7c')]
    materials=[_paint(name,color,far=(i not in (18,19,20,24,31)),ao=.22 if i in (4,5,16) else 0,
                   checker=i==16,ceiling=i in (17,27,28)) for i,(name,color) in enumerate(colors)]
    for level,index in ((0,17),(1,28),(2,27)):_attach_ceiling_field(materials[index],contract,level)
    return materials


def build(scene,frame=309):
    """Create a fully native environment in the supplied scene, without render.

    This does not reset or delete existing content. Call once per independent
    scene; repeated construction in the same scene is rejected explicitly.
    """
    if not FRAME_SCOPE[0]<=int(frame)<=FRAME_SCOPE[1]:
        raise ValueError('Office candidate is scoped only to source309–354')
    if any(obj.name.startswith('OFFICE native candidate root') for obj in scene.objects):
        raise RuntimeError('Office already built; use set_frame rather than building duplicates')
    contract=_contract()
    collection=bpy.data.collections.new('OFFICE native illustrated world')
    scene.collection.children.link(collection)
    root=bpy.data.objects.new('OFFICE native candidate root',None);collection.objects.link(root)
    data=bpy.data.cameras.new('OFFICE source-calibrated perspective')
    camera=bpy.data.objects.new('OFFICE source-calibrated perspective',data);collection.objects.link(camera)
    data.type='PERSP';data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.clip_start=.025;data.clip_end=5000
    scene.camera=camera
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.fps_base=1
    scene.frame_start,scene.frame_end=FRAME_SCOPE
    scene['source_reference_sha256']=REFERENCE_SHA256;scene['reference_pixels']=0
    scene['candidate_status']='INCOMPLETE_ACTOR_PAIR_ENVIRONMENT_NOT_VISUALLY_APPROVED'
    scene['pipeline']='native_illustrated_3d_office_with_source_timed_native_fx'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.view_settings.exposure=0;scene.view_settings.gamma=1
    mats=_make_materials(contract)
    state={'scene':scene,'root':root,'collection':collection,'camera':camera,'contract':contract,
           'materials':mats,'objects':[],'version':VERSION,'source_sha256':source_id(),
           'halo_material':_transparent_glow('ceiling soft halo','b9b7c4',1.)}
    # Shared prototype mesh data never appears as a stray prototype in frame.
    chair=_chair_mesh(mats).object(collection,'OFFICE chair prototype')
    lamp=_lamp_mesh(mats).object(collection,'OFFICE lamp prototype')
    state['chair_mesh']=chair.data;state['lamp_mesh']=lamp.data
    collection.objects.unlink(chair);bpy.data.objects.remove(chair)
    collection.objects.unlink(lamp);bpy.data.objects.remove(lamp)
    for level in range(3):state['objects'].extend(_build_floor(state,level))
    bpy.context.view_layer.update()
    _attach_light_receivers(state)
    state['objects'].append(_build_city(state))
    state['fx']=[_fx_network(state,event) for event in contract['fx_events']]
    state['rupture_pieces']=_window_rupture_pieces(state)
    state['entry_trails']=_entry_trails(state)
    state['impact_graphic'],state['impact_materials']=_impact_graphic(state)
    state['actor_anchors']={}
    for role in ('hero','protagonist'):
        obj=bpy.data.objects.new('OFFICE_'+role.upper()+'_CONTACT',None)
        collection.objects.link(obj);obj.empty_display_type='SPHERE';obj.empty_display_size=.15
        obj['gravity_missing_renderable_actor']=True
        obj['gravity_staging_not_anatomy']=True
        state['actor_anchors'][role]=obj
    # Two real light sources support eventual actor insertion. Camera pigment
    # itself is calibrated separately; these never substitute for shadow QA.
    for name,pos,energy,color,size in (
            ('window warm key',(-5,5,9),850,(1,.76,.47),6),
            ('office cool fill',(7,-4,4),160,(.43,.58,1),7)):
        light_data=bpy.data.lights.new('OFFICE '+name,'AREA');light_data.energy=energy;light_data.color=color;light_data.size=size
        light=bpy.data.objects.new('OFFICE '+name,light_data);collection.objects.link(light);light.location=pos
        light.rotation_euler=(Vector((2,5,0))-light.location).to_track_quat('-Z','Y').to_euler()
    state['stats']={'version':VERSION,'source_frames':list(FRAME_SCOPE),'native_floor_count':3,
                    'shared_chair_mesh':True,'shared_lamp_mesh':True,'reference_pixels':0,
                    'renderable_actor_pair':False,'visual_status':'NOT_RENDERED_NOT_APPROVED',
                    'motion_status':'NOT_RENDERED_NOT_APPROVED','known_open':contract['known_open']}
    set_frame(state,frame)
    return state


def _interpolated_pair(contract,frame):
    keys=contract['actor_contract']['sparse_pair_center_px']
    # Off-screen gaps are not joined across a floor wipe. No visible actor
    # empties are created; these are only editable world contact markers.
    if 322<=frame<=327 or 336<=frame<=345:
        return None
    for a,b in zip(keys,keys[1:]):
        if a[0]<=frame<=b[0]:
            t=(frame-a[0])/(b[0]-a[0]);return [a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t]
    return keys[-1][1:] if frame>=keys[-1][0] else keys[0][1:]


def set_frame(state,frame,*,keyframe=False):
    frame=int(frame)
    if not FRAME_SCOPE[0]<=frame<=FRAME_SCOPE[1]:
        raise ValueError('No Office implementation outside309–354')
    scene,camera=state['scene'],state['camera']
    scene.frame_set(frame)
    values=_camera_values(state['contract'],frame)
    camera.location=values['position']
    right,up,forward=_camera_basis(values)
    camera.rotation_euler=Matrix((right,up,-forward)).transposed().to_euler()
    camera.data.lens=values['lens_mm'];camera.data.shift_x=0;camera.data.shift_y=0
    camera['source_frame']=frame;camera['source_shot']='OPEN_013_014_015_OFFICE'
    camera['calibration_status']='SOURCE_CONSTRAINED_CANDIDATE_NOT_VISUALLY_REVIEWED'
    insert=313<=frame<=315
    state['impact_graphic'].hide_render=not insert
    insert_center={313:(826,275),314:(875,410),315:(930,565)}.get(frame,(826,275))
    insert_focal=1920*26.60685115/36
    state['impact_graphic'].location=((insert_center[0]-826)/insert_focal*.6,
                                     -(insert_center[1]-275)/insert_focal*.6,0)
    # Match the visible edit's inversion with native materials; do not change
    # world exposure and silently recolor the 3D office behind the insert.
    inverted=frame==315
    for i,color in enumerate(('d8cbae','293043','b9ad91') if inverted else ('1c1e2c','f3e3be','30374a')):
        mat=state['impact_materials'][i]
        mat.node_tree.nodes['sRGB palette converted once'].outputs[0].default_value=linear_rgba(color)
        if keyframe:mat.node_tree.nodes['sRGB palette converted once'].outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    if 339<=frame<=354:
        keys=((340,'b6a477'),(346,'e5ce93'),(350,'e9d299'),(354,'efdfb0'))
        left,right=keys[0],keys[-1]
        for a,b in zip(keys,keys[1:]):
            if a[0]<=frame<=b[0]:left,right=a,b;break
        factor=max(0.,min(1.,(frame-left[0])/max(1,right[0]-left[0])))
        color=tuple((1-factor)*a+factor*b for a,b in zip(linear_rgba(left[1]),linear_rgba(right[1])))
        node=state['materials'][29].node_tree.nodes['sRGB palette converted once']
        node.outputs[0].default_value=color
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    # Source event light timing is keyed on each real ceiling material.
    ceiling_keys={0:[(309,0.),(315,0.),(316,.10),(321,.20),(322,0.)],
                  1:[(325,0.),(326,0.),(329,.14),(330,.22),(335,.28),(337,0.)],
                  2:[(339,0.),(346,.0),(350,.10),(352,.68),(354,.98)]}
    for level,index in ((0,17),(1,28),(2,27)):
        keys=ceiling_keys[level];amount=keys[0][1]
        if frame>=keys[-1][0]:amount=keys[-1][1]
        for a,b in zip(keys,keys[1:]):
            if a[0]<=frame<=b[0]:
                u=(frame-a[0])/max(1,b[0]-a[0]);amount=a[1]+(b[1]-a[1])*u;break
        node=state['materials'][index].node_tree.nodes['Office event ceiling amount'];node.outputs[0].default_value=amount
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    fx_receipts=[]
    animated=[]
    for fx in state['fx']:
        event=fx['event'];active=event['start']<=frame<=event['end'] and not insert
        age=max(0.,(frame-event['start'])/30)
        # Source already shows a propagated window network on the first
        # post-insert office frame. A new tiny radial burst at this time was
        # a different event and did not match the reviewed source.
        growth=1.0
        fx['cracks'].scale=(1,growth,growth)
        fx['cracks'].hide_render=not active;fx['slashes'].hide_render=not(event.get('light_start',event['start'])<=frame<=event['end'] and not insert)
        animated.extend([fx['cracks'],fx['slashes']])
        if fx.get('expanded'):
            fx['expanded'].hide_render=not active or frame<event['start']+2
            animated.append(fx['expanded'])
        for shard in fx['debris']:
            obj=shard['object'];obj.hide_render=not active
            # Native shape keys interpolate in world space independently of
            # any live setter or camera-parented image surface.
            amount=max(0.,min(1.,(frame-event['start'])/max(1,shard['late_frame']-event['start'])))
            shard['shape_key'].value=amount
            if keyframe:shard['shape_key'].keyframe_insert(data_path='value',frame=frame)
            animated.append(obj)
        fx_receipts.append({'floor':event['floor'],'active':active,'age_seconds':age,'network_growth':growth})
    for part in state.get('rupture_pieces',[]):
        part['object'].hide_render=not(part['onset']<=frame<=part['end']);animated.append(part['object'])
    if state.get('entry_trails'):
        state['entry_trails'].hide_render=frame!=309;animated.append(state['entry_trails'])
    light_state=_update_source_lighting(state,frame,keyframe)
    pair=_interpolated_pair(state['contract'],frame)
    center=_ray_window(camera,*pair) if pair is not None else None
    anchors=[]
    for role,obj in state['actor_anchors'].items():
        if center is not None:
            # Local Y separation maintains contact with the physical window
            # plane. Body pose, silhouette and hand contact remain actor work.
            obj.location=center+Vector((.02,-.24 if role=='hero' else .24,0))
        obj['source_pair_visible']=center is not None
        obj['source_frame']=frame
        anchors.append({'role':role,'position':list(obj.location),'visible_staging':center is not None,'renderable':False})
        animated.append(obj)
    if keyframe:
        animated.extend([camera,state['impact_graphic']])
        for obj in animated:
            for path in ('location','rotation_euler','scale','hide_render'):
                obj.keyframe_insert(data_path=path,frame=frame)
        camera.data.keyframe_insert(data_path='lens',frame=frame)
    bpy.context.view_layer.update()
    receipt={'version':VERSION,'frame':frame,'source_seconds':frame/30,
             'source_reference_sha256':REFERENCE_SHA256,'source_sha256':state['source_sha256'],
             'camera':values,'fx':fx_receipts,'actor_contact_anchors':anchors,'native_light_state':light_state,
             'impact_insert':insert,'reference_pixels':0,'native_floor_count':3,
             'actor_content_status':'MISSING_RENDERABLE_HERO_AND_PROTAGONIST',
             'visual_status':'NOT_VISUALLY_APPROVED','motion_status':'NOT_VISUALLY_APPROVED'}
    state['frame_state']=receipt
    return receipt


def validate(state):
    """Validate actual image-free geometry. This is not a visual-quality gate."""
    scene=state['scene']
    image_inputs=[{'name':im.name,'source':im.source} for im in bpy.data.images
                  if im.source in {'FILE','MOVIE','SEQUENCE'}]
    texture_nodes=[(m.name,n.name) for m in bpy.data.materials if m.use_nodes
                   for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
    if image_inputs or texture_nodes:
        raise RuntimeError('Office cannot use external/reference image inputs: '+str(image_inputs+texture_nodes))
    meshes=[obj for obj in state['collection'].objects if obj.type=='MESH']
    nonfinite=[]
    for obj in meshes:
        if not all(math.isfinite(c) for row in obj.matrix_world for c in row):nonfinite.append(obj.name)
    if nonfinite:raise RuntimeError('Non-finite office transforms: '+str(nonfinite))
    from bpy_extras.object_utils import world_to_camera_view
    projected=[]
    camera=state['camera']
    # Receipt landmarks must come from the evaluated floor actually in the
    # current shot, including its keyed window deformation. The old constant
    # floor0/pitch2.4 points were unrelated to the calibrated lower-floor mesh.
    level=0 if scene.frame_current<=324 else (1 if scene.frame_current<=338 else 2)
    layout=(state['contract'].get('r13_layout',{}).get('lower_floor',{}) if level==2
            else state['contract'].get('r14_layout',{}).get('floor0',{}))
    pitch=2.4 if level==1 else float(layout.get('window_pitch',1.7028142104))
    floor_z=-4.5*level;ceiling_height=3.94 if level==2 else 3.7
    window=bpy.data.objects[f'OFFICE Floor{level} native window assembly']
    evaluated=window.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=evaluated.to_mesh()
    for j in range(7):
        for name,height in (('top',ceiling_height-.07),('sill',1.15 if level==2 else .91)):
            support=Vector((0,j*pitch,floor_z+height))
            index=min(range(len(window.data.vertices)),key=lambda i:(window.data.vertices[i].co-support).length_squared)
            world=evaluated.matrix_world@mesh.vertices[index].co
            p=world_to_camera_view(scene,camera,world)
            projected.append({'point':f'floor{level}_window{j}_{name}',
                              'method':'evaluated native vertex nearest authored support',
                              'native_vertex':index,'world':list(world),
                              'pixel':[p.x*1920,(1-p.y)*1080],'depth':p.z})
    evaluated.to_mesh_clear()
    return {'version':VERSION,'source_sha256':state['source_sha256'],'source_reference_sha256':REFERENCE_SHA256,
            'mesh_objects':len(meshes),'unique_meshes':len({obj.data.as_pointer() for obj in meshes}),
            'mesh_vertices_unique':sum(len(mesh.vertices) for mesh in {obj.data for obj in meshes}),
            'external_image_inputs':image_inputs,'image_texture_nodes':texture_nodes,
            'native_floor_count':3,'source_frame':scene.frame_current,'camera_type':camera.data.type,
            'window_landmark_projection':projected,'actor_pair_renderable':False,
            'structural_status':'NATIVE_BUILD_VALIDATED_ONLY','visual_status':'NOT_APPROVED',
            'known_open':state['contract']['known_open']}


"""Functions inlined into the isolated native R15 candidate by prepare_candidate.

All fields live on real native surfaces. Measurements below are editable
scalar/path controls; no source image or raster result is read by Blender.
"""

def _source_signal(keys,frame):
    if frame<=keys[0][0]:return keys[0][1]
    for a,b in zip(keys,keys[1:]):
        if a[0]<=frame<=b[0]:
            u=(frame-a[0])/max(1,b[0]-a[0]);return a[1]+(b[1]-a[1])*u
    return keys[-1][1]


def _surface_ellipse(mat,name,center,a,b,color,amount=1.):
    """Analytic pigment on a native horizontal receiver, with real depth."""
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];old=emit.inputs['Color'].links[0].from_socket
    pos=t.nodes['World surface geometry'].outputs['Position']
    det=a.x*b.y-a.y*b.x
    if abs(det)<1e-9:raise ValueError('Degenerate native receiver ellipse')
    u=Vector((b.y/det,-b.x/det,0));v=Vector((-a.y/det,a.x/det,0))
    relative=_node(t,'ShaderNodeVectorMath',name+' origin');relative.operation='SUBTRACT';relative.inputs[1].default_value=center;t.links.new(pos,relative.inputs[0])
    terms=[]
    for axis,label in ((u,'long'),(v,'short')):
        dot=_node(t,'ShaderNodeVectorMath',name+' '+label);dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=axis;t.links.new(relative.outputs[0],dot.inputs[0])
        sq=_node(t,'ShaderNodeMath',name+' '+label+' square');sq.operation='MULTIPLY';t.links.new(dot.outputs['Value'],sq.inputs[0]);t.links.new(dot.outputs['Value'],sq.inputs[1]);terms.append(sq.outputs[0])
    radius=_node(t,'ShaderNodeMath',name+' squared radius');radius.operation='ADD';t.links.new(terms[0],radius.inputs[0]);t.links.new(terms[1],radius.inputs[1])
    fade=_node(t,'ShaderNodeMapRange',name+' penumbra');fade.clamp=True;fade.interpolation_type='SMOOTHSTEP';fade.inputs['From Min'].default_value=.2;fade.inputs['From Max'].default_value=1.5;fade.inputs['To Min'].default_value=1.;fade.inputs['To Max'].default_value=0.;t.links.new(radius.outputs[0],fade.inputs['Value'])
    sep=_node(t,'ShaderNodeSeparateXYZ',name+' support plane');t.links.new(relative.outputs[0],sep.inputs[0])
    absz=_node(t,'ShaderNodeMath',name+' support distance');absz.operation='ABSOLUTE';t.links.new(sep.outputs['Z'],absz.inputs[0])
    gate=_node(t,'ShaderNodeMath',name+' only receiver height');gate.operation='LESS_THAN';gate.inputs[1].default_value=.12;t.links.new(absz.outputs[0],gate.inputs[0])
    mask=_node(t,'ShaderNodeMath',name+' receiver mask');mask.operation='MULTIPLY';t.links.new(gate.outputs[0],mask.inputs[0]);t.links.new(fade.outputs['Result'],mask.inputs[1])
    control=_node(t,'ShaderNodeValue',name+' amount');control.outputs[0].default_value=amount
    weight=_node(t,'ShaderNodeMath',name+' timed weight');weight.operation='MULTIPLY';t.links.new(mask.outputs[0],weight.inputs[0]);t.links.new(control.outputs[0],weight.inputs[1])
    mix=_node(t,'ShaderNodeMixRGB',name+' receiver pigment');t.links.new(weight.outputs[0],mix.inputs[0]);t.links.new(old,mix.inputs[1]);mix.inputs[2].default_value=linear_rgba(color)
    t.links.new(mix.outputs[0],emit.inputs['Color'])
    return control


def _attach_foreground_shadow(mat,contract):
    # This is the observed light boundary on an already solved real panel.
    # It does not replace, hide or change that panel's geometry.
    values=_camera_values(contract,330);y=contract['r14_layout']['corridor']['foreground_back_y']-.029
    a=_native_point(values,902,713,y=y);b=_native_point(values,1038,748,y=y)
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment'];old=emit.inputs['Color'].links[0].from_socket
    pos=t.nodes['World surface geometry'].outputs['Position'];delta=_node(t,'ShaderNodeVectorMath','Foreground shadow origin');delta.operation='SUBTRACT';delta.inputs[1].default_value=a;t.links.new(pos,delta.inputs[0])
    direction=b-a;normal=Vector((direction.z,0,-direction.x)).normalized()
    distance=_node(t,'ShaderNodeVectorMath','Foreground observed shadow boundary');distance.operation='DOT_PRODUCT';distance.inputs[1].default_value=normal;t.links.new(delta.outputs[0],distance.inputs[0])
    mask=_node(t,'ShaderNodeMapRange','Foreground edge softness');mask.clamp=True;mask.interpolation_type='SMOOTHSTEP';mask.inputs['From Min'].default_value=-.025;mask.inputs['From Max'].default_value=.025;t.links.new(distance.outputs['Value'],mask.inputs[0])
    tint=_node(t,'ShaderNodeRGB','Foreground source cool shade');tint.outputs[0].default_value=linear_rgba('727f99')
    mix=_node(t,'ShaderNodeMixRGB','Actual foreground panel shaded pigment');t.links.new(mask.outputs['Result'],mix.inputs[0]);t.links.new(old,mix.inputs[1]);t.links.new(tint.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],emit.inputs['Color'])


def _attach_light_receivers(state):
    mats=state['materials'];contract=state['contract'];state['receiver_controls']=[]
    _attach_foreground_shadow(mats[36],contract)
    values=_camera_values(contract,354);z=-9.
    p=_native_point(values,440,975,z=z);a=_native_point(values,850,975,z=z)-p;b=_native_point(values,440,850,z=z)-p
    state['receiver_controls'].append(('lower_floor',_surface_ellipse(mats[16],'Lower event floor spill',p,a,b,'fbe4aa',0.)))
    # Native lamp pools derive from the actual shade transform and worktop.
    # They therefore follow the prop and keep parallax without a screen card.
    count=0
    for obj in state['objects']:
        if 'angle lamp 0-0-' not in obj.name and obj.name!='OFFICE Floor1 foreground lamp':continue
        base=obj.matrix_world@Vector((-.29,0,0));base.z=obj.location.z-.042*obj.scale.z
        for index in (4,5):
            _surface_ellipse(mats[index],'Lamp '+str(count)+' on worktop',base,Vector((.23,0,0)),Vector((0,.23,0)),'f4dfad',.62)
        count+=1
    state['native_lamp_pool_count']=count


def _update_source_lighting(state,frame,keyframe):
    mats=state['materials']
    peak=_source_signal([(309,0.),(330,0.),(331,1.),(333,1.),(334,0.),(354,0.)],frame)
    def rgb(index,first,second=None,amount=0.):
        a=linear_rgba(first);b=linear_rgba(second or first);node=mats[index].node_tree.nodes['sRGB palette converted once']
        node.outputs[0].default_value=tuple(x+(y-x)*amount for x,y in zip(a,b))
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    # Receiver colors are source samples; the event is not global exposure.
    rgb(10,'68647a','2a3469',peak)
    rgb(34,'656079','cdbaa1',peak)
    rgb(35,'5b5148','01072f',peak)
    rgb(12,'9b99b4','485382',peak)
    if frame<=325:rgb(33,'857b7b')
    elif frame<=338:rgb(33,'625a63','172154',peak)
    else:
        warmth=_source_signal([(339,0.),(346,0.),(350,1.),(354,.92)],frame)
        rgb(33,'776a70','f4d98f',warmth)
    foreground=mats[36].node_tree.nodes['Foreground source cool shade']
    a=linear_rgba('727f99');b=linear_rgba('182957');foreground.outputs[0].default_value=tuple(x+(y-x)*peak for x,y in zip(a,b))
    if keyframe:foreground.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    for mat in bpy.data.materials:
        if mat.get('gravity_fixture_pigment_track')!='floor0_near':continue
        node=mat.node_tree.nodes['sRGB palette converted once']
        node.outputs[0].default_value=linear_rgba('f2f1f5' if frame<=317 or frame>=323 else '7d799a')
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    for fx in state['fx']:
        level=fx['event']['floor'];keys={0:[(309,0.),(315,0.),(316,.72),(319,.83),(321,.80),(325,0.)],1:[(325,0.),(328,0.),(329,.34),(330,.72),(331,.12),(333,.10),(334,.60),(335,.72),(339,0.)],2:[(339,0.),(349,0.),(350,.76),(351,.40),(352,.15),(354,0.)]}[level]
        node=fx['slashes'].data.materials[0].node_tree.nodes['Native pigment opacity'];node.outputs[0].default_value=_source_signal(keys,frame)
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    for name,node in state['receiver_controls']:
        node.outputs[0].default_value=_source_signal([(309,0.),(346,0.),(350,.25),(352,.75),(354,.92)],frame)
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    return {'corridor_peak_contrast':peak,'near_fixture_dark':318<=frame<=321,'native_lamp_pool_count':state['native_lamp_pool_count']}


def _source_corridor_plant(b,z,contract):
    # Native planar leaves at distinct actual depths, on a real pot. The
    # observed art is not a camera-parented reference plane or texture.
    values=_camera_values(contract,330)
    leaves=[[(355,930),(449,830),(473,841),(398,943)],[(445,874),(470,817),(506,821),(527,932)],[(516,934),(543,818),(573,819),(567,981)],[(573,947),(614,824),(645,833),(613,976)],[(612,938),(664,874),(688,884),(655,963)],[(646,891),(696,906),(735,981),(675,951)],[(392,930),(447,920),(473,979),(420,967)],[(484,948),(524,929),(548,1035),(513,1048)],[(548,934),(583,930),(567,1085),(539,1058)],[(603,935),(627,943),(621,1024),(587,998)]]
    for i,path in enumerate(leaves):
        pts=[_native_point(values,*q,y=-1.30+(i%4-1.5)*.09) for q in path]
        b.face(pts,14 if i%3 else 15);b.polyline(pts,.0045,0,True)
    base=_native_point(values,555,1060,y=-1.30)
    b.box((base.x,-1.30,z+.20),(.48,.44,.40),6,edge=0,width=.004)
