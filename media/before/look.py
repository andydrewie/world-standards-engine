"""Preview any shot or single frame. Run in the studio root."""
import sys,subprocess as sp,os
from PIL import Image
renderer,group,id,start,n,short,port,alt,step,out=sys.argv[1:]
w,h=int(short)*16//9,int(short)
if int(port):w,h=h,w
cmd=[renderer,group,id,start,n,str(w),str(h),alt,step]
proc=sp.Popen(cmd,stdout=sp.PIPE,env=dict(os.environ,OMP_NUM_THREADS=os.getenv('OMP_NUM_THREADS','2')))
if int(n)==1:
    img=Image.frombytes('RGB',(w,h),proc.stdout.read())
    img.save(out)
else:
    sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-r',str(30/int(step)),'-i','-','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-threads','1','-crf','16',out],stdin=proc.stdout,check=True)
assert not proc.wait()
