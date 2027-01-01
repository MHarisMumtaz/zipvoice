# Committed-frame PCM diagnostic

This is the first codec implementation under [ADR 004](../adr/004-stateful-text-and-codec-stream.md). Pass finalized acoustic frames directly from the rolling sampler to a PCM sink. Start with 16 codec frames (640 ms at the pinned 24 kHz codec's 960-sample hop) of right-context holdback, above E0's measured 375 ms on one input. Never pass the sampler's mutable draft to the codec.

Decode the committed prefix again at each acoustic advance and release only the portion older than the holdback. Final acoustic completion flushes the remainder. Validate all previously emitted samples against the newly decoded prefix and stop on drift beyond one signed 16-bit PCM level. Never replace the bytes already sent. Keep the reference decoder simple and cap each run at 200 acoustic frames: recomputing the full committed prefix is useful for checking correctness but is not a long-session codec.

Record acoustic commits, PCM sample offsets and availability time, and estimated gaps with a zero-prebuffer playback simulation. A live player can read raw signed 16-bit mono PCM on standard input. This diagnostic supplies all text before generation, leaves waveform-wide postprocessing out, and does not measure audible system playback or establish full-stream text-to-speech.

Use the saved E0 synthetic-reference prompts with the unrestricted rolling configuration (72-frame window, 36-frame hop, 48-frame history and 12 steps). Require a nonempty PCM chunk before the last acoustic commit on both prompts, a contiguous PCM sequence with full final length, and drift within one PCM level. The right-context holdback is a hypothesis tested by these runs, not a proof of the pinned decoder's receptive field.

## Results

The M2 Pro produced raw PCM before the final acoustic block for both prompts. With 16 frames of holdback, both runs emitted the full sequence of contiguous samples at 24 kHz, and the final decodes matched every previously emitted sample exactly. The codec decoded on CPU while the acoustic model used MPS.

| Case | First PCM ready | Final acoustic commit | Longest simulated gap |
| --- | ---: | ---: | ---: |
| Urdu | 1.930 s | 3.561 s | 0.973 s |
| Urdu-English | 1.708 s | 5.618 s | 1.213 s |

The first chunk in both cases contained 0.80 seconds of PCM. Start time is immediately before acoustic generation. Gap is a buffer simulation based on PCM availability, not a recording of playback. These results validate PCM delivery on the two studied prefixes. The gaps rule out continuous playback under a zero-prebuffer policy on these runs. Longer streams, safe bounded decoder state, live text and cancellation remain open.

Experimental version: `v0.1.0-exp.22`. Checkpoint, tokenizer and Python environment use the [E0 pins](e0.md). [Raw synthetic-reference traces](pcm-commit-data/).

## Run locally

From the ZipVoice root, use the existing OmniVoice environment and the installed SoX `play` command:

```sh
set -o pipefail
export HF_HOME="$PWD/.data/hf"
export HF_HUB_OFFLINE=1
.data/setup/omnivoice/venv/bin/python experiments/pcm_stream.py \
  .data/models/omnivoice .data/reference-smoke.wav .data/runs/pcm-commit-play \
  --case mixed --stdout-pcm |
  play -q -t raw -r 24000 -e signed-integer -b 16 --endian little -c 1 -
```

The player receives PCM as each committed prefix becomes available. The JSON trace and WAV are written to the output directory. For a local Urdu voice, replace the reference WAV and pass `--reference-transcript` with its matching transcript file. To run only the non-playing validation, omit `--stdout-pcm` and the pipe. The emitter regression tests run with `.data/setup/omnivoice/venv/bin/python -m unittest discover -s tests`.

The [step-budget comparison](pcm-step-budget.md) explains the optional `--steps` argument and the measured gap and prebuffer tradeoffs.
