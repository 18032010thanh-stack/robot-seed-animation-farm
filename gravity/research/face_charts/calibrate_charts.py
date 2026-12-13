"""One private face-chart calibration; uses native geometry, never renders."""
from pathlib import Path
import bpy,sys,json,math,importlib.util,hashlib
from mathutils import Vector,Matrix
BASE=Path('/workspace/scratch/21938aeb3c20');ROOT=BASE/'gravity_repo/gravity'
OUT=BASE/'private_qa/r08_face_charts'
sys.path[:0]=[str(ROOT),str(ROOT/'legacy_contours')]
import native_canvas
sys.modules['ink']=native_canvas
from volumetric import face as original
from volumetric.camera import projected_pixel

scene_path=BASE/'private_qa/volume_r05m_b003/outputs/volume-e679e999e91b171e/rise_8080_8090_animated.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene_path))
scene=bpy.context.scene;scene.frame_set(8087);bpy.context.view_layer.update()
head=next(o for o in scene.objects if o.get('gravity_face_local_front')=='-Y')
camera=scene.camera
def px(local):
    return Vector(projected_pixel(scene,camera,head.matrix_world@Vector(local))[:2])
points=[px(v.co) for v in head.data.vertices]
size=[max(p[k] for p in points)-min(p[k] for p in points) for k in (0,1)]
scale=sum(size)*.25/original.DESIGN_RADIUS
matrices={};calibration=[]
for feature,(origin,angles,arcscale) in original.SURFACE_ANCHORS.items():
    if feature not in ('eye_near','eye_far','brow_near','brow_far','mouth'):continue
    x,y=origin;eps=.01
    dx=(px(original._surface_point(x+eps,y,feature,.57))-px(original._surface_point(x-eps,y,feature,.57)))/(2*eps)
    dy=(px(original._surface_point(x,y+eps,feature,.57))-px(original._surface_point(x,y-eps,feature,.57)))/(2*eps)
    jac=Matrix(((dx.x,dy.x),(dx.y,dy.y)))
    correction=jac.inverted()@Matrix(((scale,0.),(0.,scale)))
    matrices[feature]=[list(row) for row in correction]
    calibration.append({'feature':feature,'existing_jacobian':list(map(list,jac)),
                        'shape_correction':matrices[feature],'determinant':jac.determinant()})

def feature_stats(objects):
    groups={}
    for obj in objects:
        if obj.type!='MESH' or obj.hide_render:continue
        name=obj.get('gravity_face_feature')
        if name not in matrices:continue
        rows=groups.setdefault(name,[])
        rows.extend(Vector(projected_pixel(scene,camera,obj.matrix_world@v.co)[:2]) for v in obj.data.vertices)
    return {name:{'bbox':[min(p.x for p in pts),min(p.y for p in pts),max(p.x for p in pts),max(p.y for p in pts)],
                  'width':max(p.x for p in pts)-min(p.x for p in pts),
                  'height':max(p.y for p in pts)-min(p.y for p in pts),
                  'center':[(max(p[k] for p in pts)+min(p[k] for p in pts))*.5 for k in (0,1)]}
            for name,pts in groups.items()}
baseline=feature_stats(list(scene.objects))
for obj in list(bpy.data.objects):
    if obj.get('gravity_face_role') in ('surface_mark','crown_curl','round_brow_endpoint') or obj.get('gravity_face_state_group'):
        bpy.data.objects.remove(obj,do_unlink=True)

source=(ROOT/'volumetric/face.py').read_text()
source=source.replace('FACE_VERSION = "gravity_v1_surface_face_5_cup_round_brows"','FACE_VERSION = "gravity_v1_private_r08_metric_calibrated_rise_charts"')
marker='\n# Cup has a drawn, view-dependent expression layout.'
assert marker in source
source=source.replace(marker,'\n# One fixed reference-view tangent metric; stored in head-local authored\n# geometry. No per-frame camera-facing projection or contour regeneration.\nRISE_CHART_CORRECTIONS = '+repr(matrices)+'\n'+marker)
needle='    u = (x_design - origin_x) * scale_x / DESIGN_RADIUS\n    v = -(y_design - origin_y) * scale_y / DESIGN_RADIUS'
replacement='    dx, dy = x_design - origin_x, y_design - origin_y\n    if group_name and group_name.startswith("rise_") and feature in RISE_CHART_CORRECTIONS:\n        chart = RISE_CHART_CORRECTIONS[feature]\n        dx, dy = chart[0][0]*dx + chart[0][1]*dy, chart[1][0]*dx + chart[1][1]*dy\n    u = dx * scale_x / DESIGN_RADIUS\n    v = -dy * scale_y / DESIGN_RADIUS'
assert needle in source;source=source.replace(needle,replacement)
source=source.replace('if frame >= 7992:\n            return "cup_closed"','if frame >= 7991:\n            return "cup_closed"')
source=source.replace('if frame >= 7988:\n            return "cup_half_smile"','if frame >= 7989:\n            return "cup_half_smile"')
path=OUT/'face_candidate.py';path.write_text(source)
spec=importlib.util.spec_from_file_location('face_candidate',path);candidate=importlib.util.module_from_spec(spec);spec.loader.exec_module(candidate)
from volumetric.materials import make_materials
f=candidate.build_face(head,make_materials(),.57);f['keyframe_expressions']=False
candidate.set_expression(f,8087,'rise');bpy.context.view_layer.update()
after=feature_stats(f['objects'])
for name,row in after.items():
    row['center_shift_from_baseline_px']=[row['center'][i]-baseline[name]['center'][i] for i in (0,1)]
report={'status':'PRIVATE_METRIC_CHART_HYPOTHESIS_NO_RENDER_OR_SOURCE_PASS',
        'basis_blend':str(scene_path),'basis_blend_sha256':hashlib.sha256(scene_path.read_bytes()).hexdigest(),
        'basis_face_sha256':hashlib.sha256((ROOT/'volumetric/face.py').read_bytes()).hexdigest(),
        'candidate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'calibration_frame':8087,'head_bbox_size_px':size,'design_pixel_scale':scale,
        'method':'Existing V1 glyphs already encode source-view foreshortening. Test one fixed local inverse projection Jacobian per semantic chart, keeping anchor positions and head/camera unchanged. The matrix is baked once into curved3D feature geometry, not evaluated from each live camera. Compare against native baseline feature bounds; this cannot establish source-fidelity or other-view success.',
        'calibration':calibration,'baseline':baseline,'candidate':after,
        'known_reference_far_brow_width_px':29,
        'source_width_qualification':'Approximate source connected ink-component width from prior independent dense8080-8090 review; not an identical geometry-boundary measurement.',
        'expression_timing_change':'Source-observed first cup smile7989 and closed eyes7991; intermediate blink progression still unimplemented.',
        'local_render':False,'main_source_changed':False}
(OUT/'chart_calibration.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'scale':scale,'baseline':baseline,'candidate':after}))
