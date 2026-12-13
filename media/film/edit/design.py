"""Frontal editorial artwork. Region coordinates come from the captured DOM, never retyped UI."""
from functools import lru_cache
from pathlib import Path
from math import sin,cos,pi
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont

ROOT=Path(__file__).resolve().parents[1]
FRAMES=json.loads((ROOT/'captures/receipt.json').read_text())
CASES=FRAMES['scenarios']
INK='#103d37'
CHARCOAL='#163430'
PALE='#edf3e9'
GOLD='#ffce83'
SEA='#006556'
COPPER='#af491c'
WHITE='#fffdf7'
ORANGE='#df7740'
WHEAT='#f7ead5'

def ease(t):
    s=min(1.,max(0.,t))
    return s*s*(3-2*s)

@lru_cache(256)
def font(size,style):
    return ImageFont.truetype(ROOT/'fonts'/('Noto'+style+'.ttf'),int(size))

def words(im,xy,content,size,fill=INK,style='Sans-Bold',anchor='lt',limit=None,spacing=0):
    d=ImageDraw.Draw(im)
    x,y=xy
    if limit:
        while max(d.textlength(line,font=font(size,style)) for line in content.split('\n'))>limit:
            size-=1
    for i,line in enumerate(content.split('\n')):
        d.text((x,y+(size+spacing)*i),line,font=font(size,style),fill=fill,anchor=anchor)
    return size

def rule(im,points,c,w=3):
    ImageDraw.Draw(im).line(points,fill=c,width=w,joint='curve')

def logo(im,x,y,s=76,dark=False):
    fg,bg=(INK,WHITE) if dark else (WHITE,INK)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x,y,x+s,y+s),int(s*.3),bg)
    for n,h in enumerate([.31,.54,.43]):
        left=x+s*(.215+.22*n)
        d.rounded_rectangle((left,y+s*(.76-h),left+s*.128,y+s*.76),1,('#f19a55' if dark else GOLD) if n==1 else fg)

def tag(im,x,y,copy,col=INK,fill=WHITE,size=28):
    d=ImageDraw.Draw(im)
    tw=d.textlength(copy,font=font(size,'Sans-Bold'))
    d.rounded_rectangle((x,y,x+tw+size*1.5,y+size*1.84),size*.3,fill)
    words(im,(x+size*.75,y+size*.91),copy,size,col,anchor='lm')

@lru_cache(4)
def bg(P,dark):
    w,h=(1080,1920) if P else (1920,1080)
    w+=200
    # Fibrous board with daylight through a baffle, aligned with the product key.
    u,v=np.meshgrid(np.arange(w,dtype='f')/w,np.arange(h,dtype='f')/h)
    r=np.sqrt(.4*(u-.25)**2+.5*(v-.31)**2)
    shade=np.exp(-(((u+v*.58)-1.19)/.115)**2)*.86 + np.exp(-(((u+v*.58)-.98)/.035)**2)*.2
    shade+=.44*np.exp(-(((u+v*.58)-1.40)/.038)**2)
    grain=np.random.default_rng(330).normal(0,1.45,(h,w)).astype('f')
    if dark:
        a=np.stack([18+7*(1-r),80-42*r,71-35*r],2)
        a+=grain[:,:,None]-(shade*16)[:,:,None]
    else:
        a=np.stack([255-17*r,252-20*r,240-22*r],2)+grain[:,:,None]
        a-=(shade*24)[:,:,None]*np.array([.98,.88,.7],dtype='f')
    return Image.fromarray(a.clip(0,255).astype('uint8'))

def daylight(t,P,dark):
    # Slide a soft pool of window light behind a fixed, legible page.
    start=round(100+96*sin(.2*t))
    w,h=(1080,1920) if P else (1920,1080)
    return bg(P,dark).crop((start,0,w+start,h))

@lru_cache(60)
def casting(w,h,r):
    m=Image.new('L',(w+174,h+174))
    ImageDraw.Draw(m).rounded_rectangle((87,87,w+86,h+86),radius=r,fill=70)
    return m.filter(ImageFilter.GaussianBlur(26))

def mount(base,card,x,y,r=32):
    w,h=card.size
    x,y=round(x),round(y)
    base.paste('#152e2b',(x-77,y-62,x+w+97,y+h+112),casting(w,h,r))
    if card.mode=='RGBA':
        base.paste(card,(x,y),card)
    else:
        base.paste(card,(x,y))

def round_card(card,r=34):
    mask=Image.new('L',card.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,card.width-1,card.height-1),r,fill=255)
    card.putalpha(mask)
    return card

@lru_cache(12)
def capture(key,width):
    record=next(x for x in FRAMES['captures'] if x['lang']=='en' and x['width']==width and x['branch']==key)
    f=ROOT/'captures'/record['image']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==record['sha256']
    img=Image.open(f).convert('RGB')
    return img,record['regions']

@lru_cache(36)
def crop(key,width,top,bottom,left,right,pad=0):
    image,r=capture(key,width)
    return image.crop((r[left][0]-pad,r[top][1]-pad,r[right][2]+pad,r[bottom][3]+pad))

def fit(img,w=None,h=None):
    scale=min((w or 99999)/img.width,(h or 99999)/img.height)
    return img.resize((round(img.width*scale),round(img.height*scale)),Image.Resampling.LANCZOS)

@lru_cache(4)
def reader(P,close):
    if close:
        area=crop('tested',390 if P else 1100,'grid','grid','grid','grid')
    else:
        area=crop('tested',390 if P else 1100,'question','grid','grid','grid',10)
    photo=fit(area,880 if P else (1650 if close else 1490),1200 if P else (594 if close else 675))
    space=26 if P else 25
    card=Image.new('RGB',(photo.width+2*space,photo.height+2*space),'#fffef9')
    card.paste(photo,(space,space))
    return round_card(card)

@lru_cache(4)
def action(P):
    app=fit(crop('tested',390,'call','call','call','call'),895 if P else 905)
    return round_card(app)

@lru_cache(4)
def branch(key,P):
    # Each unedited heading/reason stays next to its own actual count and strip.
    width=890 if P else 760
    card=Image.new('RGB',(width,449 if P else 468),WHITE)
    yes=key=='written'
    tint=SEA if yes else COPPER
    d=ImageDraw.Draw(card)
    cap='Written consent' if yes else 'Refusal'
    d.rounded_rectangle((36,30,83,77),12,tint)
    rule(card,[(46,53),(56,64),(73,43)] if yes else [(45,54),(74,54)],WHITE,6)
    words(card,(101,52),cap,37,tint,anchor='lm')
    panel=crop(key,390,'answer','reason','call','call')
    # Retain the pixels around both lines, including the white type on teal.
    grid=Image.new('RGB',(width,227),panel.getpixel((9,8)))
    panel=fit(panel,width,202)
    grid.paste(panel,((width-panel.width)//2,(227-panel.height)//2))
    card.paste(grid,(0,100))
    strip=fit(crop(key,390,'count','segments','count','count'),width-100,95 if P else 108)
    card.paste(strip,((width-strip.width)//2,335 if P else 344))
    return round_card(card)

@lru_cache(6)
def history(key,P):
    base=key=='base'
    width=904 if P else 795
    h=424 if P else 412
    card=Image.new('RGB',(width,h),WHITE)
    d=ImageDraw.Draw(card)
    tint=INK if base else COPPER
    d.rectangle((0,0,17,h),fill=tint)
    r=CASES[key]
    label='Original order' if base else 'Proposed change'
    words(card,(54,40),label,41,tint)
    words(card,(width-41,49),r['cutoff'],30,tint,'Sans-Regular','rt')
    words(card,(47,117),'A1' if base else 'A2',105,tint,'Serif-Bold')
    words(card,(254,132),'Prior consent',32,INK,'Sans-Regular')
    words(card,(254,184),'Covers A1' if base else 'Still covers A1',43,INK)
    rule(card,[(52,270),(width-44,270)],'#ddd9cf',3)
    image=fit(crop(key,390,'answer','answer','call','call'),width-100,69)
    d.rounded_rectangle((53,301,width-45,h-29),radius=14,fill=image.getpixel((4,3)))
    card.paste(image,((width-image.width)//2,(301+h-29-image.height)//2))
    return round_card(card)

def banner(im,P,title,dark=False,margin=None):
    L=margin or (69 if P else 115)
    y=82 if P else 54
    color=WHITE if dark else INK
    logo(im,L,y,63,dark)
    words(im,(L+87,y+30),title,32,color,'Sans-Bold','lm',limit=im.width-2*L-100)

def scene1(im,t,P):
    w,h=im.size
    if t<5:
        x=70 if P else 125
        y=137 if P else 361
        tab=round(127*ease((t-.08)/.64))
        rule(im,[(x,y),(x+tab,y)],GOLD,7)
        words(im,(x,y+45+round(25*(1-ease(t/.63)))),'Taiwan',94 if P else 113,WHITE,'Serif-Bold')
    elif t<9:
        x=68 if P else 110
        y=152 if P else 308
        tag(im,x,y,'FICTIONAL ORDER   /   TW-41',WHITE,INK,34 if P else 31)
        words(im,(x,y+111+round(28*(1-ease((t-5)/.47)))),'A phone box.' if P else 'A phone\nbox.',91 if P else 110,INK,'Serif-Bold')
    elif t<13:
        x=72 if P else 110
        y=136 if P else 95
        tag(im,x,y,'A2   /   Tests supported',WHITE,INK,47 if P else 40)
    else:
        x=79 if P else 114
        y=137 if P else 273
        if P:
            words(im,(x,y),'PROPOSED ADHESIVE',33,COPPER)
            words(im,(w-x,y),'A2',78,COPPER,'Serif-Bold','rt')
            rule(im,[(x,y+113),(w-x,y+113)],'#a99679',3)
            words(im,(x,y+180),'PRIOR CONSENT',33,INK)
            words(im,(w-x,y+155),'A1',78,INK,'Serif-Bold','rt')
        else:
            for n,(field,value,color) in enumerate([('PROPOSED ADHESIVE','A2',COPPER),('PRIOR CONSENT','A1',INK)]):
                words(im,(x,y+n*250),field,32,color)
                words(im,(x-4,y+57+n*250),value,119,color,'Serif-Bold')
            rule(im,[(x,y+202),(x+round(398*ease((t-13)/.55)),y+202)],'#ab9472',3)
    return im

def review(t,P):
    im=daylight(t,P,False)
    w,h=im.size
    close=t>=23.5
    app=reader(P,close)
    y=(295 if P else 135) if not close else (359 if P else 239)
    banner(im,P,'World Standards Engine' if not close else 'Ready for human review?')
    if close:
        words(im,(w//2,222 if P else 145),'One question stays open.',63 if P else 62,INK,'Serif-Bold','mt',w-88)
    else:
        date=CASES['tested']['cutoff']
        words(im,(w//2,196) if P else (1796,83),'Simulated evidence through '+date,
              36 if P else 34,SEA,'Sans-Bold','mt' if P else 'rm')
    shift=1-ease((t-(23.5 if close else 18))/.55)
    mount(im,app,(w-app.width)/2,y+shift*80)
    # Mark the affected condition only after the page is still.
    if close:
        progress=ease((t-24)/2.0)
        span=app.width-70
        y=y+app.height+25
        if P:y=min(y,1540)
        x=(w-span)/2
        rule(im,[(x,y),(x+span*progress,y)],COPPER,5)
    return im

def request(t,P):
    im=daylight(t,P,False)
    banner(im,P,'Next action   /   Account lead')
    x,y=(86,342) if P else (132,310)
    words(im,(x,y),'Keep A1.',110 if P else 104,INK,'Serif-Bold')
    words(im,(x,y+150),'Ask for A2\nin writing.',90 if P else 83,COPPER,'Serif-Bold',spacing=14)
    app=action(P)
    left,top=(92,805) if P else (881,191)
    mount(im,app,left+round(102*(1-ease((t-29)/.5))),top)
    rule(im,[(x,y-52),(x+round(230*ease((t-29)/.75)),y-52)],ORANGE,8)
    return im

def fork(t,P):
    im=daylight(t,P,True)
    w,h=im.size
    banner(im,P,'Ready for human review?',True)
    words(im,(w/2,198 if P else 124),'Two possible replies',74 if P else 68,WHITE,'Serif-Bold','mt')
    title='Old approval   ·   Open   ·   15 / 16'
    words(im,(w/2,314 if P else 219),title,39 if P else 36,GOLD,'Sans-Bold','mt')
    motion=ease((t-34)/.6)
    d=ImageDraw.Draw(im)
    if P:
        rule(im,[(w/2,384),(w/2,406),(60,406),(60,1259),(96,1259)],GOLD,4)
        rule(im,[(60,700),(94,700)],GOLD,4)
        coords=[(102,468),(102,1014)]
    else:
        rule(im,[(960,284),(960,310),(499,310),(499,360)],GOLD,4)
        rule(im,[(960,310),(1421,310),(1421,360)],GOLD,4)
        coords=[(119,367),(1041,367)]
    for i,key in enumerate(['refused','written']):
        img=branch(key,P)
        x,y=coords[i]
        y+=round(63*(1-motion))
        # Equality of both branches is visible from the first frame. Move only the emphasis.
        pulse=1 if 36.32<=t<39.94 and i==0 or 39.94<=t and i==1 else 0
        if pulse:
            d.rounded_rectangle((x-12,y-12,x+img.width+12,y+img.height+12),43,outline=GOLD,width=8)
        mount(im,img,x,y)
    return im

def compare(t,P):
    im=daylight(t,P,False)
    w,h=im.size
    banner(im,P,'Earlier reviews   /   Fictional dates')
    y=225 if P else 155
    words(im,(w/2,y),'What changed?',79 if P else 76,INK,'Serif-Bold','mt')
    for n,key in enumerate(('base','tested')):
        card=history(key,P)
        x,y=(88,401+n*490) if P else (115+895*n,322)
        mount(im,card,x,y+round(64*(1-ease((t-44-n*.14)/.6))))
    if t>=45.65:
        y=1398 if P else 780
        label='Box fiber share by weight'
        length=round((830 if P else 930)*ease((t-45.65)/.44))
        if length>0:rule(im,[(w*.5-length/2,y-25),(w*.5+length/2,y-25)],SEA,4)
        words(im,(w/2,y),label,53 if P else 49,SEA,'Sans-Bold','mt')
        words(im,(w/2,y+78 if P else y+64),'Still supported. Adhesive is excluded.',
              44 if P else 40,INK,'Sans-Regular','mt',limit=w-110)
    return im

def end(t,P):
    im=daylight(t,P,True)
    w,h=im.size
    d=ImageDraw.Draw(im)
    # Concentric hairlines recall the embossed contour pattern on the carton.
    for n in range(13):
        k=n*34
        x=(.22*w if P else .76*w)+30*sin(t*.61)
        y=(.85*h if P else .59*h)+31*cos(t*.5)
        d.rounded_rectangle((x-k,y-k,x+840+k,y+990+k),180+k,outline='#21584f',width=3)
    if t<54.5:
        x,y=(80,516) if P else (133,263)
        tag(im,x,y,'HUMAN REVIEW',INK,GOLD,32)
        words(im,(x,y+138),'Approval stays\nwith people.',106 if P else 138,WHITE,'Serif-Bold',spacing=19,limit=w-x*2)
        words(im,(x,y+(471 if P else 530)),'No production authorization.',49 if P else 48,GOLD,limit=w-x*2)
    else:
        mid=w/2
        s=154 if P else 121
        y=450 if P else 194
        logo(im,int(mid-s/2),y,s,True)
        words(im,(mid,y+s+61),'World Standards\nEngine' if P else 'World Standards Engine',99 if P else 108,WHITE,'Serif-Bold','mt',limit=w-104,spacing=15)
        y=994 if P else 570
        words(im,(mid,y),'Know what supports a decision\nand what would change it.',49 if P else 51,GOLD,'Sans-Regular','mt',limit=w-80,spacing=23)
        words(im,(mid,1360 if P else 794),'andydrewie.github.io/world-standards-engine/',36 if P else 33,WHITE,'Sans-Bold','mt',limit=w-80)
    return im

def frame(t,P,image=None):
    if t<18:return scene1(image,t,P)
    if t<29:return review(t,P)
    if t<34:return request(t,P)
    if t<44:return fork(t,P)
    if t<52:return compare(t,P)
    return end(t,P)
