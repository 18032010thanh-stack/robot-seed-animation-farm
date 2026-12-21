import math
from scene import *
assert hoist(2)<65 and hoist(2.65)==0 and hoist(8.45)==0
assert hoist(23.77)==hoist(PIN)==hoist(27.33)==hoist(38)==148
assert draw_end(27.33).imag>draw_end(PIN).imag
assert list(SAMPLES)==sorted(SAMPLES) and SAMPLES[-1]<DURATION
previous=None
max_step=0
for n in range(FRAMES):
 t=n/FPS
 poses=[*workers(t),flyer(t)[0]]
 for i,pose in enumerate(poses):
  assert len(pose)==13 and all(math.isfinite(abs(v)) for v in pose.values())
  if previous is not None:
   max_step=max(max_step,abs(pose['head']-previous[i]['head']))
  if i<3:
   assert max(pose[j].imag for j in ('front_toe','back_toe'))<=4
  if i==3 and t>17:
   assert pose['front_ankle'].imag<=.01
 previous=poses
assert max_step<7
print(f'{FRAMES} frames, four pose sequences. Largest head move {max_step:.2f} units per frame. Lock holds after release.')
