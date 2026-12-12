import json,sys
from pathlib import Path
from kokoro_onnx import Kokoro
import soundfile as sf
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
p=Path(sys.argv[1]);p.mkdir(exist_ok=True,parents=True)
cfg=json.load(open(sys.argv[2]))
assert len(cfg['lines'])<=18
for i,(a,b,line) in enumerate(cfg['lines']):
 assert len(line)<160
 y,sr=k.create(line,voice=cfg['voice'],speed=cfg['speed'],lang='en-us')
 sf.write(p/('%02d.wav'%i),y,sr)
