# The Unsigned Line

An original score and sound design for *Before You Say Yes*. Both picture formats share the same 59.400 s master. Each stem begins at picture frame zero. The music and effects use oscillators, seeded noise, synthesized resonances and a pair of virtual rooms. They use no sampled recordings. The voice is a separate generated performance.

## Rebuild the master

Run from this directory with the three retained stems. Substitute their local paths if needed. The reference build used Python 3.13.5, NumPy 2.2.4, SciPy 1.15.3 and FFmpeg/ffprobe 7.1.5 on Linux.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 mix.py voice.flac music.flac foley.flac mix.wav levels.json
```

The inputs can also be 16-bit PCM WAV. Keep the narration mono and the other two stems stereo. Each must have 2,851,200 samples per channel at 48 kHz. The script centers narration and gently lowers the instruments and effects during speech. One overall gain adjustment keeps the dynamics intact. The report contains the SHA-256 of each decoded, interleaved, signed 16-bit little-endian stream and FFmpeg loudness measurements. File headers and FLAC compression choices do not affect these hashes.

To edit and regenerate the instrumental and effects performances, change the timed cues in `score.py` and `effects.py`. Both draw on acoustic functions in `studio.py`.

```sh
python3 score.py music.wav
python3 effects.py foley.wav
python3 mix.py voice.flac music.wav foley.wav mix.wav levels.json
```

The retained stems preserve the performance across changes to numerical libraries. The separate `sketch.py` tempo rehearsal was only for the rough cut.

## Listening guide

| Seconds | What to listen for |
|---|---|
| 0–2.50 | The air above the paper closes in. The pen never hits the page. |
| 2.50–12.20 | A–E–D on a struck plate rises an octave as the terrain unfolds. Bow attacks accelerate against a 120 bpm pulse. |
| 12.30–16.40 | A 485 ms silence interrupts the machinery. The joint then parts on two distinct pitches. |
| 16.40–24.50 | A water circuit and a turning quote wheel. The mechanism catches at 21.55, while the unresolved beat continues. |
| 24.50–31.50 | Three ascending registrations seat the fact in context at 25.50, 26.45 and 27.45. |
| 31.50–39.80 | Seven ratchet teeth run across the stereo field. The new consent seats at 36.65. |
| 39.80–48.40 | At 42.35 a single spring releases. The original motif continues. The earlier record folds back into place. |
| 48.40–59.40 | Contact finally comes at 52.57 as the pen meets the desk. A–E–D returns over a D major chord with an added ninth. |
