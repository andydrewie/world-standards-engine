"""Carry the Line. A continuous miniature for piano, strings, mallets and percussion."""
from pathlib import Path
import sys

import numpy as np
from orchestra import Ensemble
from studio import ZERO, band, env, write


# Times follow the pen, the three anchors, the ratchet and the evidence backing.
# Each row gives bass, chord voicing, motion, energy and the number of beats.
# Offbeat changes are intentional. Several edits fall inside these phrases.
BARS = [
    ( .070,31,[50,55,59,66], 'open', .75,5),   # Gmaj7
    (2.500,31,[50,55,59,64,69], 'roll',1.00,4), # G6/9
    (4.200,35,[47,54,59,67], 'roll', .91,4),    # G/B
    (5.900,36,[48,55,59,64], 'fly',1.01,4),     # Cmaj7
    (7.600,40,[47,52,55,62,69], 'fly',1.08,4),  # Em11
    (9.225,38,[50,57,62,66], 'fly',1.08,4),     # D
    (10.60,36,[48,55,64,67], 'fly',1.08,4),     # C
    (12.20,35,[47,54,57,62], 'roll', .89,4),    # Bm7
    (14.35,36,[48,55,59,62], 'roll', .88,4),    # Cmaj9
    (16.40,33,[45,52,55,60,67], 'reach',.93,5), # Am7
    (19.00,40,[47,52,55,62], 'fly',1.04,4),     # Em7
    (20.84,38,[50,57,59,66], 'fly', .92,4),     # D6
    (22.66,36,[48,55,59,64], 'roll', .98,4),    # Cmaj7
    (24.50,35,[47,54,55,62], 'open',.85,4),     # Gmaj7/B
    (26.45,36,[48,55,59,64], 'roll', .82,4),
    (28.60,40,[47,52,59,67], 'roll', .91,3),
    (30.06,38,[50,55,62,66], 'roll', .93,3),
    (31.50,38,[50,57,62,67], 'fly', 1.06,4),    # Dsus
    (33.20,36,[48,55,60,64], 'fly', 1.04,4),
    (34.93,30,[45,54,57,62], 'fly', 1.06,4),    # D/F#
    (36.65,31,[50,55,59,64,69], 'fly',1.12,4),  # G6/9
    (38.22,35,[47,55,59,62,67], 'fly', .97,4),
    (39.80,36,[48,55,59,64], 'reach', .96,5),
    (42.35,36,[48,55,59,63,67], 'open', .78,4), # C minor, upper E shifts a semitone
    (44.62,33,[45,52,55,62,67], 'roll', .82,4), # A7sus4
    (46.90,35,[47,54,59,62], 'fly', .97,4),
    (48.41,36,[48,55,59,64], 'fly', .96,4),
    (50.00,38,[50,55,59,62], 'ink', .94,5),
    (52.50,38,[50,57,64,67], 'reach', .98,5),
    (55.00,31,[50,55,59,64,69], 'resolve',1.12,8),
]

# Foreground melody. B–A–D–G is the call, F#–D–E–G the reply. The intervals
# survive the quote change, the revoicing at 42.35 and the final cadence.
THEME = [
    (.13,71,1.02),(1.03,69,.81),(1.54,74,.82),(2.51,79,1.06),
    (3.36,78,.76),(3.77,74,.72),(4.20,76,.91),(4.84,79,.67),
    (5.48,74,.66),(5.92,71,1.03),(6.56,72,.73),(6.98,74,.64),
    (7.59,76,.93),(8.39,71,.78),(8.99,67,.70),(9.24,69,.93),
    (9.94,74,.68),(10.61,76,.85),(11.22,74,.77),(11.80,72,.65),
    (12.21,71,1.06),(13.27,69,.72),(13.80,74,.81),(14.35,72,.97),
    (15.43,71,.74),(15.95,67,.76),(16.41,69,.91),(17.16,72,.69),
    (17.67,76,.71),(18.44,74,.81),(18.74,72,.53),
    (19.01,71,1.02),(19.93,69,.72),(20.38,74,.71),(20.85,78,.89),
    (21.55,74,.81),(22.18,71,.73),(22.67,67,.91),(23.55,64,.68),(24.01,66,.71),
    (24.50,67,.92),(25.51,71,.76),(26.46,72,.81),(27.46,76,.80),
    (28.58,74,.84),(29.31,71,.71),(30.09,69,.87),(30.80,67,.63),
    (31.52,69,.98),(32.17,74,.75),(32.79,79,.69),(33.21,76,.93),
    (34.07,72,.75),(34.51,71,.71),(34.93,69,.98),
    (35.58,74,.79),(36.03,78,.76),(36.66,79,1.18),(37.44,78,.86),
    (37.85,74,.74),(38.23,76,.87),(38.84,79,.78),(39.39,74,.62),
    (39.81,71,.92),(40.61,72,.78),(41.13,74,.68),(41.88,76,.72),
    (42.36,75,1.03),(43.47,74,.82),(44.03,72,.79),(44.62,69,.95),
    (45.47,67,.69),(46.28,64,.71),(46.90,66,.90),(47.47,69,.77),
    (48.05,71,.73),(48.42,72,.98),(49.02,76,.77),(49.63,79,.70),
    (50.01,71,.96),(50.99,69,.74),(51.50,74,.71),(52.51,79,.99),
    (53.24,78,.71),(53.74,74,.68),(54.19,76,.76),(54.54,78,.81),
    (55.01,79,1.11),(56.06,74,.76),(56.62,71,.71),(57.34,67,1.00),
]


class Score(Ensemble):
    def bar(self, start, end, bass, chord, phrase, power, beats):
        beat = (end-start)/beats
        fly = phrase=='fly'
        slow = phrase in ('open','ink')
        final = phrase=='resolve'
        layer = .068 if slow else (.091 if fly else .08)
        self.section(start-.071,end+.34,chord,layer*power,
                     .17 if fly else .29,1.62 if final else .44,
                     .82 if fly else .61)
        self.bow(start-.03,bass+12,.087*power,.23,end-start+.25,.23,.39,.56)
        self.piano(start+.004,bass+12,.152*power,2.42,-.25)
        self.piano(start+.016,bass+19,.082*power,1.44,-.13)
        self.pizz(start,bass,.24*power,0,.81)
        if final:
            self.pulse(start,.32,49,0,.9)
            return
        self.pulse(start,.16*power if slow else .245*power,63,-.06)
        # Cross rhythm. Pizzicato and downbows alternate against piano eighths.
        for division in range(1,beats*2):
            t = start + division*(beat/2)
            phase = division%8
            point = [0,1,2,1,3,2,1,2][phase]
            if (slow and phase in (1,3,6,7)) or (phrase=='ink' and division>3):
                continue
            n = chord[point]
            weight = [.9,.58,.72,1,.76,.63,.86,.52][phase]*power
            self.piano(t+self.u(-.008,.005),n,.116*weight,beat*2.42,.18*point-.35)
            if not slow and phase in (2,3,6):
                self.wood(t+.012,n+12,.051*weight,(-1)**division*.39)
            if phase in (3,4,6) or (fly and phase==7):
                low = bass + (12 if phase==4 else 7 if phase==7 else 0)
                self.pizz(t,low,(.20 if fly else .14)*weight,-.055)
            if phase==4 and not slow:
                self.pulse(t,.174*weight,71,.12)
            if not slow:
                shift = 12 if n<53 else 0
                if fly or phase in (2,3,5,6):
                    self.downbow(t-.009,n+shift,.162*weight,self.u(-.43,.43),
                                 beat*(.58 if fly else .76))
                if fly and phase in (2,4,6):
                    self.wood(t+beat/4,chord[1]+12,.038*weight,.43,.26)
                self.grain(t+self.u(-.006,.005),.103*weight,(-1)**phase*.40,
                           .14 if phase%2==0 else .11,phase in (2,6))
                if fly:
                    self.grain(t+beat/4,.052*weight,-.39,.11)
        if phrase=='reach':
            self.pulse(start+3.5*beat,.154*power,77,-.17)
            self.downbow(start+4*beat,chord[1],.17*power,-.21)
            self.downbow(start+4.5*beat,chord[2],.17*power,.23)
        elif phrase=='ink':
            self.pizz(start+beat*3,bass+12,.19,-.12,.57)
            self.piano(start+beat*4,62,.11,.68,-.13)

    def music(self):
        for i,(t,*params) in enumerate(BARS):
            self.bar(t,BARS[i+1][0] if i+1<len(BARS) else 58.93,*params)
        # Piano lead doubled selectively in the bass register.
        for i,(t,n,energy) in enumerate(THEME):
            stop = THEME[i+1][0] if i+1<len(THEME) else 59.36
            length = min(stop-t+.86,2.23)
            if t>57:
                length = 2.02
            self.piano(t,n,energy*.198,length,.12)
            if energy>=.84:
                self.piano(t+.014,n-12,energy*.115,length+.12,-.21)
            if energy>.8 and t<55.3:
                self.wood(t-.006,n,.054*energy,.33,.41)
        # An upper string line sings across the barlines.
        for a,b,n,v in [
            (.21,2.59,62,.76),(1.46,3.16,66,.56),
            (2.41,4.42,67,.82),(3.17,5.93,71,.71),(5.65,7.79,72,.74),
            (7.38,9.42,74,.75),(9.04,10.93,69,.68),(10.47,12.42,67,.79),
            (11.87,14.56,66,.72),(14.11,16.91,67,.74),(16.12,18.08,69,.67),
            (17.77,19.28,72,.74),(18.77,20.99,71,.80),(20.53,22.87,69,.72),
            (22.36,24.97,67,.72),(24.29,26.81,62,.59),(26.32,28.85,64,.67),
            (28.27,30.47,67,.72),(29.87,31.77,66,.71),(31.29,33.56,67,.79),
            (32.02,33.51,69,.64),(33.05,35.35,72,.71),(34.62,36.78,74,.81),
            (36.33,38.55,79,.73),(36.57,39.95,67,.76),(38.09,40.17,74,.68),
            (39.61,42.61,76,.64),(40.29,42.59,72,.63),(42.17,44.97,75,.55),
            (42.27,44.75,67,.68),(44.37,47.21,69,.69),(46.57,48.69,71,.76),
            (48.20,50.36,72,.73),(49.81,52.84,71,.68),(51.17,53.15,74,.61),
            (52.22,53.64,69,.74),(53.35,55.21,66,.82),
            (54.77,59.32,67,.88),(54.98,59.23,74,.68),(55.32,59.25,71,.58)
        ]:
            for side in (-1,1):
                self.bow(a+self.u(-.035,.023),n,v*.071,side*.59,b-a,.46,
                         1.87 if b>59 else .38,.67)
        # A grounded arrival at the operating floor, the quote and the gate.
        for t in [2.50,7.60,9.23,10.60,12.20,14.35,16.40,19.00,
                  21.55,24.50,28.60,31.50,36.65,39.80,42.35,46.90,
                  48.41,50.00,52.50,55.00]:
            self.swell(t,.040 if t not in (2.50,36.65,55.00) else .073)
        for t in [2.51,7.60,12.20,19,21.55,31.5,36.65,42.35,48.41]:
            self.pulse(t,.226,49,.08,.76)
        for i in range(6):
            self.piano(55.01+i*.021,[55,59,62,69,71,74][i],.069,2.81,(-1)**i*.29)
        self.piano(56.62,59,.078,2.31,-.22)
        self.piano(57.35,55,.107,2.03,-.25)
        self.pizz(57.35,31,.11,0,.75)
        self.hall(1.89,.285)
        x = band(self.x,32,14500)
        x -= .17*band(x,1550,3550)
        return np.tanh(x)*env(ZERO,.004,.72)[:,None]


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: score.py music.flac')
    write(Path(sys.argv[1]), Score(4107).music(), target=-21, ceiling=-6)
