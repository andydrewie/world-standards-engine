"""48 kHz aligned stereo mix. Reuse accepted stems or supply a directory of voice takes."""
from pathlib import Path
import sys,subprocess as sp, json
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
root=Path(__file__).resolve().parent
stems=root/'stems'
sr=48000
def measure(path):
    log=sp.check_output(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],stderr=sp.STDOUT,text=True)
    vals=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    return float(vals['input_i']),float(vals['input_tp'])
def write(path,buf):
    assert abs(buf).max()<1, (path,abs(buf).max())
    wavfile.write(path,sr,np.rint(buf*32767).astype('int16'))
def adjust(buf,target,limit,path):
    buf *= .75/max(.001,np.max(abs(buf)))
    write(path,buf)
    l,p=measure(path)
    write(path,buf*10**(min(target-l,limit-p)/20))
    print(path,measure(path))
dest=Path(sys.argv[1])
dest.mkdir(exist_ok=True,parents=True)
if len(sys.argv)>2:
    takes=Path(sys.argv[2])
    voice=np.zeros((sr*60,2))
    rows=[]
    for i,(start,end,text,zh) in enumerate(json.loads((root/'lines.json').read_text())):
        rate,t=wavfile.read(takes/f'{i:02}.wav')
        v=resample_poly(t.astype(float)/32768,sr,rate)
        assert len(v)/sr < end-start
        fade=np.linspace(0,1,int(sr*.008))
        v[:len(fade)]*=fade
        v[-len(fade):]*=fade[::-1]
        v=v/(np.mean(v*v)**.5)
        # Preserve speech dynamics while softening transient peaks.
        v=np.tanh(.285*v)
        begin=round((start+.36*(end-start-len(v)/sr))*sr)
        voice[begin:begin+len(v)]=v[:,None]
        rows.append(dict(cue=i+1,inSample=begin,outSample=begin+len(v),seconds=round(len(v)/sr,4)))
    (root/'takes.json').write_text(json.dumps(rows,indent=2)+'\n')
    adjust(voice,-16.5,-2.4,stems/'narration.wav')
mix=np.zeros((sr*60,2))
for name in ('narration','foley','music'):
    rate,a=wavfile.read(stems/(name+'.wav'))
    assert sr==rate and a.shape==mix.shape
    mix+=a/32768
adjust(mix,-16,-1.75,dest/'mix.wav')
