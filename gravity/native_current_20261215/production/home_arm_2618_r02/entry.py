"""Scoped native repair F2618..2654, over immutable origin_home_r01.

The prior environment, torso, camera, grass and lighting are built by their
pinned source. Only the labelled sleeve/hand gesture is replaced. Every new
contour below is authored native geometry; source pixels are never loaded.
"""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
HOME=HERE.parent/'origin_home_r01'
sys.path.insert(0,str(HOME))
spec=importlib.util.spec_from_file_location('frozen_home_arm_base',HOME/'entry.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
E,H=B.E,B.H
BASE_DRAW=E.Draw
BASE_MOTION=H.motion
INK='#201e31';SKIN='#ded6e3';SHADE='#b6aaca'
FLEX_KEYS=[(2597,0),(2620,0),(2627,.2),(2636,1),(2654,1)]
LABEL_KEYS=[(2597,0),(2608,0),(2614,1),(2626,2),(2654,2)]


class Source640(BASE_DRAW):
    """Author the new scoped views in the reviewed 640-wide coordinates."""
    def poly(self,pts,color,z=0,alpha=1,boost=1):
        if isinstance(pts,str):pts=E.lib.path(pts)
        return super().poly([(x*1.5,y*1.5) for x,y in pts],color,z,alpha,boost)


def native_sleeve(d):
    # Exact frozen hold sleeve, retained across the wrist-only transition.
    d.shape('M323 62 L403 59 L507 201 L379 301 L275 121 Z','#a6a1ad',16,INK,6)
    d.poly('M403 63 L507 201 L382 296 L372 278 L481 198 Z','#777486',16.2)
    d.stroke('M402 134 L441 204','#74717f',5,16.3)


def curled_wrist(q,f):
    dy=-15 if f==2641 else 0
    def move(path):return [(x,y+dy) for x,y in E.lib.path(path)]
    q.shape(move('M278 185 L314 163 Q328 172 333 188 L327 212 L295 218 Z'),SKIN,16.5,INK,4.3)
    q.poly(move('M318 170 L331 187 L327 211 L313 214 L314 196 Z'),SHADE,16.6)
    q.shape(move('M296 215 L319 211 L320 225 L314 235 L313 245 Q305 257 300 250 Q296 246 302 241 L301 232 Q295 226 296 215 Z'),SKIN,17,INK,4.3)
    q.poly(move('M313 216 L319 213 L320 225 L314 236 L310 242 L304 239 L307 229 Z'),SHADE,17.1)
    q.stroke(move('M302 240 Q306 246 312 245'),INK,2.6,17.3)


def held_open_hand(q):
    # Full source hand remains below the large sleeve until the actual curl.
    # The old generic small-finger hand is not retained for this scoped view.
    q.shape('M279 185 L314 164 Q328 174 334 187 L329 210 L299 217 Z',SKIN,16.5,INK,4.3)
    q.poly('M318 171 L332 187 L328 208 L314 213 L315 194 Z',SHADE,16.6)
    q.shape('M299 216 L328 211 L331 225 Q337 231 338 244 L341 261 L346 279 Q348 286 342 288 Q338 289 335 283 L330 257 L334 285 Q334 293 328 294 Q323 294 322 287 L316 260 L319 289 Q319 297 313 297 Q308 296 307 287 L303 262 L305 282 Q306 289 300 290 Q294 290 293 283 L289 257 L286 246 L287 233 Q285 224 291 223 L295 232 L295 239 L298 242 Z',SKIN,17,INK,4.1)
    q.poly('M317 216 L328 212 L332 226 L337 234 L338 245 L333 249 L326 237 L321 230 Z',SHADE,17.15)
    q.stroke('M301 236 Q312 230 324 235 M303 242 L306 249 M311 241 L315 249 M320 241 L325 250','#a595b3',1.5,17.3)


def reveal_low(q):
    q.shape('M222 39 Q239 32 259 53 Q279 70 291 91 L319 130 Q342 150 341 169 Q340 183 327 197 Q318 207 309 199 L289 187 L283 166 L256 138 L230 112 Q212 92 209 68 Q205 49 222 39 Z',SKIN,16,INK,4.5)
    q.poly('M239 42 Q264 57 283 81 L315 125 Q335 146 335 163 Q337 180 321 191 L308 187 Q322 172 317 160 L296 134 L268 105 L249 77 Z',SHADE,16.2)
    q.stroke('M298 149 Q300 139 309 135',INK,6,16.4)
    q.shape('M286 180 L296 179 L303 188 L310 188 L316 197 L310 204 L299 196 L288 192 L281 191 Z','#cec4d9',16.6,INK,3.2)


def folded_diagonal(q):
    q.shape('M225 34 Q246 30 267 51 L307 86 L346 119 Q368 132 372 151 Q374 164 356 172 L330 171 L310 166 L292 157 L279 141 L248 124 Q224 111 214 90 Q204 67 211 48 Z',SKIN,17,INK,4.5)
    q.poly('M237 37 Q260 43 279 62 L320 99 L349 120 Q365 137 362 154 Q359 164 346 166 L326 162 Q344 148 329 130 L301 114 L268 87 Z',SHADE,17.2)
    q.stroke('M290 99 Q309 107 331 107',INK,5.6,17.4)
    q.stroke('M291 109 Q302 125 321 137','#9d8dac',4.1,17.4)


def upward_hand(q):
    q.shape('M218 74 L233 78 L255 76 L273 76 L275 86 L267 96 L259 108 Q253 120 247 116 L251 100 L240 106 L223 120 Q218 124 213 119 Q211 115 216 111 L232 98 L213 110 Q202 122 196 116 Q192 112 200 105 L220 90 L202 99 Q195 103 194 97 Q195 92 207 85 Z',SKIN,16,INK,3.6)
    q.poly('M239 84 L259 82 L264 91 L255 102 L243 107 L235 101 Z',SHADE,16.2)
    q.stroke('M208 100 L223 88 M216 111 L235 95 M232 109 L244 96',INK,1.5,16.4)


def raised_horizontal(q):
    upward_hand(q)
    q.shape('M319 -22 L410 -22 Q407 5 394 23 Q377 46 347 59 L314 72 L273 85 Q247 91 224 82 Q214 77 219 64 L241 43 L275 22 Z',SKIN,17,INK,4.5)
    q.poly('M391 -11 L404 -9 Q396 17 375 35 L350 51 L311 65 L276 77 L244 80 Q269 69 286 56 L315 35 L341 10 Z',SHADE,17.2)
    q.stroke('M260 47 L288 25 L307 7',INK,5.9,17.4)
    q.stroke('M269 48 Q294 44 316 49','#998aa7',3.9,17.4)
    q.stroke('M306 21 L321 8 M315 20 L338 1','#998aa7',4.2,17.4)


def vertical(q,f):
    q.shape('M217 -28 L286 -28 L292 12 Q290 40 278 59 L271 75 L277 87 L289 105 L258 120 Q237 108 227 86 Q213 61 212 29 Z',SKIN,16,INK,4.4)
    q.poly('M260 -22 L285 -22 L290 12 Q286 46 274 63 L261 75 L272 90 L283 105 L268 112 L250 94 L240 73 Q261 70 263 49 Z',SHADE,16.2)
    if f in range(2647,2651):
        q.shape('M188 -32 L302 -32 L308 45 Q306 66 284 79 Q263 89 238 81 L214 70 L205 53 Z','#a6a1ad',17,INK,4.5)
        q.poly('M283 -32 L302 -32 L308 44 Q307 65 285 78 L266 82 Q285 66 286 48 Z','#85808f',17.2)
        q.stroke('M261 -13 L270 24','#787482',5,17.3)
    elif f==2651:
        q.shape('M280 55 L288 50 L294 59 L290 69 L284 74 L279 68 L276 60 Z',SKIN,16.6,INK,2.5)
        q.stroke('M284 56 L286 66 M289 55 L291 62',INK,1.2,16.8)
    elif f==2645:
        q.stroke('M236 -10 L236 6',INK,6.5,16.4)


def hanging_hand(q,f):
    dy=15 if f==2652 else 0
    def mv(path):return [(x,y+dy) for x,y in E.lib.path(path)]
    q.shape(mv('M283 111 Q296 112 305 123 L317 129 L325 141 L328 157 L327 173 Q324 179 320 173 L316 148 L317 178 Q313 186 307 179 L305 151 L306 179 Q301 185 297 178 L296 151 L296 174 Q291 180 287 173 L286 145 L283 153 Q278 158 277 151 L279 134 Z'),SKIN,16,INK,3.8)
    q.poly(mv('M304 126 L317 130 L325 141 L328 158 L326 170 L321 169 L314 144 L303 141 Z'),SHADE,16.2)
    for crease in ['M291 135 L291 146','M297 137 L299 148','M304 139 L307 150','M311 141 L315 152']:
        q.stroke(mv(crease),'#9686a5',1.6,16.5)


def final_fold(q,f):
    hanging_hand(q,f)
    if f==2652:
        contour='M239 34 Q257 30 280 47 L317 72 L367 93 Q392 104 403 124 Q413 146 396 156 Q380 165 360 155 L329 145 L309 133 L288 125 Q265 125 245 110 Q222 95 222 67 Q218 47 239 34 Z'
        shadow='M254 36 Q279 42 301 61 L331 84 L369 103 Q394 115 395 136 Q394 149 380 151 L359 145 L337 132 L312 117 Q295 104 277 83 Z'
        crease='M312 97 Q335 102 355 98'
        muscle='M314 109 Q328 121 348 128'
    else:
        contour='M239 34 Q258 29 281 44 L318 62 L369 78 Q397 89 410 107 Q426 131 408 142 Q390 151 371 145 L341 136 L316 120 L294 117 Q266 116 245 103 Q224 90 223 65 Q219 47 239 34 Z'
        shadow='M254 36 Q281 40 305 58 L338 75 L376 89 Q400 99 405 117 Q410 132 393 138 L376 136 L353 127 L328 112 Q306 99 286 80 Z'
        crease='M311 83 Q333 85 355 77'
        muscle='M315 96 Q332 107 359 112 M345 111 Q366 122 375 117'
    q.shape(contour,SKIN,17,INK,4.5);q.poly(shadow,SHADE,17.2)
    q.stroke(crease,INK,5.8,17.4);q.stroke(muscle,'#9a8aa8',4.2,17.4)
    q.stroke('M232 81 Q243 98 263 109',INK,3.8,17.4)


def repaired_arm(frame):
    q=Source640('REPAIRED_SOURCE_ARM_'+str(frame))
    if frame<2640:
        held_open_hand(q);state='SLEEVE_HOLD_WITH_COMPLETE_HAND'
    elif frame<=2641:
        # native_sleeve is authored at 960 coordinates, so keep its own batch.
        sleeve=BASE_DRAW('REPAIRED_GRAY_SLEEVE_NATIVE');native_sleeve(sleeve);sleeve.flush()
        curled_wrist(q,frame);state='SLEEVE_WRIST_CURL'
    elif frame==2642:reveal_low(q);state='UPPER_ARM_REVEAL'
    elif frame==2643:folded_diagonal(q);state='ELBOW_UP_DIAGONAL'
    elif frame==2644:raised_horizontal(q);state='FOREARM_LIFT_HAND_VISIBLE'
    elif frame<=2651:vertical(q,frame);state='RAISED_GRAY_SLEEVE' if 2647<=frame<=2650 else 'RAISED_BARE_ARM'
    else:final_fold(q,frame);state='FOREARM_FOLDED_ACROSS_CHEST'
    q.flush();return state


def build(frame,args):
    scene=E.lib.init_scene('HOME_ARM_SCOPED_R02',args,2618,2654)
    class FilteredDraw(BASE_DRAW):
        def poly(self,pts,color,z=0,alpha=1,boost=1):
            if self.name=='CHILD_TORSO_MACRO' and (4 if frame>=2640 else 5)<=z<8:return
            return super().poly(pts,color,z,alpha,boost)
        def stroke(self,pts,color='#292738',width=3,z=1,closed=False,alpha=1,boost=1):
            if self.name=='CHILD_TORSO_MACRO' and frame in (2643,2652):
                if z==10 or (z==9 and isinstance(pts,list) and len(pts)==2):return
            return super().stroke(pts,color,width,z,closed,alpha,boost)
    def corrected_motion(f,keys,smooth=False):
        if keys==FLEX_KEYS:return 0
        if keys==LABEL_KEYS:return 2
        return BASE_MOTION(f,keys,smooth)
    try:
        E.Draw=FilteredDraw;H.motion=corrected_motion;B.arm_study(frame)
    finally:E.Draw=BASE_DRAW;H.motion=BASE_MOTION
    state=repaired_arm(frame)
    scene.frame_set(frame);scene['source_global_frame']=frame;scene['reference_pixels_loaded']=False
    scene['quality_status']='SCOPED_CANDIDATE_HOLD';scene['native_checkpoint_is_single_frame']=True
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    return scene,state


def dependencies():
    paths=['opening_impacts_r01/build_impacts.py','opening_monument_r01/art.py','opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py','origin_home_r01/entry.py','origin_home_r01/environment.py','origin_home_r01/people.py','origin_home_r01/rooms.py']
    return [HERE/'entry.py']+[HERE.parent/p for p in paths]


def frame_list(spec):
    result=[]
    for part in spec.split(','):
        if ':' in part or '-' in part:
            a,b=map(int,part.replace('-',':').split(':'));result.extend(range(a,b+1))
        else:result.append(int(part))
    result=sorted(set(result));assert result and min(result)>=2618 and max(result)<=2654;return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',default='2618,2640,2642,2644,2648,2654');p.add_argument('--out',required=True,type=Path);p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=1);p.add_argument('--save-blend',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
    rec={'schema':'gravity-home-arm-scoped-native/2','scope':[2618,2654],'supersedes_only':'HOME373 frames2618..2654','status':'CANDIDATE_HOLD','approved_final_frames':0,'resolution':[a.width,a.height],'fps':30,'samples':a.samples,'threads':a.threads,'blender':bpy.app.version_string,'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','external_image_inputs':0,'source':{str(q.relative_to(HERE.parent)):hashlib.sha256(q.read_bytes()).hexdigest() for q in dependencies()},'requested_frames':frame_list(a.frames),'frames':[]}
    for f in rec['requested_frames']:
        t=time.monotonic();scene,state=build(f,a);r={'frame':f,'pose':state,'label_visible':f not in (2643,2652),'build_seconds':round(time.monotonic()-t,3),'objects':len(scene.objects)}
        if a.save_blend or f==rec['requested_frames'][0]:
            snap=a.out/f'HOME_ARM_R02_NATIVE_F{f:06d}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(snap),compress=True);r['native_snapshot']=str(snap)
        path=a.out/f'F{f:06d}.png';scene.render.filepath=str(path);t=time.monotonic();bpy.ops.render.render(write_still=True);r.update(png=str(path),png_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),render_seconds=round(time.monotonic()-t,3));rec['frames'].append(r);(a.out/'native_execution_receipt.json').write_text(json.dumps(rec,indent=2)+'\n');print('HOME_ARM_R02_FRAME '+json.dumps(r),flush=True)

if __name__=='__main__':main()
