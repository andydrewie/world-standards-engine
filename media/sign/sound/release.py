"""Two brushed metal notes reply to the refusal, reversing its pitch order."""
import subprocess

import numpy as np

from studio import N, RATE, TAU, audio, clock, env


def tine(hz, duration):
    """Rounded felt strike. Two subtly detuned modes shimmer over a soft octave."""
    t = clock(duration)
    p = TAU * hz * (t + .00010*(1-np.exp(-95*t)))
    key = (.65*np.sin(p) + .34*np.sin(1.0014*p+.027)) * np.exp(-4.65*t)
    body = .32*np.sin(.50*p) * np.exp(-6.80*t)
    shine = .21*np.sin(2.003*p+.21) * np.exp(-13*t)
    shine += .15*np.sin(3.027*p) * np.exp(-20*t)
    shine += .043*np.sin(5.18*p) * np.exp(-28*t)
    return (key+body+shine) * env(t,.008,.135)


def reply(bed, start, gain):
    # The old B4–D4 mismatch answers in D5–B5. A short overlap preserves
    # the interval, with no additional gesture over the following words.
    for dt, hz, v, ring, pan in [
        (0,587.33,1.17,.513,-.13),
        (.230,987.77,1,.641,.13),
    ]:
        x = tine(hz,ring)
        for delay, amplitude, position in [
            (0,1,pan),(.019,.110,-.49),(.046,.082,.54),(.086,.033,-.31)
        ]:
            i = round((start+dt+delay)*RATE)
            balance = np.sqrt([1-position,1+position])
            bed[i:i+len(x)] += gain*v*amplitude*x[:,None]*balance


def add_replies(source, destination):
    # Sum after the mismatch pass. Keep all samples outside the two cues exact.
    bed, _ = audio(source,2,meter=False)
    reply(bed,36.830,.202)
    reply(bed,46.830,.115)
    if len(bed) != N or np.max(np.abs(bed)) >= .999:
        raise ValueError('Check physical effects length and levels')
    subprocess.run([
        'ffmpeg','-nostdin','-v','error','-y','-f','s16le','-ar',str(RATE),
        '-ac','2','-i','-','-compression_level','8',str(destination)
    ],input=np.rint(bed*32768).astype('<i2').tobytes(),check=True)
