"""Turn a motion clip (GLB or FBX with a UE-style skeleton, for example from Mesh2Motion, CC0) into a small JSON file the kit can play.
  blender --background --python clip2json.py -- CLIP.glb OUT.json
The clip is turned to face +x, moved so the hips start above (0, 0) and scaled to the fighter's leg length."""
import bpy, sys, json, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
(bpy.ops.import_scene.fbx if src.lower().endswith('.fbx') else bpy.ops.import_scene.gltf)(filepath=src)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); act = arm.animation_data.action if arm.animation_data else bpy.data.actions[0]
S = bpy.context.scene; f0, f1 = (int(round(x)) for x in act.frame_range)
NEED = ['pelvis', 'spine_03', 'neck_01', 'head', 'head_leaf', 'upperarm_l', 'lowerarm_l', 'hand_l', 'index_01_l', 'pinky_01_l', 'middle_01_l', 'upperarm_r', 'lowerarm_r', 'hand_r', 'index_01_r', 'pinky_01_r', 'middle_01_r',
        'thigh_l', 'calf_l', 'foot_l', 'ball_l', 'thigh_r', 'calf_r', 'foot_r', 'ball_r']
raw = []
for f in range(f0, f1 + 1):
    S.frame_set(f); raw.append({b: arm.matrix_world @ arm.pose.bones[b].head for b in NEED if b in arm.pose.bones})
r0 = raw[0]; side = r0['upperarm_l'] - r0['upperarm_r']; side.z = 0; side.normalize(); fwd = side.cross(Vector((0, 0, 1)))
rot = Matrix.Rotation(-math.atan2(fwd.y, fwd.x), 3, 'Z')                     # face +x, left is +y
leg = (r0['thigh_l'] - r0['calf_l']).length + (r0['calf_l'] - r0['foot_l']).length; k = .92 / leg; p0 = r0['pelvis'].copy(); p0.z = 0
low = min(min(r["foot_l"].z, r["foot_r"].z) for r in raw); p0.z = low - .07 / k                    # ankles touch the floor 7 cm up, like the fighter
fr = [{b: [round(c, 4) for c in (rot @ ((v - p0) * k))] for b, v in r.items()} for r in raw]
json.dump(dict(fps=S.render.fps / S.render.fps_base, frames=fr, source=src.split('/')[-1]), open(out, 'w'))
print('clip', out, len(fr), 'frames')
