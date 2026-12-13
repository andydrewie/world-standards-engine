# Carry the Line

The continuous score in G for *Before You Say Yes*, the illustrative budget approval edition. B–A–D–G on piano leads the pen into the world of the order. Bowed strings and mallets pick up speed on the operating floor. The pulse continues through the buyer revision mismatch. At 42.35 s one upper note moves from E to E-flat as the extension evidence is pulled. At 46.85 s a brass latch seats as fresh evidence supports the revised deadline. The opening phrase returns when the human decision maker signs the budget approval. The music ends on G6/9.

The instruments use synthesized string modes, detuned oscillators, tuned percussion, noise and stereo room responses. The physical effects adapt the earlier film’s original foley. Added metal tension carries over the revision cut. The paper rustle recedes beneath the fresh evidence cue. The pen now touches down at 50.00 s, pauses after the name and draws a last stroke at 52.10–52.47 s. The previous pen roll is removed. The retained voices are separate generated performances.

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

At 12.51 s two pitches rise and stop a semitone apart. Six increasingly close clicks lead into the split. At 14.234 and 14.400 s a short falling pair of notes marks the mismatch. The motor sound and the falling tones share the mechanical character of the order. The previous broad scrape drops by 20.9 dB at the centre of the cue. The music and both narration stems stay unchanged.

[The effect](mismatch.py) is part of the normal stem build above. The [picture comparison](pictures.json) records the identical H.264 payloads in this release and the earlier signed cut. To reproduce just the audio change in a full checkout, supply the ten previous MP4s and six subtitle files at [7adc9ea6](https://github.com/andydrewie/world-standards-engine/tree/7adc9ea6cf35372f9f341c2193c3b9c82fa82bac/before), plus the two new WAV mixes. Use a new destination.

~~~sh
python3 recut.py /path/to/previous/before /tmp/sign-audio /tmp/sign-recut
python3 audition.py /tmp/sign-recut
python3 ../check.py /tmp/sign-recut
~~~

The cue check measures a 105 ms window near each tone after decoding the actual AAC mix to mono. It uses a Hann window and a ±20 Hz band at each onset. The old mixes fail the −34 dB spectral threshold on both notes. The [new measurements](tones.json) cover all ten files. These signal checks complement listening to the dialogue in each language.
