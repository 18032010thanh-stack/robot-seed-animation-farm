"""Native source-geometry evaluation only; no image render calls."""
import json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;GRAVITY=HERE.parents[1]
sys.path[:0]=[str(GRAVITY),str(GRAVITY/'legacy_contours')]
import bpy
import native_canvas
sys.modules['ink']=native_canvas
import character_native as art
from volumetric.character import _rise_targets,_skeleton
from volumetric.illustration import _design_camera,_project
class Captured(Exception):pass
original=art._connected_neck_bridge
rows=[]
def capture(shoulder,head):
    bridge=original(shoulder,head)
    start=bridge[:2];end=bridge[2][-2:]
    assert math.dist(start,shoulder)<1.e-9
    distance=math.dist(end,head[:2]);margin=head[2]-distance
    assert margin>0 and math.isfinite(margin)
    rows.append({'frame':frame,'sleeve_join':list(shoulder),'head':list(head),
                 'bridge':bridge,'head_overlap_design_pixels':margin})
    raise Captured()
art._connected_neck_bridge=capture
for frame in range(8058,8118):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.frame_set(frame)
    camera=_design_camera(scene)
    _,markers,_=_skeleton(_rise_targets(frame))
    head_xy,_=_project(camera,markers['head'])
    _,controls=art.wide_layout(frame)
    controls['Skull']=(head_xy.x,head_xy.y,controls['Skull'][2])
    canvas=native_canvas.Canvas((0,0,960,540),2,name='NeckSupportCheck',scene=scene)
    try:art.draw_character(canvas,frame,controls)
    except Captured:pass
    else:raise RuntimeError('Shared neck construction was not evaluated')
assert len(rows)==60
result={'status':'NATIVE_CONTOUR_SUPPORT_ONLY_NOT_VISUAL_OR_MOTION_PASS',
        'render_calls':0,'frame_count':60,'frames':[8058,8117],
        'minimum_head_overlap_design_pixels':min(r['head_overlap_design_pixels'] for r in rows),
        'maximum_head_overlap_design_pixels':max(r['head_overlap_design_pixels'] for r in rows),
        'all_sleeve_starts_identical_to_posed_boundary':True,'rows':rows}
(HERE/'neck_support_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
