"""Independent source-camera artwork and native motion for [92,160).

Uses the new independent closeup's drawing utilities. Face, body poses,
foreground figure, barbell projection and cloth are separately authored here.
"""
import argparse,importlib.util,math,sys
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_lifter_face',ROOT/'lifter_closeup.py')
art=importlib.util.module_from_spec(spec);spec.loader.exec_module(art)
H=540
KEYS=[92,122,152,159]
# Source158/159's continuing shoulder turn must keep the new measured grips
# attached. These are manual visible-contour endpoints, not hidden rig recovery.
LATE_POSES={
 'Wide near arm':[(384,97),(410,96),(437,103),(465,108),(518,115),(555,119),(562,134),(545,142),(513,137),(473,130),(429,129),(389,122)],
 'Wide near arm cel shadow':[(389,105),(410,106),(438,115),(465,119),(515,129),(550,133),(544,140),(511,134),(468,127),(426,122)],
 'Far arm raised forearm':[(479,115),(520,133),(574,132),(628,93),(643,96),(613,125),(583,150),(535,147)],
 'Far forearm cool shadow':[(522,137),(575,139),(607,118),(632,97),(638,108),(611,136),(575,148)],
 'Wide gold wrist band':[(528,101),(541,104),(539,123),(529,127),(524,120)],
 'Wide gold wrist sun plane':[(528,103),(532,105),(530,122),(525,119)],
 'Far gold wrist band':[(614,109),(620,101),(629,108),(625,120),(618,123)],
}


def sampled(points,closed=True,steps=7):
    out=[];N=len(points);count=N if closed else N-1
    for i in range(count):
        p0=points[(i-1)%N] if closed or i else points[0]
        p1=points[i];p2=points[(i+1)%N];p3=points[(i+2)%N] if closed or i+2<N else points[-1]
        for k in range(steps):
            t=k/steps;t2=t*t;t3=t2*t
            out.append(tuple(.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in range(2)))
    if not closed:out.append(points[-1])
    return out

def morph(name,poses,z,col,outline=art.INK,width=1.2,closed=True,smooth=True,times=None,exposure=0):
    keys=KEYS if times is None else times
    if times is None and len(poses)==3:
        last=LATE_POSES.get(name,poses[-1])
        if name.startswith('Arm chalk fleck'):last=[(x-30,y-11) for x,y in poses[-1]]
        if name in ('Wide blue singlet torso','Torso blue highlight','Side pale singlet stripe','Shoulder back exposed skin'):
            last=[(x-max(0,(230-y)/140)*13,y) for x,y in poses[-1]]
        keys=[92,122,152,158,159]
        poses=poses+[last,last]
    assert len(poses)==len(keys) and len(set(map(len,poses)))==1,name
    if exposure:
        original_keys=list(keys);original_poses=poses
        keys=list(range(original_keys[0],original_keys[-1],exposure))+[original_keys[-1]]
        poses=[]
        for f in keys:
            j=max(0,min(len(original_keys)-2,next((i-1 for i,x in enumerate(original_keys) if x>f),len(original_keys)-2)))
            t=(f-original_keys[j])/max(1,original_keys[j+1]-original_keys[j])
            poses.append([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(original_poses[j],original_poses[j+1])])
    allpoints=[sampled(p,closed) if smooth else p for p in poses]
    o=art.path(name,allpoints[0],z,col,outline,width,False,closed)
    targets=[o]
    if outline:targets.append(bpy.data.objects[name+' ink'])
    for obj in targets:
        obj.shape_key_add(name='Basis source92')
        if exposure:obj.data.shape_keys['paired_source_exposures']=True
        for idx,(f,points) in enumerate(zip(keys,allpoints)):
            key=obj.shape_key_add(name=f'Authored source pose {f}')
            for p,(x,y) in zip(key.data,points):p.co=(x,H-y,0)
            if idx:key.value=0;key.keyframe_insert(data_path='value',frame=keys[idx-1]+1)
            key.value=1;key.keyframe_insert(data_path='value',frame=f+1)
            if idx<len(keys)-1:key.value=0;key.keyframe_insert(data_path='value',frame=keys[idx+1]+1)
    return o

def elposes(centres,radii,offset=(0,0),n=72):
    return [[(c[0]+offset[0]+r[0]*math.cos(i*math.tau/n)+r[2]*math.sin(i*math.tau/n),c[1]+offset[1]+r[1]*math.sin(i*math.tau/n)) for i in range(n)] for c,r in zip(centres,radii)]

def build_profile_head():
    """Source-visible three-quarter face, separately drawn for the wider camera."""
    head=art.empty('Wide source three-quarter face')
    def p(name,pts,z,c,stroke=None,w=.6,smooth=True):return art.path(name,pts,z,c,stroke,w,smooth,parent=head)
    def l(name,pts,z,c=art.INK,w=.4):return art.line(name,pts,z,c,w,parent=head)
    p('Wide neck skin',[(414,86),(437,90),(438,107),(447,117),(420,121),(404,110)],4.12,'#df9d76',art.INK)
    p('Wide neck lower shade',[(413,91),(421,98),(434,99),(434,110),(439,114),(414,111),(407,106)],4.14,'#9f6456')
    p('Wide face contour',[(412,70),(414,59),(424,54),(437,56),(447,62),(451,73),(450,82),(453,88),(451,98),(442,104),(426,104),(417,98),(411,86)],5,'#e1a179',art.INK,.7)
    p('Wide temple cool shade',[(413,67),(424,66),(428,75),(426,80),(420,85),(418,94),(414,91),(411,84)],5.03,'#9e6254')
    p('Wide hair outline',[(409,78),(410,65),(415,54),(419,50),(424,53),(431,53),(437,56),(443,57),(447,60),(450,61),(452,68),(450,76),(446,65),(438,62),(434,64),(428,62),(422,65),(419,73),(417,82),(412,83)],5.1,'#9d472c',art.INK,.7,False)
    p('Wide auburn hair shadow',[(411,77),(412,64),(420,55),(427,57),(434,60),(438,63),(430,63),(422,66),(420,74),(416,82)],5.13,'#6b2c23')
    p('Wide hair clipped sunlight',[(416,54),(420,51),(425,54),(432,55),(439,58),(446,60),(450,65),(442,62),(434,59),(428,59),(421,56)],5.16,'#d28b5c',smooth=False)
    p('Wide beard profile',[(415,82),(420,85),(425,88),(432,91),(441,91),(448,88),(451,88),(451,98),(444,104),(433,106),(422,103),(416,98),(413,90)],5.3,'#6b2b23',art.INK,.55)
    p('Wide beard sun edge',[(442,94),(449,91),(450,98),(444,104),(435,105),(440,102)],5.33,'#a04d32')
    p('Wide left ear',[(410,77),(415,77),(417,82),(415,88),(411,88),(408,83)],5.4,'#ca8c69',art.INK,.5)
    l('Wide ear helix',[(411,79),(413,79),(413,84)],5.43,'#8d514a',.35)
    p('Wide high cheek light',[(435,74),(444,74),(447,78),(446,82),(439,82),(434,80)],5.35,'#e8ab7b')
    p('Wide near brow',[(427,68),(432,67),(437,70),(437,72),(432,70),(427,71)],5.4,'#70372c',w=.35,smooth=False)
    p('Wide far brow',[(441,71),(446,72),(448,74),(443,73)],5.4,'#71352b',smooth=False)
    p('Wide near eye',[(426,74),(431,72),(435,74),(431,75)],5.5,'#e7dcc7',art.INK,.35)
    p('Wide far eye',[(441,76),(445,75),(447,76),(444,77)],5.5,'#e4d9c3',art.INK,.3)
    art.ellipse('Wide near dark iris',432,73.9,1.05,1,5.53,'#233c45',parent=head)
    art.ellipse('Wide far dark iris',445,76,0.8,.85,5.53,'#233c45',parent=head)
    l('Wide nose profile',[(440,74),(440,78),(444,81),(449,82),(448,84),(441,84)],5.6,'#985e4b',.45)
    p('Wide moustache',[(436,84),(441,83),(446,84),(450,86),(448,89),(443,87),(439,88),(434,88)],5.65,'#743327',smooth=False)
    p('Wide grinning mouth',[(433,89),(439,87),(448,89),(448,93),(443,96),(436,94)],5.7,'#211c25',art.INK,.3)
    p('Wide teeth top',[(435,89),(440,88),(446,89),(447,91),(442,92),(437,91)],5.73,'#eee3ca',smooth=False)
    p('Wide lower teeth',[(437,93),(442,94),(446,93),(443,95)],5.73,'#cbbda3',smooth=False)
    l('Wide cheek crease',[(430,81),(434,83),(433,86)],5.72,'#8f594d',.35)
    for f,dx,dy,s in [(92,-15,29,.91),(122,0,0,1),(152,64,-30,1.18),(154,57,-33,1.18),(156,46,-36,1.18),(158,28,-36,1.18),(159,28,-36,1.18)]:
        head.location=(436+dx-436*s,540-(79+dy)-(540-79)*s,0);head.scale=(s,s,1)
        for attr in ('location','scale'):head.keyframe_insert(data_path=attr,frame=f+1)
    return head

def build(frame,output,blend=None,resolution=(1920,1080),samples=16):
    art.build(62,output,None,resolution,samples,do_render=False,vector_face=False)
    scene=bpy.context.scene;keep={scene.camera}
    for obj in list(scene.objects):
        if obj not in keep:bpy.data.objects.remove(obj,do_unlink=True)
    env_path=ROOT/'stadium/build_environment.py'
    if not env_path.is_file():
        raise FileNotFoundError('The authored stadium environment is required: '+str(env_path))
    sp=importlib.util.spec_from_file_location('independent_stadium_environment',env_path);env=importlib.util.module_from_spec(sp);sp.loader.exec_module(env)
    environment_root=env.build_environment()
    env.apply_source_motion(environment_root)
    build_profile_head()
    # Body posture changes from a side swing to a frontal barbell hold.
    torso=[[(400,122),(423,121),(447,148),(460,177),(461,213),(440,228),(399,217),(383,187),(387,151)],
           [(408,100),(434,107),(458,130),(470,165),(462,196),(440,214),(399,201),(386,174),(392,132)],
           [(446,89),(479,91),(517,117),(526,169),(516,201),(477,218),(420,209),(415,167),(420,112)]]
    morph('Wide blue singlet torso',torso,4,'#23458d',width=1.7)
    morph('Torso blue highlight',[
        [(441,158),(454,175),(456,211),(444,219),(420,214),(424,198),(432,188),(438,175)],
        [(448,135),(465,161),(460,193),(447,201),(416,198),(421,180),(431,168),(440,155)],
        [(495,120),(518,140),(518,194),(494,201),(433,201),(436,177),(461,151),(483,136)]],4.03,'#2e5aa2',None)
    morph('Side pale singlet stripe',[
        [(439,172),(439,186),(427,203),(426,216),(415,214),(417,200),(426,188)],
        [(447,151),(444,170),(430,187),(429,200),(417,199),(420,182),(432,166)],
        [(469,126),(470,145),(456,171),(450,196),(440,196),(442,174),(453,148)]],4.05,'#a6b8c2',None)
    morph('Shoulder back exposed skin',[
        [(400,123),(412,123),(433,137),(455,159),(453,179),(431,186),(404,175),(397,153)],
        [(408,103),(425,109),(445,122),(465,144),(462,161),(438,167),(410,157),(401,134)],
        [(446,90),(469,94),(492,108),(511,126),(503,143),(475,150),(427,143),(418,115)]],4.08,'#a26958',width=1)
    # Far arm is behind the nearer horizontal arm and hands.
    morph('Far arm raised forearm',[
        [(419,150),(445,142),(469,134),(487,139),(487,152),(468,165),(445,179),(426,173)],
        [(433,128),(459,121),(487,116),(512,126),(508,141),(482,149),(457,159),(439,151)],
        [(498,125),(534,145),(579,163),(646,124),(663,128),(618,169),(581,183),(537,173)]],6.2,'#dfa277',width=1.5)
    morph('Far forearm cool shadow',[
        [(440,151),(464,141),(480,142),(477,153),(462,164),(447,173),(438,166)],
        [(455,129),(481,122),(503,127),(497,139),(479,149),(459,155),(447,146)],
        [(538,148),(577,163),(614,147),(649,125),(650,139),(613,168),(577,177)]],6.23,'#9e6f6b',None)
    # Belt, shorts and their changing folds.
    morph('Broad brown lifting belt',[
        [(398,216),(428,215),(459,219),(466,231),(464,244),(429,239),(393,239)],
        [(395,197),(424,194),(455,198),(465,210),(464,223),(428,217),(387,217)],
        [(420,202),(451,199),(484,201),(515,208),(516,225),(475,226),(419,226)]],5,'#67452c',width=1.2)
    morph('Belt upper dark edge',[
        [(398,216),(429,215),(457,219),(460,224),(425,221),(395,224)],
        [(395,197),(425,194),(453,198),(458,204),(424,201),(392,205)],
        [(420,202),(449,199),(484,201),(511,207),(482,210),(421,211)]],5.03,'#493226',None)
    morph('Navy shorts',[
        [(394,237),(430,237),(463,243),(468,278),(472,309),(452,314),(425,303),(401,306),(381,296),(380,274)],
        [(391,216),(426,214),(460,222),(466,254),(472,291),(451,298),(425,282),(406,285),(379,275),(378,250)],
        [(420,225),(454,224),(487,229),(516,226),(525,269),(529,310),(503,317),(466,307),(434,280),(411,277)]],5.1,'#173d82',width=1.7)
    morph('Shorts brighter fabric planes',[
        [(395,242),(423,240),(450,248),(454,270),(447,295),(427,294),(411,279),(394,274)],
        [(391,222),(422,219),(450,229),(455,251),(448,277),(431,274),(411,259),(390,255)],
        [(424,231),(452,232),(476,242),(509,239),(516,258),(486,269),(454,254),(417,259)]],5.13,'#28529b',None)
    morph('Shorts lower cream hem',[
        [(381,291),(389,274),(406,272),(420,279),(427,300),(451,309),(470,306),(470,311),(451,315),(425,306),(416,283),(404,276),(391,278),(385,295)],
        [(380,270),(388,249),(405,244),(421,253),(427,279),(450,291),(470,288),(470,293),(451,297),(425,285),(415,256),(404,249),(392,253),(384,274)],
        [(414,271),(420,249),(439,242),(456,252),(465,301),(501,311),(526,305),(528,311),(502,317),(461,307),(451,258),(439,247),(425,253),(419,275)]],5.32,'#d0c4a4',None,smooth=True)
    # Far leg and shoe, then near thigh/calf and shoe.
    morph('Far leg skin',[
        [(429,306),(451,309),(465,308),(466,339),(461,371),(451,416),(429,416),(429,394),(436,359),(433,331)],
        [(428,280),(449,291),(467,294),(469,325),(459,356),(449,395),(429,397),(429,374),(437,341),(431,311)],
        [(476,309),(503,316),(521,309),(525,341),(512,362),(500,383),(482,381),(480,357),(489,341),(483,326)]],3.3,'#d99d77',width=1.4)
    morph('Far leg dark muscle',[
        [(450,315),(464,312),(464,338),(457,369),(449,404),(438,405),(441,375),(447,348)],
        [(450,298),(465,298),(465,326),(457,354),(447,387),(436,389),(439,360),(446,333)],
        [(505,320),(520,314),(522,339),(509,357),(498,376),(488,375),(493,351),(504,338)]],3.33,'#9f6d5d',None)
    morph('Far white sock',[
        [(429,406),(451,408),(451,425),(461,435),(434,439),(422,429)],
        [(429,389),(450,390),(451,404),(460,417),(434,418),(422,409)],
        [(482,372),(501,372),(504,391),(511,410),(490,415),(476,395)]],3.4,'#e6e1ca',width=1)
    morph('Far white shoe',[
        [(426,424),(442,427),(453,433),(474,439),(481,445),(474,450),(421,449),(414,444)],
        [(426,404),(442,409),(455,415),(476,419),(484,425),(479,430),(421,427),(416,421)],
        [(480,388),(492,388),(500,401),(506,416),(506,424),(492,426),(479,413),(474,401)]],3.45,'#e9e9db',width=1.5)
    morph('Near thigh and calf',[
        [(392,278),(409,278),(428,288),(429,311),(418,335),(406,359),(393,393),(381,412),(360,405),(369,380),(375,346),(382,319)],
        [(393,247),(410,249),(428,262),(429,284),(417,309),(405,332),(398,358),(388,375),(368,369),(375,345),(379,315),(384,286)],
        [(426,250),(445,248),(465,262),(470,286),(457,313),(450,340),(442,370),(431,394),(410,390),(412,361),(415,324),(417,288)]],5.25,'#e5ab7e',width=.8)
    morph('Near leg muscle shade',[
        [(392,284),(400,281),(409,293),(404,323),(392,349),(386,377),(377,401),(362,401),(371,378),(376,344),(382,320)],
        [(393,254),(402,251),(411,266),(405,294),(393,320),(389,346),(382,366),(370,365),(377,344),(381,316),(384,288)],
        [(426,255),(434,251),(444,265),(437,294),(430,323),(428,354),(423,384),(412,385),(416,358),(418,325),(420,288)]],5.28,'#a16f5e',None)
    morph('Near knee tendon',[
        [(407,309),(410,327),(418,332),(422,323)],
        [(408,282),(411,300),(420,301),(424,288)],
        [(449,282),(448,301),(457,303),(464,288)]],5.3,'#b57b5c',None,closed=False,width=.5)
    morph('Near sock',[
        [(361,397),(382,403),(384,418),(370,426),(350,419)],
        [(368,352),(392,359),(389,374),(378,383),(356,375)],
        [(411,384),(434,389),(432,407),(420,416),(399,406)]],5.35,'#eee9d8',width=.9)
    morph('Near shoe',[
        [(351,413),(368,416),(381,430),(393,441),(393,449),(365,453),(341,445),(338,437)],
        [(357,372),(376,375),(392,387),(419,393),(421,400),(404,405),(361,405),(352,395)],
        [(401,404),(420,410),(433,425),(452,433),(455,441),(435,445),(407,439),(395,430)]],5.4,'#eeead8',width=1.5)
    morph('Near shoe navy panels',[
        [(350,421),(360,419),(366,425),(353,436),(347,439),(347,434)],
        [(360,378),(369,379),(374,383),(362,395),(356,397),(356,391)],
        [(405,411),(415,413),(419,418),(409,430),(402,431),(400,424)]],5.43,'#596c9e',None)

    # Measured screen-space rigid-bar repair. Hidden hubs at132/134/146+
    # are drafting continuations, not observations of hidden source geometry.
    bar_times=[92,122,132,134,136,138,140,146,152,154,156,158,159]
    near=[(527,184),(555,157),(555,156),(552,156),(551,155),(548,154),(543,153),(515,158),(485,166),(475,167),(474,169),(467,169),(467,169)]
    far=[(469,105),(516,115),(559,135),(588,135),(601,139),(630,140),(662,141),(771,126),(820,75),(820,58),(820,32),(820,7),(820,7)]
    radii=[(43,43,4),(48,50,2),(52,54,0),(52,54,1),(51,55,0),(50,55,0),(49,56,0),(40,57,-2),(16,53,-9),(2,53,-11),(11,51,-10),(22,50,-12),(22,50,-12)]
    depths=[(-2,-1),(2,-1),(2,-.7),(2,-.7),(2.4,-.6),(2.8,-.4),(3.2,-.2),(6,-.4),(10,-.8),(12,-2),(11,-2.7),(11,-3),(11,-3)]
    def bm(name,poses,z,col,outline=art.INK,width=.7,closed=True):
        return morph(name,poses,z,col,outline,width,closed,False,times=bar_times,exposure=2)
    for j in range(5):
        centres=[(x+j*d[0],y+j*d[1]) for (x,y),d in zip(near,depths)]
        face=bm(f'Near plate stack {j}',elposes(centres,radii),7.55-j*.14,'#4b4b64')
        rr=[(x*.94,y*.95,s*.94) for x,y,s in radii]
        edge=bm(f'Near plate thin bright edge {j}',elposes(centres,rr),7.57-j*.14,'#a7a5a8',None,.5,False)
        # Source152 presents the left face; after the edge-on154 exposure,
        # source156 exposes the opposite end of the same five-disk stack.
        objects=[face,bpy.data.objects[f'Near plate stack {j} ink'],edge]
        for ob in objects:
            old=ob.location.z
            for f,dz in [(92,0),(155,0),(156,(2*j-4)*1.4),(159,(2*j-4)*1.4)]:
                ob.location.z=old+dz;ob.keyframe_insert(data_path='location',frame=f+1)
    visible_front=[(c[0]+(4*d[0] if f>=156 else 0),c[1]+(4*d[1] if f>=156 else 0)) for f,c,d in zip(bar_times,near,depths)]
    for i,size in enumerate([.77,.63,.27]):
        rr=[(x*size,y*size,s*size) for x,y,s in radii]
        bm(f'Front disc recess {i}',elposes(visible_front,rr),7.65+i*.08,'#3d3e57',width=.45)
    far_radii=[(27,28,0),(26,26,0),(27,28,0),(28,28,0),(29,29,0),(30,30,0),(32,32,0),(34,35,0),(23,36,0),(18,36,0),(15,36,0),(12,36,0),(12,36,0)]
    bm('Bar far plate',elposes(far,far_radii),6.5,'#45465d',width=1.3)
    bm('Far plate lit ring',elposes(far,[(x-3,y-3,s) for x,y,s in far_radii]),6.52,'#656477','#c1baa2',.7)
    shaft=[]
    for f,a,b in zip(bar_times,visible_front,far):
        dx=b[0]-a[0];dy=b[1]-a[1];length=max(1,math.hypot(dx,dy));nx=-dy/length*2.5;ny=dx/length*2.5
        # Consistent far-first / near-last vertex correspondence prevents
        # the twisted quad observed in R04's122→152 interpolation.
        shaft.append([(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny),(a[0]+nx,a[1]+ny)])
    bm('Shaft diagonal to frontal',shaft,7.95,'#b8b8c3',width=.8)
    # Near horizontal shoulder, forearm and measured gripping hand.
    armposes=[[(400,114),(414,112),(434,121),(468,141),(501,149),(509,159),(503,170),(488,175),(464,168),(432,154),(411,148),(400,138)],
              [(411,94),(427,94),(453,109),(481,124),(514,132),(523,144),(512,155),(497,155),(473,146),(444,131),(423,125),(413,113)],
              [(411,86),(437,86),(463,96),(492,105),(547,122),(588,132),(592,149),(574,157),(535,148),(492,131),(449,126),(417,112)]]
    morph('Wide near arm',armposes,8,'#dea077',width=.8)
    shadowposes=[[(402,122),(419,121),(438,132),(463,145),(488,155),(495,166),(483,167),(460,157),(436,148),(415,142)],
                 [(414,102),(431,103),(454,116),(478,131),(505,140),(509,150),(494,148),(471,138),(448,127),(425,119)],
                 [(414,94),(436,99),(461,109),(489,116),(536,135),(580,142),(574,153),(534,145),(486,129),(443,119)]]
    morph('Wide near arm cel shadow',shadowposes,8.03,'#b17b68',None)
    for j,(px,py,rx) in enumerate([(476,132,1.2),(485,137,1),(493,141,.7),(503,144,1.2),(507,139,.6),(483,127,.5),(496,135,.7),(513,145,.6),(470,129,.7)]):
        centres=[(px-13,py+20),(px,py),(px+72,py+2)]
        morph(f'Arm chalk fleck {j}',elposes(centres,[(rx,rx*.8,0)]*3,n=12),8.07,'#eddbc7',None,smooth=False)
    morph('Wide gold wrist band',[
        [(478,140),(486,142),(485,151),(480,152),(476,147)],
        [(505,124),(514,127),(514,136),(509,138),(503,133)],
        [(558,111),(571,115),(568,133),(558,137),(552,130)]],8.12,'#bd8a2d',art.INK,.45)
    morph('Wide gold wrist sun plane',[
        [(478,141),(481,142),(481,149),(479,147)],
        [(505,126),(508,127),(508,134),(505,132)],
        [(558,113),(562,115),(560,132),(555,129)]],8.14,'#f5d888',None)
    morph('Far gold wrist band',[
        [(477,137),(481,138),(482,142),(480,145),(477,144)],
        [(501,124),(506,124),(507,129),(505,132),(502,131)],
        [(628,140),(634,134),(642,143),(638,153),(631,155)]],8.12,'#c49a34',art.INK,.45)
    grip_near=[(507,158),(533,136),(559,148),(563,147),(570,147),(577,146),(581,146),(589,145),(586,140),(580,137),(570,133),(557,126),(557,126)]
    grip_far=[(482,139),(508,124),(556,148),(559,148),(575,147),(589,146),(603,146),(637,142),(658,126),(657,117),(650,105),(638,93),(638,93)]
    def grip(label,centres,z):
        palm=[[(x-10,y-8),(x-5,y-12),(x+5,y-10),(x+11,y-5),(x+10,y+6),(x+3,y+10),(x-6,y+7)] for x,y in centres]
        bm(label+' palm',palm,z,'#d6cbd1',width=.7)
        for j in range(4):
            poses=[[(x-8+j*4,y-5),(x-5+j*4,y-8),(x-2+j*4,y-4),(x-1+j*4,y+7),(x-4+j*4,y+10),(x-7+j*4,y+5)] for x,y in centres]
            bm(label+f' finger {j}',poses,z+.02+j*.01,'#d4cbd1',width=.65)
        thumb=[[(x-11,y-5),(x-9,y-10),(x-4,y-12),(x+1,y-10),(x+1,y-5),(x-4,y-4),(x-7,y+1)] for x,y in centres]
        bm(label+' thumb',thumb,z+.09,'#e7ded5',width=.55)
    grip('Near grip',grip_near,8.2)
    grip('Far grip',grip_far,8.16)
    # Hide the far grip only in the verified near-face occlusion interval.
    for ob in list(scene.objects):
        if ob.name.startswith('Far grip'):
            for f,hidden in [(92,False),(130,True),(135,True),(136,False),(159,False)]:
                ob.hide_render=hidden;ob.keyframe_insert(data_path='hide_render',frame=f+1)
    # During the late turn the near stack occludes the horizontal forearm.
    for ob in list(scene.objects):
        if ob.name in ('Wide near arm','Wide near arm ink','Wide near arm cel shadow') or ob.name.startswith(('Arm chalk fleck','Wide gold wrist','Far gold wrist')):
            base=ob.location.z
            for f,dz in [(92,0),(130,0),(134,-14),(159,-14)]:
                ob.location.z=base+dz;ob.keyframe_insert(data_path='location',frame=f+1)

    # Cropped foreground weighted character. No inferred off-screen anatomy is
    # presented as a reusable full model; only the source-visible forms exist.
    fg=art.empty('Foreground weighted figure control')
    art.path('Foreground dark shorts',[(825,-80),(1030,-80),(1030,400),(848,400),(830,389),(821,370),(819,270)],15,'#222b4f',art.INK,3,False,parent=fg)
    art.path('Shorts broad cool plane',[(844,-50),(947,-40),(938,360),(889,389),(840,374)],15.03,'#2f3d67',smooth=False,parent=fg)
    art.line('Shorts lower stitched edge',[(827,380),(874,389),(936,386)],15.06,'#131d3e',2,parent=fg)
    art.path('Near white lower leg',[(837,395),(891,401),(895,457),(845,462),(833,435)],15.1,'#d6d0e6',art.INK,2,False,parent=fg)
    art.path('Near calf lavender side',[(880,400),(894,401),(895,455),(881,454)],15.13,'#9b96b6',smooth=False,parent=fg)
    art.path('Far white shin cropped',[(931,399),(974,398),(978,462),(949,472),(936,442)],15.1,'#c1bad8',art.INK,2,False,parent=fg)
    art.path('Massive ankle cuff',[(802,442),(846,435),(906,440),(967,455),(970,531),(918,558),(793,547),(777,528),(780,461)],16,'#343745',art.INK,3,False,parent=fg)
    art.path('Ankle cuff top bevel',[(802,443),(846,438),(905,443),(962,456),(933,464),(875,455),(817,454),(783,466)],16.03,'#54525b',smooth=False,parent=fg)
    art.path('Ankle cuff side plane',[(934,463),(965,457),(965,530),(934,541),(921,533)],16.05,'#272b3a',smooth=False,parent=fg)
    art.path('Cuff clasp base',[(811,477),(872,481),(875,518),(811,515)],16.1,'#85849a',art.INK,2,False,parent=fg)
    art.path('Cuff clasp dark inset',[(820,482),(867,486),(867,511),(820,509)],16.13,'#414457',art.INK,1,False,parent=fg)
    art.ellipse('Cuff clasp bolt',846,498,12,9,16.16,'#b6b5cd',art.INK,1,parent=fg)
    for i,(x,y) in enumerate([(804,468),(891,470),(918,488),(795,510),(902,529),(937,505),(879,521)]):
        art.path(f'Ankle worn chip {i}',[(x,y),(x+4,y-2),(x+7,y+4),(x+2,y+6)],16.18,'#6d6d7c',smooth=False,parent=fg)
    art.path('Left maroon sash',[(788,-40),(834,-30),(802,296),(756,289)],17,'#6c3b57',art.INK,3,False,parent=fg)
    art.path('Sash lighter woven face',[(795,-10),(820,-5),(795,275),(767,273)],17.03,'#935a75',smooth=False,parent=fg)
    art.path('Right maroon sash',[(866,-40),(896,-40),(929,254),(872,265),(850,115)],17,'#7c435e',art.INK,3,False,parent=fg)
    for j in range(3):
        art.line(f'Left sash edge stripe {j}',[(763,279+j*6),(799,283+j*6)],17.06,'#b07b91',1.5,False,parent=fg)
        art.line(f'Right sash edge stripe {j}',[(875,241+j*6),(926,234+j*6)],17.06,'#ae758d',1.4,False,parent=fg)
    art.path('Foreground wrist and hanging palm',[(835,-20),(869,-20),(871,42),(884,77),(891,95),(886,108),(876,112),(868,100),(857,87),(852,95),(867,121),(883,142),(883,154),(875,159),(881,169),(875,177),(862,174),(847,157),(836,139),(832,117),(827,93),(828,64)],18,'#ddd6ec',art.INK,2.3,parent=fg)
    art.path('Hanging fingers lavender plane',[(839,69),(850,63),(855,90),(861,109),(875,130),(879,143),(871,143),(855,127),(846,109)],18.03,'#a69fbe',parent=fg)
    art.line('Hanging index division',[(848,107),(858,127),(876,149)],18.06,art.INK,1.7,parent=fg)
    art.line('Hanging middle division',[(842,126),(856,149),(874,168)],18.06,art.INK,1.6,parent=fg)
    art.path('Upper wrist cuff crop',[(783,-32),(903,-29),(916,4),(883,10),(795,7)],19,'#2e3041',art.INK,3,False,parent=fg)
    for f,x in [(92,0),(122,0),(152,5),(159,5)]:fg.location.x=x;fg.keyframe_insert(data_path='location',frame=f+1)
    # Source-shaped torn cloth, including the separate fourth blue fragment.
    def cloth_poses(points,cx,cy,mid,mids,last=(-7,-6)):
        poses=[]
        for dx,dy,s in [(1080-cx,300-cy,.01),(mid[0]-cx,mid[1]-cy,mids),(0,0,1),(last[0],last[1],1.02)]:
            poses.append([(cx+dx+(x-cx)*s,cy+dy+(y-cy)*s) for x,y in points])
        return poses
    cloth=[('Gold upper torn banner',[(605,194),(628,178),(660,162),(687,157),(713,156),(731,162),(729,188),(718,204),(692,213),(665,224),(635,225),(619,216),(624,210),(608,205),(616,199)],'#efbd51',(670,194),(592,321),.31),
      ('Blue upper torn banner',[(636,234),(653,220),(679,212),(702,196),(727,184),(741,207),(733,225),(716,237),(688,248),(668,257),(657,251),(647,254),(652,244),(635,244),(642,238)],'#2d58a3',(689,225),(702,275),.48),
      ('Gold lower torn banner',[(563,246),(578,247),(590,243),(597,256),(595,276),(589,292),(590,310),(603,326),(591,339),(582,331),(576,339),(568,331),(567,310),(573,285),(570,263)],'#e5ad3a',(582,291),(651,339),.035),
      ('Blue lower torn banner',[(632,281),(653,287),(666,303),(679,310),(694,308),(689,319),(695,326),(682,331),(684,341),(671,334),(660,336),(652,323),(638,312),(624,303)],'#2c559c',(659,312),(713,319),.025)]
    for name,pts,col,centre,mid,s in cloth:
        morph(name,cloth_poses(pts,*centre,mid,s),10,col,art.INK,.75,smooth=False)
    morph('Gold banner dark fold',cloth_poses([(632,206),(654,199),(671,191),(673,214),(652,223),(635,225)],670,194,(592,321),.31),10.03,'#cd932d',None,smooth=False)
    morph('Gold banner pale weave stripe',cloth_poses([(700,157),(710,157),(710,201),(700,208)],670,194,(592,321),.31),10.04,'#f7dc89',None,smooth=False)
    morph('Blue upper white woven band',cloth_poses([(701,197),(709,192),(732,220),(723,229)],689,225,(702,275),.48),10.04,'#d5e5e7',None,smooth=False)
    morph('Blue upper light fold',cloth_poses([(657,221),(676,214),(689,211),(689,247),(670,256)],689,225,(702,275),.48),10.02,'#436daf',None,smooth=False)
    morph('Blue lower pale woven band',cloth_poses([(641,284),(649,287),(639,315),(633,309)],659,312,(713,319),.025),10.04,'#d2dee3',None,smooth=False)
    morph('Gold lower darker fold',cloth_poses([(582,246),(591,244),(596,254),(594,273),(587,294),(581,288)],582,291,(651,339),.035),10.03,'#bf8324',None,smooth=False)
    for name,points,centre,mid,s in [('Upper loose thread',[(729,166),(744,158),(751,164)],(689,225),(702,275),.48),('Lower thread',[(562,247),(557,233)],(582,291),(651,339),.035),('Blue tail loose thread',[(689,314),(702,306),(707,310)],(659,312),(713,319),.025)]:
        morph(name,cloth_poses(points,*centre,mid,s),10.06,'#d7e1c7',None,.4,False,False)
    art.linear_actions()
    for ob in scene.objects:
        shape=getattr(ob.data,'shape_keys',None) if ob.data else None
        action=shape.animation_data.action if shape and shape.animation_data else None
        if action and shape.get('paired_source_exposures'):
            curves=list(action.fcurves) if hasattr(action,'fcurves') else [c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]
            for curve in curves:
                for key in curve.keyframe_points:key.interpolation='CONSTANT'
        if ob.animation_data and ob.animation_data.action and (ob.name.startswith('Near plate') or ob.name.startswith('Far grip')):
            action=ob.animation_data.action
            curves=list(action.fcurves) if hasattr(action,'fcurves') else [c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]
            for curve in curves:
                for key in curve.keyframe_points:key.interpolation='CONSTANT'
    scene.frame_start=93;scene.frame_end=160;scene.frame_set(frame+1)
    scene['source_range_exclusive']=[92,160];scene['visual_approved']=False
    scene['environment_module_present']=env_path.is_file()
    scene['known_limitations']='R06 rigid-bar and grip repair from measured visible landmarks. Hidden hub continuation is inferred. Body, cloth, foreground, contact silhouettes and environment remain unapproved.'
    scene.render.filepath=str(Path(output).resolve());Path(output).parent.mkdir(parents=True,exist_ok=True)
    if blend:Path(blend).parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(Path(blend).resolve()))
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--frame',type=int,required=True);p.add_argument('--output',required=True)
    p.add_argument('--blend');p.add_argument('--resolution',default='1920x1080');p.add_argument('--samples',type=int,default=16)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert 92<=a.frame<160
    build(a.frame,a.output,a.blend,tuple(map(int,a.resolution.split('x'))),a.samples)
