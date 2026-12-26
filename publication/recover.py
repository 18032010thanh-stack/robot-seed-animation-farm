from pathlib import Path
from hashlib import sha256
import json,sys
name='DEMO_24_DONG_TAC_R07_05m12.mp4'
expected='846fe5cffa705de36d01c4db4c5bf7b2adaf68c2ae76377f49e959f85d9d4c95'
video=[Path(n+'.mp4').read_bytes() for n in 'ABCDEF']
aux=Path('media.bin').read_bytes()
pos=0
plan=json.loads(Path('timing.json').read_text())
assert len(plan)==7800
with open(name,'wb') as out:
 for end,source,start,size in plan:
  out.write(aux[pos:end])
  out.write(video[source][start:start+size])
  pos=end
 out.write(aux[pos:])
assert sha256(Path(name).read_bytes()).hexdigest()==expected
print(name,Path(name).stat().st_size,expected)
