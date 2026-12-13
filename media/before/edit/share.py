"""Timed transcript -> sidecars, then burn sharing editions directly from clean exports."""
from pathlib import Path
import json,subprocess as sp,tempfile,sys
base=Path(__file__).resolve().parents[1]
lines=json.loads((base/'edit/voice.json').read_text())
spec={'landscape':(1920,1080),'portrait':(1080,1920)}
def split(s,phrase):
 assert not phrase or phrase in s
 return s.replace(phrase,phrase.rstrip()+'\n',1) if phrase else s
def words(i,zh):
 txt=lines[i][3 if zh else 2]
 if zh:
  return split(txt,{4:'B 版。',6:'降低了，',10:'同意 C 版。'}.get(i))
 return split(txt,{2:'Cost. ',4:'approved B. ',5:'contracts. ',6:'drops. ',7:'keeps ',8:'aren’t ',9:'properties ',10:'accepts C. ',11:'water ',12:'finding. ',13:'Preserve ',16:'commit, '}.get(i))
def sidecars(folder,check=False):
 folder.mkdir(exist_ok=True)
 for lang in ['en','zh-Hant']:
  for ext,sep in [('srt',','),('vtt','.')]:
   def tick(t):return f'00:00:{int(t):02d}{sep}{int(round(t*1000))%1000:03d}'
   result='WEBVTT\n\n' if ext=='vtt' else ''
   for i,(a,b,*_) in enumerate(lines):
    result+=f'{i+1}\n{tick(a)} --> {tick(b)}\n{words(i,lang!="en")}\n\n'
   file=folder/(lang+'.'+ext)
   if check:assert file.read_text()==result.rstrip()+'\n'
   else:file.write_text(result.rstrip()+'\n')
def ass(aspect,lang):
 w,h=spec[aspect];P=h>w
 zh=lang=='zh-Hant'
 face='Noto Sans CJK TC' if zh else 'Noto Sans'
 size=(62 if zh else 65) if P else (67 if zh else 69)
 margin=155 if P else 58
 def tick(t):return f'0:00:{int(t):02d}.{int(round(t*100))%100:02d}'
 result=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Spoken,{face},{size},&H00FFFFFF,&H00FFFFFF,&H0019230D,&H271D1908,-1,0,0,0,100,100,0,0,4,1,10,2,20,20,{margin},1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
 for i,(a,b,en,tc) in enumerate(lines):
  txt=words(i,zh).replace('\n',r'\N') if P else (tc if zh else en)
  result+=f'Dialogue: 0,{tick(a)},{tick(b)},Spoken,,0,0,0,,{txt}\n'
 return result
def burn(out,aspect,lang):
 dest=out/f'{aspect}-{lang}.mp4'
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'film.ass'
  path.write_text(ass(aspect,lang))
  part=dest.with_suffix('.part.mp4')
  sp.run(['ffmpeg','-v','error','-nostdin','-y','-threads','2','-filter_threads','1','-i',out/(aspect+'.mp4'),
      '-vf',f'ass={path},setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
      '-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','19','-threads','4','-c:a','copy',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',part],check=True)
  part.replace(dest)
 print(dest,flush=True)
if __name__=='__main__':
 if len(sys.argv)==1 or '--check' in sys.argv:sidecars(base/'captions','--check' in sys.argv)
 else:
  dest=Path(sys.argv[1]);sidecars(dest)
  for shape in (sys.argv[2:] or spec):
   for lang in ['en','zh-Hant']:burn(dest,shape,lang)
