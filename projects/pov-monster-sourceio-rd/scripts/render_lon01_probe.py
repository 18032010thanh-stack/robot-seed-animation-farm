"""Diagnostic stills and 2-second face animation; visual review required."""
import argparse,json,sys,time
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
out=a.out.resolve();(out/"stills").mkdir(parents=True,exist_ok=True);(out/"frames").mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;cam=scene.camera
assert bpy.data.objects.get("LON-01_ROOT") and cam and scene.frame_end==48 and scene.render.fps==24
face=bpy.data.objects["Skin"];assert {"Basis","Fear","Grin","Threat"}<=set(face.data.shape_keys.key_blocks.keys())
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=8;scene.cycles.use_denoising=True
scene.render.threads_mode="FIXED";scene.render.threads=2;scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB"
scene.render.resolution_percentage=100;scene.render.resolution_x=640;scene.render.resolution_y=360
original=(cam.location.copy(),cam.rotation_euler.copy(),cam.data.lens)
start=time.monotonic()
for view in ("threequarter","front"):
    if view=="front":
        cam.location=(0,-3,.64);cam.rotation_euler=(Vector((0,0,.64))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=60
    for name,frame in [("neutral",1),("fear",10),("grin",22),("threat",36)]:
        scene.frame_set(frame);scene.render.filepath=str(out/"stills"/(name+"_"+view+".png"));bpy.ops.render.render(write_still=True);assert Path(scene.render.filepath).is_file()
cam.location,cam.rotation_euler,cam.data.lens=original
still_elapsed=time.monotonic()-start
scene.render.resolution_x=320;scene.render.resolution_y=180;scene.cycles.samples=3;scene.render.filepath=str(out/"frames"/"frame-")
start=time.monotonic();bpy.ops.render.render(animation=True);elapsed=time.monotonic()-start
frames=sorted((out/"frames").glob("frame-*.png"));assert [f.name for f in frames]==[f"frame-{n:04d}.png" for n in range(1,49)]
report={"status":"rendered_pending_visual_review","blender":bpy.app.version_string,"still_count":8,"frame_count":len(frames),"fps":24,"clip_resolution":[320,180],"clip_duration_seconds":2,"still_render_seconds":still_elapsed,"clip_render_seconds":elapsed,"mean_seconds_per_clip_frame":elapsed/48,"eye_teeth_lip_shell_collision":"NOT_TESTED","visual_reference_match":"NOT_TESTED","walking_rig":"NOT_IMPLEMENTED"}
(out/"render_metrics.json").write_text(json.dumps(report,indent=2)+"\n")
