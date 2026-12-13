#!/usr/bin/env python3
"""Fold • original score and tactile effects. No samples or network inputs."""
from pathlib import Path
import json
import re
import subprocess
import sys
import numpy as np
from scipy import signal
from scipy.io.wavfile import write

SR, SEC = 48000, 60
N = SR * SEC
BEAT = 60 / 96
PI = np.pi
rng = np.random.default_rng(1491625)
destination = Path(sys.argv[1] if len(sys.argv) > 1 else 'stems')
destination.mkdir(exist_ok=True, parents=True)
music = np.zeros((N, 2))
effects = np.zeros_like(music)


def axis(seconds):
    return np.arange(round(seconds * SR)) / SR


def ease(x):
    u = np.clip(x, 0, 1)
    return u*u*(3-2*u)


def amp(db):
    return 10 ** (db / 20)


def band(y, lo, hi):
    filt = signal.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos')
    return signal.sosfilt(filt, y)


def grain(t, lo, hi):
    filtered = band(rng.normal(size=len(t)), lo, hi)
    return filtered / filtered.std()


def pan(bus, at, y, pos=0):
    start = round(at * SR)
    count = min(len(y), N - start)
    p = (1 + pos) * PI / 4
    bus[start:start+count, 0] += np.cos(p) * y[:count]
    bus[start:start+count, 1] += np.sin(p) * y[:count]


def hz(note):
    return 440. * 2 ** ((note - 69) / 12)


def felt(at, key, length, gain=1, pos=0):
    """Struck strings. Octave-dependent stiffness, double course, felt and damper."""
    t = axis(length+.3)
    f = hz(key)
    stiffness = .00013 + max(0, key-55)*.000009
    y = np.zeros_like(t)
    decay = np.clip(1.28 - (key-50)*.019, .56, 1.46)
    velocity = .96 + .1 * rng.random()
    for part, a in enumerate((.94,.45,.31,.138,.12,.087,.019,.032,.021),1):
        pitch = part * f * (1+stiffness*(part*part-1))**.5
        angle = 2*PI*pitch*t
        length_s = decay / (1+.19*(part-1))
        phase = rng.uniform(-1.15,1.15)
        vib = np.sin(angle + phase) + .59*np.sin(angle*1.00175 - phase)
        envelope = .56*np.exp(-t/length_s) + .44*np.exp(-t*part*4.8)
        y += a * (velocity**(part/3) * (.88+.24*np.cos(part*key*.133))) * vib * envelope
    y *= (1-np.exp(-t/.007)) * (1-.83*ease((t-length)/.17))
    y += .32 * grain(t,170,1210) * np.exp(-52*t)
    y += .061 * np.sin(2*PI*(key*11+110)*t) * np.exp(-34*t)
    y += .025 * grain(t,280,830) * np.exp(-62*np.abs(t-length))
    pan(music, at, .42*gain*y*ease(t/.003)*ease((t[-1]-t)/.14),pos)


def bar(at, key, gain, pos):
    """Felt beater on a tuned bar, with an adjacent glass plate sharing its pitch."""
    f = hz(key)
    t = axis(2.08)
    y = sum(v*np.sin(2*PI*f*k*t)*np.exp(-r*t) for v,k,r in
            [(1.,1,3.8),(.21,2.008,10),(.27,3.993,17),(.097,8.73,38)])
    y += .22 * grain(t,240,1710)*np.exp(-t/.018)
    y *= ease(t/.004)*ease((2.08-t)/.32)
    pan(music, at, .64*y*gain, pos)
    glass = np.sin((2*PI*f*1.0017)*t) + .07*np.sin(2*PI*f*2.739*t)
    pan(music, at+.012, .15*gain*glass*ease(t/.042)*np.exp(-1.9*t)*ease((2-t)/.4),-pos)


def bow(at, key, length, gain):
    """Softly moving body under the bars, faded before each chord change."""
    t = axis(length)
    for ratio,pos in [(.998,-.68),(1.002,.68)]:
        phase = 2*PI*hz(key)*ratio*t + .114*np.sin(2*PI*4*t) + 2.3*rng.random()
        shape = np.sin(phase)+.36*np.sin(2*phase)+.17*np.sin(3*phase)+.08*np.sin(4*phase)
        env = ease(t/.94) * ease((length-t)/.95)
        pan(music, at, .142*gain*shape*env, pos)


def wood(at, base, level, pos, bus=effects):
    t = axis(.35)
    body = sum(a*np.sin(2*PI*r*base*t)*np.exp(-d*t) for a,r,d in
               [(1.,1.,26),(.54,1.66,36),(.21,2.6,41),(.11,4.11,77)])
    surface = grain(t,380,2840)*np.exp(-102*t)
    y = (body+.44*surface)*ease(t/.0015)*ease((.35-t)/.15)
    pan(bus, at, y*level, pos)


def compose():
    # 24 bars. The four-note signature falls a third, steps down, then opens up.
    # Root, inside voice, upper guide tone, response, attack level.
    harmony = [
        (38,54,61,57,.94), (38,52,57,61,.5),
        (35,50,57,54,.83), (43,54,59,57,.74),
        (33,52,59,57,.75), (40,50,57,59,.57),
        (43,50,59,54,.6),  (42,50,57,52,.92),
        (43,50,59,57,.69), (35,54,57,62,.7),
        (33,52,59,57,.79), (38,52,57,54,.72),
        (43,50,57,59,.64), (40,50,55,59,.75),
        (35,50,57,54,.82), (33,52,57,62,.64),
        (43,50,59,52,.77), (42,50,57,54,.61),
        (40,50,59,55,.84), (33,52,57,62,.78),
        (38,52,57,54,.8),  (43,50,59,54,.74),
        (38,54,61,57,.93), (38,54,57,62,.7),
    ]
    for i,(root,mid,top,reply,v) in enumerate(harmony):
        a = .08+i*4*BEAT
        if i != 1:
            felt(a,root,2.18,v,-.06)
        if i not in (1,6,12,15,23):
            felt(a+.045,mid,2.03,v*.52,-.25)
        felt(a+.081,top,2.1,v*.37,.21)
        if i != 23:
            bow(a-.06,mid,2.92,v)
        if i in (1,4,5,9,12,14,17,19,21,22):
            felt(a+1.53*BEAT, reply, 1.2, .37, .28)
        if i in (2,3,7,8,10,11,13,16,18,19,20):
            # A quiet broken-chord pattern suggests the repetitions of a workshop.
            felt(a+BEAT*1.48, root+12, 1.12, .30,-.34)
            felt(a+BEAT*2.02, reply,.8,.45,.24)
            felt(a+BEAT*3.04, top,.52,.29,-.11)
            bar(a+BEAT*3.52, reply+12,.18,-.30)
        if 7 <= i <= 20 and i not in (11,14,15):
            wood(a+.005,154,.061,-.05,music)
            wood(a+BEAT*1.001,237,.041,.33,music)
            wood(a+BEAT*2.54,201,.038,-.33,music)
    # Motif, answer and restatement. Onsets in quarter notes, overlaps under pedal.
    phrases = [
        (0,[(.04,69,.83), (1.48,66,.73), (2,64,.55), (4.04,71,.56), (6.53,69,.49)]),
        (8,[(0,66,.58),(1.01,62,.43),(3.46,64,.44),(4,66,.63),(6.50,64,.35)]),
        (16,[(0,61,.64), (1.5,64,.36),(2.04,69,.38)]),
        (20,[(.5,66,.34),(3.5,62,.36),(4,59,.52)]),
        (28,[(.1,69,.63), (1.46,66,.49), (2.01,64,.54), (4,71,.68), (6.04,69,.39)]),
        (36,[(.12,66,.55),(1.50,64,.48),(2,62,.48),(4.02,64,.52),(6.52,61,.42)]),
        (44,[(0,62,.59),(1.47,66,.43),(2.03,69,.46),(4.07,71,.52),(5.48,69,.34)]),
        (52,[(0,67,.49),(1.52,64,.51),(2.05,62,.54)]),
        (56,[(0,59,.57),(2.04,62,.41),(4,61,.48),(6.03,64,.44)]),
        (64,[(0,67,.57),(1.53,66,.4),(2.01,64,.52),(4.03,62,.61),(6.06,59,.34)]),
        (72,[(0,64,.54),(2.05,67,.53),(3.52,69,.46),(4,71,.61),(6,69,.34)]),
        (80,[(.04,66,.61),(1.55,64,.42),(2,62,.43),(4.05,59,.68)]),
        (88,[(0,69,.76),(1.48,66,.72),(2.02,64,.68),(4.04,62,.82)]),
    ]
    for start,events in phrases:
        for j,(beat,key,level) in enumerate(events):
            at = .08 + (start+beat)*BEAT
            if key >= 69:
                level *= .86
            if j in (0,3) or start == 88:
                bar(at,key,level,.24 if not j else -.28)
                felt(at+.022,key,1.57,level*.49,.13)
            else:
                felt(at,key,1.14,level,.16)
    # Softer final tucked-in tonic.
    felt(57.76,50,1.91,.49,-.20)
    felt(57.84,57,1.78,.40,.29)


def paper(at, length, level, pos):
    """A sliding surface with tiny intermittent paper fibre strikes."""
    t = axis(length)
    env = ease(t/(length*.31))*ease((length-t)/(length*.4))
    rr = np.interp(t,np.linspace(0,length,max(7,int(length*39))),rng.uniform(.39,1.0,max(7,int(length*39))))
    scuff = (grain(t,270,830) + .29*grain(t,1350,3750) + .09*grain(t,5500,9440)) * rr
    impulses = np.zeros_like(t)
    n = round(length*365)
    impulses[rng.integers(0,len(t),n)] = rng.normal(size=n)
    fibres = band(impulses,1440,4580)
    pan(effects,at,level*env*(.21*scuff+.089*fibres/fibres.std()),pos)


def card(at, level, pos):
    slide = rng.uniform(.09,.193)
    paper(at-slide,slide+.013,.69*level,pos)
    pitch = rng.uniform(174,289)
    wood(at,pitch,level*1.31,pos)
    wood(at+.023,pitch*2.17,level*.54,pos*.5)
    t = axis(.078)
    tap = .53*grain(t,720,4420) + .3*grain(t,5500,8800)
    pan(effects,at-.002,tap*level*ease(t/.0015)*np.exp(-96*t),pos)
    pan(effects,at+.019,.31*level*tap[::-1]*ease(t/.0015)*np.exp(-124*t),-pos)


def sounds():
    # Diffuse surf to ventilation as the scene moves indoors.
    t = axis(5.28)
    for p in (-.78,.78):
        flutter = .73+.17*np.sin(2*PI*.33*t+p)+.06*np.cos(2*PI*.76*t)
        swell = (grain(t,76,343)*.7+grain(t,440,1890)*.34+.08*grain(t,3890,6850))*flutter
        pan(effects,0,.134*swell*ease(t/.55)*ease((5.28-t)/.69),p)
    t = axis(13.5)
    env = ease(t/.66)*ease((13.5-t)/1.85)
    for p in (-.69,.69):
        fan = grain(t,108,486)*.047+.012*grain(t,900,2100)
        angle = 2*PI*73.4*t + .059*np.sin(2*PI*2.6*t+p)
        air = .062*np.sin(angle)+.032*np.sin(2*angle+p)+.012*np.sin(5*angle)
        pan(effects,4.44,(fan+air)*env*(.83+.12*np.cos(2*PI*.53*t+p)),p)
    # Box friction starts just after the cut and lands at the end of the lid motion.
    wood(5.15,157,.32,.2)
    paper(5.14,.55,.62,.27)
    paper(5.58,.64,.5,.02)
    paper(6.21,.14,.37,-.18)
    paper(8.45,.22,.52,-.34)
    wood(8.61,133,.76,-.33)
    wood(8.67,216,.23,-.32)
    # Soft metering motor and wet release at the sample, then a nozzle lift.
    t = axis(2.14)
    speed = np.sin(PI*t/2.14)**1.6
    phase = np.cumsum(2*PI*(78+51*speed)/SR)
    tone = .11*np.sin(phase)+.06*np.sin(phase*2.0)+.038*np.sin(phase*3.0)
    pan(effects,8.87,speed*(tone+.083*grain(t,485,860)+.019*grain(t,1810,3810)),.21)
    for tm,base in [(9.11,255),(10.77,318)]:
        t = axis(.115)
        wet = np.sin(2*PI*base*(t+6*t*t))*np.exp(-58*t)*ease(t/.004)
        pan(effects,tm,.17*wet,.3)
    wood(10.85,182,.24,.32)
    paper(10.81,.4,.26,.39)
    # Card cues, each tied to a cut or focal shift. No "success" tones.
    for tm,level,pos in [
        (13.15,.49,-.24),(17.94,.49,.09),(28.81,.47,-.28),
        (34.01,.38,0),(36.22,.30,-.32),(39.94,.30,.32),
        (44.01,.4,-.23),(44.29,.34,.22),(51.94,.33,0)
    ]:
        card(tm,level,pos)
    paper(54.23,.29,.091,-.12)


def room(bus, tail, level):
    """Independent diffuse returns, a few early reflections and a warm tail."""
    t = axis(tail)
    dry = bus.mean(axis=1)
    for channel in range(2):
        ir = (grain(t,115,3900)+.27*grain(t,2400,6460)*np.exp(-10*t))
        ir *= ease((t-.025)/.05)*np.exp(-6.91*t/tail)
        ir /= np.linalg.norm(ir)
        for delay,gain in [(.015,.28),(.023,.31),(.047,.2),(.066,.14)]:
            ir[round((delay+rng.uniform(-.003,.003))*SR)] += gain
        bus[:,channel] += level*signal.oaconvolve(dry,ir)[:N]


def write_stem(name,bus,gain_db):
    x = bus*amp(gain_db)
    assert np.max(np.abs(x))<1
    x = np.rint(x*32767).astype('<i2')
    path = destination/(name+'.wav')
    write(path,SR,x)
    measured = subprocess.run(['ffmpeg','-hide_banner','-i',str(path),'-af',
        'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],
        capture_output=True,text=True,check=True).stderr
    stats=json.loads(re.findall(r'\{[^{}]+\}',measured)[-1])
    print(name,{k:v for k,v in stats.items() if k.startswith("input")},flush=True)


if __name__ == '__main__':
    compose()
    sounds()
    room(music,2.37,.39)
    room(effects,.47,.26)
    curve = [
        (0,0),(4.3,0),(5.4,-1),(8.9,-1),(9.4,-3.2),(11.5,-2),(12.6,-4.2),
        (16.8,-4.2),(17.8,-1),(19.9,-1),(23.4,-2.3),(27.9,-2.3),(28.8,-4.8),
        (33.34,-4.8),(34,-2),(35.85,-2),(36.43,-4),(39.28,-4),(40,-2.4),
        (40.56,-3.4),(43.64,-3.4),(44.72,-1.7),(51.70,-1.7),(54.2,-2),
        (54.84,.3),(57.18,.3),(59,0),(60,0)
    ]
    t = axis(SEC)
    music *= amp(np.interp(t,*zip(*curve)))[:,None]
    music *= ease((SEC-t)/.71)[:,None]
    write_stem('music',music,-14.4)
    write_stem('foley',effects,-18.9)
