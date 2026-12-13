"""Paratext. Places and deadlines stay on the scene they describe."""
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
WHITE='#fff6de'
GOLD='#ffbf79'
DARK='#06181b'
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
@lru_cache(260)
def font(px,face='NotoSans-Bold'):
 return ImageFont.truetype(ROOT/'fonts'/(face+'.ttf'),px)
@lru_cache(4)
def gradient(w,h):
 m=Image.new('L',(1,h))
 for y in range(h):m.putpixel((0,y),round(246*(1-ease((y/h-.41)/.59))))
 return m.resize((w,h))
def overlay(im,t):
 w,h=im.size;P=h>w;k=min(w,h)/1080
 def line(s,x,y,size,col=WHITE,limit=.90,face='NotoSans-Bold',anchor='lm'):
  f=font(round(size*k),face)
  if f.getlength(s)>w*limit:f=font(max(1,int(size*k*w*limit/f.getlength(s))),face)
  ImageDraw.Draw(im).text((round(w*x),round(h*y)),s,col,font=f,anchor=anchor)
 def title(start,end,a,b='',lift=0):
  if not start<=t<end:return
  progress=ease((t-start)/.33)
  hh=int(h*((.265 if P else .209) if b else (.158 if P else .132)))
  im.paste(DARK,(0,0,w,hh),gradient(w,hh))
  x=.057-(1-progress)*.01
  if b:
   line(a,x,.065 if P else .043,46 if P else 40,GOLD)
   line(b,x,(.129 if P else .102)+.018*(1-progress)-lift,71 if P else 64,WHITE,.89,'NotoSerif-Bold')
  else:line(a,x,.076 if P else .057,49 if P else 43)
 if t<2.5:
  title(0,2.5,'LINE-07     /     SIMULATION')
 elif t<7.6:
  if 3.64<=t<6.45:title(3.64,6.45,'TAIWAN     /     LINE-07')
 elif t<12.2:
  title(7.6,9.23,'MATERIALS     /     PROCESS')
  title(9.23,10.6,'POWER     /     PEOPLE')
  title(10.6,12.2,'OVERSEAS DELIVERY')
 elif t<16.4:
  title(12.2,14.23,'LINE-07     /     BUYER CONSENT')
  title(14.23,16.4,'PROCESS REVISION','No consent on file for C.')
 elif t<19:
  title(16.4,19,'WATER RECOVERY     /     31 JAN DEADLINE','4 Feb test needs an extension.')
 elif t<24.5:
  title(19,21.57,'LINE-07     /     TWD MILLIONS','Upper cost estimate')
  title(21.57,24.5,'UPPER ESTIMATE     /     TWD MILLIONS','Lower cost. Same gap.')
 elif t<31.5:
  title(24.5,28.52,'XBRL     /     REPORTED FACT','Entity. Date. Currency.')
  title(28.52,31.5,'PLANNING ASSUMPTION','Cost limit. Funding is separate.')
 elif t<39.8:
  title(31.5,35.88,'LEAN     /     MODELED RULES','Eligibility before cost and speed.')
  title(35.88,37.21,'14 DEC     /     NEW BUYER RECORD')
  title(37.21,39.8,'REV C ACCEPTED     /     MODELED CHECKS','Only the partner qualifies.')
 elif t<48.4:
  title(39.8,42.04,'20 DEC     /     WATER RECOVERY','Extension to 10 Feb')
  title(42.04,45.95,'4 FEB TEST     /     EVIDENCE WITHDRAWN','Recheck water. Consent holds.')
  title(45.95,48.4,'LINE-07     /     REVIEW HISTORY','14 Dec review preserved.')
 elif t<55:
  title(48.4,52.58,'LINE-07     /     NO ELIGIBLE PLAN','Hold for deadline evidence.')
  title(52.58,55,'AUTHORITY STAYS WITH PEOPLE')
 else:
  a=ease((t-55.32)/.59)
  line('World Standards Engine',.5,.473+.015*(1-a),90,WHITE,.893,'NotoSerif-Bold','mm')
  if t>55.53:
   b=ease((t-55.53)/.55)
   if P:
    line('Before you commit,',.5,.565+.015*(1-b),66,GOLD,.88,'NotoSans-Regular','mm')
    line('know what must be true.',.5,.613+.015*(1-b),66,GOLD,.88,'NotoSans-Regular','mm')
   else:line('Before you commit, know what must be true.',.5,.605+.014*(1-b),56,GOLD,.88,'NotoSans-Regular','mm')
 return im
