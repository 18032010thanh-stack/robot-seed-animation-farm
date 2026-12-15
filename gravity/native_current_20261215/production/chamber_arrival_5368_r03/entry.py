"""Arrival R02 native joint, gait and worried-expression repair, F5368..5550."""
import argparse,hashlib,json,os,sys,time
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parent
for p in [ROOT.parent/'opening_r01',ROOT.parent/'origin_drop_r01',ROOT.parent/'chamber_tv_features_5057_r01',ROOT]:sys.path.insert(0,str(p))
from native import Canvas,initialize_scene,new_collection
from support import Draw,keyed,clamp
import common as C
import art as A
import env as E
import controls as R


def frames(spec):
    result=[]
    for part in spec.split(','):
        if ':' in part or '-' in part:
            a,b=map(int,part.replace('-',':').split(':'));result.extend(range(a,b+1))
        else:result.append(int(part))
    result=sorted(set(result));assert result and min(result)>=5368 and max(result)<=5550;return result


def painter(collection,name,z,x=0,y=0,s=1):
    c=Canvas(name,collection,z,.014);return c,Draw(c,x,y,s)


def soft_draw(collection,d,x,y,rx,ry,color,alpha,z):
    xx,yy=d.points([(x,y)])[0];E.soft_ellipse(collection,xx,yy,rx*abs(d.sx),ry*abs(d.sy),color,alpha,z)


def build(f,args):
    scene=initialize_scene(f,100,args.samples)
    for blocks in [bpy.data.curves,bpy.data.actions]:
        for b in list(blocks):
            if not b.users:blocks.remove(b)
    scene.render.resolution_x=args.width;scene.render.resolution_y=args.height;scene.render.threads=args.threads;scene.render.film_transparent=False;scene.cycles.transparent_max_bounces=48
    scene.frame_start=5368;scene.frame_end=5550
    collection=new_collection('ARRIVAL_NATIVE_SCOPED_GEOMETRY');C.GLOWS.clear()
    landmarks={}
    if f<=5394:
        zoom=keyed(f,[(5368,1),(5374,1.015),(5394,1.12)]);dx=480*(1-zoom);dy=330*(1-zoom)
        c,d=painter(collection,'ARRIVAL_ELEVATOR_WIDE_ARCHITECTURE',-10,dx,dy,zoom);E.elevator_front(d,collection,f);c.mesh()
        for x,y,rx,ry in [(380,350,90,102),(609,350,78,105),(477,485,170,62)]:soft_draw(collection,d,x,y,rx,ry,'D3DDC7',.22,-3)
        x,y=d.points([(490,281)])[0];scale=.237*zoom*keyed(f,[(5368,1),(5380,1),(5394,1.04)])
        c,a=painter(collection,'ARRIVAL_WOMAN_FRONT_WIDE',10,x,y,scale);A.front(a,f,True);c.mesh()
        c,dd=painter(collection,'ARRIVAL_ELEVATOR_OPENING_PANELS',40,dx,dy,zoom);E.elevator_doors(dd,f);c.mesh()
        opening=keyed(f,[(5368,0),(5374,0),(5375,.08),(5377,.45),(5380,1),(5394,1)])
        if opening<.98:
            width=75*(1-opening)
            for cx in [406+width/2,556-width/2]:soft_draw(collection,dd,cx,321,min(width*.48,42),96,'C3D5DC',.28,42)
        state='ELEVATOR_DOORS_OPEN_WIDE';landmarks={'head_origin':[x,y],'actor_scale':scale,'door_open_fraction':opening}
    elif f<=5424:
        scale=keyed(f,[(5395,1),(5424,.82)]);dx=480*(1-scale);dy=270*(1-scale)
        c,d=painter(collection,'ARRIVAL_ELEVATOR_MEDIUM_INTERIOR',-10,dx,dy,scale);E.elevator_front(d,collection,f,True);c.mesh()
        soft_draw(collection,d,484,180,345,400,'B2A7C8',.12,-3)
        c,dd=painter(collection,'ARRIVAL_ELEVATOR_CLOSING_PANELS',-1,dx,dy,scale);E.elevator_doors(dd,f,True);c.mesh()
        x=keyed(f,[(5395,570),(5408,559),(5424,570)]);y=keyed(f,[(5395,219),(5408,216),(5424,191)])
        c,a=painter(collection,'ARRIVAL_WOMAN_FRONT_HAND_AND_ORBS',10,x,y,1.04);A.front(a,f);c.mesh()
        state='MEDIUM_FRONT_ORB_HAND_RISE_AND_FALL';landmarks={'head_origin':[x,y],'actor_scale':1.04}
    elif f<=5458:
        shift=keyed(f,[(5425,180),(5458,0)])
        c,d=painter(collection,'ARRIVAL_SIDE_TRACKING_CORRIDOR',-10,shift,0);E.side_wall(d,collection,f);c.mesh()
        soft_draw(collection,d,660,330,500,110,'C1CACA',.18,-3)
        x,y,actor_scale,_=R.root_pose('profile',f)
        c,a=painter(collection,'ARRIVAL_WOMAN_PROFILE_WALK',10,x,y,actor_scale);A.profile(a,f);c.mesh()
        if f>=5454:
            xx=keyed(f,[(5454,608),(5455,555),(5458,404)]);yy=keyed(f,[(5454,409),(5455,319),(5458,229)])
            c,s=painter(collection,'ARRIVAL_NATIVE_TRAVELLING_SPARK',11);C.star(s,xx,yy,5,4,(3.0,2.7,4.4,1),.3);s.line([(xx+28,yy+20),(xx+10,yy+3)],'9C91B7',1.2);c.mesh()
        state='PROFILE_WALK_AND_HAND_TO_HIP';landmarks={'head_origin':[x,y],'actor_scale':1.12,'wall_track_offset':shift}
    elif f<=5513:
        c,d=painter(collection,'ARRIVAL_REAR_HALL_ARCHITECTURE',-10);E.rear_hall(d,collection,f);c.mesh()
        for x,y,rx,ry in [(624,467,162,61),(767,373,98,36),(884,315,62,23)]:soft_draw(collection,d,x,y,rx,ry,'E6E5C7',.30,-3)
        soft_draw(collection,d,877,256,85,32,'D3DCC7',.25,-3)
        window_quad=[(51,174),(134,181),(136,276),(51,283)]
        before=set(bpy.data.objects);shift=keyed(f,[(5459,0),(5496,0),(5500,10),(5508,68),(5513,95)])
        c,w=painter(collection,'ARRIVAL_OTHER_WOMAN_BEHIND_LEFT_WINDOW',10,95-shift,230,.26);A.worried_woman(w,f);c.mesh();E.clip_objects(set(bpy.data.objects)-before,window_quad)
        # Diagonal reflection remains when the small window becomes empty.
        c,g=painter(collection,'ARRIVAL_LEFT_WINDOW_GLASS_REFLECTION',14)
        g.path('M52 182 L54 185 L107 279 L102 280 Z','B0C497',None);g.path('M51 190 L52 190 L98 280 L96 280 Z','C3D0B3',None);c.mesh()
        x,y,scale,_=R.root_pose('rear',f)
        E.soft_ellipse(collection,x,y+630*scale,27*scale/.34,7*scale/.34,'3A3B51',.4,7)
        c,a=painter(collection,'ARRIVAL_WOMAN_REAR_WALK',10,x,y,scale);A.rear(a,f);c.mesh()
        if f<=5464:
            xx=keyed(f,[(5459,535),(5464,505)]);yy=keyed(f,[(5459,235),(5464,234)]);c,s=painter(collection,'ARRIVAL_NATIVE_COLD_DOOR_SPARK',12);C.star(s,xx,yy,4,4,(3.0,2.9,4.5,1),.2);c.mesh()
        if 5463<=f<=5478:E.soft_ellipse(collection,505,235,30,43,'D7D9F6',keyed(f,[(5463,.05),(5468,.22),(5478,.01)]),6)
        state='REAR_HALL_WALK_AND_COLD_PORTHOLE';landmarks={'head_origin':[x,y],'actor_scale':scale,'left_window_person_shift':shift}
    else:
        c,d=painter(collection,'ARRIVAL_WORRIED_WOMAN_WINDOW_AND_WALL',-10);quad=E.portrait_window(d,f);c.mesh()
        before=set(bpy.data.objects)
        x=keyed(f,[(5514,480),(5525,478),(5550,465)]);y=keyed(f,[(5514,149),(5525,149),(5550,166)]);scale=keyed(f,[(5514,1.05),(5525,1.05),(5540,.86),(5550,.85)])
        c,a=painter(collection,'ARRIVAL_WORRIED_HUMAN_FACE_AND_PALM',10,x,y,scale);A.worried_woman(a,f);c.mesh();E.clip_objects(set(bpy.data.objects)-before,quad)
        E.soft_ellipse(collection,480,270,680,460,'8A7B9C',.06,3)
        state='WORRIED_WOMAN_PALM_LOWER_AND_STEP_BACK';landmarks={'head_origin':[x,y],'actor_scale':scale,'window_aperture':quad}
    landmarks['source_revision']=R.REVISION
    if 5425<=f<=5513:
        view='profile' if f<=5458 else 'rear'
        landmarks['gait']=[R.leg_pose(view,f,side) for side in [-1,1]]
    C.render_glows(collection)
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear();rl=nt.nodes.new('CompositorNodeRLayers');out=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],out.inputs[0])
    scene.frame_set(f);scene['reference_pixels_loaded']=False;scene['quality_status']='CANDIDATE_HOLD';scene['native_checkpoint_is_single_frame']=True
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for ma in bpy.data.materials if ma.use_nodes for n in ma.node_tree.nodes if n.type=='TEX_IMAGE']
    return scene,state,landmarks


def dependencies():
    return [ROOT/'entry.py',ROOT/'art.py',ROOT/'env.py',ROOT/'controls.py',ROOT.parent/'opening_r01/native.py',ROOT.parent/'origin_drop_r01/support.py',ROOT.parent/'chamber_tv_features_5057_r01/common.py']


def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',default='5385,5408,5458,5480,5520,5550');p.add_argument('--out',required=True,type=Path);p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=1);p.add_argument('--save-blend',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
    rec={'schema':'gravity-arrival-native/2','source_revision':R.REVISION,'parent_source_revision':'chamber_arrival_5368_r01','scope':[5368,5550],'status':'WIP_CANDIDATE_HOLD','approved_final_frames':0,'resolution':[a.width,a.height],'fps':30,'samples':a.samples,'threads':a.threads,'engine':'CYCLES','blender':bpy.app.version_string,'reference_pixels_loaded':False,'source':{str(q.relative_to(ROOT.parent)):hashlib.sha256(q.read_bytes()).hexdigest() for q in dependencies()},'requested_frames':frames(a.frames),'frames':[]}
    if os.getenv('GITHUB_ACTIONS'):rec['execution']={k:os.getenv(k) for k in ['GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_SHA']}
    for f in rec['requested_frames']:
        t=time.monotonic();scene,state,landmarks=build(f,a);r={'frame':f,'state':state,'landmarks':landmarks,'build_seconds':round(time.monotonic()-t,3),'objects':len(scene.objects)}
        if a.save_blend or f==rec['requested_frames'][0]:
            snap=a.out/f'ARRIVAL_NATIVE_CANDIDATE_F{f:06d}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(snap),compress=True);r['native_snapshot']=str(snap)
        path=a.out/f'F{f:06d}.png';scene.render.filepath=str(path);t=time.monotonic();bpy.ops.render.render(write_still=True);r.update(png=str(path),png_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),render_seconds=round(time.monotonic()-t,3));rec['frames'].append(r);(a.out/'native_execution_receipt.json').write_text(json.dumps(rec,indent=2)+'\n');print('ARRIVAL_NATIVE_FRAME '+json.dumps(r),flush=True)

if __name__=='__main__':main()
