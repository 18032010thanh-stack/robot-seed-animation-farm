"""A bounded pre-impact crown layer over the unchanged V1 forest.

The independent RNG cannot move any old trunk, clearing or fracture object.
The new crown radius is chosen independently of the old very narrow saplings;
coverage, not an inflated tree count, is the construction objective.
"""
from __future__ import annotations
import math
import random

from research.mountain_landscape_v1 import environment as base
from research.mountain_landscape_v1.geometry import Mesh, bough_tree
from volumetric.materials import linear_rgba


def build(state, collection):
    rng=random.Random(22021646)
    palette=[linear_rgba(c) for c in ('263b60','2a4064','2b4568','314a6b','324c6f','385170')]
    material=base.landscape_material('R02 blue broad crown pigment',
        state['field_nodes']['warm'].id_data,'2b4267',forest=True)
    objects=[];mesh=Mesh();trees=[];rejected_boundary=0;rejected_density=0
    # Independent jittered placement. A slow density modulation creates small
    # groves; the source clearings themselves retain their exact old function.
    step=1.04
    for j in range(204):
        y=-105+j*step
        for i in range(210):
            x=-109+i*step+rng.uniform(-.46,.46);yy=y+rng.uniform(-.46,.46)
            z=base.terrain_height(x,yy)
            if z<.7 or base.exposed_channel(x,yy):continue
            density=.84+.12*math.sin(x*.15+math.sin(yy*.07))*math.cos(yy*.13)
            if rng.random()>density:rejected_density+=1;continue
            height=rng.uniform(.72,1.08)
            radius=rng.uniform(.38,.51)
            if z>42:height*=.70;radius*=.85
            # The broad crown's own perimeter is also outside the old bare
            # channels. This prevents the coverage repair from filling them.
            if any(base.exposed_channel(x+radius*math.cos(a*math.tau/8),
                                        yy+radius*math.sin(a*math.tau/8)) for a in range(8)):
                rejected_boundary+=1;continue
            pigment=palette[rng.randrange(len(palette))]
            bough_tree(mesh,(x,yy,z),height,radius,rng,pigment,math.hypot(x,yy))
            trees.append((x,yy,z,height,radius))
            if len(trees)%800==0:
                obj=mesh.object(f'MOUNTAIN R02 broad crown batch {len(objects):03d}',collection,[material])
                objects.append(obj);mesh=Mesh()
    if mesh.faces:objects.append(mesh.object(f'MOUNTAIN R02 broad crown batch {len(objects):03d}',collection,[material]))
    for obj in objects:
        base.animate_visibility(obj,pre=True)
        obj['native_semantic_role']='pre-impact independently placed broad conifer crowns'
    # A geometric footprint diagnostic, not a rendered coverage or likeness
    # measurement. Sixteen-sided tier footprints are represented conservatively
    # by circles, so this reports the authored footprint budget explicitly.
    footprint=sum(math.pi*r*r for _,_,_,_,r in trees)
    return objects,{
        'independent_seed':22021646,'placement_step_world':step,
        'new_crown_count':len(trees),'native_mesh_batches':len(objects),
        'new_vertices':sum(len(o.data.vertices) for o in objects),
        'new_polygons':sum(len(o.data.polygons) for o in objects),
        'radius_range_world':[min(t[4] for t in trees),max(t[4] for t in trees)],
        'height_range_world':[min(t[3] for t in trees),max(t[3] for t in trees)],
        'summed_bounding_circle_footprint_world2':footprint,
        'summed_bounding_circle_footprint_is_not_union_or_image_coverage':True,
        'boundary_rejections':rejected_boundary,'grove_density_rejections':rejected_density,
        'old_forest_vertices_or_attributes_changed':0,
        'new_crowns_centre_and_eight_perimeter_probes_inside_bare_channels':0,
        'new_layer_visible_source_scope':[21646,21713],
        'post_impact_layer_hidden':True,
        'visual_density_approval':False,
    }
