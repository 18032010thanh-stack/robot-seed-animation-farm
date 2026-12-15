"""Native horizontal shin/bone insert, F4542..4566 and F4596..4610."""
import argparse,hashlib,json,math,os,random,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'origin_home_r01'))
import environment as E
INK='#181522'

def pigment(p,base_color,cold,warm,scale=4):
    """Native noise-based pigment, no baked or external image textures."""
    key=next(k for k in p.materials if k[0]==base_color);mat=p.materials[key]
    nt=mat.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION');tc=nt.nodes.new('ShaderNodeTexCoord')
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2.5;noise.inputs['Roughness'].default_value=.65
    nt.links.new(tc.outputs['Generated'],noise.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.28;ramp.color_ramp.elements[0].color=E.lib.rgba(cold);ramp.color_ramp.elements[1].position=.72;ramp.color_ramp.elements[1].color=E.lib.rgba(warm)
    nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],em.inputs[0])

def background(frame):
    p=E.Draw('LEG_CHAMBER_WALL_NATIVE');p.poly([(-100,-100),(1060,-100),(1060,216),(-100,216)],'#564A54',-60)
    # Left warm pool and right cool depth, with native irregular pigment islands.
    rng=random.Random(4542)
    for i in range(180):
        x=rng.uniform(-40,700);y=rng.uniform(-40,176);w=rng.uniform(2,9);h=rng.uniform(3,24)
        pts=[(x-w,y-h),(x+w*.3,y-h*.8),(x+w,y-h*.25),(x+w*.4,y+h),(x-w*.7,y+h*.6)]
        p.poly(pts,rng.choice(['#A98856','#A27A52','#B18C55','#685B57']),-59+i*.0001,alpha=.25)
    for i,x in enumerate([35,157,285,412,542,674,804,920]):
        for w,a in [(12,.06),(7,.13),(2,.3)]:p.stroke([(x,-30),(x+2,180)],'#29263C',w,-57+(12-w)*.01+i*.001,alpha=a)
    p.poly([(-40,177),(1000,177),(1000,223),(-40,218)],'#59413E',-56)
    for y,col,a in [(215,'#9F8885',.4),(223,'#6C6372',.3),(230,'#D2B5A0',.2)]:p.stroke([(-50,y),(1040,y+2)],col,8,-55+y*.001,alpha=a)
    p.flush();pigment(p,'#564A54','#34374E','#9A7B65',3.8)
    # A directional translucent wash cools the right wall without image masks.
    q=E.Draw('LEG_WALL_COOL_WASH')
    for j in range(40):
        x=440+j*16;q.poly([(x,-100),(x+16.1,-100),(x+16.1,214),(x,214)],'#1D284A',-54,alpha=min(.8,j/40*.8))
    q.flush()
    p=E.Draw('LEG_FLOOR_NATIVE');p.poly([(-60,222),(1020,222),(1020,620),(-60,620)],'#9B8180',-50)
    # Recessed floor patch underneath the knee, with softly layered edges.
    path='M-35 323 L95 329 L141 319 L201 332 L270 321 L339 329 L401 316 L476 325 L532 316 L602 324 L685 311 L750 322 L797 345 L837 357 Q857 376 827 395 L786 417 L724 424 L666 437 L607 441 L550 451 L472 449 L409 461 L333 454 L280 460 L228 452 L180 451 L117 438 L89 422 L45 409 L2 408 L-20 386 Z'
    p.poly(path,'#6C5861',-47,alpha=.25)
    for k,a in [(17,.025),(11,.06),(7,.15),(3.2,.55)]:p.stroke(E.lib.path(path),'#342736',k,-46+(17-k)*.01,closed=True,alpha=a)
    cracks=['M-40 286 L58 297 L98 307 L163 309','M708 324 L759 314 L805 304 L838 309 L886 287','M-50 466 L89 427','M129 590 L247 467 L293 451','M721 467 L770 524 L787 581','M817 373 L912 408 L1010 426','M840 324 L910 315 L974 304']
    for i,path2 in enumerate(cracks):
        pts=E.lib.path(path2)
        for k,a in [(13,.02),(8,.07),(4,.4)]:p.stroke(pts,'#382B36',k,-43+i*.1+(13-k)*.005,alpha=a)
        p.stroke([(x+3,y-3) for x,y in pts],'#C4AA99',2,-42+i*.1,alpha=.65)
    for i in range(9):p.ellipse(510,393,292+i*3,38+i*1.5,'#29212B',-35+i*.01,alpha=.04,n=130)
    for x,y,rx,ry in [(309,444,17,8),(293,451,11,3),(338,439,6,4)]:p.ellipse(x,y,rx,ry,'#382B36',-33,n=32)
    p.flush();pigment(p,'#9B8180','#80676E','#B09186',4.8)

def limb(frame):
    p=E.Draw('HORIZONTAL_SHIN_AND_FOOT_NATIVE')
    foot='M553 245 Q574 237 593 246 L804 332 Q828 341 820 360 Q817 380 805 379 L688 352 L622 350 L561 360 Z'
    p.shape(foot,'#C1BDCE',10,INK,11)
    p.poly('M562 268 L604 279 L641 284 L710 316 L792 345 L800 362 L688 340 L625 338 L564 345 Z','#D3CAD9',10.2)
    p.poly('M562 338 L630 333 L686 326 L796 352 L807 370 L687 350 L620 350 L561 360 Z','#978AA9',10.3)
    for path in ['M566 255 Q578 250 599 261 L795 342','M497 -30 Q523 17 505 63']:
        for w,a in [(23,.04),(15,.11),(9,.35),(4,.8)]:p.stroke(path,'#F6B75C',w,11+(23-w)*.002,alpha=a)
    for path in ['M760 339 L750 350','M776 345 L768 355','M789 352 L784 361']:
        p.stroke(path,'#A99AB8',4,12)
    trouser='M306 65 L477 -35 L512 -20 Q536 13 518 65 L408 243 L551 245 L557 269 L562 374 Q562 390 550 393 L247 406 Q222 404 208 389 Q188 371 188 345 Q186 325 204 292 L281 105 Z'
    p.shape(trouser,'#7A747A',20,INK,12)
    p.poly('M300 85 L311 104 L217 309 Q206 336 221 356 Q227 374 246 379 L553 367 L555 382 L248 398 Q223 400 209 379 Q195 360 198 341 L208 309 Z','#535260',20.2)
    p.poly('M320 91 L467 -24 L497 -16 Q513 11 501 48 L387 248 L376 262 L397 267 L550 269 L552 366 L269 377 Q239 376 228 354 Q217 338 225 314 Z','#858087',20.3)
    # Overlapping shirt hem and cropped front arm establish the same pose.
    p.shape('M91 -40 L477 -40 L437 70 L384 146 Q302 83 241 58 L102 9 L82 83 L70 155 L52 220 L42 269 Q67 270 78 294 Q89 315 61 331 L-30 365 L-40 -40 Z','#BDBACA',23,INK,11)
    p.poly('M106 -35 L191 -35 L434 86 L383 129 Q305 73 243 48 L109 2 Z','#9D99A8',23.1)
    p.poly('M339 27 L362 34 L375 76 L350 61 Z','#95909F',23.2)
    p.poly('M-25 288 L47 307 L57 323 L-25 352 Z','#8C839B',23.2)
    p.stroke('M52 99 Q59 143 36 203','#81758F',5,24)
    for path in ['M457 0 L445 23','M433 39 L420 60','M410 77 L397 98','M532 286 L535 302','M536 315 L537 333','M538 346 L539 365']:
        p.stroke(path,'#4F4959',5,24)
    for path in ['M391 253 L550 260','M43 271 Q59 272 65 288']:
        for w,a in [(18,.06),(11,.16),(5,.65)]:p.stroke(path,'#F4B65B',w,24.5+(18-w)*.001,alpha=a)
    p.flush();E.material_grain(p,['#7A747A','#858087','#BDBACA','#C1BDCE'],scale=80,strength=.035)
    root=E.group('LEG_INSERT_ACTOR_ROOT',p.objects,(820,330),0)
    if frame>=4596:root.scale=(1.065,1.05,1)
    # Very slight image-plane drift is kept separate from anatomy.
    t=(frame-4542)/24 if frame<4596 else (frame-4596)/14
    root.location.x-=t*5;return root

BONE='M280 307 Q271 301 264 310 Q257 318 261 326 Q257 334 257 340 Q256 352 269 353 Q282 346 297 348 L478 358 Q495 359 502 367 Q512 372 513 364 Q502 353 507 342 Q507 335 499 337 Q476 343 455 339 L307 318 Q290 317 280 307 Z'

def bone(frame):
    p=E.Draw('CHALK_SHIN_BONE_NATIVE');shift=-(frame-4542)/24*2.5 if frame<4596 else -(frame-4596)/14*2.5
    def pts(path):return [(x+shift,y) for x,y in E.lib.path(path)]
    p.poly(pts(BONE),'#DDEDE5',42,alpha=.5,boost=1.15 if frame==4560 else .9)
    p.stroke(pts(BONE),'#E0F0E6',1.2,43,closed=True,boost=1.25)
    paths=['M280 295 Q290 306 321 308 L497 329','M279 301 Q300 312 329 314 L500 333','M271 309 Q315 323 366 325 L498 341','M270 347 Q318 343 372 352 L490 359','M269 351 Q304 349 350 354 L486 363','M279 357 Q327 353 375 362 L471 366']
    for i,path in enumerate(paths):
        arr=pts(path);rng=random.Random(60+i);arr=[(x+rng.uniform(-.6,.6),y+rng.uniform(-.6,.6)) for x,y in arr]
        p.stroke(arr,'#D4E9DD',.75,43.1+i*.01,alpha=.75,boost=1.2)
    p.ring(280+shift,297,4.8,5.8,'#D4E9DD',.8,43.5,n=30)
    rng=random.Random(17)
    for i in range(110):
        x=rng.uniform(259,510)+shift;y=rng.uniform(306,369);p.ellipse(x,y,rng.uniform(.2,.8),.35,'#CDDFD7',43.6+i*.00001,alpha=.35,n=8)
    fractured=frame>=4560
    if fractured:
        intensity=3.8 if frame==4560 else .95
        p.stroke(pts('M394 302 L398 309 L392 318 L392 345 L386 359 L390 364 L386 376'),'#E8FFF0',2.0 if frame==4560 else .85,45,boost=intensity)
        if frame==4560:
            p.ellipse(392+shift,342,77,82,'#EAFCEB',44.5,alpha=.3,n=96,boost=2.0)
            p.stroke(pts('M391 321 L400 325 M389 351 L381 356'),'#E8FFF0',.8,45.2,boost=3)
    p.flush()
    # A native spatial alpha gradient gives the translucent bone a soft core.
    mat=p.materials[next(k for k in p.materials if k[0]=='#DDEDE5')]
    nt=mat.node_tree;mix=next(n for n in nt.nodes if n.type=='MIX_SHADER')
    tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0])
    sub=nt.nodes.new('ShaderNodeMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=.45;nt.links.new(sep.outputs['Y'],sub.inputs[0])
    absolute=nt.nodes.new('ShaderNodeMath');absolute.operation='ABSOLUTE';nt.links.new(sub.outputs[0],absolute.inputs[0])
    ramp=nt.nodes.new('ShaderNodeMapRange');ramp.clamp=True;ramp.inputs['From Min'].default_value=.03;ramp.inputs['From Max'].default_value=.45;ramp.inputs['To Min'].default_value=.72;ramp.inputs['To Max'].default_value=.16;nt.links.new(absolute.outputs[0],ramp.inputs['Value']);nt.links.new(ramp.outputs[0],mix.inputs[0])
    if frame==4560:
        gm=p.materials[next(k for k in p.materials if k[0]=='#EAFCEB')];gn=gm.node_tree
        gmixer=next(n for n in gn.nodes if n.type=='MIX_SHADER');gt=gn.nodes.new('ShaderNodeTexCoord');gd=gn.nodes.new('ShaderNodeVectorMath');gd.operation='DISTANCE';gd.inputs[1].default_value=(.5,.5,0);gflat=gn.nodes.new('ShaderNodeVectorMath');gflat.operation='MULTIPLY';gflat.inputs[1].default_value=(1,1,0);gn.links.new(gt.outputs['Generated'],gflat.inputs[0]);gn.links.new(gflat.outputs[0],gd.inputs[0])
        gr=gn.nodes.new('ShaderNodeMapRange');gr.clamp=True;gr.inputs['From Min'].default_value=0;gr.inputs['From Max'].default_value=.5;gr.inputs['To Min'].default_value=.20;gr.inputs['To Max'].default_value=0;gn.links.new(gd.outputs['Value'],gr.inputs[0]);gn.links.new(gr.outputs[0],gmixer.inputs[0])
    root=E.group('BONE_INSERT_ROOT',p.objects,(820,330),0)
    if frame>=4596:root.scale=(1.065,1.05,1)

def build(frame,args):
    s=E.lib.init_scene('PRESSURE_SHIN_BONE',args,4542,4610);s.cycles.use_denoising=True;background(frame);limb(frame)
    if frame in (4559,4560):
        p=E.Draw('EXACT_TWO_FRAME_DARK_ACCENT');p.poly([(-50,-50),(1010,-50),(1010,590),(-50,590)],'#060D24',36,alpha=.95 if frame==4560 else .92);p.flush()
    bone(frame);return s

def source_hashes():
    base=HERE.parents[1];paths=['production/pressure_leg_4542_r01/entry.py','production/origin_home_r01/environment.py','production/opening_monument_r01/art.py','production/opening_plaza_r01/entry.py','production/opening_plaza_r01/geometry.py','production/opening_impacts_r01/build_impacts.py']
    return [{'path':p,'sha256':hashlib.sha256((base/p).read_bytes()).hexdigest()} for p in sorted(paths)]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if any(not(4542<=f<=4566 or 4596<=f<=4610) for f in frames):raise ValueError('Scope4542..4566 or4596..4610 only')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    receipt={'schema':'gravity-shin-native/1','source_intervals':[[4542,4566],[4596,4610]],'source_files':source_hashes(),'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    for f in frames:
        ts=time.perf_counter();s=build(f,a);s.frame_set(f);s['native_checkpoint_is_single_frame']=True;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL';p=out/f'F{f:06d}.png';s.render.filepath=str(p)
        if any(i.source=='FILE' and i.filepath for i in bpy.data.images):raise RuntimeError('Raster inputs forbidden')
        if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'SHIN_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True);receipt['frames'].append({'frame':f,'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[a.width,a.height],'samples':a.samples,'build_render_seconds':time.perf_counter()-ts,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'frames':frames,'visual_final':False}))
if __name__=='__main__':main()
