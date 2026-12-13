"""Reject silent, incomplete or clipped releases, retain shot, stream and file receipts."""
from pathlib import Path
import sys, json, hashlib, re, subprocess as sp
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from render import SIZES, FF, captions
from design import ROOT, FRAMES, INK, WHITE, font

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def media(path,aspect):
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format',
                                   '-of','json',path]))
    video,audio=probe['streams']
    assert float(probe['format']['duration'])==60
    assert (video['width'],video['height'])==SIZES[aspect]
    assert (video['codec_name'],video['pix_fmt'],video['avg_frame_rate'],video['nb_frames'])==('h264','yuv420p','30/1','1800')
    assert (audio['codec_name'],audio['sample_rate'],audio['channels'])==('aac','48000',2)
    assert all(float(x['duration'])==60 and float(x['start_time'])==0 for x in (video,audio))
    # Decode to EOF. Scan the 640px proxy for unintended black or fully static sections.
    check=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','2','-filter_threads','1','-xerror','-i',path,
                  '-vf','scale=640:-2,blackdetect=d=0.2:pix_th=0.04,freezedetect=n=-58dB:d=1.2,showinfo',
                  '-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],
                 capture_output=True,text=True,check=True)
    log=check.stderr
    assert 'black_start' not in log,log[-1500:]
    # Low motion is expected during readable evidence holds. Record all flags,
    # including these. Test for actually frozen images independently.
    holds=[(18.45,23.5),(24,29),(29.4,34),(34.5,36.34),(36.3,39.97),(39.9,44),
           (44.67,45.67),(45.93,52),(52.31,54.5),(54.5,60)]
    starts=re.findall(r'freeze_start: ([0-9.]+)',log)
    ends=re.findall(r'freeze_end: ([0-9.]+)',log)
    if len(starts)==len(ends)+1:ends.append('60')
    assert len(starts)==len(ends)
    intervals=[(float(a),float(b)) for a,b in zip(starts,ends)]
    for a,b in intervals:
        assert any(lo-.04<=a<=b<=hi+.04 for lo,hi in holds),(path,a,b)
    frames=re.findall(r' checksum:([0-9A-F]+) ',log)
    assert len(frames)==1800,len(frames)
    repeat=longest=1
    for prev,current in zip(frames,frames[1:]):
        repeat=repeat+1 if prev==current else 1
        longest=max(repeat,longest)
    assert longest<36,(path,longest)
    aac=sp.check_output(FF+['-i',path,'-map','0:a:0','-c','copy','-f','adts','-'])
    assert video['color_space']==video['color_transfer']==video['color_primaries']=='bt709'
    count=int(re.findall(r'frame=\s*(\d+)',log)[-1])
    assert count==1800
    loud=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    lufs,peak=(float(loud[v]) for v in ('input_i','input_tp'))
    assert abs(lufs+16)<0.5 and peak<=-1
    return dict(width=video['width'],height=video['height'],fps=30,frames=count,seconds=60,
                video='H.264 yuv420p BT.709',audio='stereo AAC 48000 Hz',lufs=lufs,
                truePeakDb=peak,blackRuns=0,lowMotionSeconds=intervals,
                longestRepeatedFrameRun=longest,audioADTS=hashlib.sha256(aac).hexdigest(),sha256=digest(path),bytes=path.stat().st_size)

def contact(path,aspect):
    dest=ROOT/'previews'
    sp.run(FF+['-threads','2','-i',path,'-vf','scale=640:360' if aspect=='landscape' else 'scale=360:640',
               '-c:v','libx264','-preset','veryfast','-crf','25','-threads','2','-c:a','aac','-b:a','96k',
               '-movflags','+faststart',dest/(aspect+'.mp4')],check=True)
    picks=[('TW',96),('BOX',235),('BEAD',359),('PAIR',496),('REVIEW',622),('COUNT',813),
           ('REQUEST',948),('FORK',1135),('FORK',1266),('COMPARE',1451),('HAND',1602),('END',1725)]
    w,h,c=(480,270,3) if aspect=='landscape' else (270,480,4)
    board=Image.new('RGB',((w+8)*c+8,(h+44)*(len(picks)//c)+8),INK)
    for j,(key,n) in enumerate(picks):
        tile=sp.check_output(FF+['-ss',str(n/30),'-i',path,'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
        x=8+(j%c)*(w+8)
        y=8+(j//c)*(h+44)
        board.paste(Image.open(BytesIO(tile)).resize((w,h),Image.Resampling.LANCZOS),(x,y))
        ImageDraw.Draw(board).text((x+4,y+h+4),f'{key}    /    {n:04}',fill=WHITE,font=font(17,'Sans-Bold'))
    board.save(dest/(aspect+'.jpg'),quality=91,subsampling=0)

def receipt(dist):
    assert '--check' in sys.argv
    captions.main()
    result={}
    for aspect in SIZES:
        for tag in ('','-en','-zh-Hant'):
            p=dist/(aspect+tag+'.mp4')
            result[p.name]=media(p,aspect)
            print(p.name,result[p.name],flush=True)
        contact(dist/(aspect+'.mp4'),aspect)
    assert len({v['audioADTS'] for v in result.values()})==1
    record={'source':FRAMES['source'],'bible':'WSE-paper-1','format':'wse-film/1','distributions':result,
            'cues':len(captions.cues),'frames':'zero-based, action out exclusive','assets':[]}
    for aspect,(width,height) in SIZES.items():
        for key,a,b,title,ids,branch in json.loads((ROOT/'edit/plan.json').read_text()):
            unit='coast' if a==0 else 'box' if a<540 else 'edit'
            base={'shot_id':key,'owner':{'coast':'geography','box':'product geometry','edit':'editorial'}[unit],
                  'bible':record['bible'],'sourceCommit':record['source'],'title':title,'claimIds':ids,
                  'branch':branch,'aspect':aspect,'ratio':'16:9' if width>height else '9:16','fps':30,
                  'frameCount':b-a,'actionIn':a,'actionOut':b,'handles':[0,0],'rights':'records/RIGHTS.md',
                  'master':aspect+'.mp4','sha256':result[aspect+'.mp4']['sha256']}
            files=[ROOT/'edit/design.py',ROOT/'edit/render.py',ROOT/'captures/receipt.json',
                   ROOT/'previews'/(aspect+'.mp4'),ROOT/'previews'/(aspect+'.jpg')]
            if unit!='edit':
                files.extend(x for x in (ROOT/unit).rglob('*') if x.is_file() and '__pycache__' not in x.parts)
            base['files']={str(f.relative_to(ROOT)):digest(f) for f in sorted(files)}
            record['assets'].append(base)
    (ROOT/'records/render.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':receipt(Path(sys.argv[1]))
