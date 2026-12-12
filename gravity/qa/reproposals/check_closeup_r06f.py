"""Head-only native geometry preflight at actual insert frames; no render."""
from pathlib import Path
import sys, importlib.util, json, hashlib, ast, math

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bpy
from native_canvas import Canvas

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def functions(path):
    src = path.read_text()
    return {n.name: ast.get_source_segment(src, n)
            for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}

candidate = ROOT/'qa/reproposals/closeup_r06f.py'
parent = ROOT/'qa/reproposals/closeup_r06e.py'
review = json.loads((ROOT/'qa/reproposals/closeup_r06f_review.json').read_text())
before, after = functions(parent), functions(candidate)
changed = [name for name in before if before[name] != after[name]]
assert changed == ['_upper_crop'], changed
assert set(after)-set(before) == {'_round_head'}
assert (before['_upper_crop'].split('    # Source f8118 contains only')[0]
        == after['_upper_crop'].split('    _round_head(p,frame)')[0])
assert sha(candidate) == review['candidate']['sha256']
spec = importlib.util.spec_from_file_location('f_head_candidate', candidate)
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
assert len(F.HEAD_CENTER_X_TRACK) == len(F.HEAD_GRAY_BOTTOM_TRACK) == 26

def lower_stroke_interval(mesh, x):
    intervals = []
    for poly in mesh.polygons:
        tri = [(mesh.vertices[i].co.x, -mesh.vertices[i].co.y)
               for i in poly.vertices]
        hits = []
        for a, b in zip(tri, tri[1:]+tri[:1]):
            if abs(a[0]-b[0]) < 1.e-8:
                if abs(x-a[0]) < 1.e-7:
                    hits.extend((a[1], b[1]))
            elif min(a[0], b[0])-1.e-7 <= x <= max(a[0], b[0])+1.e-7:
                t = (x-a[0])/(b[0]-a[0])
                hits.append(a[1]+t*(b[1]-a[1]))
        if len(hits) >= 2:
            intervals.append((min(hits), max(hits)))
    merged = []
    for a, b in sorted(intervals):
        if merged and a <= merged[-1][1]+1.e-4:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    return max(merged, key=lambda pair: pair[1])

targets = {r['frame']: r['points'] for r in
           review['source_measurements']['gray_edge_frames']}
report = {'status': 'NATIVE_HEAD_GEOMETRY_PREFLIGHT_NOT_RENDERED',
          'candidate_sha256': sha(candidate), 'parent_E_sha256': sha(parent),
          'changed_existing_functions': changed,
          'preserved_existing_functions': len(before)-len(changed),
          'C_guard_sha256': hashlib.sha256(
              after['_surface_reflection'].encode()).hexdigest(),
          'frames': [], 'native_integration_builds': []}
all_errors = []
for frame in range(8118, 8144):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = Canvas(name=f'F_head_actual_{frame}')
    F._round_head(p, frame)
    objs = list(p.collection.all_objects)
    assert len(objs) == 2
    assert all(math.isfinite(c) for o in objs for v in o.data.vertices
               for c in v.co)
    stroke = next(o.data for o in objs if o.name.startswith('stroke_'))
    max_y = max(-v.co.y for v in stroke.vertices)
    row = {'frame': frame, 'objects': 2, 'triangles': p.stats['triangles'],
           'outer_ink_max_y': round(max_y, 4), 'source_point_errors': []}
    for x, source_y in targets.get(frame, []):
        gray_y = lower_stroke_interval(stroke, x)[0]
        error = gray_y-source_y
        all_errors.append(error)
        row['source_point_errors'].append(
            {'x': x, 'source_y': source_y, 'native_mesh_inner_y': round(gray_y, 4),
             'native_minus_source_y': round(error, 4)})
    if frame == 8134:
        row['observed_outer_ink_errors'] = []
        for x, source_y in zip((650, 655, 660, 665), (1., 2., 2.5, 3.5)):
            y = lower_stroke_interval(stroke, x)[1]
            row['observed_outer_ink_errors'].append(
                {'x': x, 'source_y': source_y, 'mesh_outer_y': round(y, 4),
                 'native_minus_source_y': round(y-source_y, 4)})
            assert abs(y-source_y) <= 1.
    if frame >= 8135:
        assert max_y < 0, (frame, max_y)
    report['frames'].append(row)

report['gray_boundary_max_abs_mesh_error'] = max(map(abs, all_errors))
report['gray_boundary_rms_mesh_error'] = math.sqrt(
    sum(e*e for e in all_errors)/len(all_errors))
assert report['gray_boundary_max_abs_mesh_error'] < 1.

# These two real insert states exercise integration and the early E material
# behind the newly measured head. They emit native geometry only, not images.
for frame in (8118, 8126):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = Canvas(name=f'F_actual_integration_{frame}')
    F.draw_closeup(p, frame)
    image_inputs = sum(im.source in {'FILE', 'MOVIE', 'SEQUENCE'}
                       for im in bpy.data.images)
    assert image_inputs == 0
    report['native_integration_builds'].append(
        {'frame': frame, 'objects': p.stats['objects'],
         'triangles': p.stats['triangles'], 'image_backed_inputs': image_inputs})

report['actual_render_required'] = [8118, 8122, 8126, 8130]
report['limits'] = ['Mesh edges do not prove native raster AA or shading match.',
                    'No graphics or motion PASS; only existing actual actions used.']
out = ROOT/'qa/reproposals/closeup_r06f_geometry.json'
out.write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps({k: report[k] for k in (
    'status', 'candidate_sha256', 'changed_existing_functions',
    'preserved_existing_functions', 'gray_boundary_max_abs_mesh_error',
    'gray_boundary_rms_mesh_error', 'native_integration_builds')}))
