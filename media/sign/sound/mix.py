"""Dialogue-led stereo mix. Pass one language and the two shared lossless stems."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

from studio import ZERO, N, RATE, audio, write


COMPRESSOR = {
    'lookahead_ms': 75, 'hold_ms': 100, 'attack_ms': 23, 'release_ms': 290,
    'threshold_dBFS': -37, 'knee_dB': 6, 'ratio': 1.45, 'max_reduction_dB': 4.6,
    'detector_block_ms': 5, 'foley_fraction': .38
}


def sidechain(speech):
    """Soft-knee feed-forward compressor keyed by normalized speech."""
    c = COMPRESSOR
    hop = c['detector_block_ms']
    rms = np.sqrt(np.mean(speech.reshape(-1, round(hop*RATE/1000))**2,axis=1))
    db = 20*np.log10(np.maximum(1e-8,rms))
    n, m = c['lookahead_ms']//hop, c['hold_ms']//hop
    window = n+m+1
    hot = ndimage.maximum_filter1d(db, size=window, origin=window//2-n, mode='nearest')
    k = c['knee_dB']
    amount = hot-c['threshold_dBFS']
    above = np.where(amount>k/2,amount,np.maximum(0,amount+k/2)**2/(2*k))
    desired = np.minimum((1-1/c['ratio'])*above,c['max_reduction_dB'])
    attack = np.exp(-hop/c['attack_ms'])
    release = np.exp(-hop/c['release_ms'])
    reduction = np.empty_like(desired)
    previous = 0
    for i,goal in enumerate(desired):
        rate = attack if goal>previous else release
        previous = goal+(previous-goal)*rate
        reduction[i] = previous
    return np.interp(ZERO,(np.arange(len(reduction))+.5)*hop/1000,reduction)[:,None]


def floor(x, start, end):
    """Stereo RMS dBFS, overlapping 100 ms windows with a 50 ms stride."""
    frames = x[round(start*RATE):round(end*RATE)]
    e = np.mean(frames.reshape(-1,RATE//20,2)**2,axis=(1,2))
    minimum = np.min((e[:-1]+e[1:])*.5)
    return round(10*np.log10(max(1e-12,minimum)),3)


def mix(voice, music, foley, vocal_gain_db):
    mono = voice*10**(vocal_gain_db/20)
    duck = sidechain(mono)
    # A little additional space for consonants, only in the centre of the stage.
    sos = signal.butter(2,[950,4050],btype='bandpass',fs=RATE,output='sos')
    centre = signal.sosfiltfilt(sos,music.mean(axis=1))
    space = music - centre[:,None]*.21*(duck/COMPRESSOR['max_reduction_dB'])
    bed = space*10**(-duck/20)
    fx = foley*10**(-duck*COMPRESSOR['foley_fraction']/20)
    return mono+bed+fx, float(np.max(duck))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('voice','music','foley','mix','levels'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    if args.mix.suffix.lower()!='.wav' or args.levels.suffix.lower()!='.json':
        parser.error('Supply .wav and .json output paths')
    if len({p.resolve() for p in vars(args).values()}) != 5:
        parser.error('Supply five different paths')
    report = {
        'rate_Hz': RATE, 'frames_per_channel': N, 'seconds': N/RATE,
        'meter': 'FFmpeg loudnorm input, native channel counts',
        'sidechain': COMPRESSOR
    }
    voice, report['voice'] = audio(args.voice,1)
    music, report['music'] = audio(args.music,2)
    foley, report['foley'] = audio(args.foley,2)
    gain = round(-18.3-report['voice']['integrated_LUFS'],3)
    report['voice_gain_dB'] = gain
    x, reduction = mix(voice,music,foley,gain)
    report['max_music_reduction_dB'] = round(reduction,3)
    master, report['mix'] = write(args.mix,x,target=-16,ceiling=-2)
    for label, track in [('music',music),('mix',master)]:
        data = report[label]
        data['min_rms_dBFS_11_to_13'] = floor(track,11,13)
        data['min_rms_dBFS_0_to_58.8'] = floor(track,0,58.8)
        if min(data['min_rms_dBFS_11_to_13'],data['min_rms_dBFS_0_to_58.8']) < -48:
            raise ValueError(f'Check for a drop in {label}')
    args.levels.parent.mkdir(parents=True,exist_ok=True)
    args.levels.write_text(json.dumps(report,indent=2)+'\n')


if __name__ == '__main__':
    main()
