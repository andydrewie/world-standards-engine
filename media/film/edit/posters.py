"""Key art from the filmed comparison at 16.6s, before editorial type."""
from pathlib import Path
from PIL import Image
from io import BytesIO
import subprocess as sp,sys
from design import ROOT,INK,COPPER,WHITE,words,tag,logo,rule,GOLD
from render import SIZES,FF
for key,size in SIZES.items():
    src=Path(sys.argv[1])/('box-'+key+'.mp4')
    png=sp.check_output(FF+['-ss','11.6','-i',src,'-frames:v','1','-s',f'{size[0]}x{size[1]}',
                             '-vcodec','png','-f','image2pipe','-'])
    im=Image.open(BytesIO(png)).convert('RGB')
    P=key=='portrait'
    x,y=(73,97) if P else (90,115)
    logo(im,x,y,72)
    words(im,(x+96,y+34),'World Standards Engine',39 if P else 36,INK,anchor='lm')
    rule(im,[(x,y+125),(x+205,y+125)],COPPER,7)
    if P:
        words(im,(x,277),'A2 passed testing.',91,COPPER,'Serif-Bold',limit=925)
        words(im,(x,408),'Consent names A1.',91,INK,'Serif-Bold',limit=925)
        tag(im,74,1393,'Get written consent for A2.',WHITE,INK,57)
        words(im,(80,1582),'ONE CHANGE    /    FICTIONAL ORDER',39,INK)
    else:
        words(im,(x,329),'A2 passed\ntesting.',103,COPPER,'Serif-Bold',spacing=10)
        words(im,(x,590),'Consent\nnames A1.',103,INK,'Serif-Bold',spacing=10)
        tag(im,x,865,'Get written consent for A2.',WHITE,INK,42)
        words(im,(1324,918),'ONE CHANGE   /   FICTIONAL ORDER',34,INK,'Sans-Bold','mt')
    im.save(ROOT/'posters'/(key+'.jpg'),quality=95,subsampling=0)
