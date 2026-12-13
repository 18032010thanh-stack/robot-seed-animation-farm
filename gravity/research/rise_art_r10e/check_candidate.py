"""Build, evaluate, save and replay authored V1 R10E art; never render."""
import argparse
import ast
import hashlib
import importlib.util
import json
import math
import resource
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
GRAVITY=HERE.parents[1]
sys.path[:0]=[str(HERE),str(GRAVITY),str(GRAVITY/'legacy_contours')]
import bpy
from mathutils import Vector
import native_canvas
sys.modules['ink']=native_canvas
import character_native as art
assert Path(art.__file__).resolve()==HERE/'character_native.py'
from volumetric.character import build_actor,set_pose
from volumetric.materials import make_materials
from volumetric import illustration


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_hashes():
    frozen=json.loads((HERE/'baseline_receipt.json').read_text())['source_sha256']
    actual={p:sha(GRAVITY/p) for p in frozen}
    assert actual==frozen,'Production runtime changed after baseline capture'
    return actual


def protected_source():
    old=(HERE/'baseline_character_native.py').read_text()
    new=(HERE/'character_native.py').read_text()
    names=['wide_camera','_world','wide_layout','late_load_offsets',
           '_connected_neck_bridge','_owned_cuff_neck_contours','_surface_reflection']
    trees=[{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(s).body
            if isinstance(n,ast.FunctionDef)} for s in (old,new)]
    for name in names:assert trees[0][name]==trees[1][name],name
    start='    # The far foot is observed between the trouser cuff'
    end='    # One broad folded shirt front bridges the visible legs.'
    a=old[old.index(start):old.index(end)]
    b=new[new.index(start):new.index(end)]
    # Only name the already-existing upper-trouser path so the hem can use
    # its unchanged entry. Normalize that refactor to prove literal parity.
    first=b.index('    far_trouser_outline=')
    stop=b.index("'Z']",first)+4
    literal=b[first:stop].split('=',1)[1]
    b=b[:first]+b[stop+1:]
    b=b.replace('    path(far_trouser_outline,\n','    path('+literal+',\n',1)
    assert a==b,'Protected lower-art coordinates/materials/order differ'
    arm='    # The far sleeve has a rounded lit upper plane'
    assert old[old.index(arm):]==new[new.index(arm):], 'Cuffs/arms/head drawing changed'
    return {'functions':names,'lower_art_normalized_sha256':hashlib.sha256(a.encode()).hexdigest(),
            'only_lower_refactor':'Name unchanged upper-trouser outline; path argument literal parity',
            'far_sleeve_near_hand_cuffs_head_tail_sha256':hashlib.sha256(old[old.index(arm):].encode()).hexdigest(),
            'head_module_sha256':sha(GRAVITY/'head_native.py'),
            'head_track_sha256':sha(GRAVITY/'rise_head_track.py')}


def serial(value):
    if isinstance(value,dict):return {k:serial(v) for k,v in value.items()}
    if isinstance(value,(tuple,list,Vector)):return [serial(v) for v in value]
    return value


def matrix_values(matrix):return [float(x) for row in matrix for x in row]


def snapshot(scene,rig,camera,f):
    scene.frame_set(f);bpy.context.view_layer.update()
    return [*matrix_values(rig.matrix_world),*matrix_values(camera.matrix_world),
            *[x for b in rig.pose.bones for x in matrix_values(b.matrix)]]


def curve(start,q,t):
    p=[start,q[:2],q[2:4],q[4:6]]
    w=[(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3]
    return tuple(sum(w[j]*p[j][i] for j in range(4)) for i in range(2))


def flatten(path):
    pts=[tuple(path[:2])]
    for part in path[2:]:
        if part=='Z':break
        if len(part)==6:
            start=pts[-1];pts.extend(curve(start,part,j/24) for j in range(1,25))
        else:pts.append(tuple(part))
    return pts


def signed_area(points):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))*.5


def polygon_crossings(points):
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    edges=list(zip(points,points[1:]+points[:1]));count=0
    for i,(a,b) in enumerate(edges):
        for j,(c,d) in enumerate(edges[i+2:],i+2):
            if i==0 and j==len(edges)-1:continue
            if cross(a,b,c)*cross(a,b,d)<-1e-8 and cross(c,d,a)*cross(c,d,b)<-1e-8:count+=1
    return count


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--frames',default='8058:8117')
    ap.add_argument('--blend',type=Path,required=True)
    ap.add_argument('--receipt',type=Path,default=HERE/'native_geometry_receipt.json')
    ap.add_argument('--no-save',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    frames=list(range(*[int(x)+int(i==1) for i,x in enumerate(args.frames.split(':'))])) if ':' in args.frames else [int(x) for x in args.frames.split(',')]
    assert all(8058<=f<=8117 for f in frames)
    before=runtime_hashes();protected=protected_source();start=time.monotonic()
    spec=importlib.util.spec_from_file_location('retained_r10d_art',HERE/'baseline_character_native.py')
    baseline=importlib.util.module_from_spec(spec);spec.loader.exec_module(baseline)
    for f in range(8058,8118):
        assert art.wide_camera(f)==baseline.wide_camera(f)
        assert art.wide_layout(f)==baseline.wide_layout(f)
        assert art.late_load_offsets(f)==baseline.late_load_offsets(f)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.fps=30;scene.frame_start=8058;scene.frame_end=8117
    actor=build_actor(make_materials());rig=actor['rig']
    for f in range(8058,8118):
        scene.frame_set(f)
        set_pose(actor,f,'rise',keyframe=True)
    active=[None];guides={};sections={};boundaries={};details={};art_checks=[];staged_collections=[]
    raw_guide=art._shared_garment_guides;raw_section=art._shared_shoulder_section
    raw_bridge=art._connected_neck_bridge;raw_build=illustration.build_frame
    def record_guide(sleeve,front,section,trouser):
        r=raw_guide(sleeve,front,section,trouser);p=r['front_surface']
        assert tuple(p[4][-2:])==tuple(section['visible_hem_join'])
        assert section['hem_intersection']['intersection_error']<1.e-6
        assert tuple(p[5][-2:])==tuple(front[5][-2:])
        assert tuple(p[6][-2:])==tuple(front[6][-2:])
        attach=curve(p[4][-2:],p[5],.72)
        assert math.dist(attach,r['hem_attach'])<1e-9
        for name,q in [('front',p),('return',r['hem_return_fill'])]:
            points=flatten(q)
            assert abs(signed_area(points))>1.,(active[0],name,'collapsed')
            if polygon_crossings(points):
                failure={'frame':active[0],'name':name,'path':q,'flattened':points,
                         'guide':r,'section':section}
                (args.blend.parent/'boundary_failure.json').write_text(json.dumps(failure,indent=2)+'\n')
            assert not polygon_crossings(points),(active[0],name,'self-intersection')
        r['shared_hem_attachment_error']=math.dist(attach,r['hem_attach'])
        r['front_area_design_px2']=abs(signed_area(flatten(p)))
        r['return_area_design_px2']=abs(signed_area(flatten(r['hem_return_fill'])))
        sections[active[0]]=serial(section)
        guides[active[0]]=serial(r);return r
    def record_section(*a):
        r=raw_section(*a);sections[active[0]]=serial(r)
        assert r['glint_count_preserved']==2
        assert len(r['neck_glint'])==4 and len(r['shoulder_glint'])==4
        return r
    def record_bridge(*a):
        r=raw_bridge(*a);head=a[1];overlap=head[2]-math.dist(r[-1][-2:],head[:2])
        assert overlap>1.
        boundaries[active[0]]={'neck_head_overlap_design_px':overlap,'bridge':serial(r)}
        return r
    def record_build(scene,actor,f,design_camera=None):
        active[0]=f
        before_pose=[*matrix_values(rig.matrix_world),*[x for b in rig.pose.bones for x in matrix_values(b.matrix)]]
        state=raw_build(scene,actor,f,design_camera=design_camera)
        after_pose=[*matrix_values(rig.matrix_world),*[x for b in rig.pose.bones for x in matrix_values(b.matrix)]]
        assert before_pose==after_pose
        details[f]=state['details'];maximum=0.;vertices=0;sample_rows=[]
        for obj,d in zip(state['objects'],state['details']):
            obj['gravity_source_art_module']='research/rise_art_r10e/character_native.py'
            obj['gravity_source_art_lineage']='V1 exactR10D + isolatedR10E shared hem/shoulder section'
            obj['gravity_visual_approval']='NOT_RENDERED_NOT_APPROVED'
            ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
            points=[ev.matrix_world@v.co for v in mesh.vertices]
            assert all(all(math.isfinite(v) for v in q) for q in points)
            indices=list(range(0,len(points),max(1,len(points)//16)))
            for i in indices:
                maximum=max(maximum,(illustration._project(state['design_camera'],points[i])[0]-Vector(d['source_xy'][i])).length)
            sample_rows.append((obj.name,indices,[list(points[i]) for i in indices]))
            vertices+=len(points);ev.to_mesh_clear()
        assert maximum<.01
        assert state['receipt']['max_relative_art_area_error']<1e-5
        assert state['receipt']['minimum_inverse_skin_determinant']>=.08
        assert state['receipt']['maximum_absolute_bind_coordinate_m']<8.
        samples[f]=sample_rows
        art_checks.append({'frame':f,'art_objects':len(state['objects']),'finite_vertices':vertices,
            'maximum_reprojection_design_px':maximum,
            'max_relative_art_area_error':state['receipt']['max_relative_art_area_error'],
            'minimum_inverse_skin_determinant':state['receipt']['minimum_inverse_skin_determinant'],
            'maximum_absolute_bind_coordinate_m':state['receipt']['maximum_absolute_bind_coordinate_m'],
            'rig_pose_unchanged_by_art':True})
        print('R10E_NATIVE_FRAME',json.dumps(art_checks[-1]),flush=True)
        # Keep already-checked states as native datablocks while constructing
        # the next one. Relink every collection before visibility/save/replay.
        # This avoids evaluating thousands of unrelated modifiers on every
        # new mesh; it changes this checker, not production baking or geometry.
        scene.collection.children.unlink(state['collection'])
        staged_collections.append(state['collection'])
        return state
    art._shared_garment_guides=record_guide;art._shared_shoulder_section=record_section
    art._connected_neck_bridge=record_bridge;illustration.build_frame=record_build
    samples={}
    def pose(f):active[0]=f;set_pose(actor,f,'rise')
    hybrid=illustration.bake_illustration(scene,None,actor,frames,pose_callback=pose)
    for collection in staged_collections:scene.collection.children.link(collection)
    scene.frame_set(frames[0]);bpy.context.view_layer.update()
    illustration.verify_native_animation(hybrid,scene)
    camera=hybrid['design_camera'];scene.camera=camera
    assert not [im.name for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE')]
    poses={f:snapshot(scene,rig,camera,f) for f in range(8058,8118)}
    visible={f:sorted(o.name for o in s['objects']) for f,s in hybrid['states'].items()}
    all_names={n for names in visible.values() for n in names}
    pose_error=skin_error=0.;blend_sha=None
    if not args.no_save:
        scene_name=scene.name;rig_name=rig.name;camera_name=camera.name
        scene.frame_set(frames[0]);args.blend.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend),compress=True);blend_sha=sha(args.blend)
        bpy.ops.wm.open_mainfile(filepath=str(args.blend),use_scripts=False)
        scene=bpy.data.scenes[scene_name];rig=bpy.data.objects[rig_name];camera=bpy.data.objects[camera_name]
        for f in reversed(range(8058,8118)):
            actual=snapshot(scene,rig,camera,f)
            pose_error=max(pose_error,max(abs(a-b) for a,b in zip(actual,poses[f])))
        for f in reversed(frames):
            scene.frame_set(f);bpy.context.view_layer.update()
            assert sorted(n for n in all_names if not bpy.data.objects[n].hide_render)==visible[f]
            for name,indices,expected in samples[f]:
                obj=bpy.data.objects[name];ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
                for i,p in zip(indices,expected):skin_error=max(skin_error,(ev.matrix_world@mesh.vertices[i].co-Vector(p)).length)
                ev.to_mesh_clear()
        for f in (8057,8118):
            scene.frame_set(f);assert not any(not bpy.data.objects[n].hide_render for n in all_names)
        assert pose_error<1e-6 and skin_error<1e-6
    assert runtime_hashes()==before
    out={'schema':'gravity.rise.r10e.native-art.v1',
        'status':'ISOLATED_NATIVE_BUILD_RELOAD_VERIFIED_ACTUAL_GITHUB_REQUIRED' if not args.no_save else 'PILOT_NATIVE_GEOMETRY_ONLY',
        'baseline_run':49096600989,'baseline_SID':'eeb40db4a0f48b9a5d525aa5d8352f66c518a1655ef3711c9839bc75639658c6',
        'candidate_sha256':sha(HERE/'character_native.py'),'checker_sha256':sha(Path(__file__)),
        'runtime_hashes_before':before,'runtime_unchanged':True,'protected_source':protected,
        'frames':frames,'frame_count':len(frames),'native_art_checks':art_checks,
        'all60_camera_layout_load_controls_equal_baseline':True,
        'checker_staging':'Checked art collections temporarily unlinked during construction; all relinked before visibility/save/reload',
        'all60_root_bone_replay_max':pose_error,'art_replay_max_m':skin_error,
        'glint_and_hem_sections':sections,'garment_guides':guides,'neck_boundaries':boundaries,
        'saved_blend':str(args.blend) if not args.no_save else None,'saved_blend_sha256':blend_sha,
        'saved_blend_bytes':args.blend.stat().st_size if not args.no_save else 0,
        'blender_version':bpy.app.version_string,'bone_count':len(rig.data.bones),
        'elapsed_seconds':time.monotonic()-start,'peak_memory_mib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024.,
        'render_calls':0,'external_image_inputs':0,'G1':False,'G2':False,'G3':False,
        'limits':['Geometry/projection/reload is not image likeness or motion approval.',
          'This saved scene verifies isolated art and rig; actual room/FX/contact integration remains a later canary.',
          'Head/camera/body pose controls and lower-art/cuff geometry remain the exactR10D baseline.',
          'The owning front hem and shoulder-return highlights intentionally change; no claim of preserved torso artwork.']}
    args.receipt.write_text(json.dumps(out,indent=2)+'\n')
    print('R10E_NATIVE_COMPLETE',json.dumps({k:out[k] for k in ['status','candidate_sha256','frame_count','elapsed_seconds','peak_memory_mib','all60_root_bone_replay_max','art_replay_max_m']}),flush=True)


if __name__=='__main__':main()
