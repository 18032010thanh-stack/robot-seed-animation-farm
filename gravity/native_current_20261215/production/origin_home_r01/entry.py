"""Native home sequence F2282..2654, procedural per-frame geometry.

Each saved blend is explicitly a frame checkpoint, not an animated timeline.
The pinned source reconstructs every requested frame without reference pixels.
"""
import argparse,hashlib,json,math,os,random,sys,time
from pathlib import Path
import bpy
from mathutils import Matrix
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import environment as E
import people as H
import rooms as R


def place(root,x,y,scale=1,deg=0):
    root.location.x=x*2;root.location.y=(540-y)*2;root.scale=(scale,scale,1);root.rotation_euler.z=-math.radians(deg);return root


def affine(root,pivot=(480,270),target=(480,270),scale=1):
    x=root.location.x/2;y=540-root.location.y/2
    root.location.x=(target[0]+(x-pivot[0])*scale)*2;root.location.y=(540-target[1]-(y-pivot[1])*scale)*2
    root.scale.x*=scale;root.scale.y*=scale


def clip_native(root,rect):
    """Clip real native polygons to an aperture, preserving material indices."""
    bpy.context.view_layer.update();x0,y0,x1,y1=rect
    def clip(poly,axis,value,keep_less):
        out=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            ia=a[axis]<=value if keep_less else a[axis]>=value;ib=b[axis]<=value if keep_less else b[axis]>=value
            if ia:out.append(a)
            if ia!=ib:
                t=(value-a[axis])/(b[axis]-a[axis]);out.append(tuple(a[j]+t*(b[j]-a[j]) for j in range(3)))
        return out
    def descendants(ob):
        for ch in ob.children:
            yield ch;yield from descendants(ch)
    for ob in list(descendants(root)):
        if ob.type!='MESH':continue
        old=ob.data;verts=[];faces=[];mats=[]
        for face in old.polygons:
            poly=[]
            for i in face.vertices:
                v=ob.matrix_world@old.vertices[i].co;poly.append((v.x/2,540-v.y/2,v.z))
            for ax,value,less in [(0,x0,False),(0,x1,True),(1,y0,False),(1,y1,True)]:
                if not poly:break
                poly=clip(poly,ax,value,less)
            if len(poly)<3:continue
            begin=len(verts);verts.extend([(a*2,(540-b)*2,c) for a,b,c in poly]);faces.append(tuple(range(begin,begin+len(poly))));mats.append(face.material_index)
        mesh=bpy.data.meshes.new(old.name+'_APERTURE_CLIPPED');mesh.from_pydata(verts,[],faces)
        for mat in old.materials:mesh.materials.append(mat)
        for face,mat in zip(mesh.polygons,mats):face.material_index=mat
        ob.parent=None;ob.matrix_world=Matrix.Identity(4);ob.data=mesh
        if old.users==0:bpy.data.meshes.remove(old)


def wide(frame):
    roots=E.front_environment();t=(frame-2282)/36
    for key,root in roots.items():
        shift=-42*t
        if key in ('front_tree','post'):shift=-260*t
        elif key in ('bike','fence','street'):shift=-210*t
        root.location.x+=shift*2
    person=H.citizen(frame);scale=H.motion(frame,[(2282,1),(2318,1.18)],True);x=H.motion(frame,[(2282,459),(2318,194)],True);y=H.motion(frame,[(2282,357),(2318,375)],True);place(person,x,y,scale)
    porch=H.porch_man(frame);place(porch,566-42*t,319,.75)
    a=H.motion(frame,[(2282,-.06),(2293,.03),(2306,-.02),(2318,.07)])
    p=E.Draw('HOME_CONNECTED_KITE');H.kite(p,frame,(x+(29+a*30)*scale,y-132*scale));p.flush()
    return roots


def porch(frame):
    roots=E.front_environment()
    for key in ('street','fence','bike','front_tree','post','grass'):
        for ob in roots[key].children:ob.hide_render=True
    # Fit the native rig between the y=239 ceiling and y=322 deck. Shoes end
    # four unscaled units below the origin, so .75x at y=319 puts soles at322.
    man=place(H.porch_man(frame),566,319,.75)
    t=(frame-2319)/39
    for root in list(roots.values())+[man]:affine(root,(500,278),(390-7*t,316+3*t),3.2)
    return roots


def window_view(frame):
    R.outside_window(frame)
    R.window_kitchen()
    woman=H.kitchen_profile(frame);place(woman,522,287,.87);clip_native(woman,(268,70,681,443))
    p=E.Draw('WINDOW_KITCHEN_LAMP');p.stroke([(500,128),(500,145)],E.INK,1,-2);p.shape([(499,140),(465,174),(536,177)],'#162e43',-1,E.INK,1);p.shape([(484,170),(514,170),(514,179),(484,179)],'#4b3858',0,E.INK,.6);p.flush()


def kitchen_close(frame):
    R.kitchen();woman=H.kitchen_woman(frame);place(woman,399,230,1.15)
    p=E.Draw('KITCHEN_FOREGROUND_DARK_SKIRT');p.shape('M373 532 Q449 507 546 506 L551 575 L372 575 Z','#474052',45,E.INK,2);p.flush()


def rain_carry(frame):
    roots=E.front_environment();t=(frame-2423)/57
    for key,root in roots.items():
        if key in ('front_tree','post'):
            for ob in root.children:ob.hide_render=True
        affine(root,(480,270),(100-55*t,260),1.45)
    car=R.wet_car(x=704-65*t,y=251,scale=1);car.location.z=18
    H.father_carry(frame)
    bob=math.cos((frame-2423)*math.tau/20)*2
    c=H.seated_child(frame);place(c,418,161+bob,.93)
    # Warm rain and pale contact ripples stay attached to the actual walkway.
    q=E.Draw('FATHER_CONTACT_PUDDLE');q.ellipse(404,483,128,20,'#c6c3d3',10,alpha=.22,n=90);q.ring(404,483,128,20,'#e5d8cd',.8,10.1,n=90);q.flush();R.rain(frame)


def garden_toy(frame):
    roots=R.garden();t=(frame-2481)/64
    # A restrained push changes the near grass more than the house; no global
    # constant-speed replacement of the source's hand and gaze timing.
    for key,root in roots.items():affine(root,(480,270),(480-11*t,270),1+.055*t)
    mother=H.mother_green(frame);place(mother,385-3*t,474,1)
    c=H.child(frame,'GARDEN_TOY_CHILD',toy=True);place(c,282-7*t,349,.93)
    E.grass('GARDEN_NEAR_GRASS',(-50,417,1020,610),58,580,True,49)
    near_grass('GARDEN_OCCLUDING_BLADES',60,190,411,600,49)


def garden_turn(frame):
    R.garden();t=(frame-2546)/39
    mother=H.mother_walking(frame);place(mother,548+24*t,485,1.08)
    # The child's arm lowers in a new wide view; the prop remains parented to
    # its wrist until it is naturally occluded by the grass.
    childframe=H.motion(frame,[(2546,2545),(2560,2528),(2572,2507),(2585,2481)],True)
    c=H.child(childframe,'GARDEN_WIDE_CHILD',toy=True);place(c,404-5*t,354+t*18,.52,deg=t*5)
    E.grass('GARDEN_WIDE_NEAR_GRASS',(-50,421,1020,610),58,690,True,49)
    near_grass('GARDEN_WIDE_BLADES',61,150,430,590,49)
    p=E.Draw('DISTANT_KITE_OVER_HOUSE');p.shape([(215,33),(204,50),(215,68),(226,49)],'#d2b968',30,E.INK,.8);p.poly([(215,50),(226,49),(215,68)],'#95bdba',30.1);p.stroke([(215,68),(229,90),(243,110),(256,129)],'#b7b0a9',.6,30.2)
    for x,y in [(229,90),(243,110),(256,129)]:p.shape([(x-4,y-2),(x+4,y+3),(x+3,y-3),(x-3,y+3)],'#bba3b5',30.3,E.INK,.4)
    p.flush()


def grass_push(frame):
    roots=R.grass_boundary();scale=H.motion(frame,[(2586,1),(2589,1.05),(2592,1.48),(2595,3.0),(2596,3.8)],True)
    x=H.motion(frame,[(2586,580),(2589,575),(2592,540),(2595,400),(2596,335)],True);y=H.motion(frame,[(2586,337),(2589,330),(2592,267),(2595,65),(2596,-35)],True)
    for root in roots.values():affine(root,(580,337),(x,y),scale)
    c=H.side_child();place(c,x,y,1.4*scale)
    # Foreground blades obscure the lower head progressively; the actual
    # source angle looks toward a stone boundary, not toward the house.
    E.grass('GRASS_OCCLUSION_BASE',(-100,430,1080,680),66,650,True,50)
    p=E.Draw('GRASS_OCCLUSION_BLADES');rng=random.Random(2586)
    p.poly([(-200,480),(1160,480),(1160,760),(-200,760)],'#87963e',54.8)
    for i in range(170):
        xx=rng.uniform(-200,1160);yy=rng.uniform(490,640);h=rng.uniform(110,245);w=rng.uniform(8,20);lean=rng.uniform(-.45,.45)*h
        pts=[(xx-w,yy),(xx+lean,yy-h),(xx+w*.7,yy-4)];p.poly(pts,rng.choice(['#9ca644','#b7b952','#7d8e3d','#c4c05d']),55+i*.001)
    p.flush();root=E.group('GRASS_OCCLUSION_BLADES_ROOT',p.objects);affine(root,(580,337),(x,y+22*(scale-1)),scale)
    # Optical defocus belongs to the native camera, with the child's facial
    # plane as focus; grass and boundary have different authored depths.
    camera=bpy.context.scene.camera.data;camera.dof.use_dof=True;camera.dof.focus_distance=1966;camera.dof.aperture_fstop=.08/max(1,scale*.55)


def arm_study(frame):
    p=E.Draw('CHILD_ARM_STUDY_BACKGROUND');p.poly([(-30,-30),(990,-30),(990,580),(-30,580)],'#625667',-30)
    # Broad out-of-focus environmental shapes are native smooth polygons.
    for pts,col in [('M-30 10 L233 10 L214 128 L115 201 L-30 184 Z','#4e455c'),('M571 -30 L928 -30 L866 126 L717 186 L636 121 Z','#847076'),('M657 169 L774 128 L935 190 L993 272 L978 412 L824 380 L733 265 Z','#4b455e')]:p.poly(pts,col,-29)
    p.flush()
    q=E.Draw('CHILD_TORSO_MACRO');ink='#201e31'
    q.shape('M245 -39 Q375 10 514 -21 L503 7 Q406 45 268 15 L239 55 L197 77 L163 135 L99 214 L78 258 L100 284 L84 397 L63 467 L83 499 Q333 547 592 493 L604 443 L566 377 L553 218 L510 167 L446 136 L407 69 L397 44 L343 59 L320 43 L288 46 L284 34 L243 77 Z','#a19ca5',1,ink,6)
    q.poly('M315 46 L344 60 L397 44 L427 75 L453 140 L491 153 L526 208 L546 376 L590 451 L590 490 L496 509 L474 405 L399 338 L334 245 L298 133 Z','#8c8793',1.2)
    q.poly('M105 218 L172 142 L218 95 L268 79 L289 87 L233 126 L208 171 L314 176 L293 216 L177 239 Z','#beb9c1',1.2)
    q.poly('M83 447 L141 463 L194 470 L230 513 L101 492 Z','#cbc5cc',1.2)
    q.stroke('M97 464 Q230 516 489 492 M169 220 L286 181 M328 135 L358 178 M489 475 L511 471', '#676575',3,2)
    q.stroke('M88 450 Q216 509 501 489', '#e6dfde',1.4,2.1)
    # A continuous anatomical arm lifts at the elbow; sleeve state changes
    # only at the source drawing transition, avoiding invented slow morphs.
    flex=H.motion(frame,[(2597,0),(2620,0),(2627,.2),(2636,1),(2654,1)],True)
    if flex<.10:
        q.shape('M323 62 L403 59 L507 201 L379 301 L275 121 Z','#a6a1ad',4,ink,6)
        q.poly('M403 63 L507 201 L382 296 L372 278 L481 198 Z','#777486',4.2)
        q.stroke('M402 134 L441 204','#74717f',5,4.3)
        q.shape('M416 280 L468 245 L496 304 L480 332 L439 333 Z','#d5cede',5,ink,5)
    else:
        q.shape('M321 62 Q350 44 373 66 Q420 97 454 160 L485 207 Q512 226 510 259 L491 293 L449 310 L424 286 L412 235 L377 196 L345 160 Q302 117 310 87 Z','#d6cfdf',5,ink,6)
        q.poly('M355 64 Q396 89 437 156 L470 211 L483 241 L465 276 L448 277 L447 239 L411 197 L373 161 Z','#b4abc9',5.2)
        q.stroke('M447 225 Q455 204 469 203',ink,7,5.4)
    elbow=(464,319);wrist=(H.mix(473,468,flex),H.mix(351,286,flex))
    if flex<.95:
        H.limb(q,[elbow,(472,H.mix(348,310,flex)),wrist],[47,42,31],'#d5cede',5.5,ink,5)
        H.hand(q,wrist[0],wrist[1],4.7,0,'#d5cede',7)
    else:
        q.shape('M432 282 Q447 299 466 301 L475 286 L491 274 L494 295 L480 309 L450 311 Z','#c9c0d5',6,ink,4)
    # Native neutral shoulder marker and leader; this is the reference label
    # "1 S", not a substituted gravity-unit label.
    q.ring(521,257,27,42,'#d4cedc',4,8,n=80);q.stroke('M509 223 L513 236 L508 244 L518 252 L515 265 L523 278 L521 290 M533 227 L530 239 L538 250 L533 263 L539 277','#6e687b',3,8.1)
    q.ellipse(529,266,5,6,'#f3eff4',9,n=24,boost=1.2);q.ring(524,221,3,3,'#f5f4ee',1.2,9,n=24);q.stroke([(527,223),(777,316)],'#f6f1e4',1.2,9)
    label=H.motion(frame,[(2597,0),(2608,0),(2614,1),(2626,2),(2654,2)])
    if label>=1:q.stroke('M782 309 L789 300 L789 330','#f4f0e9',1.15,10)
    if label>=2:q.stroke('M840 304 Q825 290 824 309 Q824 316 835 317 Q848 321 836 331 Q828 334 822 328','#f4f0e9',1.15,10)
    q.shape('M217 -70 Q320 56 550 -12 L585 -70 Z','#d5cede',13,ink,6)
    q.flush()
    near_grass('MACRO_GRASS_NEAR',74,37,550,590,50)
    g=E.Draw('CHILD_BODY_GLOW_TRACE');g.stroke('M250 -10 L240 45 L220 77 L180 119 L152 166 L96 238 L99 273 L88 332 L71 423 L70 461','#f1cf86',3,30,alpha=.65);g.stroke('M250 -10 L240 45 L220 77 L180 119 L152 166 L96 238 L99 273 L88 332 L71 423 L70 461','#ffe8ae',.9,31,boost=1.2);g.flush()


def near_grass(name,seed,count,y0,y1,layer):
    p=E.Draw(name);rng=random.Random(seed)
    for i in range(count):
        x=rng.uniform(-60,1020);y=rng.uniform(y0,y1);h=rng.uniform(85,245) if count<50 else rng.uniform(35,150);w=rng.uniform(2,7);dx=rng.uniform(-.25,.25)*h
        p.poly([(x-w,y),(x+dx,y-h),(x+w*.7,y-7),(x+w,y)],rng.choice(['#8f963d','#a7ae4a','#bcc25d','#74873c','#c4bd6b']),layer+i*.002)
        if i%3==0:p.stroke([(x,y-4),(x+dx,y-h)],'#737a3c',.45,layer+.2+i*.002)
    p.flush()


BUILDERS=[(2282,2318,'HOME_WIDE',wide),(2319,2358,'HOME_PORCH',porch),(2359,2397,'HOME_WINDOW',window_view),(2398,2422,'HOME_KITCHEN',kitchen_close),(2423,2480,'HOME_RAIN_CARRY',rain_carry),(2481,2545,'HOME_GARDEN_TOY',garden_toy),(2546,2585,'HOME_GARDEN_TURN',garden_turn),(2586,2596,'HOME_GRASS_PUSH',grass_push),(2597,2654,'HOME_ARM_STUDY',arm_study)]


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,args.frames.split(','))));out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    if any(not any(a<=f<=b for a,b,n,fn in BUILDERS) for f in frames):raise ValueError('Requested home frames are not implemented yet')
    receipt={'schema':'gravity-native-home/1','source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'local_module_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')},'backend':'github' if os.environ.get('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'native_checkpoint_type':'Per-shot first requested frame; all other frames rebuilt from pinned native procedural source','frames':[]}
    saved=set()
    for f in frames:
        a,b,name,fn=next(u for u in BUILDERS if u[0]<=f<=u[1]);ts=time.perf_counter();s=E.lib.init_scene(name,args,a,b);fn(f);s.frame_set(f);s['reference_video_pixels_loaded']=False;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL';s['procedural_source_frame']=f;s['native_checkpoint_is_single_frame']=True
        if args.save_native and name not in saved:
            bpy.ops.wm.save_as_mainfile(filepath=str(ev/(name+f'_F{f:06d}_NATIVE_CHECKPOINT.blend')),check_existing=False);saved.add(name)
        p=out/f'F{f:06d}.png';s.render.filepath=str(p);rt=time.perf_counter();bpy.ops.render.render(write_still=True)
        receipt['frames'].append({'frame':f,'path':p.name,'render_wall_seconds':time.perf_counter()-rt,'build_and_render_seconds':time.perf_counter()-ts,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[args.width,args.height],'samples':args.samples,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'output':str(out),'frames':[r['frame'] for r in receipt['frames']],'visual_final':False}))


if __name__=='__main__':main()
