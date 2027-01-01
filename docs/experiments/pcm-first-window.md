# PCM refinement budget by window

Test whether preserving the 12-step opening and using eight steps for subsequent windows reduces the gap without changing the audio already committed from the opening. Compare with the original fixed 12- and 8-step controls. Use the same frozen checkpoint, full mixed prompt, seed 42, 72-frame window, 36-frame hop, 48-frame acoustic history and 16-frame codec holdback. The budget is one new generation per reference. Run the public synthetic reference and a separate, local approved Urdu reference.

Require contiguous PCM and within-one-LSB stability against later decodes. Compare the first emitted samples byte for byte with the fixed 12-step control. This checks only the 0.80 seconds emitted from the first commit. A longer opening can cross that commit boundary, so only listening can establish whether the complete opening improved. Report the initial PCM time and largest simulated gap without assuming continuous playback.

## Synthetic-reference results

The first 19,200 samples (0.80 s) matched the fixed 12-step control byte for byte. The run preserved contiguous PCM and zero drift. The first PCM was ready at 2.074 s and the longest simulated gap was 0.590 s, compared with 2.014 s and 1.198 s for the fixed 12-step control. These single-run timings are not device playback measurements. The Urdu-mode automatic transcript retained the closing 10:30 and did not clearly recover English, as with the synthetic fixed-step controls.

The first emitted chunk is stable under the split budget on this example. This result does not qualify the whole opening or make playback continuous. The default stays 12 steps for each window.

Run the prior PCM command with `--steps 8 --first-window-steps 12`. Use a fresh output directory for comparisons.

Experimental version `v0.1.0-exp.26`. [Timing trace](pcm-first-window-data/mixed.json) · [Fixed-step controls](pcm-step-budget.md)

The [larger-commit diagnostic](pcm-commit-size.md) keeps this refinement schedule and tests delivering more PCM in the opening chunk.
