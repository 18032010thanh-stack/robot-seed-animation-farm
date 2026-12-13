"""One shared V1 RISE head phase candidate; pure Python, no Blender imports.

Only the early head/neck trajectory changes. Parameters were fitted to
source-outline displacement8064/8066;8058/8074 and all other controls remain
with their caller. This is an isolated candidate requiring actual GitHub QA.
"""
import math

VERSION = 'gravity_v1_r10d_shared_early_head_phase_candidate_1'
FIRST_FRAME, LAST_FRAME = 8058.0, 8074.0
PULSE_CENTER_FRAME = 8066.0
START_XY, END_XY = (526.5, 181.5), (534.75, 198.0)
AMPLITUDE_PHASE = 0.2449490514616827
SIGMA_FRAMES = 1.887255423338787


def early_head_phase(frame):
    """Monotone endpoint ease plus a bounded, endpoint-smooth phase pulse."""
    f=float(frame)
    if f<=FIRST_FRAME:return 0.0
    if f>=LAST_FRAME:return 1.0
    u=(f-FIRST_FRAME)/(LAST_FRAME-FIRST_FRAME)
    baseline=u*u*(3.0-2.0*u)
    pulse=math.sin(math.pi*u)**2*math.exp(-0.5*((f-PULSE_CENTER_FRAME)/SIGMA_FRAMES)**2)
    return baseline+AMPLITUDE_PHASE*pulse


def source_head_xy(frame, baseline_xy):
    """Return shared source-space XY; preserve exact boundary/later values."""
    if not FIRST_FRAME<float(frame)<LAST_FRAME:
        return baseline_xy
    q=early_head_phase(frame)
    return tuple(a+(b-a)*q for a,b in zip(START_XY,END_XY))
