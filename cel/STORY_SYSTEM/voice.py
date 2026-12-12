import json,sys
from pathlib import Path
from kokoro_onnx import Kokoro
import soundfile as sf
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
# Match the graph's declared types, including exported float speed tensors.
import numpy as np
session=k.sess
class TypedInputs:
 def __getattr__(self,key):return getattr(session,key)
 def run(self,names,inputs,*args,**kwargs):
  types={'tensor(int64)':np.int64,'tensor(int32)':np.int32,'tensor(float)':np.float32,'tensor(double)':np.float64}
  vals={v.name:np.asarray(inputs[v.name],dtype=types[v.type]) for v in session.get_inputs()}
  return session.run(names,vals,*args,**kwargs)
k.sess=TypedInputs()
p=Path(sys.argv[1]);p.mkdir(exist_ok=True,parents=True)
cfg=json.load(open(sys.argv[2]))
assert len(cfg['lines'])<=18
for i,(a,b,line) in enumerate(cfg['lines']):
 assert len(line)<160
 y,sr=k.create(line,voice=cfg['voice'],speed=cfg['speed'],lang='en-us')
 sf.write(p/('%02d.wav'%i),y,sr)
