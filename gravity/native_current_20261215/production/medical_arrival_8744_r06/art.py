"""Medical arrival F8744..9008, seven cuts and one reusable cast/room group."""
import bpy
from common import E,P,V,FIRST,LAST,ROOT,module,group,pose,show,design_bounds
HERE=ROOT/'medical_arrival_8744_r06'
R=module('medical_arrival8744_environment',HERE/'environment.py')
A=module('medical_arrival8744_actors',HERE/'actors.py')

SHOTS=[(8744,8773,'medical_room_establish'),(8774,8809,'bob_woman_reaction'),
       (8810,8870,'frontal_guard_escort'),(8871,8939,'oblique_guard_escort'),
       (8940,8965,'bare_feet_land_and_tile_cracks'),(8966,8978,'upper_arm_support_insert'),
       (8979,9008,'child_worry_settles_to_fatigue')]
LAYOUT_KEYS=[8759,8795,8850,8910,8954,8971,8998]

def build():
    wide,wide_objects=R.room('wide',[(8744,8773)])
    pose(wide,[(8744,480,270,1),(8773,477,270,1.015)])
    R.door_leaves('wide',[(8744,8773)])
    front,front_objects=R.room('front',[(8810,8870)])
    pose(front,[(8810,480,270,1),(8870,477,268,1.045)])
    R.door_leaves('front',[(8810,8870)])
    oblique,oblique_objects=R.room('oblique',[(8871,8939),(8966,9008)])
    pose(oblique,[(8871,480,270,1),(8939,478,269,1.03),
                  (8966,466,375,1.65),(8978,466,388,1.71),
                  (8979,466,420,1.87),(9008,463,430,1.93)],cut_after=[8939,8978])
    R.door_leaves('oblique',[(8871,8939)])
    # Close woman's background reuses the same cabinet primitive/materials,
    # framed independently at the actual editorial cut.
    before=set(bpy.data.objects)
    d=E.Draw('MEDICAL_WOMAN_CLOSE_CABINETS')
    d.poly([(-200,-200),(1200,-200),(1200,800),(-200,800)],'#354e6a',-150)
    R.cabinets(d,[(-80,-60),(1060,-66),(1060,356),(-80,347)],-145)
    R.tiles(d,[(-80,347),(1060,356),(1060,700),(-80,700)],25,7,-144)
    for i in range(3):
        x=630+i*92
        R.panel(d,[(x,373),(x+85,369),(x+84,431),(x,437)],'#77748e',-140,1.6)
        R.panel(d,[(x+29,389),(x+57,388),(x+57,400),(x+29,401)],'#23273d',-139.9,.8)
    d.stroke([(581,442),(971,415)],'#667990',4,-139.8);d.flush()
    show(set(bpy.data.objects)-before,[(8774,8809)])
    woman=A.woman();doctor=A.clinicians()
    escort,escort_objects=A.escort()
    feet=A.feet_contact()
    # Shared V1 vignette remains native material geometry, no raster plate.
    vignette=E.Draw('MEDICAL_NATIVE_VIGNETTE')
    vignette.poly([(0,0),(960,0),(960,540),(0,540)],'#11182d',300)
    vignette.flush()
    P.soft_alpha(vignette.objects[0],'#11182d',.26,.28,.76,invert=True)
    scene=bpy.context.scene
    scene.frame_set(FIRST);bpy.context.view_layer.update()
    scene['native_build_count']=1
    scene['native_geometry_rebuilt_per_frame']=False
    scene['source_pixels_loaded']=False
    scene['shared_medical_room_views']=3
    scene['linked_child_guard_contact_pairs']=4
    scene['guard_identity_source']='guard_pair_7692_r02 and guard_window_4307_r01'
    scene['child_master_source']='chamber_training_3719_r01 palette, disk lighting and stencil'
    scene['woman_master_source']='chamber_tv_4886_r01 bob portrait'
    scene['clinician_master_source']='lab_whitecoat_7523_r01 actors'
    return {'objects':len(scene.objects),
            'mesh_vertices':sum(len(o.data.vertices) for o in scene.objects if o.type=='MESH'),
            'roots':{'wide':wide.name,'front':front.name,'oblique':oblique.name,
                     'escort':escort.name,'woman':woman.name,'doctor':doctor.name,'feet':feet.name},
            'shared_contact_pairs':4,'room_views':3,'shots':len(SHOTS)}

def projection_gate():
    """Check evaluated native hierarchy and framing before spending render time.

    These broad authored bounds catch the actual R01 detached-import and
    wrong-insert failures. They do not assert visual likeness or motion quality.
    """
    scene=bpy.context.scene
    rows=[]
    def bounds(prefix):
        return design_bounds([o for o in scene.objects if o.name.startswith(prefix) and not o.hide_render])
    def center(b):return ((b[0]+b[2])/2,(b[1]+b[3])/2)
    for frame in [8759,8795]:
        scene.frame_set(frame)
        b=bounds('bob_face');x,y=center(b)
        passed=(760<x<880 and 180<y<320) if frame==8759 else (340<x<620 and 80<y<370)
        rows.append({'frame':frame,'check':'imported bob face remains attached and in its intended view',
                     'bounds':b,'pass':passed})
    for frame in [8850,8910,8971]:
        scene.frame_set(frame)
        label=bounds('MEDICAL_CHILD_100G');body=bounds('MEDICAL_CHILD_SHARED_BODY')
        x,y=center(label)
        rows.append({'frame':frame,'check':'imported 100G marking lies inside the connected shirt',
                     'label_bounds':label,'body_bounds':body,
                     'pass':body[0]<=x<=body[2] and body[1]<=y<=body[3]})
    for frame in [8850,8910,8971,8998]:
        scene.frame_set(frame)
        b=bounds('MEDICAL_CHILD_HEAD_MASTER');x,y=center(b)
        if frame in [8850,8910]:
            feet=bounds(('MEDICAL_CHILD_BARE_FOOT_','MEDICAL_WALK_CHILD_FOOT_'))
            passed=430<x<570 and 100<y<290 and feet[3]<540
        elif frame==8971:
            passed=b[1]<0 and 480<x<670 and -30<y<125
        else:
            passed=b[2]-b[0]>350 and 420<x<590 and 200<y<380
        rows.append({'frame':frame,'check':'shot-level child framing',
                     'head_bounds':b,'pass':passed})
    scene.frame_set(FIRST);bpy.context.view_layer.update()
    return {'schema':'gravity-medical-r02-evaluated-projection-gate/1',
            'status':'PASS_STRUCTURAL_ONLY' if all(r['pass'] for r in rows) else 'FAIL_STRUCTURAL',
            'rows':rows,'visual_quality_pass':False,'motion_quality_pass':False}
