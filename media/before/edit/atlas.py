from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import struct
base=Path(__file__).resolve().parents[1]/'fonts'
font=ImageFont.truetype(base/'NotoSans-Bold.ttf',140)
with (base/'atlas.bin').open('wb') as f:
    for n in range(256):f.write(struct.pack('d',(font.getlength(chr(n))+3)/100 if 32<=n<127 else 0))
    for i in range(128):
        im=Image.new('L',(192,160))
        if i>32:ImageDraw.Draw(im).text((10,128),chr(i),255,font,anchor='ls')
        f.write(im.tobytes())
