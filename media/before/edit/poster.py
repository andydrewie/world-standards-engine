"""Compose the separate press key art over the custom gold-nib take."""
from design import *
import sys
folder=Path(sys.argv[1])
for p,aspect in enumerate(['landscape','portrait']):
 im=Image.open(folder/f'cover{p}.png').convert('RGB')
 w,h=im.size
 mask=Image.new('L',(w if not p else 1,h if p else 1))
 for i in range(max(mask.size)):
  r=i/max(mask.size)
  opacity=(1-ease((r-.241)/.295)) if p else 1-ease((r-.357)/.275)
  mask.putpixel((0,i) if p else (i,0),round(246*opacity))
 im.paste(DARK,mask=mask.resize((w,h)))
 d=ImageDraw.Draw(im)
 x=72 if p else 100
 y=185 if p else 254
 d.line([(x,y-74),(x+(150 if p else 155),y-74)],GOLD,7)
 d.text((x,y),'WORLD  STANDARDS  ENGINE',GOLD,font=font(44),anchor='ls')
 f=font(138 if p else 142,'NotoSerif-Bold')
 for i,(line,ink) in enumerate([('Before you',WHITE),('say yes',GOLD)]):
  d.text((x-5,y+(1+i)*(173 if p else 181)+36),line,ink,font=f,anchor='ls')
 im.save((Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'posters')/f'{aspect}.jpg',quality=94,subsampling=0,optimize=True)
