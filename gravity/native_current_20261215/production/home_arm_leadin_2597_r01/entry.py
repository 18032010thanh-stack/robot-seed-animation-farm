"""Native F2597..2617 hand lead-in, using the unchanged reviewed R02 hand.

The macro shot begins at2597. The hand is held through2617, while the original
label remains blank before2614 and reads1 from2614. One native scene contains
all21 frames; only the original label visibility changes. No reference pixels
or audio are read. The existing corrected2618..2654 segment is unchanged.
"""
import argparse, hashlib, importlib.util, json, os, sys, time
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
BASE=Path(os.environ.get('GRAVITY_NATIVE_PRODUCTION_ROOT',str(HERE.parent))).resolve()
HOME=BASE/'origin_home_r01'
sys.path.insert(0,str(HOME))
spec=importlib.util.spec_from_file_location('frozen_arm_leadin_home',HOME/'entry.py')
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

def held_open_hand(q):
    # Full source hand remains below the large sleeve until the actual curl.
    # The old generic small-finger hand is not retained for this scoped view.
    q.shape('M279 185 L314 164 Q328 174 334 187 L329 210 L299 217 Z',SKIN,16.5,INK,4.3)
    q.poly('M318 171 L332 187 L328 208 L314 213 L315 194 Z',SHADE,16.6)
    q.shape('M299 216 L328 211 L331 225 Q337 231 338 244 L341 261 L346 279 Q348 286 342 288 Q338 289 335 283 L330 257 L334 285 Q334 293 328 294 Q323 294 322 287 L316 260 L319 289 Q319 297 313 297 Q308 296 307 287 L303 262 L305 282 Q306 289 300 290 Q294 290 293 283 L289 257 L286 246 L287 233 Q285 224 291 223 L295 232 L295 239 L298 242 Z',SKIN,17,INK,4.1)
    q.poly('M317 216 L328 212 L332 226 L337 234 L338 245 L333 249 L326 237 L321 230 Z',SHADE,17.15)
    q.stroke('M301 236 Q312 230 324 235 M303 242 L306 249 M311 241 L315 249 M320 241 L325 250','#a595b3',1.5,17.3)

def build(args):
    scene=E.lib.init_scene('HOME_ARM_LEADIN_2597_R01',args,2597,2617)
    label=BASE_DRAW('ORIGINAL_LABEL_ONE')
    class FilteredDraw(BASE_DRAW):
        def poly(self,pts,color,z=0,alpha=1,boost=1):
            if self.name=='CHILD_TORSO_MACRO' and 5<=z<8:return
            return super().poly(pts,color,z,alpha,boost)
        def stroke(self,pts,color='#292738',width=3,z=1,closed=False,alpha=1,boost=1):
            if self.name=='CHILD_TORSO_MACRO' and z==10:
                return label.stroke(pts,color,width,z,closed,alpha,boost)
            return super().stroke(pts,color,width,z,closed,alpha,boost)
    def held_motion(frame,keys,smooth=False):
        if keys==FLEX_KEYS:return 0
        if keys==LABEL_KEYS:return 1
        return BASE_MOTION(frame,keys,smooth)
    try:
        E.Draw=FilteredDraw;H.motion=held_motion
        B.arm_study(2617)
    finally:
        E.Draw=BASE_DRAW;H.motion=BASE_MOTION
    label.flush()
    assert label.objects,'Original label1 must be an explicit visibility group'
    for obj in label.objects:
        for frame,hidden in [(2597,True),(2613,True),(2614,False),(2617,False)]:
            obj.hide_render=hidden
            obj.keyframe_insert(data_path='hide_render',frame=frame)
        for curve in obj.animation_data.action.fcurves:
            for point in curve.keyframe_points:point.interpolation='CONSTANT'
    hand=Source640('REVIEWED_R02_HELD_HAND_UNCHANGED')
    held_open_hand(hand);hand.flush()
    scene['reference_pixels_loaded']=False
    scene['quality_status']='SCOPED_CANDIDATE_HOLD'
    scene['native_checkpoint_is_single_frame']=False
    scene['native_animation_scope']='2597:2617'
    scene['label_visibility_schedule']='blank2597:2613;1at2614:2617'
    scene['geometry_origin']='Exact unchanged Source640 and held_open_hand from home_arm_2618_r02'
    assert not [i for i in bpy.data.images if i.source=='FILE']
    assert not [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    scene.frame_set(2597)
    return scene,label.objects


def dependencies():
    paths=['opening_impacts_r01/build_impacts.py','opening_monument_r01/art.py',
           'opening_plaza_r01/entry.py','opening_plaza_r01/geometry.py',
           'origin_home_r01/entry.py','origin_home_r01/environment.py',
           'origin_home_r01/people.py','origin_home_r01/rooms.py']
    return {'home_arm_leadin_2597_r01/entry.py':HERE/'entry.py',**{p:BASE/p for p in paths}}


def frame_list(spec):
    result=[]
    for part in spec.split(','):
        if ':' in part or '-' in part:
            a,b=map(int,part.replace('-',':').split(':'));result.extend(range(a,b+1))
        else:result.append(int(part))
    result=sorted(set(result))
    assert result and min(result)>=2597 and max(result)<=2617
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',required=True);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
    p.add_argument('--samples',type=int,default=16);p.add_argument('--threads',type=int,default=2)
    p.add_argument('--save-blend',action='store_true')
    p.add_argument('--skip-local-checkpoint',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
    frames=frame_list(a.frames)
    rec={'schema':'gravity-home-arm-leadin-native/1','scope':[2597,2617],
         'status':'CANDIDATE_HOLD','approved_final_frames':0,
         'resolution':[a.width,a.height],'fps':30,'samples':a.samples,'threads':a.threads,
         'blender':bpy.app.version_string,'backend':'github' if os.getenv('GITHUB_ACTIONS') else 'cloud',
         'source':{k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in dependencies().items()},
         'external_image_inputs':0,'requested_frames':frames,
         'one_scene_build_per_batch':True,'geometry_shared_with_unchanged_R02':True,'frames':[]}
    t=time.monotonic();scene,labels=build(a);rec['scene_build_seconds']=round(time.monotonic()-t,3)
    rec['scene_objects']=len(scene.objects)
    if a.skip_local_checkpoint:
        assert not os.getenv('GITHUB_ACTIONS'),'Production native checkpoint is mandatory'
        rec['native_snapshot']=None
        rec['checkpoint_note']='Bounded Cloud keypose canary preserves frozen source and PNGs; full native checkpoint remains mandatory on GitHub.'
    else:
        snap=a.out/'HOME_ARM_LEADIN_2597_R01_NATIVE.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(snap),compress=True)
        rec['native_snapshot']={'path':str(snap),'sha256':hashlib.sha256(snap.read_bytes()).hexdigest(),
                               'all21_frames_have_native_animation':True}
    for f in frames:
        scene.frame_set(f)
        assert all(obj.hide_render==(f<2614) for obj in labels)
        path=a.out/f'F{f:06d}.png';scene.render.filepath=str(path);t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        row={'frame':f,'pose':'UNCHANGED_R02_HELD_OPEN_HAND',
             'original_label':'blank' if f<2614 else '1','png':str(path),
             'png_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
             'render_seconds':round(time.monotonic()-t,3)}
        rec['frames'].append(row)
        (a.out/'native_execution_receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
        print('HOME_ARM_LEADIN_FRAME '+json.dumps(row),flush=True)


if __name__=='__main__':main()
