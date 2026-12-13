"""Acoustic bed for Before You Say Yes. All times in seconds from first frame."""
from pathlib import Path
import json
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy import signal

RATE=48000
DURATION=59.4
N=round(RATE*DURATION)
ZERO=np.arange(N)/RATE
TAU=np.pi*2

def hz(midi):
    return 440*2**((midi-69)/12)
def seconds(length):
    return np.arange(max(1,round(length*RATE)))/RATE
def rise(t,width):
    x=np.clip(t/width,0,1)
    return x*x*(3-2*x)
def env(t,a=.004,r=.025):
    return rise(t,a)*rise(t[-1]-t,r)
def filter(x,lo,hi,n=2):
    if lo:
        x=signal.sosfilt(signal.butter(n,lo,'highpass',fs=RATE,output='sos'),x,axis=0)
    if hi:
        x=signal.sosfilt(signal.butter(n,hi,'lowpass',fs=RATE,output='sos'),x,axis=0)
    return x
def tone(x,f,q=3.5):
    b,a=signal.iirpeak(f,q,fs=RATE)
    return signal.lfilter(b,a,x)
def norm(x):
    return x/max(1e-8,np.abs(x).max())
def room(seed,length):
    """Stereo send. Offset first arrivals and diffuse, fast-darkening return."""
    rng=np.random.default_rng(seed)
    t=seconds(length)
    wet=[]
    for k in (0,1):
        early=np.zeros_like(t)
        for i,dt in enumerate([.019,.027,.036,.041,.057,.069,.087]):
            s=round((dt+rng.uniform(-.003,.003))*RATE)
            early[s]=(-1 if ((k+i)%3==1) else 1)*(.85**i)
        air=rng.normal(0,1,len(t))
        body=filter(air,175,3350)
        bright=filter(air,3100,8800)
        late=rise(t-.043,.032)*(body*np.exp(-6*t/length)+bright*.35*np.exp(-14*t/length))
        impulse=late/np.linalg.norm(late)+.27*early
        wet.append(filter(impulse,112,5800))
    return np.stack(wet,axis=1)
def add_room(stereo,amount,length,seed):
    h=room(seed,length)
    dry=.37*stereo+.63*stereo.mean(axis=1)[:,None]
    return stereo+amount*signal.fftconvolve(dry,h,mode='full',axes=0)[:N]
def level(path):
    out=subprocess.check_output(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(path),
        '-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],stderr=subprocess.STDOUT,text=True)
    d=json.loads(out[out.rfind('{'):out.rfind('}')+1])
    return tuple(float(d[k]) for k in ('input_i','input_tp','input_lra'))
def write(path,x):
    assert np.isfinite(x).all() and np.abs(x).max()<.9999
    wavfile.write(path,RATE,np.int16(np.rint(x*32767)))
class Session:
    def __init__(self,seed):
        self.x=np.zeros((N,2))
        self.rng=np.random.default_rng(seed)
        self.u=self.rng.uniform
    def add(self,start,wave,volume=1,pan=0):
        i=round(start*RATE)
        lo,hi=max(0,i),min(i+len(wave),N)
        if hi>lo:
            balance=np.sqrt(np.array([1-pan,1+pan]))*volume
            self.x[lo:hi]+=wave[lo-i:hi-i,None]*balance[None,:]
    def air(self,t,lo,hi,n=2):
        return norm(filter(self.rng.standard_normal(len(t)),lo,hi,n))
    def finish(self,path,target,peak,space=.24,room_time=1.3,lift=1):
        path=Path(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        x=filter(self.x,31,15500)
        # Clear a belt for consonants.
        x-=.24*filter(x,1150,4600)
        x=x*lift
        x=add_room(x,space,room_time,150)
        # An intentional break precedes the first technical reveal.
        x*=(1-rise(ZERO-12.205,.095)+rise(ZERO-12.785,.045))[:,None]
        x*=env(ZERO,.004,.52)[:,None]
        x=np.tanh(x)
        write(path,.85*norm(x))
        l,p,_=level(path)
        write(path,.85*norm(x)*10**(min(target-l,peak-p)/20))
        print(path,'LUFS, dBTP, LRA',level(path),flush=True)
