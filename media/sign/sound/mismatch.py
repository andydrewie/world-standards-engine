"""Give the B/C split a pitched rejection without changing the rest of the stem."""
import subprocess
import numpy as np
from studio import env, clock, N, RATE, TAU, ZERO, rise, audio

def cue():
    out=np.zeros((N,2))
    def add(start,x,gain,pan=0):
        i=round(start*RATE)
        out[i:i+len(x)]+=gain*x[:,None]*np.array([1-pan,1+pan])
    # The two drawings travel in from opposite sides. Two servo pitches
    # converge and stall a semitone apart. A detent catches at 13.43 s.
    t=clock(.94)
    for pan,hz in [(-.27,464),(.27,493.88)]:
        sweep=rise(t,.92)
        phase=TAU*np.cumsum(hz*(.31+.69*sweep))/RATE
        motor=np.sin(phase)+.32*np.sin(phase*2)+.15*np.sin(phase*3)
        add(12.51,motor*env(t,.81,.046),.043,pan)
    for i,event in enumerate([13.35,13.61,13.811,13.96,14.066,14.141]):
        t=clock(.17)
        f=620+96*i
        ring=np.sin(TAU*t*f)+.4*np.sin(TAU*t*2.81*f)+.22*np.sin(TAU*t*3.9*f)
        add(event,ring*np.exp(-57*t)*env(t,.0005,.04),.10+i*.015,.12*(-1)**i)
    # A dry impact, then the lower stop rebounds. No wash over dialogue.
    t=clock(.36)
    for s,g in [(13.43,.113),(14.19,.167)]:
        phase=TAU*np.cumsum(100+271*np.exp(-68*t))/RATE
        add(s,(np.sin(phase)+.33*np.sin(phase*2.3))*env(t,.001,.12)*np.exp(-22*t),g)
    # Two short opposed tones occupy the gap between phrases in both reads.
    for start,dur,f,level in [(14.234,.142,493.88,.209),(14.40,.234,293.66,.225)]:
        t=clock(dur)
        bend=f*(1+.027*np.exp(-t*155)-.053*rise(t-.079,.092))
        p=TAU*np.cumsum(bend)/RATE
        wave=np.sin(p)+.32*np.sin(2*p+.12)+.19*np.sin(3*p)+.11*np.sin(5*p)
        body=np.tanh(2.25*wave+.55*np.sin(p*1.101))*(.80+.20*np.sin(2*np.pi*t*39))+.25*np.sin(.5*p)+.16*np.sin(2.08*p)
        note=env(t,.004,.04)*body*np.exp(-2.9*t)
        add(start,note,level)
        add(start+.042,note,level*.095,-.43)
        add(start+.084,note,level*.064,.48)
    return out


def revise(original, destination):
    bed, _ = audio(original, 2, meter=False)
    # Remove 21 dB of the broad scraping sound as the records draw together.
    fade = rise(ZERO - 12.38, .33) * (1 - rise(ZERO - 15.2, .47))
    signal = bed * (1 - .91 * fade[:, None]) + cue()
    if np.max(np.abs(signal)) >= .999:
        raise ValueError("Foley overload")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "s16le",
                    "-ar", str(RATE), "-ac", "2", "-i", "-", "-compression_level", "8",
                    str(destination)], input=np.rint(signal * 32768).astype("<i2").tobytes(), check=True)
