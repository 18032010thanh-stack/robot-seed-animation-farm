"""Original procedural score and synchronized sound design, no borrowed audio."""
from pathlib import Path
import json, wave
import numpy as np
SR=48000; N=50*SR
RNG=np.random.default_rng(205)
score=np.zeros((N,2),dtype=np.float32)
config=json.loads((Path(__file__).resolve().parents[1]/"data/ep02_timeline.json").read_text())
def add(at,signal,gain=1.,pan=0.):
    i=round(at*SR); signal=np.asarray(signal,dtype=np.float32)
    if i>=N or i<0:return
    signal=signal[:N-i]*gain
    score[i:i+len(signal),0]+=signal*np.sqrt((1-pan)*.5)
    score[i:i+len(signal),1]+=signal*np.sqrt((1+pan)*.5)
def time(d):return np.arange(round(d*SR),dtype=np.float64)/SR
def env(t,a=.01,d=4.):return np.minimum(1,t/a)*np.exp(-d*t)
def hz(n):return 440*2**((n-69)/12)
def kick():
    t=time(.30);return np.sin(2*np.pi*(48*t+65*(1-np.exp(-35*t))/35))*np.exp(-t*16)
def noisehat():
    t=time(.075);w=RNG.standard_normal(len(t));return np.r_[0,np.diff(w)]*np.exp(-t*70)*.35
def snare():
    t=time(.22);w=RNG.standard_normal(len(t));return (.45*w+.25*np.sin(2*np.pi*180*t))*env(t,.002,24)
def pluck(note,d=.5):
    t=time(d);f=hz(note);return (np.sin(2*np.pi*f*t)+.24*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*env(t,.008,6)
def bell():
    t=time(.26);return (np.sin(2*np.pi*880*t)+.27*np.sin(2*np.pi*1327*t))*env(t,.003,15)
beat=60/132
bass=[38,38,41,38,36,36,43,41]
for n in range(int(50/beat)+1):
    at=n*beat
    # Thin the arrangement around the failed fifth repetition.
    power=.28 if 42.25<=at<44.3 else 1.
    add(at,kick(),.30*power)
    if n%4 in (1,3):add(at,snare(),.15*power, .13)
    for j in (0,.5):
        add(at+j*beat,noisehat(),.10*power,-.23 if j==0 else .24)
    add(at,pluck(bass[(n//2)%len(bass)],beat*.92),.18*power)
    if n%2==0:
        notes=[62,65,69,67,60,65,72,69]
        add(at+.5*beat,pluck(notes[(n//2)%8],.60),.065*power,-.28 if n%4==0 else .28)
# Low airy pad follows chapter progression; an original, non-vocal score.
for start,end,chord in [(0,11.6,[50,57,65]),(11.6,22.6,[50,57,64]),(22.6,34.7,[46,53,62]),(34.7,46.9,[48,55,63]),(46.9,50,[50,57,65,69])]:
    t=time(end-start)
    amp=np.minimum(1,t/.6)*np.minimum(1,(end-start-t)/.65)
    for k,n in enumerate(chord):
        add(start,(np.sin(2*np.pi*hz(n)*t)+.3*np.sin(2*np.pi*hz(n)*1.002*t))*amp,.026,(-.5+k*.33))
# Each successful support has its own quiet counter tick, panned to the lane.
for ch in config["chapters"]:
    for lane,events in ch["events"].items():
        for at in events:add(at,bell(),.17,{"discipline":0,"obsession":.62,"motivation":-.62}[lane])
# Soft rain bed. Smooth entrance/exit prevents audible cuts.
t=time(12.1);w=RNG.standard_normal(len(t));w=np.r_[0,np.diff(w)]
add(22.6,w*np.minimum(1,t/.7)*np.minimum(1,(12.1-t)/.8),.012)
for at,pan in [(5.,-.6),(8.97,0),(9.0,.6),(21.10,0),(45.32,.6),(49.67,0)]:
    t=time(.21);add(at,(np.sin(2*np.pi*68*t)*.7+RNG.standard_normal(len(t))*.17)*env(t,.006,23),.12,pan)
for at in (11.1,22.1,34.2,43.55):
    t=time(.42);add(at,np.sin(2*np.pi*(210*t-170*t*t))*env(t,.01,7),.10)
# Resolution is tied to the fifth lockout, not an unrelated stock track.
for k,n in enumerate((62,65,69,74)):add(46.9+k*.055,pluck(n,1.6),.095,(k-1.5)*.18)
fade=np.ones(N);fade[:int(.08*SR)]=np.linspace(0,1,int(.08*SR));fade[-int(.42*SR):]=np.linspace(1,0,int(.42*SR))
score*=fade[:,None]
score=np.tanh(score*1.15)
score*=.88/max(.88,float(np.max(np.abs(score))))
out=Path("out/ep02_original_score.wav");out.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(out),"wb") as f:
    f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((score*32767).astype("<i2").tobytes())
print(str(out),N,SR)
