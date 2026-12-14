"""Real V1 round head/curl in front of the pane, plus pane-owned late glint."""
import math
import bpy
from mathutils import Matrix,Vector
from volumetric import character as hero,materials
from research.cleaner_character_v1 import head as constructors
from research.cleaner_corridor_v1.environment import interpolate,plane
from . import camera

# Only visible top/right bounds are observed. The horizontal centre is an
# authored hidden-volume constraint; neither the off-screen left edge nor
# the concealed whole child body is claimed as source tracking.
HEAD_KEYS=((8398,72.,701.,489.),(8410,70.,703.,455.),(8416,52.,704.,406.),
           (8424,120.,840.,644.),(8430,520.,1000.,1280.),(8436,520.,1000.,1360.))
CHILD_SCALE=.49  # one physical gauge bounded behind the actual glass pane

def build(scene,state):
    collection=bpy.data.collections.new('REVERSE native foreground child');scene.collection.children.link(collection)
    data=bpy.data.armatures.new('Reverse child head fixed bone');rig=bpy.data.objects.new('Reverse child placement and head',data);collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    bone=data.edit_bones.new('head');bone.head=(0,0,0);bone.tail=(0,0,.23);bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    material=materials.make_toon('Reverse V1 child back-head',('53515d','75767f','8d9096'),light_direction=(-.6,-.2,.7))
    head=hero._sphere_head(material,rig,collection,Vector((0,0,0)));outline=materials.add_outline(head,.014)
    ink=constructors._flat('Reverse child existing curl ink','11111d')
    # Canonical V1 curl controls, converted from the retained56.5px gauge.
    paths=[(.4,-55.7),(-1.5,-65.5),(2.5,-74.6),(10.1,-75.),(17.4,-78.1),(23.7,-72.5),(22.5,-67.4),(21.1,-62.8),(14.5,-62.1),(11.3,-65.1)]
    samples=[]
    for i in range(0,9,3):
        a,b,c,d=paths[i:i+4]
        for j in range(25):
            t=j/24;s=1-t;x=s**3*a[0]+3*s*s*t*b[0]+3*s*t*t*c[0]+t**3*d[0];z=s**3*a[1]+3*s*s*t*b[1]+3*s*t*t*c[1]+t**3*d[1]
            samples.append((x*hero.HEAD_RADIUS/56.5,-.008,-z*hero.HEAD_RADIUS/56.5))
    curl=constructors._curve('Reverse child retained V1 curl',samples,ink,collection,rig,3.25*hero.HEAD_RADIUS/56.5)
    radius=hero.HEAD_RADIUS*CHILD_SCALE;receipts=[]
    for f in camera.FRAMES:
        centre_u,right_edge,top=interpolate(HEAD_KEYS,f);fl=camera.values(f)['lens_mm']*1920/36
        xr=(centre_u-960)/fl;tr=(right_edge-960)/fl
        depth=radius*math.sqrt(1+tr*tr)/(tr-xr)
        tt=(540-top)/fl;yr=tt-radius*math.sqrt(1+tt*tt)/depth
        o,r,u,fw=camera.basis(f);centre=o+r*(xr*depth)+u*(yr*depth)+fw*depth
        # Fixed head dimensions. Head-roll changes only the native tuft pose.
        angle=.24;xx=r*math.cos(angle)-u*math.sin(angle);zz=u*math.cos(angle)+r*math.sin(angle)
        rig.location=centre;rig.rotation_euler=Matrix((xx,fw,zz)).transposed().to_euler();rig.scale=(CHILD_SCALE,)*3
        for path in ('location','rotation_euler','scale'):rig.keyframe_insert(path,frame=f)
        receipts.append({'frame':f,'radius_m':radius,'camera_depth_m':depth,'world_center':list(centre),
            'authored_horizontal_centre_px':centre_u,'observed_visible_top_px':top if f<=8424 else None,
            'authored_below_frame_exit_top_px':top if f>=8430 else None,
            'forehead_max_x_minus_glass_m':centre.x+radius-state['world_window']['plane_x']})
    return {'rig':rig,'head':head,'curl':curl,'outline':outline,'receipt':receipts,'child_body_not_visible':True}

def build_glint(scene,state):
    pane=state['world_window'];x=pane['plane_x']-.004
    # Native smooth band belongs to the actual glass; it never covers the
    # foreground child. Its position is a disclosed authored reflection cue.
    from research.cleaner_corridor_v1.environment import WORLD
    yn,yf=WORLD['window_y_near'],WORLD['window_y_far'];zb,zt=WORLD['window_z_bottom'],WORLD['window_z_top']
    m=bpy.data.materials.new('Reverse pane source-observed broad glint');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    geo=n.new('ShaderNodeNewGeometry');xyz=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],xyz.inputs[0])
    centre=n.new('ShaderNodeValue');centre.name='Physical pane glint Y';subtract=n.new('ShaderNodeMath');subtract.operation='SUBTRACT';l.new(xyz.outputs['Y'],subtract.inputs[0]);l.new(centre.outputs[0],subtract.inputs[1])
    square=n.new('ShaderNodeMath');square.operation='MULTIPLY';l.new(subtract.outputs[0],square.inputs[0]);l.new(subtract.outputs[0],square.inputs[1])
    mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=-25.;l.new(square.outputs[0],mul.inputs[0])
    exp=n.new('ShaderNodeMath');exp.operation='EXPONENT';l.new(mul.outputs[0],exp.inputs[0])
    opacity=n.new('ShaderNodeMath');opacity.operation='MULTIPLY';l.new(exp.outputs[0],opacity.inputs[0])
    trans=n.new('ShaderNodeBsdfTransparent');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.60,.66,.77,1);em.inputs[1].default_value=.8
    mix=n.new('ShaderNodeMixShader');l.new(opacity.outputs[0],mix.inputs[0]);l.new(trans.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);out=n.new('ShaderNodeOutputMaterial');l.new(mix.outputs[0],out.inputs[0])
    obj=plane('reverse native broad glass glint',[(x,yn,zb),(x,yf,zb),(x,yf,zt),(x,yn,zt)],state['collection'],m)
    obj['surface_owner']=pane['glass'].name
    for f in camera.FRAMES:
        t=max(0.,min(1.,(f-8427)/9));px=210+930*t;p=camera.plane(f,(px,550),value=x)
        centre.outputs[0].default_value=p.y;centre.outputs[0].keyframe_insert('default_value',frame=f)
        opacity.inputs[1].default_value=.32*min(1,max(0,(f-8425)/3));opacity.inputs[1].keyframe_insert('default_value',frame=f)
    return obj
