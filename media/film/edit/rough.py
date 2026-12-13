"""Timed 360p animatic. Marker cards reserve space for the verified interface capture."""
from pathlib import Path
import sys, json, subprocess as sp
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
dest=root/'previews'
def font(size,style='Sans'):
    return ImageFont.truetype(root/'fonts'/('Noto'+style+'-Bold.ttf'),size)
def grab(path):
    video=sp.Popen(['ffmpeg','-loglevel','error','-i',path,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    while raw:=video.stdout.read(640*360*3):
        yield Image.frombytes('RGB',(640,360),raw)
    assert video.wait()==0
def clips():
    for clip in sys.argv[1:3]:yield from grab(clip)
first=clips()
plan=json.loads((root/'edit/plan.json').read_text())
out=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','640x360','-r','30','-i','-','-i',sys.argv[3],'-c:v','libx264','-crf','27','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',dest/'timing.mp4'],stdin=sp.PIPE)
ink='#103d37';gold='#f5cb92';white='#fff9eb'
for key,a,b,title,ids,scene in plan:
    for n in range(a,b):
        if n<540:
            im=next(first)
            d=ImageDraw.Draw(im)
            if key=='TW':
                d.text((41,145),'Taiwan',font=font(32,'Serif'),fill=white)
            if key=='BOX':
                d.text((37,125),'FICTIONAL ORDER  /  TW-41',font=font(13),fill=ink)
                d.text((36,158),'A phone box.',font=font(26,'Serif'),fill=ink)
            if key=='BEAD':
                d.rounded_rectangle((23,27,233,72),9,fill=ink)
                d.text((35,38),'A2 · Tests supported',font=font(17),fill=white)
            if key=='PAIR':
                d.multiline_text((35,120),'Proposed   A2\nApproved  A1',font=font(23),spacing=16,fill=ink)
        else:
            im=Image.new('RGB',(640,360),ink)
            d=ImageDraw.Draw(im)
            d.text((35,41),'ROUGH  /  '+key+'  ·  '+scene,font=font(14),fill=gold)
            d.text((35,103),title,font=font(25,'Serif'),fill=white)
            line={'REVIEW':'WSE · Old approval covers A1, not A2','COUNT':'15 of 16 · Old approval','REQUEST':'Account lead · Obtain consent for A2','FORK':'15/16   Refusal · Hold     |     16/16   Yes to human review','COMPARE':'Fiber calculation still holds · Consent needs review','HAND':'Production authorization remains separate','END':'Know what supports a decision and what would change it.'}[key]
            d.text((35,190),line,font=font(17),fill=white)
            d.rectangle((35,285,35+570*(n-a)/(b-a),287),fill=gold)
        out.stdin.write(im.tobytes())
out.stdin.close()
assert out.wait()==0
