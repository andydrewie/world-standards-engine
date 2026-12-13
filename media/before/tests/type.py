"""Rasterize every sharing caption on an empty screen, verify ink margins and heights."""
from pathlib import Path
import subprocess as sp,sys,tempfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from share import spec,lines,ass
for shape,(w,h) in spec.items():
 for tag in ('en','zh-Hant'):
  with tempfile.TemporaryDirectory() as tmp:
   src=Path(tmp)/'type.ass'
   doc=ass(shape,tag).splitlines()
   idx=next(i for i,l in enumerate(doc) if l.startswith('Dialogue:'))
   for n in range(len(lines)):
    parts=doc[idx+n].split(',')
    parts[1:3]=[f'0:00:{n:02d}.00',f'0:00:{n+1:02d}.00']
    doc[idx+n]=','.join(parts)
   src.write_text('\n'.join(doc)+'\n')
   raw=sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-f','lavfi',
    '-i',f'color=black:s={w}x{h}:r=1:d={len(lines)}','-vf',f'ass={src},extractplanes=y','-threads','1','-f','rawvideo','-'])
   data=np.frombuffer(raw,np.uint8).reshape(len(lines),h,w)
   bounds=[]
   for i,im in enumerate(data):
    y,x=np.nonzero(im>155)
    bounds.append((x.min(),y.min(),x.max(),y.max()))
    if x.min()<w*.054 or y.min()<h*.816:print('CHECK',shape,tag,i,lines[i],bounds[-1])
   print(shape,tag,'left,min Y',np.min(bounds,axis=0)[:2],'right,max Y',np.max(bounds,axis=0)[2:])
   assert min(a for a,b,c,d in bounds)>w*.045 and max(c for a,b,c,d in bounds)<w*.955
