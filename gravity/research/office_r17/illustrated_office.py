"""Actual-review-driven OFFICE corridor art; frozen R16 camera and actors.

Finite native architecture, furniture and light receiving surfaces only.
The light geometry is derived from real window apertures and native room
occlusion. No source image, screen mask or camera-facing room plate is used.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from research.office_r16 import illustrated_office as r16
from volumetric.materials import linear_rgba

base = r16.base
FRAME_SCOPE = base.FRAME_SCOPE
REFERENCE_SHA256 = base.REFERENCE_SHA256
VERSION = "office_native_r17_observed_stations_aperture_receivers_1"
FLOOR = -4.5
STATION_Y = (2.17541888832641, 14.40, 26.50, 39.60, 53.20, 66.00)
LIGHT_ORIGIN = Vector((-10., 16., -2.65))
APERTURES = tuple((j * 2.4 + .14, (j + 1) * 2.4 - .17,
                   FLOOR + .15, FLOOR + 3.56) for j in range(4, 8))


def source_id():
    digest = hashlib.sha256()
    for path in (Path(__file__), Path(r16.__file__), Path(base.__file__), base.CONTRACT_PATH):
        digest.update(path.relative_to(base.ROOT).as_posix().encode() + b"\0")
        digest.update(path.read_bytes())
    return digest.hexdigest()


def _drop(state, predicate):
    removed = []
    for obj in list(state['objects']):
        if predicate(obj):
            state['objects'].remove(obj)
            removed.append(obj.name)
            state['r16_slab_sections'] = [(part, last) for part, last in
                state.get('r16_slab_sections', []) if part != obj]
            bpy.data.objects.remove(obj, do_unlink=True)
    return removed


def _corridor_materials(state):
    """Isolate corridor response; other floors keep the frozen R16 shaders."""
    materials = []
    for original in state['materials']:
        mat = original.copy()
        mat.name = 'OFFICE R17 Corridor ' + original.name.removeprefix('OFFICE ')
        # The source room requires aperture/occluder ownership. The inherited
        # common cosine wash must not draw through desks or double the new light.
        node = mat.node_tree.nodes.get('World attached window pigment wash')
        if node:
            for link in list(node.inputs[0].links):
                mat.node_tree.links.remove(link)
            node.inputs[0].default_value = 0.
        materials.append(mat)
    state['r17_materials'] = materials
    return materials


def _chair_mesh(mats):
    """Shared split-back office chair with open support and five caster feet."""
    b = base._Mesh(mats)
    # The old broad plinth made every chair read as a repeated block.
    b.line((0, 0, .14), (0, 0, .48), .047, 2, sides=10)
    b.line((0, 0, .13), (0, 0, .19), .085, 0, sides=10)
    for i in range(5):
        a = 2 * math.pi * i / 5 + .28
        tip = Vector((.39 * math.cos(a), .39 * math.sin(a), .075))
        b.line((0, 0, .16), tip, .027, 2, sides=5)
        tangent = Vector((-math.sin(a), math.cos(a), 0)) * .045
        b.line(tip - tangent, tip + tangent, .045, 0, sides=10)
        b.line(tip - tangent * .45, tip + tangent * .45, .020, 2, sides=8)
    b.box((.035, 0, .53), (.65, .67, .095), 3, edge=0, width=.004,
          face_mats=[2, 3, 3, 2, 3, 2])
    # Two genuinely separate panels, with a visible support behind the seam.
    for yy in (-.235, .235):
        b.box((-.292, yy, .77), (.047, .055, .57), 2, edge=0, width=.003)
    b.box((-.283, 0, .731), (.075, .655, .258), 3, edge=0, width=.004,
          face_mats=[2, 2, 3, 2, 3, 2])
    b.box((-.298, 0, 1.165), (.080, .67, .592), 3, edge=0, width=.004,
          face_mats=[2, 2, 3, 2, 3, 2])
    b.box((-.344, 0, .71), (.026, .105, .34), 2, edge=0, width=.003)
    for yy in (-.366, .366):
        b.box((.025, yy, .773), (.60, .073, .060), 2, edge=0, width=.0035)
        b.box((.071, yy, .637), (.053, .053, .245), 2, edge=0, width=.003)
        b.box((.02, yy, .806), (.53, .065, .016), 3, edge=0, width=.002)
    return b


def _lamp_mesh(mats):
    b = base._Mesh(mats)
    b.box((0, 0, .022), (.30, .25, .043), 3, edge=0, width=.004)
    b.box((.09, 0, .325), (.037, .038, .61), 2, edge=0, width=.0035)
    b.box((-.04, 0, .632), (.30, .038, .034), 2, edge=0, width=.003)
    lower = [(-.365, -.135, .426), (-.105, -.135, .426),
             (-.105, .135, .426), (-.365, .135, .426)]
    upper = [(-.292, -.057, .628), (-.178, -.057, .628),
             (-.178, .057, .628), (-.292, .057, .628)]
    for i in range(4):
        j = (i + 1) % 4
        b.face([lower[i], lower[j], upper[j], upper[i]], 2 if i in (0, 1) else 3)
        b.polyline([lower[i], upper[i]], .0035, 0)
    b.polyline(lower, .004, 0, True)
    b.polyline(upper, .003, 0, True)
    # The open underside is a real finite emissive face inside the shade.
    b.face([(x, y, z + .007) for x, y, z in lower], 23)
    return b


def _corridor_plant(b, z, contract):
    """Bent/tapered blades at separate real depths, replacing blunt strips."""
    values = base._camera_values(contract, 330)
    # source-observed root, bend and pointed end; hidden roots remain modeled.
    blades = [((549, 1002), (481, 817), (451, 818)),
              ((554, 1003), (555, 816), (531, 827)),
              ((558, 1002), (616, 831), (642, 832)),
              ((557, 1005), (676, 883), (733, 979)),
              ((548, 1007), (447, 848), (354, 935)),
              ((552, 1003), (447, 926), (398, 936)),
              ((554, 1002), (521, 931), (532, 1058)),
              ((562, 1004), (585, 934), (557, 1086)),
              ((559, 1001), (636, 949), (618, 1030)),
              ((553, 1001), (489, 895), (442, 872))]
    for i, (root, bend, tip) in enumerate(blades):
        depth = -1.30 + ((i % 4) - 1.5) * .075
        points = [base._native_point(values, *p, y=depth) for p in (root, bend, tip)]
        a, m, t = points
        span = Vector((.050 if i % 3 else .065, .008, .008))
        ridge = m + Vector((0, -.018, .016))
        b.face([a, m - span, t, ridge], 15 if i % 3 == 0 else 14)
        b.face([a, ridge, t, m + span], 14 if i % 3 == 0 else 15)
        b.polyline([a, m - span, t, m + span, a], .0035, 0)
        b.polyline([a, ridge, t], .0028, 15)
    root = base._native_point(values, 555, 1060, y=-1.30)
    b.box((root.x, -1.3, z + .20), (.48, .44, .4), 6, edge=0, width=.004)


def _receiver(state, name, origin, u, v, normal, step, color, strength=1.):
    """Register a real finite rectangular receiver on its owning geometry."""
    state['r17_receivers'].append(dict(name=name, origin=Vector(origin),
        u=Vector(u), v=Vector(v), normal=Vector(normal), step=step,
        color=color, strength=strength))


def _station(b, state, x, y, length, width, top, divider, back):
    base._table_bank(b, x, y, FLOOR, length=length, width=width, top=top,
                     divider_top=divider, back_top=back, warmth=True)
    # Each tabletop owns its illumination; no light polygon floats through
    # an adjacent divider, floor or aisle.
    for side in (-1, 1):
        x0 = x - width / 2 if side == -1 else x + .030
        w = width / 2 - .030
        _receiver(state, f'station {y:.3f} worktop {side}',
            (x0, y, FLOOR + top + .0378), (w, 0, 0), (0, length, 0),
            (0, 0, 1), .12, 'f4e3bc', .85)
    _receiver(state, f'station {y:.3f} window apron',
        (x - width / 2 + .166, y + .06, FLOOR + .07),
        (0, length - .12, 0), (0, 0, top - .14), (-1, 0, 0), .11,
        'e9d7ac', .82)


def _furniture(state, mats, layout):
    collection = state['collection']
    b = base._Mesh(mats)
    chair = _chair_mesh(mats).object(collection, 'OFFICE R17 chair prototype')
    lamp = _lamp_mesh(mats).object(collection, 'OFFICE R17 lamp prototype')
    chair_mesh, lamp_mesh = chair.data, lamp.data
    bpy.data.objects.remove(chair, do_unlink=True)
    bpy.data.objects.remove(lamp, do_unlink=True)
    objects = []
    slots = []
    x = layout['central_bank_x']
    for row, y in enumerate(STATION_Y):
        length = layout['central_length'] if row == 0 else (4.60, 4.70, 4.80, 4.70, 4.80)[row - 1]
        _station(b, state, x, y, length, layout['central_width'],
                 layout['central_worktop'], layout['central_divider_top'], layout['central_back_top'])
        if row == 0:
            slots.extend([(2.48, 2.20, -.16, 'near left'), (2.20, 7.40, .12, 'rear left'),
                          (6.27, 3.40, math.pi + .07, 'near right'),
                          (6.23, 5.82, math.pi - .10, 'rear right')])
        else:
            slots.extend([(x - 1.75, y + .95, -.08, f'{row} left near'),
                          (x - 1.73, y + length - .25, .11, f'{row} left rear'),
                          (x + 1.77, y + 1.10, math.pi + .07, f'{row} right near'),
                          (x + 1.74, y + length - .15, math.pi - .07, f'{row} right rear')])
        # The observed near bank has two opposing lamps near its far board.
        for side in (-1, 1):
            obj = base._instance(collection, lamp_mesh, f'OFFICE R17 station lamp {row} {side}',
                (x + side * .71, y + length - .20, FLOOR + layout['central_worktop'] + .038),
                math.pi if side > 0 else 0.)
            obj.scale = (.79, .79, .79)
            objects.append(obj)
            state['r17_lamps'].append((obj, FLOOR + layout['central_worktop'] + .038))
    # Source-visible far side workstations are outside the40-wall footprint.
    # They are not propagated into the source-empty near right aisle.
    for row, y in enumerate((24.8, 39.0, 53.8, 66.5)):
        _station(b, state, 8.10, y, 4.2, 1.85, .72, 1.14, 1.28)
        slots.extend([(6.62, y + 1.15, -.06, f'far side {row} left'),
                      (9.59, y + 2.4, math.pi + .05, f'far side {row} right')])
    fx, by = layout['foreground_x'], layout['foreground_back_y']
    _station(b, state, fx, by - 4.70, 4.70, layout['foreground_width'],
             layout['foreground_worktop'], layout['foreground_divider_top'], layout['foreground_top'])
    # Restore the observed backboard pigment; station helper uses default7.
    # The board itself is identical support and silhouette to R16.
    for p, mi in enumerate(b.indices):
        if mi == 7 and all(abs(v[1] - by) < .04 for v in (b.vertices[j] for j in b.faces[p])):
            b.indices[p] = 36
    slots.extend([(2.15, -1.765, .01, 'foreground left'),
                  (2.15, -3.715, -.03, 'foreground left cropped'),
                  (6.30, -1.90, math.pi - .08, 'foreground right'),
                  (6.30, -3.75, math.pi + .03, 'foreground right cropped')])
    obj = base._instance(collection, lamp_mesh, 'OFFICE R17 foreground source lamp',
                        (4.5694, -1.7836, FLOOR + layout['foreground_worktop'] + .038), math.pi)
    obj.scale = (.96, .96, .88)
    objects.append(obj)
    state['r17_lamps'].append((obj, FLOOR + layout['foreground_worktop'] + .038))
    # Source right console: two actual tops and separate underdesk panels.
    xl, xr, y0, y1, top = 7.02, 7.98, .64, 5.56, .76
    for ya, yb in ((y0, 3.10), (3.10, y1)):
        b.box(((xl + xr) / 2, (ya + yb) / 2, FLOOR + top),
              (xr - xl, yb - ya, .065), 4, edge=0, width=.004)
        b.box((xl + .022, (ya + yb) / 2, FLOOR + .405),
              (.045, yb - ya - .055, .615), 6, edge=0, width=.004)
        for yy in (ya + .16, yb - .16):
            for xx in (xl + .11, xr - .11):
                b.box((xx, yy, FLOOR + .35), (.043, .05, .66), 2, edge=0, width=.0025)
                b.box((xx, yy, FLOOR + .055), (.28, .14, .045), 2, edge=0, width=.003)
        _receiver(state, f'console {ya} top', (xl, ya, FLOOR + top + .0328),
                  (xr-xl, 0, 0), (0, yb-ya, 0), (0, 0, 1), .10, 'dce3ec', .65)
        _receiver(state, f'console {ya} apron', (xl-.001, ya+.03, FLOOR+.098),
                  (0, yb-ya-.06, 0), (0, 0, .61), (-1, 0, 0), .09, 'f4ddb2', 1.)
    b.box(((xl+xr)/2, y0+.025, FLOOR+.405), (xr-xl, .05, .615), 32, edge=0, width=.004)
    # Three short pen-cup compartments visible on the source console.
    for i in range(3):
        b.box((7.79+i*.047, 3.24, FLOOR+top+.076), (.041, .090, .088), 2, edge=0, width=.0015)
        b.box((7.79+i*.047, 3.24, FLOOR+top+.122), (.037, .086, .007), 0)
    for i, (xx, yy) in enumerate(((8.62, 1.12), (8.60, 4.54))):
        slots.append((xx, yy, math.pi-.03 if i else math.pi+.05, f'console {i}'))
    for xx, yy, angle, name in slots:
        obj = base._instance(collection, chair_mesh, 'OFFICE R17 chair '+name,
                             (xx, yy, FLOOR), angle)
        obj.scale = (1., .85, .82)
        objects.append(obj)
    body = b.object(collection, 'OFFICE R17 corridor authored desks and supports')
    objects.append(body)
    state['r17_station_layout'] = {'central_near_y': list(STATION_Y),
        'central_count': len(STATION_Y), 'far_side_y': [24.8, 39., 53.8, 66.5],
        'chair_slots': [{'x':x,'y':y,'yaw':a,'name':n} for x,y,a,n in slots],
        'right_console_bounds': [xl,xr,y0,y1], 'reference_raster_inputs': 0}
    return objects


def _detail_architecture(state, mats, layout):
    b = base._Mesh(mats)
    # F326 corner rays meet z=-.8 at y=-2.4. The inherited shell stopped
    # at-1.5 and exposed an upper-floor/world gap after editorial slab release.
    b.box((10.75, -4.75, -.76), (21.5, 6.50, .08), 28)
    # Distant source end windows are a finite room return, not a blank void.
    for i in range(6):
        xx = 3.20 + i*.86
        b.box((xx+.40, 71., FLOOR+1.65), (.80, .075, 2.85), 21,
              edge=0, width=.006, face_mats=[21, 21, 21, 21, 21, 21])
        b.box((xx, 70.94, FLOOR+1.65), (.045,.06,2.85), 2, edge=0,width=.003)
    # Sparse masonry/paint joints belong to finite faces of the first columns.
    for row in range(3):
        cx=layout['column_x'];cy=layout['column_y']+row*layout['column_pitch']
        w=layout['column_width'];d=layout['column_depth'];front=cy-d/2-.003
        for k, z in enumerate((.34, 1.22, 2.22, 3.20)):
            points=[(cx-w*.49,front,FLOOR+z), (cx-w*.08,front,FLOOR+z+.006),
                    (cx+w*.22,front,FLOOR+z-.012), (cx+w*.49,front,FLOOR+z+.004)]
            b.polyline(points,.0032,21)
            if k%2==0:
                b.polyline([(cx-w*.26,front,FLOOR+z+.08),
                            (cx-w*.25,front,FLOOR+z+.37),
                            (cx+w*.05,front,FLOOR+z+.35)],.0027,21)
        for k in range(7):
            zz=.43+k*.40;xx=cx-w*.33+(k%3)*w*.20
            b.polyline([(xx,front,FLOOR+zz),(xx+w*.15,front,FLOOR+zz+.025)],.0023,22)
    obj=b.object(state['collection'],'OFFICE R17 finite ceiling extension and structural details')
    return [obj]


def _build_corridor(state):
    mats=_corridor_materials(state);old_mats=state['materials']
    old_table,old_plant=base._table_bank,base._source_corridor_plant
    state['materials']=mats
    try:
        # Keep shell, window assemblies, fixture locations,40 room and their
        # owning topology. Replace only the generic furniture construction.
        base._table_bank=lambda *args,**kwargs: None
        base._source_corridor_plant=_corridor_plant
        objects=r16._ORIGINAL['_build_floor'](state,1)
    finally:
        base._table_bank=old_table;base._source_corridor_plant=old_plant
        state['materials']=old_mats
    for obj in list(objects):
        if (' chair ' in obj.name or ' angle lamp ' in obj.name
                or obj.name=='OFFICE Floor1 foreground lamp'):
            objects.remove(obj);bpy.data.objects.remove(obj,do_unlink=True)
    layout=state['contract']['r14_layout']['corridor']
    objects.extend(_furniture(state,mats,layout))
    objects.extend(_detail_architecture(state,mats,layout))
    r16._separate_slab(state,objects,1)
    state['objects'].extend(objects)
    state['r17_occluding_objects']=objects
    _receiver(state,'room floor',(0.13,-6.,FLOOR+.0005),(10.05,0,0),(0,38.,0),(0,0,1),.14,'ffe8b6',1.)
    _receiver(state,'room ceiling',(0.10,-8.,-.8005),(10.16,0,0),(0,40.,0),(0,0,-1),.16,'dcd0ba',.83)
    _receiver(state,'right return wall',(layout['room_right_x']-.001,-7.,FLOOR+.035),
              (0,layout['room_front_y']+7.,0),(0,0,3.33),(-1,0,0),.13,'efdbb8',.91)


def _occlusion_tree(objects):
    vertices=[];faces=[]
    for obj in objects:
        if obj.type!='MESH' or 'ceiling glow' in obj.name or 'editorial slab' in obj.name:
            continue
        start=len(vertices)
        vertices.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        faces.extend(tuple(start+i for i in p.vertices) for p in obj.data.polygons)
    return BVHTree.FromPolygons(vertices,faces,all_triangles=False,epsilon=.00001)


def _aperture_weight(point, tree):
    if point.x<=.165:return 0.
    ray=point-LIGHT_ORIGIN
    q=LIGHT_ORIGIN+ray*((.16-LIGHT_ORIGIN.x)/ray.x)
    edge=max((min(q.y-a,b-q.y,q.z-c,d-q.z) for a,b,c,d in APERTURES),default=-1.)
    if edge<=0:return 0.
    toward=LIGHT_ORIGIN-point;distance=toward.length;toward.normalize()
    hit=tree.ray_cast(point+toward*.006,toward,distance-.018)
    if hit[0] is not None:return 0.
    return min(1.,edge/.065)


def _project_light(state):
    """Native sampling computes shadows once on actual receiving surfaces.

    Every vertex retains the room's world coordinates. Geometry occlusion
    tests use the actual room, desk, chair and window meshes; the renderer
    supplies view occlusion. No test ray is cast from the camera.
    """
    bpy.context.view_layer.update()
    tree=_occlusion_tree(state['r17_occluding_objects'])
    state['r17_light_controls']=[]
    totals={'receivers':0,'vertices':0,'quads':0,'illuminated_vertices':0}
    for receiver in state['r17_receivers']:
        o,u,v,n=(receiver[k] for k in ('origin','u','v','normal'))
        nu=max(1,math.ceil(u.length/receiver['step']));nv=max(1,math.ceil(v.length/receiver['step']))
        vertices=[];weights=[];faces=[]
        for j in range(nv+1):
            for i in range(nu+1):
                p=o+u*(i/nu)+v*(j/nv)
                weights.append(_aperture_weight(p+n*.003,tree)*receiver['strength'])
                vertices.append(tuple(p+n*.0015))
        for j in range(nv):
            for i in range(nu):
                a=j*(nu+1)+i;q=(a,a+1,a+nu+2,a+nu+1)
                if max(weights[k] for k in q)>.0:faces.append(q)
        if not faces:continue
        mat=base._soft_alpha_paint('R17 aperture '+receiver['name'],receiver['color'],.90,attribute=True)
        mesh=bpy.data.meshes.new('OFFICE R17 light support '+receiver['name'])
        mesh.from_pydata(vertices,[],faces);mesh.materials.append(mat);mesh.update()
        attr=mesh.color_attributes.new(name='OfficeLightWeight',type='FLOAT_COLOR',domain='POINT')
        for data,weight in zip(attr.data,weights):data.color=(weight,weight,weight,1.)
        obj=bpy.data.objects.new('OFFICE R17 received aperture light '+receiver['name'],mesh)
        state['collection'].objects.link(obj)
        obj['gravity_native_geometry']=True;obj['gravity_no_outline']=True
        obj['gravity_reference_pixels']=0;obj['receiver_owner']=receiver['name']
        obj['transport']='finite real window openings; native room-mesh occlusion; world surface support'
        state['objects'].append(obj)
        state['r17_light_controls'].append(mat.node_tree.nodes['Native pigment opacity'])
        totals['receivers']+=1;totals['vertices']+=len(vertices);totals['quads']+=len(faces)
        totals['illuminated_vertices']+=sum(w>0 for w in weights)
    state['r17_light_geometry']=totals


def _window_apertures(state):
    mat=base._soft_alpha_paint('R17 luminous real window apertures','f9e5b5',.92)
    b=base._Mesh([mat])
    for a,c,z0,z1 in APERTURES:
        # Thin native volume on the actual window plane, behind mullions.
        b.box((.112,(a+c)/2,(z0+z1)/2),(.008,c-a,z1-z0),0)
    obj=b.object(state['collection'],'OFFICE R17 finite luminous corridor apertures')
    state['objects'].append(obj)
    state['r17_aperture_control']=mat.node_tree.nodes['Native pigment opacity']
    values=base._camera_values(state['contract'],332)
    paths=[[(540,377),(554,381),(551,398),(545,396)],
           [(569,384),(590,392),(578,423),(583,449),(572,467),(563,451),(566,426)],
           [(612,400),(630,408),(634,426),(625,441),(632,464),(621,476),(609,454),(612,437),(605,424)]]
    peak=base._soft_alpha_paint('R17 luminous broken pane areas','fff2c2',.96)
    b=base._Mesh([peak])
    for path in paths:
        b.face([base._native_point(values,*p,x=.128) for p in path],0)
    obj=b.object(state['collection'],'OFFICE R17 jagged fracture aperture areas')
    state['objects'].append(obj);state['r17_peak_aperture']=obj
    state['r17_peak_control']=peak.node_tree.nodes['Native pigment opacity']


def _lamp_pools(state):
    # Lamp/source geometry owns the pool, including its exact top support.
    # The inherited lambda-derived pool used a neighboring point/height and
    # never produced the visible source oval beside the front shade.
    mats=state['r17_materials']
    bpy.context.view_layer.update()
    for index,(lamp,z) in enumerate(state['r17_lamps']):
        point=lamp.matrix_world@Vector((-.235,0,0));point.z=z
        if lamp.name.endswith('foreground source lamp'):
            point=Vector((4.9459,-1.8504,z))
        for material in (mats[4],mats[5]):
            t=material.node_tree
            base._surface_ellipse(material,'R17 owned lamp pool '+str(index),point,
                Vector((.20,0,0)),Vector((0,.205,0)),'f9e3ae',.90)
            # Narrow penumbra makes a real illustrative lamp pool, not a wash.
            fade=t.nodes['R17 owned lamp pool '+str(index)+' penumbra']
            fade.inputs['From Min'].default_value=.80;fade.inputs['From Max'].default_value=1.12


def build(scene,frame=309):
    state=r16.build(scene,frame)
    removed=_drop(state,lambda o: o.name.startswith('OFFICE Floor1 ')
        or o.name.startswith('OFFICE R16 corridor ')
        or o.name=='OFFICE R16 Floor1 editorial slab section'
        or o.name=='OFFICE R16 Floor2 sparse source desk details')
    state['r17_receivers']=[];state['r17_lamps']=[]
    _build_corridor(state)
    _project_light(state)
    _window_apertures(state)
    _lamp_pools(state)
    state['version']=VERSION;state['source_sha256']=source_id()
    state['stats']['version']=VERSION
    state['stats']['r17_replaced_objects']=removed
    state['stats']['r17_changes']=['observed corridor station cadence and chair slots',
        'split-back pedestal caster chairs and small faceted lamps',
        'finite ceiling shell coverage', 'world-window-aperture receiver light with native occlusion',
        'owned source lamp pools', 'pointed bent plant blades',
        'omitted unmatched R16 lower worktop cup and paper']
    set_frame(state,frame)
    return state


def set_frame(state,frame,*,keyframe=False):
    receipt=r16.set_frame(state,frame,keyframe=keyframe)
    mats=state['r17_materials']
    for original,mat in zip(state['materials'],mats):
        for node in original.node_tree.nodes:
            if node.type not in {'RGB','VALUE'}:continue
            target=mat.node_tree.nodes.get(node.name)
            if target is None:continue
            target.outputs[0].default_value=node.outputs[0].default_value
            if keyframe:target.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    peak=base._source_signal([(309,0.),(330,0.),(331,1.),(333,1.),(334,0.),(354,0.)],frame)
    for index,c0,c1 in ((21,'565466','1d285c'),(22,'a79378','26336a')):
        a,b=linear_rgba(c0),linear_rgba(c1)
        node=mats[index].node_tree.nodes['sRGB palette converted once']
        node.outputs[0].default_value=tuple(x+(y-x)*peak for x,y in zip(a,b))
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    # The actual aperture field replaces only the corridor fan/ellipse.
    node=mats[28].node_tree.nodes['Office event ceiling amount'];node.outputs[0].default_value=0.
    if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    for fx in state['fx']:
        if fx['event']['floor']==1:
            fx['slashes'].hide_render=True
            if keyframe:fx['slashes'].keyframe_insert(data_path='hide_render',frame=frame)
    level=base._source_signal([(309,0.),(324,.78),(328,.78),(329,.88),(330,.90),
        (331,1.),(333,1.),(335,.90),(338,.75),(340,0.),(354,0.)],frame)
    for node in state['r17_light_controls']+[state['r17_aperture_control']]:
        node.outputs[0].default_value=level
        if keyframe:node.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    obj=state['r17_peak_aperture'];obj.hide_render=not 331<=frame<=333
    if keyframe:obj.keyframe_insert(data_path='hide_render',frame=frame)
    receipt['version']=VERSION;receipt['r17_corridor_aperture_amount']=level
    return receipt


def validate(state):
    receipt=r16.validate(state)
    receipt['version']=VERSION
    receipt['r17_station_layout']=state['r17_station_layout']
    receipt['r17_light_geometry']=state['r17_light_geometry']
    receipt['r17_window_light_origin_world']=list(LIGHT_ORIGIN)
    receipt['r17_window_aperture_intervals']=list(APERTURES)
    receipt['r17_receiver_ownership']='finite native world surfaces; room mesh occlusion; no camera rays or masks'
    receipt['r17_ceiling_shell_y_extent']=[-8.,78.]
    receipt['r17_camera_and_actor_contract_changed']=False
    receipt['visual_status']='NO_ACTUAL_R17_IMAGES_YET'
    if not state['r17_light_geometry']['quads']:
        raise RuntimeError('No native aperture light reached an owned room surface')
    return receipt
