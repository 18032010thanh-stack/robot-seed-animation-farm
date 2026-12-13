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

ROOT = Path(__file__).resolve().parent
CONTRACT_PATH = ROOT / "data" / "office_309_354.json"
VERSION = "office_native_r12_1"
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
            edge.inputs[1].default_value = .014
            t.links.new(fract.outputs[0], edge.inputs[0])
            masks.append(edge.outputs[0])
        maximum = _node(t, "ShaderNodeMath", "Ceiling seam union")
        maximum.operation = "MAXIMUM"
        t.links.new(masks[0], maximum.inputs[0]); t.links.new(masks[1], maximum.inputs[1])
        mix = _node(t, "ShaderNodeMixRGB", "Subordinate ceiling grid")
        t.links.new(maximum.outputs[0], mix.inputs[0])
        t.links.new(pigment, mix.inputs[1])
        mix.inputs[2].default_value = linear_rgba("726d6b")
        pigment = mix.outputs[0]
    if name in {'neutral architecture','chair cool','chair ochre','desk cool','desk warm',
                'partition cool','partition warm','floor40 wall','column cool return',
                'column warm face','carpet','ceiling'}:
        # A common world-space illustration field casts the SAME diagonal
        # window-light shape over wall, column, desk and floor pigment. This
        # replaces disconnected yellow boxes and preserves parallax.
        direction=_node(t,'ShaderNodeVectorMath','Window light projection direction')
        direction.operation='DOT_PRODUCT';direction.inputs[1].default_value=(-.48,1.,.50)
        t.links.new(geometry.outputs['Position'],direction.inputs[0])
        phase=_node(t,'ShaderNodeMath','Shared window light pitch');phase.operation='MULTIPLY';phase.inputs[1].default_value=1/4.8
        t.links.new(direction.outputs['Value'],phase.inputs[0])
        fract=_node(t,'ShaderNodeMath','Shared light fraction');fract.operation='FRACT';t.links.new(phase.outputs[0],fract.inputs[0])
        band=_node(t,'ShaderNodeMath','Window light opening');band.operation='LESS_THAN';band.inputs[1].default_value=.37;t.links.new(fract.outputs[0],band.inputs[0])
        falloff=_node(t,'ShaderNodeMapRange','Light enters from actual window wall');falloff.clamp=True
        falloff.inputs['From Min'].default_value=4;falloff.inputs['From Max'].default_value=12
        falloff.inputs['To Min'].default_value=.86;falloff.inputs['To Max'].default_value=.12
        t.links.new(sep.outputs['X'],falloff.inputs['Value'])
        mask=_node(t,'ShaderNodeMath','Source diagonal surface light');mask.operation='MULTIPLY'
        t.links.new(band.outputs[0],mask.inputs[0]);t.links.new(falloff.outputs['Result'],mask.inputs[1])
        if ceiling:
            lower=_node(t,'ShaderNodeMath','Floor40 ceiling lower bound');lower.operation='GREATER_THAN';lower.inputs[1].default_value=-2
            upper=_node(t,'ShaderNodeMath','Floor40 ceiling upper bound');upper.operation='LESS_THAN';upper.inputs[1].default_value=0
            t.links.new(sep.outputs['Z'],lower.inputs[0]);t.links.new(sep.outputs['Z'],upper.inputs[0])
            both=_node(t,'ShaderNodeMath','Only corridor ceiling beams');both.operation='MULTIPLY';t.links.new(lower.outputs[0],both.inputs[0]);t.links.new(upper.outputs[0],both.inputs[1])
            factor=_node(t,'ShaderNodeMath','Corridor ceiling beam strength');factor.operation='MULTIPLY';t.links.new(mask.outputs[0],factor.inputs[0]);t.links.new(both.outputs[0],factor.inputs[1]);light_mask=factor.outputs[0]
        else:light_mask=mask.outputs[0]
        wash=_node(t,'ShaderNodeMixRGB','Broad painted window illumination')
        t.links.new(light_mask,wash.inputs[0]);t.links.new(pigment,wash.inputs[1])
        wash.inputs[2].default_value=linear_rgba('b3a899' if ceiling else 'f0dbab')
        pigment=wash.outputs[0]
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
    ramp.inputs["To Min"].default_value = .52; ramp.inputs["To Max"].default_value = 0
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
    b.box((0,0,0), (*size,.035), 9 if lit else 25, edge=0, width=.007)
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
                divider_top=1.435,back_top=None,warmth=False):
    # The two sides have distinct source pigments; a whole tan table erased
    # the source's cool left worktop and warm right worktop separation.
    b.box((x-width/4,y+length/2,z+top),(width/2,length,.075),4,edge=0)
    b.box((x+width/4,y+length/2,z+top),(width/2,length,.075),5 if warmth else 4,edge=0)
    # Opposing under-desk panels and metal runners are actual depth geometry.
    for side in (-1,1):
        b.box((x+side*(width/2-.195),y+length/2,z+top/2),(.055,length-.12,top-.07),6,edge=0)
        for yy in (y+.18,y+length-.18):
            b.box((x+side*(width/2-.275),yy,z+.10),(.12,.52,.07),2,edge=0)
    divider_low=top+.005;divider_height=divider_top-divider_low
    b.box((x,y+length/2,z+(divider_top+divider_low)/2),(.055,length,divider_height),6,edge=0)
    for yy in (y+length,):
        back=divider_top if back_top is None else back_top
        b.box((x,yy,z+(back+divider_low)/2),(width,.055,back-divider_low),7,edge=0)
    # Small attached paper rectangles have thinner colored edges than props.
    for i in range(max(3,int(length/.85))):
        yy = y+.45+i*.77
        zz = z+divider_low+divider_height*.5+(.10 if i%2 else -.09)
        sx = x-.030
        w,h = (.11,.20) if i%3 else (.16,.23)
        points=[(sx,yy-w/2,zz-h/2),(sx,yy+w/2,zz-h/2),
                (sx,yy+w/2,zz+h/2),(sx,yy-w/2,zz+h/2)]
        b.face(points,8); b.polyline(points,.003,0,True)


def _floor40_room(b, z):
    # The block defines the source's right-side corridor; its front face is
    # not an image plane and remains occluding from changed camera angles.
    b.box((7.575,12.0,z+1.70),(3.70,8.0,3.40),10,edge=0,width=.009,
          face_mats=[10,10,6,10,10,10])
    # Front-wall sign: native shape strokes, including a genuinely open zero.
    b.box((7.46,7.962,z+2.08),(2.30,.045,1.52),11,edge=0,width=.012)
    front_y=7.931
    # Number4 consists of broad trapezoid strokes; coordinates are local XZ.
    def digit_poly(points):
        b.face([(6.58+x*.88,front_y,z+1.56+v) for x,v in points],12)
    digit_poly([(0,.42),(.51,1.04),(.78,1.04),(.30,.43)])
    digit_poly([(0,.42),(.88,.42),(.88,.22),(0,.22)])
    digit_poly([(.54,.72),(.77,.72),(.77,0),(.54,0)])
    outer=[];inner=[]
    for i in range(48):
        a=2*math.pi*i/48
        outer.append((8.05+.39*math.cos(a),front_y,z+2.10+.55*math.sin(a)))
        inner.append((8.05+.20*math.cos(a),front_y-.001,z+2.10+.32*math.sin(a)))
    for i in range(48):
        j=(i+1)%48;b.face([outer[i],outer[j],inner[j],inner[i]],12)
    # Side-wall circular wayfinding plaque, seen at the near right edge.
    b.box((9.432,1.5,z+2.15),(.035,1.05,1.37),11,edge=0)
    ring=[]
    for i in range(65):
        a=2*math.pi*i/64;ring.append((9.455,1.5+.31*math.cos(a),z+2.15+.47*math.sin(a)))
    b.polyline(ring,.013,13)


def _plant(b,z):
    # A narrow native polygon-leaf plant seen by the first floor40 column.
    b.box((2.75,.0,z+.25),(.50,.50,.48),6,edge=0,width=.005)
    for i in range(13):
        a=2*math.pi*i/13
        length=.75+.25*math.sin(i*2.7)
        root=Vector((2.75,0,z+.50))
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
    ceiling_height=3.94 if lower else 3.7
    window_pitch=1.7028142104 if lower else 2.4
    b=_Mesh(mats)
    # Open front edge is a deliberate cutaway needed to see the lower storey
    # through the source slab transition. It never uses a reference plate.
    b.box((10.75,38.25,z-.12),(21.5,79.5,.24),16)
    b.box((10.75,38.25,z+ceiling_height+.04),(21.5,79.5,.08),17)
    # Dark structural section crosses the image during each downward wipe.
    # Its depth, seams and light ticks are actual editable 3D geometry.
    if level in (0,1):
        b.box((8,-1.51,z-.40),(56,.12,.80),18,edge=0,width=.006)
        for x in range(-20,37):
            b.line((x,-1.578,z-.77),(x,-1.578,z-.04),.004,19)
        for x in range(-20,37,2):
            b.box((x+.55,-1.585,z-.68),(1.05,.018,.075),20)
    # Window wall: repeated real mullions and sill/lintel rails.
    for i in range(-1,34):
        yy=i*window_pitch
        b.box((0,yy,z+ceiling_height/2),(.18,.13,ceiling_height),1,edge=0,width=.006)
    for zz,thick in ((.09,.17),(1.15 if lower else .91,.20),(ceiling_height-.07,.15)):
        b.box((0,38.25,z+zz),(.19,79.5,thick),1,edge=0,width=.006)
    first_col=2.5 if corridor else (9.50765 if lower else 10.6)
    for i in range(9):
        yy=first_col+i*(5.96 if lower else 8.4)
        b.box((1.40368 if lower else 1.35,yy,z+ceiling_height/2),
              (.89746 if lower else .78,.69108 if lower else .90,ceiling_height),1,edge=0,width=.009,
              face_mats=[1,1,21,1,22,1])
    # Three furniture banks, using shared chair/lamp meshes rather than copies
    # of source appearance. Only source-visible layout families are built.
    centers=(4.80,12.0,18.0) if corridor else ((4.47895,10.9,17.2) if lower else (5.65,12.0,18.0))
    first_y=.60 if corridor else (.68923 if lower else -1.50)
    objects=[]
    for row in range(8):
        yy=first_y+row*(6.17554 if lower else 8.4)
        for bank,x in enumerate(centers):
            if corridor and bank==1 and row<2:
                continue  # occupied by the source floor40 wall block
            _table_bank(b,x,yy,z,length=4.37554 if lower else 6.5,
                        width=2.51855 if lower else 2.75,top=.84759 if lower else .76,
                        divider_top=1.41501 if lower else 1.435,warmth=(bank%2==0))
            for step in ((.9,2.7) if lower else (1.0,3.65,5.75)):
                for side in (-1,1):
                    angle=0 if side<0 else math.pi
                    chair=_instance(collection,state['chair_mesh'],
                        f'OFFICE Floor{level} chair {row}-{bank}-{step}-{side}',
                        (x+side*2.12,yy+step+(.90 if level==0 else 0),z),angle)
                    chair.scale.z=.80 if level==0 else (.95 if lower else 1.)
                    objects.append(chair)
            for step in ((1.9,) if lower else (2.0,5.2)):
                for side in (-1,1):
                    lamp=_instance(collection,state['lamp_mesh'],
                        f'OFFICE Floor{level} angle lamp {row}-{bank}-{step}-{side}',
                        (x+side*.85,yy+step,z+(.89 if lower else .802)),0 if side<0 else math.pi)
                    if lower:lamp.scale=(.82,)*3
                    objects.append(lamp)
    if corridor:
        # Source has a cropped foreground bank in front of the first complete
        # work station. Omitting it exposed a full empty table front at F330.
        _table_bank(b,4.20,-5.0,z,length=4.70,width=1.65,back_top=1.56,warmth=True)
        for step in (-3.2,-1.25):
            for side in (-1,1):
                objects.append(_instance(collection,state['chair_mesh'],
                    f'OFFICE Floor1 foreground chair {step}-{side}',
                    (4.20+side*2.12,step,z),0 if side<0 else math.pi))
        lamp=_instance(collection,state['lamp_mesh'],'OFFICE Floor1 foreground lamp',
                       (4.72,.10,z+.802),math.pi)
        lamp.scale.z=.85;objects.append(lamp)
        _floor40_room(b,z);_plant(b,z)
    # Native diagonal amber pigment on physical surfaces. The stencil pattern
    # represents illustrated light entering repeated windows, not reference RGB.
    for i in range(11):
        yy=-.5+i*4.8
        b.face([(.10,yy,z+.006),(4.2,yy+1.25,z+.006),(4.2,yy+2.12,z+.006),(.10,yy+1.82,z+.006)],23)
        if i>=1:
            b.face([(.101,yy+.02,z+1.04),(.101,yy+.28,z+1.04),(.101,yy+.28,z+3.50),(.101,yy+.02,z+3.50)],23)
    objects.append(b.object(collection,f'OFFICE Floor{level} architecture and desks'))
    light_x=((3.96,11.25,18.5),(2.559,9.0,15.5),(2.9438064,9.2,15.5))[level]
    light_y=(-1.120,-.940,1.5996625)[level]
    sizes=((.7073,1.6564),(.6746,1.4660),(.6851976,1.4829437))[level]
    angle=(-.0162,.03825,.0369976)[level]
    lit_rows={0,1,2,3,8,9,10} if corridor else {0,1,6,7,8,9,10}
    for row in range(11):
        for x in light_x:
            objects.extend(_fixture(collection,mats,f'OFFICE Floor{level} ceiling panel {x}-{row}',
                                    (x,light_y+row*(5.2 if lower else 6.4),z+ceiling_height-.019),state['halo_material'],
                                    lit=row in lit_rows,size=sizes,angle=angle))
    return objects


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
    mix.inputs[1].default_value=linear_rgba('546874');mix.inputs[2].default_value=linear_rgba('1d2b46')
    t.links.new(remap.outputs['Result'],mix.inputs[0]);t.links.new(mix.outputs[0],emit.inputs['Color'])
    return mat


def _city_material():
    mat=_paint('night building native window grid','11162e',far=False)
    t=mat.node_tree;emit=t.nodes['Illustrated camera pigment']
    for link in list(emit.inputs['Color'].links):t.links.remove(link)
    geom=t.nodes['World surface geometry'];sep=t.nodes['World coordinates']
    # The skyline is real boxes. Windows are procedural surface pigment with
    # deterministic breaks, not texture files or source-frame fragments.
    axes=[]
    add=_node(t,'ShaderNodeMath','Horizontal facade coordinates');add.operation='ADD'
    t.links.new(sep.outputs['X'],add.inputs[0]);t.links.new(sep.outputs['Y'],add.inputs[1])
    for socket,scale,threshold,label in ((add.outputs[0],1.30,.20,'window columns'),(sep.outputs['Z'],1.10,.25,'window floors')):
        mult=_node(t,'ShaderNodeMath',label+' scale');mult.operation='MULTIPLY';mult.inputs[1].default_value=scale;t.links.new(socket,mult.inputs[0])
        fract=_node(t,'ShaderNodeMath',label+' fraction');fract.operation='FRACT';t.links.new(mult.outputs[0],fract.inputs[0])
        less=_node(t,'ShaderNodeMath',label+' opening');less.operation='LESS_THAN';less.inputs[1].default_value=threshold;t.links.new(fract.outputs[0],less.inputs[0]);axes.append(less.outputs[0])
    both=_node(t,'ShaderNodeMath','Grid opening');both.operation='MULTIPLY';t.links.new(axes[0],both.inputs[0]);t.links.new(axes[1],both.inputs[1])
    noise=_node(t,'ShaderNodeTexNoise','Deterministic lit window occupancy');noise.inputs['Scale'].default_value=7.7;noise.inputs['Detail'].default_value=0
    t.links.new(geom.outputs['Position'],noise.inputs['Vector'])
    gate=_node(t,'ShaderNodeMath','Selected windows');gate.operation='GREATER_THAN';gate.inputs[1].default_value=.54;t.links.new(noise.outputs['Fac'],gate.inputs[0])
    occupancy=_node(t,'ShaderNodeMath','Window grid and occupancy');occupancy.operation='MULTIPLY';t.links.new(both.outputs[0],occupancy.inputs[0]);t.links.new(gate.outputs[0],occupancy.inputs[1])
    mix=_node(t,'ShaderNodeMixRGB','Cold light dots in city')
    mix.inputs[1].default_value=linear_rgba('17172f')
    tint=_node(t,'ShaderNodeValToRGB','Sparse warm and cool city windows')
    tint.color_ramp.elements[0].position=.38;tint.color_ramp.elements[0].color=linear_rgba('91a3b4')
    tint.color_ramp.elements[1].position=.62;tint.color_ramp.elements[1].color=linear_rgba('cbb69b')
    t.links.new(noise.outputs['Fac'],tint.inputs[0]);t.links.new(tint.outputs['Color'],mix.inputs[2])
    t.links.new(occupancy.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],emit.inputs['Color'])
    return mat


def _build_city(state):
    collection=state['collection'];mats=[_sky_material(),_city_material(),
        _paint('cloud ink','1c2d44',far=False),_paint('cloud blue','35485b',far=False),
        _paint('cloud muted light','41546a',far=False),_paint('cloud lower wash','304359',far=False)]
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
        (312,-13,366,36,371,113)]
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
        for patch in range(22):
            u=rng.uniform(-285,275);v=rng.uniform(45,100)
            rx=rng.uniform(30,62);ry=rng.uniform(8,22)
            points=[cloud_point(u+rx*math.cos(i*2*math.pi/40),v+ry*math.sin(i*2*math.pi/40),1+patch*.01) for i in range(40)]
            b.face(points,3 if patch%4 else 4)
        # The bottom wash is a smooth shallow crescent, with no hard angular
        # mountain-shaped points or self-crossing zigzag cloud polygon.
        points=[cloud_point(-350+i*700/48,104+10*math.sin(i*math.pi/48),2) for i in range(49)]
        points.extend(cloud_point(350-i*700/48,119+6*math.sin(i*math.pi/48),2) for i in range(49))
        b.face(points,5)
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


def _fx_network(state,event):
    mats=state['materials'];level=event['floor'];z=-4.5*level
    ceiling=3.94 if level==2 else 3.7
    root=bpy.data.objects.new(f'OFFICE impact floor{level}',None)
    state['collection'].objects.link(root)
    values=_camera_values(state['contract'],event['start']);right,up,forward=_camera_basis(values)
    origin=Vector(values['position']);focal=1920*values['lens_mm']/36
    px,py=((890,573),(555,410),(799,302))[level]
    ray=forward+right*((px-960)/focal)+up*((540-py)/focal)
    anchor=origin+ray*((.16-origin.x)/ray.x)
    root.location=anchor
    impact_height=anchor.z-z
    rng=random.Random(209+level)
    b=_Mesh(mats)
    paths=[]
    # Authored angular networks use shared anchors and branches. The paths
    # stay on the glass plane; flying shards below are separate 3D geometry.
    for branch in range(12):
        angle=branch*2*math.pi/12+.13
        length=1.2+1.8*rng.random()
        pts=[(0,0,0)]
        for step in range(1,5):
            d=length*step/4
            yy=math.cos(angle)*d+rng.uniform(-.24,.24)
            zz=math.sin(angle)*d*.68+rng.uniform(-.14,.14)
            zz=min(ceiling-.16-impact_height,max(.12-impact_height,zz))
            pts.append((0,yy,zz))
        paths.append(pts)
        b.polyline(pts,.014+(branch%3)*.005,24)
        if branch%2==0:
            p=Vector(pts[2]);q=p+Vector((0,.52*(-1 if branch%4 else 1),.58))
            b.line(p,q,.011,24)
    crack=b.object(state['collection'],f'OFFICE floor{level} luminous window cracks');crack.parent=root
    # The angular glass fragments keep thickness and silhouettes as they
    # leave the window. Their deterministic motion is keyed in set_frame.
    debris=[]
    for i in range(18):
        yy=rng.uniform(-2.1,2.1);zz=rng.uniform(-1.4,1.2)
        shape=_Mesh(mats)
        w=rng.uniform(.12,.50);h=rng.uniform(.10,.42)
        pts=[(0,-w/2,-h/2),(.035,w/2,-h/4),(.018,w/5,h/2)]
        shape.face(pts,22 if i%2 else 23);shape.polyline(pts,.006,24,True)
        shard=shape.object(state['collection'],f'OFFICE floor{level} glass fragment{i}')
        shard['gravity_expected_foreground_fx']=True
        shard.parent=root;shard.location=(0,yy,zz)
        debris.append({'object':shard,'origin':tuple(shard.location),'velocity':(rng.uniform(.8,3.8),rng.uniform(-1.4,1.4),rng.uniform(-.8,2.8)),
                       'spin':(rng.uniform(-3,3),rng.uniform(-3,3),rng.uniform(-3,3))})
    # Broad native ceiling slash polygons are floor-attached lighting art.
    slash=_Mesh(mats)
    for i in range(9):
        yy=anchor.y+rng.uniform(-1,2.0)
        end_y=yy+rng.uniform(2,8)
        end_x=rng.uniform(8,19)
        pts=[(.13,yy,z+ceiling-.008),(end_x,end_y,z+ceiling-.008),(end_x,end_y+rng.uniform(.18,1.0),z+ceiling-.008),(.13,yy+.25,z+ceiling-.008)]
        slash.face(pts,23)
    slashobj=slash.object(state['collection'],f'OFFICE floor{level} impact ceiling slashes')
    return {'root':root,'cracks':crack,'debris':debris,'slashes':slashobj,'event':event}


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


def _make_materials():
    # Material indices are local to this environment and never mutate V1 actor
    # materials. Muted environment strokes remain subordinate to actor lines.
    colors=[('tinted contour',INK),('neutral architecture','776c6b'),('chair cool','a499a3'),
            ('chair ochre','bba27b'),('desk cool','d9d3da'),('desk warm','c8a18e'),
            ('partition cool','93838d'),('partition warm','b48e7b'),('attached paper','b2a7bc'),
            ('white ceiling fixture','fffefa'),('floor40 wall','828298'),('floor40 sign','756b5b'),
            ('floor40 number','a7a8c7'),('sign ring','d0bc63'),('plant light','91b987'),
            ('plant shadow','456963'),('carpet','8c929f'),('ceiling','726a6f'),
            ('structural slab','12121f'),('slab fine joints','1c1b29'),('slab light ticks','bbb9a8'),
            ('column cool return','565466'),('column warm face','a79378'),
            ('warm light shape','ead1a3'),('luminous crack','fff0a7'),('unlit ceiling panel','8b8aa6')]
    return [_paint(name,color,far=(i not in (18,19,20,24)),ao=.22 if i in (4,5,16) else 0,
                   checker=i==16,ceiling=i==17) for i,(name,color) in enumerate(colors)]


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
    mats=_make_materials()
    state={'scene':scene,'root':root,'collection':collection,'camera':camera,'contract':contract,
           'materials':mats,'objects':[],'version':VERSION,'source_sha256':source_id(),
           'halo_material':_transparent_glow('ceiling soft halo','a6a5b5',.85)}
    # Shared prototype mesh data never appears as a stray prototype in frame.
    chair=_chair_mesh(mats).object(collection,'OFFICE chair prototype')
    lamp=_lamp_mesh(mats).object(collection,'OFFICE lamp prototype')
    state['chair_mesh']=chair.data;state['lamp_mesh']=lamp.data
    collection.objects.unlink(chair);bpy.data.objects.remove(chair)
    collection.objects.unlink(lamp);bpy.data.objects.remove(lamp)
    for level in range(3):state['objects'].extend(_build_floor(state,level))
    state['objects'].append(_build_city(state))
    state['fx']=[_fx_network(state,event) for event in contract['fx_events']]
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
        fx['cracks'].hide_render=not active;fx['slashes'].hide_render=not active
        animated.extend([fx['cracks'],fx['slashes']])
        for shard in fx['debris']:
            obj=shard['object'];origin=Vector(shard['origin']);velocity=Vector(shard['velocity'])
            obj.location=origin+velocity*age+Vector((0,0,-4.9*age*age))
            obj.rotation_euler=tuple(v*age for v in shard['spin'])
            obj.hide_render=not active or frame<event['start']+1
            animated.append(obj)
        fx_receipts.append({'floor':event['floor'],'active':active,'age_seconds':age,'network_growth':growth})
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
             'camera':values,'fx':fx_receipts,'actor_contact_anchors':anchors,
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
    for j in range(7):
        for name,z in (('top',3.7),('sill',.9)):
            p=world_to_camera_view(scene,camera,Vector((0,j*2.4,z)))
            projected.append({'point':f'window{j}_{name}','pixel':[p.x*1920,(1-p.y)*1080],'depth':p.z})
    return {'version':VERSION,'source_sha256':state['source_sha256'],'source_reference_sha256':REFERENCE_SHA256,
            'mesh_objects':len(meshes),'unique_meshes':len({obj.data.as_pointer() for obj in meshes}),
            'mesh_vertices_unique':sum(len(mesh.vertices) for mesh in {obj.data for obj in meshes}),
            'external_image_inputs':image_inputs,'image_texture_nodes':texture_nodes,
            'native_floor_count':3,'source_frame':scene.frame_current,'camera_type':camera.data.type,
            'window_landmark_projection':projected,'actor_pair_renderable':False,
            'structural_status':'NATIVE_BUILD_VALIDATED_ONLY','visual_status':'NOT_APPROVED',
            'known_open':state['contract']['known_open']}
