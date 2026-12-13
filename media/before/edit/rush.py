"""From studio, run python3 edit/rush.py CAMERA CACHE SHORT_EDGE STEP [--shot ...]."""
from pathlib import Path
import os, sys, json, argparse, subprocess as sp,time
base=Path(__file__).resolve().parents[1]
cuts=json.loads((base/'edit/cut.json').read_text())
shots=[('nib',0,1),('terrain',0,0),('foundry',0,0),('foundry',1,0),('foundry',2,1),('edit',0,0),('foundry',3,0),
       ('edit',1,0),('edit',2,0),('edit',3,0),('edit',4,0),('nib',1,0),('edit',5,0)]
def run():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('camera')
 p.add_argument('out',type=Path)
 p.add_argument('short',type=int)
 p.add_argument('step',type=int)
 p.add_argument('--shot',nargs='+',default=[])
 p.add_argument('--both',action='store_true')
 p.add_argument('--portrait',action='store_true')
 p.add_argument('--alternate',action='store_true')
 a=p.parse_args()
 a.out.mkdir(exist_ok=True,parents=True)
 for i,(name,start,end,_) in enumerate(cuts):
  if a.shot and name not in a.shot:continue
  g,k,alt=shots[i]
  for P in ([0,1] if a.both else [int(a.portrait)]):
   pick=0 if name=='PORT' and P else alt
   if a.alternate:pick=1-pick
   w,h=a.short*16//9,a.short
   if P:w,h=h,w
   assert w%2==h%2==0
   step=a.step
   count=(end-start+step-1)//step
   path=a.out/f'{name}{P}.mkv'
   if path.exists():continue
   now=time.time()
   tmp=path.with_suffix('.part.mkv')
   print(name,P,'start',flush=True)
   with sp.Popen([a.camera,g,str(k),'0',str(count),str(w),str(h),str(pick),str(step)],stdout=sp.PIPE,
                 env=dict(os.environ,OMP_NUM_THREADS=os.getenv('OMP_NUM_THREADS','4'),OMP_WAIT_POLICY='PASSIVE')) as proc:
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-filter_threads','1','-f','rawvideo','-s',f'{w}x{h}','-r',f'30/{step}','-pix_fmt','rgb24','-i','-',
            '-threads','2','-c:v','libx264','-crf','13','-preset','veryfast','-pix_fmt','yuv444p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709',str(tmp)],stdin=proc.stdout,check=True)
    if proc.wait():raise RuntimeError(name)
   tmp.replace(path)
   print(name,P,count,round(time.time()-now,2),'seconds',flush=True)
if __name__=='__main__':run()
