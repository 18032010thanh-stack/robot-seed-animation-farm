"""Isolated Takeoff78 action repair; frozen scene and primitive libraries reused."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,sys,time
import bpy

HERE=Path(__file__).resolve().parent
BASE=Path(os.environ.get('GRAVITY_NATIVE_PRODUCTION_ROOT',str(HERE.parent))).resolve()
PINS={'opening_takeoff_r01/entry.py':'6130108ab320dba932f2f9d698f6d1d3859f61a9377fafb2f7ad8138b1a85927',
      'opening_rooftop_r01/entry.py':'bb75524fa4b1a32b84deca5dc08776abb58460c15933fae8249f735cc05e831e'}
for rel,pin in PINS.items():assert hashlib.sha256((BASE/rel).read_bytes()).hexdigest()==pin
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
M=load('takeoff_carry_r03_frozen_scene',BASE/'opening_takeoff_r01/entry.py')
C=load('takeoff_carry_r03_controls',HERE/'carry_controls.py')
ORIGINAL_POSES=M.poses


def build(frame,args):
    s=C.state(frame);D=M.D;D.MATS={};D.BATCH={};D.Z=0
    scene=D.configure(args);scene.render.threads_mode='FIXED';scene.render.threads=args.threads
    scene.cycles.seed=231;scene.cycles.use_animated_seed=False
    scene.frame_start=231;scene.frame_end=308;scene.frame_set(frame)
    M.sky(frame,frame>=269)
    if frame<=268:M.roof(frame)
    else:M.facade(frame)
    D.flush_batches();D.Z=8
    grey,gold=C.actor_poses(frame,ORIGINAL_POSES)
    ga=M.Painter('receiver',*grey);ha=M.Painter('golden_hero',*gold[:4])
    receiver=C.ReceiverPainter(ga,s,M);M.receiver(receiver,frame>=254)
    contact=ga.xy((0,-351));hero=C.HeroPainter(ha,s,contact,M)
    head=M.hero(hero,s['flight'],contact,frame>=255)
    M.trails(frame,head,frame>=269);M.speed_lines(frame,frame>=269)
    if frame<=244:
        o=D.draw('foreground_antenna',[(1515,-40),(1540,-40),(1650,1120),(1625,1120)],'#151d30',None,z=40);o.pass_index=1
        D.line('foreground_antenna_glint',[(1525,-20),(1634,1100)],'#405069',4,z=40.1)
    scene.camera.data.ortho_scale=1920/s['camera_zoom']
    scene['source_global_frame']=frame;scene['source_pixels_loaded']=False
    scene['native_primitive_dependency_sha256']=PINS['opening_rooftop_r01/entry.py']
    scene['revision_scope']='231..308 lift/carry/flight/approach only'
    scene['visual_status']='HOLD_CANDIDATE'
    assert not [im for im in bpy.data.images if im.source in {'FILE','MOVIE','SEQUENCE'}]
    return scene,s,hero.records,ga,ha


def evaluated_polygon(name):
    obj=bpy.data.objects[name];dep=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dep)
    # These are native planar CURVE fills, without a raster/image input.
    points=[]
    for p in ev.data.splines[0].points:
        v=ev.matrix_world@p.co.xyz;points.append((v.x+960,540-v.y))
    return points


def inspect_evaluated(frame,s,records,ga,ha):
    bpy.context.view_layer.update()
    arm=records['carry_arm'];neck=ga.xy((0,-351));actual_hand=evaluated_polygon(arm['native_hand_object'])
    assert C.contains(neck,actual_hand),('Native hand no longer contains the neck contact',frame)
    torso=evaluated_polygon('golden_hero_back_torso')
    carry_sleeve=evaluated_polygon('golden_hero_carry_gripping_arm')
    attach=ha.xy(C.add(arm['shoulder'],(-10,0)))
    assert C.contains(attach,torso) and C.contains(attach,carry_sleeve),('Native sleeve/torso overlap missing',frame)
    wrist=ha.xy(arm['wrist']);error=C.length(C.sub(wrist,neck));assert error<1e-6
    assert C.contains(wrist,carry_sleeve),('Native sleeve/palm overlap missing',frame)
    u=C.length(C.sub(arm['elbow'],arm['shoulder']));v=C.length(C.sub(arm['wrist'],arm['elbow']))
    assert abs(u-arm['upper_projected_length'])<1e-6 and abs(v-arm['lower_projected_length'])<1e-6
    soles={}
    for side in ['left','right']:
        leg=records[side+'_leg'];poly=evaluated_polygon(leg['native_sole_object'])
        area=C.projected_area(poly)/(ha.scale*ha.scale)
        assert area>100
        boot=evaluated_polygon(leg['native_boot_object']);leg_fill=evaluated_polygon(leg['native_leg_object'])
        assert C.contains(ha.xy(leg['ankle']),boot) and C.contains(ha.xy(leg['ankle']),leg_fill),('Native shin/boot join missing',frame,side)
        assert C.contains(ha.xy(leg['knee']),leg_fill),('Native knee outside linked contour',frame,side)
        assert all(C.contains(p,boot)for p in poly),('Native sole pad escapes its linked boot',frame,side)
        if frame>=254:assert leg['sole_facing']>=.85 and leg['anatomical_knee_flex_degrees']>=54
        if frame<=243:assert leg['anatomical_knee_flex_degrees']<20
        soles[side]={'native_projected_area_scale_normalized':area,'sole_facing':leg['sole_facing'],
                    'anatomical_flex_control_degrees':leg['anatomical_knee_flex_degrees'],
                    'hip':ha.xy(leg['hip']),'knee':ha.xy(leg['knee']),'ankle':ha.xy(leg['ankle'])}
    return {'frame':frame,'evaluated_native_hand_contains_neck':True,'native_contact_error':error,
            'carry_elbow':ha.xy(arm['elbow']),'carry_wrist':wrist,'free_wrist':ha.xy(records['free_arm']['wrist']),
            'camera_zoom':s['camera_zoom'],'body_projection':s['body_projection'],
            'receiver_back':s['receiver_back'],'legs':soles,'native_shoulder_torso_overlap':True,
            'native_wrist_palm_overlap':True,'native_shin_boot_overlap':True,'native_sole_inside_boot':True,
            'reference_pixels_loaded':False}


def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',required=True);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
    p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=3)
    p.add_argument('--no-denoise',action='store_true');p.add_argument('--save-native',action='store_true')
    p.add_argument('--audit-all',action='store_true');p.add_argument('--evaluate-only',action='store_true')
    p.add_argument('--baseline-evaluated',type=Path)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,args.frames.split(','))))
    assert frames and all(231<=f<=308 for f in frames)
    args.out.mkdir(parents=True,exist_ok=True)
    assert not any((args.out/f'F{f:06d}.png').exists()for f in frames)
    source={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in HERE.glob('*.py')}
    audit=[];renders=[];t0=time.monotonic()
    def checkpoint():
        (args.out/'TAKEOFF_CARRY_R03_EXECUTION.json').write_text(json.dumps({'schema':'gravity-takeoff-carry-r03/1',
          'source_sha256':source,'dependency_sha256':PINS,'backend':'github'if os.getenv('GITHUB_ACTIONS')else'cloud',
          'resolution':[args.width,args.height],'samples':args.samples,'threads':args.threads,
          'authored_scope':[231,308],'requested_native_renders':frames,'evaluated_frames':len(audit),'audit':audit,
          'renders':renders,'elapsed_seconds':time.monotonic()-t0,'reference_pixels_loaded':False,'final_approved_frames':0,
          'all78_evaluated_before_any_canary':args.audit_all and len(audit)==78,
          'baseline_evaluated_sha256':hashlib.sha256(args.baseline_evaluated.read_bytes()).hexdigest()if args.baseline_evaluated else None,
          'quality_status':'HOLD_ACTUAL_KEYPOSE_AND_MOTION_PHASE_REVIEW_REQUIRED'},indent=2)+'\n')
    if args.audit_all or args.evaluate_only:
        for f in (range(231,309) if args.audit_all else frames):
            t=time.monotonic();scene,state,records,ga,ha=build(f,args)
            row=inspect_evaluated(f,state,records,ga,ha);row['build_and_evaluate_seconds']=time.monotonic()-t;audit.append(row)
            checkpoint()
            print('TAKEOFF_CARRY_R03_EVALUATED '+json.dumps({'frame':f,'seconds':time.monotonic()-t0}),flush=True)
        if args.audit_all:assert [row['frame']for row in audit]==list(range(231,309))
        if args.baseline_evaluated:
            previous=json.loads(args.baseline_evaluated.read_text())['audit']
            assert len(previous)==len(audit)==78
            for a,b in zip(audit,previous):
                for field in ['frame','carry_elbow','carry_wrist','free_wrist','camera_zoom','body_projection','receiver_back']:
                    assert json.loads(json.dumps(a[field]))==b[field],('R03 altered a reviewed phase/pose',a['frame'],field)
                for side in ['left','right']:
                    for field in ['sole_facing','anatomical_flex_control_degrees','hip','knee','ankle']:
                        assert json.loads(json.dumps(a['legs'][side][field]))==b['legs'][side][field],('R03 changed a leg pose',a['frame'],side,field)
            print('TAKEOFF_R03_EVALUATED78_PHASE_POSE_EXACT_R02',flush=True)
        if args.evaluate_only:return
    for f in frames:
        t=time.monotonic();scene,state,records,ga,ha=build(f,args);built=time.monotonic()-t
        row=inspect_evaluated(f,state,records,ga,ha)
        if not args.audit_all:
            row['build_and_evaluate_seconds']=time.monotonic()-t;audit.append(row)
        native=None
        if args.save_native:
            path=args.out/f'TAKEOFF_CARRY_R03_F{f:06d}_NATIVE.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
            native={'path':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size}
        path=args.out/f'F{f:06d}.png';scene.render.filepath=str(path);t=time.monotonic();bpy.ops.render.render(write_still=True)
        renders.append({'frame':f,'png':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                        'build_seconds':built,'render_seconds':time.monotonic()-t,'native':native})
        checkpoint()
        print('TAKEOFF_CARRY_R03_RENDERED '+json.dumps({'frame':f,'seconds':time.monotonic()-t0}),flush=True)


if __name__=='__main__':main()
