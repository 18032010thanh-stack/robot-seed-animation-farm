"""I3 repairs the actual I2 late hem-ink occlusion; no glint overlay."""
from pathlib import Path
import ast,hashlib
H=Path(__file__).resolve().parent
src=H/'character_r11_trouser_i2.py';dst=H/'character_r11_trouser_i3.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='bf77221199199593343e4198cea459673e6289600d71291fb7df9cab8e455664'
s=src.read_text()
old="    line([*near_leg[:2],near_leg[2],near_leg[3],near_leg[4]],INK,4.0)"
new="""    # I3: the thicker shaft ink must end before the final hem return.
    # Continuing width4 to (416,347) obscured the loaded8117 F ankle glint.
    # The shared corner and curve remain real; two opaque ink segments
    # make a short round width transition without repainting the ankle.
    line([*near_leg[:2],near_leg[2],near_leg[3]],INK,4.0)
    line([*near_leg[3][-2:],near_leg[4]],INK,2.8)"""
assert s.count(old)==1;s=s.replace(old,new);ast.parse(s)
if dst.exists():assert dst.read_text()==s,'Frozen I3 differs; use a new revision.'
else:dst.write_text(s)
print(hashlib.sha256(dst.read_bytes()).hexdigest())
