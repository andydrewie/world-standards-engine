"""Two short rubber impressions at the first visible frame of each seal."""
import subprocess
import numpy as np
from studio import RATE, TAU, audio, band, clock, env, peak

# Match pen/return.cpp. RETURN starts at frame 1452. Its first frames at or
# beyond elapsed 4.89 and 5.13 s are 147 and 154, respectively.
CONTACTS = (1599, 1606)
FPS = 30


def rubber(small):
    """A paper slap, flexing rubber foot, damped wood and a short tack release."""
    rng = np.random.default_rng(4183+int(small))
    t = clock(.208)
    speed = 1.17 if small else 1.
    u = speed*t
    pitch = 1.17 if small else 1.

    def friction(low, high):
        x = band(rng.standard_normal(len(t)),low,high)
        return x / peak(x)

    # The perimeter lands just before the centre. Two thin bands of paper
    # crackle give the impact texture on a small loudspeaker.
    tooth = friction(1050,7450)
    paper = friction(360,3780)
    edge = (.52*tooth+.72*paper)*np.exp(-100*u)
    face = (.36*tooth+.95*paper)*np.exp(-81*np.abs(u-.012))
    bend = friction(165,1420)*np.exp(-46*np.abs(u-.019))
    fiber = .79*edge+.59*face+.37*bend

    # The handle loads the rubber pad. Let the pitch drop as it compresses.
    phase = TAU*pitch*(151*u + 2.66*(1-np.exp(-100*u)))
    block = .87*np.sin(phase)*np.exp(-26*u)
    block += .44*np.sin(1.89*phase-.09)*np.exp(-36*u)
    block += .13*np.sin(3.17*phase+.03)*np.exp(-84*u)
    block += .23*np.sin(TAU*pitch*612*u)*np.exp(-69*u)

    # Lift. A little rounded pop and the noise of ink peeling off the paper.
    q = np.maximum(u-.054,0)
    flick = TAU*pitch*(517*q-3.38*(1-np.exp(-98*q)))
    pop = (.53*np.sin(flick)+.163*np.sin(2.02*flick))*np.exp(-31*q)
    pop += (.22*paper+.105*tooth)*np.exp(-91*q)
    pop *= np.minimum(q/.004,1)**2
    crinkle = (.36*paper + .23*tooth)*np.exp(-46*np.abs(u-.08))
    y = np.tanh(1.19*(fiber+block+pop+crinkle))*env(t,.0009,.034)
    return y / peak(y)


def stamp(source, destination):
    """Layer over the finished physical effects without re-leveling other cues."""
    bed, _ = audio(source,2,meter=False)
    for frame, small, level, pan in [(CONTACTS[0],False,.484,.09),(CONTACTS[1],True,.442,.19)]:
        start = frame*(RATE//FPS)
        pad = rubber(small)
        # Two short table reflections. The whole impression stays inside 230 ms.
        for delay, gain, side in [(0,1,pan),(.007,.13,-.24),(.019,.068,.33)]:
            i = start+round(delay*RATE)
            bed[i:i+len(pad)] += (level*gain)*pad[:,None]*np.sqrt([1-side,1+side])
    if peak(bed) >= .999:
        raise ValueError('Stamp effects overload')
    subprocess.run([
        'ffmpeg','-nostdin','-v','error','-y','-f','s16le','-ar',str(RATE),
        '-ac','2','-i','-','-compression_level','8',str(destination)
    ],input=np.rint(bed*32768).astype('<i2').tobytes(),check=True)
