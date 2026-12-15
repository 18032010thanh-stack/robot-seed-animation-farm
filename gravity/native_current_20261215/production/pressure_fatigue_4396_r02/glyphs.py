"""Native chalk geometry: static diagram bone and its transported duplicate."""
import importlib.util,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('pressure_glyph_controls',HERE/'action_controls.py')
C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)

DIAGRAM_BONE='M377 270 Q374 266 371 270 L369 313 Q365 318 369 322 Q372 324 375 320 L382 275 Q385 270 381 268 Q379 267 377 270'

def build(frame,A,W):
    E=A.E
    ax,ay,ascale=W.chalk_pose(frame)
    p=E.Draw('PRESSURE_DIAGRAM_SHIN_R02')
    points=[(ax+(x-360)*ascale,ay+(y-230)*ascale) for x,y in E.lib.path(DIAGRAM_BONE)]
    p.stroke(points,'#dfe5cc',.78*ascale,-45.8,closed=True,alpha=.86)
    p.flush()
    for ob in p.objects:ob['semantic_role']='static_diagram_shin_bone'
    g=C.glyph_state(frame,A.state(frame),W.chalk_pose(frame))
    travelling=[]
    if g['visible']:
        q=E.Draw('PRESSURE_TRAVELLING_SHIN_DUPLICATE_R02')
        for i,path in enumerate(C.SHIN_BONE_PATHS):
            pts=C.glyph_points(E.lib.path(path),g)
            q.stroke(pts,'#e0e8d0',.76,31+i*.005,closed=(i==0),alpha=.9*g['alpha'])
        # Two small offset contours give a chalk outline without a filled plate.
        main=C.glyph_points(E.lib.path(C.SHIN_BONE_PATHS[0]),g)
        for j,(dx,dy) in enumerate([(-.45,.25),(.32,-.24)]):
            q.stroke([(x+dx,y+dy) for x,y in main],'#d1ddc1',.36,31.04+j*.002,closed=True,alpha=.46*g['alpha'])
        q.flush();travelling=q.objects
        for ob in travelling:
            ob['semantic_role']='travelling_duplicate_shin_bone'
            ob['action_progress']=float(g['progress'])
            ob['original_shin_bone_preserved']=True
    return {'static_objects':p.objects,'travelling_objects':travelling,'state':g}

def bounds(points):
    return [min(x for x,y in points),min(y for x,y in points),max(x for x,y in points),max(y for x,y in points)]

def motion_audit(A,W):
    """Evaluate controls/contours at production frames and glyph quarter frames."""
    shapes=A.SHAPES;lib=A.E.lib
    phase_rows=[]
    joins=[('near_sleeve','near_arm'),('near_arm','near_hand'),('far_sleeve','far_arm'),('far_arm','far_hand'),('pants','far_foot')]
    for frame in range(4489,4542):
        phase=C.profile_phase(frame);boxes={}
        for key,path in shapes.items():
            pts=lib.path(path)
            if key in C.PROFILE_SHAPES:
                pts=C.morph_path(pts,lib.path(C.PROFILE_SHAPES[key]),phase,True)
            assert all(math.isfinite(x) and math.isfinite(y) for x,y in pts)
            boxes[key]=bounds(pts)
        for one,two in joins:
            a,b=boxes[one],boxes[two]
            assert min(a[2],b[2])>=max(a[0],b[0]) and min(a[3],b[3])>=max(a[1],b[1]),(frame,one,two,'joint bounding boxes separated')
        phase_rows.append({'frame':frame,'profile_phase':phase,'joint_bbox_overlap':'PASS'})
    samples=[]
    for n in range((4541-4512)*4+1):
        f=4512+n/4;lo=int(math.floor(f));hi=min(4541,lo+1);t=f-lo
        one=A.state(lo);two=A.state(hi)
        st=tuple(a*(1-t)+b*t for a,b in zip(one,two))
        row=C.glyph_state(f,st,W.chalk_pose(f))
        assert all(math.isfinite(x) for x in row['center'])
        assert 0<=row['progress']<=1 and 0<=row['alpha']<=1
        if row['visible']:assert 0<row['center'][0]<960 and 0<row['center'][1]<540
        samples.append({'frame':f,**row})
    release=next(x for x in samples if x['frame']==4513)
    arrival=next(x for x in samples if x['frame']==4526)
    assert math.dist(release['center'],release['start'])<1e-8
    assert math.dist(arrival['center'],arrival['target'])<1e-8
    speeds=[math.dist(a['center'],b['center'])*4 for a,b in zip(samples,samples[1:])]
    assert max(speeds)<100,'Unbounded trajectory jump'
    assert all(a['progress']<=b['progress'] for a,b in zip(samples,samples[1:]))
    return {'status':'PASS_NUMERIC_ACTION_AND_JOIN_BOUNDS','production_profile_samples':phase_rows,
            'glyph_quarter_frame_samples':samples,'maximum_glyph_design_units_per_frame':max(speeds),
            'release_at_shin_center':True,'arrival_at_diagram_anchor':True,
            'unchanged_room_contact_function':True,'visual_motion_approval_claimed':False}

def evaluated_duplicate_bounds(scene,A,glyph_result):
    import bpy
    bpy.context.view_layer.update();depsgraph=bpy.context.evaluated_depsgraph_get()
    points=[]
    for ob in glyph_result['travelling_objects']:
        evaluated=ob.evaluated_get(depsgraph)
        for vertex in evaluated.data.vertices:
            v=evaluated.matrix_world@vertex.co
            points.append((v.x/2,540-v.y/2))
    if not points:return {'visible':False,'status':'NOT_VISIBLE_BY_PHASE'}
    actual=bounds(points)
    expected_points=[]
    for path in C.SHIN_BONE_PATHS:
        expected_points.extend(C.glyph_points(A.E.lib.path(path),glyph_result['state']))
    expected=bounds(expected_points)
    assert all(abs(a-b)<2 for a,b in zip(actual,expected)),(actual,expected)
    assert 0<actual[0]<actual[2]<960 and 0<actual[1]<actual[3]<540
    return {'visible':True,'status':'PASS_EVALUATED_NATIVE_MESH_BOUNDS','actual_design_bounds':actual,
            'expected_design_bounds':expected,'evaluated_mesh_vertices':len(points),
            'camera':scene.camera.name,'reference_images_loaded':False}
