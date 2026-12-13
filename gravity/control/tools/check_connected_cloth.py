"""Bounded build-only check for the R07 connected cloth and thickness policy.

Run with Blender --background --python this_file -- --output RECEIPT.json.
Does not render or claim source-image fidelity. Exact temporal failure keys
are included because the former even-offset correction exploded there.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'legacy_contours')]
import native_canvas
sys.modules['ink']=native_canvas
from volumetric.character import build_actor,set_pose
from volumetric.cup_stage import cup_state
from build_volume import source_id

def inspect_surface(obj):
    dg=bpy.context.evaluated_depsgraph_get()
    ev=obj.evaluated_get(dg);me=ev.to_mesh()
    points=[v.co.copy() for v in me.vertices]
    areas=[p.area for p in me.polygons]
    ev.to_mesh_clear()
    return points,areas

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials={k:bpy.data.materials.new('BuildOnly_'+k) for k in ('skin','shirt','pants','ink')}
    actor=build_actor(materials);rig=actor['rig']
    assert len(rig.data.bones)==58
    names={o.name for o in actor['objects']}
    assert 'GravityConnectedPants' in names
    assert not any(n.startswith(('GravityPelvisTrousers','GravityTrouserLeg.','GravityTrouserCuff.')) for n in names)
    cloth=[bpy.data.objects[n] for n in ('GravityShirt','GravityConnectedPants')]
    rows=[]
    for shot,frame in (('cup',7954),('cup',7990),('rise',8058),('rise',8064),('rise',8099),('rise',8117)):
        if shot=='cup':
            state=cup_state(frame);rig.location=state['actor_offset']
            rig.rotation_mode='XYZ';rig.rotation_euler=(0.,0.,state['actor_yaw'])
        else:rig.location=(0.,0.,0.);rig.rotation_euler=(0.,0.,0.)
        set_pose(actor,frame,shot);bpy.context.view_layer.update()
        objects=[]
        for obj in cloth:
            solid=next(m for m in obj.modifiers if m.type=='SOLIDIFY')
            assert not solid.use_even_offset
            solid.show_viewport=False;bpy.context.view_layer.update()
            before,_=inspect_surface(obj)
            solid.show_viewport=True;bpy.context.view_layer.update()
            after,areas=inspect_surface(obj)
            assert len(after)==2*len(before)
            displacement=[(q-before[i%len(before)]).length for i,q in enumerate(after)]
            bound=abs(solid.thickness)*(1.+abs(solid.offset))*.5
            maximum=max(displacement)
            assert maximum<=bound+2.e-6,(shot,frame,obj.name,maximum,bound)
            assert all(math.isfinite(x) for v in after for x in v)
            assert all(a>1.e-12 for a in areas)
            objects.append({'name':obj.name,'before_vertices':len(before),'after_vertices':len(after),
                            'maximum_displacement_m':maximum,'policy_bound_m':bound,
                            'even_offset':solid.use_even_offset,'thickness_m':solid.thickness,
                            'offset':solid.offset,'minimum_area_m2':min(areas)})
        rows.append({'shot':shot,'frame':frame,'objects':objects})
    receipt={'status':'BUILD_ONLY_PASS_NOT_VISUAL_OR_SOURCE_APPROVAL',
             'source_sha256':source_id(),'runtime':bpy.app.version_string,
             'bone_count':len(rig.data.bones),'actor_mesh_count':len(actor['objects']),
             'actor_structure':actor['structure_metrics'],'rows':rows,
             'method':'One actor; six source-time poses, including actual R05 spike keys. Compare evaluated coordinates immediately before and after SOLIDIFY. Both shell copies must stay within their constant-normal thickness bound; finite geometry and nonzero faces required. No local image rendering.',
             'limits':['No claim of shirt-pants collision freedom, source silhouette fidelity, complete temporal quality or final approval.',
                       'Earlier private pants build used even_offset=True; this receipt is for the integrated False policy and its recorded source hash.']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'status':receipt['status'],'source_sha256':receipt['source_sha256'],
                      'bone_count':len(rig.data.bones),'rows':rows}))

if __name__=='__main__':main()
