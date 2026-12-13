"""A ten-day ruler follows the water test and its extension."""
from PIL import ImageDraw, Image
from design import WHITE, DARK, GOLD, ease


def ruler(im,t,zh,face):
    first = 16.40 <= t < 19
    if not first and not 39.8 <= t < 42.04:
        return
    w,h=im.size
    tall=h>w
    start, end = (16.4,19) if first else (39.8,42.04)
    phase=t-start
    # Same scale and test location on both visits. The extra six days
    # become visible only when the extension enters the review.
    alpha=ease(phase/.18)*ease((end-t)/.16)
    rw=round(w*(.91 if tall else (.635 if first else .365)))
    rh=148 if tall else 129
    plate=Image.new("RGBA",(rw,rh))
    d=ImageDraw.Draw(plate)
    d.rounded_rectangle((1,1,rw-2,rh-2),18,fill=(5,27,29,255),outline=(237,192,123,219),width=2)
    inset=round((.13 if rw<750 else .115)*rw)
    left,right=inset,rw-inset
    def day(n):
        return round(left+(right-left)*n/10)
    y=round(rh*.412)
    # Equal edges on either side of the diamond, even when scaled for phones.
    stroke=9
    d.line((left,y,right,y),fill='#587472',width=stroke)
    for i in range(11):
        d.line((day(i),y-9,day(i),y+9),fill='#88a39c',width=3)
    axis=GOLD if first else '#63dfbd'
    d.line((day(0),y,day((4 if first else 10)*ease((phase-.15)/.61)),y),fill=axis,width=stroke)
    for i in (0,4,10):
        if i==10 and first:
            continue
        x=day(i)
        if i==4:
            d.polygon([(x,y-16),(x+16,y),(x,y+16),(x-16,y)],fill=WHITE,outline=DARK,width=2)
        else:
            d.ellipse((x-11,y-11,x+11,y+11),fill=GOLD if i==0 else axis,outline=DARK,width=2)
        words=({0:'1 月 31 日',4:'2 月 4 日',10:'2 月 10 日'} if zh else {0:'31 JAN',4:'4 FEB',10:'10 FEB'})
        label=words[i].replace(" ","") if zh else words[i]
        d.text((x,rh*.729),label,fill=WHITE,font=face(41 if tall else 36),anchor='mm')
    if first:
        d.text((day(8.5),rh*.729),'+4 天' if zh else '+4 DAYS',fill=GOLD,font=face(41 if tall else 35),anchor='mm')
    if alpha<1:
        plate.putalpha(plate.getchannel('A').point(lambda a:a*alpha))
    pos=round(h*(.797 if tall else .824))-rh//2
    x=(w-rw)//2
    if not first and not tall:
        x, pos = w - rw - round(.05*w), 24
    im.paste(plate,(x,pos),plate)
