"""Native mirror-room and sepia interlude, source3506..3718.

Native authored view geometry, native reflected actor and aperture clipping,
read-only human-face helper, shared native chamber, no external image inputs.
"""
import argparse,hashlib,json,math,os,sys,time
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parent
for p in [ROOT.parent/'opening_r01',ROOT.parent/'origin_drop_r01',ROOT.parent/'opening_officebreach_r01',ROOT.parent/'origin_carry_r01',ROOT]:sys.path.insert(0,str(p))
from native import Canvas,initialize_scene,new_collection,mix
from support import Draw,keyed,ease,clamp,screen_object,project
from common import A,module,vec_key,native_face,clip_canvas
from figures import front_uniform,back_uniform,temple_arm,sepia_child
from room_views import mirror_quad,actual_background,reflected_set,reflected_counter_front,frame_and_counter,close_background
import clinical
# Frozen helper families each used the historical module name `geometry`.
# Bind the chamber's generic Batch dependency only during that module load.
G=module('immutable_mirror_generic_batch',ROOT.parent/'opening_officebreach_r01/geometry.py')
previous_geometry=sys.modules.get('geometry');sys.modules['geometry']=G
try:R=module('immutable_mirror_chamber_room',ROOT.parent/'origin_carry_r01/room.py')
finally:
    if previous_geometry is None:sys.modules.pop('geometry',None)
    else:sys.modules['geometry']=previous_geometry
Batch=G.Batch

SHOTS=[('PART02_033',3506,3558),('PART02_034',3559,3591),('PART02_035',3592,3632),('PART02_036',3633,3676),('PART02_037',3677,3718)]

def parse_frames(spec):
    fs=[]
    for part in spec.split(','):
        if ':' in part or '-' in part:
            a,b=map(int,part.replace('-',':').split(':'));fs.extend(range(a,b+1))
        else:fs.append(int(part))
    fs=sorted(set(fs));assert fs and min(fs)>=3506 and max(fs)<=3718,'Scope3506..3718';return fs

def glint(d,x,y,size):
    if size<=0:return
    d.path([(x,y-size),(x+size*.075,y-size*.08),(x+size*1.1,y),(x+size*.075,y+size*.08),(x,y+size),(x-size*.075,y+size*.08),(x-size*1.1,y),(x-size*.075,y-size*.08)],(2.6,2.35,1.6,1),None)
    d.path([(x-size*.26,y-size*.26),(x,y-size*.05),(x+size*.26,y-size*.26),(x+size*.05,y),(x+size*.26,y+size*.26),(x,y+size*.05),(x-size*.26,y+size*.26),(x-size*.05,y)],(1.25,1.07,.7,1),None)

def chamber(bg,fg,scene,f):
    camera=scene.camera;R.camera_pose(camera,2738);camera.location.x=560;camera.location.z=60
    camera.data.lens=keyed(f,[(3592,33.75),(3600,34.3),(3615,39.0),(3632,45.6)]);bpy.context.view_layer.update()
    R.build_environment(bg,'rear');floor=bpy.data.objects.get('CARRY_NATIVE_FLOOR');floor.location.x=46
    # Local native dial variant is larger in this source view; frozen room intact.
    b=Batch();x,y,z=465,-1068,234
    b.box((x,y-6,z),(94,6,94),'4A4A3E',.6);R.ring(b,(x,y,z),(0,1,0),43,0,4,'B6B291',96);R.ring(b,(x,y+3,z),(0,1,0),42,38,0,'77765D',96)
    for i in range(32):
        a=i*math.tau/32;b.rod((x+math.cos(a)*34,y+5,z+math.sin(a)*34),(x+math.cos(a)*38,y+5,z+math.sin(a)*38),.5,'595B43',4)
    b.rod((x,y+6,z),(x+22,y+6,z-24),1.2,'464B32',6);R.ring(b,(x,y+7,z),(0,1,0),6,0,1,'888668',32);b.mesh(bg,'MIRROR_SEPIA_NATIVE_DIAL',.06)
    # The source shows a featureless upper-body silhouette in the control window.
    hx,hy=project(camera,(455,-1065,342));c=Canvas('MIRROR_SEPIA_WINDOW_SILHOUETTE',bg,0,0);d=Draw(c,hx,hy,keyed(f,[(3592,1),(3632,1.35)]))
    d.path('M -4 4 Q -8 1 -7 -10 Q -5 -18 1 -18 Q 8 -17 7 -8 L 5 3 L 13 8 L 21 28 L 15 32 L -19 31 L -24 26 L -17 11 Z','0C1111',None)
    d.path('M 3 15 L -5 22 L 2 25 L 8 21 Z','2C3027',None)
    screen_object(c.mesh(),camera,200)
    # Foreground child uses a new unheld pose observed in the sepia shot.
    cx,cy,s,ang=vec_key(f,[(3592,(475,245,1.35,0)),(3600,(474,244,1.36,0)),(3615,(470,230,1.58,-.02)),(3632,(456,215,1.85,-.06))])
    c=Canvas('MIRROR_SEPIA_NATIVE_CHILD',fg,1,.025);sepia_child(Draw(c,cx,cy,s,angle=ang),f);screen_object(c.mesh(),camera,100)
    c=Canvas('MIRROR_SEPIA_NATIVE_CABLES',bg,0,.01);d=Draw(c)
    d.line('M 255 -70 Q 268 84 299 90 Q 357 90 446 -5 M 595 -70 Q 657 39 703 26 Q 748 13 755 -44','222D29',2.3);screen_object(c.mesh(),camera,180)
    c=Canvas('MIRROR_SOURCE_INSET_MATTE',fg,70,0);d=Draw(c);left=keyed(f,[(3592,30),(3600,5),(3607,0)]);bottom=keyed(f,[(3592,30),(3600,15),(3612,0)])
    if left:d.path([(-40,-40),(left,-40),(left,600),(-40,600)],'070710',None)
    if bottom:d.path([(-40,540-bottom),(1000,540-bottom),(1000,600),(-40,600)],'070710',None)
    if c.verts:screen_object(c.mesh(),camera,90)
    return {'source_child_screen':[cx,cy],'native_child_scale':s,'source_inset_matte':[left,bottom]}

def composite(scene,bg,fg,f,glow_at=None):
    while len(scene.view_layers)>1:scene.view_layers.remove(scene.view_layers[-1])
    back=scene.view_layers[0];back.name='MIRROR_NATIVE_SET';front=scene.view_layers.new('MIRROR_NATIVE_ACTORS')
    back.layer_collection.children[fg.name].exclude=True;front.layer_collection.children[bg.name].exclude=True
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear();n=nt.nodes;l=nt.links
    b=n.new('CompositorNodeRLayers');b.layer=back.name;a=n.new('CompositorNodeRLayers');a.layer=front.name
    over=n.new('CompositorNodeAlphaOver');over.inputs[0].default_value=1;l.new(b.outputs['Image'],over.inputs[1]);l.new(a.outputs['Image'],over.inputs[2]);output=over.outputs[0]
    if 3592<=f<=3676:
        bw=n.new('CompositorNodeRGBToBW');l.new(output,bw.inputs[0])
        color=n.new('CompositorNodeMixRGB');color.blend_type='MULTIPLY';color.inputs[0].default_value=1;color.inputs[2].default_value=(1.12,.98,.48,1);l.new(bw.outputs[0],color.inputs[1])
        blend=n.new('CompositorNodeMixRGB');blend.inputs[0].default_value=.87;l.new(output,blend.inputs[1]);l.new(color.outputs[0],blend.inputs[2]);output=blend.outputs[0]
        if f>=3633:
            dim=n.new('CompositorNodeMixRGB');dim.blend_type='MULTIPLY';dim.inputs[0].default_value=1;v=keyed(f,[(3633,.35),(3645,.92),(3676,.88)]);dim.inputs[2].default_value=(v,v,v,1);l.new(output,dim.inputs[1]);output=dim.outputs[0]
    if glow_at:
        x,y,r,strength=glow_at;mask=n.new('CompositorNodeEllipseMask');mask.x=x/960;mask.y=1-y/540;mask.mask_width=2*r/960;mask.mask_height=2*r*.38/960
        blur=n.new('CompositorNodeBlur');blur.filter_type='FAST_GAUSS';blur.size_x=max(1,int(scene.render.resolution_x/960*r*.7));blur.size_y=max(1,int(scene.render.resolution_y/540*r*.35));l.new(mask.outputs[0],blur.inputs[0])
        add=n.new('CompositorNodeMixRGB');add.blend_type='ADD';add.inputs[2].default_value=(strength,strength*.83,strength*.36,1);l.new(blur.outputs[0],add.inputs[0]);l.new(output,add.inputs[1]);output=add.outputs[0]
    warm=keyed(f,[(3506,.18),(3507,.12),(3510,.03),(3513,0),(3558,0),(3559,.04),(3570,0),(3591,0),(3592,0),(3676,0),(3677,.14),(3685,.06),(3697,0),(3718,0)])
    if warm:
        color=n.new('CompositorNodeMixRGB');color.blend_type='MIX';color.inputs[0].default_value=warm;color.inputs[2].default_value=(.96,.59,.27,1);l.new(output,color.inputs[1]);output=color.outputs[0]
    flash=keyed(f,[(3506,0),(3586,0),(3588,.14),(3590,.58),(3591,.82),(3592,0)])
    if flash:
        wash=n.new('CompositorNodeMixRGB');wash.inputs[0].default_value=flash;wash.inputs[2].default_value=(1,.92,.69,1);l.new(output,wash.inputs[1]);output=wash.outputs[0]
    bloom=n.new('CompositorNodeGlare');bloom.glare_type='FOG_GLOW';bloom.quality='MEDIUM';bloom.threshold=1.02;bloom.size=7;l.new(output,bloom.inputs[0]);output=bloom.outputs[0]
    out=n.new('CompositorNodeComposite');l.new(output,out.inputs[0])

def build(f,width,height,samples,threads):
    A.D.MATS={};A.D.BATCH={};A.D.Z=0
    scene=initialize_scene(f,100,samples)
    for datablocks in (bpy.data.curves,bpy.data.actions,bpy.data.materials):
        for block in list(datablocks):
            if block.users==0:datablocks.remove(block)
    scene.frame_start=3506;scene.frame_end=3718;scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.threads=threads
    scene.cycles.transparent_max_bounces=24;scene.cycles.max_bounces=2
    scene['global_source_shot']=next(name for name,a,b in SHOTS if a<=f<=b)
    scene['production_method']='Native authored view meshes and curves, separate actual back and reflected front with native aperture clipping, parallax set contours, shared world-space chamber; no image inputs'
    scene['visible_halo']=False
    bg=new_collection('MIRROR_NATIVE_ENVIRONMENT');fg=new_collection('MIRROR_NATIVE_FOREGROUND');stats={};glow_at=None
    if f<=3558:
        c=Canvas('MIRROR_NATIVE_ROOM_WALL',bg,0,.08);actual_background(Draw(c),f);c.mesh()
        quad=mirror_quad(f);reflected_set(bg,f,quad)
        cx,cy,s=vec_key(f,[(3506,(697,97,1.0)),(3513,(705,115,.98)),(3520,(690,152,.86)),(3528,(635,171,.74)),(3540,(646,172,.85)),(3558,(696,195,1.2))])
        turn=keyed(f,[(3506,.13),(3528,.13),(3558,.065)])
        c=Canvas('MIRROR_NATIVE_REFLECTED_UNIFORM',fg,10,.035);front_uniform(Draw(c,cx,cy,s,angle=turn),f);clip_canvas(c,quad);c.mesh()
        native_face(fg,f,cx,cy,.1*s,angle=0,clip=quad,closed=3539<=f<=3541)
        reflected_counter_front(fg,f,quad)
        c=Canvas('MIRROR_NATIVE_FRAME_AND_COUNTER',fg,42,.07);frame_and_counter(Draw(c),f,quad);c.mesh()
        bx,by,bs=vec_key(f,[(3506,(-500,-150,4)),(3510,(-280,-120,3.5)),(3513,(-135,-79,3.1)),(3520,(193,22,2.0)),(3528,(291,113,1.6)),(3540,(271,115,1.85)),(3558,(235,132,2.6))])
        c=Canvas('MIRROR_NATIVE_ACTUAL_BACK',fg,70,.035);back_uniform(Draw(c,bx,by,bs));c.mesh()
        stats.update(native_reflection_aperture=quad,reflected_actor=[cx,cy,s],actual_back_actor=[bx,by,bs],reflection_method='Source-directed native front/back view geometry and native aperture clipping; no raster reflection')
    elif f<=3591:
        c=Canvas('MIRROR_CLOSE_NATIVE_GLASS_SET',bg,0,.07);close_background(Draw(c),f);c.mesh()
        cx,cy,s=vec_key(f,[(3559,(575,308,4.0)),(3570,(560,307,4.0)),(3585,(574,304,4.15)),(3591,(575,304,4.15))])
        c=Canvas('MIRROR_CLOSE_NATIVE_UNIFORM',fg,10,.03);front_uniform(Draw(c,cx,cy,s),f);c.mesh()
        native_face(fg,f,cx,cy,.1*s,angle=keyed(f,[(3559,0),(3585,-2.7),(3591,-2.7)]),closed=f>=3590,feature_shift=125,worried='temple')
        c=Canvas('MIRROR_NATIVE_TEMPLE_HAND',fg,55,.035);sx,sy=temple_arm(Draw(c),f)
        gs=keyed(f,[(3559,0),(3582,0),(3585,42),(3588,70),(3591,104)]);glint(Draw(c),sx,sy,gs);c.mesh()
        stats.update(native_temple_glint=[sx,sy,gs],visible_hand='Source-observed raised hand at temple; no halo')
    elif f<=3632:
        stats.update(chamber(bg,fg,scene,f))
        v=keyed(f,[(3592,0),(3617,0),(3624,.3),(3632,1)])
        if v:glow_at=(keyed(f,[(3624,450),(3632,440)]),keyed(f,[(3624,468),(3632,470)]),33,2.2*v)
    elif f<=3676:
        s=keyed(f,[(3633,1),(3676,1.04)]);x=keyed(f,[(3633,0),(3676,-22)]);y=keyed(f,[(3633,0),(3676,-6)])
        c=Canvas('MIRROR_NATIVE_TILED_ROOM',bg,0,.13);clinical.room(Draw(c,x,y,s),f);c.mesh()
        c=Canvas('MIRROR_NATIVE_TWO_SILHOUETTES',fg,20,.0);d=Draw(c,x,y,s);gx,gy=clinical.silhouettes(d,f)
        glint(d,gx,gy,keyed(f,[(3633,0),(3652,0),(3657,8),(3660,11),(3663,3),(3665,0)]));c.mesh()
        stats.update(observed_figures=2,interpretation='Visible silhouettes, central table/bed, thin bright handheld mark and furnishings only; no identity or procedure inferred')
    else:
        c=Canvas('MIRROR_BUTTON_NATIVE_BACKGROUND',bg,0,.07);close_background(Draw(c),f);c.mesh()
        cx,cy,s=vec_key(f,[(3677,(477,99,2.08)),(3690,(477,99,2.08)),(3705,(477,144,2.06)),(3718,(477,177,2.17))])
        c=Canvas('MIRROR_NATIVE_BUTTON_UNIFORM_HANDS',fg,10,.035);front_uniform(Draw(c,cx,cy+18,s),f,True);c.mesh()
        native_face(fg,f,cx,cy,.126*s,angle=keyed(f,[(3677,4.0),(3690,4.0),(3705,0),(3718,0)]),feature_shift=40,worried='button')
        stats.update(button_closure=ease((f-3687)/20),uniform_open_to_closed=True)
    composite(scene,bg,fg,f,glow_at)
    bpy.context.scene.frame_set(f);bpy.context.view_layer.update()
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    meshes=[o for o in scene.objects if o.type=='MESH'];curves=[o for o in scene.objects if o.type=='CURVE']
    stats.update(shot=scene['global_source_shot'],objects=len(scene.objects),meshes=len(meshes),curves=len(curves),vertices=sum(len(o.data.vertices) for o in meshes),external_image_inputs=0,visible_halo=False,camera_type=scene.camera.data.type,camera_location=list(scene.camera.location))
    return scene,stats

def dependencies():
    own=[ROOT/n for n in ['entry.py','common.py','figures.py','room_views.py','clinical.py']]
    shared=['opening_r01/native.py','origin_drop_r01/support.py','opening_officebreach_r01/geometry.py','origin_carry_r01/room.py','chamber_window_2820_r01/art.py','opening_broadcast_1141_r01/art.py','opening_beam_r01/entry.py','opening_throw_r01/entry.py','opening_necklift_r01/entry.py','opening_rooftop_r01/entry.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','opening_impacts_r01/build_impacts.py']
    return own+[ROOT.parent/n for n in shared]

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p=argparse.ArgumentParser();p.add_argument('--frames',default='3506,3528,3558,3570,3591,3592,3632,3633,3660,3677,3705,3718');p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3);p.add_argument('--save-blend',action='store_true');a=p.parse_args(args)
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    r={'schema':'gravity-origin-mirror-native/1','scope':[3506,3718],'status':'CANDIDATE_NOT_FINAL','G1':'HOLD','G2':'NOT_REVIEWED_FULL213','approved_frames':0,'fps':30,'resolution':[a.width,a.height],'samples':a.samples,'threads':a.threads,'engine':'CYCLES','blender':bpy.app.version_string,'backend':'native-github' if os.getenv('GITHUB_ACTIONS') else 'native-cloud','source':{str(q.relative_to(ROOT.parent)):hashlib.sha256(q.read_bytes()).hexdigest() for q in dependencies()},'requested_frames':parse_frames(a.frames),'frames':[]}
    if os.getenv('GITHUB_ACTIONS'):r['execution']={k:os.getenv(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA')}
    for f in r['requested_frames']:
        started=time.monotonic();scene,stats=build(f,a.width,a.height,a.samples,a.threads);stats.update(frame=f,build_seconds=round(time.monotonic()-started,3))
        if a.save_blend or f==r['requested_frames'][0]:
            path=out/f'MIRROR_CANDIDATE_F{f:06d}_SNAPSHOT.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);stats['native_snapshot']=str(path)
        path=out/f'F{f:06d}.png';scene.render.filepath=str(path);started=time.monotonic();bpy.ops.render.render(write_still=True)
        payload=path.read_bytes();assert payload[:8]==b'\x89PNG\r\n\x1a\n' and payload[-12:-4]==b'\x00\x00\x00\x00IEND','Incomplete PNG'
        stats.update(png=str(path),png_sha256=hashlib.sha256(payload).hexdigest(),render_seconds=round(time.monotonic()-started,3));r['frames'].append(stats)
        (out/'native_execution_receipt.json').write_text(json.dumps(r,indent=2)+'\n');print('MIRROR_FRAME_COMPLETE '+json.dumps(stats),flush=True)
    print('MIRROR_NATIVE_COMPLETE '+str(out/'native_execution_receipt.json'),flush=True)

if __name__=='__main__':main()
