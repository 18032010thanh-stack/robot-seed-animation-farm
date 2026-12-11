"""Independent native cel-art reconstruction of source frames62..91.

Authored from the user-confirmed video. The default facial asset is explicitly
source-derived colour-region vector geometry; other shapes are manually drawn.
No raster payload, image plane, previous experiment asset or code is rendered.
This is camera-specific2.5D, not a general-purpose3D human rig.
"""
import argparse,importlib.util,math,random,sys
from pathlib import Path
import bpy

W,H=960,540
INK='#141725'

def rgba(h):
    h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1,)

def material(h):
    name='LIFTER_'+h;m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=rgba(h)
    o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m

def path(name,points,z,col,stroke=None,width=1.2,smooth=True,closed=True,parent=None):
    curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='2D' if closed else '3D';curve.resolution_u=18
    if closed:curve.fill_mode='BOTH'
    else:curve.bevel_depth=width;curve.bevel_resolution=2
    spline=curve.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        spline.bezier_points.add(len(points)-1)
        for bp,(x,y) in zip(spline.bezier_points,points):
            bp.co=(x,H-y,0);bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
    else:
        spline.points.add(len(points)-1)
        for bp,(x,y) in zip(spline.points,points):bp.co=(x,H-y,0,1)
    spline.use_cyclic_u=closed
    obj=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(obj);obj.location.z=z*10;obj.parent=parent
    curve.materials.append(material(col))
    if stroke:
        contour=path(name+' ink',points,z+.015,stroke,width=width,smooth=smooth,closed=False,parent=parent)
        contour.data.splines[0].use_cyclic_u=True
    return obj

def line(name,points,z,col=INK,width=1,smooth=True,parent=None):
    return path(name,points,z,col,width=width,smooth=smooth,closed=False,parent=parent)

def ellipse(name,x,y,rx,ry,z,col,stroke=None,width=1,parent=None):
    return path(name,[(x+rx*math.cos(i*math.tau/64),y+ry*math.sin(i*math.tau/64)) for i in range(64)],z,col,stroke,width,False,parent=parent)

def empty(name):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);return o

def linear_actions():
    for action in bpy.data.actions:
        if hasattr(action,'fcurves'):curves=list(action.fcurves)
        else:curves=[f for la in action.layers for st in la.strips for bag in st.channelbags for f in bag.fcurves]
        for curve in curves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'

def build(frame,output,blend=None,resolution=(1920,1080),samples=16,do_render=True,vector_face=True):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
    scene.cycles.seed=6230;scene.cycles.use_denoising=False;scene.cycles.max_bounces=2
    scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.render.resolution_x,scene.render.resolution_y=resolution;scene.render.resolution_percentage=100
    scene.render.fps=30;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8';scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.world.color=(0,0,0)
    camera=bpy.data.objects.new('Low angle athlete camera',bpy.data.cameras.new('Low angle athlete camera'))
    bpy.context.collection.objects.link(camera);camera.location=(480,270,1300);camera.data.type='ORTHO';camera.data.ortho_scale=960;camera.data.clip_end=2400;scene.camera=camera
    sky=path('Blue afternoon sky',[(-200,-200),(1200,-200),(1200,800),(-200,800)],0,'#2b84c5',smooth=False)
    m=sky.data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links;e=next(x for x in n if x.type=='EMISSION')
    geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');ramp=n.new('ShaderNodeValToRGB')
    y=n.new('ShaderNodeMath');y.operation='MULTIPLY';y.inputs[1].default_value=1/540
    ramp.color_ramp.elements[0].color=rgba('#69a8d2');ramp.color_ramp.elements[1].color=rgba('#147ac4')
    l.new(geo.outputs['Position'],sep.inputs[0]);l.new(sep.outputs['Y'],y.inputs[0]);l.new(y.outputs[0],ramp.inputs[0])
    cloud=n.new('ShaderNodeTexNoise');cloud.inputs['Scale'].default_value=.007;cloud.inputs['Detail'].default_value=3;cloud.inputs['Roughness'].default_value=.65
    l.new(geo.outputs['Position'],cloud.inputs['Vector'])
    threshold=n.new('ShaderNodeValToRGB');threshold.color_ramp.elements[0].position=.42;threshold.color_ramp.elements[1].position=.78
    l.new(cloud.outputs['Fac'],threshold.inputs[0])
    right=n.new('ShaderNodeMapRange');right.inputs['From Min'].default_value=420;right.inputs['From Max'].default_value=1100;right.inputs['To Min'].default_value=0;right.inputs['To Max'].default_value=.46
    l.new(sep.outputs['X'],right.inputs['Value']);fac=n.new('ShaderNodeMath');fac.operation='MULTIPLY'
    l.new(right.outputs['Result'],fac.inputs[0]);l.new(threshold.outputs['Color'],fac.inputs[1])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[2].default_value=rgba('#9bbfdb')
    l.new(fac.outputs[0],mix.inputs[0]);l.new(ramp.outputs['Color'],mix.inputs[1]);l.new(mix.outputs[0],e.inputs[0])
    # Native distant bleachers with restrained soft colour dots.
    path('Stadium right silhouette',[(798,425),(895,367),(984,338),(1020,550),(795,550)],1,'#7e849c',smooth=False)
    for j in range(8):
        line(f'Distant stepped row {j}',[(810+j*13,425-j*4),(1040,354-j*8)],1.1+j*.01,'#b2a2b1',3,smooth=False)
    rnd=random.Random(62)
    for i in range(240):
        x=rnd.uniform(817,1000);y=rnd.uniform(354,464)
        if y<425-(x-798)*.5:continue
        ellipse(f'Distant crowd dot {i}',x,y,rnd.uniform(1,2.8),rnd.uniform(1.5,3),1.3,rnd.choice(['#b4adb5','#69788d','#8c6877','#a49c90','#a4afc1']))
    path('Stadium low wall',[(-10,514),(965,522),(970,580),(-10,580)],1.5,'#d1c5b0',INK,1,False)
    line('Wall top rail',[(-10,514),(960,523)],1.6,'#6a6875',2,False)

    hero=empty('Athlete body control');head=empty('Native face control');head.parent=hero
    grip=empty('Hand and bar control');front_arm=empty('Front arm control');front_arm.parent=hero
    # Body and singlet remain behind arms and neck.
    path('Blue singlet torso',[(218,332),(302,341),(427,420),(562,550),(140,590),(144,494),(175,402)],3,'#203d8c',INK,2.2,parent=hero)
    path('Singlet bright side',[(176,407),(200,399),(207,485),(182,558),(150,557)],3.05,'#3258aa',parent=hero)
    path('Neck trapezius',[(222,293),(339,301),(381,359),(415,394),(314,431),(169,431),(190,370),(211,332)],3.2,'#a16858',INK,2,parent=hero)
    path('Neck sun patch',[(226,334),(270,343),(324,360),(353,382),(301,397),(207,389)],3.3,'#dea075',parent=hero)
    # Back upper arm, chalked forearm and gold wrist band.
    upper=path('Raised powerful arm',[(415,411),(456,377),(491,354),(540,341),(590,326),(628,309),(669,293),(695,308),(688,349),(645,379),(603,410),(566,441),(530,457),(488,444)],4,'#e6a479',INK,2.2,parent=hero)
    path('Raised deltoid shade',[(418,411),(466,378),(491,358),(484,393),(500,424),(524,452),(491,446)],4.04,'#9c6459',parent=hero)
    path('Raised arm shaded face',[(492,354),(541,340),(591,327),(633,333),(613,374),(566,424),(540,438),(542,404),(523,373)],4.06,'#aa8590',parent=hero)
    path('Raised arm chalk edge',[(497,357),(510,351),(523,354),(534,345),(549,347),(562,339),(581,336),(604,326),(634,316),(641,328),(616,349),(587,360),(566,383),(579,391),(559,397),(570,407),(550,413),(558,422),(541,430),(540,414),(524,383)],4.08,'#e6d9c7',smooth=False,parent=hero)
    # Bar behind the gripping hand and shoulder foreground.
    ellipse('Far barbell disk',600,-18,106,112,4.2,'#4d4c63',INK,2.5,parent=grip)
    for idx,rr in enumerate([99,92,65,48,23]):
        ellipse(f'Far disk ring {idx}',600,-18,rr,rr*1.05,4.22+idx*.01,'#57566c' if idx==1 else '#41425b', '#c0bec1' if idx==0 else '#24273c',1.1,parent=grip)
    path('Angled steel shaft',[(578,-40),(598,-43),(773,427),(754,434)],4.5,'#8c8b9e',INK,2,smooth=False,parent=grip)
    path('Bar bright edge',[(581,-40),(588,-42),(763,431),(758,433)],4.55,'#eee7cc',smooth=False,parent=grip)
    path('Gold wrist band',[(588,331),(618,322),(644,349),(639,375),(619,392),(599,382),(589,357)],4.65,'#b38122',INK,1,parent=hero)
    path('Gold cuff front light',[(595,334),(607,330),(609,355),(622,378),(614,381),(603,366)],4.68,'#ead082',parent=hero)
    line('Gold cuff white glimmer',[(595,333),(605,337),(618,333)],4.70,'#fff8cc',1.4,parent=hero)
    line('Gold cuff lower fold',[(598,347),(605,370),(619,381),(637,374)],4.70,'#71501d',1,parent=hero)
    path('Chalked back palm',[(625,326),(648,305),(659,286),(678,263),(687,272),(688,294),(707,288),(727,296),(740,318),(728,345),(708,359),(667,363),(640,368)],4.8,'#a89ab1',INK,1.9,parent=grip)
    path('Palm sunlight',[(628,327),(647,313),(662,308),(675,316),(691,310),(705,322),(708,343),(670,341),(650,334),(637,340)],4.83,'#efe1c7',parent=grip)
    path('Thumb against shaft',[(649,305),(661,283),(680,262),(689,272),(687,290),(674,305),(666,310)],4.85,'#a49aaf',INK,1.5,parent=grip)
    path('Upper curled index',[(704,290),(713,281),(733,288),(746,300),(746,312),(734,316),(723,306),(710,303)],4.9,'#eadcc5',INK,1.4,parent=grip)
    path('Middle finger wrap',[(705,309),(718,306),(738,316),(743,326),(736,335),(723,329),(716,323),(709,323)],4.93,'#b6a7b9',INK,1.4,parent=grip)
    path('Ring finger wrap',[(712,329),(725,327),(737,336),(734,348),(725,353),(718,344)],4.96,'#91849e',INK,1.4,parent=grip)
    line('Finger highlight',[(710,292),(718,289),(731,296)],4.99,'#f7ecd7',1,parent=grip)

    # Hand-designed facial contour, cropped square auburn hair and beard.
    face=[(219,176),(224,137),(253,124),(287,125),(322,125),(360,125),(385,134),(394,177),(391,230),(397,263),(393,319),(384,351),(369,370),(329,384),(277,379),(242,362),(221,334),(213,300),(217,260),(208,242),(215,212)]
    path('Face and jaw',face,5,'#df9e77',INK,2.1,parent=head)
    path('Face cool half shadow',[(222,170),(255,172),(278,189),(298,198),(304,229),(294,249),(294,267),(275,280),(257,297),(228,309),(218,282),(216,247),(220,220)],5.03,'#9c655b',parent=head)
    path('Hair auburn silhouette',[(216,234),(217,181),(223,130),(232,124),(242,126),(252,119),(261,117),(274,123),(286,120),(292,114),(298,120),(307,119),(309,115),(316,122),(335,121),(344,119),(351,124),(362,123),(373,128),(385,127),(391,139),(394,185),(392,230),(383,211),(378,178),(366,172),(349,176),(285,171),(253,168),(241,180),(234,204)],5.1,'#9d4529',INK,2,smooth=False,parent=head)
    path('Hair large shaded mass',[(219,227),(221,170),(230,137),(260,131),(293,135),(329,140),(347,152),(356,164),(350,172),(309,172),(271,169),(254,168),(244,177),(235,201)],5.13,'#6e281f',parent=head)
    path('Hair clipped top sun',[(225,130),(245,127),(257,122),(275,129),(290,125),(305,123),(322,129),(342,127),(361,131),(378,132),(384,145),(369,140),(349,136),(326,134),(303,129),(283,131),(265,128),(247,132)],5.15,'#d78c60',smooth=False,parent=head)
    for i,(x,y) in enumerate([(229,132),(254,126),(287,127),(307,127),(345,129),(377,135)]):
        line(f'Hair cut texture {i}',[(x,y),(x-2,y+10)],5.17,'#703d31',.6,parent=head)
    path('Left ear',[(219,241),(229,248),(234,266),(230,283),(221,294),(210,292),(203,282),(204,254),(210,242)],5.2,'#cc9072',INK,1.8,parent=head)
    path('Left ear inner',[(211,250),(219,255),(220,270),(214,281),(210,274)],5.23,'#8e5b52',parent=head)
    line('Ear top helix',[(212,249),(218,255),(217,261)],5.25,'#edbf91',.9,parent=head)
    path('Far ear rim',[(392,245),(397,256),(398,278),(393,298),(387,300)],5.18,'#eca97c',INK,1,parent=head)
    line('Far ear shadow',[(393,257),(391,283)],5.20,'#9e6456',1,parent=head)
    # Brow ridges and eyes preserve asymmetry and small cyan iris glints.
    line('Forehead left crease',[(244,192),(260,188),(282,194)],5.3,'#a46450',1,parent=head)
    line('Forehead right crease',[(333,197),(350,190),(370,191),(378,202)],5.3,'#a46450',.8,parent=head)
    path('Left eyebrow',[(247,210),(258,201),(274,201),(292,209),(299,217),(284,215),(267,210),(255,212)],5.35,'#733b2c','#7a493c',.65,parent=head)
    path('Right eyebrow',[(329,208),(344,201),(359,203),(370,211),(369,217),(357,214),(342,215),(329,218)],5.35,'#733b2c','#7a493c',.65,parent=head)
    path('Left eye white',[(249,230),(258,223),(272,221),(287,227),(291,234),(276,236),(260,235)],5.4,'#eee2d5',INK,.7,parent=head)
    path('Right eye white',[(334,230),(341,223),(355,222),(366,229),(367,234),(353,236),(340,234)],5.4,'#eee2d5',INK,.7,parent=head)
    for idx,(x,y) in enumerate([(269,230),(350,230)]):
        ellipse(f'Blue iris {idx}',x,y+1,5.1,5.8,5.43,'#547887',INK,.7,parent=head)
        ellipse(f'Pupil {idx}',x+.7,y+1,2.8,4.7,5.45,'#172330',parent=head)
        ellipse(f'Iris light {idx}',x-1.5,y-.5,1.1,1.3,5.46,'#fff4da',parent=head)
    path('Left eyelid dark cover',[(248,228),(257,221),(273,220),(287,227),(280,228),(267,226),(255,230)],5.48,'#35282a',parent=head)
    path('Right eyelid dark cover',[(334,228),(343,221),(356,222),(368,231),(360,229),(348,226),(339,230)],5.48,'#35282a',parent=head)
    line('Left lower eye crease',[(249,241),(264,243),(280,239)],5.49,'#ad7767',.7,parent=head)
    line('Right lower eye crease',[(339,240),(352,243),(365,241)],5.49,'#b67d68',.7,parent=head)
    line('Brow central crease',[(307,199),(310,210),(309,222)],5.5,'#744d43',.8,parent=head)
    path('Long nose light',[(315,201),(321,226),(318,247),(326,263),(324,272),(307,277),(296,272),(301,258),(302,233)],5.5,'#efb586',parent=head)
    line('Nose outer fold',[(327,261),(333,273),(326,279),(314,280)],5.52,'#754840',1,parent=head)
    line('Nose left fold',[(291,263),(283,273),(287,279),(301,281)],5.52,'#754840',1,parent=head)
    path('Nostrils',[(288,278),(298,274),(309,275),(321,280),(314,282),(305,280),(296,283)],5.54,'#7f4d42',parent=head)
    ellipse('Nose tip reflected warm light',310,284,8.5,2.2,5.56,'#e6b181',parent=head)
    beard=[(217,286),(228,307),(243,307),(259,294),(282,283),(299,294),(317,296),(330,287),(346,289),(363,302),(384,316),(389,301),(389,330),(379,353),(359,369),(330,380),(294,377),(263,370),(243,357),(228,337),(221,315)]
    path('Full auburn beard',beard,5.6,'#642a27','#402124',1.4,parent=head)
    path('Beard right warm plane',[(327,290),(346,290),(365,305),(386,316),(383,343),(373,348),(353,330),(343,309)],5.63,'#94412f',parent=head)
    path('Beard left edge warm plane',[(223,295),(235,308),(255,299),(250,310),(232,318),(226,326)],5.63,'#7e3028',parent=head)
    mouth=empty('Native talking mouth');mouth.parent=head
    path('Mouth dark opening',[(263,310),(277,303),(302,301),(330,302),(352,309),(363,316),(352,328),(332,335),(301,337),(277,328)],5.7,'#2b2229',INK,1.6,parent=mouth)
    path('Upper exposed teeth',[(267,311),(286,306),(312,305),(339,308),(356,315),(348,320),(322,318),(292,317),(275,318)],5.73,'#ede3c6','#a49888',.6,parent=mouth)
    path('Lower exposed teeth',[(276,320),(297,320),(321,321),(348,322),(340,328),(318,332),(295,330),(282,326)],5.73,'#d9ceb1','#a49888',.6,parent=mouth)
    for i,x in enumerate([276,283,290,298,306,315,324,333,341,349]):
        y=306+abs(x-310)*.16
        line(f'Upper tooth division {i}',[(x,y+1),(x+1,317)],5.76,'#9f998e',.45,parent=mouth)
    for i,x in enumerate([285,295,305,315,325,335]):line(f'Lower tooth division {i}',[(x,322),(x+1,329)],5.76,'#aaa18f',.45,parent=mouth)
    line('Lower beard lip',[(281,337),(305,343),(331,340),(347,333)],5.78,'#9b5d44',.8,parent=head)
    for i,(x,y) in enumerate([(242,232),(239,238),(370,239),(372,247),(248,277)]):
        line(f'Face micro crease {i}',[(x,y),(x+5,y+1)],5.8,'#ad7660',.55,parent=head)

    if vector_face:
        spec=importlib.util.spec_from_file_location('source_derived_face',Path(__file__).parent/'face_contours/build_face.py')
        face_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(face_module)
        from types import SimpleNamespace
        mouth=face_module.replace_face(SimpleNamespace(path=path,empty=empty,material=material),head,mouth)

    # Large near plates, partly occluded by the forearm.
    path('Near disk outer silhouette',[(554,573),(658,471),(761,431),(846,419),(925,426),(1014,453),(1030,610)],6.1,'#656273',INK,2.5,parent=grip)
    path('Near disk middle band',[(594,589),(683,491),(783,457),(889,452),(990,469),(1020,620)],6.14,'#44485f',INK,2,parent=grip)
    path('Near disk dark inner band',[(653,606),(749,533),(843,506),(929,500),(1000,518),(1044,650)],6.17,'#393e57',INK,1.6,parent=grip)
    # Near biceps and foreshortened chalked hand.
    path('Front muscular shoulder',[(167,419),(186,389),(212,370),(259,362),(310,367),(368,386),(443,412),(505,433),(557,456),(601,470),(649,482),(686,505),(706,555),(164,592)],7,'#e4a075',INK,2.1,parent=front_arm)
    path('Front shoulder broad shadow',[(170,419),(193,399),(221,405),(246,424),(285,447),(322,473),(371,499),(433,521),(486,533),(535,552),(166,589)],7.03,'#9b6459',parent=front_arm)
    path('Biceps lower reflected warm strip',[(363,455),(414,484),(477,505),(540,514),(588,517),(601,540),(566,557),(495,541),(433,524),(386,497)],7.05,'#d38e68',parent=front_arm)
    line('Biceps muscle sweep',[(364,454),(415,484),(479,507),(542,516),(576,516)],7.08,'#8c554b',.9,parent=front_arm)
    path('Near forearm from elbow',[(578,469),(593,443),(622,416),(652,403),(684,388),(720,393),(746,415),(733,448),(696,461),(670,480),(650,501),(622,510)],6.8,'#e6bb91',INK,1.9,parent=front_arm)
    path('Near forearm chalk shadow',[(584,474),(608,447),(635,430),(660,419),(686,420),(708,437),(690,451),(669,466),(652,490),(632,506),(617,482)],6.83,'#ab8b92',parent=front_arm)
    path('Near forearm sunlight chalk',[(610,434),(636,415),(660,409),(678,395),(698,402),(698,419),(680,421),(671,436),(649,433),(639,439),(625,435)],6.86,'#eee0c5',smooth=False,parent=front_arm)
    path('Big hand near disk',[(679,393),(686,377),(707,374),(738,381),(770,388),(788,404),(799,425),(805,448),(797,462),(787,464),(782,484),(768,487),(754,477),(751,464),(729,455),(705,442),(686,423)],7.25,'#efe0be',INK,1.9,parent=grip)
    path('Big hand shaded palm',[(686,389),(699,402),(718,413),(744,423),(766,443),(784,446),(785,464),(777,481),(765,479),(757,463),(733,454),(714,443),(693,425),(680,408)],7.28,'#b3a0b6',parent=grip)
    path('Bent outer fingertip',[(786,445),(799,448),(798,462),(790,475),(786,481),(777,482),(778,469)],7.31,'#9d8ba5',INK,1,parent=grip)
    path('Small curled fingertip',[(756,457),(768,457),(772,469),(765,477),(755,470)],7.31,'#c6b5c0',INK,1.2,parent=grip)
    line('Knuckle light',[(690,385),(699,381),(710,383)],7.34,'#fff0cc',1.1,parent=grip)
    for i,(x,y,r) in enumerate([(788,439,3),(769,428,2.6),(641,509,5),(561,513,4),(536,525,5),(710,321,2),(682,330,2)]):
        ellipse(f'Chalk flying fleck {i}',x,y,r,r,8,'#f2e8d7',parent=hero if i>1 else grip)

    # Animated wrist flare: emissive radial falloff stored as real shader nodes.
    flare=empty('Gold cuff flare timing');flare.location=(656,H-330,90)
    verts=[(-105,-105,0),(105,-105,0),(105,105,0),(-105,105,0)];mesh=bpy.data.meshes.new('Flare plane');mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.update()
    glow=bpy.data.objects.new('Procedural gold halo',mesh);bpy.context.collection.objects.link(glow);glow.parent=flare
    gm=bpy.data.materials.new('Native radial gold flare');gm.use_nodes=True;n=gm.node_tree.nodes;n.clear();l=gm.node_tree.links
    t=n.new('ShaderNodeTexCoord');dist=n.new('ShaderNodeVectorMath');dist.operation='LENGTH';l.new(t.outputs['Object'],dist.inputs[0])
    divide=n.new('ShaderNodeMath');divide.operation='DIVIDE';divide.inputs[1].default_value=105;l.new(dist.outputs['Value'],divide.inputs[0])
    inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;inv.use_clamp=True;l.new(divide.outputs[0],inv.inputs[1])
    power=n.new('ShaderNodeMath');power.operation='POWER';power.inputs[1].default_value=2.4;l.new(inv.outputs[0],power.inputs[0])
    emit=n.new('ShaderNodeEmission');emit.inputs[0].default_value=rgba('#fff2b1');emit.inputs[1].default_value=1
    transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');o=n.new('ShaderNodeOutputMaterial')
    l.new(power.outputs[0],mix.inputs[0]);l.new(transparent.outputs[0],mix.inputs[1]);l.new(emit.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],o.inputs[0]);glow.data.materials.append(gm)
    bpy.context.view_layer.update()
    for i,angle in enumerate([.2,1.1,1.7,2.5]):
        dx,dy=math.cos(angle)*128,math.sin(angle)*128
        obj=path(f'Flare tapered spike {i}',[(656-dx,330-dy),(660,326),(656+dx,330+dy),(652,334)],9.1,'#fffce3',smooth=False)
        obj.parent=flare;obj.matrix_parent_inverse=flare.matrix_world.inverted()
    core=ellipse('Gold star core',656,330,11,10,9.2,'#fffce9');core.parent=flare;core.matrix_parent_inverse=flare.matrix_world.inverted()
    # Native transforms are limited to this exact shot. Facial mouth action and
    # arm deformation are stored separately rather than moving a raster image.
    for f,dx in [(62,0),(72,-9),(82,-10),(91,-8)]:
        head.location=(dx,0,0);head.keyframe_insert(data_path='location',frame=f+1)
    for f,dx,angle in [(62,0,0),(72,6,.012),(82,27,.022),(91,31,.028)]:
        grip.location=(dx,-3*(f-62)/29,0);grip.rotation_euler.z=angle;grip.keyframe_insert(data_path='location',frame=f+1);grip.keyframe_insert(data_path='rotation_euler',frame=f+1)
    # Scale mouth about its centre using a parent inverse, preserving head motion.
    mouth.location=(312,H-320,0)
    for obj in list(mouth.children):obj.matrix_parent_inverse=mouth.matrix_basis.inverted()
    mouth_poses=[(62,1.05),(72,1),(82,.68),(91,.79)] if vector_face else [(62,1),(72,.95),(82,.65),(91,.75)]
    for f,ys in mouth_poses:mouth.scale=(1,ys,1);mouth.keyframe_insert(data_path='scale',frame=f+1)
    for f,s in [(62,.001),(68,.001),(70,.65),(72,1),(74,.55),(77,.001),(91,.001)]:
        flare.scale=(s,s,s);flare.keyframe_insert(data_path='scale',frame=f+1)
    linear_actions();scene.frame_start=63;scene.frame_end=92;scene.frame_set(frame+1)
    scene['source_sha256']='5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04'
    scene['source_range_exclusive']=[62,92];scene['visual_approved']=False
    scene['authorship']='Independent source-camera-specific native cel geometry. No file image datablocks.'
    scene['face_vector_trace_enabled']=vector_face
    scene.render.filepath=str(Path(output).resolve());Path(output).parent.mkdir(parents=True,exist_ok=True)
    if blend:Path(blend).parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(Path(blend).resolve()))
    if do_render:bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--frame',type=int,required=True);p.add_argument('--output',required=True)
    p.add_argument('--blend');p.add_argument('--resolution',default='1920x1080');p.add_argument('--samples',type=int,default=16)
    p.add_argument('--vector-face',action='store_true',default=True);p.add_argument('--manual-face',action='store_false',dest='vector_face')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert 62<=a.frame<92
    build(a.frame,a.output,a.blend,tuple(map(int,a.resolution.split('x'))),a.samples,vector_face=a.vector_face)
