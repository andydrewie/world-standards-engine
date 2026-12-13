"""The Unsigned Line. Original score with resonant bowed, struck and plucked instruments."""
from functools import lru_cache
import sys
from studio import *

s=Session(880052)
u=s.u

# Wavetables for vibrating strings and low brass. Spectral resonances stay in
# place as notes change, with separate dynamics for attack and decay.
@lru_cache(None)
def waves(note,voice):
    f=hz(note)
    k=np.arange(1,min(68,int(13200/f)+1))
    freq=f*k
    body=.8+1.52*np.exp(-((freq-300)/105)**2)+.86*np.exp(-((freq-550)/105)**2)+.83*np.exp(-((freq-1080)/245)**2)
    if voice=='horn':
        spec=k**-.93*(1.38+np.exp(-((freq-282)/95)**2))*((k%2)*.35+.72)
    else:
        spec=k**-.91*body*np.abs(np.sin(k*2.82))**.42
    spec*=1/(1+(freq/4600)**3)
    phase=.39*np.sin(k*.57)+.32*np.sin(k*1.29)
    tables=[]
    for cutoff in (530,5400):
        fft=np.zeros(4097,dtype='complex128')
        fft[k]=spec*np.exp(1j*(phase-np.pi*.5))/(1+(freq/cutoff)**2)
        table=np.fft.irfft(fft)
        tables.append(np.r_[table,table[0]])
    return np.stack(tables)/np.max(np.abs(tables[1]))

def sweep(start,note,length,volume,pan=0,a=.27,r=.38,voice='bow',edge=.68,reverse=False):
    t=seconds(length)
    soft,loud=waves(note,voice)
    is_bow=voice=='bow'
    amp=env(t,a,r)
    slide=(.007 if is_bow else -.013)*np.exp(-t/.058)
    vibrato=np.sin(TAU*t*u(4.6,5.45)+u(0,TAU))*(.0032 if is_bow else .00083)*rise(t,.48)
    drift=np.sin(TAU*t*u(.54,.84)+u(0,TAU))*.00185
    phase=np.mod(u(0,1)+np.cumsum(1+vibrato+drift+slide+u(-.0027,.0027))*hz(note)/RATE,1)*8192
    i=phase.astype('int64')
    alpha=phase-i
    m=soft[i]*(1-alpha)+soft[i+1]*alpha
    h=loud[i]*(1-alpha)+loud[i+1]*alpha
    energy=.34+.64*rise(t,.43) if is_bow else .24+.74*rise(t,.62)
    energy=energy*(1-.19*np.sin(TAU*t/length+1)+.05*np.sin(TAU*t*4.1))
    if length<.5:energy=.53+.57*np.exp(-7*t)
    noise=s.air(t,1300,6300)*(.120 if is_bow else .028)
    b=(m+(h-m)*edge*energy+noise)*amp
    if reverse:b=b[::-1]
    s.add(start,b,volume,pan)

def strings(start,end,chord,level,attack=.92,release=.42,brass=False,spark=.64):
    for i,note in enumerate(chord):
        place=[-.05,-.36,.22,.47,-.52,.17][i]
        for j in range(2):
            offset=u(-.028,.037)
            sweep(start+offset,note,end-start-offset,level*(.95 if i==0 else .67)/(1+i*.10),
                  place+.21*(-1)**j,attack*u(.91,1.18),release*.97,
                  'horn' if brass and j==0 else 'bow',spark)
    if brass:
        sweep(start,chord[0]+12,end-start,level*.73,.07,attack,release,'horn',.58)

def attack(start,note,volume,pan=0,gate=.245):
    # Short spiccato, rosin onset over an octave-doubled body.
    offset=u(-.006,.005)
    sweep(start+offset,note,gate,volume,pan,.018,gate*.79,edge=.93)
    sweep(start+.008+offset,note+12,gate*.82,volume*.55,pan-.08,.026,gate*.67,edge=.76)
    t=seconds(.067)
    s.add(start+offset,s.air(t,510,6100)*env(t,.006,.064),.23*volume,pan)

def pulse(start,note,level,decay=.415,pan=0):
    t=seconds(decay)
    # Fingered pluck, with pitch and brightness falling at different rates.
    phase=TAU*hz(note)*(t+.0036*(1-np.exp(-101*t)))
    low=.56*np.sin(phase)+.43*np.sin(2*phase)*np.exp(-5*t)
    x=(low+.25*np.sin(3*phase)*np.exp(-13*t)+.13*np.sin(4.003*phase)*np.exp(-20*t))*env(t,.003,.157)*np.exp(-4.1*t)
    s.add(start,x,level,pan)
    t=seconds(.06)
    s.add(start,s.air(t,125,2050)*env(t,.002,.055),level*.24,pan)

def plate(start,note,volume,pan=0,length=1.55):
    t=seconds(length)
    p=TAU*hz(note)*t
    tone=np.zeros_like(t)
    for i,(ratio,g,d) in enumerate([(1,1,2.82),(1.0018,.54,3.15),(2.004,.42,4.4),(2.988,.16,9.8),
                                     (4.032,.22,6.6),(5.42,.19,21),(7.87,.094,31),(10.74,.08,44)]):
        tone+=np.sin(p*ratio+.16*i)*g*np.exp(-d*t)
    s.add(start,tone*env(t,.004,.23),volume*.62,pan)
    t=seconds(.063)
    s.add(start,s.air(t,1300,6400)*np.exp(-54*t)*env(t,.0008,.011),volume*.69,pan)

def drum(start,volume,pitch=47,pan=0,length=.74):
    t=seconds(length)
    p=TAU*pitch*(t+.032*(1-np.exp(-36*t)))
    wave=(np.sin(p)+.46*np.sin(1.55*p)*np.exp(-5*t)+.19*np.sin(2.13*p)*np.exp(-5*t))
    wave+=s.air(t,140,3400)*np.exp(-23*t)
    wave*=env(t,.002,.125)*np.exp(-5.5*t)
    s.add(start,wave,volume,pan)

def ticks(start,pattern,beat,level):
    for i,m in enumerate(pattern):
        if m=='.':continue
        t=seconds(.045 if m=='o' else .082)
        b=s.air(t,2300,9400)
        wood=norm(tone(b,1355 if m=='o' else 1060,15))
        x=(.53*b+.61*wood)*env(t,.001,.024)*np.exp(-44*t)
        s.add(start+beat*i+u(-.004,.004),x,level*(1 if m=='X' else .64),u(-.49,.49))

def line(start,root,style='measure',weight=1):
    # Sixteen sixteenth-note subdivisions in each two-second bar, with
    # shortened phrases against the picture. Clave accents are 3 + 3 + 2.
    if style=='drive':
        pattern=[(0,0,1),(3,0,.56),(4,12,.36),(6,0,.83),(8,0,.89),(11,12,.45),(12,0,.94),(14,7,.61)]
        short=[(0,12,.61),(2,19,.70),(4,12,.97),(5,19,.44),(7,12,.76),(9,19,.52),(10,24,.69),(12,12,.97),(13,19,.45),(14,24,.69)]
        ticks(start,'X.oXo.Xo..oXX.oo',.125,.094*weight)
    elif style=='measure':
        pattern=[(0,0,1),(4,0,.6),(7,0,.74),(8,12,.5),(12,0,.93),(14,7,.6)]
        short=[(0,12,.68),(3,19,.66),(6,24,.78),(10,19,.8),(12,12,.69),(15,19,.44)]
        ticks(start,'..o...X...o..o.X',.125,.076*weight)
    else:
        pattern=[(0,0,.88),(2,7,.49),(6,0,.77),(10,0,.64),(12,7,.58)]
        short=[(3,19,.49),(12,24,.37)]
    for i,d,v in pattern:
        pulse(start+.125*i,root+d,.41*weight*v,.37)
    for i,d,v in short:
        attack(start+.125*i,root+d,.27*v*weight,u(-.38,.45),.19 if style=='drive' else .31)

# Poised nib. Rising pressure, deliberately no impact into the page.
sweep(.0,38,2.43,.239,-.12,.51,.34,'horn',.27)
sweep(.0,50,2.43,.112,.23,.76,.36,'bow',.34)
sweep(.06,61,2.32,.063,.3,1.7,.51,'bow',.48)
plate(.235,69,.063,-.26,1.55)
sweep(.1,45,2.20,.12,.2,1.74,.17)
sweep(.60,64,1.77,.076,-.21,1.68,.087)
pulse(.145,26,.33,.61)
pulse(1.30,38,.21,.48)
plate(1.935,69,.056,.39,.52)
# The mountain range rises out of paper. A–E–D moves up an octave.
strings(2.405,5.58,[38,45,53,64],.181,1.05,.6,True)
strings(5.22,7.82,[34,41,50,57],.161,.86,.48,True)
drum(2.50,.53,54)
line(2.5,38,'breath',.78)
line(4.5,38,'measure',.9)
for t,n,l in [(2.52,57,.12),(3.24,64,.098),(3.99,62,.14),(5.51,69,.11),(6.25,76,.091),(6.52,74,.11)]:
    plate(t,n,l,u(-.38,.38))
attack(6.51,50,.22,.16,.32)
attack(6.82,57,.17,-.21,.21)
attack(7.03,62,.22,.22,.32)
pulse(6.52,34,.46)
pulse(7.28,34,.42)
# Operating floor. Rapid alternate bow and struck brasses.
strings(7.4,10.71,[38,45,50,53],.151,.55,.37,True)
strings(10.28,12.209,[37,45,52,58],.159,1.10,.14,True,.84)
line(7.5,38,'drive',1.18)
line(9.5,36,'drive',1.02)
drum(7.527,.61,50)
drum(9.30,.4,74,.17)
drum(10.59,.485,62,-.1)
for i,n in enumerate([50,52,53,57,58]):
    attack(11.45+i*.127,n,.21+i*.013,u(-.31,.31),.207)
sweep(11.47,69,.72,.14,.1,.60,.07)
# Fracture. Handbrake at 12.2 s. The semitone holds after the phrase.
sweep(12.83,37,3.62,.159,-.18,.88,.43,'horn',.41)
sweep(13.35,50,3.0,.085,.23,.9,.35)
plate(13.045,69,.077,-.19)
plate(14.323,68,.10,.13)
drum(14.485,.32,49,.15)
pulse(15.59,37,.31,.44)
# Water and estimate. The mechanical pulse persists after the amount changes.
strings(16.32,19.39,[38,50,53,64],.123,.81,.61)
line(16.45,38,'measure',.83)
pulse(18.50,38,.34)
attack(18.72,57,.22,-.28)
strings(18.98,21.85,[34,45,48,53],.13,.39,.45,True)
strings(21.46,24.49,[33,40,45,52],.144,.81,.51)
drum(19.025,.4,64)
line(19,34,'drive',.86)
line(21,34,'measure',.83)
for t in (23.0,23.37,23.75):
    pulse(t,33,.3)
plate(21.57,69,.086,-.32)
plate(21.91,64,.094,.31)
plate(23.39,61,.091,.1)
# Structured evidence. Airy resonant columns and three audible anchor points.
strings(24.35,28.9,[41,48,57,64],.112,1.19,.46)
strings(28.54,31.86,[36,43,52,57],.16,.76,.61,True)
for i,(t,n) in enumerate([(24.54,57),(25.51,60),(26.46,64),(27.47,69),(28.64,72),(29.52,67),(30.24,64)]):
    plate(t,n,.11 if i in (1,2,3) else .087,(-1)**i*.32)
for t in (24.54,25.26,26.25,27.24,28.0):
    pulse(t,41,.255)
line(28.58,36,'breath',.91)
pulse(30.65,36,.3)
attack(30.82,55,.12)
attack(31.11,60,.18)
attack(31.31,64,.18)
# Gate. Tension climbs until buyer evidence has the right binding.
strings(31.40,34.55,[38,45,53,64],.159,.77,.41,True)
strings(34.35,36.85,[37,45,52,58],.161,.94,.32,True)
drum(31.52,.51)
line(31.5,38,'drive',1.02)
line(33.5,38,'measure',.94)
pulse(35.49,37,.38)
attack(35.59,49,.24)
pulse(35.99,37,.35)
attack(36.24,52,.214)
attack(36.46,57,.218)
strings(36.58,40.03,[38,45,50,53,64],.171,.63,.51,True)
line(36.63,38,'drive',1.12)
drum(36.67,.51,54)
plate(36.665,69,.084,.14)
plate(37.39,76,.106,-.13)
plate(38.145,74,.12,.24)
for i,n in enumerate([62,57,53,50]):
    attack(38.62+i*.25,n,.24,(i-2)*.22)
    pulse(38.6+i*.25,38,.251)
# One dependency opens while the others continue.
sweep(39.78,45,2.62,.132,.18,.4,.42,'horn',.41)
sweep(39.93,50,2.45,.145,-.19,.75,.19)
sweep(40.8,52,1.61,.123,.39,1.24,.33)
for t in [39.88,40.26,41.0,41.74]:
    pulse(t,38,.24)
plate(41.0,69,.084,-.32)
plate(41.78,68,.092,-.13)
sweep(42.52,45,2.4,.107,.17,.63,.41)
strings(43.56,46.86,[34,41,50,57],.14,.89,.39)
line(43.71,34,'breath',.90)
for t in [45.72,46.21,46.58]:
    pulse(t,34,.28)
plate(44.335,69,.092,.05)
plate(45.09,76,.078,-.14)
plate(45.85,74,.081,.13)
# The earlier record, still intact, recedes. The rhythm comes home.
strings(46.8,49.31,[36,43,52,60],.154,.69,.51,True)
pulse(46.94,36,.43)
attack(47.29,55,.21)
attack(47.68,60,.19)
pulse(47.94,36,.29)
drum(48.465,.45,48)
strings(48.27,51.16,[38,45,53,62],.179,.49,.74,True)
plate(48.57,62,.088,-.18)
plate(49.27,57,.07,.24)
pulse(49.29,38,.232)
# Leave space for the human decision. The still-unwritten page closes the loop.
sweep(50.23,50,2.51,.111,-.11,.65,.47,edge=.37)
sweep(51.10,69,1.6,.086,.27,.89,.38)
strings(51.92,55.41,[34,41,50,57],.165,.89,.64,True)
pulse(52.05,34,.29)
plate(52.10,65,.104,-.16)
plate(52.86,64,.096,.27)
attack(53.21,53,.18,-.1,.43)
pulse(53.57,36,.304)
sweep(53.59,52,1.76,.151,.32,.7,.23)
sweep(53.72,55,1.59,.124,-.21,.74,.3)
plate(53.61,67,.11,-.11)
# Last cadence includes a ninth. The authority to act is still a human matter.
drum(54.968,.45,56,0,1.07)
strings(54.92,59.26,[38,45,54,57,64],.184,.38,2.19,True)
sweep(54.93,26,2.73,.19,.01,.26,1.11,'horn')
plate(55.02,69,.132,-.15,2.19)
plate(55.76,76,.116,.3,2.11)
plate(56.5,74,.108,-.13,2.17)

# Overtone section. Bowed highs move under the primary theme. Shoulder
# accents provide energy at the turns while speech occupies the middle.
for start,end,n,vol,a,r in [(2.27,5.51,69,.071,1.4,.46),(3.16,5.77,64,.066,1.56,.53),
                             (5.20,7.46,65,.061,.86,.45),(5.67,8.19,69,.071,1.21,.75),
                             (7.61,10.24,74,.056,1.11,.53),(8.27,10.6,76,.049,1.18,.81),
                             (9.57,12.13,77,.064,1.43,.29),(10.49,12.21,76,.077,1.32,.19),
                             (13.38,16.21,69,.046,.83,.54),(14.32,16.41,68,.047,1.13,.74),
                             (16.42,18.97,69,.052,.94,.66),(18.74,21.47,72,.061,.99,.57),
                             (21.29,24.59,70,.066,1.29,.74),(21.66,24.41,69,.057,1.21,.6),
                             (24.88,28.76,69,.047,1.94,.82),(27.12,29.03,72,.046,.89,.54),
                             (28.65,31.68,67,.072,1.42,.62),(29.78,31.81,72,.059,.98,.61),
                             (31.31,34.78,74,.071,1.12,.53),(33.16,36.56,76,.063,1.52,.68),
                             (34.58,36.72,73,.054,1.09,.51),(36.44,40.23,74,.078,1.06,.88),
                             (36.62,41.48,69,.057,1.97,1.14),(40.56,42.34,68,.075,1.58,.17),
                             (43.58,47.29,69,.059,1.21,.81),(44.26,46.73,65,.068,.94,.56),
                             (46.77,48.72,67,.079,.78,.45),(48.29,50.91,69,.071,.69,.98),
                             (51.74,55.08,69,.059,1.13,.63),(52.57,54.94,65,.074,.98,.65),
                             (54.87,59.29,69,.059,.62,1.62),(55.51,59.19,76,.057,1.12,1.65),
                             (56.40,59.33,74,.061,.62,1.67)]:
    for side in (-1,1):
        sweep(start+u(-.03,.03),n,end-start,vol,side*u(.36,.67),a,r,'bow',.64)
for i,tt in enumerate([7.475,8.22,8.95,9.236,10.0,10.579,11.138,11.625,11.948]):
    drum(tt,.243 if i%2==0 else .14,64+8*(i%3),-.34 if i%2 else .32,.23)
for tt in [7.51,10.574,14.351,19.12,21.558,24.38,28.625,31.52,36.645,42.36,46.95,48.5,55.02]:
    duration=.83 if tt!=14.351 else .33
    t=seconds(duration)
    for side in (-1,1):
        s.add(tt-duration,s.air(t,3600,12500)*rise(t,duration)**1.7*env(t,.15,.042),.068,side*.43)
        s.add(tt,s.air(t,1600,10400)*np.exp(-6.68*t)*env(t,.006,.12),.089,side*.39)
s.finish(sys.argv[1],target=-25.0,peak=-7,space=.269,room_time=1.54)
