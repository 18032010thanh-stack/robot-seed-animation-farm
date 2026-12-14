"""Read-only CUP vessel normal/material diagnosis from a saved native scene."""
from __future__ import annotations
import argparse,json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'legacy_contours')]


def read(scene,frames=(7962,7975,7994)):
    from research.cup_r11_sequence import entry as base
    obj=bpy.data.objects['GravityGoldBowlClosedShell'];mesh=obj.data
    material=obj.data.materials[0];nodes=material.node_tree.nodes
    key=Vector(nodes['Directional form shading'].inputs[1].default_value).normalized()
    rim=Vector(nodes['World rim direction'].inputs[1].default_value).normalized()
    report={'object':obj.name,'vertex_count':len(mesh.vertices),'polygon_count':len(mesh.polygons),
        'root_scale':list(obj.parent.scale),'body_scale':list(obj.scale),
        'modifiers':[{'name':m.name,'type':m.type} for m in obj.modifiers],
        'mesh_attributes':[a.name for a in mesh.attributes],
        'material':material.name,'material_shading_limit':material.get('gravity_shading_limit'),
        'directional_key_world':list(key),'rim_key_world':list(rim),
        'source_geometry_or_material_changed':False,'local_render_calls':0,'frames':[]}
    corners=[n.vector.copy() for n in mesh.corner_normals]
    for frame in frames:
        base.scene_frame(frame)
        transform=obj.matrix_world.to_3x3();actual=transform.inverted().transposed()
        rotation=transform.normalized();camera=scene.camera.matrix_world.translation
        bands=[]
        for band in range(18):
            rows=[]
            for face in mesh.polygons[band*32:(band+1)*32]:
                centre=obj.matrix_world @ face.center
                view=(camera-centre).normalized()
                for loop in face.loop_indices:
                    normal=(actual @ corners[loop]).normalized()
                    retained=(rotation @ corners[loop]).normalized()
                    if normal.dot(view)<=0:continue
                    rows.append((normal.dot(key),retained.dot(key),abs(normal.dot(view)),
                        abs(retained.dot(view)),normal.dot(rim),retained.dot(rim)))
            if rows:
                bands.append({'band':band,'front_facing_corner_samples':len(rows),
                    'actual_form_cosine_mean':sum(r[0] for r in rows)/len(rows),
                    'uncompressed_form_cosine_mean':sum(r[1] for r in rows)/len(rows),
                    'actual_facing_mean':sum(r[2] for r in rows)/len(rows),
                    'uncompressed_facing_mean':sum(r[3] for r in rows)/len(rows),
                    'actual_rim_key_mean':sum(r[4] for r in rows)/len(rows),
                    'uncompressed_rim_key_mean':sum(r[5] for r in rows)/len(rows)})
        report['frames'].append({'frame':frame,'bowl_world_matrix':[list(r) for r in obj.matrix_world],
            'camera_world':list(camera),'bands':bands,
            'qualification':'Facing-only native surface samples, including source-occluded faces; no pixel or visual pass.'})
    return report


def main():
    p=argparse.ArgumentParser();p.add_argument('--blend',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()),use_scripts=False)
    scene=next(s for s in bpy.data.scenes if s.get('pipeline')=='GRAVITY_V1_CUP_R12_NATIVE_SUPPORT_LAYER_RISK_KEYS_1')
    bpy.context.window.scene=scene
    report=read(scene);args.out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'material':report['material'],'root_scale':report['root_scale'],'frames':len(report['frames']),
        'read_only':True,'out':str(args.out)}),flush=True)


if __name__=='__main__':main()
