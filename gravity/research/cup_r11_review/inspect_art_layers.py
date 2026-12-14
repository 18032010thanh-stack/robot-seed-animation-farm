"""Read-only ray inspection of actual saved CUP art; never builds or renders."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

p=argparse.ArgumentParser();p.add_argument('--blend',required=True);p.add_argument('--out',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=a.blend,use_scripts=False)
scene=next(s for s in bpy.data.scenes if s.get('pipeline')=='GRAVITY_V1_CUP_R11_NATIVE_PERSISTENT_ART_SEQUENCE_1')
bpy.context.window.scene=scene
for s in bpy.data.scenes:s.frame_set(7975)
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
camera=scene.camera;origin=camera.matrix_world.translation.copy();q=camera.matrix_world.to_quaternion()
right,up,forward=(q@Vector(v) for v in ((1,0,0),(0,1,0),(0,0,-1)))
focal=1920.*camera.data.lens/camera.data.sensor_width
trees=[]
for obj in scene.objects:
    if obj.get('gravity_r11_owner')!='GRAVITY_V1_CUP_R11_REUSABLE_NATIVE_SEQUENCE_SURFACES_1' or obj.hide_render:continue
    evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
    points=[evaluated.matrix_world@v.co for v in mesh.vertices]
    tree=BVHTree.FromPolygons(points,[tuple(f.vertices) for f in mesh.polygons])
    trees.append((obj.name,obj['gravity_art_domain'],int(obj['canvas_order']),tree))
    evaluated.to_mesh_clear()
queries=[('neck',x,y) for x in (760,800,840,880) for y in (730,734,738,742)]
queries += [('forearm',x,1740-x+offset) for x in (780,820,860,900,930) for offset in (-8,0,8)]
queries += [('near_shoulder',x,y) for x in (1190,1195,1200,1205) for y in (800,820,840,860)]
rows=[]
for region,x,y in queries:
    direction=(forward+right*((x-960.)/focal)+up*((540.-y)/focal)).normalized()
    hits=[]
    for name,domain,order,tree in trees:
        location,normal,index,distance=tree.ray_cast(origin,direction,20.)
        if location is not None:hits.append({'object':name,'domain':domain,'order':order,'distance_m':distance})
    hits.sort(key=lambda row:row['distance_m'])
    inversions=[]
    for i,front in enumerate(hits):
        for back in hits[i+1:]:
            if front['domain']==back['domain'] and front['order']<back['order']:
                inversions.append({'front':front['object'],'front_order':front['order'],
                    'behind':back['object'],'behind_order':back['order'],
                    'reversed_depth_m':back['distance_m']-front['distance_m']})
    if inversions:rows.append({'region':region,'pixel':[x,y],'hits':hits[:6],'painter_order_inversions':inversions})
result={'frame':7975,'source_sha256':scene.get('gravity_r11_source_sha256'),
        'camera_shift':[camera.data.shift_x,camera.data.shift_y],'queried_pixels':len(queries),
        'pixels_with_native_same_domain_painter_order_inversion':len(rows),'rows':rows,
        'meaning':'Evaluated triangle-depth order, not a raster test or contact-solver gate.',
        'local_render_calls':0,'source_image_inputs':0}
Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
print('CUP_NATIVE_LAYER_DIAGNOSTIC',json.dumps({'queried':len(queries),'inversions':len(rows),
    'maximum_reversed_depth_m':max((i['reversed_depth_m'] for r in rows for i in r['painter_order_inversions']),default=0.)}),flush=True)
