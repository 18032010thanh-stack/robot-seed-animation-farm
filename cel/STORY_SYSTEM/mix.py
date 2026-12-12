"""Original score, foley and ambience. Stems from typed lines or 24k/48k mono WAV."""
import math,sys,json,subprocess,os
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
C=Path(__file__).resolve().parent
story=json.load(open(sys.argv[2] if len(sys.argv)>2 else C/'story.json'))
S=48000;duration=sum(n for _,n in story['cut'])/story['fps'];N=round(S*duration);rng=np.random.default_rng(3024)
music,fx,vox=[np.zeros((N,2)) for _ in range(3)]
def time(d):return np.arange(int(d*S))/S
def noise(t,hz,mode='low'):
 return signal.sosfilt(signal.butter(2,hz,btype=mode,fs=S,output='sos'),rng.standard_normal(len(t)))
def put(track,a,x,gain=1,pan=0):
 i=round(S*a)
 if i>=N:return
 n=min(len(x),N-i);track[i:i+n]+=np.array([1-pan,1+pan])*np.asarray(x)[:n,None]*gain
def note(a,n,d,g=.022,pan=0,attack=.012,bell=False,bright=.3):
 t=time(d);f=440*2**((n-69)/12);b=np.pi*2*t*f
 x=np.sin(b)+.23*np.sin(b*1.0022)+bright*np.sin(b*(2.01 if bell else 2.0004))*np.exp(-t*1.4)+.12*np.sin(b*(4.18 if bell else 3.001))*np.exp(-t*2)
 x*=np.exp(-t*3.8/d)*(1-np.exp(-t/attack))*np.minimum(1,(d-t)*12)
 put(music,a,x,g,pan)
def swish(at,d,vol,hi=1900):
 t=time(d);x=noise(t,hi)-noise(t,290)
 x*=np.sin(np.pi*t/d)**2.8
 put(fx,at,x,vol,.26);put(fx,at+.024,x,vol*.7,-.26)
def water(a,f=580,g=.17,pan=0):
 t=time(.49);x=np.sin(2*np.pi*(f*t+f*1.6*t*t))*np.exp(-t*18)*(1-np.exp(-t*380))
 put(fx,a,x+noise(t,3500)*np.exp(-t*74)*.74,g,pan)
def thump(a,g):
 t=time(.66);put(fx,a,(np.sin(2*np.pi*(51*t+2.6*(1-np.exp(-t*34))))+.44*noise(t,2100)*np.exp(-t*66))*np.exp(-t*9),g)
for i,(a,b,line) in enumerate(story['lines']):
 path=Path(sys.argv[3] if len(sys.argv)>3 else C/'voice')/('%02d.wav'%i)
 sr,y=wavfile.read(path);assert y.ndim==1 and y.dtype==np.int16
 y=y.astype(float)/32768;idx=np.flatnonzero(abs(y)>.003);y=y[max(0,idx[0]-1200):min(len(y),idx[-1]+2500)]
 y=signal.resample_poly(y,S,sr);y=signal.sosfilt(signal.butter(2,78,btype='high',fs=S,output='sos'),y)
 if len(y)>S*(b-a):
  assert len(y)/S/(b-a)<1.18,'Narration exceeds beat, revise text'
  y=signal.resample(y,int(S*(b-a)))
 y=np.tanh(y*.156/np.sqrt(np.mean(y*y)));put(vox,a,y,.89)
# F minor to a bright relative-major resolution.
for j,ch in enumerate([[41,48,56,60,67],[37,44,53,60,63],[44,51,60,63,70],[39,46,55,58,65],[37,44,53,56,63],[44,51,60,63,70]]):
 for i,n in enumerate(ch):note(j*3+i*.018,n,5,.048 if i<2 else .027,(i-2)*.24,.36,bright=.12)
 for i in range(6):
  if j==4 and i>=2:break
  note(j*3+i*.5,ch[[2,4,3,1,3,4][i]]+12,2.7,.022 if i%3 else .041,math.sin(i*4)*.6,.005,True,.32)
for a,n in [(1.02,80),(4.47,87),(4.69,92),(6.1,75),(7.08,79),(8.06,82),(12.18,77),(15.27,75),(15.49,80),(15.72,84),(16.03,87),(16.51,92)]:
 note(a,n,2.3,.048,.19,.007,True)
t=time(duration)
for side in [-.8,.8]:
 rain=noise(t,4500)-noise(t,2200)
 put(fx,0,rain*(.005+.048*(1-np.clip((t-.87)/.13,0,1))),1,side)
for j in range(21):water(rng.uniform(.02,.86),rng.uniform(710,2400),rng.uniform(.008,.04),rng.uniform(-.88,.88))
thump(.98,.28);swish(.42,.63,.097);swish(3.14,.39,.05);water(4.41,695,.18)
swish(5.73,1.98,.105);swish(7.66,1.05,.062,3700)
for j in range(4):
 a=9.29+(j+1)*20/30;thump(a,.068);water(a+.01,398,.032,(-1)**j*.26)
swish(12.87,1.23,.109,2400);thump(13.92,.15);water(15.19,461,.23);water(15.235,799,.074,.45)
swish(15.38,1.11,.082,4600)
for j in range(13):water(15.54+j*.072,861+j*121,.028,math.sin(j)*.82)
def space(x,d,g):
 a=int(S*d);x[a:]+=g*x[:-a,::-1].copy()
for d in [.113,.227,.419,.55]:space(music,d,.196)
for d in [.086,.183,.396]:space(fx,d,.16)
space(vox,.081,.045)
e=uniform_filter1d(maximum_filter1d(abs(vox[:,0]),size=10001),size=10601)
x=vox+fx*(1-.3*e[:,None])+music*(1-.7*e[:,None])
x*=np.clip((duration-t)/.58,0,1)[:,None]*np.clip(t/.035,0,1)[:,None]
x=.92*np.tanh(x*1.31)
wavfile.write(sys.argv[1],S,np.int16(x*32767))
