"""Read-only saved R15 candidate checks for effects and surface event state."""
import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
W=Path('/workspace/scratch/0caf86e1af75');R=W/'gravity_repo/gravity'
P=W/'office_research/office_r15_environment_with_r14_actor.blend'
before=hashlib.sha256(P.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False)
scene=bpy.context.scene;scene.frame_set(309);cam=scene.camera;o=cam.matrix_world.translation;q=cam.matrix_world.to_quaternion();fp=1920*cam.data.lens/36
deps=bpy.context.evaluated_depsgraph_get();rays=[]
for which,control in enumerate([((-80,123),(58,96),(174,126),(273,179)),((-80,242),(58,260),(185,221),(272,187))]):
    a,c,d,e=map(Vector,control)
    for t in (.3,.5,.7,.9):
        pixel=(1-t)**3*a+3*(1-t)**2*t*c+3*(1-t)*t*t*d+t**3*e
        target=o+q@Vector(((pixel.x-960)/fp*3.2,(540-pixel.y)/fp*3.2,-3.2));ray=target-o;length=ray.length;direction=ray.normalized();offset=0.;first=None
        for _ in range(40):
            hit,loc,n,idx,obj,m=scene.ray_cast(deps,o+direction*offset,direction,distance=length-offset+.001)
            if not hit:break
            depth=(loc-o).length
            if obj.hide_render or not obj.visible_camera:offset=depth+.0001;continue
            first={'object':obj.name,'depth':depth,'before_target_m':length-depth};break
        rays.append({'trail':which,'t':t,'source_pixel':list(pixel),'first_hit':first,'unintended_structural_blocker':bool(first and ('architecture' in first['object'] or 'window assembly' in first['object']))})
events=[]
for frame in [317,318,321,330,332,335,350,354]:
    scene.frame_set(frame)
    mats={n:bpy.data.materials['OFFICE '+n] for n in ['column observed front','floor40 return wall','floor40 sign front']}
    colors={n:list(m.node_tree.nodes['sRGB palette converted once'].outputs[0].default_value) for n,m in mats.items()}
    fx=[]
    for level in range(3):
        o=bpy.data.objects[f'OFFICE floor{level} source ceiling light penumbra'];fx.append({'level':level,'hidden':o.hide_render,'opacity':o.data.materials[0].node_tree.nodes['Native pigment opacity'].outputs[0].default_value})
    fixture=next(m for m in bpy.data.materials if m.get('gravity_fixture_pigment_track')=='floor0_near')
    events.append({'frame':frame,'receiver_linear_rgba':colors,'ceiling_fields':fx,'near_fixture_linear_rgba':list(fixture.node_tree.nodes['sRGB palette converted once'].outputs[0].default_value),'floor_spill':bpy.data.materials['OFFICE carpet'].node_tree.nodes['Lower event floor spill amount'].outputs[0].default_value})
scene.frame_set(321);config=json.loads((R/'research/office_r15/runtime_candidate/office_contract.json').read_text());L=config['r14_layout']['floor0'];prev=config['r15_geometry']['previous_floor0_bank_end'];obj=bpy.data.objects['OFFICE Floor0 architecture and desks'];points=[]
for yy in [prev['end_y']-prev['thickness']/2,prev['end_y']+prev['thickness']/2]:
    goal=Vector((L['table_x']+L['table_width']/2,yy,prev['back_top']))
    actual=min((obj.matrix_world@v.co for v in obj.data.vertices),key=lambda p:(p-goal).length)
    p=world_to_camera_view(scene,scene.camera,actual);points.append({'world_vertex':list(actual),'target_world_error_m':(actual-goal).length,'pixel':[p.x*1920,(1-p.y)*1080]})
result={'schema':'gravity.office-r15-saved-effect-check.v1','render_calls':0,'runtime_setters':False,'scene_sha256_before':before,'scene_sha256_after':hashlib.sha256(P.read_bytes()).hexdigest(),'incoming_trail_rays':rays,'unexpected_trail_structural_blockers':sum(r['unintended_structural_blocker'] for r in rays),'event_key_evidence':events,'previous_bank_source321_corner_evidence':points,'visual_pass':False}
(R/'research/office_r15/saved_effect_native_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'saved_unchanged':result['scene_sha256_before']==result['scene_sha256_after'],'trail_blockers':result['unexpected_trail_structural_blockers'],'previous_bank':points,'events':events},indent=2))
