"""Reassemble exact frames from a rush directory with the locked 59.4 s soundtrack."""
import argparse,subprocess as sp
from pathlib import Path
from PIL import Image
from rush import cuts
from design import overlay
def conform(cache,step,sound,out,short,portrait):
 w,h=short*16//9,short
 if portrait:w,h=h,w
 args=['ffmpeg','-y','-v','error','-filter_threads','1','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-r','30','-i','-',
       '-i',str(sound),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','fast' if short>600 else 'veryfast',
       '-threads','3','-crf','16' if short>600 else '21','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
       '-c:a','aac','-b:a','224k' if short>600 else '96k','-ar','48000','-movflags','+faststart',str(out)]
 with sp.Popen(args,stdin=sp.PIPE) as proc:
  for name,start,end,desc in cuts:
   path=cache/(name+str(int(portrait))+'.mkv')
   with sp.Popen(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i',str(path),'-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE) as src:
    for n in range(start,end):
     if (n-start)%step==0:raw=src.stdout.read(w*h*3)
     im=Image.frombytes('RGB',(w,h),raw)
     proc.stdin.write(overlay(im,n/30).tobytes())
    assert not src.stdout.read() and not src.wait()
   print(name,end,flush=True)
  proc.stdin.close()
  assert not proc.wait()
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('cache',type=Path)
 p.add_argument('step',type=int)
 p.add_argument('sound',type=Path)
 p.add_argument('out',type=Path)
 p.add_argument('short',type=int)
 p.add_argument('--portrait',action='store_true')
 conform(**vars(p.parse_args()))
