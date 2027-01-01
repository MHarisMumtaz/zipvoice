# PCM delivery with a lower refinement step budget

Test whether a lower fixed refinement budget reduces the playback interruption after the first PCM chunk. Compare 12 steps (control), 8 steps and 6 steps on the E0 mixed development prompt. Use the same frozen weights, seed 42, target duration, 72-frame rolling window, 36-frame hop, 48-frame committed history and 16-frame codec holdback. Only the step count changes within each reference. Run one generation per configuration with the synthetic E0 reference. A separate, local-only pass uses the listener-approved Urdu reference.

Measure first PCM ready, maximum zero-buffer gap, and how much initial prebuffer would have prevented every gap in each trace. Require identical committed sample offsets and within-one-LSB decoded prefix stability. Screen the complete English phrase and the exact Urdu 10:30 time using the same automatic recognizer. A lower step budget can advance only if it reduces the gap while retaining both content checks and is confirmed by listening. All runs supply full text before generation.

## Synthetic-reference results

| Trial | Steps per window | First PCM ready | Longest simulated gap | Extra start delay for no gaps in trace |
| --- | ---: | ---: | ---: | ---: |
| `v0.1.0-exp.23` control | 12 | 2.014 s | 1.198 s | 1.917 s |
| `v0.1.0-exp.24` | 8 | 1.439 s | 0.521 s | 0.537 s |
| `v0.1.0-exp.25` | 6 | 1.046 s | 0.224 s | 0.224 s |

All emitted PCM before the final acoustic commit and retained full sample length, contiguous offsets and zero drift. The start-delay metric asks how much later playback would have to begin to absorb all late packets in the observed run without inserting silence. It is retrospective and does not select a startup buffer or guarantee performance on subsequent runs. These single-run M2 Pro timings start immediately before acoustic generation and measure PCM availability, not audio device playback.

The synthetic-reference transcripts contain 10:30 in all three runs and omit the English availability clause in all three, including the control. These runs demonstrate a shorter output gap at lower step counts. They do not support changing the default based on content. Keep 12 as the default and use `--steps` for experiments.

```sh
export HF_HOME="$PWD/.data/hf"
export HF_HUB_OFFLINE=1
for steps in 12 8 6; do
  .data/setup/omnivoice/venv/bin/python experiments/pcm_stream.py \
    .data/models/omnivoice .data/reference-smoke.wav ".data/runs/pcm-step-budget/synthetic/$steps" \
    --case mixed --steps "$steps"
done
```

[Trace files](pcm-step-budget-data/) use the frozen [E0 model and environment](e0.md).

The [split-budget experiment](pcm-first-window.md) preserves the original refinement budget for the first window and lowers it for subsequent windows.
