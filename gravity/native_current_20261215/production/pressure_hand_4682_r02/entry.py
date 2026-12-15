"""Native authored hand insert, original F4682..4710. No raster inputs."""
import argparse,hashlib,json,math,os,re,sys,time
from pathlib import Path
import bpy,numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'origin_home_r01'))
import environment as E

OUTER='M115 -30 L232 -30 L232 39 Q237 54 263 62 Q284 66 299 85 Q303 91 315 93 Q333 91 338 112 L346 137 Q349 153 337 158 Q328 163 317 150 L305 139 Q300 130 289 128 L279 125 Q295 139 306 158 L326 198 Q335 223 319 230 Q303 236 294 215 L276 181 Q271 164 263 158 L253 151 Q264 174 277 207 L283 229 Q286 246 267 251 Q248 256 239 241 Q231 230 226 210 L216 173 L209 156 Q205 150 202 151 Q216 185 218 214 L220 228 Q222 245 204 250 Q188 253 179 240 Q170 229 171 212 L170 182 L168 161 Q166 150 164 153 L157 187 Q155 205 148 215 Q138 224 126 214 Q114 207 120 186 L124 170 L133 136 Q134 118 137 106 L141 91 Q133 75 127 64 Q120 47 119 30 Z'

CONTROLS=json.loads((HERE/'motion_controls.json').read_text())['native_displacement_fit']
BASE=np.array(CONTROLS['base_normalized']);COEFFICIENTS={x['frame']:np.array(x['coefficients']) for x in CONTROLS['frames']};FRAME=4682

def deform(q):
    q=np.asarray(q,dtype=float);normalized=q/CONTROLS['normalization'];r2=((normalized[:,None,:]-BASE[None,:,:])**2).sum(-1)
    delta=np.column_stack([r2*np.log(r2+1e-12),np.ones(len(q)),normalized])@COEFFICIENTS[FRAME]
    return q+delta

def points(path):return [(float(x)*2,float(y)*2) for x,y in deform(E.lib.path(path))]

def build(frame,args):
    global FRAME
    FRAME=frame
    scene=E.lib.init_scene('PRESSURE_RESTING_HAND',args,4682,4710)
    p=E.Draw('HAND_FLOOR_NATIVE')
    for j in range(65):
        t=j/64;col='#'+''.join(f'{round(a*(1-t)+b*t):02x}' for a,b in zip((27,30,49),(73,81,110)));y=-50+j*10
        p.poly([(-80,y),(1040,y),(1040,y+10.1),(-80,y+10.1)],col,-30)
    for x,y,w in [(74,470,65),(285,389,43),(670,313,37),(840,127,29)]:
        p.poly([(x-170,y+w),(x+210,y-52),(x+410,y-68),(x+5,y+5)],'#606D8D',-29,alpha=.12)
    p.flush()
    hand=E.Draw('RESTING_HAND_NATIVE');ink='#181B2B'
    def shape(path,col,z,stroke=None,width=1):hand.shape(points(path),col,z,stroke,width*2)
    def line(path,col,z,width=1):
        for part in re.findall('[Mm][^Mm]*',path):hand.stroke(points(part),col,width*2,z)
    # Native contour silhouettes cast the observed flat painted shadow.
    outline=E.lib.path(OUTER)
    for dx,dy,alpha,z in [(-12,10,.24,0),(-15,13,.22,.01),(-19,17,.20,.02),(-11,9,.75,.03)]:
        hand.poly([((float(x)+dx)*2,(float(y)+dy)*2) for x,y in deform(outline)],ink,z,alpha=alpha)
    shape(OUTER,'#DEE6F3',10,ink,2.1)
    shape('M121 -15 L136 -10 Q128 6 139 18 Q148 24 142 38 Q138 48 145 56 Q153 60 148 77 Q144 93 139 105 Q132 115 138 125 L132 139 L131 157 L124 176 L123 195 Q122 208 138 213 L150 205 Q145 222 132 215 Q117 211 120 188 L127 161 L133 136 Q133 118 137 106 L141 91 Q131 74 127 64 Q117 37 121 -15 Z','#62617C',10.1)
    shape('M166 113 Q177 114 177 127 L172 143 Q180 151 181 169 L183 196 Q184 215 195 223 L214 231 Q218 244 204 248 Q184 252 177 235 Q170 222 172 204 L170 181 L169 157 L164 147 L162 138 Z','#62617C',10.2)
    shape('M208 117 Q217 118 221 129 L217 139 Q234 147 239 167 Q240 183 250 198 L257 217 Q262 236 279 239 Q277 250 264 251 Q245 254 237 238 L225 205 L218 178 L211 161 L207 151 L210 141 Z','#62617C',10.3)
    shape('M248 119 Q254 118 261 127 L263 132 Q285 139 288 158 L295 181 L304 196 Q316 208 329 212 Q328 230 315 231 Q302 228 294 211 L277 180 Q270 163 263 158 L254 152 L251 137 Z','#62617C',10.4)
    shape('M273 92 Q283 90 297 97 L304 103 Q310 101 317 111 L326 131 L343 147 Q342 159 333 159 Q324 159 315 147 L304 138 L298 130 L284 125 L277 123 Q280 112 269 104 Z','#62617C',10.5)
    for path in ['M157 55 Q158 78 145 100','M174 62 Q169 88 163 104','M187 61 Q188 88 197 105','M203 63 Q215 87 230 101','M214 68 Q237 85 254 92']:
        line(path,'#B7C3D6',11,.45)
    for path in ['M165 129 Q169 139 168 153','M210 136 L216 153','M249 124 Q255 138 256 150','M274 103 Q285 105 290 113']:
        line(path,'#303449',11.1,.9)
    # Five individual visible nails, fitted to the same moving hand root.
    for path in [
        'M132 177 Q141 170 150 177 L151 187 Q144 194 133 189 Q129 185 132 177 Z',
        'M187 197 Q198 188 207 196 Q214 207 207 219 Q197 224 187 214 Q182 205 187 197 Z',
        'M250 201 Q261 194 272 201 Q278 211 272 224 Q261 230 251 220 Q246 210 250 201 Z',
        'M299 184 Q309 177 317 184 L324 198 Q322 207 311 208 Q302 203 299 193 Z',
        'M334 116 Q340 115 341 124 L346 139 Q344 143 340 138 L332 124 Q331 119 334 116 Z']:
        shape(path,'#9AB7D4',12,'#6C829B',.7)
    hand.flush();root=E.group('HAND_AND_CONTACT_SHADOW_ROOT',hand.objects,(560,80),0)
    root.scale=(1,1,1)
    scene['hand_pose_scope']='Observed five nail and two forearm controls; smooth native contour displacement, not a recovered physical camera'
    return scene

def source_hashes():
    base=HERE.parents[1];paths=['production/pressure_hand_4682_r02/entry.py','production/pressure_hand_4682_r02/motion_controls.json','production/origin_home_r01/environment.py','production/opening_monument_r01/art.py','production/opening_plaza_r01/entry.py','production/opening_plaza_r01/geometry.py','production/opening_impacts_r01/build_impacts.py']
    return [{'path':p,'sha256':hashlib.sha256((base/p).read_bytes()).hexdigest()} for p in sorted(paths)]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true');a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if any(f<4682 or f>4710 for f in frames):raise ValueError('Scope4682..4710 only')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True)
    receipt={'schema':'gravity-hand-native/2','scope':[4682,4710],'source_files':source_hashes(),'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'frames':[]}
    for f in frames:
        ts=time.perf_counter();scene=build(f,a);scene.frame_set(f);scene['native_checkpoint_is_single_frame']=True;scene['quality_status']='HOLD_CANDIDATE_NOT_FINAL';path=out/f'F{f:06d}.png';scene.render.filepath=str(path)
        if any(i.source=='FILE' and i.filepath for i in bpy.data.images):raise RuntimeError('Raster inputs forbidden')
        if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/f'HAND_F{f:06d}_NATIVE_CHECKPOINT.blend'),compress=True)
        bpy.ops.render.render(write_still=True);receipt['frames'].append({'frame':f,'path':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'size':[a.width,a.height],'samples':a.samples,'build_render_seconds':time.perf_counter()-ts,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'frames':frames,'visual_final':False}))
if __name__=='__main__':main()
