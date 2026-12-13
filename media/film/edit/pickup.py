"""Optional replacement of the entire mix after a speech pickup, preserving picture exactly."""
import subprocess as sp
import sys
from pathlib import Path
mix, source, dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
for aspect in ('landscape','portrait'):
    for tag in ('','-en','-zh-Hant'):
        cut=aspect+tag+'.mp4'
        target=dest/cut
        work=target.with_suffix('.work.mp4')
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',source/cut,'-i',mix,'-map','0:v:0','-map','1:a:0',
                '-c:v','copy','-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart',work],check=True)
        work.replace(target)
        print(cut,flush=True)
