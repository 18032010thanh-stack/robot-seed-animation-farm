import subprocess as sp,sys,json
from segments import is3
def get(cmd):
 return sp.check_output(cmd.split(),text=True)
def digests(f):
 return [s.split(',')[-1].strip() for s in get(f'ffmpeg -v error -i {f} -map 0:v:0 -c copy -bsf:v h264_mp4toannexb,filter_units=pass_types=1-5 -f framehash -hash sha256 -').splitlines() if not s.startswith('#')]
f=sys.argv[1]
q=json.loads(get(f"ffprobe -v error -show_streams -show_chapters -of json {f}"))
v=q["streams"][0]
assert (int(v['nb_frames']),v['width'],v['height'],float(v['duration']),len(q['chapters']))==(7800,1920,1080,312,24)
a,b=map(digests,('old.mp4',f))
assert len(a)==len(b)==7800
from timing import schedule
same=0
for i,n,keep,x,y,u,w in schedule():
 if keep:
  assert a[x:y]==b[u:w],(n,x,y,u,w)
  same+=w-u
print('3D frames preserved',same)
assert same==2625
assert [round(float(ch["start_time"])*25) for ch in q["chapters"]]==[u for i,n,k,x,y,u,w in schedule() if x%325==0]
def sound(file):
 return get(f"ffmpeg -v error -i {file} -map 0:a:0 -c copy -f hash -hash sha256 -")
assert sound(f)==sound('old.mp4')
print('Audio identical',sound(f))
