"""The buyer's interlock trips. Use alarm(raw_camera_frame, t, zh) before titles."""
from functools import lru_cache
from math import exp
import numpy as np
from PIL import Image

def smooth(x):
    s=min(1.,max(0.,x))
    return s*s*(3-2*s)

@lru_cache(1)
def switch():
    # An eight-sided turned brass escutcheon, vermilion enamel insert,
    # and raised ivory cross. Geometry is signed distance in switch radii.
    y,x=np.mgrid[-310:311,-310:311].astype(np.float32)/246.
    face=np.zeros((*x.shape,4),np.uint8)
    def coat(distance,tone):
        inside=distance<=0
        face[inside,:3]=np.clip(tone[inside],0,255)
        face[inside,3]=255
    def octagon(x,y):
        return np.maximum(np.maximum(abs(x),abs(y)),.707107*(abs(x)+abs(y)))
    def tint(rgb,k):
        return np.array(rgb,np.float32)*k[...,None]
    def bevel(d,r,t,base,amount=.84):
        dy,dx=np.gradient(d)
        normal=(-.63*dx-.78*dy)/.004065
        band=np.clip((d-r+t)/t,0.,1.)
        return tint(base,1+amount*normal*band**.6) + tint([140,143,112],np.exp(-((d-r+t)/(.23*t))**2))
    # The contact shadow and lower plane stick out from under the rim.
    d=octagon(x-.013,y-.072)
    face[...,3]=(188*np.exp(-8*np.maximum(d-1.,0))).astype('uint8')
    coat(d-1.015,bevel(d,1.015,.06,[78,26,11]))
    d=octagon(x,y)
    coat(d-1.,bevel(d,1.,.088,[219,145,74]))
    coat(d-.896,bevel(d,.896,.045,[68,21,15]))
    b=bevel(d,.851,.072,[220,19,11],.63)
    b+=tint([37,43,25],np.exp(-2*((x+.21)**2+(y+.43)**2)))
    b+=tint([28,28,18],np.exp(-((y+.10*x+.52)/.12)**2))
    coat(d-.851,b)
    def cross(x,y):
        a=abs(x+y)*.707107
        b=abs(x-y)*.707107
        return np.maximum(np.minimum(a,b)-.134,np.maximum(a,b)-.643)
    d=cross(x-.015,y-.058)
    coat(d-.024,bevel(d,.024,.036,[124,19,9]))
    d=cross(x,y)
    coat(d,bevel(d,0,.046,[255,245,209],.37))
    return Image.fromarray(face)

@lru_cache(2)
def field(w,h):
    # Precompute the illumination in tabletop space. Keep the enamel labels
    # readable; drive the deeper reds mostly into the surrounding machine.
    tall=h>w
    nx,ny=w//6,h//6
    y,x=np.mgrid[0:ny,0:nx].astype(np.float32)
    x=(x+.5-nx*.5)/min(nx,ny)
    y=(y+.5-ny*.5)/min(nx,ny)
    r=np.sqrt(x*x+y*y)
    plate=np.exp(-((abs(x)-(.254 if tall else .337))/.237)**6-(y/(.210 if tall else .303))**6)
    core=np.exp(-13*r*r)
    rim=np.clip((r-.26)*1.9,0.,1.)
    return r,1-.82*plate,core,rim

def alarm(im,t,zh=False):
    if not 14.23<t<16.35:
        return im
    w,h=im.size
    tall=h>w
    age=t-14.23
    close=smooth((16.35-t)/.31)
    gain=smooth(age/.116)*close
    r,f,core,rim=field(w,h)
    # A single expanding front, then a steady interlock indicator.
    front=age*2.88
    edge=np.exp(-((r-front)/.26)**2)
    wash=np.clip(1.4+(front-r)*2.95,0.,1.)
    heat=.64+.36*exp(-max(0,age-.242)*2.93)
    opacity=gain*f*(heat*wash*(.39+.25*rim+.56*core)+.30*edge)
    mask=Image.fromarray(np.clip(255*opacity,0,255).astype('uint8')).resize((w,h),Image.Resampling.BILINEAR)
    # Crimson in shadows; gold remains visible in the specular highlights.
    red=im.point([int(199+56*k/255) for k in range(256)] +
                 [int(6+.345*k) for k in range(256)] +
                 [int(14+.18*k) for k in range(256)])
    out=Image.composite(red,im,mask)
    lift=smooth((age-.041)/.151)
    if lift>0:
        size=.168 if tall else .203
        diameter=round(size*min(w,h)*(1+.134*exp(-max(0,age-.154)*16))*(.77+.23*lift))
        # The contact turns toward the lens once as it latches.
        mark=switch().resize((max(1,round(diameter*(.12+.88*lift))),diameter), Image.Resampling.LANCZOS)
        place=((w-mark.width)//2,(h-mark.height)//2)
        alpha=mark.getchannel('A')
        if lift*close<1: alpha=alpha.point(lambda u:u*lift*close)
        out.paste(mark,place,alpha)
    return out


def release(im, t):
    """One advancing emerald reflection, from the check that actually changed."""
    buyer = 36.83 <= t < 38.88
    if not buyer and not 46.80 <= t < 48.37:
        return im
    w, h = im.size
    tall = h > w
    age = t - (36.83 if buyer else 46.80)
    # Track the raised check on each miniature as the wide camera pushes in.
    if buyer:
        track = smooth((t-37.22)/1.59)
        if tall:
            x, y, radius = .839+.011*track, .500-.054*track, .046
        else:
            x, y, radius = .761+.086*track, .498-.169*track, .061+.023*track
    else:
        track = smooth((t-46.87)/1.53)
        if tall:
            x, y, radius = .826+.004*track, .411-.001*track, .044
        else:
            x, y, radius = .708+.004*track, .322-.002*track, .049

    rows, cols = h//4, w//4
    scale = min(rows, cols)
    yy, xx = np.mgrid[0:rows,0:cols].astype(np.float32)
    dx = (xx+.5-x*cols)/scale
    dy = (yy+.5-y*rows)/scale
    distance = np.hypot(dx,dy)
    # Let light pass over the accepted row. In December's later review the
    # buyer remains supported and must not appear to change a second time.
    gain = smooth(age/.126) * smooth(((2.05 if buyer else 1.57)-age)/.5)
    width = .139 if buyer else .063
    path = np.exp(-((dy/width)**4))
    front = age*(2.15 if buyer else 1.8)
    wave = np.exp(-((distance-front)/.23)**2)
    ramp = np.clip(1.25+(front-distance)*4,0,1)
    heat = .41+.59*exp(-max(0,age-.29)*2.9)
    band = np.exp(-((distance-radius-.018)/.016)**2)
    rim = np.exp(-((distance-radius-.019-.21*smooth(age/.69))/.006)**2)
    corona = .54*band + .38*np.exp(-(distance/.20)**2)
    if buyer:
        edge = np.clip(np.maximum(abs(xx/cols-.5),abs(yy/rows-.5))*3-.62,0,1)
        light = (.28*edge+.38*path)*ramp + (.19+.25*path)*wave + corona
    else:
        light = path*(.42*ramp+.30*wave+corona)
    light *= gain*heat*np.clip((distance/radius-.62)*2.9,0,1)
    mint = im.point([int(2+.64*v) for v in range(256)]+
                    [int(222+.129*v) for v in range(256)]+
                    [int(122+.47*v) for v in range(256)])
    def mask(values):
        return Image.fromarray(np.clip(255*values,0,255).astype('uint8')).resize((w,h),Image.Resampling.BILINEAR)
    out = Image.composite(mint,im,mask(light))
    if age < .69:
        out.paste((170,255,206),(0,0,w,h),mask(rim*gain*smooth((.69-age)/.4)*(.85 if buyer else .63*path)))
    return out
