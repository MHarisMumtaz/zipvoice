# Larger acoustic commits for PCM delivery

Test whether committing 48 or 60 frames from a fixed 72-frame rolling window reduces interruptions compared with the 36-frame hop. Keep the 12-step opening, eight steps on later windows, 48-frame committed history, 16-frame codec holdback, checkpoint, seed and mixed text fixed. The longer hop releases more PCM after the first window, at the cost of leaving fewer frames eligible for revision. At the pinned frame rate the first chunk should contain 1.28 or 1.76 seconds of PCM, compared with 0.80 seconds for the prior control.

Budget four generations: two hop sizes on the synthetic E0 reference and two on the local Urdu reference. Compare to the saved 36-frame traces and PCM. Require contiguous offsets, stable committed samples, a shorter simulated gap and a listening check for the opening, English clause and exact Urdu time before adopting another default. All text is supplied at the start. No extra playback delay is added to the experiment.

## Synthetic-reference results

| Trial | Commit size | First PCM ready | First chunk | Longest simulated gap |
| --- | ---: | ---: | ---: | ---: |
| [Saved control](pcm-first-window.md) | 36 frames | 2.074 s | 0.80 s | 0.590 s |
| `v0.1.0-exp.27` | 48 frames | 2.002 s | 1.28 s | 0.172 s |
| `v0.1.0-exp.28` | 60 frames | 2.214 s | 1.76 s | 0.000 s |

Both new trials produced contiguous PCM before the final acoustic block and reached their expected lengths. Verification of emitted samples against longer decodes found a maximum difference of one signed PCM level. The guard did not rewrite any emitted samples.

A zero simulated gap in the synthetic reference is one trace result. It does not prove continuous playback for another voice, text, or run. The stream still uses a complete text prompt and a bounded re-decoding test harness. Defaults are unchanged.

The synthetic-reference recognizer recovered 10:30 in both new runs, but did not clearly recover the full English phrase. These runs support testing longer commits for delivery, with a separate need for listening checks.

[Timing traces](pcm-commit-size-data/). Use the earlier terminal command with `--steps 8 --first-window-steps 12 --hop-frames 60` and a fresh output directory to try the new commit size.
