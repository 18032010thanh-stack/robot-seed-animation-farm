import sys,os,subprocess,importlib,math
from pathlib import Path
import kit as k
from kit import r
C=r.C
take=Path('take').read_text().strip()
episode=importlib.import_module('ep'+take[0])
N=episode.duration*60
def frame(n):
 t=n/60
 s=C.ImageSurface(C.FORMAT_RGB24,540,960);ctx=C.Context(s)
 with k.shot(ctx,t,(270,0,1),False,False):
  episode.draw(t)
  for y in [0,960]:
   g=C.LinearGradient(0,y,0,y+(168 if y==0 else -165))
   g.add_color_stop_rgba(0,.001,.006,.024,.82);g.add_color_stop_rgba(1,.001,.004,.011,0)
   r.rect(0,0,540,960,g)
  r.txt('WILLFORGE',270,845,.52,11,3.4,False)
  r.rect(0,0,540,960,0x040710,r.sm(t,episode.duration-.38,episode.duration))
 s.flush();return s
if __name__=='__main__':
 if sys.argv[1]=='poses':
  Path('poses').mkdir(exist_ok=True)
  for i,t in enumerate(episode.samples):frame(int(t*60)).write_to_png('poses/%02d.png'%i)
 else:
  h=int(sys.argv[1]);Path('frames').write_text(str(N))
  p=subprocess.Popen(('ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt bgr0 -s 540x960 -framerate 60 -i - -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 2 -c:v libx264 -preset veryfast -crf 15 -g 60 -an p%d.mp4'%h).split(),stdin=subprocess.PIPE)
  for n in range(h*N//2,(h+1)*N//2):p.stdin.write(frame(n).get_data())
  p.stdin.close();assert p.wait()==0
