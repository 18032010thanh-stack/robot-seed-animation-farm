import bpy, cv2, imageio_ffmpeg, numpy as np
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=1
s.render.resolution_x,s.render.resolution_y=270,480
s.render.resolution_percentage=100
s.render.fps=24
s.frame_start=1
s.frame_end=599
s.camera.data.sensor_fit='HORIZONTAL'
s.camera.data.lens=32
s.render.filepath='/tmp/calibration.png'
bpy.ops.render.render(write_still=True)
im=cv2.imread(s.render.filepath)
assert im.shape[:2]==(480,270) and im.std()>5
print(bpy.app.version, imageio_ffmpeg.get_ffmpeg_version(), im.std())
assert s.render.fps==24 and s.frame_end==599
