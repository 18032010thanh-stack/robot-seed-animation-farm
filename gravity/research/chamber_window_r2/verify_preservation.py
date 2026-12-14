"""Compare a frozen actual V1 scene with R2 native proof, never render."""
from array import array
import hashlib,json,sys
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from research.cleaner_corridor_v1.entry import captured_world_matrix,difference

def excluded(o):
    return bool(o.get('gravity_art_component')) or o.get('gravity_source_frame') is not None or any(c.name.startswith(('WindowFrontalArt','WindowContactFx')) for c in o.users_collection)

def capture(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False);scene=bpy.context.scene;objs=sorted([o for o in scene.objects if not excluded(o)],key=lambda o:o.name)
    hashes={};raw_geometry={}
    for o in objs:
        if o.type not in ('MESH','CURVE'):continue
        h=hashlib.sha256()
        if o.type=='MESH':
            coords=array('f',[0.])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',coords);h.update(coords.tobytes())
            ids=array('i',[0])*len(o.data.loops);o.data.loops.foreach_get('vertex_index',ids);h.update(ids.tobytes())
            mats=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('material_index',mats);h.update(mats.tobytes())
            raw_geometry[o.name]=(coords.tolist(),ids.tolist(),mats.tolist())
        else:
            for sp in o.data.splines:
                coords=array('f',[0.])*(len(sp.points)*4);sp.points.foreach_get('co',coords);h.update(coords.tobytes())
        hashes[o.name]=h.hexdigest()
    frames={}
    for f in range(8376,8398):
        scene.frame_set(f);bpy.context.view_layer.update()
        frames[str(f)]={'objects':{o.name:dict(matrix=[list(r) for r in captured_world_matrix(o)],hide_render=bool(o.hide_render),
            bones={b.name:[list(r) for r in b.matrix] for b in o.pose.bones} if o.type=='ARMATURE' else {}) for o in objs},
            'camera_lens':scene.camera.data.lens,'camera_shift':[scene.camera.data.shift_x,scene.camera.data.shift_y]}
    return dict(geometry=hashes,raw_geometry=raw_geometry,frames=frames,renderer={'engine':scene.render.engine,'samples':scene.cycles.samples,'seed':scene.cycles.seed,
        'view_transform':scene.view_settings.view_transform,'look':scene.view_settings.look,'exposure':scene.view_settings.exposure})

args=sys.argv[sys.argv.index('--')+1:];old,new,out=map(Path,args)
a=capture(old);b=capture(new)
changed=[n for n in sorted(set(a['geometry'])|set(b['geometry'])) if a['geometry'].get(n)!=b['geometry'].get(n)]
maximum=difference(a['frames'],b['frames'])
geometry_differences=[]
for name in changed:
    old_geo=a['raw_geometry'].get(name);new_geo=b['raw_geometry'].get(name)
    if old_geo is None or new_geo is None:
        geometry_differences.append(dict(name=name,unclassified_geometry_change=True));continue
    same_count=len(old_geo[0])==len(new_geo[0]);error=max(abs(x-y) for x,y in zip(old_geo[0],new_geo[0])) if same_count else None
    geometry_differences.append(dict(name=name,coordinate_count_equal=same_count,vertex_loops_equal=old_geo[1]==new_geo[1],material_indices_equal=old_geo[2]==new_geo[2],maximum_local_coordinate_error_m=error))
receipt=dict(parent_saved_scene_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),candidate_saved_scene_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),
    preserved_native_objects=len(a['frames']['8376']['objects']),preserved_native_mesh_curve_owners=len(a['geometry']),geometry_changes=changed,geometry_difference_details=geometry_differences,
    all22_room_camera_rig_mop_transform_visibility_maximum_error=maximum,renderer_equal=a['renderer']==b['renderer'],
    scope='Every scene object except revised frontal artwork and per-frame contactFX; all22saved pose/camera/mop states; raw live mesh/curve geometry',
    external_reference_images=0,render_calls=0,G1=False,G2=False,G3=False)
out.write_text(json.dumps(receipt,indent=2)+'\n');print('WINDOW_R2_PRESERVATION',json.dumps(receipt))
if changed or maximum>1e-5 or a['renderer']!=b['renderer']:raise RuntimeError('Preservation comparison failed; inspect retained receipt')
