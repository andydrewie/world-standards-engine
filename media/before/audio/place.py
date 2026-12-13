from pathlib import Path
from scipy.io import wavfile
from scipy.signal import resample_poly
import sys, json,numpy as np
base=Path(__file__).resolve().parents[1]
raw,out=map(Path,sys.argv[1:3])
sr=48000
voice=np.zeros(round(59.4*sr))
timing=[]
# The approved performance predates final subtitle cue padding.
locked=json.loads((base/"audio/read-times.json").read_text())
for i,(a,b,text,zh) in enumerate(json.loads((base/'edit/voice.json').read_text())):
    r,y=wavfile.read(raw/f'{i}.wav')
    y=resample_poly(y.astype(float)/32768,sr,r)
    begin=round((a+(b-a-len(y)/sr)*.37)*sr)
    if "--retime" not in sys.argv:
        _,begin,last=locked[i]
        if len(y)!=last-begin:raise ValueError("Different read. Use --retime to reblock.")
    edges=np.linspace(0,1,300)
    y=np.tanh(y*.26/np.mean(y*y)**.5)*.56
    y[:300]*=edges
    y[-300:]*=edges[::-1]
    end=begin+len(y)
    assert begin>0 and end<=len(voice) and not voice[begin:end].any()
    timing.append([i,begin,end])
    voice[begin:end]=y
wavfile.write(out,sr,(voice*32767).round().astype('int16'))
out.with_suffix('.json').write_text(json.dumps(timing,indent=2)+'\n')
