"""Native house scan, night impact, fire and rescue; original F3175..3505."""
import argparse,hashlib,importlib.util,json,math,os,random,sys,time
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
HOME=HERE.parent/'origin_home_r01'
sys.path.insert(0,str(HOME));import environment as E;import people as H
sys.path.insert(0,str(HERE));import world3d as W
import front as F
import actors as ACT

def child_on_rug(frame):
    p=E.Draw('ROOM_CHILD_LYING_NATIVE');ink='#383044';skin='#ded9e6'
    p.shape('M-25 -18 Q-6 -28 34 -20 L45 -12 L45 19 Q0 26 -25 20 Z','#A8A3B1',2,ink,1.8)
    p.shape('M33 -17 L54 -16 L57 -2 L50 4 L56 14 L49 22 L33 19 Z','#898495',3,ink,1.4)
    for y in (-10,11):
        p.shape([(52,y-5),(67,y-5),(70,y),(67,y+5),(52,y+5)],skin,4,ink,1.5)
        p.ellipse(69,y,5,6,'#e6dfeb',5,n=24);p.ring(69,y,5,6,ink,1.3,5.1,n=24)
    p.shape('M-21 -17 L-10 -30 L4 -33 L15 -27 L8 -22 L0 -24 L-12 -14 Z',skin,5,ink,1.4)
    p.shape('M-23 15 L-7 28 L9 23 L6 17 L-6 19 L-13 10 Z',skin,5,ink,1.4)
    p.ellipse(-45,0,25,25,skin,6,n=90);p.ring(-45,0,25,25,ink,1.7,6.1,n=90)
    p.stroke('M-67 -15 Q-74 -22 -77 -14 Q-79 -7 -72 -10',ink,1.4,7)
    p.stroke('M-53 -14 L-53 -6 M-53 6 L-53 14 M-38 -4 L-38 3',ink,1.3,7)
    for y in (-10,10):p.poly([(-50,y-3),(-46,y-3),(-46,y+3),(-50,y+3)],ink,7.1)
    p.flush();r=E.group('ROOM_CHILD_LYING_ROOT',p.objects,(0,0),0)
    r.location=(1.15,.25,.645);r.scale=(.0065,.0065,.001);r.rotation_euler.z=0
    toy=H.sun_toy('ROOM_CHILD_SUN_TOY');toy.location=(1.12,.25,.69);toy.scale=(.004,.004,.001)
    return r

def knee_inset(scene,frame):
    amount=W.ease((frame-3250)/16)
    if amount<=0:return
    # Native geometry floating in the camera plane; its contents are authored
    # leg/toy shapes, never a screenshot of the room or a reference texture.
    p=E.Draw('KNEE_MAGNIFIER_NATIVE');cx,cy=500,235;rad=35+110*amount
    p.poly([(-150,-150),(1110,-150),(1110,690),(-150,690)],'#17121F',-1,alpha=.26*amount)
    p.ellipse(cx,cy,rad,rad,'#B7A2AE',0,alpha=.96,n=128)
    pts=[]
    for i in range(16):
        a=i*math.pi/8;rr=rad*.78 if i%2==0 else rad*.42;pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr))
    p.poly(pts,'#526C7E',.1);p.ellipse(cx-35,cy+30,rad*.23,rad*.23,'#A97A32',.2,n=60)
    # Bent leg follows the same knee junction throughout the zoom.
    scale=rad/153
    def tf(pts):return [(cx+(x-550)*scale,cy+(y-280)*scale) for x,y in pts]
    p.shape(tf(E.lib.path('M402 296 L518 223 Q538 210 550 222 L609 310 Q613 329 602 333 Q592 334 585 329 L541 260 L418 333 Z')),'#BBB6CD',2,'#3B354B',2.3)
    p.poly(tf([(409,303),(523,229),(535,239),(420,324)]),'#D4CDDF',2.1)
    p.poly(tf([(552,239),(567,247),(602,313),(590,310)]),'#D6CFDF',2.1)
    p.shape(tf([(525,219),(538,209),(553,214),(563,224),(556,233),(542,229)]),'#F0EAF1',3,'#4A4159',1.2)
    p.shape(tf([(600,319),(613,324),(617,333),(607,339),(588,337),(587,328)]),'#E3DDE9',3,'#4A4159',1.2)
    p.ring(cx,cy,rad,rad,'#FFF1BD',2.1,5,n=160);p.ring(cx,cy,rad+2,rad+2,'#BD9858',1,4,n=160)
    for i in range(32):
        a=i*math.tau/32;p.stroke([(cx+math.cos(a)*(rad+4),cy+math.sin(a)*(rad+4)),(cx+math.cos(a)*(rad+10),cy+math.sin(a)*(rad+10))],'#F3D19A',.65,4)
    p.flush();r=E.group('KNEE_MAGNIFIER_SCREEN_ROOT',p.objects,(480,270),0)
    # Draw uses 1920 wide native coordinates; map to camera's ortho width.
    r.parent=scene.camera;r.location=(0,0,-2);s=scene.camera.data.ortho_scale/1920;r.scale=(s,s,.001)

def scan(frame,args):
    s=E.lib.init_scene('HOUSE_ROOF_SCAN',args,3175,3283);W.build(s,frame);child_on_rug(frame);knee_inset(s,frame);return s

def affine(root,pivot=(480,270),target=(480,270),scale=1):
    x=root.location.x/2;y=540-root.location.y/2
    root.location.x=(target[0]+(x-pivot[0])*scale)*2;root.location.y=(540-target[1]-(y-pivot[1])*scale)*2;root.scale.x*=scale;root.scale.y*=scale

def sunset_portrait(frame,args):
    s=E.lib.init_scene('SUNSET_HERO_PORTRAIT',args,3284,3304);F.sky(frame,portrait=True);ACT.portrait(frame);return s

def night_approach(frame,args):
    s=E.lib.init_scene('HOUSE_NIGHT_STREAK',args,3305,3329);roots=F.build_front(frame,night=True)
    t=W.ease((frame-3312)/17);x=788-242*t;y=19+195*t
    if frame>=3312:
        p=E.Draw('NIGHT_APPROACH_STREAK');p.stroke([(x+42,y-36),(x,y)],'#BBD6FA',7,60,alpha=.4,boost=1.4);p.stroke([(x+28,y-24),(x,y)],'#F1F5FF',3,61,boost=2);p.ellipse(x,y,3.5,4,'#FFFFFF',62,n=32,boost=3);p.flush()
    return s

def impact(frame,args):
    s=E.lib.init_scene('HOUSE_GRAPHIC_IMPACT',args,3330,3332);light='#EFE6C6';dark='#202332';bg,fg=(dark,light) if frame<3332 else (light,dark)
    p=E.Draw('HOUSE_IMPACT_RADIAL');p.poly([(-100,-100),(1060,-100),(1060,640),(-100,640)],bg,-90)
    rng=random.Random(3330)
    for i in range(165):
        a=rng.uniform(0,math.tau);outer=1250;near=rng.uniform(35,210);w=rng.uniform(.002,.025)
        p.poly([(545+math.cos(a-w)*outer,210+math.sin(a-w)*outer),(545+math.cos(a)*near,210+math.sin(a)*near),(545+math.cos(a+w)*outer,210+math.sin(a+w)*outer)],fg,-85)
    p.flush();roots=[F.front_architecture(),E.tree('IMPACT_TREE_LEFT',49,374,154,True,16,15),E.tree('IMPACT_TREE_RIGHT',827,423,136,False,21,15),E.tree('IMPACT_TREE_REAR',403,282,83,False,17,-25),F.fence()]
    mat=W.material(fg)
    def children(root):
        for ch in root.children:yield ch;yield from children(ch)
    for root in roots:
        for ob in children(root):
            if ob.type=='MESH':
                for slot in ob.material_slots:slot.material=mat
    return s

def strike_and_fire(frame,args):
    s=E.lib.init_scene('HOUSE_BEAM_FIRE',args,3333,3380);burning=frame>=3369;F.build_front(frame,night=False,burning=burning)
    if not burning:
        p=E.Draw('HOUSE_BEAM_DEBRIS');p.poly([(820,-100),(897,-100),(553,232),(530,213)],'#EEF6FF',50,boost=2.0);p.poly([(842,-100),(872,-100),(546,228),(537,218)],'#FFFFFF',51,boost=4)
        p.ellipse(544,220,22,10,'#FFFFFF',52,n=64,boost=3)
        rng=random.Random(3333);age=frame-3333
        for i in range(17):
            x=544+(i-8)*8+age*rng.uniform(-2,2);y=226-age*rng.uniform(1,3)+.015*age*age;w=rng.uniform(3,7);p.shape([(x-w,y-w),(x+w,y-w+1),(x+w,y+w),(x-w,y+w-1)],'#666079',48,INK if 'INK' in globals() else '#383044',1)
        for i in range(12):
            a=i*math.tau/12;p.stroke([(544+math.cos(a)*15,220+math.sin(a)*4),(544+math.cos(a)*rng.uniform(35,115),220+math.sin(a)*rng.uniform(15,45))],'#D1E3FF',.8,53,boost=1.5)
        p.flush();s.view_settings.exposure=4.5*W.ease((frame-3362)/6)
    return s

def burning_close(frame,args):
    s=E.lib.init_scene('BURNING_HOUSE_CLOSE',args,3381,3443);roots=F.build_front(frame,night=False,burning=True);t=(frame-3381)/62
    for r in roots:affine(r,(480,320),(480,340),1.35+.2*t)
    return s

def rescue(frame,args):
    s=E.lib.init_scene('HOUSE_RESCUE_CARRY',args,3444,3505);F.porch_close(frame)
    if frame>=3462:ACT.rescue(frame)
    p=E.Draw('RESCUE_FOREGROUND_SMOKE');clear=W.ease((frame-3461)/24)
    for i in range(7):
        x=480+math.sin(i*1.3)*52-265*clear;y=526-i*84-(frame-3444)*.8;r=(84+i*12)*(1-.30*clear)
        F.smoke(p,x,y,r,frame,i,65+i*.03,.96)
    rng=random.Random(3444)
    for i in range(36):
        x=rng.uniform(100,850);y=(rng.uniform(0,540)-(frame-3444)*2.2)%540;p.ellipse(x,y,.8,1.8,'#FBD384',70,n=10,boost=1.2)
    p.flush();return s

BUILDERS=[(3175,3283,scan),(3284,3304,sunset_portrait),(3305,3329,night_approach),(3330,3332,impact),(3333,3380,strike_and_fire),(3381,3443,burning_close),(3444,3505,rescue)]

def source_hashes():
    base=HERE.parents[1]
    paths=[*(f'production/home_fire_3175_r01/{n}.py' for n in ('entry','world3d','front','actors','scoped_faces')),
           'production/origin_home_r01/environment.py','production/origin_home_r01/people.py',
           'production/opening_monument_r01/art.py','production/opening_plaza_r01/entry.py',
           'production/opening_plaza_r01/geometry.py','production/opening_impacts_r01/build_impacts.py',
           'production/opening_bridge_r01/drawing.py','production/opening_bridge_r01/common.py',
           'production/opening_r01/native.py']
    return [{'path':p,'sha256':hashlib.sha256((base/p).read_bytes()).hexdigest()} for p in sorted(paths)]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if any(f<3175 or f>3505 for f in frames):raise ValueError('Scope3175..3505 only')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    receipt={'schema':'gravity-housefire-native/1','scope':[3175,3505],'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'source_files':source_hashes(),'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    for f in frames:
        t=time.perf_counter();fn=next(fn for lo,hi,fn in BUILDERS if lo<=f<=hi);s=fn(f,a);s.frame_set(f);s['native_checkpoint_is_single_frame']=True;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL';png=out/f'F{f:06d}.png';s.render.filepath=str(png)
        if any(i.source=='FILE' and i.filepath for i in bpy.data.images):raise RuntimeError('Image file input is forbidden in native house-fire production')
        if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'HOUSE_FIRE_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True);receipt['frames'].append({'frame':f,'path':png.name,'sha256':hashlib.sha256(png.read_bytes()).hexdigest(),'size':[a.width,a.height],'samples':a.samples,'build_render_seconds':time.perf_counter()-t,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'frames':frames,'visual_final':False}))
if __name__=='__main__':main()
