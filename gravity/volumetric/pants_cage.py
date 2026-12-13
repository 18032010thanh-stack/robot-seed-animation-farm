"""Connected pants candidate, not an approved Gravity asset.

The cloth has one waist, a shared seat/crotch gusset and two cuff openings.
It is authored once in anatomical rest coordinates and bound to the existing
58-bone skeleton. No camera, source pixels or screen-contour API is accepted.
Hidden cross sections and weights are candidates, not recovered anatomy.
"""
from __future__ import annotations
import json
import math
import bpy
import bmesh
from mathutils import Matrix, Vector

VERSION = 'gravity_connected_pants_r10_compact_anatomical_profile_1'
SIDES = 16


def _ease(t):
    t = max(0., min(1., t))
    return t*t*(3.-2.*t)


def _bone_matrix(head, tail):
    """Canonical bone Y-axis, with front -Y used as the roll reference."""
    y = (tail-head).normalized()
    z = Vector((0., -1., 0.))
    z = (z-y*z.dot(y)).normalized()
    x = y.cross(z).normalized()
    m = Matrix(((x.x,y.x,z.x,head.x), (x.y,y.y,z.y,head.y),
                (x.z,y.z,z.z,head.z), (0.,0.,0.,1.)))
    return m


def _blend(a, b, t):
    out = {name: value*(1.-t) for name,value in a.items()}
    for name,value in b.items(): out[name] = out.get(name,0.)+value*t
    return {name:value for name,value in out.items() if value>1.e-10}


def build_pants(material, rig, collection, rest_targets, markers, shirt=None):
    """Return (one skinned cloth mesh, build receipt), without outlining it.

    Caller replaces GravityPelvisTrousers, both GravityTrouserLeg and both
    GravityTrouserCuff objects together. Feet, all bones, pose functions,
    camera and floor remain unchanged. `shirt` is only an interface marker;
    this helper never moves another garment or performs per-frame pushout.
    """
    if len(rig.data.bones) != 58:
        raise ValueError('This bounded candidate requires the preserved 58-bone rig')
    pelvis = Vector(rest_targets['pelvis'])
    half_hip = (Vector(markers['hip_r'])-Vector(markers['hip_l'])).length*.5
    canonical = {'pelvis': _bone_matrix(Vector(), Vector((0.,0.,.18)))}
    lengths = {}
    maps = {'pelvis': rig.data.bones['pelvis'].matrix_local @ canonical['pelvis'].inverted()}
    canonical_hips = {}
    for side,sign in (('l',-1.),('r',1.)):
        suffix = side.upper()
        hip = Vector((sign*half_hip,0.,0.))
        thigh = rig.data.bones['thigh.'+suffix].length
        shin = rig.data.bones['shin.'+suffix].length
        knee = hip+Vector((0.,0.,-thigh))
        ankle = knee+Vector((0.,0.,-shin))
        canonical_hips[side] = hip
        lengths[side] = (thigh,shin)
        for name,a,b in (('thigh.'+suffix,hip,knee),('shin.'+suffix,knee,ankle)):
            canonical[name] = _bone_matrix(a,b)
            maps[name] = rig.data.bones[name].matrix_local @ canonical[name].inverted()

    points, weights, regions, faces, rings = [], [], [], [], {}
    def append(point, weight, region):
        total=sum(weight.values())
        if total<=0. or any(v<0. for v in weight.values()): raise ValueError('Invalid pants weight')
        weight={name:value/total for name,value in weight.items() if value>1.e-10}
        if any(name not in maps for name in weight): raise ValueError('Unknown pants control')
        index=len(points)
        points.append(Vector(point));weights.append(weight);regions.append(region)
        return index
    def bridge(a,b):
        if len(a)!=len(b):raise ValueError('Unequal cloth loops')
        for j in range(len(a)):
            k=(j+1)%len(a)
            faces.append((a[j],a[k],b[k],b[j]))

    # Proximal waist/seat volume is separate from neither leg: top circles
    # are joined by a four-quad crotch panel and one shared outer seat loop.
    # The smaller proximal radius and deliberate profile replace the old
    # independent, sinusoid-inflated root tubes, not their screen outline.
    for side in ('l','r'):
        suffix=side.upper();hip=canonical_hips[side]
        thigh,shin=lengths[side]
        section=[]
        for t,rx,ry,owner in ((.17,half_hip*.78,.106,.35),
                              (.29,.111,.113,.70),(.46,.116,.117,1.),
                              (.68,.120,.121,1.),(.84,.122,.123,1.),
                              (.95,.123,.125,1.),(1.,.123,.125,1.)):
            wm=_blend({'pelvis':1.},{'thigh.'+suffix:1.},owner)
            if t>.76:
                blend=.5*(t-.76)/.24
                wm=_blend(wm,{'shin.'+suffix:1.},blend)
            section.append((hip+Vector((0.,0.,-thigh*t)),rx,ry,wm,'thigh'))
        target_cuff=Vector(markers['ankle_'+side])+Vector((0.,0.,-.065 if side=='l' else -.025))
        canonical_ankle=hip+Vector((0.,0.,-thigh-shin))
        cuff_delta=maps['shin.'+suffix].inverted()@target_cuff-canonical_ankle
        for t in (.08,.25,.48,.72,.90,.97,1.):
            center=hip+Vector((0.,0.,-thigh-shin*t))+cuff_delta*_ease((t-.48)/.52)
            # Retain the distal cuff radius/centre gauge. The foot mesh and
            # planted joint targets are not modified to hide cloth defects.
            rx=.123+(.108-.123)*t
            ry=.125+(.111-.125)*t
            fullness=1.+.045*math.sin(math.pi*t)
            rx*=fullness;ry*=fullness
            blend=max(0.,.5*(1.-t/.24))
            wm={'shin.'+suffix:1.-blend,'thigh.'+suffix:blend}
            section.append((center,rx,ry,wm,'shin'))
        side_rings=[]
        for n,(center,rx,ry,wm,region) in enumerate(section):
            row=[]
            for j in range(SIDES):
                angle=2.*math.pi*j/SIDES
                row.append(append(center+Vector((rx*math.cos(angle),ry*math.sin(angle),0.)),wm,side+'_'+region))
            side_rings.append(row)
            if n:bridge(side_rings[n-1],row)
        rings[side]=side_rings

    left,right=rings['l'][0],rings['r'][0]
    # L's inner four edges (-45..+45 degrees) correspond front-to-back to
    # R's inner four edges (225..135 degrees). No interior hip cap exists.
    li=[left[j%SIDES] for j in range(-2,3)]
    ri=[right[j%SIDES] for j in range(10,5,-1)]
    for j in range(4):faces.append((li[j],li[j+1],ri[j+1],ri[j]))
    outer=[left[j%SIDES] for j in range(2,15)]+[right[j%SIDES] for j in range(10,23)]
    if len(outer)!=26 or len(set(outer))!=26:raise ValueError('Invalid shared seat loop')
    base=list(outer);old=base
    for t,z,rx,ry in ((.38,-.055,.267,.145),(.76,.028,.286,.145),(1.,.080,.286,.142)):
        row=[]
        for index in base:
            p=points[index];angle=math.atan2(p.y,p.x)
            target=Vector((rx*math.cos(angle),ry*math.sin(angle),z))
            q=p.lerp(target,t)
            wm=_blend(weights[index],{'pelvis':1.},_ease(t))
            row.append(append(q,wm,'shared_seat' if t<1. else 'waist_boundary'))
        bridge(old,row);old=row
    waist=old

    # One anatomical bind conversion. No topology rebuild or point fitting
    # occurs after a frame changes. Existing bone rolls/transforms are read.
    vertices=[]
    for point,wm in zip(points,weights):
        out=Vector()
        for name,value in wm.items():out+=(maps[name]@point)*value
        vertices.append(tuple(out))
    mesh=bpy.data.meshes.new('GravityConnectedPantsCageMesh')
    mesh.from_pydata(vertices,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    # Open cloth winding: test a distal L-leg side panel against its known
    # anatomical centreline; this is not a camera-facing normal decision.
    probe=bm.faces[(len(rings['l'])-2)*SIDES]
    center=probe.calc_center_median()
    a=Vector(markers['knee_l']);b=Vector(markers['ankle_l'])
    axis=b-a;q=a+axis*max(0.,min(1.,(center-a).dot(axis)/axis.length_squared))
    if probe.normal.dot(center-q)<0.:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(mesh);bm.free();mesh.update()
    obj=bpy.data.objects.new('GravityConnectedPants',mesh);collection.objects.link(obj)
    obj.parent=rig;obj.matrix_parent_inverse=Matrix.Identity(4)
    mesh.materials.append(material)
    for polygon in mesh.polygons:polygon.use_smooth=True
    groups={}
    for i,wm in enumerate(weights):
        for name,value in wm.items():
            if name not in groups:groups[name]=obj.vertex_groups.new(name=name)
            groups[name].add([i],value,'REPLACE')
    attr=mesh.attributes.new('gravity_pants_region','INT','POINT')
    region_names=sorted(set(regions));region_ids={name:i for i,name in enumerate(region_names)}
    for d,name in zip(attr.data,regions):d.value=region_ids[name]
    arm=obj.modifiers.new('Preserved 58-bone armature','ARMATURE');arm.object=rig
    arm.use_deform_preserve_volume=True
    sub=obj.modifiers.new('One post-armature cloth subdivision','SUBSURF')
    sub.subdivision_type='CATMULL_CLARK';sub.levels=1;sub.render_levels=1
    solid=obj.modifiers.new('Cloth thickness inward only','SOLIDIFY')
    solid.thickness=.008;solid.offset=-1.;solid.use_even_offset=False
    boundaries={'waist':waist,'cuff_l':rings['l'][-1],'cuff_r':rings['r'][-1]}
    obj['gravity_geometry_role']='shared_waist_seat_crotch_and_two_legs'
    obj['gravity_actor_version']=VERSION
    obj['gravity_reference_image_inputs']=0
    obj['gravity_visual_status']='R07_STRUCTURAL_CANDIDATE_NOT_RENDERED'
    obj['gravity_no_internal_hip_caps']=True
    obj['gravity_expected_boundary_loops']=3
    obj['gravity_boundary_vertices']=json.dumps(boundaries,separators=(',',':'))
    obj['gravity_pants_region_names']=json.dumps(region_names)
    obj['gravity_outline_thickness_hint']=.012
    receipt={'version':VERSION,'status':'R07_UNRENDERED_CANDIDATE',
             'vertex_count':len(vertices),'quad_count':len(faces),
             'intended_boundary_loops':{k:len(v) for k,v in boundaries.items()},
             'boundary_vertices':boundaries,'bone_count':len(rig.data.bones),
             'inferred_gauge':{'hip_half_spacing_m':half_hip,'waist_radii_m':[.286,.142],
                               'top_thigh_radius_m':[half_hip*.78,.106],
                               'knee_radii_m':[.123,.125],
                               'distal_cuff_radii_m':[.108,.111],
                               'cloth_thickness_m':.008},
             'shirt_modified':False,'shirt_clearance':'REQUIRES_SAME_POSE_VISIBILITY_CHECK',
             'removed_source_objects':['GravityPelvisTrousers','GravityTrouserLeg.L','GravityTrouserLeg.R','GravityTrouserCuff.L','GravityTrouserCuff.R'],
             'preserved':['58 bones and rest matrices','all authored pose functions','all foot and toe meshes','all cameras','floor/basin'],
             'limits':['Canonical cross sections and semantic weights are inferred.',
                       'Shared topology removes root boundary loops, not all garment occlusion or silhouette mismatch.',
                       'Build checks cannot establish visual fidelity, full self-collision freedom or source motion PASS.']}
    return obj,receipt
