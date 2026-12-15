"""Bounded F820..853 portrait correction after measured + visual QA.

Frozen shared geometry/animation is preserved. Local native material and ink
layers correct observed face brightness/thin contour; no reference pixels load.
"""
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'opening_monument_r01'/'entry.py'
sp=importlib.util.spec_from_file_location('frozen_monument_r06',BASE);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
A=M.A;lib=A.lib;PL=A.PL


def build(args):
    s=M.portrait(args)
    old_to_new={'#ded8e5':'#c8c0d0','#aaa2c1':'#9f96b6','#262233':'#21192f','#e4dfeb':'#cec6d8','#aaa4be':'#9b93ae','#b7aec6':'#a59bb7','#b3a9c3':'#a097b2'}
    changed=[];cache={}
    for ob in list(bpy.data.objects):
        if not ob.name.startswith('FRONTAL_PROTAGONIST') or ob.type!='MESH':continue
        for slot in ob.material_slots:
            mat=slot.material
            if mat is None or not mat.use_nodes:continue
            em=next((n for n in mat.node_tree.nodes if n.type=='EMISSION'),None)
            if em is None:continue
            rgba=tuple(em.inputs[0].default_value)
            for old,new in old_to_new.items():
                if max(abs(x-y) for x,y in zip(rgba,lib.rgba(old)))<1e-5:
                    key=(mat.name,new)
                    if key not in cache:
                        nm=mat.copy();nm.name=mat.name+'_PORTRAIT_R07';next(n for n in nm.node_tree.nodes if n.type=='EMISSION').inputs[0].default_value=lib.rgba(new);cache[key]=nm
                    slot.material=cache[key];changed.append({'object':ob.name,'from':old,'to':new});break
    if not any(v['from']=='#ded8e5' for v in changed):raise RuntimeError('Expected frozen face material was not found')
    # Frozen R06 used exact equality between float32 node colors and Python
    # float values, so its intended bronze gradients were never applied.
    # Match with tolerance and create the actual native shader locally.
    for mat in list(bpy.data.materials):
        if not mat.use_nodes:continue
        em=next((n for n in mat.node_tree.nodes if n.type=='EMISSION'),None)
        if em is None:continue
        rgba=tuple(em.inputs[0].default_value)
        for original,low,high in [('#9b612d','#b17a36','#291e23'),('#96612f','#ae7635','#261c22'),('#6d3e23','#4a2c20','#130f16')]:
            if max(abs(x-y) for x,y in zip(rgba,lib.rgba(original)))<1e-5:A.gradient(mat,low,high);break
    ink='#21192f'
    p=A.Art('PORTRAIT_R07_INK_CONTOUR');p.ring(644,313,119,118,ink,6.4,13.1,n=180)
    p.stroke('M533 347 Q555 406 615 424 Q694 443 742 375','#efbd7e',2.1,13.3)
    p.stroke('M606 275 Q624 272 645 274 M685 277 L719 284',ink,6.0,15)
    p.stroke('M644 356 L669 358',ink,5.6,15);p.flush()
    # Retain the exact frozen blink timing and pupil aperture keys. Extra lid
    # strokes share the same visible windows, not an independent approximation.
    op=A.Art('PORTRAIT_R07_OPEN_LIDS');op.stroke('M608 302 L638 304 M688 307 L714 312',ink,5.7,15);op.flush()
    for ob in op.objects:
        for frame,hide in [(820,False),(835,False),(836,True),(842,True),(843,False),(853,False)]:ob.hide_render=hide;ob.keyframe_insert('hide_render',frame=frame)
    cp=A.Art('PORTRAIT_R07_CLOSED_LIDS');cp.stroke('M607 307 Q620 315 639 308 M688 313 Q701 321 715 316',ink,4.9,15);cp.flush()
    for ob in cp.objects:PL.visible_between(ob,836,842)
    s['material_correction_audit']=json.dumps(changed)
    s['source_reference_pixels_loaded']=False;s['quality_status']='HOLD_CANDIDATE_NOT_FINAL';s['frozen_blink_preserved']='closed836..842; opening843..845; open846'
    return s,changed


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=2);ap.add_argument('--save-native',action='store_true');ap.add_argument('--no-denoise',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);frames=sorted(set(map(int,a.frames.split(','))))
    if any(f<820 or f>853 for f in frames):raise ValueError('Portrait correction only F820..853')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True);ev=out/'native_evidence';ev.mkdir(exist_ok=True);s,changes=build(a);s.frame_set(frames[0])
    receipt={'schema':'gravity-native-portrait-r07/1','source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'frozen_entry_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),'backend':'github' if os.environ.get('GITHUB_ACTIONS') else 'cloud','reference_pixels_loaded':False,'visual_final':False,'material_changes':changes,'frames':[]}
    if a.save_native:bpy.ops.wm.save_as_mainfile(filepath=str(ev/'PORTRAIT_R07_ANIMATED_NATIVE.blend'),check_existing=False)
    for f in frames:
        s.frame_set(f);p=out/f'F{f:06d}.png';s.render.filepath=str(p);t=time.perf_counter();bpy.ops.render.render(write_still=True);receipt['frames'].append({'frame':f,'path':p.name,'render_wall_seconds':time.perf_counter()-t,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[a.width,a.height],'samples':a.samples,'visual_final':False});(ev/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'output':str(out),'frames':frames,'visual_final':False}))


if __name__=='__main__':main()
