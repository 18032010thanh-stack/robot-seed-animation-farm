"""Native illustrated lower return, attached to the real V1 bowl surface.

F7954 shows a broad oval inside the golden lower face. Its appearance is
retained as authored 3D line/relief, without claiming the old horizontal
foot ring becomes physically visible from the source camera. It shares
the vessel transform and actual surface depth; no frame or image is used.
"""
from __future__ import annotations
import math
import bpy
from mathutils import Vector
from volumetric import props

VERSION = 'gravity_v1_bowl_native_lower_return_1'


def _surface(x, z, offset=.0013):
    low, high = -math.pi, 0.
    for _ in range(28):
        theta = (low+high)*.5
        point, normal = props._outer_at(z+.003, theta)
        if point.x < x: low = theta
        else: high = theta
    point, normal = props._outer_at(z+.003, (low+high)*.5)
    point.z -= .003
    return point+normal*offset


def attach_lower_return(bowl):
    if bowl['root'].get('gravity_lower_return'):
        raise ValueError('Native lower return already attached')
    count = 96
    points = [_surface(.127*math.cos(i*math.tau/count), -.081+.026*math.sin(i*math.tau/count))
              for i in range(count)]
    outer = props._ink_curve('BowlIllustratedLowerReturn', points, .0018,
                             bowl['materials']['ink'], bowl['root'], bowl['collection'], cyclic=True)
    # A thin warm upper lip follows the same curved surface; this is an
    # authored material region, not a pasted raster or a camera billboard.
    vertices = []
    faces = []
    for i in range(49):
        angle = math.pi*i/48.
        for width in (0., .0048):
            x = (.121-width)*math.cos(angle)
            z = -.079+(.021-width*.45)*math.sin(angle)
            vertices.append(tuple(_surface(x, z, .00165)))
        if i:
            faces.append((2*i-2, 2*i, 2*i+1, 2*i-1))
    mesh = bpy.data.meshes.new('BowlLowerReturnReliefMesh')
    mesh.from_pydata(vertices, [], faces); mesh.update()
    highlight = bpy.data.objects.new('BowlLowerReturnRelief', mesh)
    bowl['collection'].objects.link(highlight)
    highlight.parent = bowl['root']
    mesh.materials.append(bowl['materials']['inner'])
    for poly in mesh.polygons: poly.use_smooth = True
    for obj in (outer, highlight):
        obj['gravity_no_outline'] = True
        obj['gravity_image_inputs'] = 0
        obj['gravity_geometry_role'] = 'bowl_surface_native_illustration_lower_return'
        obj['gravity_lower_return_version'] = VERSION
    bowl['objects'].extend((outer, highlight))
    bowl['root']['gravity_lower_return'] = VERSION
    bowl['lower_return'] = {'objects': (outer, highlight), 'points_local': points,
        'status': 'NATIVE_ART_CANDIDATE_REQUIRES_SOURCE_IMAGE_REVIEW',
        'horizontal_foot_ring_reinterpreted': False,
        'source_shape_interpretation': 'illustrated broad oval on golden lower face; underside depth ambiguous'}
    return bowl['lower_return']
