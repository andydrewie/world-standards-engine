# Fold · music and effects

A four-note phrase on a felt bar gives the film a musical identity. The last phrase settles on the tonic when a human takes responsibility. Written in D at 96 beats per minute, the 24 bars run for exactly one minute.

Both stems are original procedural audio for this film. No recordings, sound libraries, third-party music, identifiable voices or private material were sampled. The string, tuned bar, paper and workshop sounds are illustrations. They do not document a location, actual machine or business action. No new project license is asserted.

## Rebuild

Run `OPENBLAS_NUM_THREADS=1 python3 score.py /tmp/fold` with NumPy, SciPy and FFmpeg available. Edit the voicings, motif, onset times and envelopes in `score.py`. The random seed fixes the variations in hammer, surface and room detail. Both outputs begin at picture zero. Retain the delivered waveforms for exact sample identity across platforms.

| Time | Sound |
| --- | --- |
| 0–5 s | Glass and felt over diffuse surf. |
| 5–13 s | Workshop air and a paperboard lid, matched to the 5.13 s lift and 8.66 s landing. The metering pulse follows the bead until the applicator rises. |
| 13–18 s | The theme thins and the music drops 4.2 dB for the mismatch. |
| 18–34 s | A broken chord repeats as the evidence comes into view. A shorter card contact marks the request. The music drops 4.8 dB for this handoff. |
| 34–44 s | The two answers get matching, opposite-position card sounds. Neither receives a success chime. |
| 44–60 s | Two quiet contacts bring the versions together. The motif returns over the ending. |

## Monitoring

The sound pass compared individual stems and a mono listening copy with the English narration. The first paper effect was too prominent. Later passes shortened the sliding sound, varied the contacts and raised the quieter music against speech. These tests are separate from loudness and true-peak checks of the final encoded film.

The reference render used Python 3.13.5, NumPy 2.2.4, SciPy 1.15.3 and FFmpeg 7.1.5. Each stereo 16-bit PCM file contains 2,880,000 frames at 48 kHz. FFmpeg loudnorm measured the following input levels.

| Stem | Integrated | True peak | Range |
| --- | ---: | ---: | ---: |
| music.wav | −30.13 LUFS | −14.52 dBTP | 6.80 LU |
| foley.wav | −38.36 LUFS | −17.48 dBTP | 14.50 LU |
