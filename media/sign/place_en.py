"""Conform raw Kokoro reads to the picture, preserving internal pauses."""
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import resample_poly
import sys, json, subprocess
import numpy as np
root=Path(__file__).resolve().parent
raw,out=map(Path,sys.argv[1:3])
sr=48000
voice=np.zeros(round(59.4*sr))
timing=[]
for i,(a,b,*_) in enumerate(json.loads((root/'cues.json').read_text())):
    r,y=wavfile.read(raw/f'{i}.wav')
    y=resample_poly(y.astype(float)/32768,sr,r)
    if len(y)>round((b-a)*sr):
        speech=np.flatnonzero(abs(y)>.002)
        y=y[max(0,speech[0]-1728):speech[-1]+2400]
    begin=round((a+(b-a-len(y)/sr)*.37)*sr)
    edges=np.linspace(0,1,300)
    y=np.tanh(y*.26/np.mean(y*y)**.5)*.56
    y[:300]*=edges
    y[-300:]*=edges[::-1]
    end=begin+len(y)
    assert round(a*sr)<=begin<end<=round(b*sr) and not voice[begin:end].any(),(i,begin,end)
    timing.append([i,begin,end])
    voice[begin:end]=y
subprocess.run(['ffmpeg','-v','error','-n','-f','s16le','-ar',str(sr),'-ac','1','-i','-','-compression_level','8',out],
               input=(voice*32767).round().astype('<i2').tobytes(), check=True)
out.with_suffix('.json').write_text(json.dumps(timing,indent=2)+chr(10))
