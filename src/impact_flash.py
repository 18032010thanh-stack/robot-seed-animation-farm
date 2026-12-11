"""Native three-frame impact graphic [192,195), drawn from the raw reference.

This shot is intentionally graphic in the reference. Curves, ellipses, rays and
animated emission colours recreate the two dark frames and the inverted third.
No reference image is embedded, projected or used as a texture.
"""
import argparse,importlib.util,math,sys
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('independent_art',HERE/'lifter_closeup.py')
art=importlib.util.module_from_spec(sp);sp.loader.exec_module(art)

def animated_colour(obj, name, dark, light):
    mat=obj.data.materials[0].copy();mat.name=name;obj.data.materials[0]=mat
    node=next(n for n in mat.node_tree.nodes if n.type=='EMISSION')
    for f,col in [(193,dark),(194,dark),(195,light)]:
        node.inputs[0].default_value=art.rgba(col)
        node.inputs[0].keyframe_insert(data_path='default_value',frame=f)
    return obj

def region(name,pts,z,dark,light,smooth=False,outline=None,width=1):
    o=art.path(name,pts,z,dark,outline,width,smooth)
    animated_colour(o,name+' polarity',dark,light)
    return o

def ray(name,pts,z=1):
    return region(name,pts,z,'#f0e7c6','#2b2e43')

def build(frame,output,blend=None,resolution=(1920,1080),samples=16):
    if not 192<=frame<195:raise ValueError('Impact flash covers only [192,195).')
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.cycles.samples=samples;scene.cycles.use_denoising=False;scene.cycles.seed=192
    scene.cycles.max_bounces=1;scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.render.resolution_x,scene.render.resolution_y=resolution;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.fps=30;scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    camera=bpy.data.objects.new('Fixed impact camera',bpy.data.cameras.new('Fixed impact camera'))
    bpy.context.collection.objects.link(camera);camera.location=(480,270,1200);camera.data.type='ORTHO'
    camera.data.ortho_scale=960;camera.data.clip_end=1800;scene.camera=camera
    region('Background polarity',[(-2,-2),(962,-2),(962,542),(-2,542)],0,'#1b202f','#d0c5aa')
    region('Upper right black wedge',[(686,287),(795,-4),(960,-4),(960,176),(866,207)],.1,'#0e151d','#e0d8bb')
    region('Upper right long shard',[(692,308),(884,151),(960,128),(960,244)],.15,'#111723','#e1d8b8')
    region('Muted horizontal shard',[(700,317),(900,233),(960,239),(960,314)],.2,'#30364c','#b2a78c')
    region('Lower left muted shard',[(630,341),(580,369),(557,409),(394,436),(410,416)],.2,'#30374e','#b6ab90')
    region('Lower right dark field',[(689,334),(960,416),(960,542),(806,542)],.2,'#0e141e','#ddd5b9')
    # The broad broken rays follow the inspected impact frame, not a generic
    # regularly spaced sunburst. Their tips and gaps are authored independently.
    rays=[
      [(654,306),(596,244),(552,178),(528,143),(541,155),(587,217),(624,263)],
      [(649,304),(545,251),(525,233),(459,218),(480,229),(547,263),(612,295)],
      [(650,309),(555,275),(546,271),(540,274),(496,265),(493,260),(460,255),(461,259),(571,294)],
      [(630,308),(521,291),(514,287),(493,287),(490,284),(468,282),(467,286),(581,308)],
      [(642,324),(505,333),(477,337),(482,341),(576,334)],
      [(649,326),(506,353),(480,352),(458,361),(576,341)],
      [(652,331),(575,366),(538,405),(533,411),(539,409),(587,373),(635,348)],
      [(658,337),(620,396),(604,429),(601,445),(572,500),(546,540),(562,540),(592,489),(611,445)],
      [(671,341),(677,399),(698,475),(704,498),(716,540),(731,540),(715,492),(707,467)],
      [(685,336),(733,382),(750,407),(771,428),(800,469),(822,492),(849,540),(875,540),(834,484),(795,443)],
      [(688,333),(744,366),(786,388),(846,428),(892,468),(960,499),(960,485),(898,457),(839,415),(758,369)],
      [(691,330),(766,351),(840,374),(894,400),(960,426),(960,412),(900,390),(830,363)],
      [(695,324),(960,334),(960,315),(770,313)],
      [(699,311),(747,294),(750,285),(829,254),(860,239),(887,237),(886,223),(935,199),(960,193),(960,170),(897,198),(816,240),(744,278)],
      [(704,299),(799,214),(822,191),(829,188),(830,179),(892,125),(960,66),(960,54),(886,119),(816,177)],
      [(692,299),(737,215),(767,160),(780,140),(778,132),(795,100),(836,-4),(824,-4),(782,94),(767,126),(759,154),(728,214)],
      [(683,299),(704,180),(714,146),(717,143),(720,116),(745,8),(750,-4),(739,-4),(712,105),(703,145)],
      [(667,299),(662,216),(655,154),(646,83),(648,117),(651,180)],
    ]
    for i,p in enumerate(rays):ray(f'Irregular broad impact ray {i:02}',p)
    fine=[((594,-10),(650,264)),((602,-8),(652,260)),((620,3),(650,202)),((654,-4),(669,253)),((670,21),(674,242)),((695,-4),(682,251)),((726,-4),(691,240)),((770,-4),(705,213)),((790,-4),(713,215)),((865,-4),(730,217)),((870,9),(744,235)),((960,95),(742,269)),((960,137),(790,256)),((960,170),(746,287)),((367,70),(597,272)),((390,99),(620,292)),((345,145),(597,293)),((339,207),(615,312)),((286,377),(590,340)),((326,381),(618,334)),((458,529),(605,369)),((485,517),(629,354)),((524,540),(630,380)),((608,540),(655,355)),((741,540),(690,363)),((885,540),(721,367)),((925,540),(721,356)),((960,461),(739,362))]
    for i,(end,start) in enumerate(fine):
        o=art.line(f'Fine radiating streak {i:02}',[end,start],1.1,'#f0e7c6',.25,False)
        animated_colour(o,f'Fine streak {i} polarity','#f0e7c6','#383b49')
    for i,(x,y,rx,ry) in enumerate([(743,40,2.5,8),(623,135,2,7),(543,151,1.6,3),(459,170,4.5,2),(406,182,3,1.6),(417,145,3,1.1)]):
        o=art.ellipse(f'Flying fleck {i}',x,y,rx,ry,1.2,'#f0e7c6');animated_colour(o,f'Fleck {i} polarity','#f0e7c6','#303446')
    # Left bodybuilder silhouette with the original clipped hair and profile.
    silhouette=[(75,540),(70,516),(75,503),(66,487),(66,466),(72,433),(84,390),(90,353),(91,273),(91,258),(87,238),(93,216),(109,200),(135,192),(171,159),(182,140),(186,122),(195,122),(190,93),(190,74),(193,52),(199,40),(209,43),(215,41),(225,44),(238,44),(243,46),(248,45),(258,50),(268,49),(274,53),(286,53),(297,57),(300,64),(298,87),(302,117),(308,134),(307,141),(296,144),(293,164),(288,178),(265,181),(265,196),(294,210),(329,234),(357,256),(394,259),(420,270),(452,283),(466,299),(470,317),(475,327),(470,335),(447,338),(432,336),(428,329),(381,328),(377,338),(365,341),(343,340),(334,336),(332,330),(272,330),(268,360),(268,392),(262,413),(252,432),(236,476),(248,487),(264,500),(260,512),(281,540)]
    region('Bodybuilder silhouette',silhouette,3,'#081118','#2b2e42',False,'#f0e7c6',.65)
    # Most silhouette outline vanishes into the light background at inversion.
    animated_colour(bpy.data.objects['Bodybuilder silhouette ink'],'Silhouette edge polarity','#f0e7c6','#2b2e42')
    # The right character and curl stay cream across all three source frames.
    art.path('Hero neck and body',[(638,320),(691,321),(711,338),(730,367),(735,394),(733,444),(735,469),(742,474),(745,494),(742,505),(733,508),(736,542),(610,542),(613,510),(600,506),(597,499),(599,476),(608,468),(610,433),(611,402),(615,373),(624,344)],4,'#f0e7c6','#292c3f',.7)
    art.path('Hero circular head',[(671,158),(699,163),(724,180),(742,206),(748,237),(743,268),(728,294),(703,311),(677,318),(645,313),(619,297),(602,273),(593,244),(594,215),(607,188),(626,170),(649,161)],4.1,'#f0e7c6','#292c3f',.7)
    art.path('Forehead curl outer',[(633,161),(631,149),(634,138),(644,133),(654,135),(662,144),(667,159),(655,159),(652,145),(647,141),(640,143),(640,149),(647,151),(648,147),(653,148),(651,156),(641,158)],4.05,'#f0e7c6','#292c3f',.7)
    # The long bar crosses both silhouettes before the break star.
    region('Bar outline left',[(243,285),(667,312),(670,328),(243,307)],5,'#f0e7c6','#f0e7c6')
    region('Bar dark interior',[(247,290),(665,315),(666,323),(247,302)],5.03,'#081118','#2b2e42')
    art.line('Broken right bar horizontal',[(687,318),(827,319)],5.1,'#081118',7,False)
    animated_colour(bpy.data.objects['Broken right bar horizontal'],'Horizontal bar polarity','#081118','#2b2e42')
    art.path('Bent lower bar outline',[(682,322),(731,335),(848,383),(843,396),(727,347),(681,332)],5.1,'#f0e7c6',smooth=False)
    region('Bent lower bar interior',[(687,325),(731,339),(848,387),(845,393),(728,344)],5.13,'#081118','#2b2e42')
    # Four stacked left plates, and tilted concentric right plates.
    for j in reversed(range(4)):
        pts=[(162+j*17+40*math.cos(k*math.tau/96),290+86*math.sin(k*math.tau/96)) for k in range(96)]
        region(f'Left plate {j}',pts,6+(4-j)*.3,'#081118','#2b2e42',False,'#f0e7c6',1.1)
    for rx,ry in [(29,65)]:art.path('Left plate inner ring',[(162+rx*math.cos(k*math.tau/96),290+ry*math.sin(k*math.tau/96)) for k in range(96)],7.5,'#081118','#f0e7c6',1.1,False)
    animated_colour(bpy.data.objects['Left plate inner ring'],'Left ring polarity','#081118','#2b2e42')
    art.ellipse('Left ivory hub',162,290,7.5,17,7.7,'#f0e7c6')
    for j in reversed(range(4)):
        pts=[(911-j*11+36*math.cos(k*math.tau/96)-27*math.sin(k*math.tau/96),412-j*5+68*math.sin(k*math.tau/96)+7*math.cos(k*math.tau/96)) for k in range(96)]
        region(f'Right angled plate {j}',pts,8+(4-j)*.3,'#081118','#2b2e42',False,'#f0e7c6',1.1)
    for r in [.81,.68]:
        pts=[(911+36*r*math.cos(k*math.tau/96)-27*r*math.sin(k*math.tau/96),412+68*r*math.sin(k*math.tau/96)+7*r*math.cos(k*math.tau/96)) for k in range(96)]
        region('Right inner ring '+str(r),pts,9.5+(1-r),'#081118','#2b2e42',False,'#f0e7c6',1)
    art.path('Right ivory hub',[(911+7*math.cos(k*math.tau/64)-4.8*math.sin(k*math.tau/64),412+14*math.sin(k*math.tau/64)+1.5*math.cos(k*math.tau/64)) for k in range(64)],10.1,'#f0e7c6',smooth=False)
    star=[(663,279),(674,308),(685,303),(684,314),(704,319),(684,327),(693,364),(673,337),(650,367),(659,332),(634,331),(657,319),(644,302),(664,312)]
    region('Contact star dark outline',star,12,'#11131c','#2b2e42',False)
    inner=[(666,293),(673,314),(681,310),(679,317),(695,320),(679,325),(686,347),(673,330),(657,350),(664,328),(646,329),(664,320),(654,311),(669,318)]
    region('Contact star cream interior',inner,12.05,'#f0e7c6','#2b2e42',False)
    art.linear_actions()
    for a in bpy.data.actions:
        fc=list(a.fcurves) if hasattr(a,'fcurves') else [f for layer in a.layers for st in layer.strips for bag in st.channelbags for f in bag.fcurves]
        for c in fc:
            for k in c.keyframe_points:k.interpolation='CONSTANT'
    scene.frame_start=193;scene.frame_end=195;scene.frame_set(frame+1)
    scene['source_range_exclusive']=[192,195];scene['visual_approved']=False
    scene['reconstruction']='Native authored curves and material-polarity keys; no image assets.'
    scene.render.filepath=str(Path(output).resolve());Path(output).parent.mkdir(parents=True,exist_ok=True)
    if blend:Path(blend).parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(Path(blend).resolve()))
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--frame',type=int,required=True);p.add_argument('--output',required=True)
    p.add_argument('--blend');p.add_argument('--resolution',default='1920x1080');p.add_argument('--samples',type=int,default=16)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);build(a.frame,a.output,a.blend,tuple(map(int,a.resolution.split('x'))),a.samples)
