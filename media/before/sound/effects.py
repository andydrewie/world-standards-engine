"""The Unsigned Line. Scene-synchronous physical textures and mechanical foley."""
from studio import *
import sys

s=Session(20786)
u=s.u

def rustle(start,duration,amplitude,lo=250,hi=5400,pan=0,a=.17,r=.42,texture=.78,pulses=47):
    """Friction under varying pressure, modeled as dense catching and releasing fibers."""
    t=seconds(duration)
    n=s.air(t,lo,hi)
    rate=max(1,int(duration*pulses))
    force=np.interp(t,np.linspace(0,duration,rate+1),u(.12,1.05,rate+1)**2)
    n*=(1-texture)+texture*force
    s.add(start,n*env(t,a*duration,r*duration),amplitude,pan)

def ring(start,volume,pitch=236,pan=0,material='bronze',length=.6):
    """Excite the resonances of a struck piece. Separate impact and resonant body."""
    t=seconds(length)
    modes={
        'bronze':[(1,1,7.6),(1.72,.59,9),(2.63,.35,17),(3.92,.28,11),(5.81,.19,24),(8.13,.17,27)],
        'iron':[(1,1,15),(1.28,.67,17),(1.54,.35,17),(2.93,.48,29),(4.18,.4,29),(7.68,.37,34)],
        'wood':[(1,1,28),(1.62,.69,47),(2.1,.41,64),(2.84,.26,75),(4.25,.13,95)],
        'glass':[(1,1,6),(1.003,.48,7),(2.18,.31,13),(3.27,.22,18),(4.04,.19,31)]}[material]
    reson=np.zeros_like(t)
    for scale,strength,loss in modes:
        if pitch*scale<16000:
            reson+=np.sin(TAU*pitch*scale*t+u(-.52,.52))*strength*np.exp(-loss*t)
    hit=s.air(t,145,8800)*np.exp(-76*t)
    wave=(.47*reson+1.24*hit)*env(t,.0007,min(.06,length*.24))
    s.add(start,wave,volume,pan)

def catch(t,amp,pan=0,pitch=225):
    ring(t,amp*.82,pitch,pan,'iron',.37)
    ring(t+.022,amp*.44,pitch*3.12,pan-.04,'wood',.17)
    ring(t+.048,amp*.25,pitch*1.5,pan+.06,'bronze',.23)
    rustle(t-.002,.067,amp*1.17,740,7600,pan,.03,.92,.35)

def weight(t,amp,pitch=72,pan=0,length=.85):
    """A bass body projects to smaller transducers through two upper resonances."""
    q=seconds(length)
    p=TAU*pitch*(q+.021*(1-np.exp(-44*q)))
    y=(np.sin(p)+.49*np.sin(1.99*p)*np.exp(-4*q)+.28*np.sin(3.056*p)*np.exp(-6*q))*np.exp(-5*q)
    s.add(t,y*env(q,.003,.16),amp,pan)
    rustle(t+.002,.34,amp*.71,20,610,pan,.02,.9,.21)
def transit(start,length,gain,pan,root=164,span=1):
    """Slight doppler shift and moving balance of a passing motor or mass."""
    t=seconds(length)
    position=t/length
    z=rise(t-length*.29,length*.48)
    f=root*2**((.34-z*.76)*span)
    p=TAU*np.cumsum(f)/RATE
    hum=np.sin(p)+.47*np.sin(p*2.04)+.26*np.sin(p*2.99)
    y=(s.air(t,80,1570)+.088*hum+.23*s.air(t,1800,6800))*np.sin(np.pi*position)**1.68
    s.add(start,y*(1-z),gain,pan)
    s.add(start,y*z,gain,-pan)

def servo(start,length,volume,pitch=229,pan=0):
    t=seconds(length)
    speed=env(t,length*.29,length*.44)
    p=TAU*np.cumsum(pitch*(.79+.22*speed))/RATE
    cycle=TAU*pitch*t*.039
    shaft=np.sin(p)+.27*np.sin(2*p)+.43*np.sin(3.01*p)+.24*np.sin(7*p)
    grind=s.air(t,520,3500)*(.72+.28*np.cos(cycle))
    y=(shaft*.109+grind*.63)*speed
    s.add(start,y,volume,pan)

def paper(start,length,amount,pan=0,body=185):
    """One bend and release. Creak tension, asymmetric granular crackles and a dull edge slap."""
    rustle(start,length,amount*.87,520,12400,pan,.29,.49,.79,127)
    rustle(start+.04,length*.84,amount*.98,128,1330,pan*.79,.17,.51,.64,53)
    rustle(start+.009,length*.71,amount*.45,870,5700,-pan,.25,.51,.85,211)
    t=seconds(length)
    crinkle=np.zeros_like(t)
    for q in u(0,len(t)-16,int(length*360)).astype(int):
        crinkle[q:q+16]+=u(-1,1)*np.exp(-np.arange(16)/2)
    s.add(start,crinkle*env(t,length*.26,length*.41),amount*.35,pan*.89)
    ring(start+length*.83,amount*.49,body,pan,'wood',.134)
    rustle(start+length*.79,.082,amount*.94,500,7900,pan,.04,.96,.25)

def water(start,length,amp,pan):
    """Clusters of contracting air cavities over circulating water."""
    rustle(start,length,amp*.69,230,4300,pan,.12,.16,.36)
    rustle(start,length,amp*.71,55,650,pan*.6,.23,.14,.72)
    for when in u(.022,length-.08,int(length*37)):
        freq=np.exp(u(np.log(225),np.log(3210)))
        t=seconds(u(.041,.123))
        wave=np.sin(TAU*freq*(t+t*t*2.73))*np.exp(-t*freq*.094)
        s.add(start+when,wave*env(t,.001,.021),amp*u(.062,.27),u(-.63,.63))

def latch(t,p,pan):
    """Registration pins sliding along steel and simultaneously seating into brass."""
    servo(t-.22,.23,.073,365,pan)
    rustle(t-.21,.22,.21,1100,7600,pan,.71,.13)
    catch(t,.198,pan,263)
    ring(t+.004,.166,p,pan,'glass',.49)
    ring(t+.067,.104,p*1.5,pan,'bronze',.41)
    weight(t,.111,83,pan,.39)

def roller(start,length,pan=0,strength=1):
    t=seconds(length)
    r=t/length
    impulse=(1+np.sin(TAU*(38*t-12*t*t/length)))**7/128
    s.add(start,impulse*env(t,.048,.14)*s.air(t,269,4420),strength*.22,pan)
    for tc in np.linspace(0,1,13)**1.6:
        ring(start+.01+tc*length,.115*strength*(1-.51*tc),u(314,445),pan,'wood',.10)
    servo(start,length,.166*strength,285,pan)

# 0.00–2.50 · stop above the sheet. A small intake of air, no stamp or signature.
rustle(.0,.854,.119,80,2570,.19,.74,.08,.41)
rustle(.08,.756,.077,1540,9950,.32,.77,.068,.6)
transit(.037,.81,.121,.37,258,.55)
ring(.11,.064,1270,.18,'glass',.75)
rustle(1.87,.52,.107,826,4630,.25,.23,.43,.87)
transit(1.88,.71,.19,-.35,137,-1)
# 2.50–7.60 · two paper folds, the coastline and a network pressed into relief.
paper(2.452,.67,.33,-.31,224)
paper(2.681,.88,.21,.47,238)
paper(3.08,.58,.14,.18,173)
weight(3.475,.22,67,-.14)
rustle(3.21,1.58,.17,65,781,-.2,.31,.56,.81,129)
rustle(3.51,1.18,.12,370,5050,.43,.36,.53,.83,133)
for i in range(17):
    q=i/16
    ring(4.023+.98*q,.053*u(.74,1.16),140+368*q,-.57+.94*q,'wood',.13)
    ring(4.13+q*1.25,.027,598+884*q,-.51+.81*q,'bronze',.31)
for tt in [4.98,5.24,5.55]:
    catch(tt,.101,u(-.31,.23),u(144,209))
water(4.88,1.97,.052,-.43)
servo(5.0,.87,.12,93,.34)
weight(5.73,.18,62,.1)
transit(5.76,1.88,.217,-.52,106,.74)

# 7.60–12.20 · pneumatic pickup, shift change, substation, port and suspended crane.
servo(7.64,.49,.206,350,.28)
rustle(7.56,1.66,.093,94,2070,-.04,.12,.26,.19)
rustle(8.06,.48,.23,1740,10000,-.09,.32,.62,.35)
catch(8.487,.214,-.09,372)
weight(8.51,.112,85)
servo(8.57,.31,.162,368,-.21)
rustle(8.8,.23,.193,1800,7700,-.24,.11,.89,.32)
catch(9.19,.146,.26,164)
weight(9.247,.188,64,.17)
t=seconds(1.34)
mains=np.sin(TAU*120*t)+.46*np.sin(TAU*240*t)+.37*np.sin(TAU*360*t+.1)
s.add(9.232,mains*env(t,.096,.25)*(.6+.37*np.sin(TAU*1.12*t)),.065,-.21)
for i in range(23):
    rustle(9.33+i*.042,.049,u(.036,.086),810,9700,u(-.62,.57),.09,.68)
transit(9.38,1.22,.19,.41,115,.34)
water(10.599,1.55,.087,.44)
t=seconds(1.39)
p=TAU*(115*t+.12*np.sin(2*t))
s.add(10.632,(np.sin(p)+.57*np.sin(p*1.55)+.33*np.sin(p*2.03))*env(t,.24,.65),.05,-.33)
roller(11.05,.74,.4,.71)
rustle(11.25,.9,.17,70,2700,0,.78,.21,.3)
# 12.20–16.40 · silence. The joint splits at two different pitches. No glass breaking.
ring(12.19,.167,277,0,'iron',.13)
rustle(12.134,.092,.38,400,6200,0,.39,.44,.26)
catch(12.92,.093,-.38,254)
catch(13.57,.115,.41,214)
rustle(14.03,.32,.25,670,5500,.06,.85,.043,.52)
ring(14.353,.24,151,-.35,'iron',.51)
ring(14.376,.182,282,.42,'bronze',.48)
weight(14.372,.343,57)
paper(14.38,.29,.168,-.3,188)
paper(14.40,.33,.161,.28,212)
transit(15.58,.86,.143,.18,146,.57)
# 16.40–24.50 · water recovery, option pass and a quote detent. The gap remains.
water(16.34,2.8,.19,-.16)
servo(16.57,1.61,.093,121,.31)
catch(18.13,.094,.28,377)
paper(18.85,.49,.264,-.16)
for when,side in [(19.21,-.48),(19.47,.46),(19.69,.02)]:
    catch(when,.145,side,191)
roller(20.83,.654,.13,1.18)
catch(21.548,.249,.26,207)
weight(21.56,.225,61,.06)
ring(21.921,.095,147,-.39,'iron',.29)
rustle(23.06,1.14,.09,190,1715,-.4,.3,.45)
# 24.50–31.50 · three keyed seats and the financial mapping.
paper(24.299,.481,.24,-.13)
latch(25.50,523.25,-.36)
latch(26.45,659.26,.01)
latch(27.45,880,.32)
servo(27.85,.69,.166,176,.13)
transit(27.97,.74,.164,.31,213,.8)
ring(28.606,.118,221,.04,'bronze',.32)
weight(28.618,.23,83,.13)
rustle(28.68,1.63,.099,132,3350,.07,.17,.47)
# 31.5–39.80 · an escapement tests the mechanism before a matching part clicks in.
servo(30.88,.74,.228,145,.24)
weight(31.51,.30,66)
for i in range(7):
    catch(31.52+i*.056,.168-.014*i,-.49+.147*i,154+18*i)
for i in range(4):
    ring(32.163+i*.254,.071,391+17*i,u(-.29,.29),'wood',.147)
ring(33.455,.205,136,-.41,'iron',.417)
weight(33.45,.154,64,-.19)
servo(34.05,.36,.137,206,.36)
ring(34.431,.131,299,.33,'wood',.163)
servo(35.894,.709,.212,246,.27)
rustle(36.12,.52,.156,1200,5200,.22,.36,.11,.53)
catch(36.65,.217,.22,239)
ring(36.681,.112,584,.17,'bronze',.53)
weight(36.70,.209,71)
servo(36.87,.693,.12,111,-.25)
catch(37.593,.112,-.08,240)
transit(38.68,1.147,.141,-.37,135,.66)
# 39.80–48.40 · lift the backing. Only its own attachment lets go.
paper(39.76,.523,.17,.11)
transit(40.71,1.411,.145,-.43,156,-.75)
rustle(40.88,1.32,.175,930,6900,.27,.35,.53,.88,173)
servo(40.871,1.327,.129,232,.26)
for i in range(9):
    ring(41.001+1.14*(i/8)**1.44,.074-.003*i,354-17*i,.31,'wood',.111)
rustle(42.122,.224,.22,530,6800,.26,.87,.14,.21)
ring(42.35,.241,298,.23,'iron',.234)
ring(42.366,.124,734,.24,'glass',.583)
weight(42.38,.314,65,.18)
ring(42.623,.088,183,.28,'wood',.15)
# A decaying spring impulse confined to the pulled joint.
t=seconds(.63)
s.add(42.359,np.sin(TAU*192*(t+.071*(1-np.exp(-6*t))))*env(t,.002,.05)*np.exp(-7*t),.106,.36)
ring(44.29,.077,588,-.25,'bronze',.486)
rustle(45.50,.775,.101,122,2280,.08,.37,.32,.73)
paper(46.47,.55,.171,-.38)
paper(46.73,.54,.144,.12)
paper(47.03,.41,.104,.44)
ring(47.526,.133,173,.06,'wood',.21)
transit(47.6,.807,.133,.37,199,.5)
# 48.4–55 · the nib stops a second time. Put the instrument aside untouched.
rustle(48.428,1.21,.13,340,4330,.25,.66,.11,.29)
transit(48.48,1.102,.113,-.21,258,.5)
rustle(50.02,1.516,.114,124,2330,-.11,.53,.45,.72,84)
transit(50.78,1.503,.117,.26,143,.29)
ring(52.574,.225,159,-.19,'wood',.29)
ring(52.588,.104,1290,-.16,'bronze',.36)
rustle(52.56,.656,.157,243,2330,-.12,.07,.82,.87,79)
ring(52.88,.084,251,-.13,'wood',.19)
ring(53.18,.044,280,-.13,'wood',.19)
# 55 · two faces meet on the brand, out before the last spoken words.
rustle(54.44,.54,.142,1510,7500,-.09,.83,.17,.45)
catch(54.95,.178,.01,187)
ring(55.01,.104,440,-.17,'bronze',.62)
ring(55.073,.071,659.26,.17,'glass',.76)


# Metallic spine of the reveal and pressure waves from the edge of the page.
for tt,a,f,pan in [(2.51,.23,57,-.16),(4.5,.18,73,.25),(7.59,.21,58,-.32),
                   (12.147,.253,61,.11),(16.39,.21,74,.16),(24.5,.18,79,-.25),
                   (32.50,.149,73,.14),(48.457,.18,73,-.13)]:
    weight(tt,a,f,pan)
    rustle(tt-.063,.17,a*.62,410,5810,pan,.41,.22,.43)
for i in range(5):
    ring(5.41+i*.132,.04,hz(62+i*2),-.49+.16*i,'bronze',.68)
for start in [6.19,18.22,30.74,39.19,48.27,54.73]:
    rustle(start-.36,.56,.132,125,1306,.12,.75,.24,.27)
rustle(14.35,.44,.265,750,8800,.25,.027,.92)
rustle(14.44,.27,.217,155,2180,-.33,.031,.95)
rustle(21.55,.19,.206,2000,11000,-.11,.05,.94)
rustle(36.65,.17,.205,2240,8700,.118,.028,.91)
rustle(42.35,.24,.265,950,9600,.196,.025,.86)
s.finish(sys.argv[1],target=-29.5,peak=-8,space=.265,room_time=.84)
