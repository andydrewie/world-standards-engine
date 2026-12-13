"""Finish two custom compositions at 30 fps. Reuse clean masters for captioned shares."""
from pathlib import Path
import argparse, subprocess as sp, sys, tempfile
from PIL import Image
import design
sys.path.insert(0,str(design.ROOT/'audio'))
import captions

FF=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','1']
ENC=['-threads','3','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-colorspace','bt709',
     '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart']
SIZES={'landscape':(1920,1080),'portrait':(1080,1920)}

def motion(folder, aspect):
    w,h=SIZES[aspect]
    for cut,frames in [('coast-'+aspect+'.mkv',150),('box-'+aspect+'.mp4',390)]:
        with sp.Popen(FF+['-threads','2','-i',str(folder/cut),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE) as src:
            for n in range(frames):
                yield Image.frombytes('RGB',(w,h),src.stdout.read(3*w*h))
            assert src.stdout.read()==b'' and src.wait()==0
    while True: yield None

def master(args,aspect,path):
    w,h=SIZES[aspect]
    temp=path.with_suffix('.tmp.mp4')
    with sp.Popen(FF+['-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-',
                     '-i',str(args.mix),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                     '-c:a','aac','-b:a','224k','-ar','48000','-crf','17']+ENC+[str(temp)],stdin=sp.PIPE) as out:
        scenes=motion(args.renders,aspect)
        old=None
        for n in range(1800):
            now=design.frame(n/30,aspect=='portrait',next(scenes))
            # The same paper edge carries us between context, reply and comparison.
            # No dissolve between alternative replies or altered copies of the app.
            for start in (540,870,1020,1320,1560):
                if start<=n<start+10:
                    if n==start: bridge=old
                    x=round(w*design.ease((n-start+1)/11))
                    now.paste(bridge.crop((x,0,w,h)),(x,0))
                    design.rule(now,[(x,0),(x,h)],design.GOLD,6)
            out.stdin.write(now.tobytes())
            old=now
            if n%300==299:print(aspect,'frames',n+1,flush=True)
        out.stdin.close()
        if out.wait():raise RuntimeError('Master encode failed')
    temp.replace(path)

def ass(aspect,lang):
    w,h=SIZES[aspect]
    zh=lang=='zh-Hant'
    face='Noto Sans CJK TC' if zh else 'Noto Sans'
    size=(61 if w>h else 60) if not zh else (64 if w>h else 63)
    margin=65 if w>h else 157
    def clock(ms):return '0:00:%02d.%02d'%(ms//1000,ms%1000//10)
    result=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Read,{face},{size},&H00FFFFFF,&H00FFFFFF,&H00112418,&H18201D07,-1,0,0,0,100,100,0,0,4,1,10,2,20,20,{margin},1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    for line in captions.cues:
        txt=line[3 if zh else 2].replace('\n',r'\N')
        result+=f'Dialogue: 0,{clock(line[0])},{clock(line[1])},Read,,0,0,0,,{txt}\n'
    return result

def share(out,aspect,lang):
    dst=out/(aspect+'-'+lang+'.mp4')
    with tempfile.TemporaryDirectory() as work:
        sub=Path(work)/'captions.ass'
        sub.write_text(ass(aspect,lang))
        temp=dst.with_suffix('.tmp.mp4')
        sp.run(FF+['-threads','2','-i',str(out/(aspect+'.mp4')),'-vf',f'ass={sub}',
                   '-c:a','copy','-crf','20']+ENC+[str(temp)],check=True)
        temp.replace(dst)
    print(dst,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('renders',type=Path)
    p.add_argument('mix',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--aspect',choices=list(SIZES))
    p.add_argument('--step',choices=['master','shares','all'],default='all')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    for a in ([args.aspect] if args.aspect else SIZES):
        if args.step!='shares':master(args,a,args.out/(a+'.mp4'))
        if args.step!='master':
            for l in ('en','zh-Hant'):share(args.out,a,l)
