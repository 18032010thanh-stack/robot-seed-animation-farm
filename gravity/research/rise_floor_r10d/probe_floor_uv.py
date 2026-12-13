"""Read actual saved R10C floor geometry/UVs without setters or rendering."""
import bpy
import json
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

out = Path(sys.argv[sys.argv.index('--') + 1])
scene = bpy.context.scene
camera = scene.camera
objects = []
for obj in scene.objects:
    if obj.type != 'MESH':
        continue
    mats = [m for m in obj.data.materials if m and m.get('analytic_floor_field')]
    if not mats:
        continue
    mesh = obj.data
    mesh.calc_loop_triangles()
    uv = mesh.uv_layers.get('BasinFloorDesignUV')
    if not uv:
        continue
    verts = [obj.matrix_world @ v.co for v in mesh.vertices]
    triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
    objects.append((obj, BVHTree.FromPolygons(verts, triangles, all_triangles=True), verts, mesh.loop_triangles, uv))

result = {'render_invoked': False, 'method': 'Ray intersection with existing actual floor pigment mesh; interpolated native BasinFloorDesignUV', 'objects': [{'name': o.name, 'vertices': len(v), 'materials': [m.name for m in o.data.materials]} for o, _, v, _, _ in objects], 'frames': {}}
for frame in (8058, 8087, 8117):
    scene.frame_set(frame)
    corners = camera.data.view_frame(scene=scene)
    left, right = min(p.x for p in corners), max(p.x for p in corners)
    bottom, top = min(p.y for p in corners), max(p.y for p in corners)
    z = corners[0].z
    origin = camera.matrix_world.translation
    rows = []
    for y in range(680, 811, 10):
        for x in range(660, 1161, 20):
            direction = camera.matrix_world.to_3x3() @ Vector((left + (x + .5) / 1920 * (right-left), top - (y + .5) / 1080 * (top-bottom), z))
            direction.normalize()
            hits = []
            for obj, bvh, verts, triangles, uv in objects:
                hit, normal, index, distance = bvh.ray_cast(origin, direction)
                if hit is None:
                    continue
                tri = triangles[index]
                a,b,c = (verts[i] for i in tri.vertices)
                ua,ub,uc = (Vector((*uv.data[i].uv, 0)) for i in tri.loops)
                value = barycentric_transform(hit,a,b,c,ua,ub,uc)
                depth = obj.data.attributes['ChamberDesignDepth']
                da,db,dc = (Vector((depth.data[i].value,0,0)) for i in tri.vertices)
                denominator = barycentric_transform(hit,a,b,c,da,db,dc).x
                value /= denominator
                hits.append((distance, obj.name, value))
            if hits:
                distance,name,value = min(hits, key=lambda row: row[0])
                rows.append({'pixel':[x,y],'uv':[value.x,value.y],'object':name})
    result['frames'][str(frame)] = rows
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(result,indent=2)+'\n')
print('FLOOR_UV_PROBE',json.dumps({'objects':len(objects),'rows':{f:len(v) for f,v in result['frames'].items()},'render_invoked':False}))
