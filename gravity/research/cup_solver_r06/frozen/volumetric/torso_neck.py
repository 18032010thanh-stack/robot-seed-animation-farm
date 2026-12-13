"""Private R06 continuous torso/neck cage; not a visual approval.

No input accepts a camera, screen outline or reference image. Lower torso
bind rings reuse V1's anatomical sections. The upper chest, clavicular flare
and neck are a single shared-vertex surface with semantic weights. The only
caps are under the pelvis and inside the head, not at the neck/chest junction.
The native 58-bone rig and all pose/staging functions remain unchanged.
"""
from __future__ import annotations
import json
import math
import bpy
import bmesh
from mathutils import Matrix, Vector

VERSION = 'gravity_private_r06_continuous_torso_neck_1'
SIDES = 16
TORSO_PARAMETERS = (0., .20, .42, .66, .84, 1.)
LOWER_RADII = ((.28, .12), (.31, .14), (.33, .145), (.35, .145))
# s, lateral/depth radii, neck/head ownership, maximum lateral clavicle,
# residual spine.upper ownership. Units are inferred model metres, not a
# recovered physical body. The .178-.180 upper half-width replaces .14.
NECK_SECTIONS = (
    (0.,   .330, .130, .00, .00, .20, .16),
    (.18,  .305, .141, .10, .00, .24, .08),
    (.36,  .260, .145, .30, .05, .18, .00),
    (.54,  .215, .140, .50, .15, .08, .00),
    (.72,  .185, .134, .50, .35, .025, .00),
    (.86,  .178, .130, .35, .60, .00, .00),
    (1.,   .180, .130, .10, .90, .00, .00),
)


def _ease(t):
    t = max(0., min(1., t))
    return t*t*(3.-2.*t)


def _torso_section(pelvis, chest, shoulder_axis, t):
    # The retained V1 anatomical-section rule; not perpendicular to the
    # oblique crouching centerline, which previously distorted the hem.
    right = Vector((1., 0., 0.)).lerp(shoulder_axis.normalized(), _ease(t)).normalized()
    front = Vector((right.y, -right.x, 0.)).normalized()
    up = front.cross(right).normalized()
    basis = Matrix(((right.x, up.x, front.x), (right.y, up.y, front.y),
                    (right.z, up.z, front.z)))
    center = (pelvis+Vector((0.,0.,-.10))).lerp(chest+Vector((0.,0.,.14)), t)
    return center+Vector((0., .05*math.sin(math.pi*t), 0.)), basis


def _torso_weights(t):
    controls = ((0., 'pelvis'), (.30, 'spine.lower'), (.68, 'spine.upper'), (1., 'chest'))
    for (a, na), (b, nb) in zip(controls, controls[1:]):
        if t <= b:
            v = max(0., min(1., (t-a)/(b-a)))
            return {na: 1.-v, nb: v}
    return {'chest': 1.}


def _hermite(a, b, da, db, t):
    t2, t3 = t*t, t*t*t
    return a*(2*t3-3*t2+1) + da*(t3-2*t2+t) + b*(-2*t3+3*t2) + db*(t3-t2)


def build_torso_neck(material, rig, collection, rest_targets, markers, torso_sections=None):
    """Return (mesh object, receipt); never modify bones or apply an outline.

    Mesh coordinates are the existing armature bind coordinates. The caller
    replaces GravityTorsoSkin and GravityNeck with this one object and keeps
    it outside any old inflated-outline list. A single subdivision follows
    armature deformation. Visual checks must include cup7954/7969/7994 and
    compressed rise8058/8117; this helper cannot approve those results.
    """
    pelvis = Vector(rest_targets['pelvis'])
    chest = Vector(markers['chest'])
    shoulder_axis = Vector(markers['shoulder_r'])-Vector(markers['shoulder_l'])
    if torso_sections is None:
        torso_sections = [_torso_section(pelvis, chest, shoulder_axis, t) for t in TORSO_PARAMETERS]
    if len(torso_sections) != 6:
        raise ValueError('Six retained V1 torso sections required')
    head_center = Vector(rest_targets['head'])
    # Its bone-local Y is the anatomical head-up axis; local Z is front.
    head_basis = rig.data.bones['head'].matrix_local.to_3x3().normalized()
    lower_center, lower_basis = torso_sections[4]
    lower_center, lower_basis = Vector(lower_center), Matrix(lower_basis)
    upper_center = (head_center + head_basis.col[0]*-.04
                    + head_basis.col[1]*-.43 + head_basis.col[2]*-.02)
    length = (upper_center-lower_center).length
    if length < .08:
        raise ValueError('Insufficient anatomical neck span for this bind')
    tangent_lower = lower_basis.col[1].normalized()*length*.55
    tangent_upper = head_basis.col[1].normalized()*length*.55
    q0, q1 = lower_basis.to_quaternion(), head_basis.to_quaternion()
    rings = []
    for i, (t, radii) in enumerate(zip(TORSO_PARAMETERS[:4], LOWER_RADII)):
        center, basis = torso_sections[i]
        rings.append({'name': 'retained_lower_torso_'+str(i), 'center': Vector(center),
                      'basis': Matrix(basis), 'radii': radii, 'weights': _torso_weights(t),
                      'region': 'retained_torso', 't': t})
    for s, rx, rz, neck, head, clavicle, spine in NECK_SECTIONS:
        center = _hermite(lower_center, upper_center, tangent_lower, tangent_upper, s)
        basis = q0.slerp(q1, _ease(s)).to_matrix()
        rings.append({'name': 'chest_to_neck_'+str(s), 'center': center, 'basis': basis,
                      'radii': (rx, rz), 'weights': None, 'region': 'continuous_neck_transition',
                      's': s, 'neck': neck, 'head': head, 'clavicle': clavicle, 'spine': spine})
    # A support loop and terminal cap are buried inside the head. It is not
    # an exposed neck cap or a second overlapping neck primitive.
    rings.append({'name': 'buried_skull_attachment',
                  'center': upper_center+head_basis.col[1]*.055,
                  'basis': head_basis, 'radii': (.175, .125), 'weights': {'head': 1.},
                  'region': 'inside_head', 's': 1.1})
    vertices, faces, weights, vertex_regions, ring_rows = [], [], [], [], []
    for ring_index, row in enumerate(rings):
        center, basis = row['center'], row['basis']
        rx, rz = row['radii']
        ids = []
        for j in range(SIDES):
            angle = 2*math.pi*j/SIDES
            c, sn = math.cos(angle), math.sin(angle)
            vertices.append(tuple(center+basis@Vector((rx*c, 0., rz*sn))))
            if row['weights'] is not None:
                wm = dict(row['weights'])
            else:
                clav = row['clavicle']*abs(c)**1.5
                wm = {'neck': row['neck'], 'head': row['head'],
                      'spine.upper': row['spine'],
                      'clavicle.'+('L' if c<0 else 'R'): clav,
                      'chest': 1.-row['neck']-row['head']-row['spine']-clav}
            wm = {bone: value for bone, value in wm.items() if value>1.e-10}
            if any(v<0 for v in wm.values()) or abs(sum(wm.values())-1.)>1.e-7:
                raise ValueError('Invalid semantic neck weights')
            if any(name not in rig.data.bones for name in wm):
                raise ValueError('Unknown bone in neck cage')
            weights.append(wm)
            vertex_regions.append(ring_index)
            ids.append(len(vertices)-1)
        ring_rows.append({'name': row['name'], 'vertices': ids, 'center': list(center),
                          'radii': list(row['radii']), 'region': row['region']})
    for i in range(len(rings)-1):
        for j in range(SIDES):
            a=i*SIDES+j; b=i*SIDES+(j+1)%SIDES
            faces.append((a,a+SIDES,b+SIDES,b))
    # Quad fans have their high-valence poles hidden under pelvis/in skull.
    for ri in (0, len(rings)-1):
        pole=len(vertices); vertices.append(tuple(rings[ri]['center']))
        weights.append(dict(weights[ri*SIDES])); vertex_regions.append(ri)
        for j in range(0,SIDES,2):
            face=(ri*SIDES+j,ri*SIDES+(j+1)%SIDES,ri*SIDES+(j+2)%SIDES,pole)
            faces.append(face if ri==0 else tuple(reversed(face)))
    mesh=bpy.data.meshes.new('GravityTorsoNeckCageMesh')
    mesh.from_pydata(vertices,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(mesh);bm.free();mesh.update()
    obj=bpy.data.objects.new('GravityTorsoNeck',mesh);collection.objects.link(obj)
    obj.parent=rig;obj.matrix_parent_inverse=Matrix.Identity(4)
    mesh.materials.append(material)
    for polygon in mesh.polygons:polygon.use_smooth=True
    groups={}
    for i,wm in enumerate(weights):
        for bone,value in wm.items():
            if bone not in groups:groups[bone]=obj.vertex_groups.new(name=bone)
            groups[bone].add([i],value,'REPLACE')
    semantic=mesh.attributes.new('gravity_anatomical_ring','INT','POINT')
    for item,value in zip(semantic.data,vertex_regions):item.value=value
    arm=obj.modifiers.new('GravityArmature','ARMATURE');arm.object=rig
    arm.use_deform_preserve_volume=True
    sub=obj.modifiers.new('One post-armature anatomical subdivision','SUBSURF')
    sub.subdivision_type='CATMULL_CLARK';sub.levels=1;sub.render_levels=1
    obj['gravity_actor_version']=VERSION
    obj['gravity_geometry_role']='continuous_torso_clavicular_flare_neck_cage'
    obj['gravity_visual_status']='PRIVATE_BUILD_ONLY_NOT_RENDERED'
    obj['gravity_reference_image_inputs']=0
    obj['gravity_cage_rings']=json.dumps(ring_rows,separators=(',',':'))
    obj['gravity_no_internal_neck_chest_caps']=True
    obj['gravity_source_evidence']='source7954 curved three-quarter flare;7994 broad concave neck shoulders; compressed8058/8117 regression required'
    obj['gravity_inference']='neck width/depth and hidden cross sections inferred; not recovered original anatomy'
    receipt={
        'version':VERSION,'status':'PRIVATE_CANDIDATE_BUILD_NOT_VISUAL_APPROVAL',
        'vertices':len(vertices),'quads':len(faces),'rings':len(rings),
        'preserved_lower_torso_rings':4,'preserved_lower_vertices':4*SIDES,
        'upper_half_width_range_m':[.178,.185],
        'neck_chest_shared_vertex_surface':True,'internal_junction_caps':0,
        'modifiers':['ARMATURE','SUBSURF_LEVEL_1'],'no_new_bones':True,
        'semantic_weights':'retained pelvis/spine; chest/clavicles to neck/head; no nearest-surface transfer',
        'per_frame_rebuilds':0,'source_screen_coordinates_used':False,
        'no_outline_added':True,'ring_rows':ring_rows,
        'unverified':['visible source silhouette','shirt clearance','compressed fold behavior',
                      'continuous motion','head attachment under posed skin','full-film suitability']}
    return obj,receipt
