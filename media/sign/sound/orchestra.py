"""Original synthetic chamber ensemble. Notes use MIDI pitch numbers, times in seconds."""
from functools import lru_cache

import numpy as np
from studio import Take, hz, clock, env, rise, peak, RATE, TAU


@lru_cache(None)
def piano_string(note):
    # Hammer excites a slightly stiff, detuned choir of strings. Sympathetic
    # resonance beats more slowly in the bass than at the top of the keyboard.
    t = clock(3.62)
    f = hz(note)
    rng = np.random.default_rng(21314+note)
    freq = f*(1+.000015*(note-60))
    wave = np.zeros_like(t)
    for k in range(1, min(19, int(11500/f))+1):
        mode = k * freq * np.sqrt(1 + (.000059 + .000023*(freq/440)**2) * k**2)
        if mode > 15900:
            break
        position = abs(np.sin(k*np.pi*.149))
        gain = (.2+position)*k**-1.29
        if k == 1:
            gain *= 1.08
        damping = .71 + (f/550)**.73*.57 + k**1.40*.126
        q = t[:min(len(t),int(9*RATE/damping))]
        cycles = mode*TAU*q
        h = np.sin(cycles + rng.uniform(-.18,.18))
        h += .54*np.sin(cycles*1.00079+.19)
        if k < 6:
            h += .39*np.sin(cycles*.99914-.29)
        wave[:len(q)] += gain*h*np.exp(-damping*q)
    return wave / peak(wave)


@lru_cache(None)
def bow_table(note):
    # Spectral envelope of a bowed body. Blend two tables as bow pressure changes.
    k = np.arange(1, min(66, int(12900/hz(note))+1))
    f = k * hz(note)
    body = .65 + np.exp(-((f-302)/85)**2) + .91*np.exp(-((f-576)/128)**2)
    body += .59*np.exp(-((f-1090)/235)**2)+.94*np.exp(-((f-2410)/500)**2)
    base = body * k**-.93 * (.38+.62*np.abs(np.sin(k*2.67))**.45)
    modes = np.exp(1j*(.31*np.sin(k*.59)+.41*np.sin(k*1.12)-np.pi/2))
    result = []
    for cutoff in (750, 5200):
        fft = np.zeros(2049, dtype='complex128')
        fft[k] = base*modes/(1+(f/cutoff)**2)
        wav = np.fft.irfft(fft)
        result.append(np.r_[wav,wav[0]])
    return np.stack(result)/peak(result[1])


class Ensemble(Take):
    def piano(self, start, n, v, duration=2.1, pan=0):
        wave = piano_string(n)
        t = clock(min(duration,3.62))
        y = wave[:len(t)]*env(t,.003,min(.29,len(t)*.47/RATE))
        self.add(start,y,v,pan)
        # Felt impact and keybed, touch-dependent.
        t = clock(.084)
        felt = self.noise(t, 210, 3550)*np.exp(-58*t)
        bed = self.noise(t, 75, 530)*np.exp(-48*t)
        self.add(start,(felt+.55*bed)*env(t,.0007,.052),v*.35,pan)

    def wood(self, start, note, v, pan, length=.58):
        t = clock(length)
        p = TAU*hz(note)*t
        body = np.sin(p)*np.exp(-7*t)
        rail = .48*np.sin(p*3.97)*np.exp(-22*t)
        top = .18*np.sin(p*9.15)*np.exp(-68*t)
        tap = self.noise(t,1250,6250)*np.exp(-87*t)
        y = (body+rail+top+.36*tap)*env(t,.002,.083)
        self.add(start,y,v,pan)

    def pizz(self, start, note, v, pan, length=.41):
        t = clock(length)
        p = TAU*hz(note)*(t+.0014*(1-np.exp(-107*t)))
        y = np.sin(p)+.58*np.sin(2*p)*np.exp(-6*t)
        y += .34*np.sin(3.005*p)*np.exp(-9*t) + .16*np.sin(4*p)*np.exp(-13*t)
        y += .55*self.noise(t,350,3200)*np.exp(-65*t)
        self.add(start,y*env(t,.003,.165)*np.exp(-3.81*t),v,pan)

    def bow(self, start, note, v, pan, duration, onset=.37, release=.42, force=.64):
        t = clock(duration)
        amp = env(t,min(duration*.43,onset),min(duration*.63,release))
        jet = self.u(0,TAU)
        glide = self.u(-.013,.011)*np.exp(-t/.058)
        vib = np.sin(TAU*self.u(4.73,5.44)*t+jet)*self.u(.0021,.0044)*rise(t,.29)
        drift = .002*np.sin(TAU*self.u(.41,.91)*t+jet) + self.u(-.0019,.0019)
        ab = (np.cumsum(1+glide+vib+drift)*hz(note)/RATE + self.u(0,1)) % 1
        pos = ab*4096
        i = pos.astype(np.int32)
        frac = pos-i
        soft, bright = bow_table(note)
        x = soft[i]+frac*(soft[i+1]-soft[i])
        z = bright[i]+frac*(bright[i+1]-bright[i])
        pressure = .57+.39*amp+.071*np.sin(TAU*t*3.4+jet)
        rosin = self.noise(t,1700,7900)
        y = x+(z-x)*force*pressure + rosin*(.068+.46*np.exp(-74*t))
        self.add(start,y*amp,v,pan)

    def section(self, start, end, notes, volume, breath=.51, release=.51, weight=.64):
        for i,n in enumerate(notes):
            seat = [-.17,.26,-.52,.49,-.22,.31][i]
            for side in (-1,1):
                shift = self.u(-.024,.028)
                self.bow(start+shift,n,volume*(1 if i==0 else .7)/(1+.064*i),
                         seat+side*.19,end-start-shift,breath*self.u(.88,1.19),release,weight)

    def downbow(self, start, note, v, pan, length=.27):
        self.bow(start,note,v,pan,length,.020,.25,.84)
        self.bow(start+.008,note+12,v*.55,pan+.09,length*.81,.020,.19,.79)
        t = clock(.067)
        self.add(start,self.noise(t,920,3900)*env(t,.006,.057),.20*v,pan)

    def pulse(self, start, v, root=65, pan=0, length=.49):
        t = clock(length)
        x = TAU*root*(t+.029*(1-np.exp(-53*t)))
        drum = np.sin(x)+.42*np.sin(1.59*x)*np.exp(-8*t)+.33*np.sin(2.12*x)*np.exp(-8*t)
        head = self.noise(t,245,3340)*np.exp(-28*t)
        self.add(start,(drum+1.09*head)*env(t,.002,.11)*np.exp(-6*t),v,pan)

    def grain(self, start, v, pan, length=.125, rim=False):
        t = clock(length)
        seed = self.noise(t,4300,12300)
        grains = np.interp(t,np.linspace(0,length,21),self.u(.03,1,21)**2)
        snap = self.noise(t,1350,6600)*np.exp(-35*t) if rim else 0
        self.add(start,(seed*grains+snap)*env(t,.004 if rim else .028,.086),v,pan)

    def swell(self, t, volume, duration=.83):
        for side in (-1,1):
            q = clock(duration)
            y = self.noise(q,2500,10300)*rise(q,duration)**1.5
            self.add(t-duration,y*env(q,.084,.053),volume,side*.50)
            q = clock(1.09)
            y = self.noise(q,1800,12100)*np.exp(-5.1*q)
            self.add(t,y*env(q,.007,.12),volume,side*.43)
