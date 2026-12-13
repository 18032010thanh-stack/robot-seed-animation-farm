"""Source-specific adult pair for native Gravity OFFICE309–354.

This is an independent adult design, not the CUP/RISE child body. Reuses only
V1's closed loft/skin, analytic IK, color conversion and native silhouette
helpers. Human hero anatomy, bare cartoon protagonist, wardrobe, grip hand,
face, hair, cape, halo and the global-time placement are authored here.

API: build(scene, office_state) -> pair; set_frame(pair, frame, keyframe=False)
-> evidence; validate(pair) -> structural metrics. Rendering belongs to the
GitHub-only driver. A build is never a visual pass. Exact source comparison
and continuous motion review remain required.
"""
from __future__ import annotations
import hashlib
import json
import math
from collections import OrderedDict
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from volumetric.character import _loft, _mesh, _solve_two
from volumetric.materials import linear_rgba, add_outline, _make_ink

ROOT=Path(__file__).resolve().parents[2]
import office_grip_constraints_r15 as jaw_contact
DATA=ROOT/'data'/'office_actors_309_354.json'
VERSION='office_adult_pair_r15_coupled_stage_candidate_2'
HERO_ARM_PROFILE=(.105,.108,.100,.080,.057,.055,.066,.052,.034)
RADIUS=.30
# Source-visible hand wraps the rear/near surface of the narrow neck. The
# old torso-center point was inside the body and overextended the arm on the
# final two visible entry frames. This remains one fixed anatomical target.
NECK_GRIP_LOCAL=Vector((.04,-.06,1.45))


def source_id():
    h=hashlib.sha256()
    for p in (Path(__file__),DATA,ROOT/'volumetric'/'character.py',ROOT/'volumetric'/'materials.py',ROOT/'native_canvas.py'):
        h.update(p.relative_to(ROOT).as_posix().encode()+b'\0');h.update(p.read_bytes())
    return h.hexdigest()


def _palette(name,lit,shadow,*,light=(-.55,-.45,.72),flat=False,alpha=1.,strength=1.):
    """One broad native painted shadow; no image texture or renderer switch."""
    m=bpy.data.materials.new('OFFICE ACTOR '+name);m.use_nodes=True;m.node_tree.nodes.clear()
    m.diffuse_color=linear_rgba(lit);m['gravity_image_inputs']=0;m['gravity_actor_style']=VERSION
    t=m.node_tree;n=t.nodes;l=t.links
    out=n.new('ShaderNodeOutputMaterial');emit=n.new('ShaderNodeEmission')
    emit.inputs['Strength'].default_value=strength
    base=n.new('ShaderNodeRGB');base.outputs[0].default_value=linear_rgba(lit)
    if flat:color=base.outputs[0]
    else:
        geo=n.new('ShaderNodeNewGeometry');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
        direction=Vector(light).normalized();dot.inputs[1].default_value=direction
        l.new(geo.outputs['Normal'],dot.inputs[0])
        ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='LINEAR'
        ramp.color_ramp.elements[0].position=.10;ramp.color_ramp.elements[0].color=linear_rgba(shadow)
        ramp.color_ramp.elements[1].position=.17;ramp.color_ramp.elements[1].color=linear_rgba(lit)
        l.new(dot.outputs['Value'],ramp.inputs[0]);color=ramp.outputs[0]
    style=n.new('ShaderNodeMixRGB');style.name='Source graphic impact mode'
    style.inputs[0].default_value=0;style.inputs[2].default_value=linear_rgba('f3e3be')
    l.new(color,style.inputs[1]);l.new(style.outputs[0],emit.inputs['Color'])
    diffuse=n.new('ShaderNodeBsdfDiffuse');diffuse.inputs['Color'].default_value=linear_rgba(lit);diffuse.inputs['Roughness'].default_value=.9
    path=n.new('ShaderNodeLightPath');camera=n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Camera Ray'],camera.inputs[0]);l.new(diffuse.outputs[0],camera.inputs[1]);l.new(emit.outputs[0],camera.inputs[2])
    if alpha<1:
        trans=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=alpha
        l.new(trans.outputs[0],mix.inputs[1]);l.new(camera.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
    else:l.new(camera.outputs[0],out.inputs['Surface'])
    return m


def _materials():
    specs={'skin':('dcd8d4','9693aa'),'hero_skin':('c7a782','75606a'),
           'suit':('e8e4df','9390aa'),'gold':('d4ad4f','8b6b3f'),
           'goldlight':('f4db99','b19558'),'hair':('c9b780','796844'),
           'hairline':('766548','554331'),'pants':('777476','45434c'),
           'band':('8e8b82','5b5a5b'),'anatomy':('77717f','555161'),
           'lip':('785557','534045'),'eyewhite':('e5dfcf','c0b9ba'),
           'iris':('637c95','344558')}
    m={k:_palette(k,*v,flat=k in ('hairline','anatomy','lip','eyewhite','iris')) for k,v in specs.items()}
    # The observed rear round head has a broad warm vertical wash, not the
    # body's hard world-normal diagonal split. It remains a genuine sphere.
    m['head_skin']=_palette('head_skin','dcd4c8','b3afc0',light=(0.,0.,1.))
    ramp=next(n for n in m['head_skin'].node_tree.nodes if n.bl_idname=='ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.19
    ramp.color_ramp.elements[1].position=.79
    tree=m['head_skin'].node_tree
    normal_link=ramp.inputs[0].links[0];normal_socket=normal_link.from_socket
    tree.links.remove(normal_link)
    remap=tree.nodes.new('ShaderNodeMapRange');remap.name='Head native vertical wash coordinates'
    remap.inputs['From Min'].default_value=-1;remap.inputs['From Max'].default_value=1
    tree.links.new(normal_socket,remap.inputs['Value']);tree.links.new(remap.outputs['Result'],ramp.inputs[0])
    m['ink']=_make_ink('OFFICE ACTOR native ink')
    m['halo']=_palette('halo fine line','ffdc74','ffdc74',flat=True,strength=1.5)
    m['halo_soft']=_palette('halo soft outer','ffcf65','ffcf65',flat=True,alpha=.12,strength=1.25)
    return m


def _curve(name,points,material,collection,*,radius=.003,parent=None,cyclic=False,taper=None):
    data=bpy.data.curves.new(name+' Curve','CURVE');data.dimensions='3D'
    data.resolution_u=2;data.bevel_depth=radius;data.bevel_resolution=2;data.use_fill_caps=True
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    for i,(p,v) in enumerate(zip(spline.points,points)):
        p.co=(*v,1)
        if taper is not None:p.radius=taper[i]
    spline.use_cyclic_u=cyclic;data.materials.append(material)
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
    if parent:obj.parent=parent;obj.matrix_parent_inverse=Matrix.Identity(4)
    obj['gravity_reference_pixels']=0;obj['gravity_native_feature']=True
    return obj


def _simple_mesh(name,verts,faces,material,collection,*,parent=None,smooth=False):
    mesh=bpy.data.meshes.new(name+' Mesh');mesh.from_pydata(verts,[],faces);mesh.update();mesh.materials.append(material)
    for p in mesh.polygons:p.use_smooth=smooth
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    if parent:obj.parent=parent;obj.matrix_parent_inverse=Matrix.Identity(4)
    obj['gravity_reference_pixels']=0;obj['gravity_geometry_role']='authored_native_adult_geometry'
    return obj


def _ellipse(name,center,radii,material,collection,*,parent=None,segments=24,rings=14):
    center=Vector(center);rx,ry,rz=radii;v=[tuple(center+Vector((0,0,rz)))];f=[]
    for i in range(1,rings):
        phi=math.pi*i/rings
        for j in range(segments):
            a=2*math.pi*j/segments;v.append(tuple(center+Vector((rx*math.sin(phi)*math.cos(a),ry*math.sin(phi)*math.sin(a),rz*math.cos(phi)))))
    bottom=len(v);v.append(tuple(center-Vector((0,0,rz))))
    for j in range(segments):f.append((0,1+j,1+(j+1)%segments))
    for i in range(rings-2):
        start=1+i*segments
        for j in range(segments):a=start+j;b=start+(j+1)%segments;f.append((a,a+segments,b+segments,b))
    start=1+(rings-2)*segments
    for j in range(segments):f.append((start+j,bottom,start+(j+1)%segments))
    return _simple_mesh(name,v,f,material,collection,parent=parent,smooth=True)


def _bone_parent(obj,rig,bone,position):
    desired=Matrix.Translation(Vector(position))
    obj.parent=rig;obj.parent_type='BONE';obj.parent_bone=bone
    bpy.context.view_layer.update();obj.matrix_world=desired;bpy.context.view_layer.update()


def _rig(collection,name,joints,hero):
    b=OrderedDict()
    def bone(n,a,c,parent=None):b[n]=(Vector(a),Vector(c),parent)
    bone('root',(0,0,0),(0,0,.18))
    bone('pelvis',joints['pelvis'],joints['pelvis']+Vector((0,0,.12)),'root')
    bone('spine',joints['pelvis'],joints['chest'],'pelvis')
    bone('chest',joints['chest'],joints['neck'],'spine')
    bone('neck',joints['neck'],joints['head'],'chest')
    bone('head',joints['head'],joints['head']+Vector((0,0,.16)),'neck')
    for suffix in ('L','R'):
        bone('clavicle.'+suffix,joints['chest'],joints['shoulder.'+suffix],'chest')
        bone('upper_arm.'+suffix,joints['shoulder.'+suffix],joints['elbow.'+suffix],'clavicle.'+suffix)
        bone('forearm.'+suffix,joints['elbow.'+suffix],joints['wrist.'+suffix],'upper_arm.'+suffix)
        wrist=joints['wrist.'+suffix]
        bone('hand.'+suffix,wrist,wrist+Vector((0,-.10,0)),'forearm.'+suffix)
        bone('thigh.'+suffix,joints['hip.'+suffix],joints['knee.'+suffix],'pelvis')
        bone('shin.'+suffix,joints['knee.'+suffix],joints['ankle.'+suffix],'thigh.'+suffix)
        bone('foot.'+suffix,joints['ankle.'+suffix],joints['toe.'+suffix],'shin.'+suffix)
    if hero:
        for i in range(3):
            p=Vector((0,.25+i*.035,1.90-i*.27));bone('cape.'+str(i),p,p+Vector((0,.03,-.27)),'chest' if i==0 else 'cape.'+str(i-1))
    data=bpy.data.armatures.new(name+' Skeleton');rig=bpy.data.objects.new(name+' Rig',data);collection.objects.link(rig)
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(a,c,parent) in b.items():
        eb=data.edit_bones.new(key);eb.head=a;eb.tail=c;eb.align_roll(Vector((0,-1,0)))
        if parent:eb.parent=data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    for pb in rig.pose.bones:pb.rotation_mode='QUATERNION'
    rig['gravity_actor_version']=VERSION;rig['gravity_body_design']='adult_hero' if hero else 'adult_protagonist'
    rig['gravity_not_cup_child_body']=True
    return rig,b


def _rest(hero):
    if hero:
        j={'pelvis':Vector((0,0,1.20)),'chest':Vector((0,.11,1.86)),
           'neck':Vector((0,.16,2.08)),'head':Vector((0,.16,2.24))}
        for s,sign in (('L',-1),('R',1)):
            j['shoulder.'+s]=Vector((sign*.32,.06,1.96))
            j['hip.'+s]=Vector((sign*.16,0,1.20));j['knee.'+s]=Vector((sign*.19,-.34,.84))
            j['ankle.'+s]=Vector((sign*.18,-.02,.40));j['toe.'+s]=Vector((sign*.18,-.18,.27))
        j['elbow.L']=Vector((-.59,-.47,1.75));j['wrist.L']=Vector((-.23,-.85,1.48))
        j['elbow.R']=Vector((.40,.16,1.52));j['wrist.R']=Vector((.20,-.03,1.29))
    else:
        j={'pelvis':Vector((0,0,.93)),'chest':Vector((0,0,1.35)),
           'neck':Vector((0,0,1.43)),'head':Vector((0,0,1.74))}
        for s,sign in (('L',-1),('R',1)):
            j['shoulder.'+s]=Vector((sign*.175,0,1.39));j['elbow.'+s]=Vector((sign*.232,.035,1.15))
            j['wrist.'+s]=Vector((sign*.155,-.105,1.005))
            j['hip.'+s]=Vector((sign*.09,0,.92));j['knee.'+s]=Vector((sign*.10,-.095,.51))
            j['ankle.'+s]=Vector((sign*.115,.01,.12));j['toe.'+s]=Vector((sign*.115,-.17,.05))
    return j


def _stroke_skin(actor,name,points,bone,mat,width=.003):
    centers=[Vector(p) for p in points]
    # A small skinned closed loft is a native surface stroke, so arm/cloth
    # accents deform with the same joint weights instead of floating in view.
    return _loft(actor['name']+' '+name,centers,[width]*len(points),[{bone:1}]*len(points),
                 mat,actor['rig'],actor['collection'],sides=6,kind='native_skinned_illustration_stroke')


def _ring(actor,name,center,rx,ry,material,bone,width=.007):
    points=[(center[0]+rx*math.cos(i*2*math.pi/48),center[1]+ry*math.sin(i*2*math.pi/48),center[2]) for i in range(49)]
    return _stroke_skin(actor,name,points,bone,material,width)


def _torso(actor):
    hero=actor['hero'];m=actor['materials'];rig=actor['rig'];col=actor['collection'];objects=actor['objects']
    if hero:
        rows=[(1.13,.215,.14,0),(1.24,.205,.135,.01),(1.36,.205,.13,.025),(1.52,.24,.15,.055),
              (1.69,.29,.175,.08),(1.85,.335,.19,.11),(1.95,.305,.17,.13),(2.015,.17,.115,.15),(2.10,.095,.09,.16)]
        mat=m['suit']
    else:
        rows=[(.90,.16,.105,0),(1.00,.155,.10,0),(1.10,.143,.085,0),(1.22,.16,.10,0),
              (1.34,.19,.112,0),(1.40,.18,.105,0),(1.435,.12,.08,0),(1.47,.057,.057,0)]
        mat=m['skin']
    centers=[(0,y,z) for z,x,d,y in rows];radii=[(x,d) for z,x,d,y in rows]
    weights=[{'spine':1} if z<rows[-3][0] else {'chest':1} for z,x,d,y in rows]
    obj=_loft(actor['name']+' continuous adult torso and neck',centers,radii,weights,mat,rig,col,sides=32,preferred=(1,0,0),kind='adult_anatomical_torso')
    objects.append(obj);actor['outer'].append((obj,.009 if hero else .010))
    if hero:
        # Neck skin is only visible through the split collar; the muscular
        # body remains a continuous fitted white suit with gold construction.
        obj=_loft(actor['name']+' skin neck',[(0,.16,2.035),(0,.16,2.18)],[(.09,.09),(.092,.09)],
                  [{'neck':1},{'neck':1}],m['hero_skin'],rig,col,sides=24)
        objects.append(obj)
        belt=_loft(actor['name']+' gold belt',[(0,.01,1.245),(0,.016,1.33)],[(.211,.145),(.212,.141)],
                   [{'spine':1}]*2,m['gold'],rig,col,sides=32)
        objects.append(belt);actor['outer'].append((belt,.004))
        for sign in (-1,1):
            points=[(sign*.125,-.152,1.34),(sign*.155,-.139,1.51),(sign*.205,-.088,1.72),(sign*.23,-.048,1.90)]
            objects.append(_stroke_skin(actor,'gold torso seam'+str(sign),points,'spine',m['gold'],.010))
            pec=[(sign*.02,-.108,1.66),(sign*.10,-.116,1.635),(sign*.22,-.078,1.66)]
            objects.append(_stroke_skin(actor,'pectoral line'+str(sign),pec,'spine',m['anatomy'],.0022))
        # High split collar, native dimensional panels.
        for sign in (-1,1):
            verts=[(sign*.035,-.045,1.99),(sign*.285,-.035,1.99),(sign*.14,.012,2.12),(sign*.034,-.006,2.12)]
            obj=_mesh(actor['name']+' split collar'+str(sign),verts,[(0,1,2,3)],[{'chest':1}]*4,m['suit'],rig,col,'dimensional_split_collar')
            solid=obj.modifiers.new('Real collar thickness','SOLIDIFY');solid.thickness=.012
            objects.append(obj);actor['outer'].append((obj,.004))
            objects.append(_stroke_skin(actor,'collar top gold'+str(sign),[verts[2],verts[3]],'chest',m['gold'],.005))
        # Sunburst chest badge is made from vertices, with explicit gold edge.
        verts=[]
        for i in range(16):
            a=2*math.pi*i/16;rad=.106 if i%2==0 else .043
            verts.append((rad*math.cos(a),-.119,1.68+rad*math.sin(a)))
        badge=_mesh(actor['name']+' gold sun emblem',verts,[tuple(range(16))],[{'spine':1}]*16,m['gold'],rig,col,'native_sun_emblem')
        objects.append(badge);actor['outer'].append((badge,.0025))
    else:
        for sign in (-1,1):
            objects.append(_stroke_skin(actor,'collarbone'+str(sign),[(sign*.025,-.091,1.35),(sign*.075,-.105,1.365),(sign*.14,-.074,1.36)],'chest',m['anatomy'],.0025))
            objects.append(_stroke_skin(actor,'bare pectoral accent'+str(sign),[(sign*.025,-.107,1.27),(sign*.075,-.109,1.25),(sign*.125,-.094,1.27)],'spine',m['anatomy'],.0022))
            objects.append(_stroke_skin(actor,'scapular accent'+str(sign),[(sign*.12,.089,1.36),(sign*.092,.106,1.28),(sign*.075,.102,1.24)],'spine',m['anatomy'],.0018))
        objects.append(_stroke_skin(actor,'navel',[(0,-.087,1.08),(.007,-.09,1.074),(.012,-.086,1.08)],'spine',m['anatomy'],.0022))


def _limbs(actor):
    hero=actor['hero'];j=actor['joints'];m=actor['materials'];rig=actor['rig'];col=actor['collection']
    for s in ('L','R'):
        a,b,c=(j[k+'.'+s] for k in ('shoulder','elbow','wrist'))
        centers=[];radii=[];weights=[]
        radius_profile=HERO_ARM_PROFILE if hero else (.065,.064,.057,.048,.041,.041,.046,.039,.030)
        for i,t in enumerate((0,.15,.4,.72,1)):
            centers.append(a.lerp(b,t));radii.append((radius_profile[i],radius_profile[i]*.88))
            weights.append({'upper_arm.'+s:1} if t<.8 else {'upper_arm.'+s:.5,'forearm.'+s:.5})
        for i,t in enumerate((.14,.40,.70,1)):
            centers.append(b.lerp(c,t));radii.append((radius_profile[i+5],radius_profile[i+5]*.87));weights.append({'forearm.'+s:1})
        obj=_loft(actor['name']+' anatomical arm '+s,centers,radii,weights,m['suit' if hero else 'skin'],rig,col,sides=24,kind='adult_upper_arm_elbow_forearm')
        actor['objects'].append(obj);actor['outer'].append((obj,.007 if hero else .008))
        if hero:
            axis=(c-b).normalized();start=c-axis*.055
            cuff=_loft(actor['name']+' gold wrist cuff '+s,[start,c+axis*.005],[(.039,.035)]*2,[{'forearm.'+s:1}]*2,m['gold'],rig,col,sides=24)
            actor['objects'].append(cuff);actor['outer'].append((cuff,.0025))
            side=Vector((-.04 if s=='L' else .04,-.07,.015))
            actor['objects'].append(_stroke_skin(actor,'arm gold piping '+s,[a+side,a.lerp(b,.48)+side,b+side*.8],'upper_arm.'+s,m['gold'],.005))
        elif s=='R':
            direction=(b-a).normalized();center=a.lerp(b,.36)
            band=_loft(actor['name']+' segmented right arm band',[center-direction*.035,center+direction*.035],[(.066,.059)]*2,
                       [{'upper_arm.R':1}]*2,m['band'],rig,col,sides=24)
            actor['objects'].append(band);actor['outer'].append((band,.0035))
            for i in range(9):
                angle=2*math.pi*i/9;side=Vector((math.cos(angle)*.067,math.sin(angle)*.060,0))
                actor['objects'].append(_stroke_skin(actor,'band ridge'+str(i),[center+side-direction*.024,center+side+direction*.024],'upper_arm.R',m['anatomy'],.0019))
            tiecenter=center+Vector((.065,0,0))
            actor['objects'].append(_stroke_skin(actor,'band tie short',[tiecenter,tiecenter+Vector((.04,.015,-.055))],'upper_arm.R',m['ink'],.008))
            actor['objects'].append(_stroke_skin(actor,'band tie long',[tiecenter,tiecenter+Vector((.015,.03,-.10))],'upper_arm.R',m['ink'],.007))
        # Source-specific trouser/suit legs have anatomy and tapered sections,
        # not a cylinder connecting arbitrary screen joints.
        hip,knee,ankle=(j[k+'.'+s] for k in ('hip','knee','ankle'))
        centers=[];radii=[];weights=[]
        upper=(.145,.16,.145,.12,.095) if hero else (.102,.108,.10,.082,.076)
        lower=(.097,.105,.099,.082) if hero else (.077,.083,.087,.085)
        for i,t in enumerate((0,.18,.42,.75,1)):
            centers.append(hip.lerp(knee,t));radii.append((upper[i],upper[i]*.86));weights.append({'thigh.'+s:1} if t<.8 else {'thigh.'+s:.5,'shin.'+s:.5})
        for i,t in enumerate((.18,.42,.70,1)):
            # Cropped main trousers terminate above the bare ankle.
            end=ankle+Vector((0,0,.045)) if not hero else ankle
            centers.append(knee.lerp(end,t));radii.append((lower[i],lower[i]*.86));weights.append({'shin.'+s:1})
        obj=_loft(actor['name']+' anatomical leg '+s,centers,radii,weights,m['suit' if hero else 'pants'],rig,col,sides=24,kind='adult_thigh_knee_calf')
        actor['objects'].append(obj);actor['outer'].append((obj,.0085))
        if hero:
            point=knee.lerp(ankle,.50);axis=(ankle-knee).normalized()
            band=_loft(actor['name']+' boot gold ring '+s,[point-axis*.021,point+axis*.021],[(.103,.090)]*2,[{'shin.'+s:1}]*2,m['gold'],rig,col,sides=24)
            actor['objects'].append(band)
            # Dropped toes in hovering pose, with distinct heel/instep/sole.
            path=[ankle+Vector((0,.07,-.02)),ankle+Vector((0,.025,-.02)),ankle+Vector((0,-.055,-.08)),j['toe.'+s],j['toe.'+s]+Vector((0,-.018,-.01))]
            radii=[(.070,.060),(.082,.105),(.095,.064),(.088,.047),(.038,.022)]
            foot=_loft(actor['name']+' sculpted hovering boot '+s,path,radii,[{'foot.'+s:1}]*5,m['suit'],rig,col,sides=24,preferred=(1,0,0),kind='heel_instep_boot_toe')
            actor['objects'].append(foot);actor['outer'].append((foot,.007))
        else:
            toe=j['toe.'+s]
            path=[ankle+Vector((0,.05,-.055)),ankle+Vector((0,0,-.025)),ankle+Vector((0,-.085,-.045)),toe]
            foot=_loft(actor['name']+' bare heel instep foot '+s,path,[(.052,.040),(.061,.064),(.082,.040),(.075,.028)],
                       [{'foot.'+s:1}]*4,m['skin'],rig,col,sides=22,kind='adult_bare_foot')
            actor['objects'].append(foot);actor['outer'].append((foot,.006))
            for digit in range(5):
                offset=(digit-2)*.027;point=toe+Vector((offset,-.015,0))
                digit_obj=_loft(actor['name']+f' toe{digit} '+s,[point+Vector((0,.012,0)),point+Vector((0,-.025+(digit*.003),0))],
                                [(.015,.020),(.011,.013)],[{'foot.'+s:1}]*2,m['skin'],rig,col,sides=10,kind='bare_toe_volume')
                actor['objects'].append(digit_obj)
            # Folds stay on each deforming leg, at their source knee/cuff.
            front=Vector((0,-.078,.005))
            actor['objects'].append(_stroke_skin(actor,'trouser knee fold '+s,[knee+front+Vector((-.055,0,.025)),knee+front,knee+front+Vector((.04,0,-.025))],'shin.'+s,m['anatomy'],.0028))
    if not hero:
        obj=_loft(actor['name']+' connected trouser pelvis',[(0,0,.865),(0,0,.935),(0,0,.995)],[(.172,.117),(.172,.117),(.161,.108)],
                  [{'pelvis':1}]*3,m['pants'],rig,col,sides=32,kind='adult_trouser_pelvis')
        actor['objects'].append(obj);actor['outer'].append((obj,.008))
        actor['objects'].append(_ring(actor,'trouser waistband',(0,0,.988),.166,.111,m['anatomy'],'pelvis',.008))


def _digit_bones(actor,label,points,parent):
    """Add actual editable phalanx controls in the source's closed grip bind."""
    rig=actor['rig'];data=rig.data
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    names=[]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        name=label+'.'+str(i+1);bone=data.edit_bones.new(name);bone.head=a;bone.tail=b
        bone.parent=data.edit_bones[parent if not names else names[-1]]
        bone.align_roll(Vector((0,-1,0)));names.append(name)
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    for name in names:rig.pose.bones[name].rotation_mode='QUATERNION'
    return names


def _digit_weights(names,count):
    result=[]
    for i in range(count):
        value=(len(names))*i/max(1,count-1)
        index=min(len(names)-1,int(value));weight=value-index
        if index and weight<.24:
            blend=.5*(1-weight/.24);result.append({names[index-1]:blend,names[index]:1-blend})
        else:result.append({names[index]:1})
    return result


def _hands(actor):
    m=actor['materials'];j=actor['joints'];col=actor['collection'];rig=actor['rig'];hero=actor['hero']
    for suffix in ('L','R'):
        wrist=j['wrist.'+suffix];bone='hand.'+suffix
        if hero and suffix=='L':
            # Palm and four articulated three-segment fingers encircle the
            # narrow vertical neck; the opposite thumb is a real volume.
            center=wrist+Vector((0,-.080,0))
            palm=_loft(actor['name']+' neck-grip palm',[wrist,center],[(.025,.046),(.025,.060)],
                       [{bone:1}]*2,m['hero_skin'],rig,col,sides=20,kind='anatomical_grip_palm')
            actor['objects'].append(palm);actor['outer'].append((palm,.005))
            for finger in range(4):
                # Open lower-jaw support: fixed MCP chart, four separated
                # digits, and the original three equal phalanx chord lengths.
                # This is one bind family, not geometry redrawn per frame.
                spread=(finger-1.5)*.032
                jaw_radius=.27;link=2*.062*math.sin(.32)
                step_angle=2*math.asin(link/(2*jaw_radius))
                root_x=.012+jaw_radius-math.sqrt(jaw_radius*jaw_radius-spread*spread)
                points=[]
                for step in range(7):
                    angle=step*.5*step_angle
                    points.append((center.x+root_x+jaw_radius*(1-math.cos(angle)),
                                   center.y-jaw_radius*math.sin(angle),center.z+spread))
                radii=[.014,.015,.015,.014,.013,.012,.009]
                digit_names=_digit_bones(actor,f'finger{finger+1}.L',[points[i] for i in (0,2,4,6)],bone)
                obj=_loft(actor['name']+f' grip finger{finger+1}',points,[(r,r*.85) for r in radii],
                          _digit_weights(digit_names,len(points)),m['hero_skin'],rig,col,sides=12,kind='articulated_anatomical_grip_finger')
                actor['objects'].append(obj);actor['outer'].append((obj,.0025))
            points=[wrist+Vector((-.04,-.035,.02)),center+Vector((-.06,-.02,.055)),center+Vector((-.025,-.08,.06))]
            digit_names=_digit_bones(actor,'thumb.L',points,bone)
            obj=_loft(actor['name']+' opposing grip thumb',points,[(.023,.020),(.021,.019),(.014,.014)],_digit_weights(digit_names,3),m['hero_skin'],rig,col,sides=14)
            actor['objects'].append(obj);actor['outer'].append((obj,.003))
            actor['grip_center_rest']=center
        else:
            palm_end=wrist+Vector((0,-.065,-.035))
            obj=_loft(actor['name']+' pocket or hip palm '+suffix,[wrist,palm_end],[(.034,.022),(.039,.023)],
                      [{bone:1}]*2,m['hero_skin' if hero else 'skin'],rig,col,sides=16)
            actor['objects'].append(obj);actor['outer'].append((obj,.004))
            for i in range(4):
                p=palm_end+Vector(((i-1.5)*.016,0,0));q=p+Vector((0,-.025,-.045))
                digit_names=_digit_bones(actor,f'finger{i+1}.'+suffix,[p,p.lerp(q,.5),q],bone)
                obj=_loft(actor['name']+f' relaxed digit{i+1} '+suffix,[p,p.lerp(q,.5),q],[(.009,.009),(.010,.009),(.007,.007)],
                          _digit_weights(digit_names,3),m['hero_skin' if hero else 'skin'],rig,col,sides=10)
                actor['objects'].append(obj)
            thumb_points=[wrist+Vector((.032,-.02,-.02)),palm_end+Vector((.028,0,.01))]
            digit_names=_digit_bones(actor,'thumb.'+suffix,thumb_points,bone)
            thumb=_loft(actor['name']+' relaxed thumb '+suffix,thumb_points,
                        [(.012,.011),(.010,.009)],_digit_weights(digit_names,2),m['hero_skin' if hero else 'skin'],rig,col,sides=10)
            actor['objects'].append(thumb)


def _head_surface(x,z,hero,offset=.002):
    if not hero:
        return (x,-math.sqrt(max(.0001,RADIUS*RADIUS-x*x-z*z))-offset,z)
    # A fixed head-local facial chart on the anatomical face, not a patch
    # re-aimed toward the current camera. It survives profile/back views.
    width=.153 if z>-.10 else .135
    depth=.139 if z>-.10 else .122
    return (x,.004-depth*math.sqrt(max(.08,1-(x/width)**2))-offset,z)


def _face_line(actor,name,xz,mat,width=.002,closed=False):
    points=[_head_surface(x,z,actor['hero'],.003) for x,z in xz]
    obj=_curve(actor['name']+' '+name,points,mat,actor['collection'],radius=width,parent=actor['head'],cyclic=closed)
    actor['objects'].append(obj);return obj


def _face_fill(actor,name,xz,mat):
    points=[_head_surface(x,z,actor['hero'],.0035) for x,z in xz]
    obj=_simple_mesh(actor['name']+' '+name,points,[tuple(range(len(points)))],mat,actor['collection'],parent=actor['head'])
    actor['objects'].append(obj);return obj


def _head(actor):
    col=actor['collection'];m=actor['materials'];hero=actor['hero']
    if not hero:
        head=_ellipse(actor['name']+' circular adult head',(0,0,0),(RADIUS,)*3,m['head_skin'],col,segments=64,rings=36)
    else:
        # Broad temples, cheek volume, tapered angular jaw and a firm chin.
        rows=[(-.183,.074,.071,.012),(-.167,.112,.097,.010),(-.12,.137,.119,.009),
              (-.06,.151,.136,.005),(.02,.155,.144,.003),(.09,.151,.143,.008),
              (.145,.132,.129,.014),(.18,.093,.098,.017),(.197,.035,.036,.020)]
        v=[];f=[];sides=48
        for z,rx,ry,cy in rows:
            for i in range(sides):
                a=2*math.pi*i/sides
                # Chin/cheeks are a designed head rather than a scaled sphere.
                v.append((rx*math.cos(a),cy+ry*math.sin(a),z))
        for row in range(len(rows)-1):
            for i in range(sides):a=row*sides+i;b=row*sides+(i+1)%sides;f.append((a,b,b+sides,a+sides))
        f.append(tuple(reversed(range(sides))));f.append(tuple((len(rows)-1)*sides+i for i in range(sides)))
        head=_simple_mesh(actor['name']+' anatomical human head',v,f,m['hero_skin'],col,smooth=True)
    _bone_parent(head,actor['rig'],'head',actor['joints']['head'])
    actor['head']=head;actor['objects'].append(head);actor['outer'].append((head,.006 if hero else .024))
    if not hero:
        # The preserved V1 curl language, reconstructed as one real native
        # curve on the crown. The adult uses its own observed facial design.
        control=[((.002,0,.300),(.000,0,.347),(.018,0,.389),(.055,0,.390)),
                 ((.055,0,.390),(.092,0,.394),(.113,0,.367),(.100,0,.344)),
                 ((.100,0,.344),(.088,0,.326),(.058,0,.330),(.057,0,.347))]
        points=[]
        for a,b,c,d in control:
            for i in range(15):
                t=i/14;points.append(tuple(Vector(a)*(1-t)**3+Vector(b)*3*(1-t)**2*t+Vector(c)*3*(1-t)*t*t+Vector(d)*t**3))
        # V1's calm left curl is one fixed 3D crown plane. Its handedness
        # and rest orientation survive the source head turns without a billboard.
        curl_frame=Matrix.Rotation(math.radians(45),3,'Z')
        points=[tuple(curl_frame@Vector((-p[0],p[1],.30+1.10*(p[2]-.30)))) for p in points]
        actor['objects'].append(_curve(actor['name']+' single crown curl',points,m['ink'],col,radius=.016,parent=head))
        for sign in (-1,1):
            cx=sign*.080
            # One heavy upper lid and small hanging pupil, calm throughout
            # this source passage. No nose, ears or realistic eyes are added.
            pupil=[(cx+.031*math.cos(i*2*math.pi/24),-.024+.036*math.sin(i*2*math.pi/24)) for i in range(24)]
            _face_fill(actor,'relaxed pupil'+str(sign),pupil,m['ink'])
            _face_line(actor,'heavy calm lid'+str(sign),[(cx-.033,.012),(cx,.011),(cx+.034,.012)],m['ink'],.008)
            _face_line(actor,'calm brow'+str(sign),[(cx-.040,.082),(cx-.002,.086),(cx+.040,.084)],m['ink'],.012)
        _face_line(actor,'small calm mouth',[(-.030,-.137),(.004,-.140),(.030,-.138)],m['ink'],.009)
        return
    # Human face details are native geometry attached to the same head surface.
    for sign in (-1,1):
        cx=sign*.065
        eye=[(cx-.032,.035),(cx-.018,.045),(cx+.009,.046),(cx+.030,.036),(cx+.013,.025),(cx-.012,.025)]
        _face_fill(actor,'human eye white'+str(sign),eye,m['eyewhite'])
        iris=[(cx+.011*math.cos(a),.035+.010*math.sin(a)) for a in [i*2*math.pi/20 for i in range(20)]]
        _face_fill(actor,'blue iris'+str(sign),iris,m['iris'])
        pupil=[(cx+.0043*math.cos(a),.035+.007*math.sin(a)) for a in [i*2*math.pi/16 for i in range(16)]]
        _face_fill(actor,'human pupil'+str(sign),pupil,m['ink'])
        _face_line(actor,'upper human eyelid'+str(sign),eye[:4],m['ink'],.0027)
        _face_line(actor,'lower human eyelid'+str(sign),[eye[3],eye[4],eye[5],eye[0]],m['lip'],.0017)
        _face_line(actor,'blond eyebrow'+str(sign),[(cx-.035,.068),(cx-.018,.078),(cx+.009,.080),(cx+.029,.071)],m['hairline'],.008)
        _face_line(actor,'cheek fold'+str(sign),[(sign*.035,-.022),(sign*.051,-.052),(sign*.060,-.078)],m['lip'],.0022)
        _face_line(actor,'cheekbone'+str(sign),[(sign*.085,-.025),(sign*.113,-.008),(sign*.123,.011)],m['anatomy'],.0015)
        ear=_ellipse(actor['name']+' anatomical ear'+str(sign),(sign*.153,.015,-.008),(.022,.022,.046),m['hero_skin'],col,parent=head,segments=18,rings=12)
        actor['objects'].append(ear);actor['outer'].append((ear,.0028))
        helix=[(sign*(.155+.004*math.cos(a)),.002+.014*math.sin(a),-.008+.031*math.cos(a)) for a in [i*2*math.pi/40 for i in range(40)]]
        actor['objects'].append(_curve(actor['name']+' ear helix'+str(sign),helix,m['lip'],col,radius=.0019,parent=head,cyclic=True))
    nose=_simple_mesh(actor['name']+' sculpted nose',
        [(-.017,-.138,.068),(.017,-.138,.068),(-.022,-.157,-.016),(.022,-.157,-.016),
         (-.010,-.198,-.003),(.010,-.198,-.003),(0,-.182,-.031)],
        [(0,1,5,4),(0,4,6,2),(1,3,6,5),(4,5,6),(2,6,3),(0,2,3,1)],m['hero_skin'],col,parent=head,smooth=True)
    actor['objects'].append(nose);actor['outer'].append((nose,.0018))
    _face_line(actor,'confident mouth',[(-.046,-.094),(-.025,-.101),(.002,-.103),(.032,-.095),(.047,-.085)],m['ink'],.0035)
    _face_line(actor,'lower lip',[(-.025,-.114),(.004,-.117),(.030,-.109)],m['lip'],.0021)
    _face_line(actor,'chin accent',[(0,-.145),(-.003,-.157)],m['lip'],.0022)
    _hair(actor)
    # A vertical luminous circle behind the head, with real world occlusion.
    circle=[(.265*math.cos(i*2*math.pi/120),.075,.016+.265*math.sin(i*2*math.pi/120)) for i in range(120)]
    actor['objects'].append(_curve(actor['name']+' vertical fine halo',circle,m['halo'],col,radius=.0035,parent=head,cyclic=True))
    actor['objects'].append(_curve(actor['name']+' soft halo aura',circle,m['halo_soft'],col,radius=.018,parent=head,cyclic=True))


def _hair(actor):
    m=actor['materials'];head=actor['head'];col=actor['collection'];v=[];f=[];sides=48
    # Blond swept crown with short sides and angular, separated fringe locks.
    for row in range(8):
        t=row/7
        for j in range(sides):
            a=2*math.pi*j/sides;front=max(0.,-math.sin(a))
            lower_z=.020+.085*front
            z=lower_z+( .237-lower_z)*t
            shrink=math.sqrt(max(.02,1-t*t))
            v.append((.163*math.cos(a)*shrink,.020+.153*math.sin(a)*shrink,z))
    for row in range(7):
        for i in range(sides):a=row*sides+i;b=row*sides+(i+1)%sides;f.append((a,b,b+sides,a+sides))
    f.append(tuple(7*sides+i for i in range(sides)))
    hair=_simple_mesh(actor['name']+' sculpted blond swept hair',v,f,m['hair'],col,parent=head,smooth=True)
    actor['objects'].append(hair);actor['outer'].append((hair,.0035))
    for i in range(7):
        x=-.12+i*.036
        verts=[(x-.019,-.130,.172),(x+.021,-.132,.188),(x+.006,-.151,.073+.020*(i%2))]
        obj=_simple_mesh(actor['name']+f' blond fringe lock{i}',verts,[(0,1,2)],m['goldlight'],col,parent=head)
        actor['objects'].append(obj)
        actor['objects'].append(_curve(actor['name']+f' fringe line{i}',[verts[0],verts[2]],m['hairline'],col,radius=.0015,parent=head))
    for x in (-.12,-.08,-.04,.01,.05,.09,.13):
        points=[(x,-.12,.14),(x*.82,-.10,.20),(x*.60,-.035,.228),(x*.52,.050,.208)]
        actor['objects'].append(_curve(actor['name']+' swept hair accent'+str(x),points,m['hairline'],col,radius=.0018,parent=head))


def _cape(actor):
    verts=[];faces=[];weights=[];rows=10;cols=9
    for i in range(rows):
        t=i/(rows-1);z=1.92-.79*t;width=.25-.07*t
        for j in range(cols):
            u=j/(cols-1)*2-1
            y=.25+.10*t+.035*math.cos(u*math.pi*2)*math.sin(t*math.pi)
            verts.append((u*width,y,z-.035*abs(u)))
            pos=t*2;bone=min(2,int(pos));nxt=min(2,bone+1);w=pos-bone
            weights.append({'cape.'+str(bone):1-w,'cape.'+str(nxt):w} if bone!=nxt else {'cape.2':1})
    for i in range(rows-1):
        for j in range(cols-1):a=i*cols+j;faces.append((a,a+1,a+cols+1,a+cols))
    cape=_mesh(actor['name']+' native short gold cape',verts,faces,weights,actor['materials']['gold'],actor['rig'],actor['collection'],'native_articulated_cape')
    solid=cape.modifiers.new('Real cape fabric thickness','SOLIDIFY');solid.thickness=.008
    actor['objects'].append(cape);actor['outer'].append((cape,.0045));actor['cape']=cape
    for sign in (-1,1):
        pts=[]
        for i in range(10):
            t=i/9;u=sign*.48;pts.append((u*(.25-.07*t),.252+.10*t+.035*math.cos(u*math.pi*2)*math.sin(t*math.pi),1.92-.79*t-.035*abs(u)))
        actor['objects'].append(_stroke_skin(actor,'cape fold'+str(sign),pts,'cape.1',actor['materials']['hairline'],.0025))


def _v1_goldface_cleanup(actor, original_head_objects, mode):
    """Port the proven V1 goldface contour chart onto the real head bone.

    Provenance: staging/art/actors.py::goldface(mode='side'), confirmed V1
    ancestor 5476a23a159a685a83b78c3fbafa16f09a6e36bb. Only authored vector
    controls are ported; native_canvas emits Blender triangles/materials.
    The chart is a curved, nonplanar side surface of the existing human head,
    and inherits its pose/depth/occlusion. There is no image, raster surface,
    custom renderer, camera parent, or independent actor compositing layer.
    """
    import native_canvas
    p=native_canvas.Canvas((-60,-60,60,60),scale=1,scene=bpy.context.scene,
                          name='OFFICE HERO V1 goldface native '+mode,
                          tolerance=.12,depth=0.,layer_step=.00002)
    K='302838'
    # Retained V1 side portrait: jaw/nose, painted cheek, swept crown, ear,
    # eye, brow, smile and lower-lip contours. Palette is matched to the
    # observed indoor warm/cool values rather than the old outdoor orange.
    if mode=='rear':
        # Confirmed V1 rear chart, on the back surface of the same head.
        p.path([-25,25,(-47,-14,-21,-55,6,-45),(40,-46,44,-22,30,11),(20,36),(-13,39),'Z'],'72604f',K,3)
        p.path([-25,25,(-47,-15,-19,-51,6,-44),(33,-42,39,-28,30,-10),(16,-28,-6,-13,-25,25)],'c3af83',None)
    elif mode=='side':
        p.path([-32,16,(-28,-20),(-12,-40,29,-38,32,-22),(33,-5),(42,10),(35,12),(32,26),(24,37),(13,38),(-15,25),(-25,38),(-39,30),'Z'],'c9ad91',K,2.5)
        p.path([-29,-7,(-15,3),(7,21),(27,32),(22,38),(-13,26),(-25,38),(-38,30)],'80666a',None)
        p.path([-36,14,(-40,-8,-32,-34,-9,-37),(9,-43,30,-39,31,-28),(33,-20,30,-17,29,-15),(20,-19,7,-17,-8,-18),(-15,-7),(-20,4),(-26,-6),(-32,16)],'c6b78e',K,2.3)
        p.path([-31,-5,(-31,-21,-22,-32,-8,-34),(-19,-24,-24,-10,-27,5),(-31,12)],'8c7c62',None)
        for i in range(3):p.line([-6+i*10,-34,(-1+i*9,-31,3+i*8,-28,5+i*8,-24)],'79654d',1.35)
        p.el(-14,-4,6,9,'b69a81','70554f',1.2,.38)
        p.line([-16,-1,(-18,-13,-8,-8,-13,-2)],'6b4f54',1.4)
        p.path([13,-6,(29,-3),(30,6),(22,4),'Z'],'e8decb','4b3940',1.3)
        p.el(26,0,2.7,4.8,'2b2533')
        p.line([11,-11,(30,-6)],'584338',3)
        p.line([21,1,(25,9),(37,11)],'806655',1.3)
        p.line([7,14,(21,21,25,18,34,18)],'4b303c',2.3)
        p.line([23,26,(30,26)],'6f5155',1.6)
    else:raise ValueError('Unsupported V1 office head view '+mode)
    p.finalize()
    # Retain the exact source impact insert palette through the same keyed
    # native material control used by the adult support. Ink stays dark.
    for i,mat in enumerate(p._materials.values()):
        actor['materials']['v1_portrait_'+mode+'_'+str(i)]=mat
        if sum(mat.diffuse_color[:3])/3<.065:continue
        tree=mat.node_tree
        emit=next(n for n in tree.nodes if n.bl_idname=='ShaderNodeEmission')
        impact=tree.nodes.new('ShaderNodeMixRGB');impact.name='Source graphic impact mode'
        impact.inputs[0].default_value=0;impact.inputs[1].default_value=emit.inputs['Color'].default_value
        impact.inputs[2].default_value=linear_rgba('f3e3be')
        tree.links.new(impact.outputs[0],emit.inputs['Color'])
    # Suppress only the superseded primitive portrait's camera appearance.
    # Keep the native support volume and its shadows; all room occlusion and
    # body geometry remain active. The replaced halo stays genuinely 3D.
    for obj in original_head_objects:
        if 'halo' not in obj.name:
            obj.visible_camera=False
            obj['gravity_role']='native_head_support_replaced_by_v1_curved_art'
    scale=.00430
    objects=list(p.collection.all_objects)
    step=7.5
    def support_vertex(u,v):
        sx=u*scale;sz=v*scale
        relief=.018*max(0.,1.-(sx/.21)**2-(sz/.25)**2)
        return Vector((sx,.147+relief,sz+.012)) if mode=='rear' else Vector((-.147-relief,-sx,sz+.012))
    def weights(point,tri):
        a,b,c=tri;x,y=point
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        wa=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
        wb=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
        return wa,wb,1-wa-wb
    for obj in objects:
        order=int(obj.get('canvas_order',0));vertices=[];faces=[]
        old=obj.data
        for polygon in old.polygons:
            tri=[(old.vertices[i].co.x,old.vertices[i].co.y) for i in polygon.vertices]
            x0,y0,x1,y1=native_canvas._bounds(tri)
            for ix in range(math.floor(x0/step),math.floor(x1/step)+1):
                for iy in range(math.floor(y0/step),math.floor(y1/step)+1):
                    a=(ix*step,iy*step);b=((ix+1)*step,iy*step)
                    c=((ix+1)*step,(iy+1)*step);d=(ix*step,(iy+1)*step)
                    for support in ((a,b,c),(a,c,d)):
                        clipped=native_canvas._clip_convex(tri,support)
                        if len(clipped)<3:continue
                        base=len(vertices);world=[support_vertex(*v) for v in support]
                        for point in clipped:
                            w=weights(point,support)
                            v=sum((q*t for q,t in zip(world,w)),Vector())
                            if mode=='rear':v.y+=order*.000008
                            else:v.x-=order*.000008
                            vertices.append(tuple(v))
                        for i in range(1,len(clipped)-1):faces.append((base,base+i,base+i+1))
        mesh=bpy.data.meshes.new(old.name+' shared curved support')
        mesh.from_pydata(vertices,[],faces);mesh.update()
        for mat in old.materials:mesh.materials.append(mat)
        obj.data=mesh
        if old.users==0:bpy.data.meshes.remove(old)
        obj.parent=actor['head'];obj.matrix_parent_inverse=Matrix.Identity(4)
        obj.location=(0,0,0);obj.rotation_euler=(0,0,0);obj.scale=(1,1,1)
        obj.name='OFFICE HERO V1 goldface '+mode+' '+obj.name
        obj['gravity_reference_pixels']=0
        obj['gravity_native_geometry']=True
        obj['gravity_art_provenance']='V1 5476a23 staging/art/actors.py goldface '+mode
        obj['gravity_head_view']=mode
        obj['gravity_art_support']='curved anatomical head surface, head bone'
        obj['gravity_art_nonplanar_depth_m']=.018
        obj['gravity_art_shared_support_grid_units']=step
        actor['objects'].append(obj)
    actor['native_v1_portrait_objects']=actor.get('native_v1_portrait_objects',0)+len(objects)


def _shape_hero_bind(actor):
    """One source-specific rest design, shared by every pose and view.

    Move the upper body slightly forward over the hips. The same continuous
    field modifies all skinned cloth, skin, trim and rest bones before any
    animation is authored. Head detail remains on its own unscaled volume.
    This is not an image-space warp, camera modifier or per-frame anatomy.
    """
    design=json.loads(DATA.read_text())['r14_pose_design']
    pelvis_raise=design['pelvis_raise_m'];forward=design['upper_body_forward_offset_m']
    def point(p):
        p=Vector(p);z=p.z
        p.z+=pelvis_raise*max(0.,min(1.,(z-.4)/.8,(2.08-z)/.88))
        p.y+=forward*max(0.,min(1.,(z-1.2)/.88))
        return p
    rig=actor['rig']
    for obj in actor['objects']:
        if obj.type=='MESH' and any(m.type=='ARMATURE' and m.object==rig for m in obj.modifiers):
            for v in obj.data.vertices:v.co=point(v.co)
            obj.data.update()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bone in rig.data.edit_bones:
        bone.head=point(bone.head);bone.tail=point(bone.tail)
        bone.align_roll(Vector((0,-1,0)))
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    actor['joints']={k:point(v) for k,v in actor['joints'].items()}
    actor['grip_center_rest']=point(actor['grip_center_rest'])
    _bone_parent(actor['head'],rig,'head',actor['joints']['head'])
    rig['gravity_rest_design']='R14 one continuous anatomical bind field; unchanged across all frames'
    rig['gravity_rest_pelvis_raise_m']=pelvis_raise
    rig['gravity_rest_upper_body_forward_offset_m']=forward


def _actor(scene,collection,materials,hero):
    name='OFFICE HERO' if hero else 'OFFICE PROTAGONIST'
    joints=_rest(hero);rig,bones=_rig(collection,name,joints,hero)
    actor={'name':name,'hero':hero,'joints':joints,'rig':rig,'bones':bones,'collection':collection,
           'materials':materials,'objects':[],'outer':[],'head':None,'arm_radius_profile':HERO_ARM_PROFILE if hero else None}
    _torso(actor);_limbs(actor);_hands(actor)
    head_start=len(actor['objects']);_head(actor)
    if hero:
        original_head=list(actor['objects'][head_start:])
        _v1_goldface_cleanup(actor,original_head,'side')
        _v1_goldface_cleanup(actor,original_head,'rear')
        _cape(actor)
        _shape_hero_bind(actor)
    for obj,width in actor['outer']:
        actor['objects'].append(add_outline(obj,width*(1.55 if hero else 1.12)))
    actor['rest_matrices']={b.name:b.matrix_local.copy() for b in rig.data.bones}
    actor['bone_lengths']={b.name:b.length for b in rig.data.bones}
    actor['yaw']=math.pi/2 if hero else -math.pi/2
    rig.rotation_euler.z=actor['yaw']
    return actor


def _track(rows,frame):
    if frame<=rows[0][0]:return tuple(rows[0][1:])
    for a,b in zip(rows,rows[1:]):
        if a[0]<=frame<=b[0]:
            t=(frame-a[0])/(b[0]-a[0]);return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return tuple(rows[-1][1:])


def _camera_point(camera,x,y,depth):
    rotation=camera.rotation_euler.to_matrix();right=rotation@Vector((1,0,0));up=rotation@Vector((0,1,0));forward=rotation@Vector((0,0,-1))
    focal=1920*camera.data.lens/camera.data.sensor_width
    return camera.location+right*((x-960)/focal*depth)+up*((540-y)/focal*depth)+forward*depth


def _set_bone(actor,name,a,b):
    rest=actor['rest_matrices'][name];rest_axis=rest.to_3x3()@Vector((0,1,0));axis=Vector(b)-Vector(a)
    if axis.length<1e-7:raise ValueError('Degenerate office bone '+name)
    q=rest_axis.rotation_difference(axis.normalized())
    orientation=q.to_matrix()@rest.to_3x3()
    actor['pose_targets'][name]=Matrix.Translation(Vector(a))@orientation.to_4x4()


def _reachable_shoulder(chest,shoulder,target,arm_reach):
    """Minimal native clavicle protraction when the forearm cannot reach.

    Keep the collarbone, upper-arm and forearm lengths fixed. The closest
    rotation toward the wrist ray replaces an overextended two-bone solve;
    the ordinary rest shoulder is returned exactly when already reachable.
    The limit is anatomical, shared by every frame, not a per-frame patch.
    """
    chest,shoulder,target=Vector(chest),Vector(shoulder),Vector(target)
    if (target-shoulder).length<=arm_reach:return shoulder,0.
    clavicle=shoulder-chest;length=clavicle.length;delta=target-chest
    distance=delta.length
    if length<1e-6 or distance<1e-6:return shoulder,0.
    ray=delta.normalized();rest=clavicle.normalized()
    current=math.acos(max(-1.,min(1.,rest.dot(ray))))
    required=(distance*distance+length*length-arm_reach*arm_reach)/(2*distance*length)
    target_angle=math.acos(max(-1.,min(1.,required)))
    angle=min(math.radians(12),max(0.,current-target_angle))
    if angle<=0:return shoulder,0.
    side=rest-ray*rest.dot(ray)
    if side.length<1e-6:return shoulder,0.
    side.normalize();new_angle=current-angle
    direction=ray*math.cos(new_angle)+side*math.sin(new_angle)
    return chest+direction*length,angle


def _pose(actor,grip_world,frame,*,keyframe=False):
    rig=actor['rig'];j={k:v.copy() for k,v in actor['joints'].items()};residuals={}
    # Restore all rest-basis transforms first, in parent order; the arms/legs
    # are then solved with their actual fixed anatomical bone lengths.
    actor['pose_targets']={name:mat.copy() for name,mat in actor['rest_matrices'].items()}
    if actor['hero']:
        to_local=rig.matrix_world.inverted()
        local_grip=to_local@grip_world
        delta=actor['jaw_contact']['delta_rotation']
        wrist_goal=local_grip-delta@(actor['grip_center_rest']-j['wrist.L'])
        shoulder,protraction=_reachable_shoulder(j['chest'],j['shoulder.L'],wrist_goal,
            actor['bone_lengths']['upper_arm.L']+actor['bone_lengths']['forearm.L']-2e-5)
        _set_bone(actor,'clavicle.L',j['chest'],shoulder)
        residuals['clavicle_protraction_rad']=protraction
        residuals['clavicle_fixed_length_error_m']=abs((shoulder-j['chest']).length-actor['bone_lengths']['clavicle.L'])
        elbow,solved,error=jaw_contact.arm(actor,shoulder,wrist_goal,shoulder+Vector((-.25,-.55,-.25)))
        residuals.update(actor['arm_clearance_diagnostic'])
        _set_bone(actor,'upper_arm.L',shoulder,elbow);_set_bone(actor,'forearm.L',elbow,solved)
        hand_rest=actor['rest_matrices']['hand.L']
        hand_pose=Matrix.Translation(solved)@(delta@hand_rest.to_3x3()).to_4x4()
        actor['pose_targets']['hand.L']=hand_pose
        residuals['neck_grip_wrist_goal_error_m']=error
        # Entry/insert carries the hero closer behind the main character. A
        # deeper knee fold is observed; the upper/lower legs never stretch.
        controls=actor['pose_controls']
        for suffix in ('L','R'):
            sign=-1 if suffix=='L' else 1
            hip=j['hip.'+suffix];goal=j['ankle.'+suffix].copy()
            goal.y=controls['ankle_y'];goal.z=controls['ankle_z']+sign*controls['leg_height_stagger_m']
            if frame<=315:goal.z+=.12
            pole=controls['knee_pole_angle_rad']+sign*controls['knee_pole_stagger_rad']
            knee,ankle,error=_solve_two(hip,goal,actor['bone_lengths']['thigh.'+suffix],actor['bone_lengths']['shin.'+suffix],hip+Vector((math.sin(pole),-math.cos(pole),0)))
            _set_bone(actor,'thigh.'+suffix,hip,knee);_set_bone(actor,'shin.'+suffix,knee,ankle)
            _set_bone(actor,'foot.'+suffix,ankle,ankle+(j['toe.'+suffix]-j['ankle.'+suffix]))
            residuals['hero_leg_'+suffix+'_goal_error_m']=error
        if 326<=frame<=335:
            # Turn the actual head to expose its rear surface. The V1 rear
            # chart is fixed to that surface; the halo turns with the head.
            rest=actor['rest_matrices']['head']
            actor['pose_targets']['head']=(Matrix.Translation(rest.translation)
                @Matrix.Rotation(math.pi/2,4,'Z')@rest.to_3x3().to_4x4())
        # Source-sized deterministic cape flutter is a native articulated
        # deformation, not a cloth-cache success claim or independent redraw.
        for i in range(3):
            name='cape.'+str(i);rest=rig.data.bones[name];parent=rest.parent.name
            angle=.045*math.sin(frame*.53+i*.9)*(i+1)
            actor['pose_targets'][name]=(actor['pose_targets'][parent]
                @rig.data.bones[parent].matrix_local.inverted()@rest.matrix_local
                @Matrix.Rotation(angle,4,'X'))
    else:
        residuals['hands_in_pockets']='SOURCE_AUTHORED_FIXED_POSE'
        if 326<=frame<=335:
            # The corridor source shows a left facial profile while the
            # window-entry shots show the blank rear of the round head.
            # Turn the actual head bone, retaining the same facial chart.
            rest=actor['rest_matrices']['head']
            actor['pose_targets']['head']=(Matrix.Translation(rest.translation)
                @Matrix.Rotation(math.radians(53),4,'Z')@rest.to_3x3().to_4x4())
    if actor['hero']:
        residuals.update(jaw_contact.thumb(actor,_set_bone))
    for name in actor['pose_targets']:
        if name.startswith(('finger','thumb')) and not (actor['hero'] and name.startswith('thumb.L.')):
            rest=rig.data.bones[name];parent=rest.parent
            actor['pose_targets'][name]=(actor['pose_targets'][parent.name]
                @parent.matrix_local.inverted()@rest.matrix_local)
    # Reuse V1's evaluated-parent-safe pose conversion. Direct PoseBone.matrix
    # assignment depends on the previously evaluated frame in long chains.
    # Every desired parent matrix here belongs to THIS source frame.
    for name,target in actor['pose_targets'].items():
        rest=rig.data.bones[name];parent=rest.parent
        conversion=({'parent_matrix':actor['pose_targets'][parent.name],
                     'parent_matrix_local':parent.matrix_local} if parent else {})
        rig.pose.bones[name].matrix_basis=rest.convert_local_to_pose(
            target,rest.matrix_local,invert=True,**conversion)
    if keyframe:
        # Store the new basis before evaluating any existing Action. This
        # also makes a saved .blend reproduce the pose via frame_set alone.
        for pb in rig.pose.bones:
            for path in ('location','rotation_quaternion','scale'):
                pb.keyframe_insert(data_path=path,frame=frame)
    bpy.context.view_layer.update()
    residuals['evaluated_bone_head_max_m']=max(
        (rig.pose.bones[name].head-target.translation).length
        for name,target in actor['pose_targets'].items())
    return residuals


def _graphic_star(pair):
    # The star is a native vector shape layered above the real 3D actor pair
    # only for the explicit three-frame 2D illustration insert.
    collection=pair['collection'];camera=pair['office']['camera'];mat=pair['materials']['ink']
    points=[]
    radii=(1,.22,.52,.22,1.05,.22,.60,.22,.95,.22,.55,.22)
    for i,r in enumerate(radii):
        a=2*math.pi*i/len(radii)+.16;points.append((math.cos(a)*r,math.sin(a)*r,0))
    star=_simple_mesh('OFFICE native impact star',points,[tuple(range(len(points)))],mat,collection,parent=camera)
    star['gravity_graphic_insert_only']=True
    return star


def build(scene,office_state):
    if any(o.name.startswith('OFFICE HERO Rig') for o in scene.objects):raise RuntimeError('Office actors already built')
    data=json.loads(DATA.read_text())
    if data['source_sha256']!=office_state['contract']['source_sha256']:raise ValueError('Actor/environment reference mismatch')
    collection=bpy.data.collections.new('OFFICE source-specific adult pair');scene.collection.children.link(collection)
    materials=_materials()
    pair={'scene':scene,'office':office_state,'collection':collection,'materials':materials,
          'contract':data,'version':VERSION,'source_sha256':source_id()}
    pair['protagonist']=_actor(scene,collection,materials,False)
    pair['hero']=_actor(scene,collection,materials,True)
    pair['star']=_graphic_star(pair)
    pair['head_track']=[[r['frame'],r['x'],r['y'],r['radius']] for r in data['protagonist_head_track']]
    set_frame(pair,scene.frame_current)
    return pair


def set_frame(pair,frame,*,keyframe=False):
    frame=int(frame)
    if not 309<=frame<=354:raise ValueError('Adult pair is scoped to exact source309–354')
    scene=pair['scene'];camera=pair['office']['camera'];scene.frame_set(frame)
    x,y,r=_track(pair['head_track'],frame);hx,hy=_track(pair['contract']['hero_head_track'],frame)
    focal=1920*camera.data.lens/camera.data.sensor_width
    insert=313<=frame<=315
    nominal_depth=focal*RADIUS/r
    stage=pair['contract'].get('stage_depth_track',{})
    depth=.42 if insert else float(stage.get(str(frame),nominal_depth))
    # The reference is an illustrated stage. Its screen size cannot uniquely
    # determine metric depth: fixed-radius depth put the R11 heads through
    # ceilings and bodies behind source-foreground furniture. Solve scale
    # WITH visibility-constrained world depth while retaining the same adult
    # anatomy, actual geometry, rig and grip, and real scene occlusion.
    scale=depth*r/(focal*RADIUS)
    protagonist=pair['protagonist'];hero=pair['hero']
    family='corridor' if 326<=frame<=335 else ('lower' if frame>=346 else 'first')
    hero_controls=pair['contract']['r14_pose_design']['pose_families'][family]
    hero['pose_controls']=hero_controls
    hero['grip_pose_family']=family
    head_world=_camera_point(camera,x,y,depth)
    hero_world=_camera_point(camera,hx,hy,depth)
    for actor,target in ((protagonist,head_world),(hero,hero_world)):
        if actor['hero']:
            yaw=math.pi/2+camera.rotation_euler.z+hero_controls['relative_yaw_rad']
            rotation=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(hero_controls['forward_lean_rad'],3,'X')
            actor_scale=scale*hero_controls['illustration_scale']
            # Resolve the unsupported equal-camera-depth assumption for
            # the two actors with one shared window-pan shot relation (source cut F316). The
            # whole hero's projection stays unchanged before arm/contact IK.
            relative_depth=1.015 if 316<=frame<=325 else 1.
            origin=camera.matrix_world.translation
            target=origin+(target-origin)*relative_depth
            actor_scale*=relative_depth
        else:
            rotation=Matrix.Rotation(actor['yaw'],3,'Z');actor_scale=scale
        actor['rig'].scale=(actor_scale,)*3
        actor['rig'].rotation_euler=rotation.to_euler()
        actor['rig'].location=target-rotation@(actor['joints']['head']*actor_scale)
        if keyframe:
            for path in ('location','rotation_euler','scale'):
                actor['rig'].keyframe_insert(data_path=path,frame=frame)
    bpy.context.view_layer.update()
    grip=jaw_contact.prepare(hero,protagonist)
    pose_receipts={'protagonist':_pose(protagonist,grip,frame,keyframe=keyframe),
                   'hero':_pose(hero,grip,frame,keyframe=keyframe)}
    hidden=frame in pair['contract']['hide_pair_frames']
    for actor in (protagonist,hero):
        for obj in actor['objects']:
            view=obj.get('gravity_head_view')
            obj.hide_render=hidden or bool(view and view!=('rear' if 326<=frame<=335 else 'side'))
        if keyframe:
            for obj in actor['objects']:obj.keyframe_insert(data_path='hide_render',frame=frame)
    for mat in pair['materials'].values():
        if not mat.use_nodes:continue
        node=mat.node_tree.nodes.get('Source graphic impact mode')
        if node:
            node.inputs[0].default_value=1. if insert else 0.
            if keyframe:node.inputs[0].keyframe_insert(data_path='default_value',frame=frame)
    star=pair['star'];star.hide_render=not insert
    center={313:(826,263),314:(881,410),315:(936,548)}.get(frame,(826,263))
    star.location=((center[0]-960)/focal*.38,(540-center[1])/focal*.38,-.38)
    star.scale=(62/focal*.38,76/focal*.38,1)
    star.rotation_euler.z=.04 if frame==315 else .10
    if keyframe:
        for path in ('location','rotation_euler','scale','hide_render'):star.keyframe_insert(data_path=path,frame=frame)
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    def px(point):
        v=world_to_camera_view(scene,camera,point);return [v.x*1920,(1-v.y)*1080,v.z]
    ph=protagonist['head'].matrix_world.translation;hh=hero['head'].matrix_world.translation
    actual_grip=hero['rig'].matrix_world@hero['rig'].pose.bones['hand.L'].matrix@Vector((0,.080,0))
    # hand local +Y follows the rest hand -Y axis. Directly evaluate the rest
    # grip-center point through the complete pose/rest transform to avoid a
    # misleading hand-bone-axis approximation in the receipt.
    hand_rest=hero['rig'].data.bones['hand.L'].matrix_local
    actual_grip=hero['rig'].matrix_world@hero['rig'].pose.bones['hand.L'].matrix@hand_rest.inverted()@hero['grip_center_rest']
    receipt={'version':VERSION,'frame':frame,'reference_pixels':0,'source_sha256':pair['source_sha256'],
             'protagonist_head_source_px':[x,y,r],'protagonist_head_native_center_px':px(ph),
             'hero_head_source_px':[hx,hy],'hero_head_native_center_px':px(hh),
             'protagonist_world_head':list(ph),'hero_world_head':list(hh),
             'native_grip_neck_gap_m':(actual_grip-grip).length,'pose_residuals':pose_receipts,
             'neck_grip_local_surface_target':hero['jaw_contact']['body_target'],
             'native_stage_depth_m':depth,'native_uniform_illustration_scale':scale,
             'hero_pose_family':family,'hero_pose_controls':dict(hero_controls),
             'hero_head_view':'rear' if 326<=frame<=335 else 'side',
             'nominal_fixed_radius_depth_m':nominal_depth,
             'graphic_insert':insert,'source_occlusion_hidden':hidden,'actors_renderable':True,
             'actor_design':'INDEPENDENT_ADULT_PAIR_NOT_CUP_CHILD','visual_status':'UNRENDERED_NOT_APPROVED',
             'motion_status':'NOT_VISUALLY_APPROVED'}
    pair['frame_state']=receipt
    return receipt


def audit_scene_visibility(scene,frame=None):
    """Read evaluated native geometry, including head extents, after frame_set.

    No setter, render, visibility override, source image or composited actor
    layer is used. Expected native graphic/star/shard foreground is reported
    separately. Architecture/chairs/columns are never ignored.
    """
    from bpy_extras.object_utils import world_to_camera_view
    if frame is not None:scene.frame_set(int(frame))
    bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
    camera=scene.camera;origin=camera.matrix_world.translation
    forward=camera.matrix_world.to_quaternion()@Vector((0,0,-1));rows=[]
    def owner(obj):
        while obj:
            if obj.type=='ARMATURE':return obj.name
            obj=obj.parent
        return None
    for rig in [o for o in scene.objects if o.type=='ARMATURE' and o.get('gravity_actor_version')]:
        children=list(rig.children_recursive)
        heads=[o for o in children if 'circular adult head' in o.name or 'anatomical human head' in o.name]
        if not heads:continue
        head=heads[0];targets=[('head_center',head.matrix_world.translation.copy())]
        evaluated=head.evaluated_get(deps);mesh=evaluated.to_mesh()
        points=[evaluated.matrix_world@v.co for v in mesh.vertices];evaluated.to_mesh_clear()
        projected=[world_to_camera_view(scene,camera,p) for p in points]
        for label,axis,sign in (('left',0,1),('right',0,-1),('top',1,-1),('bottom',1,1)):
            i=min(range(len(points)),key=lambda k:sign*projected[k][axis])
            targets.append(('head_extent_'+label,points[i].lerp(head.matrix_world.translation,.03)))
        for name,kind in (('chest','head'),('pelvis','head'),('upper_arm.L','head'),
                          ('forearm.L','head'),('hand.L','tail'),('shin.L','tail'),('shin.R','tail'),
                          ('foot.L','tail'),('foot.R','tail')):
            bone=rig.pose.bones.get(name)
            if bone:targets.append((name+'_'+kind,rig.matrix_world@getattr(bone,kind)))
        for halo in [o for o in children if 'vertical fine halo' in o.name]:
            evaluated=halo.evaluated_get(deps);mesh=evaluated.to_mesh()
            points=[evaluated.matrix_world@v.co for v in mesh.vertices];evaluated.to_mesh_clear()
            projected=[world_to_camera_view(scene,camera,p) for p in points]
            for label,axis,sign in (('left',0,1),('right',0,-1),('top',1,-1),('bottom',1,1)):
                i=min(range(len(points)),key=lambda k:sign*projected[k][axis]);targets.append(('halo_'+label,points[i]))
        for label,target in targets:
            ray=target-origin;distance=ray.length;direction=ray.normalized();offset=0.;first=None
            for iteration in range(40):
                hit,location,normal,index,obj,matrix=scene.ray_cast(deps,origin+direction*offset,direction,distance=max(0.,distance-offset+.002))
                if not hit:break
                hitdistance=(location-origin).length
                if obj.hide_render or not obj.visible_camera or 'ceiling glow' in obj.name:
                    offset=hitdistance+.0001
                    if offset>=distance:break
                    continue
                first=(location,obj,hitdistance);break
            screen=world_to_camera_view(scene,camera,target);onscreen=0<=screen.x<1 and 0<=screen.y<1 and screen.z>0
            row={'frame':scene.frame_current,'actor':rig.get('gravity_body_design'),
                 'target':label,'actor_hidden':bool(head.hide_render),'onscreen':onscreen,
                 'screen_xy':[screen.x*1920,(1-screen.y)*1080],
                 'target_camera_depth_m':ray.dot(forward),'environment_obstruction_before_target':False}
            if first:
                location,obj,hitdistance=first;actor_owner=owner(obj)
                expected_fx=(obj.name.startswith('OFFICE native impact star')
                             or bool(obj.get('gravity_expected_foreground_fx')))
                row.update(first_hit_object=obj.name,first_hit_actor_rig=actor_owner,
                           first_hit_camera_depth_m=(location-origin).dot(forward),
                           first_hit_distance_before_target_m=distance-hitdistance,
                           expected_foreground_fx=expected_fx,
                           environment_obstruction_before_target=bool(hitdistance<distance-.001 and not actor_owner and not expected_fx))
            rows.append(row)
    visible=[r for r in rows if not r['actor_hidden'] and r['onscreen']]
    blocked=[r for r in visible if r['environment_obstruction_before_target']]
    return {'frame':scene.frame_current,'visible_sample_count':len(visible),
            'unexpected_environment_blocked_count':len(blocked),'samples':rows,
            'status':'NATIVE_RAY_VISIBILITY_ONLY_NOT_VISUAL_APPROVAL','render_invoked':False}


def validate(pair):
    objects=list({o for o in pair['collection'].objects}|{o for role in ('hero','protagonist') for o in pair[role]['objects']})
    source=[(im.name,im.source) for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    if source:raise RuntimeError('External/reference image inputs are prohibited: '+str(source))
    image_nodes=[(m.name,n.name) for m in pair['materials'].values() if m.use_nodes for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
    if image_nodes:raise RuntimeError('Actor image-texture dependency prohibited')
    meshes=[o for o in objects if o.type=='MESH']
    unweighted=[]
    for obj in meshes:
        if any(m.type=='ARMATURE' for m in obj.modifiers):
            if any(not v.groups for v in obj.data.vertices):unweighted.append(obj.name)
    if unweighted:raise RuntimeError('Unweighted skinned adult vertices: '+str(unweighted))
    return {'version':VERSION,'source_sha256':source_id(),'render_invoked':False,
            'actor_rigs':2,'actor_bones':{k:len(pair[k]['rig'].data.bones) for k in ('protagonist','hero')},
            'mesh_objects':len(meshes),'curve_objects':sum(o.type=='CURVE' for o in objects),
            'native_v1_goldface_objects':pair['hero'].get('native_v1_portrait_objects',0),
            'portrait_binding':'V1 vector art on shared nonplanar head-bone support; real depth and environment occlusion retained',
            'external_images':source,'image_texture_nodes':image_nodes,'unweighted_skinned_meshes':unweighted,
            'actor_pair_renderable':True,'body_design':'independent_source_specific_adults',
            'structural_status':'NATIVE_GEOMETRY_ONLY_NOT_A_VISUAL_PASS',
            'known_open':['Actual GitHub comparison of source likeness and projected silhouette remains required.',
                          'Environment metric camera calibration is inferred; actor/window depth and exact collision must be reviewed.',
                          'Source-hidden intervals are explicit authored visibility events; no final temporal approval is claimed.',
                          'Cape is native articulated cloth geometry, not a claim of physically simulated cloth.',
                          'Hero face and anatomical grip need native same-frame review, including alternate view and occlusion.']}
