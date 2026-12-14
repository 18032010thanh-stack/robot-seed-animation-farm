"""Saved native geometry diagnostics; deliberately does not render."""
import argparse,ast,hashlib,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--blend',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
source=HERE/'character_native.py';blend=args.blend
tree=ast.parse(source.read_text())
callsite=next(n.lineno for n in ast.walk(tree) if isinstance(n,ast.Call)
    and isinstance(n.func,ast.Name) and n.func.id=='_section_warm_field'
    and any(isinstance(a,ast.Constant) and a.value=='neck' for a in n.args))
bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False)
scene=bpy.context.scene;camera=scene.camera
rows=[]
for frame in (8058,8098,8117):
    scene.frame_set(frame);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    visible=[o for o in scene.objects if o.type=='MESH' and o.get('gravity_hybrid_version')
             and not o.hide_render and o.visible_camera]
    head=sorted([o for o in visible if o.get('gravity_art_anatomical_domain')=='head'
                 and o.name.startswith('fill_')],key=lambda o:o['canvas_order'])[0]
    field=next(o for o in visible if o.get('gravity_v1_art_callsite_line')==callsite
               and o.name.startswith('insert_surface_reflection'))
    head_bvh=BVHTree.FromObject(head,dg);head_inv=head.matrix_world.inverted()
    field_eval=field.evaluated_get(dg);mesh=field_eval.to_mesh()
    canvas=mesh.uv_layers['CanvasUV'];unsigned=mesh.uv_layers['FieldUnsignedDistance']
    tested=0;occluded=0;front_gaps=[]
    for poly in mesh.polygons:
        uv=sum((canvas.data[i].uv for i in poly.loop_indices),Vector((0.,0.)))/len(poly.loop_indices)
        distance=sum(unsigned.data[i].uv.x for i in poly.loop_indices)/len(poly.loop_indices)
        if not (.10<uv.x<.98 and .12<uv.y<.88 and distance<.85):continue
        world=field_eval.matrix_world@poly.center
        direction=(world-camera.location).normalized();expected=(world-camera.location).length
        loc,normal,index,dist=head_bvh.ray_cast(head_inv@camera.location,
                         (head_inv.to_3x3()@direction).normalized())
        tested+=1
        if loc is not None:
            gap=expected-(head.matrix_world@loc-camera.location).length
            if gap>1.e-5:occluded+=1;front_gaps.append(gap)
    field_eval.to_mesh_clear()
    row={'frame':frame,'head_fill':head.name,'upper_field':field.name,
         'upper_field_callsite_line':callsite,'sampled_nonzero_pigment_centroids':tested,
         'centroids_occluded_by_opaque_head_fill':occluded,
         'occluded_fraction':occluded/max(1,tested),
         'minimum_head_front_depth_m':min(front_gaps) if front_gaps else None}
    if frame==8098:
        objects=[(o,BVHTree.FromObject(o,dg),o.matrix_world.inverted()) for o in visible]
        probes=[]
        for x,y in ((1081,565),(1090,564),(1072,560),(1087,589)):
            focal=960*camera.data.lens/camera.data.sensor_width
            vector=Vector(((x/2-480)/focal,(270-y/2)/focal,-1))
            direction=(camera.matrix_world.to_3x3()@vector).normalized();hits=[]
            for o,bvh,inv in objects:
                loc,normal,index,dist=bvh.ray_cast(inv@camera.location,(inv.to_3x3()@direction).normalized())
                if loc is None:continue
                hits.append({'object':o.name,'depth_m':(o.matrix_world@loc-camera.location).length,
                    'domain':o.get('gravity_art_anatomical_domain'),'canvas_order':o['canvas_order']})
            hits.sort(key=lambda h:h['depth_m']);probes.append({'pixel':[x,y],'actor_hits':hits[:6]})
        row['observed_notch_probes']=probes
    rows.append(row);print('R12_GEOMETRY_PROBE '+json.dumps(row))
    if frame in (8098,8117) and (tested==0 or occluded!=tested):
        raise RuntimeError('Sampled closed pigment centroids are not all behind the actual head')
result={'source_module_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'saved_blend_sha256':hashlib.sha256(blend.read_bytes()).hexdigest(),
        'render_calls':0,'not_a_visual_gate':True,'rows':rows}
args.out.write_text(json.dumps(result,indent=2)+'\n')
