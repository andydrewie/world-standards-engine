"""Rework the original foley. Continuous tension, a new evidence latch and the budget signature."""
from pathlib import Path
from tempfile import TemporaryDirectory
from mismatch import revise
from release import add_replies
from stamp import stamp
import sys

import numpy as np
from scipy import signal
from studio import Take, audio, band, clock, env, peak, rise, write, ZERO, RATE, TAU


take = Take(873219)
u = take.u


def resonance(t, f, pressure):
    gust = take.noise(t, 95, 9500)
    b, a = signal.iirpeak(f, 5, fs=RATE)
    ring = signal.lfilter(b, a, gust)
    return ring / peak(ring) * pressure


def stroke(start, duration, level, x, y, arch=1, glide=.2):
    """The nib flexes. Slower curves contribute a low rasp and a faster release."""
    t = clock(duration)
    w = t/duration
    pressure = (.45+.55*np.sin(np.pi*w)**arch)*env(t,.008,.014)
    speed = .39 + .61*(.5+.5*np.sin(TAU*(.47*w+glide)))**2
    texture = np.interp(w, np.linspace(0,1,27),u(.36,1,27))
    contact = take.noise(t, 1290, 6670)
    fiber = take.noise(t, 860, 2240)
    scrape = .43*contact + .36*fiber + resonance(t,u(1850,2850),.27)
    deflection = np.cumsum(850+speed*460+44*texture)/RATE
    squeak = np.sin(TAU*deflection)*np.exp(-17*t)
    rough = pressure*(.39+.61*texture)*speed
    y1 = (.74*scrape+.071*squeak)*rough
    pan = rise(t,duration)
    take.add(start,y1*(1-pan),level,x)
    take.add(start,y1*pan,level,y)


def tap(start, level, pan):
    t = clock(.135)
    wood = np.sin(TAU*t*319)+.38*np.sin(TAU*t*1321)
    impact = wood*.39*np.exp(-52*t)+take.noise(t,410,5400)*np.exp(-125*t)
    take.add(start, impact*env(t,.0007,.019), level, pan)


def hinge():
    # A truss under tension carries the sound across the change in revision.
    # Its high mode shifts to the opposite side before the break at 14.35.
    t = clock(2.45)
    pressure = env(t,.63,.74)
    motion = np.cumsum(160+24*np.sin(TAU*t*.43))/RATE
    rub = take.noise(t,111,1330)
    y = .55*rub + .16*np.sin(TAU*motion) + .07*np.sin(TAU*motion*1.69)
    take.add(11.56,y*pressure,.080,-.17)
    take.add(11.65,resonance(t,581,pressure),.034,.18)
    for i in range(13):
        q = clock(.21)
        r = np.exp(-34*q)*env(q,.0013,.05)
        ring = .50*np.sin(TAU*(332+i*6)*q) + take.noise(q, 490, 4850)
        take.add(11.92+.054*i**1.2,ring*r,.016+.009*np.sin(i*1.3),.31-i*.05)


def signature():
    # Nib artist's path. Contact at 50.00, upstroke before the final flourish.
    tap(50.00,.080,-.26)
    t = clock(1.95)
    paper = (.66*take.noise(t,480,3070)+.48*take.noise(t,1750,7400))*env(t,.07,.09)
    take.add(50.00,paper,.018,.04)
    for i,(start,end,v) in enumerate([
        (50.00,50.21,.21),(50.16,50.31,.14),(50.27,50.44,.29),(50.42,50.57,.21),
        (50.56,50.77,.31),(50.75,50.90,.18),(50.89,51.06,.22),(51.04,51.24,.32),
        (51.21,51.36,.16),(51.32,51.50,.20),(51.47,51.71,.29),(51.66,51.93,.23)
    ]):
        left = -.27+i*.041
        stroke(start,end-start,v,left,left+.04,1.5,.04 if i%2==0 else .32)
    tap(52.10,.059,-.21)
    stroke(52.10,.37,.286,-.22,.28,.65,-.015)
    t = clock(.63)
    take.add(52.44,take.noise(t,370,2900)*env(t,.17,.43),.039,.35)


def reinstate(start=46.85):
    """Fresh evidence seats. A short travel, solid latch and tuned brass return."""
    t = clock(.224)
    rub = .51*take.noise(t,340,1370) + .34*take.noise(t,1750,6240)
    take.add(start-.224,rub*env(t,.19,.025),.084,-.14)
    # The stop is low and the brass catch sounds above it, tuned to the next B chord.
    t = clock(.268)
    press = np.sin(TAU*246.94*t) + .42*np.sin(TAU*425.6*t)
    metal = take.noise(t,520,9640)*np.exp(-92*t)
    seat = .55*press*np.exp(-24*t) + 1.18*metal
    take.add(start,seat*env(t,.0007,.04),.169,-.08)
    t = clock(.52)
    latch = np.sin(TAU*987.77*t)*np.exp(-11*t)
    latch += .44*np.sin(TAU*1480*t)*np.exp(-15*t)
    latch += .18*np.sin(TAU*3247*t)*np.exp(-28*t)
    latch += .81*take.noise(t,1220,9000)*np.exp(-91*t)
    take.add(start+.034,latch*env(t,.001,.08),.062,.12)


def render(source, destination):
    bed, receipt = audio(source, 2, meter=False)
    if receipt['pcm_s16le_sha256'] != '3ffbb1fff81541df22773f1c8afc5793ba888326530fc646254f61a0a8f1661b':
        raise ValueError('Use the original Before You Say Yes foley stem')
    hinge()
    signature()
    reinstate()
    take.hall(width=.61, gain=.15)
    # Ease the earlier paper movement beneath the new mechanical cue.
    bed *= (1-.68*rise(ZERO-46.42,.19)*(1-rise(ZERO-47.31,.22)))[:,None]
    # Remove prior set-down and rolling sound through the signature.
    bed *= (1-rise(ZERO-49.89,.11)+rise(ZERO-53.66,.38))[:, None]
    for hit in (25.50,26.45,27.45,42.35):
        bed *= (1+.13*rise(ZERO-hit+.09,.07)*(1-rise(ZERO-hit-.045,.26)))[:,None]
    output = (bed + band(take.x,39,15500)) * env(ZERO,.004,.46)[:,None]
    with TemporaryDirectory() as directory:
        original = Path(directory)/"bed.flac"
        write(original, output, target=-28.5, ceiling=-7)
        refused = Path(directory)/"mismatch.flac"
        revise(original, refused)
        replies = Path(directory)/"replies.flac"
        add_replies(refused, replies)
        stamp(replies, destination)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: effects.py ORIGINAL_FOLEY.flac NEW_FOLEY.flac')
    render(Path(sys.argv[1]), Path(sys.argv[2]))
