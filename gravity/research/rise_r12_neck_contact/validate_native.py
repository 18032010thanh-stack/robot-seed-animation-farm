"""Check all60 section contours and eight saved native states, never render."""
import argparse
import ast
import hashlib
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry
driver,art,illustration=entry.load()
ROOT=entry.ROOT
import bpy
from volumetric.character import build_actor,set_pose,_rise_targets,_skeleton
from volumetric.materials import make_materials

# The original seven canaries plus a holdout where source stays closed but
# a gap-only contact driver would have reopened. This is build-only proof.
VALIDATION_FRAMES=tuple(sorted(set(entry.RISK_FRAMES+(8117,))))


def load_baseline():
    spec=importlib.util.spec_from_file_location('retained_r10e_character',ROOT/'character_native.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


class Context:
    clips=[]
    def save(self):pass
    def restore(self):pass
    def new_path(self):pass
    def move_to(self,*args):pass
    def line_to(self,*args):pass
    def curve_to(self,*args):pass
    def close_path(self):pass
    def clip(self):pass


class Sink:
    def __init__(self):self.c=Context()
    def path(self,*args,**kwargs):pass
    def grad(self,*args,**kwargs):return None


class Captured(Exception):pass


def flatten(path):
    points=[tuple(path[:2])]
    for q in path[2:]:
        if q=='Z':break
        if len(q)==6:
            start=points[-1]
            points.extend(art._cubic_point(start,q,k/24) for k in range(1,25))
        else:points.append(tuple(q))
    return points


def contour_metrics(path):
    points=flatten(path)
    area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))*.5
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    edges=list(zip(points,points[1:]+points[:1]));crossings=0
    for i,(a,b) in enumerate(edges):
        for j,(c,d) in enumerate(edges[i+2:],i+2):
            if i==0 and j==len(edges)-1:continue
            if cross(a,b,c)*cross(a,b,d)<-1.e-8 and cross(c,d,a)*cross(c,d,b)<-1.e-8:
                crossings+=1
    return {'area_design_px2':abs(area),'proper_boundary_crossings':crossings}


def protect():
    old=(ROOT/'character_native.py').read_text();new=(HERE/'character_native.py').read_text()
    functions=('_surface_reflection','wide_camera','_world','wide_layout','late_load_offsets',
        '_connected_neck_bridge','_shared_garment_guides','_visible_return_region',
        '_visible_hem_join','_owned_cuff_neck_contours')
    trees=[{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(s).body
            if isinstance(n,ast.FunctionDef)} for s in (old,new)]
    for name in functions:
        if trees[0][name]!=trees[1][name]:raise RuntimeError('Protected source changed: '+name)
    lower='    # The far foot is observed between the trouser cuff'
    stop='    # One broad folded shirt front bridges the visible legs.'
    tail='    # The far sleeve has a rounded lit upper plane'
    for label,a,b in [('lower',old[old.index(lower):old.index(stop)],new[new.index(lower):new.index(stop)]),
                      ('arms_and_head',old[old.index(tail):],new[new.index(tail):])]:
        if a!=b:raise RuntimeError('Protected '+label+' drawing changed')
    return {'functions_unchanged':list(functions),'lower_legs_unchanged':True,
            'far_sleeve_near_hand_head_drawings_unchanged':True}


def all_contours(scene):
    baseline=load_baseline();camera=illustration._design_camera(scene)
    results=[]
    def capture(module,f,controls):
        held={};raw=module._shared_garment_guides;reflection=module._surface_reflection
        def stop(sleeve,front,section,trouser):
            held['guide']=raw(sleeve,front,section,trouser);held['section']=section
            raise Captured()
        module._shared_garment_guides=stop;module._surface_reflection=lambda *a,**kw:None
        try:module.draw_character(Sink(),f,controls)
        except Captured:pass
        finally:module._shared_garment_guides=raw;module._surface_reflection=reflection
        if not held:raise RuntimeError('Contour capture did not reach shared section')
        return held
    for f in range(8058,8118):
        if art.wide_layout(f)!=baseline.wide_layout(f):raise RuntimeError('Pose changed')
        _,controls=art.wide_layout(f);_,markers,_=_skeleton(_rise_targets(f))
        xy,_=illustration._project(camera,markers['head'])
        controls['Skull']=(xy.x,xy.y,controls['Skull'][2])
        candidate=capture(art,f,controls);old=capture(baseline,f,controls)
        if candidate['guide']!=old['guide']:
            raise RuntimeError(f'Protected front/hem return geometry changed at F{f}')
        section=candidate['section'];metrics={}
        for name in ('neck_surface','shoulder_surface'):
            metrics[name]=contour_metrics(section[name])
            baseline_metrics=contour_metrics(old['section'][name])
            metrics[name]['baseline_boundary_crossings']=baseline_metrics['proper_boundary_crossings']
            # R10E's closing cap under the head already contains one
            # covered crossing. This test prevents additional crossings;
            # it does not relabel that retained cap as a clean polygon.
            if (metrics[name]['proper_boundary_crossings']>baseline_metrics['proper_boundary_crossings']
                    or metrics[name]['area_design_px2']<=1.e-4):
                print('CONTOUR_DIAGNOSTIC '+json.dumps({'frame':f,'name':name,
                    'baseline_metrics':contour_metrics(old['section'][name]),
                    'candidate':section[name],'baseline':old['section'][name]}))
                raise RuntimeError(f'Invalid {name} contour at F{f}: {metrics[name]}')
        results.append({'frame':f,'fold':section['pose_owned_fold'],
            'contours':metrics,'hem_geometry_matches_R10E':True})
    bpy.data.objects.remove(camera,do_unlink=True)
    return results


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--contours-only',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.out.mkdir(parents=True,exist_ok=True);start=time.monotonic()
    protected=protect();bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.resolution_percentage=100;scene.render.fps=30
    scene.frame_start=8058;scene.frame_end=8117
    contours=all_contours(scene)
    receipt={'version':entry.VERSION,'source_sha256':entry.source_id(),
        'source_closure':entry.source_closure(),'runtime':bpy.app.version_string,
        'status':'NATIVE_CONSTRUCTION_CHECK_ONLY_NOT_VISUAL_APPROVAL',
        'protected':protected,'all60_contours':contours,'render_calls':0,
        'G1':False,'G2':False,'G3':False,'final_approved_frames_added':0}
    if not args.contours_only:
        actor=build_actor(make_materials());rig=actor['rig']
        camera=illustration._design_camera(scene);scene.camera=camera
        for f in range(8058,8118):
            scene.frame_set(f);set_pose(actor,f,'rise',keyframe=True)
        hybrid=illustration.bake_illustration(scene,camera,actor,VALIDATION_FRAMES)
        replay=illustration.verify_native_animation(hybrid,scene)
        if any(im.source in {'FILE','MOVIE','SEQUENCE'} for im in bpy.data.images):
            raise RuntimeError('External images in native candidate')
        states={f:state['receipt'] for f,state in hybrid['states'].items()}
        receipt.update({'native_frames':list(VALIDATION_FRAMES),'hybrid':hybrid['receipt'],
            'state_receipts':states,'bone_count':len(rig.data.bones),
            'external_reference_images':0,'native_replay':replay})
        blend=args.out/'RISE_R12_RISK_KEYS_BUILD_ONLY.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
        rig_name=rig.name
        expected={}
        for f in VALIDATION_FRAMES:
            scene.frame_set(f);bpy.context.view_layer.update()
            expected[f]=tuple(float(v) for b in rig.pose.bones for row in b.matrix for v in row)
        # Saved visibility/rig identities are checked from actual file read.
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        restored=bpy.context.scene;restored_rig=bpy.data.objects[rig_name]
        rows=[]
        for f in VALIDATION_FRAMES:
            restored.frame_set(f);bpy.context.view_layer.update()
            visible=[o for o in restored.objects if o.get('gravity_hybrid_version')
                     and not o.hide_render]
            if not visible:raise RuntimeError(f'No saved visible art at F{f}')
            row={'frame':f,'visible_native_art_objects':len(visible),
                 'bone_count':len(restored_rig.data.bones)}
            actual=tuple(float(v) for b in restored_rig.pose.bones for row in b.matrix for v in row)
            error=max(abs(a-b) for a,b in zip(actual,expected[f]))
            if error>1.e-6:raise RuntimeError(f'Saved pose differs at F{f}: {error}')
            row['saved_pose_matrix_max_error']=error
            if any(o.get('gravity_source_frame') not in (None,f) for o in visible):
                raise RuntimeError(f'Another art state visible at F{f}')
            rows.append(row)
        receipt['saved_replay']=rows
        receipt['saved_blend']={'name':blend.name,'sha256':hashlib.sha256(blend.read_bytes()).hexdigest(),
                                'bytes':blend.stat().st_size}
    receipt['elapsed_seconds']=time.monotonic()-start
    output=args.out/'native_receipt.json'
    output.write_text(json.dumps(receipt,indent=2)+'\n')
    print('RISE_R12_NATIVE_CHECK '+json.dumps({'receipt':str(output),
        'source_sha256':receipt['source_sha256'],'frames':receipt.get('native_frames',[]),
        'contours':len(contours),'render_calls':0,'elapsed_seconds':receipt['elapsed_seconds']}))


if __name__=='__main__':main()
