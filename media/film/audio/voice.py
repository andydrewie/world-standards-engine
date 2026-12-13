"""Synthesize alternate reads. The accepted aligned speech stem ships separately."""
from pathlib import Path
import json,sys,wave
import numpy as np
import onnxruntime as ort
from kokoro_onnx import Kokoro
here=Path(__file__).parent
models, target = map(Path,sys.argv[1:3])
voice = sys.argv[3] if len(sys.argv)>3 else 'af_heart'
target.mkdir(exist_ok=True,parents=True)
options=ort.SessionOptions()
options.intra_op_num_threads=2
options.inter_op_num_threads=1
session=ort.InferenceSession(str(models/'kokoro-v1.0.onnx'),options,providers=['CPUExecutionProvider'])
tts=Kokoro.from_session(session,str(models/'voices-v1.0.bin'))
lines=json.loads((here/'lines.json').read_text())
print('Words',sum(len(x[2].split()) for x in lines))
for n,(start,end,text,zh) in enumerate(lines):
    spoken=text.replace('’',"'")
    if n==6:
        # After "for", eSpeak treats the A in A2 as an indefinite article.
        phonemes=tts.tokenizer.phonemize(spoken,'en-us')
        assert phonemes.endswith('fɚɹə tˈuː.')
        spoken=phonemes.replace('fɚɹə tˈuː.', 'fɔːɹ ˌeɪ tˈuː.')
    audio,sr=tts.create(spoken,is_phonemes=(n==6),voice=voice,speed=({0:1,2:0.96,3:1,4:0.97,5:0.96,6:0.96,12:0.96,14:1}.get(n,0.91)),lang='en-us')
    print(n,round(len(audio)/sr,3),round(end-start,3),spoken,flush=True)
    with wave.open(str(target/f'{n:02}.wav'),'wb') as file:
        file.setparams((1,2,sr,0,'NONE',''))
        file.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
