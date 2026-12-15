"""Native pressure-foot insert, source F4291..4298; no image inputs."""
import argparse,hashlib,json,math,os,random,re,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'origin_home_r01'))
import environment as E

INK='#171522'

def floor(frame):
    p=E.Draw('PRESSURE_FLOOR_NATIVE')
    # Procedural painted depth: distant blue room and warm foreground stone.
    for j in range(76):
        y=-80+j*10;t=max(0,min(1,(y-60)/500))
        if y<88:
            a,b=(29,33,56),(57,53,72);u=(y+80)/168
        else:a,b=(143,112,108),(126,93,91);u=t
        col='#'+''.join(f'{round(x*(1-u)+v*u):02x}' for x,v in zip(a,b))
        p.poly([(-120,y),(1080,y),(1080,y+10.1),(-120,y+10.1)],col,-50)
    rng=random.Random(4291)
    for i in range(70):
        x=rng.uniform(-40,1000);y=rng.uniform(-30,100);r=rng.uniform(3,22)
        p.ellipse(x,y,r,r*.8,'#58617D',-49,alpha=rng.uniform(.015,.10),n=20)
    # Soft contact basin and visible stone seams are independent geometry.
    for i in range(9):
        p.ellipse(471,294,437+i*2.2,111+i*1.2,'#382B37',-45+i*.01,alpha=.025,n=180)
    cracks=[('M-30 209 L76 208 L170 223 L217 214 L281 221 L336 208 L382 213 L418 201 L463 208 L499 192 L540 196 L583 183 L625 192 L675 184 L721 198 L764 197 L816 213 L860 207 L924 226 L1000 230',3.5),
            ('M175 223 Q64 256 45 297 Q17 321 66 350 L133 367',5),
            ('M-50 390 L89 367 L175 388 L267 397 L334 409 L381 419 L252 576',9),
            ('M388 583 L447 437 L491 416 L563 411 L614 428 L651 422 L718 444 L808 413 L853 412 L909 386 L1000 393',9),
            ('M523 569 L565 456',14),('M664 550 L677 467',18),('M883 151 L875 163',4)]
    for index,(path,w) in enumerate(cracks):
        pts=E.lib.path(path)
        for k,alpha in [(3.0,.025),(2.1,.05),(1.45,.12),(1,.45)]:
            p.stroke(pts,'#2E2530',w*k,-40+index*.1+(3-k)*.01,alpha=alpha)
        p.stroke([(x+4,y+3) for x,y in pts],'#CBAA9B',w*.3,-38+index*.1,alpha=.52)
    for x,y,rx,ry in [(254,362,123,15),(665,369,113,16)]:
        for i in range(8):p.ellipse(x,y,rx+i*3,ry+i*1.2,'#352A32',-30+i*.01,alpha=.045,n=80)
    p.flush()
    E.material_grain(p,[key[0] for key in p.materials],scale=36,strength=.09)

def feet(frame):
    p=E.Draw('BARE_FEET_AND_TROUSERS_NATIVE')
    foot_left='M319 207 Q324 228 301 251 Q282 274 247 292 L225 306 Q193 325 191 350 Q188 367 218 374 L268 377 Q318 370 370 350 L449 330 Q468 326 464 306 L457 269 Q450 241 436 218 Z'
    foot_right='M632 209 Q650 227 632 257 Q621 279 601 301 Q576 320 571 339 Q562 356 572 369 Q582 380 619 381 L687 380 Q718 375 731 359 Q738 344 750 336 Q774 328 769 305 L760 269 Q746 241 747 218 Z'
    p.shape(foot_left,'#BCB9C9',10,INK,12)
    p.shape(foot_right,'#BAB7C8',10,INK,12)
    p.shape('M322 218 L341 218 Q348 249 370 267 Q388 279 411 278 Q400 302 366 295 Q337 291 330 272 L321 245 Z','#91879F',10.2,None)
    p.shape('M654 222 L673 220 Q685 250 703 268 L727 279 Q718 302 690 295 Q660 289 650 271 L646 250 Z','#91879F',10.2,None)
    p.shape('M200 347 Q240 351 271 349 L321 337 L378 319 L442 299 L450 316 L369 342 Q315 363 267 370 L221 368 L198 361 Z','#8E829F',10.3,None)
    p.shape('M576 351 Q617 360 672 353 L716 344 L732 328 L743 337 Q737 353 725 363 Q715 375 686 376 L616 376 L580 370 Z','#81728F',10.3,None)
    # Warm right-hand rim, built as nested translucent strokes, stays on feet.
    for path in ['M420 220 Q414 241 426 261 Q439 280 439 304','M730 214 Q727 242 740 265 Q751 285 751 308']:
        for w,a in [(20,.06),(14,.13),(8,.35),(4,.7)]:p.stroke(path,'#F3BD65',w,11+(20-w)*.001,alpha=a)
    toes=[('M228 308 Q243 303 255 313',8),('M245 311 Q259 307 270 319',8),('M265 315 Q279 311 291 324',8),('M286 322 Q300 318 309 328',8),
          ('M610 312 Q624 308 636 318',9),('M630 313 Q645 310 655 321',9),('M650 317 Q665 312 676 323',9),('M672 321 Q686 315 694 326',9)]
    for path,w in toes:p.stroke(path,'#817194',w,12)
    for path in ['M243 316 L219 332','M259 319 L241 337','M278 324 L264 344','M297 329 L286 351','M325 327 L318 348',
                 'M615 320 L599 337','M635 323 L620 340','M655 326 L642 343','M676 327 L666 344']:
        p.stroke(path,'#817194',6.5,12.1)
    # Broad trouser cuffs overlap the ankles as in all eight source frames.
    left='M238 -40 L430 -40 L461 146 Q472 173 456 198 Q445 216 428 223 Q392 235 347 234 L309 233 Q283 230 273 210 Q265 198 262 178 Z'
    right='M547 -40 L742 -40 L777 142 Q789 168 777 190 Q770 207 752 215 Q711 228 666 226 L625 222 Q602 218 591 201 Q582 184 580 167 Z'
    for path in [left,right]:p.shape(path,'#5A585F',20,INK,11)
    p.shape('M254 -40 L274 -40 L303 163 Q305 182 329 196 L322 213 L295 203 L280 181 Z','#3E3E4D',20.1,None)
    p.shape('M280 -40 L316 -40 L327 160 L346 192 L413 204 L400 217 L334 218 L307 194 Z','#68646B',20.2,None)
    p.shape('M567 -40 L589 -40 L618 166 L640 183 L630 201 L608 192 L594 173 Z','#3F3F4D',20.1,None)
    p.shape('M596 -40 L632 -40 L644 161 L666 189 L735 201 L719 214 L656 211 L628 190 Z','#69666B',20.2,None)
    for path in ['M417 -40 L442 154 Q450 178 430 200','M735 -40 L758 154 Q767 177 749 196']:
        for w,a in [(18,.07),(12,.15),(6,.5),(2,.9)]:p.stroke(path,'#DCAA5C',w,21+(18-w)*.001,alpha=a)
    for path in ['M289 182 L310 193','M331 195 L353 197','M373 193 L396 188','M412 180 L427 170','M609 172 L625 179','M644 184 L667 187','M687 185 L708 181','M729 174 L746 164']:
        p.stroke(path,'#3F3D4A',6.5,22)
    p.flush();E.material_grain(p,['#5A585F','#BCB9C9','#BAB7C8'],scale=95,strength=.025)
    root=E.group('FEET_NATIVE_CONTACT_ROOT',p.objects,(480,370),0)
    # Source has only a very small camera drift over this eight-frame insert.
    t=(frame-4291)/7;root.location.x-=t*2;root.location.y-=t*.3

def dust(frame):
    p=E.Draw('FOOT_CONTACT_DUST_NATIVE');t=frame-4291
    for x,y,rx in [(227,362,119),(651,369,149)]:
        pts=[]
        for i in range(90):
            a=math.pi*.15+i/89*math.pi*1.8;pts.append((x+math.cos(a)*rx,y+math.sin(a)*19))
        p.stroke(pts,'#E0C5B7',.65,9,alpha=.42)
    rng=random.Random(9)
    for i in range(23):
        x=rng.uniform(122,780);y=rng.uniform(335,389);p.ellipse(x,y-t*.22,rng.uniform(.5,1.6),rng.uniform(.4,1.3),'#EBD7C6',9.2,alpha=.5,n=10)
    p.flush()

def build(frame,args):
    s=E.lib.init_scene('BARE_FEET_PRESSURE',args,4291,4298);s.cycles.use_denoising=True;floor(frame);feet(frame);dust(frame);return s

def source_hashes():
    base=HERE.parents[1];paths=['production/pressure_feet_4291_r01/entry.py','production/origin_home_r01/environment.py','production/opening_monument_r01/art.py','production/opening_plaza_r01/entry.py','production/opening_plaza_r01/geometry.py','production/opening_impacts_r01/build_impacts.py']
    return [{'path':p,'sha256':hashlib.sha256((base/p).read_bytes()).hexdigest()} for p in sorted(paths)]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if any(f<4291 or f>4298 for f in frames):raise ValueError('Scope4291..4298 only')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    receipt={'schema':'gravity-feet-native/1','scope':[4291,4298],'source_files':source_hashes(),'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    for f in frames:
        ts=time.perf_counter();s=build(f,a);s.frame_set(f);s['native_checkpoint_is_single_frame']=True;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL';p=out/f'F{f:06d}.png';s.render.filepath=str(p)
        if any(i.source=='FILE' and i.filepath for i in bpy.data.images):raise RuntimeError('Raster inputs forbidden')
        if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'FEET_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True);receipt['frames'].append({'frame':f,'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[a.width,a.height],'samples':a.samples,'build_render_seconds':time.perf_counter()-ts,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'frames':frames,'visual_final':False}))
if __name__=='__main__':main()
