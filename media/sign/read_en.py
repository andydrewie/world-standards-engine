"""Speech performance. Source models optional; exact stems are retained."""
from pathlib import Path
import json,sys,wave
from kokoro_onnx import Kokoro
import onnxruntime as ort
import numpy as np
root=Path(__file__).resolve().parent
models,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True,parents=True)
voice=sys.argv[3] if len(sys.argv)>3 else 'am_michael'
opts=ort.SessionOptions()
opts.intra_op_num_threads=2
opts.inter_op_num_threads=1
tts=Kokoro.from_session(ort.InferenceSession(str(models/'kokoro-v1.0.onnx'),opts,providers=['CPUExecutionProvider']),str(models/'voices-v1.0.bin'))
for i,(a,b,line,zh) in enumerate(json.loads((root/'cues.json').read_text())):
    if len(sys.argv)>4 and str(i) not in sys.argv[4:]: continue
    words=line.replace('XBRL','X B R L').replace('’',"'").replace('…',',')
    speed={5:.99,11:1.08,16:1.01,7:1.02,8:1.03,12:1.03}.get(i,.97)
    raw,sr=tts.create(words,voice=voice,speed=speed,lang='en-us')
    print(i,round(len(raw)/sr,3),round(b-a,2),words,flush=True)
    with wave.open(str(out/f'{i}.wav'),'wb') as stream:
        stream.setparams((1,2,sr,0,'NONE',''))
        stream.writeframes((np.clip(raw,-1,1)*32767).astype('<i2').tobytes())
