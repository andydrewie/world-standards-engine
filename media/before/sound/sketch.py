"""Temporary tempo rehearsal for the opening tests and editorial animatic."""
import sys
import numpy as np
from scipy.io import wavfile
from scipy import signal
S=48000
out=np.zeros((int(S*59.4),2))
rng=np.random.default_rng(152)
def sweep(start, length, midi, vol, attack=.06, decay=.36, side=0, kind=0):
    t=np.arange(int(length*S))/S
    a=np.sin(np.pi*.5*np.clip(t/attack,0,1))**2
    a*=np.sin(np.pi*.5*np.clip((length-t)/decay,0,1))**2
    f=440*2**((midi-69)/12)
    p=t*f*2*np.pi
    if kind==0:
        x=np.sin(p+.13*np.sin(5*t))+.36*np.sin(2.004*p)+.17*np.sin(2.997*p)
    elif kind==1:
        x=(np.sin(p+.8*(1-np.exp(-140*t)))+.72*np.sin(2*p)+.24*np.sin(3*p))*np.exp(-6*t)
    elif kind==2:
        x=np.sin(p)+.57*np.sin(2.03*p)*np.exp(-4*t)+.23*np.sin(4.16*p)*np.exp(-8*t)
        x*=np.exp(-2*t)
    elif kind==3:
        x=rng.normal(size=len(t))
        x=signal.sosfilt(signal.butter(3,[180,2600],btype='bandpass',fs=S,output='sos'),x)
    i=round(start*S)
    out[i:i+len(x)]+=(x*a*vol)[:,None]*[1-side,1+side]
for i,(s,e,notes) in enumerate([(0,2.3,[38,45]),(2.4,7.4,[38,45,53,64]),(7.3,11.99,[34,41,50,64]),(13.65,16.4,[37,45]),(16.25,20.8,[38,41,53]),(20.72,24.7,[34,41,48]),(25.22,28.54,[41,48,64]),(28.23,32.43,[36,43,52]),(32.2,36.47,[38,45,53,64]),(36.13,40.34,[34,41,52,57]),(41.4,44.31,[37,45,52]),(44.25,48.47,[38,45,53,64]),(48.19,51.71,[34,41,48]),(51.32,54.64,[36,43,53]),(54.29,59.31,[38,45,53,64,69])]):
    for j,n in enumerate(notes):sweep(s,e-s,n,.079/(1+.26*j),.74,.56 if i!=14 else 1.9,[0,-.34,.38,.1,-.31][j])
    if i in (0,3,10,14):continue
    for k,w in enumerate(np.arange(s+.02,e-.4,.25)):
        if k%8 in (0,3,4,6,7):
            sweep(w,.39,notes[0]+(12 if k%8 in (3,7) else 0),.121 if not k%4 else .069,.012,.09,0,1)
        sweep(w,.049,66,.065 if k%2 else .038,.002,.04,.33*(-1)**k,3)
for k,s,n in [(0,1.82,76),(1,2.4,74),(2,3.14,69),(3,4.4,64),(4,7.4,67),(5,8.14,69),(6,10.9,70),(7,16.4,64),(8,18.4,69),(9,20.9,67),(10,22.9,65),(11,25.4,64),(12,27.34,65),(13,29.9,67),(14,32.4,69),(15,34.4,64),(16,35.15,65),(17,38.4,67),(18,42.4,64),(19,43.15,61),(20,44.4,62),(21,48.4,65),(22,49.15,64),(23,51.4,67),(24,54.4,69),(25,55.14,76),(26,56.4,74)]:
    sweep(s,1.03 if s==10.9 else 1.93,n,.067,.019,.42,.35*(-1)**k,2)
for s in (2.4,7.4,11.99,16.4,20.91,25.4,32.4,40.34,48.4,54.4):
    sweep(s-.94,.94,0,.106,.907,.087,0,3)
wavfile.write(sys.argv[1],S,np.int16(np.round(out*24576)))
