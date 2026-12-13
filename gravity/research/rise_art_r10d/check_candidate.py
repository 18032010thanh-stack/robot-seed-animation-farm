"""Evaluate all60 native art states without rendering or editing runtime."""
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
from volumetric.illustration import build_frame,_project


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_hashes():
    record=json.loads((HERE/'baseline_receipt.json').read_text())
    actual={name:sha(GRAVITY/name) for name in record['source_sha256']}
    assert actual==record['source_sha256'],'Frozen runtime differs from recorded baseline'
    return actual


def protected_source():
    old=(HERE/'baseline_character_native.py').read_text()
    new=(HERE/'character_native.py').read_text()
    # Real foot and lower-leg drawing code remains byte-identical, including
    # its coordinates, colors, width controls and contact layer ordering.
    start='    # The far foot is observed between the trouser cuff'
    end='    # One broad folded shirt front bridges the visible legs.'
    old_lower=old[old.index(start):old.index(end)]
    new_lower=new[new.index(start):new.index(end)]
    assert old_lower==new_lower
    names=('wide_camera','_world','wide_layout','late_load_offsets',
           '_connected_neck_bridge')
    trees=[]
    for text in (old,new):
        trees.append({node.name:ast.dump(node,include_attributes=False)
                      for node in ast.parse(text).body if isinstance(node,ast.FunctionDef)})
    for name in names:assert trees[0][name]==trees[1][name],name
    assert old.count('draw_head(p,hx,hy,r,source_frame=frame)')==1
    assert new.count('draw_head(p,hx,hy,r,source_frame=frame)')==1
    return {'protected_functions':list(names),'lower_art_sha256':hashlib.sha256(old_lower.encode()).hexdigest(),
            'head_draw_call_unchanged':True,'lower_art_byte_identical':True}


def matrix_tuple(matrix):
    return tuple(float(x) for row in matrix for x in row)


def curve_point(start,curve,t):
    # Independent polynomial check of the shared hem attachment.
    w=(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3
    p=(start,curve[:2],curve[2:4],curve[4:6])
    return tuple(sum(w[j]*p[j][i] for j in range(4)) for i in range(2))


def evaluated_points(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=ev.to_mesh()
    result=[ev.matrix_world@v.co for v in mesh.vertices]
    ev.to_mesh_clear()
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=HERE/'native_geometry_receipt.json')
    parser.add_argument('--frames',default='8058:8117')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if ':' in args.frames:
        first,last=map(int,args.frames.split(':'));frames=list(range(first,last+1))
    else:frames=[int(x) for x in args.frames.split(',')]
    assert all(8058<=f<=8117 for f in frames)
    before=runtime_hashes();protected=protected_source();started=time.monotonic()
    spec=importlib.util.spec_from_file_location('r10c_art_baseline',HERE/'baseline_character_native.py')
    baseline=importlib.util.module_from_spec(spec);spec.loader.exec_module(baseline)
    guides={};owners={};guide_function=art._shared_garment_guides
    owner_function=art._owned_cuff_neck_contours
    def record_guide(sleeve,front):
        result=guide_function(sleeve,front)
        expected=curve_point(front[4][-2:],front[5],.72)
        assert math.dist(expected,result['hem_attach'])<1.e-9
        assert tuple(result['hem_return_edge'][:2])==tuple(front[5][-2:])
        result['attachment_check_error']=math.dist(expected,result['hem_attach'])
        guides[frame]=result
        return result
    def record_ownership(sleeve,neck,U):
        result=owner_function(sleeve,neck,U);s=tuple(sleeve[3][-2:])
        assert tuple(result['neck_ink'][:2])==s
        assert tuple(result['U_ink'][:2])==s
        assert 'Z' not in result['U_ink'] and 'Z' not in result['neck_ink']
        assert result['U_fill'][-1]=='Z'
        owners[frame]=result
        return result
    art._shared_garment_guides=record_guide
    art._owned_cuff_neck_contours=record_ownership
    reports=[]
    for frame in frames:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene;scene.frame_set(frame)
        scene.render.resolution_x=1920;scene.render.resolution_y=1080
        scene.render.fps=30
        assert art.wide_camera(frame)==baseline.wide_camera(frame)
        assert art.wide_layout(frame)==baseline.wide_layout(frame)
        assert art.late_load_offsets(frame)==baseline.late_load_offsets(frame)
        actor=build_actor(make_materials());set_pose(actor,frame,'rise')
        root_before=matrix_tuple(actor['rig'].matrix_world)
        head_before=matrix_tuple(actor['head'].matrix_world)
        bones_before={b.name:matrix_tuple(b.matrix) for b in actor['rig'].pose.bones}
        state=build_frame(scene,actor,frame);camera=state['design_camera'];scene.camera=camera
        bpy.context.view_layer.update()
        assert root_before==matrix_tuple(actor['rig'].matrix_world)
        assert head_before==matrix_tuple(actor['head'].matrix_world)
        assert bones_before=={b.name:matrix_tuple(b.matrix) for b in actor['rig'].pose.bones}
        maximum_error=0.;samples=0;finite_vertices=0;bounds=[float('inf')]*3+[-float('inf')]*3
        domains={}
        for obj,detail in zip(state['objects'],state['details']):
            obj['gravity_source_art_module']='research/rise_art_r10d/character_native.py'
            obj['gravity_source_art_lineage']='V1 R11 + R10C baseline + isolated R10D garment candidate'
            obj['gravity_visual_approval']='NOT_RENDERED_NOT_APPROVED'
            assert any(mod.type=='ARMATURE' and mod.object==actor['rig'] for mod in obj.modifiers)
            points=evaluated_points(obj)
            assert all(all(math.isfinite(v) for v in point) for point in points)
            finite_vertices+=len(points)
            for axis in range(3):
                bounds[axis]=min(bounds[axis],min(point[axis] for point in points))
                bounds[axis+3]=max(bounds[axis+3],max(point[axis] for point in points))
            for i in range(0,len(points),max(1,len(points)//24)):
                error=(_project(camera,points[i])[0]-Vector(detail['source_xy'][i])).length
                maximum_error=max(maximum_error,error);samples+=1
            domain=detail['anatomical_domain'];domains[domain]=domains.get(domain,0)+1
        receipt=state['receipt']
        assert maximum_error<.01
        assert receipt['max_relative_art_area_error']<1.e-5
        assert receipt['minimum_inverse_skin_determinant']>=.08
        assert receipt['maximum_absolute_bind_coordinate_m']<8.
        assert len(actor['rig'].data.bones)==58
        images=[im.name for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE')]
        assert not images
        g=guides[frame];o=owners[frame]
        row={'frame':frame,'native_art_objects':len(state['objects']),
             'native_art_triangles':receipt['native_art_triangles_after'],
             'evaluated_finite_vertices':finite_vertices,'reprojection_sample_count':samples,
             'maximum_reprojection_design_pixels':maximum_error,
             'relative_art_area_error':receipt['max_relative_art_area_error'],
             'minimum_inverse_skin_determinant':receipt['minimum_inverse_skin_determinant'],
             'maximum_absolute_bind_coordinate_m':receipt['maximum_absolute_bind_coordinate_m'],
             'support_depth_span_m':receipt['support_depth_span_m'],
             'semantic_domains':domains,'root_head_bones_unchanged':True,
             'camera_and_input_controls_match_baseline':True,'world_bounds':bounds,
             'guide_length':g['length'],'hem_attach_error':g['attachment_check_error'],
             'shared_cuff_junction':o['junction'],'open_U_ink_no_hidden_closure':True,
             'hem_return_tip':g['hem_return_edge'][2][-2:],
             'force_crease_start':g['force_crease'][:2],
             'force_crease_end':g['force_crease'][2][-2:],
             'image_inputs':0,'render_calls':0}
        reports.append(row)
        print('R10D_NATIVE_FRAME',json.dumps({'frame':frame,'objects':row['native_art_objects'],
               'vertices':finite_vertices,'reprojection':maximum_error}),flush=True)
    after=runtime_hashes();assert after==before
    final={'schema':'gravity.rise.r10d.native-geometry.v1',
           'status':'ISOLATED_NATIVE_GEOMETRY_ONLY_NOT_G1_G2_OR_VISUAL_PASS',
           'frames':frames,'frame_count':len(frames),'blender_version':bpy.app.version_string,
           'candidate_art_sha256':sha(HERE/'character_native.py'),
           'baseline_art_sha256':sha(HERE/'baseline_character_native.py'),
           'native_checker_sha256':sha(Path(__file__)),
           'runtime_hashes_before':before,'runtime_hashes_after':after,
           'runtime_unchanged':True,'protected_source':protected,
           'all_frame_inputs_equal_baseline':True,
           'render_calls':0,'image_inputs':0,'elapsed_seconds':time.monotonic()-started,
           'checks':reports,'guides':guides,'ownership':owners,
           'limits':['Native geometric checks establish no visual likeness or G1/G2 approval.',
                     'The source-supported garment shape is authored, not an anatomical inference or recovered production asset.',
                     'No large new camera angle is validated. Source camera, head, root, rig and lower art remain the R10C baseline.',
                     'Runtime integration requires the actual R10C full60 motion review and its preserved checkpoint.']}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(final,indent=2)+'\n')
    print('R10D_NATIVE_COMPLETE',json.dumps({'frames':len(frames),'seconds':final['elapsed_seconds'],
          'candidate_sha256':final['candidate_art_sha256'],'runtime_unchanged':True,'render_calls':0}),flush=True)


if __name__=='__main__':main()
