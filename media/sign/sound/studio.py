"""Session utilities for the continuous score, effects and dialogue mixes."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 48_000
N = 59_400 * 48
ZERO = np.arange(N) / RATE
TAU = np.pi * 2


def hz(note):
    return 440 * 2**((note-69)/12)


def clock(length):
    return np.arange(max(1, round(RATE * length))) / RATE


def rise(t, width):
    x = np.clip(t/width, 0, 1)
    return x*x*(3-2*x)


def env(t, a=.002, r=.020):
    return rise(t, a) * rise(t[-1]-t, r)


def band(x, bottom, top, poles=2):
    if bottom:
        hi = signal.butter(poles, bottom, 'highpass', fs=RATE, output='sos')
        x = signal.sosfilt(hi, x, axis=0)
    if top:
        lo = signal.butter(poles, top, 'lowpass', fs=RATE, output='sos')
        x = signal.sosfilt(lo, x, axis=0)
    return x


def peak(x):
    return max(1e-10, np.max(np.abs(x)))


def pickup(path):
    """Meter unmodified input in its original channel layout."""
    output = subprocess.check_output([
        'ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', str(path),
        '-filter_threads', '1', '-af', 'loudnorm=I=-16:TP=-2:LRA=9:print_format=json',
        '-f', 'null', '-'
    ], stderr=subprocess.STDOUT, text=True)
    data = json.loads(output[output.rfind('{'):output.rfind('}')+1])
    return {a:float(data[b]) for a,b in [
        ('integrated_LUFS','input_i'), ('true_peak_dBTP','input_tp'),
        ('loudness_range_LU','input_lra')
    ]}


def audio(path, channels, meter=True):
    """Read one lossless 16-bit track, rejecting implicit conversion or edits."""
    streams = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)
    ]))['streams']
    if len(streams) != 1 or not (
        streams[0]['codec_name'] in ('flac','pcm_s16le')
        and streams[0]['sample_fmt'] == 's16'
        and streams[0]['channels'] == channels
        and int(streams[0]['sample_rate']) == RATE
    ):
        raise ValueError(f'Expected a {RATE} Hz, {channels}-channel PCM16 WAV or FLAC in {path}')
    pcm = subprocess.check_output([
        'ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-f','s16le','-'
    ])
    if len(pcm) != N * channels * 2:
        raise ValueError(f'Expected {N} frames in {path}')
    report = dict(channels=channels, pcm_s16le_sha256=hashlib.sha256(pcm).hexdigest())
    if meter:
        report.update(pickup(path))
    return np.frombuffer(pcm, '<i2').reshape(N, channels) / 32768, report


def write(dest, x, target, ceiling):
    """Static programme gain. Mastering leaves room for AAC transients."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.suffix.lower() not in ('.wav', '.flac'):
        raise ValueError('Expected a FLAC or WAV output file')
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        path = Path(td) / 'take.wav'
        shape = .80 * x / peak(x)
        wavfile.write(path, RATE, np.rint(shape * 32767).astype('<i2'))
        report = pickup(path)
        gain = min(target-report['integrated_LUFS'], ceiling-report['true_peak_dBTP'])
        shape *= 10**(gain/20)
        if not np.isfinite(shape).all() or peak(shape) > .999:
            raise ValueError('Recheck the bus levels')
        wavfile.write(path, RATE, np.rint(shape * 32767).astype('<i2'))
        if dest.suffix.lower() == '.flac':
            encoded = path.with_suffix('.flac')
            subprocess.run([
                'ffmpeg', '-v','error','-i',str(path),'-c:a','flac','-compression_level','8',
                '-map_metadata','-1','-bitexact',str(encoded)
            ], check=True)
            path = encoded
        pcm, report = audio(path, 2)
        if report['true_peak_dBTP'] > ceiling+.1 or pcm[-1].any():
            raise ValueError('Recheck peak or last frame')
        path.replace(dest)
    print(dest, report, flush=True)
    return pcm, report


class Take:
    def __init__(self, seed):
        self.x = np.zeros((N, 2))
        self.rng = np.random.default_rng(seed)
        self.u = self.rng.uniform

    def add(self, start, wave, level, pan=0):
        i = round(start * RATE)
        lo, hi = max(0, i), min(i + len(wave), N)
        if hi > lo:
            lr = np.sqrt([1-pan, 1+pan])*level
            self.x[lo:hi] += wave[lo-i:hi-i, None]*lr

    def noise(self, t, bottom, top):
        x = band(self.rng.standard_normal(len(t)), bottom, top)
        return x/peak(x)

    def hall(self, width=1.84, gain=.245):
        # Early reflections from the stage and a dark room with high-frequency loss.
        t = clock(width)
        impulse = []
        for side in (-1, 1):
            r = np.zeros_like(t)
            for k, dt in enumerate((.021,.029,.039,.049,.059,.071,.083,.095)):
                jitter = self.u(-.005,.005)
                r[round(RATE*(dt+jitter))] = (-1)**k * side * .30 * .86**k
            air = self.rng.standard_normal(len(t))
            room = band(air,120,5100)*np.exp(-7*t/width)
            room += band(air,1400,9900)*np.exp(-16*t/width)*.38
            room *= rise(t-.039,.041)
            impulse.append(room/np.linalg.norm(room) + r)
        send = self.x*.19 + self.x.mean(axis=1, keepdims=True)*.81
        ir = band(np.stack(impulse, axis=1), 100, 8100)
        self.x += gain * signal.oaconvolve(send, ir, axes=0)[:N]
