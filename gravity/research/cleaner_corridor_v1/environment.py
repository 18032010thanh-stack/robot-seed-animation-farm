"""Connected native corridor/window scenery for the elderly-cleaner shots.

One common world is viewed by ordinary perspective cameras. Detail belongs
to actual walls, floor, vault, glass and props. No reference image or moving
screen-space wall artwork is used. Character integration is separate.
"""
from __future__ import annotations
import json
import math
from pathlib import Path
import random

import bpy
from mathutils import Vector
from volumetric.materials import linear_rgba
from research.mountain_landscape_v1.geometry import Mesh,polyline

HERE=Path(__file__).resolve().parent
FIT=json.loads((HERE/'camera_fit.json').read_text())
WORLD=FIT['world'];REVERSE_WORLD=FIT['reverse_world']
FRAMES=tuple(range(8316,8376))+tuple(range(8398,8437))
REFERENCE_SHA256='b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'


def interpolate(rows,frame):
    rows=sorted(rows)
    if frame<=rows[0][0]:return tuple(rows[0][1:])
    if frame>=rows[-1][0]:return tuple(rows[-1][1:])
    i=next(i for i in range(len(rows)-1) if rows[i][0]<=frame<=rows[i+1][0]);a,b=rows[i:i+2]
    h=b[0]-a[0];t=(frame-a[0])/h
    def slope(j,c):
        if j==0:return (rows[1][c]-rows[0][c])/(rows[1][0]-rows[0][0])
        if j==len(rows)-1:return 0.
        ha=rows[j][0]-rows[j-1][0];hb=rows[j+1][0]-rows[j][0]
        da=(rows[j][c]-rows[j-1][c])/ha;db=(rows[j+1][c]-rows[j][c])/hb
        if da*db<=0:return 0.
        u,v=2*hb+ha,hb+2*ha;return (u+v)/(u/da+v/db)
    return tuple((2*t**3-3*t*t+1)*a[c]+(t**3-2*t*t+t)*h*slope(i,c)
                 +(-2*t**3+3*t*t)*b[c]+(t**3-t*t)*h*slope(i+1,c) for c in range(1,len(a)))


def camera_values(frame):
    if frame not in FRAMES:raise ValueError('Cleaner corridor scope excludes the frontal child cut8376–8397')
    family=FIT['cameras'] if frame<=8375 else FIT['reverse_cameras']
    rows=[[int(f),*c['location'],c['yaw'],c['pitch'],c['lens_mm']] for f,c in family.items()]
    x,y,z,yaw,pitch,lens=interpolate(rows,frame)
    return {'location':(x,y,z),'yaw':yaw,'pitch':pitch,'lens_mm':lens}


def camera_basis(frame):
    c=camera_values(frame);yaw=c['yaw'];pitch=c['pitch']
    forward=Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    right=Vector((math.cos(yaw),-math.sin(yaw),0));up=right.cross(forward)
    return Vector(c['location']),right,up,forward


def ray_to_plane(frame,u,v,axis='Y',value=2.20):
    """Intersect a full-1920x1080 source design ray with a real world plane.

    Intended for sparse character/prop staging, not whole-frame artwork.
    It rejects a behind-camera intersection instead of silently flattening.
    """
    index={'X':0,'Y':1,'Z':2}[axis.upper()];origin,right,up,forward=camera_basis(frame)
    focal=1920*camera_values(frame)['lens_mm']/36
    direction=forward+right*((u-960)/focal)+up*((540-v)/focal)
    if abs(direction[index])<1e-9:raise ValueError('Staging ray parallel to world plane')
    distance=(value-origin[index])/direction[index]
    if distance<=0:raise ValueError('Staging plane is behind the camera')
    return origin+direction*distance


def window_point(u,v,depth=0.):
    """Normalized aperture coordinates: u runs near→far Y, v runs bottom→top."""
    return Vector((-depth,WORLD['window_y_near']+u*(WORLD['window_y_far']-WORLD['window_y_near']),
                   WORLD['window_z_bottom']+v*(WORLD['window_z_top']-WORLD['window_z_bottom'])))


def pigment(name,color,*,wear=.0,alpha=1.,light=True,glow=1.):
    m=bpy.data.materials.new('CORRIDOR '+name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=t.nodes;l=t.links
    rgb=n.new('ShaderNodeRGB');rgb.outputs[0].default_value=linear_rgba(color);color_socket=rgb.outputs[0]
    if wear:
        noise=n.new('ShaderNodeTexNoise');noise.noise_dimensions='3D';noise.inputs['Scale'].default_value=8.5;noise.inputs['Detail'].default_value=3.;noise.inputs['Roughness'].default_value=.72
        geo=n.new('ShaderNodeNewGeometry');l.new(geo.outputs['Position'],noise.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.32;ramp.color_ramp.elements[0].color=(.40,.43,.50,1)
        ramp.color_ramp.elements[1].position=.69;ramp.color_ramp.elements[1].color=(1.,1.,1.,1.)
        l.new(noise.outputs['Fac'],ramp.inputs[0]);mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=wear
        l.new(color_socket,mul.inputs[1]);l.new(ramp.outputs[0],mul.inputs[2]);color_socket=mul.outputs[0]
    if light:
        geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0])
        # Warm light has a finite world-space source near the observation
        # aperture. It stays attached to the room through every camera move.
        distance=n.new('ShaderNodeVectorMath');distance.operation='DISTANCE';distance.inputs[1].default_value=(.12,2.3,1.75);l.new(geo.outputs['Position'],distance.inputs[0])
        falloff=n.new('ShaderNodeMapRange');falloff.clamp=True;falloff.inputs['From Min'].default_value=.3;falloff.inputs['From Max'].default_value=5.
        falloff.inputs['To Min'].default_value=.40;falloff.inputs['To Max'].default_value=0.;l.new(distance.outputs['Value'],falloff.inputs['Value'])
        warm=n.new('ShaderNodeMixRGB');warm.blend_type='MIX';l.new(falloff.outputs['Result'],warm.inputs[0]);l.new(color_socket,warm.inputs[1]);warm.inputs[2].default_value=linear_rgba('e8c6a3')
        color_socket=warm.outputs[0]
    emission=n.new('ShaderNodeEmission');l.new(color_socket,emission.inputs['Color']);emission.inputs['Strength'].default_value=glow
    diffuse=n.new('ShaderNodeBsdfDiffuse');l.new(color_socket,diffuse.inputs['Color']);diffuse.inputs['Roughness'].default_value=1
    blend=n.new('ShaderNodeMixShader');blend.inputs[0].default_value=.72;l.new(diffuse.outputs[0],blend.inputs[1]);l.new(emission.outputs[0],blend.inputs[2]);final=blend.outputs[0]
    if alpha<1:
        transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=alpha
        l.new(transparent.outputs[0],mix.inputs[1]);l.new(final,mix.inputs[2]);final=mix.outputs[0]
    out=n.new('ShaderNodeOutputMaterial');l.new(final,out.inputs['Surface']);m['reference_image_inputs']=0
    return m


def box(name,lo,hi,collection,material,ink=None,width=.002):
    a,b,c=lo;x,y,z=hi
    points=[(a,b,c),(x,b,c),(x,y,c),(a,y,c),(a,b,z),(x,b,z),(x,y,z),(a,y,z)]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    m=Mesh();m.indexed(points,faces);obj=m.object('CORRIDOR '+name,collection,[material])
    if ink:
        for k,ids in enumerate(((0,1,2,3,0),(4,5,6,7,4),(0,4),(1,5),(2,6),(3,7))):
            line=polyline('CORRIDOR '+name+f' outline{k}',[points[i] for i in ids],width,ink,collection);line['detail_owner']=obj.name
    return obj


def plane(name,points,collection,material):
    m=Mesh();m.face(points);return m.object('CORRIDOR '+name,collection,[material])


def patch_wear(name,axis,coordinate,u_range,v_range,count,seed,collection,materials,avoid=None):
    rng=random.Random(seed);mesh=Mesh()
    for i in range(count):
        u=rng.uniform(*u_range);v=rng.uniform(*v_range)
        if avoid and avoid(u,v):continue
        w=rng.uniform(.014,.10);h=rng.uniform(.01,.065)
        points=[]
        for j in range(7):
            a=j*math.tau/7;r=rng.uniform(.60,1.2);uu=u+math.cos(a)*w*r;vv=v+math.sin(a)*h*r
            if axis=='X':points.append((coordinate,uu,vv))
            elif axis=='Y':points.append((uu,coordinate,vv))
            else:points.append((uu,vv,coordinate))
        mesh.face(points,rng.randrange(len(materials)))
    obj=mesh.object('CORRIDOR '+name,collection,materials);obj['surface_owner_axis']=axis;obj['source_pixels']=0;return obj


def ring_x(name,x,y,z,radius,width,collection,materials,segments=96):
    m=Mesh()
    for i in range(segments):
        a=i*math.tau/segments
        for xx,rr in ((x,radius-width),(x,radius),(x-.07,radius),(x-.07,radius-width)):
            m.vertex((xx,y+math.cos(a)*rr,z+math.sin(a)*rr))
    for i in range(segments):
        for j in range(4):
            m.faces.append((i*4+j,((i+1)%segments)*4+j,((i+1)%segments)*4+(j+1)%4,i*4+(j+1)%4));m.materials.append(j%len(materials))
    return m.object('CORRIDOR '+name,collection,materials)


def build_shell(collection,m):
    w=WORLD['width'];h=WORLD['ceiling'];end=WORLD['end_y'];yn=WORLD['window_y_near'];yf=WORLD['window_y_far'];zb=WORLD['window_z_bottom'];zt=WORLD['window_z_top'];rail=WORLD['rail_z']
    room=[]
    floor=box('continuous corridor floor',(-.18,-6,-.10),(w+.18,end+.18,0),collection,m['floor'])
    room.append(box('continuous corridor ceiling',(-.18,-6,h),(w+.18,end+.18,h+.15),collection,m['ceiling']))
    room.append(box('left wall before aperture',(-.18,-6,0),(0,yn,h),collection,m['upper']))
    room.append(box('left wall after aperture',(-.18,yf,0),(0,end,h),collection,m['upper']))
    room.append(box('left wall below aperture',(-.18,yn,0),(0,yf,zb),collection,m['upper']))
    room.append(box('left wall above aperture',(-.18,yn,zt),(0,yf,h),collection,m['upper']))
    wy0=REVERSE_WORLD['warm_window_y_near'];wy1=REVERSE_WORLD['warm_window_y_far'];wz0=REVERSE_WORLD['warm_window_z_bottom'];wz1=REVERSE_WORLD['warm_window_z_top']
    for name,lo,hi in [('right wall near',(w,-6,0),(w+.18,wy0,h)),('right wall far',(w,wy1,0),(w+.18,end,h)),
                       ('right wall under warm window',(w,wy0,0),(w+.18,wy1,wz0)),('right wall over warm window',(w,wy0,wz1),(w+.18,wy1,h))]:
        room.append(box(name,lo,hi,collection,m['upper']))
    room.append(box('far end wall',(-.18,end,0),(w+.18,end+.16,h),collection,m['upper']))
    # Matching green lower wall fields share exactly the physical openings.
    for y0,y1 in [(-6,yn),(yf,end)]:
        room.append(box('left green lower panel',(.001,y0,0),(.008,y1,rail),collection,m['lower']))
    room.append(box('left green below window',(.001,yn,0),(.008,yf,zb-.01),collection,m['lower']))
    room.append(box('right green lower panels',(w-.009,-6,0),(w-.002,end,rail),collection,m['lower']))
    room.append(box('far green lower panel',(0,end-.009,0),(w,end-.002,rail),collection,m['lower']))
    for x in (.013,w-.013):
        for y0,y1 in ([(-6,yn),(yf,end)] if x<w*.5 else [(-6,end)]):
            box('continuous wall rail',(x-.015,y0,rail-.027),(x+.015,y1,rail+.027),collection,m['ink'])
    # Exact single world-space chord across the circular vault.
    box('vault crossing wall rail',(.145,yf,rail-.031),(.173,8.5,rail+.031),collection,m['ink'])
    for i in range(3):
        box(f'left overhead service trunk{i}',(.01+i*.035,-6,h-.10-i*.015),(.035+i*.035,end,h-.025-i*.015),collection,m['frame'],m['ink'])
    # Physical room seen through the observation aperture.
    depth=WORLD['room_depth'];ry0=yn-.75;ry1=yf+.9
    room.extend([box('chamber floor behind window',(-depth,ry0,-.10),(-.18,ry1,0),collection,m['room']),
                 box('chamber back panel wall',(-depth-.10,ry0,0),(-depth,ry1,h),collection,m['room']),
                 box('chamber far side wall',(-depth,ry1,0),(0,ry1+.12,h),collection,m['room']),
                 box('chamber near side wall',(-depth,ry0-.12,0),(0,ry0,h),collection,m['room']),
                 box('chamber ceiling',(-depth,ry0,h),(0,ry1,h+.1),collection,m['room'])])
    for j in range(7):
        z=.12+j*.48;polyline(f'CORRIDOR chamber back seam z{j}',[(-depth+.005,ry0,z),(-depth+.005,ry1,z)],.003,m['ink'],collection)
    for j in range(8):
        y=ry0+j*.46;polyline(f'CORRIDOR chamber back seam y{j}',[(-depth+.006,y,0),(-depth+.006,y,h)],.003,m['ink'],collection)
    patch_wear('chamber blue panel paint loss','X',-depth+.007,(ry0,ry1),(.1,h-.05),470,8316,collection,[m['wear_room'],m['wear_room_dark']])
    # Chalklike tallies are native short strokes on the chamber back panel.
    for row in range(19):
        for column in range(7):
            y=yn+.08+column*.045;z=1.13+row*.035
            polyline(f'CORRIDOR chamber tally {row}_{column}',[(-depth+.009,y,z),(-depth+.009,y+.006,z+.020)],.0019,m['wear_room'],collection)
    return floor,room


def build_window(collection,m):
    yn=WORLD['window_y_near'];yf=WORLD['window_y_far'];zb=WORLD['window_z_bottom'];zt=WORLD['window_z_top'];d=WORLD['window_reveal_depth']
    frame=[];size=.065
    for name,lo,hi in [
        ('observation near jamb',(-d,yn-size,zb-size),(.075,yn,zt+size)),
        ('observation far jamb',(-d,yf,zb-size),(.075,yf+size,zt+size)),
        ('observation upper lintel',(-d,yn,zt),(.075,yf,zt+size)),
        ('observation sill',(-d,yn,zb-size),(.12,yf,zb))]:
        obj=box(name,lo,hi,collection,m['frame'],m['ink'],.003);obj['geometry_role']='connected_thick_observation_reveal';frame.append(obj)
    glass_x=-d+.012
    glass=plane('single observation glass',[(glass_x,yn,zb),(glass_x,yf,zb),(glass_x,yf,zt),(glass_x,yn,zt)],collection,m['glass'])
    glass['geometry_role']='one_shared_glass_plane'
    # Two thin illustrative highlights belong to this exact pane. Viewed
    # from the reverse camera, the same native bands reverse their diagonal.
    span=yf-yn;highlights=[]
    for index,(offset,width) in enumerate(((.18,.047),(.34,.018))):
        y0=yn+span*offset;y1=min(yf-.03,y0+span*.44)
        points=[(glass_x+.002,y0,zb+.045),(glass_x+.002,y0+width,zb+.045),
                (glass_x+.002,y1+width,zt-.055),(glass_x+.002,y1,zt-.055)]
        obj=plane('observation diagonal reflection '+str(index),points,collection,m['reflection']);obj['surface_owner']=glass.name;highlights.append(obj)
    # Fasteners are real short-axis disks on the frame, not screen decals.
    for j,y in enumerate((yn-.033,yf+.033)):
        for k,z in enumerate((zb+.16,zt-.16)):
            ring_x(f'observation jamb fastener {j}_{k}',-.14,y,z,.018,.006,collection,[m['bolt'],m['ink']],12)
    # Connected right-side warm aperture and shallow room beyond it.
    x=WORLD['width'];y0=REVERSE_WORLD['warm_window_y_near'];y1=REVERSE_WORLD['warm_window_y_far'];z0=REVERSE_WORLD['warm_window_z_bottom'];z1=REVERSE_WORLD['warm_window_z_top']
    for name,lo,hi in [('warm near return',(x-.035,y0-.05,z0-.05),(x+.32,y0,z1+.05)),
                       ('warm far return',(x-.035,y1,z0-.05),(x+.32,y1+.05,z1+.05)),
                       ('warm lintel',(x-.035,y0,z1),(x+.32,y1,z1+.05)),
                       ('warm sill',(x-.035,y0,z0-.05),(x+.32,y1,z0))]:
        frame.append(box(name,lo,hi,collection,m['warm_frame'],m['ink']))
    plane('warm room behind right aperture',[(x+.33,y0,z0),(x+.33,y1,z0),(x+.33,y1,z1),(x+.33,y0,z1)],collection,m['warm_glow'])
    for i in range(3):
        y=y0+.26+i*.40;box(f'warm room hanging panel {i}',(x+.30,y,2.28+.11*(i%2)),(x+.32,y+.22,2.70),collection,m['warm_panel'],m['ink'])
    for offset in (.22,.39):
        p=[(x+.29,y0+offset,z1-.02),(x+.29,y0+offset+.045,z1-.02),
           (x+.29,y0+offset+.76,z0+.015),(x+.29,y0+offset+.70,z0+.015)]
        plane('warm window diagonal reflection',p,collection,m['reflection'])
    return {'frame_objects':frame,'glass':glass,'highlights':highlights,
            'plane_x':glass_x,'aperture_plane_x':0.,'y_near':yn,'y_far':yf,'z_bottom':zb,'z_top':zt,
            'room_back_x':-WORLD['room_depth'],'connected_room':True,'local_point':window_point}


def build_vault(collection,m):
    y=WORLD['vault_y'];z=WORLD['vault_z'];r=WORLD['vault_radius'];objects=[]
    pts=[(.025,y+math.cos(i*math.tau/128)*r*.965,z+math.sin(i*math.tau/128)*r*.965) for i in range(128)]
    objects.append(plane('vault recessed round disc',pts,collection,m['vault']))
    objects.append(ring_x('vault outer structural ring',.105,y,z,r,.075,collection,[m['vault_edge'],m['frame'],m['ink']]))
    objects.append(ring_x('vault inner circle',.115,y,z,r*.84,.018,collection,[m['frame'],m['ink']]))
    for rr in (r,r-.075,r*.84,r*.84-.018):
        pts=[(.12,y+math.cos(i*math.tau/128)*rr,z+math.sin(i*math.tau/128)*rr) for i in range(128)]
        polyline('CORRIDOR vault circular ink rim',pts,.0028,m['ink'],collection,True)
    for j in range(31):
        zz=z-r*.81+j*(r*1.62/30);dy=math.sqrt(max(0,(r*.815)**2-(zz-z)**2))
        polyline(f'CORRIDOR vault actual panel seam {j}',[(.03,y-dy,zz),(.03,y+dy,zz)],.0022,m['ink'],collection)
    # Real offset hub/wheel shares the vault plane, with concentric rings and
    # asymmetric spokes visible through the foreground wall rail.
    hy=y-.08;hz=z-.10;hr=r*.235
    for rr in (hr,hr*.89,hr*.62):objects.append(ring_x('vault inner wheel',.13,hy,hz,rr,.013,collection,[m['wheel'],m['ink']],64))
    for j in range(13):
        a=j*math.tau/13;pts=[(.14,hy+math.cos(a)*hr*.13,hz+math.sin(a)*hr*.13),(.14,hy+math.cos(a+.12)*hr*.90,hz+math.sin(a+.12)*hr*.90)]
        polyline(f'CORRIDOR vault wheel spoke{j}',pts,.005,m['ink'],collection)
    rng=random.Random(331)
    wear=Mesh()
    for i in range(245):
        a=rng.uniform(0,math.tau);rr=rng.uniform(.935,.987)*r;w=rng.uniform(.009,.032);h=rng.uniform(.008,.027)
        cy=y+math.cos(a)*rr;cz=z+math.sin(a)*rr
        wear.face([(.123,cy-w,cz),(.123,cy-w*.2,cz+h),(.123,cy+w,cz+h*.4),(.123,cy+w*.4,cz-h),(.123,cy-w*.6,cz-h*.3)],i%3)
    objects.append(wear.object('CORRIDOR vault irregular paint chips',collection,[m['wear_room'],m['wear_pink'],m['wear_room_dark']]))
    for i in range(18):
        a=i*math.tau/18;ring_x(f'vault perimeter rivet{i}',.129,y+math.cos(a)*r*.967,z+math.sin(a)*r*.967,.012,.004,collection,[m['bolt'],m['ink']],10)
    return objects


def hollow_cup(name,center,radius,height,collection,m):
    x,y,z=center;mesh=Mesh();n=16
    for zz,rr in ((z,radius*.82),(z+height,radius),(z+height,radius*.78),(z+height*.16,radius*.70)):
        for i in range(n):
            a=i*math.tau/n;mesh.vertex((x+rr*math.cos(a),y+rr*math.sin(a),zz))
    for layer in range(3):
        for i in range(n):
            a=layer*n+i;b=layer*n+(i+1)%n;mesh.faces.append((a,b,b+n,a+n));mesh.materials.append(0 if layer!=2 else 1)
    mesh.faces.append(tuple(range(3*n,4*n)));mesh.materials.append(1)
    obj=mesh.object('CORRIDOR '+name,collection,[m['cup'],m['frame']]);points=[]
    for j in range(25):
        a=-math.pi*.64+j/24*math.pi*1.28;points.append((x+radius+math.cos(a)*radius*.65,y,z+height*.55+math.sin(a)*height*.35))
    polyline('CORRIDOR '+name+' handle',points,.008,m['cup'],collection);return obj


def props_and_details(collection,m):
    w=WORLD['width'];end=WORLD['end_y'];rail=WORLD['rail_z'];objects=[]
    # Source-observed right bench, two supports, narrow back slat and cup.
    objects.append(box('bench seat',(w-.84,4.65,.46),(w-.18,7.95,.52),collection,m['wood'],m['ink']))
    for y in (4.82,7.55):objects.append(box('bench block support',(w-.78,y,0),(w-.22,y+.32,.46),collection,m['frame'],m['ink']))
    objects.append(box('bench wall back slat',(w-.05,4.65,.91),(w-.025,8.18,1.04),collection,m['wood'],m['ink']))
    rng=random.Random(412)
    for j in range(12):
        y=rng.uniform(4.8,7.7);x=w-rng.uniform(.28,.70)
        polyline(f'CORRIDOR worn bench groove{j}',[(x,y,.523),(x+.03,y+.13,.524),(x+.01,y+.37,.524)],.003,m['ink'],collection)
    cup=hollow_cup('small bench cup',(w-.43,4.98,.523),.058,.14,collection,m);objects.append(cup)
    # Open faceted waste bin at the farther bench end.
    n=16;x=w-.88;y=8.12;mesh=Mesh()
    for z,r in ((.02,.13),(.35,.16)):
        for i in range(n):
            a=i*math.tau/n;mesh.vertex((x+r*math.cos(a),y+r*math.sin(a),z))
    for i in range(n):mesh.faces.append((i,(i+1)%n,(i+1)%n+n,i+n));mesh.materials.append(i%2)
    objects.append(mesh.object('CORRIDOR open waste bin',collection,[m['bin'],m['frame']]))
    polyline('CORRIDOR waste bin rim',[(x+.16*math.cos(i*math.tau/n),y+.16*math.sin(i*math.tau/n),.35) for i in range(n)],.005,m['ink'],collection,True)
    objects.append(polyline('CORRIDOR separate leaning shaft beside bench',[(w-.52,8.42,0),(w-.13,8.35,1.90)],.017,m['shaft'],collection))
    # Actual source's pale scraps/splinters on the floor near the bench.
    for i in range(25):
        x=2.04+rng.uniform(-.34,.34);y=7.65+rng.uniform(-.36,.36)
        polyline(f'CORRIDOR floor pale splinter{i}',[(x,y,.012),(x+rng.uniform(-.25,.25),y+rng.uniform(-.45,.45),.013)],.003,m['litter'],collection)
    # Three distinct left doors recede beyond the circular vault.
    for j,y in enumerate((8.9,12.4,16.9)):
        box(f'left door frame{j}',(.01,y-.51,0),(.09,y+.51,2.42),collection,m['frame'],m['ink'])
        plane(f'left recessed door leaf{j}',[(.097,y-.44,.04),(.097,y+.44,.04),(.097,y+.44,2.34),(.097,y-.44,2.34)],collection,m['door'])
        for z in (.32,1.44,2.1):polyline(f'CORRIDOR left door panel divider{j}_{z}',[(.102,y-.43,z),(.102,y+.43,z)],.003,m['ink'],collection)
    # Source right-side dark observation panels, visibly fewer and farther.
    for j,y in enumerate((8.3,13.7,18.9)):
        box(f'right dark panel bezel{j}',(w-.075,y-.56,rail),(w-.005,y+.56,2.26 if j==0 else 2.12),collection,m['frame'],m['ink'])
        plane(f'right dark panel glass{j}',[(w-.08,y-.47,rail+.07),(w-.08,y+.47,rail+.07),(w-.08,y+.47,2.18 if j==0 else 2.04),(w-.08,y-.47,2.18 if j==0 else 2.04)],collection,m['dark_glass'])
    # End door and a small light on its latch side.
    box('end doorway surround',(.72,end-.10,0),(2.35,end-.015,2.45),collection,m['frame'],m['ink'])
    plane('end door leaf',[(.80,end-.112,.04),(2.27,end-.112,.04),(2.27,end-.112,2.36),(.80,end-.112,2.36)],collection,m['door'])
    box('small floor vent',(1.25,end-2.3,.001),(1.95,end-1.93,.018),collection,m['ink'])
    # Hanging blue display seen high on the near right wall.
    box('near right display casing',(w-.16,4.75,2.15),(w-.02,5.94,3.10),collection,m['frame'],m['ink'],.004)
    plane('near right blue display',[(w-.169,4.83,2.25),(w-.169,5.86,2.25),(w-.169,5.86,3.0),(w-.169,4.83,3.0)],collection,m['display'])
    # Physical panel joints and surface-owned wear throughout the corridor.
    for side,x in [('left',.011),('right',w-.014)]:
        for j,y in enumerate((-2.,.0,3.5,7.5,11.5,15.5,19.5,23.5)):
            if side=='left' and WORLD['window_y_near']<y<WORLD['window_y_far']:continue
            polyline(f'CORRIDOR {side} panel seam{j}',[(x,y,.04),(x,y,WORLD['ceiling']-.03)],.0018,m['panel_line'],collection)
            for z in (.18,.74,1.75,2.88):
                plane(f'{side} small panel fastener',[(x+.001,y-.008,z-.008),(x+.001,y+.008,z-.008),(x+.001,y+.008,z+.008),(x+.001,y-.008,z+.008)],collection,m['panel_line'])
        avoid=lambda yy,zz: (side=='left' and WORLD['window_y_near']-.1<yy<WORLD['window_y_far']+.1 and WORLD['window_z_bottom']-.1<zz<WORLD['window_z_top']+.1) or (side=='right' and REVERSE_WORLD['warm_window_y_near']-.1<yy<REVERSE_WORLD['warm_window_y_far']+.1 and REVERSE_WORLD['warm_window_z_bottom']-.1<zz<REVERSE_WORLD['warm_window_z_top']+.1)
        patch_wear(f'{side} upper plaster paint loss','X',x+.001 if side=='left' else x-.001,(-3,end),(rail+.10,WORLD['ceiling']-.05),310,822 if side=='left' else 823,collection,[m['plaster_wear'],m['plaster_light']],avoid)
        patch_wear(f'{side} lower paint loss','X',x+.002 if side=='left' else x-.002,(-3,end),(.08,rail-.07),420,824 if side=='left' else 825,collection,[m['lower_wear'],m['lower_dark']],avoid)
        for j in range(185):
            y=rng.uniform(-3,end);z=rng.uniform(.12,rail-.08);length=rng.uniform(.025,.15)
            if side=='left' and WORLD['window_y_near']<y<WORLD['window_y_far'] and z>WORLD['window_z_bottom']:continue
            polyline(f'CORRIDOR {side} lower scored paint{j}',[(x,y,z),(x,y+length*.3,z+.008),(x,y+length,z-.003)],.0015,m['lower_dark'],collection)
    for y in (3.5,7.,10.5,14.,17.5,21.,24.):
        polyline('CORRIDOR continuous floor panel joint',[(0,y,.006),(w,y,.006)],.002,m['panel_line'],collection)
    for j in range(350):
        x=rng.uniform(.15,w-.15);y=rng.uniform(1,23);length=rng.uniform(.025,.17)
        polyline(f'CORRIDOR floor wear scratch{j}',[(x,y,.008),(x+.03,y+length*.42,.008),(x+.01,y+length,.008)],.0013,m['floor_wear'],collection)
    return {'props':objects,'bench_cup':cup}


def lighting(collection,m):
    lamps=[];h=WORLD['ceiling'];w=WORLD['width']
    for i,y in enumerate((2.6,8.4,14.4,20.,24.)):
        x=w*.52
        obj=box(f'ceiling lamp body{i}',(x-.12,y-.22,h-.19),(x+.12,y+.22,h-.10),collection,m['frame'],m['ink'])
        plane(f'ceiling lamp luminous underside{i}',[(x-.085,y-.15,h-.194),(x+.085,y-.15,h-.194),(x+.085,y+.15,h-.194),(x-.085,y+.15,h-.194)],collection,m['lamp'])
        data=bpy.data.lights.new(f'CORRIDOR ceiling light{i}','AREA');data.energy=38 if i else 52;data.shape='RECTANGLE';data.size=.9;data.size_y=1.5;data.color=(.78,.85,1.)
        light=bpy.data.objects.new(f'CORRIDOR ceiling light{i}',data);collection.objects.link(light);light.location=(x,y,h-.21);lamps.append(light)
        # Native circular receiver geometry is a source-observed stylized
        # pool, attached to this fixture's world-space floor footprint.
        r=1.05 if i else 1.65;points=[(x+math.cos(j*math.tau/64)*r,y+math.sin(j*math.tau/64)*r*.74,.004) for j in range(64)]
        pool=plane(f'ceiling lamp floor pool{i}',points,collection,m['pool']);pool['light_owner']=light.name
    data=bpy.data.lights.new('CORRIDOR light inside chamber aperture','AREA');data.energy=110;data.color=(1.,.73,.48);data.shape='RECTANGLE';data.size=1.0;data.size_y=1.1
    obj=bpy.data.objects.new('CORRIDOR light inside chamber aperture',data);collection.objects.link(obj);obj.location=(-.6,1.8,2.05);obj.rotation_euler=(Vector((1,0,-.15))).to_track_quat('-Z','Y').to_euler();lamps.append(obj)
    data=bpy.data.lights.new('CORRIDOR distant door lamp','POINT');data.energy=3;data.color=(.68,.8,1.);data.shadow_soft_size=.04
    obj=bpy.data.objects.new('CORRIDOR distant door lamp',data);collection.objects.link(obj);obj.location=(2.27,WORLD['end_y']-.25,1.1);lamps.append(obj)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.025,location=obj.location)
    dot=bpy.context.object;dot.name='CORRIDOR actual distant light core'
    for c in list(dot.users_collection):c.objects.unlink(dot)
    collection.objects.link(dot);dot.data.materials.append(m['distant_light'])
    return lamps


def set_frame(state,frame,keyframe=False):
    c=camera_values(frame);camera=state['camera'];origin,right,up,forward=camera_basis(frame)
    camera.location=origin;camera.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();camera.data.lens=c['lens_mm']
    if keyframe:
        for path in ('location','rotation_euler'):camera.keyframe_insert(data_path=path,frame=frame)
        camera.data.keyframe_insert(data_path='lens',frame=frame)


def build(scene):
    collection=bpy.data.collections.new('CORRIDOR connected cleaner environment');scene.collection.children.link(collection)
    colors={'upper':'9c918e','lower':'6c8785','ceiling':'716a75','floor':'535866','frame':'35374f','ink':'252139','room':'39435f',
            'vault':'3c4871','vault_edge':'566085','wheel':'6b7498','bolt':'686f8b','wood':'a7807d','cup':'b2b5c7','bin':'7d819b','shaft':'52405a',
            'litter':'8e93a2','door':'3e4059','dark_glass':'263a50','display':'7ba8d0','panel_line':'5d5765','floor_wear':'484e5a',
            'wear_room':'8c8798','wear_room_dark':'313b52','wear_pink':'bd9a9b','plaster_wear':'7e787b','plaster_light':'a59d97',
            'lower_wear':'65807f','lower_dark':'4a686e','warm_frame':'77696a','warm_glow':'bd9774','warm_panel':'ba9d77'}
    m={name:pigment(name,color,wear=.42 if name in {'room','vault','upper','lower','floor','door'} else 0,
                     light=name in {'upper','lower','floor','ceiling','wood'}) for name,color in colors.items()}
    m['glass']=pigment('cool transparent observation pane','526781',alpha=.10,light=False)
    m['reflection']=pigment('pane owned diagonal highlight','b9ccda',alpha=.43,light=False)
    m['pool']=pigment('fixture owned floor pool','9cabb5',alpha=.21,light=False)
    m['lamp']=pigment('fixture diffuser','a7bdd2',light=False,glow=1.2);m['distant_light']=pigment('distant door white core','f2f7ff',light=False,glow=6.)
    floor,shell=build_shell(collection,m);window=build_window(collection,m);vault=build_vault(collection,m);props=props_and_details(collection,m);lamps=lighting(collection,m)
    data=bpy.data.cameras.new('CORRIDOR physical shared-world camera');data.type='PERSP';data.sensor_width=36;data.clip_start=.02;data.clip_end=150
    camera=bpy.data.objects.new('CORRIDOR physical shared-world camera',data);collection.objects.link(camera);scene.camera=camera
    state={'scene':scene,'collection':collection,'camera':camera,'world_window':window,'world':dict(WORLD),'floor':floor,'shell':shell,'vault':vault,
           'props':props,'lights':lamps,'ray_to_plane':ray_to_plane,'window_point':window_point,'character_present':False}
    for frame in FRAMES:set_frame(state,frame,keyframe=True)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'
    scene.frame_set(8316)
    return state


def validate(state):
    images=[im.name for im in bpy.data.images if im.source in {'FILE','SEQUENCE','MOVIE'}]
    if images:raise RuntimeError('Image dependency in connected corridor')
    # Aperture rays can pass from the corridor to the real chamber back wall.
    # The glass is deliberately excluded from opaque shell coverage checks.
    scene=state['scene'];scene.frame_set(8316);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
    points=[]
    for u,v in ((.2,.2),(.5,.5),(.8,.8)):
        p=window_point(u,v);origin=p+Vector((.5,0,0));hits=[];opaque=None
        for _ in range(128):
            hit=scene.ray_cast(deps,origin,Vector((-1,0,0)),distance=5)
            if not hit[0]:break
            name=hit[4].name;hits.append({'name':name,'x':hit[1].x})
            wall_detail=name.startswith(('CORRIDOR chamber back seam','CORRIDOR chamber blue panel paint loss','CORRIDOR chamber tally'))
            cleaner_detail=name.startswith('Cleaner') or bool(hit[4].get('gravity_cleaner_owner'))
            if name==state['world_window']['glass'].name or 'observation diagonal reflection' in name or cleaner_detail or wall_detail:
                origin=hit[1]+Vector((-.0001,0,0));continue
            opaque=hits[-1];break
        if not opaque or 'chamber back panel wall' not in opaque['name']:raise RuntimeError('Observation aperture is blocked by disconnected opaque shell')
        points.append({'aperture_uv':[u,v],'ordered_geometry_hits':hits,'first_opaque_owner':opaque})
    # This checks that the saved Blender perspective construction implements
    # the already frozen fit. It is not a second fit or a source likeness pass.
    from bpy_extras.object_utils import world_to_camera_view
    projection_error=0.;projection_count=0;offscreen_error=0.;offscreen_count=0
    anchors=[window_point(u,v) for u,v in ((0,0),(0,1),(1,0),(1,1))]
    anchors += [Vector((x,WORLD['end_y'],z)) for x in (0,WORLD['width']) for z in (0,WORLD['ceiling'])]
    anchors += [Vector((0,WORLD['vault_y'],WORLD['vault_z']))]
    for frame in (8316,8341,8356,8371,8398,8416,8436):
        scene.frame_set(frame);bpy.context.view_layer.update();origin,right,up,forward=camera_basis(frame)
        focal=1920*camera_values(frame)['lens_mm']/36
        for point in anchors:
            offset=point-origin;depth=offset.dot(forward)
            if depth<=.02:continue
            designed=Vector((960+focal*offset.dot(right)/depth,540-focal*offset.dot(up)/depth))
            native=world_to_camera_view(scene,state['camera'],point);actual=Vector((native.x*1920,(1-native.y)*1080))
            error=(designed-actual).length
            # The far corridor is over 20,000 px outside the reverse view.
            # Float32 camera-matrix rounding grows there; preserve that raw
            # diagnostic, but enforce subpixel implementation equality only
            # within a generous one-frame overscan of the actual image.
            if -1920<=designed.x<=3840 and -1080<=designed.y<=2160:
                projection_error=max(projection_error,error);projection_count+=1
            else:
                offscreen_error=max(offscreen_error,error);offscreen_count+=1
    if projection_error>.03:raise RuntimeError('Native perspective camera differs from frozen physical fit')
    scene.frame_set(8316);bpy.context.view_layer.update()
    meshes=[o for o in scene.objects if o.type=='MESH']
    return {'mesh_objects':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),'polygons':sum(len(o.data.polygons) for o in meshes),
            'curves':sum(o.type=='CURVE' for o in scene.objects),'connected_world':WORLD,'aperture_geometry_probe':points,
            'primary_camera_fit_1080p':FIT['fit_summary'],'reverse_camera_fit_1080p':FIT['reverse_fit_summary'],
            'character_present':bool(state['character_present']),'source_images':images,'python_frame_handlers':len(bpy.app.handlers.frame_change_pre)+len(bpy.app.handlers.frame_change_post),
            'native_camera_implementation_probe_count':projection_count,'native_camera_implementation_maximum_error_px':projection_error,
            'far_offscreen_camera_probe_count':offscreen_count,'far_offscreen_camera_maximum_error_px':offscreen_error,
            'visual_pass':False,'geometry_probe_is_not_a_window_visibility_pass':True}
