# Carry the Line

The continuous score in G for *Before You Say Yes*, the illustrative budget approval edition. B–A–D–G on piano leads the pen into the world of the order. Bowed strings and mallets pick up speed on the operating floor. The pulse continues through the buyer revision mismatch. When the buyer accepts C, a soft pair of ascending notes answers the earlier falling alarm. At 42.35 s one upper note moves from E to E-flat as the extension evidence is pulled. At 46.85 s a brass latch seats beneath a quieter return of the two notes as fresh evidence supports the revised deadline. The opening phrase returns when the human decision maker signs the budget approval. The music ends on G6/9.

The instruments use synthesized string modes, detuned oscillators, tuned percussion, noise and stereo room responses. The physical effects adapt the earlier film’s original foley. Added metal tension carries over the revision cut. The paper rustle recedes beneath the fresh evidence cue. The pen touches down at 50.00 s. The final gesture at 52.10–52.47 s follows the lift and return to dot the i in Morris. After the pen leaves, two rubber impressions finish the page. The previous pen roll is removed. The retained voices are separate generated performances.

## Rebuild either language

From this directory use Python 3 with NumPy, SciPy, FFmpeg and ffprobe. The reference build used Python 3.13.5, NumPy 2.2.4, SciPy 1.15.3 and FFmpeg 7.1.5 on Linux.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p /tmp/sign-audio
for lang in en cmn; do
  python3 mix.py "../$lang.flac" music.flac foley.flac "/tmp/sign-audio/$lang.wav" "/tmp/sign-audio/$lang.json"
  cmp "$lang.json" "/tmp/sign-audio/$lang.json"
done
```

Each input begins on picture frame zero. Each WAV is 59.400 s, 48 kHz, stereo, 16-bit PCM. The receipts give SHA-256 over raw interleaved signed 16-bit little-endian samples, native-channel meter readings and minimum stereo RMS in 100 ms windows at 50 ms intervals. The two languages use their own sidechain. It looks 75 ms ahead, ducks the music by up to 4.6 dB and releases over a 290 ms time constant. The effects duck less to keep the physical cues audible. One static trim targets −16 LUFS and leaves headroom for AAC.

## Regenerate the two shared stems

```sh
python3 score.py /tmp/sign-audio/music.flac
python3 effects.py ../../before/sound/foley.flac /tmp/sign-audio/foley.flac
```

Use the regenerated paths in the mix command to test a new edit. The retained stems preserve the original performance across numerical library changes.

## When B and C fail to fit

At 12.51 s two pitches rise and stop a semitone apart. Six increasingly close clicks lead into the split. At 14.234 and 14.400 s a short falling pair of notes marks the mismatch. The motor sound and the falling tones share the mechanical character of the order. The previous broad scrape drops by 20.9 dB at the centre of the cue. The music continues under the rejection.

[The effect](mismatch.py) is part of the normal stem build above. The [picture comparison](pictures.json) documents the earlier mismatch edit [1fa6b71](https://github.com/andydrewie/world-standards-engine/tree/1fa6b715bb507c9c5481db2dd4b22c6886587614/media/sign). Its original [audio-only recut](recut.py) kept the image stream unchanged. Use the [current film build](../render.sh) to reproduce the new picture and sound together.

## Hearing what changed

The [reply](release.py) reverses the rejection’s B–D pitch order, moving up from D5 to B5. The first note lands at 36.830 s and the second at 37.060 s. Two closely tuned modes and a quieter lower octave give each strike a rounded attack and brief decay. The same pair returns about 5 dB softer at 46.830 and 47.060 s.

The build adds the reply after the mismatch pass. The two replies occupy 36.830–37.787 s and 46.830–47.787 s. The B/C alarm stays unchanged.

## Two seals on the paper

The [stamp sounds](stamp.py) land on the first visible frames of the [two impressions](../pen/return.cpp). At 30 fps, with zero-based frame numbers, the larger LINE-07 seal appears on frame 1599 (53.300 s). The smaller Morris seal follows seven frames later on frame 1606 (53.533… s). The first contact flexes the paper and compresses a rubber pad. The second answers a little higher and lighter. Both leave a short, soft pop as the ink releases.

The effects build adds these two original synthesized strikes last. Each occupies at most 227 ms, including the short reflections from the desk. Every decoded effects sample outside those intervals matches the previous stem. The music and voices are unchanged. The complete mixes are mastered separately for each language.

## Check the six notes in the exported videos

Run `python3 audition.py /tmp/line07-signed/output` here to regenerate the [measurements](tones.json). The check decodes the mono fold-down of each cut. It measures the strongest frequency within 20 Hz of each expected pitch in a 105 ms Hann window. Values are in dB relative to a full-scale sample, using the FFT magnitude divided by window length. A low reading flags a possible missing cue. Other instruments can share a pitch, so this check complements listening.
