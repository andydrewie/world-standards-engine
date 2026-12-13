"""Short, silent editorial tests, for selecting the entrance before rendering the masters."""
from pathlib import Path
import subprocess as sp
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
dst=root/'previews'
def grab(path):
    data=sp.check_output(['ffmpeg','-loglevel','error','-i',path,'-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(data,np.uint8).reshape((-1,360,640,3))
sea,box=map(grab,sys.argv[1:3])
def label(im,tag,title,x,y,bright):
    d=ImageDraw.Draw(im)
    for off,s,word,font in [(0,12,tag,'Sans'),(22,24,title,'Serif')]:
        d.multiline_text((x,y+off),word,font=ImageFont.truetype(root/'fonts'/('Noto'+font+'-Bold.ttf'),s),
                         fill=('#ffe7bc' if off==0 else 'white') if bright else ('#993d0b' if off==0 else '#103d37'),spacing=5)
shots={
 'seam':[(box,135,65,'FICTIONAL ORDER','One small\nchange.',False),(box,300,85,'PROPOSAL  /  A2','Approved\nfor A1.',False),(box,15,120,'PHONE PACKAGING','Which detail\nmatters?',False)],
 'island':[(sea,0,150,'','Taiwan',True),(box,0,120,'FICTIONAL ORDER','A phone box.',False)],
 'yesterday':[(box,260,130,'PRIOR CONSENT','Still A1.',False),(box,0,80,'FICTIONAL ORDER','The box looks\nthe same.',False),(box,307,60,'PROPOSED CHANGE','The adhesive\nhas changed.',False)]}
sheet=Image.new('RGB',(960,540))
for row,(name,recipe) in enumerate(shots.items()):
    p=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','640x360','-r','30','-i','-','-c:v','libx264','-crf','24','-threads','2','-pix_fmt','yuv420p',dst/(name+'.mp4')],stdin=sp.PIPE)
    count=0
    for seq,start,n,k,title,dark in recipe:
        for frame in seq[start:start+n]:
            im=Image.fromarray(frame)
            label(im,k,title,35,135,dark)
            p.stdin.write(im.tobytes())
            if count in (38,134,235):
                sheet.paste(im.resize((320,180)),((38,134,235).index(count)*320,row*180))
            count+=1
    assert count==270
    p.stdin.close()
    assert p.wait()==0
sheet.save(dst/'treatments.jpg',quality=92)
