"""Set the transfer and primaries in both SPS and MP4 without recompressing any frame."""
from pathlib import Path
import argparse, subprocess as sp
from render import SIZES, FF

def finish(source,dest,masters=False):
    dest.mkdir(exist_ok=True,parents=True)
    for aspect in SIZES:
        for tag in ([''] if masters else ['','-en','-zh-Hant']):
            filename=aspect+tag+'.mp4'
            output=dest/filename
            tmp=dest/('work-'+filename)
            if (source/filename).resolve()==output.resolve():
                raise ValueError('Use a separate delivery directory')
            sp.run(FF+['-i',source/filename,'-map','0','-c','copy',
                  '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
                  '-color_primaries:v','bt709','-color_trc:v','bt709','-colorspace:v','bt709',
                  '-movflags','+faststart',tmp],check=True)
            tmp.replace(output)

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('input',type=Path)
    arg.add_argument('output',type=Path)
    arg.add_argument('--masters',action='store_true')
    args=arg.parse_args()
    finish(args.input,args.output,args.masters)
