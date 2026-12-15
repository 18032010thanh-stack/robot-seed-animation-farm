"""Camera-specific native TV/recess scene and authored screen projection.

Each broadcast remains individual native meshes. The animated quadrilateral
projection moves their vertices; it never creates a raster frame plane.
"""
import math,random
import bpy
from mathutils import Vector
import numpy as np

QUADS={
4886:[(594,75),(644,63),(644,107),(594,121)],
4905:[(510,132),(617,105),(617,208),(510,232)],
4920:[(412,236),(548,207),(548,319),(412,348)],
4935:[(407,230),(551,204),(551,326),(407,352)],
4950:[(400,231),(562,196),(562,328),(400,360)],
4965:[(394,224),(568,189),(568,334),(394,365)],
4974:[(385,213),(590,183),(590,337),(385,357)],
4977:[(273,153),(688,117),(688,411),(273,433)],
4980:[(70,41),(891,41),(891,496),(70,496)],
4981:[(19.2,10.8),(940.8,10.8),(940.8,529.2),(19.2,529.2)],
4982:[(19.2,10.8),(940.8,10.8),(940.8,529.2),(19.2,529.2)]}

ROOM_CAMERA_POSES=[(4886,619,95,1,0),(4905,563,176,2.2,0),(4920,480,277,2.73,0),(4935,479,277,2.88,0),(4950,481,278,3.18,0),(4965,481,277,3.4,0),(4974,487,270,4.12,0),(4977,480,270,8.3,0),(4980,480,270,16.4,0),(4982,480,270,19.2,0)]

def project_matrix(q):
    aa=[];bb=[]
    for (u,v),(x,y) in zip([(0,0),(960,0),(960,540),(0,540)],q):
        aa.extend([[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]]);bb.extend([x,y])
    c=np.linalg.solve(np.array(aa,dtype=float),np.array(bb,dtype=float));return np.array([*c,1.0]).reshape(3,3)

def projected(p,q):
    vv=project_matrix(q)@np.array([p[0],p[1],1.0]);return (float(vv[0]/vv[2]),float(vv[1]/vv[2]))

def native_wipe_materials(V,objects,keys,tag,clip=True):
    """UV coordinate comparison is a native scalar mask, not an image mask."""
    cache={}
    for ob in objects:
        for slot in ob.material_slots:
            old=slot.material
            if old is None:continue
            if old.name in cache:slot.material=cache[old.name];continue
            ma=old.copy();ma.name=tag+'_'+old.name;n=ma.node_tree.nodes;l=ma.node_tree.links
            out=next(x for x in n if x.type=='OUTPUT_MATERIAL');src=out.inputs['Surface'].links[0].from_socket
            tc=n.new('ShaderNodeUVMap');tc.uv_map='NativePlateCoordinates';sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['UV'],sep.inputs[0])
            def op(kind,a,b):
                z=n.new('ShaderNodeMath');z.operation=kind
                if isinstance(a,(float,int)):z.inputs[0].default_value=a
                else:l.new(a,z.inputs[0])
                if isinstance(b,(float,int)):z.inputs[1].default_value=b
                else:l.new(b,z.inputs[1])
                return z
            cut=op('GREATER_THAN',sep.outputs['X'],-.001)
            for f,v in keys:cut.inputs[1].default_value=v;cut.inputs[1].keyframe_insert('default_value',frame=f)
            inside=cut.outputs[0]
            if clip:
                for socket,kind,bound in [(sep.outputs['X'],'LESS_THAN',1.001),(sep.outputs['Y'],'GREATER_THAN',-.001),(sep.outputs['Y'],'LESS_THAN',1.001)]:inside=op('MULTIPLY',inside,op(kind,socket,bound).outputs[0]).outputs[0]
            tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(inside,mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(src,mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface']);cache[old.name]=ma;slot.material=ma
    return cache

def project_native_plate(V,objects,tag,first,last,zoffset,cutkeys=None):
    """Convert native curves to native meshes, retaining material animation.

    All projected geometry stores original native design coordinates as UV;
    the UV channel drives scalar slide masks only and has no texture images.
    """
    scene=bpy.context.scene;scene.frame_set(first);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();created=[];basis={}
    for ob in list(objects):
        if ob.type not in ('MESH','CURVE','FONT'):continue
        mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        if not mesh or not len(mesh.vertices):continue
        new=bpy.data.objects.new(tag+'_'+ob.name,mesh);bpy.context.collection.objects.link(new)
        coords=[]
        for v in mesh.vertices:
            w=ob.matrix_world@v.co;x=(w.x+960)/2;y=(540-w.y)/2;coords.append((x,y,w.z+zoffset))
        uv=mesh.uv_layers.new(name='NativePlateCoordinates');uv.active_render=True
        mesh.uv_layers.active_index=len(mesh.uv_layers)-1
        for loop in mesh.loops:
            x,y,z=coords[loop.vertex_index];uv.data[loop.index].uv=(x/960,1-y/540)
        # The only generated-color ramp is the plate sky. Use its authored UV
        # rather than the deformed bounding box when the screen is oblique.
        if 'sky' in ob.name:
            for ma in mesh.materials:
                for node in ma.node_tree.nodes:
                    if node.type=='TEX_COORD':
                        links=list(node.outputs['Generated'].links)
                        if links:
                            named=ma.node_tree.nodes.new('ShaderNodeUVMap');named.uv_map='NativePlateCoordinates'
                            for link in links:ma.node_tree.links.new(named.outputs['UV'],link.to_socket)
        created.append(new);basis[new]=np.array(coords,dtype=float)
    for ob in list(objects):bpy.data.objects.remove(ob,do_unlink=True)
    frames=sorted(QUADS);mats={f:project_matrix(QUADS[f]) for f in frames}
    for ob in created:
        xy=basis[ob];ones=np.ones((len(xy),1));xyh=np.concatenate([xy[:,:2],ones],axis=1)
        def data(f):
            q=(mats[f]@xyh.T).T;q[:,:2]/=q[:,2,None]
            return np.column_stack((2*q[:,0]-960,540-2*q[:,1],xy[:,2])).ravel().tolist()
        ob.data.vertices.foreach_set('co',data(frames[0]));ob.shape_key_add(name='Basis')
        for f in frames[1:]:
            key=ob.shape_key_add(name='screen_projection_F'+str(f));key.data.foreach_set('co',data(f))
            for ff in frames:key.value=1.0 if ff==f else 0.0;key.keyframe_insert('value',frame=ff)
    native_wipe_materials(V,created,cutkeys if cutkeys is not None else [(first,-.001),(last,-.001)],tag+'_scalar_wipe')
    V.visible(created,first,last);return created

def tiny_person(V,name,x,y,s,col,arms='up',hair='#544c45',z=22):
    before=set(bpy.data.objects);sh=V.shape;ln=V.line;el=V.ellipse
    sh(name+'_pants','M-10 15 L10 15 L9 43 L7 77 L1 78 L-1 44 L-3 78 L-10 78 L-12 45 Z','#47566b',V.INK,1,z=z)
    sh(name+'_left_shoe','M-10 75 L-3 75 L-3 80 L-14 80 Z','#293648',V.INK,.6,z=z+.1)
    sh(name+'_right_shoe','M1 75 L8 75 L13 79 L1 80 Z','#293648',V.INK,.6,z=z+.1)
    sh(name+'_shirt','M-12 -21 L-6 -27 L7 -27 L15 -19 L12 20 L-11 20 Z',col,V.INK,1,z=z+.2)
    sh(name+'_neck','M-4 -31 L5 -31 L5 -23 L-4 -23 Z','#d9b795',V.INK,.6,z=z+.3)
    el(name+'_head',0,-39,8,10,'#e2bf96',V.INK,.7,z=z+.4)
    sh(name+'_hair','M-8 -39 Q-10 -49 -2 -49 Q8 -50 9 -41 L5 -43 L0 -44 L-4 -41 Z',hair,None,z=z+.5)
    if arms=='up':
        ln(name+'_left_raised_sleeve',[(-10,-18),(-27,-37),(-30,-57)],col,7,z=z+.6);ln(name+'_right_raised_sleeve',[(12,-18),(29,-37),(36,-58)],col,7,z=z+.6)
        for cx,cy in [(-30,-60),(36,-61)]:
            el(name+'_hand',cx,cy,3.7,5.7,'#d9b795',V.INK,.5,z=z+.7)
            for dx in [-2,0,2]:ln(name+'_hand_finger',[(cx+dx,cy-1),(cx+dx,cy-9)],'#d9b795',1.4,z=z+.8)
    else:
        ln(name+'_left_arm',[(-10,-18),(-18,7),(-20,33)],col,7,z=z+.6);ln(name+'_right_arm',[(12,-18),(20,4),(17,33)],col,7,z=z+.6)
        for cx in [-20,17]:el(name+'_hand',cx,35,3.5,5.5,'#dbb995',V.INK,.5,z=z+.7)
    ln(name+'_eyes',[(-4,-40),(-2,-40)],'#463c36',1,z=z+.8);ln(name+'_mouth',[(-2,-35),(3,-35)],'#8a6751',.7,z=z+.8)
    root=V.group(name+'_semantic_rig',set(bpy.data.objects)-before,(0,0));root.location=V.D.xyz((x*2,y*2),0);root.scale=(s,s,1);return root

def small_banner(V):
    V.shape('inset_title_dark',[(45,432),(50,432),(50,483),(45,483)],'#233344',None,z=65)
    V.shape('inset_title_white',[(50,432),(450,432),(450,470),(50,470)],'#eef4f2',None,z=65.1)
    V.text('inset_title_words','THE UNDEFEATED FOUR',61,460,23,'#1c2939',65.2,True)
    V.shape('inset_title_small_dark',[(50,470),(214,470),(214,491),(50,491)],'#26374b',None,z=65.3)
    V.text('inset_title_secondary','IN THE SPOTLIGHT',59,486,9,'#e8e9df',65.4)

def runway_plate(V):
    before=set(bpy.data.objects);V.plate_gradient('runway_sky',['#d5e8e7','#94bdd6'],z=-40)
    for x,y in [(220,85),(490,57),(760,78)]:V.shape('runway_cloud',[(x-70,y+15),(x-28,y-2),(x,y-4),(x+54,y+7),(x+20,y+14)],'#e3eff1',None,z=-35)
    for y,col in [(167,'#e7ece8'),(188,'#27716f'),(210,'#dadfdf'),(233,'#3e5f76'),(256,'#dce6e4'),(281,'#dfdbc6')]:V.shape('runway_long_stand_band',[(0,y),(960,y),(960,y+20),(0,y+20)],col,None,z=-25+y*.001)
    for x in range(0,960,17):
        V.line('runway_stand_rail',[(x,150),(x,285)],'#4c686e',1,z=-21)
        V.line('runway_stand_roof',[(x,150),(x+11,155),(x+17,150)],'#4c686e',1,z=-20.8)
    V.shape('runway_ground',[(0,301),(960,301),(960,540),(0,540)],'#d3cdb4',None,z=-20)
    V.shape('runway_far_track',[(0,286),(960,286),(960,319),(0,319)],'#514d67',None,z=-19)
    V.line('runway_track_boundary',[(0,321),(960,321)],'#e9ce6c',5,z=-18)
    for x in range(-200,1200,110):V.line('runway_ground_tiles',[(x,540),(480+(x-480)*.3,324)],'#a6aa9e',1,z=-17)
    V.line('runway_ground_crossline',[(0,434),(960,434)],'#b8b7a5',.9,z=-17)
    tiny_person(V,'yellow_runner',526,340,1.6,'#d9b83e',arms='down',hair='#22242a')
    tiny_person(V,'green_small_athlete',371,383,.84,'#61967b',arms='up')
    V.panora(z=68);small_banner(V)
    return set(bpy.data.objects)-before

def school_plate(V):
    before=set(bpy.data.objects);V.plate_gradient('school_sky',['#d9e7ee','#88b9d9'],z=-40)
    for x,y in [(160,95),(410,76),(685,94)]:V.shape('school_white_cloud',[(x-75,y+12),(x-33,y-2),(x+4,y-5),(x+68,y+8),(x+28,y+14)],'#eff5ee',None,z=-35)
    V.shape('school_orange_facade',[(40,194),(890,194),(890,356),(40,356)],'#c89560','#775f53',1.8,z=-29)
    V.shape('school_left_roof',[(40,194),(106,158),(890,158),(890,194)],'#dec39c','#716252',1.4,z=-28)
    V.shape('school_clock_gable',[(402,195),(468,133),(529,194)],'#d2a775','#6b5b4e',1.5,z=-27)
    V.ellipse('school_clock_white_face',468,170,15,19,'#f0ead2','#7f6b51',1,z=-26)
    V.line('school_clock_hands',[(468,158),(468,170),(477,174)],'#715c4c',1.4,z=-25.8)
    for row in range(3):
        for col in range(21):
            x=57+col*38;y=212+row*44
            V.shape('school_window',[(x,y),(x+19,y),(x+19,y+26),(x,y+26)],'#a47452','#b78c63',.8,z=-25)
            V.line('school_window_side',[(x+19,y),(x+19,y+26)],'#805b49',.6,z=-24.9)
    V.shape('school_tree_trunk',[(804,265),(819,265),(819,353),(805,353)],'#9d7857','#6e574b',1,z=-23)
    V.shape('school_tree_crown','M760 258 Q742 233 759 217 Q756 194 775 191 Q786 174 802 185 Q821 178 830 194 Q852 189 860 208 Q877 222 863 242 Q863 264 843 270 Q831 283 814 272 Q793 281 784 269 Q767 275 760 258 Z','#86ba67','#4a7a4d',1.4,z=-22)
    for x,y,rx,ry in [(772,236,14,22),(796,215,16,26),(820,239,20,28),(843,226,12,21)]:V.ellipse('school_tree_leaf_lobe',x,y,rx,ry,'#a5ce79',None,z=-21.8)
    V.shape('school_road',[(0,356),(960,356),(960,540),(0,540)],'#84909f',None,z=-20)
    V.line('school_road_white_mark',[(0,421),(960,421)],'#d7dcdf',2.2,z=-18)
    for x in range(0,960,24):V.line('school_fence_vertical',[(x,325),(x,367)],'#2d303a',1.4,z=-17)
    V.line('school_fence_rails','M0 335 L960 335 M0 354 L960 354','#2b2e38',1.3,z=-16)
    for x,s in [(212,.64),(306,.75),(642,.78),(747,.88)]:tiny_person(V,'school_cheering_child',x,431,s,'#4e9482',arms='up')
    tiny_person(V,'school_blue_adult',492,315,1.68,'#83b3cb',arms='up',hair='#9d8d70',z=26)
    tiny_person(V,'school_elevated_child',496,185,.73,'#559c85',arms='up',hair='#5a4e45',z=27)
    for x in [141,167,193]:V.line('school_low_hurdles',[(x,513),(x,491),(x+19,491),(x+19,513)],'#cfb950',1.5,z=30)
    V.panora(z=68);small_banner(V)
    return set(bpy.data.objects)-before

def pigment(V,ob,base,amount=.14):
    ma=ob.data.materials[0].copy();ob.data.materials[0]=ma;n=ma.node_tree.nodes;l=ma.node_tree.links;em=next(q for q in n if q.type=='EMISSION')
    tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=4;noise.inputs['Roughness'].default_value=.72;l.new(tc.outputs['Generated'],noise.inputs[0]);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(1-amount,1-amount,1-amount,1);r.color_ramp.elements[1].color=(1+amount,1+amount,1+amount,1);l.new(noise.outputs['Fac'],r.inputs[0]);mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[1].default_value=(*V.D.rgb(base),1);l.new(r.outputs[0],mul.inputs[2]);l.new(mul.outputs[0],em.inputs['Color'])
    return mul.inputs[1]

def recess_parallax(V,root,objects):
    """Authored near-window displacement as the camera crosses its plane.

    The distant television has its own observed quad keys. Keeping these near
    surfaces on the same uniform zoom left the window frame visible at4974.
    This scoped vertex motion retains the actual frame corners and moves the
    recess out of view during4968–4974, without a raster background or dissolve.
    """
    keys=[(4886,1,1,0),(4905,1.25,1.3,0),(4920,1.55,1.8,0),(4935,1.75,1.8,0),(4950,2.05,1.9,0),(4965,2.25,2,0),(4968,2.3,2,0),(4970,2.7,2.15,-25),(4974,4,2.4,-140),(4982,4,2.4,-140)]
    prefixes=('tv_recess_cast_shadow','tv_recess_outer_frame','tv_recess_dark_inside','tv_corridor_wall','tv_recess_left_plane','tv_corridor_panel_seam','tv_recess_frame_screw','tv_recess_glass_reflection','native_corridor_light_pool')
    for ob in objects:
        if ob.parent!=root or ob.type!='CURVE' or not ob.name.startswith(prefixes):continue
        for sp in ob.data.splines:
            for point in sp.points:
                # Beam's immutable parent helper offsets object.location, not
                # point coordinates; points retain the global design origin.
                original=point.co.copy();x=(original.x+960)/2;y=(540-original.y)/2
                for f,sx,sy,shift in keys:
                    xx=x+shift+max(x-582,0)*(sx-1);yy=95+(y-95)*sy if y>95 else y
                    point.co=(2*xx-960,540-2*yy,original.z,original.w);point.keyframe_insert('co',frame=f)

def corridor_light_pool(V,wall,first,last):
    """Native analytic light, clipped by the authored corridor-wall mesh."""
    ob=V.shape('native_corridor_light_pool',wall,'#d0ba7f',None,z=-45.5)
    ma=bpy.data.materials.new('corridor_wall_analytic_light');ma.use_nodes=True;n=ma.node_tree.nodes;n.clear();l=ma.node_tree.links
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*V.D.rgb('#d0ba7f'),1);tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
    geo=n.new('ShaderNodeNewGeometry');sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';mul=n.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';dist=n.new('ShaderNodeVectorMath');dist.operation='LENGTH'
    l.new(geo.outputs['Position'],sub.inputs[0]);l.new(sub.outputs['Vector'],mul.inputs[0]);l.new(mul.outputs['Vector'],dist.inputs[0])
    ramp=n.new('ShaderNodeMapRange');ramp.interpolation_type='SMOOTHERSTEP';ramp.clamp=True;ramp.inputs['From Min'].default_value=.87;ramp.inputs['From Max'].default_value=1;ramp.inputs['To Min'].default_value=.64;ramp.inputs['To Max'].default_value=0
    l.new(dist.outputs['Value'],ramp.inputs[0]);l.new(ramp.outputs[0],mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface']);ob.data.materials.clear();ob.data.materials.append(ma)
    for f,x,y,s,a in ROOM_CAMERA_POSES:
        cx=x+7*s;cy=y+2*s;sub.inputs[1].default_value=(2*cx-960,540-2*cy,0);mul.inputs[1].default_value=(1/(2*85*.68*s),1/(2*85*1.1*s),0)
        sub.inputs[1].keyframe_insert('default_value',frame=f);mul.inputs[1].keyframe_insert('default_value',frame=f)
    for f,col in [(first,'#d0ba7f'),(4934,'#d0ba7f'),(4942,'#9ebad5'),(4968,'#9ebad5'),(4974,'#b6b2a3'),(last,'#b6b2a3')]:em.inputs['Color'].default_value=(*V.D.rgb(col),1);em.inputs['Color'].keyframe_insert('default_value',frame=f)
    return ob

def chamber(V,first=4886,last=4982):
    sh=V.shape;ln=V.line;el=V.ellipse;before=set(bpy.data.objects);rng=random.Random(4886)
    # The opening shot is a native projected view authored from visible wall,
    # recess and vault landmarks. It is not claimed to recover source camera.
    sh('tv_chamber_base',[(-1000,-1000),(1800,-1000),(1800,1200),(-1000,1200)],'#292c48',None,z=-110)
    left=sh('tv_chamber_left_wall',[(-600,-500),(304,-500),(308,278),(-600,304)],'#343b59',V.INK,1.2,z=-100);pigment(V,left,'#343b59',.20)
    wallq=[(304,-500),(1300,-500),(1300,650),(308,278)]
    right=sh('tv_chamber_right_wall',wallq,'#7b6268',V.INK,1.4,z=-99);pigment(V,right,'#7b6268',.2)
    for x in [-250,-100,70,185,282]:ln('left_chamber_panel_seam',[(x,-300),(x+12,286)],'#22263c',1.3,z=-98)
    for x in [405,486,717,946,1160]:ln('right_chamber_panel_seam',[(x,-350),(x+7,278+(x-308)*.37)],'#343042',1.1,z=-98)
    for y in [-70,60,161]:ln('chamber_cross_seam',[(307,y),(1250,y-120)],'#343447',1.1,z=-97)
    # Native irregular pigment fragments and individual panel rivets.
    for j in range(230):
        x=rng.uniform(312,1240);y=rng.uniform(-100,580)
        if y>278+(x-308)*.37:continue
        w=rng.uniform(1.6,9);h=rng.uniform(2,14)
        q=[(x-w*.6,y-h*.3),(x-w*.2,y-h),(x+w*.1,y-h*.7),(x+w*.7,y-h*.4),(x+w*.25,y),(x+w*.5,y+h*.5),(x-w*.1,y+h),(x-w*.6,y+h*.2)]
        sh('native_wall_paint_flake',q,rng.choice(['#b49182','#b98f73','#64535f','#8d6b6b','#534759']),None,z=-96+j*.00003,alpha=rng.uniform(.3,.65))
    for j in range(130):
        x=rng.uniform(-200,299);y=rng.uniform(-150,277);w=rng.uniform(1,9);h=rng.uniform(2,12)
        sh('left_wall_native_wear',[(x,y),(x+w,y-h),(x+w*.7,y+h),(x-w*.5,y+h*.5)],rng.choice(['#747485','#68667e','#232941']),None,z=-95+j*.00003,alpha=.35)
    for x in [405,486,717,946]:
        for y in range(-80,600,46):
            if y<278+(x-308)*.37:el('chamber_panel_rivet',x+3,y,2,2.6,'#a28c85','#51465a',.4,z=-94)
    # Floor and circular floor engravings, in the same opening projection.
    floor=sh('tv_chamber_floor',[(-800,303),(307,278),(1350,669),(1350,1300),(-800,1300)],'#6c655f',V.INK,1.2,z=-80);pigment(V,floor,'#6c655f',.18)
    ln('tv_chamber_floor_corner',[(-300,300),(307,278),(1130,584)],'#262b44',3,z=-79)
    for s in [1,1.5,2.1,2.7]:
        q=[(20+s*190*math.cos(t),495+s*96*math.sin(t)) for t in np.linspace(-2.1,.9,100)];ln('tv_chamber_floor_ring',q,'#96999d',1,z=-78,alpha=.35)
    # Circular vault is heavily foreshortened in this side view.
    el('tv_vault_outer',365,155,52,154,'#292b44','#1d223b',2,z=-70,rot=-3)
    el('tv_vault_hazard_band',365,155,48,149,'#424058','#242439',1,z=-69,rot=-3)
    for j in range(18):
        a=math.tau*j/18;q=[]
        for t,r in [(a,.95),(a+.13,.95),(a+.13,.88),(a,.88)]:q.append((365+51*r*math.cos(t),155+151*r*math.sin(t)))
        sh('tv_vault_hazard_segment',q,'#d89c3f' if j%2==0 else '#222843',None,z=-68)
    for rx,ry,col in [(43,140,'#4e4c66'),(39,133,'#343a54'),(34,123,'#41465e')]:el('tv_vault_recess_ring',365,155,rx,ry,col,'#25283e',1.1,z=-67+(43-rx)*.1,rot=-3)
    for j in range(18):
        t=math.tau*j/18;el('tv_vault_round_bolt',365+39*math.cos(t),155+134*math.sin(t),1.7,3.3,'#777584','#24283e',.5,z=-65)
    sh('tv_vault_crossbar',[(330,141),(397,113),(397,131),(331,158)],'#3f465d','#24283d',1.1,z=-63)
    sh('tv_vault_vertical_bar',[(358,41),(366,36),(373,267),(365,273)],'#4d5068','#27283e',.8,z=-62)
    sh('tv_vault_center_lock',[(349,181),(369,175),(370,208),(349,214)],'#34394f','#23263b',1,z=-61)
    sh('tv_vault_lock_inset',[(354,185),(365,182),(366,204),(354,207)],'#4c5368','#25263e',.65,z=-60)
    sh('vault_floor_plate',[(305,324),(349,319),(366,329),(319,338)],'#62616d','#252a43',1,z=-59)
    # Tallies occupy the two observed wall regions and retain native strokes.
    for region,rows,cols in [([(419,174),(482,150),(483,333),(421,304)],14,7), ([(742,265),(1040,298),(1040,547),(742,443)],10,15)]:
        for row in range(rows):
            for col in range(cols):
                u=(col+.15)/cols;v=(row+.2)/rows
                for k in range(4):
                    p0=V.D.qlerp(region,u+k*.12/cols,v);p1=V.D.qlerp(region,u+k*.12/cols+.02/cols,v+.55/rows)
                    ln('native_tally_mark',[p0,p1],'#d5ac95',.75,z=-55,alpha=.75)
                ln('native_tally_cross',[V.D.qlerp(region,u-.06/cols,v+.40/rows),V.D.qlerp(region,u+.47/cols,v+.12/rows)],'#d5ac95',.8,z=-54.9,alpha=.8)
    V.ring('native_orange_sun_doodle',858,124,29,29,'#e99525',2,z=-53)
    for j in range(12):
        t=math.tau*j/12;ln('native_sun_doodle_ray',[(858+37*math.cos(t),124+37*math.sin(t)),(858+50*math.cos(t),124+50*math.sin(t))],'#e99123',2.4,z=-52.9)
    # Recessed observation window, with warm corridor wall and native lights.
    outer=[(488,-12),(712,-70),(714,192),(488,199)];inner=[(497,21),(685,-37),(688,162),(497,174)]
    sh('tv_recess_cast_shadow',[(487,5),(719,-62),(727,200),(503,207)],'#262840',None,z=-49,alpha=.5)
    sh('tv_recess_outer_frame',outer,'#9a7566','#28273e',1.5,z=-48)
    sh('tv_recess_dark_inside',inner,'#343446','#25273d',1,z=-47)
    wall=[(582,36),(686,3),(687,153),(582,169)]
    ob=sh('tv_corridor_wall',wall,'#817b6f',None,z=-46);base_color=pigment(V,ob,'#817b6f',.08)
    for f,col in [(first,'#817b6f'),(4934,'#817b6f'),(4942,'#71717e'),(4968,'#71717e'),(4974,'#807e78'),(last,'#807e78')]:
        base_color.default_value=(*V.D.rgb(col),1);base_color.keyframe_insert('default_value',frame=f)
    sh('tv_recess_left_plane',[(497,21),(582,36),(582,169),(497,174)],'#333140',None,z=-45)
    ln('tv_corridor_panel_seam','M583 51 L686 21 M617 26 L617 168 M674 6 L676 155','#6d6f72',.6,z=-44)
    corridor_light_pool(V,wall,first,last)
    for x,y in [(491,42),(690,122),(709,-15)]:el('tv_recess_frame_screw',x,y,2.2,3,'#3a3450','#25263c',.5,z=-42)
    # Native rear/side child at the opening, propped on the near elbow.
    sh('tv_child_rear_shirt','M-100 371 L63 363 L155 337 L196 366 L205 459 L175 492 L72 480 L-100 478 Z','#a2a5b1',V.INK,2.4,z=20)
    sh('tv_child_shirt_shadow','M62 369 L70 421 L71 479 L176 491 L199 460 L188 441 L157 438 L151 362 Z','#858c9f',None,z=20.1)
    sh('tv_child_far_sleeve','M53 358 L130 343 L169 327 L184 329 L193 347 L177 363 L135 365 L67 378 Z','#d5d7d9',V.INK,2,z=21)
    ln('tv_child_far_arm_crease','M74 359 L79 373 M132 343 L139 363 M166 333 L174 348','#77798b',1.1,z=21.2)
    sh('tv_child_neck_rear','M178 369 L216 388 L234 432 L207 473 L176 468 L181 423 Z','#dfdee2',V.INK,1.9,z=22)
    sh('tv_child_near_upper_arm','M180 453 L205 470 L219 502 L194 515 L170 501 L169 474 Z','#b4b5c4',V.INK,2,z=23)
    sh('tv_child_near_forearm','M197 494 L231 504 L297 494 L321 484 L344 486 L350 496 L322 514 L235 533 L193 522 Z','#dedde3',V.INK,2,z=24)
    sh('tv_child_resting_hand','M318 486 L342 483 L367 482 Q376 480 377 483 L369 488 L382 485 Q389 484 388 488 L373 494 L383 491 Q390 490 389 494 L373 501 L383 499 Q388 499 385 503 L364 511 L338 516 L322 511 Z','#dedde3',V.INK,1.6,z=25)
    ln('tv_child_resting_hand_fingers','M346 492 L369 488 M347 499 L373 494 M348 506 L373 501','#8e899f',.7,z=25.2)
    el('tv_child_rear_round_head',281,422,77,77,'#dddce5',V.INK,2.5,z=28)
    V.H.disk_material(bpy.data.objects['tv_child_rear_round_head'],[(0,'#f0eee7'),(.5,'#d8d5df'),(1,'#9a93ad')])
    sh('tv_child_rear_head_crescent','M214 453 Q262 490 307 474 Q339 460 357 430 Q353 484 305 497 Q250 510 219 471 Z','#aaa3b8',None,z=28.1)
    ln('tv_child_back_curl','M352 403 Q376 407 382 389 Q385 377 376 377 Q369 376 369 386 Q371 394 377 386',V.INK,3.5,z=29)
    lab=V.H.stencil('tv_child_shirt_100G','100G',85,382,22,'#4f5368',z=21.5,cut='#a2a5b1',spacing=.08);mark=V.group('tv_child_100G_mark',lab,(131,394));V.pose(mark,[(first,131,394,1,-82),(last,131,394,1,-82)])
    sh('tv_orange_pad_end',[(343,376),(416,359),(441,370),(441,387),(357,404)],'#f09831','#2f2839',1.6,z=19)
    sh('tv_orange_pad_side',[(357,395),(441,378),(441,387),(357,405)],'#a6632e','#2f2839',1,z=19.1)
    # Reflective glass bands are in front of the live native TV geometry.
    for q,al in [([(540,40),(544,57),(584,107),(584,95)],.34), ([(539,63),(540,94),(582,153),(583,129)],.31)]:sh('tv_recess_glass_reflection',q,'#c8d0cc',None,z=1260,alpha=al)
    chamber_objects=set(bpy.data.objects)-before
    root=V.group('tv_opening_chamber_camera_view',chamber_objects,(619,95))
    V.pose(root,ROOM_CAMERA_POSES)
    recess_parallax(V,root,chamber_objects)
    return root

def exact_quad_morph(V,name,poses,col,z,stroke=None,width=0):
    """Preserve the four authored corners rather than resampling perimeter."""
    frames=sorted(poses);native={f:[(x*2,y*2) for x,y in poses[f]] for f in frames}
    objs=[V.D.curve(name,native[frames[0]],col,z,closed=True)]
    if stroke and width:objs.append(V.D.curve(name+'_ink',native[frames[0]],stroke,z+.015,width=width*2,closed=True))
    for ob in objs:
        for i,point in enumerate(ob.data.splines[0].points):
            for f in frames:
                point.co=(*V.D.xyz(native[f][i],0),1);point.keyframe_insert('co',frame=f)
    return objs[0]

def bezel(V,first=4886,last=4982):
    before=set(bpy.data.objects)
    qouter=[(-33,-25),(994,-25),(994,566),(-33,566)];inner=[(-10,-8),(974,-8),(974,548),(-10,548)]
    for name,p,col,z in [('native_tv_wall_shadow',[(-55,-70),(1090,-70),(1090,650),(-55,650)],'#4f4655',150),('native_tv_mount_stem',[(425,-220),(500,-220),(500,-30),(425,-30)],'#707b83',160),('native_tv_side_depth',[(994,-25),(1060,-6),(1060,566),(994,566)],'#3a4054',1160)]:
        poses={f:[projected(v,q) for v in p] for f,q in QUADS.items()};exact_quad_morph(V,name,poses,col,z)
    for i in range(4):
        p=[qouter[i],qouter[(i+1)%4],inner[(i+1)%4],inner[i]];poses={f:[projected(v,q) for v in p] for f,q in QUADS.items()}
        ob=exact_quad_morph(V,'native_tv_bezel_'+str(i),poses,'#a98d4d',1170+i*.02,V.INK,1.0)
        objs=ob if isinstance(ob,(set,list,tuple)) else [ob]
        for o in objs:
            if hasattr(o,'data') and o.data and len(o.data.materials):V.A.material_color_key(o,[(first,'#ae9657'),(4934,'#ae9657'),(4942,'#61839a'),(4974,'#61839a'),(4980,'#b39a61'),(last,'#b39a61')])
    V.visible(set(bpy.data.objects)-before,first,min(last,4980))

def radial_push(V,first=4968,last=4982):
    before=set(bpy.data.objects);rng=random.Random(4968);cx,cy=480,270
    for j in range(80):
        a=rng.uniform(0,math.tau);rr=rng.uniform(170,350);end=rng.uniform(700,1400);p=[(cx+rr*math.cos(a),cy+rr*math.sin(a)),(cx+end*math.cos(a),cy+end*math.sin(a))]
        V.line('native_camera_radial_streak',p,'#d1d3d9',rng.uniform(.4,1.3),z=1400+j*.002,alpha=rng.uniform(.16,.55))
    obs=set(bpy.data.objects)-before;V.opacity(obs,[(first,.2),(first+2,.55),(4974,1),(4980,.45),(last,.08)],'radial_native_camera_push');V.visible(obs,first,last)

def build(V,first=4886,last=4982):
    chamber(V,first,last);bezel(V,first,last)
    runway=runway_plate(V);project_native_plate(V,runway,'runway_live_native',first,4934,300)
    school=school_plate(V);project_native_plate(V,school,'school_live_native',4930,4970,550,[(4930,.97),(4932,.50),(4934,-.001),(4969,-.001)])
    plate=V.four_portraits(4967,5026,lowerthird=False,progress=True,logo=True)
    project_native_plate(V,plate['objects'],'four_live_native',4967,last,850,[(4967,.78),(4968,.5),(4969,.12),(4970,-.001),(last,-.001)])
    underfill=V.plate_gradient('native_program_fills_camera_underfill',['#d9a279','#bd9b98','#6d7395'],z=800);V.visible([underfill],4981,last)
    radial_push(V)
