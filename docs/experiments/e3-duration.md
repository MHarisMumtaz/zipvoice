# E3 closing-clause frame allocation

Test whether a larger closing Urdu allocation preserves the exact time in the best English-only schedule. Use the same mixed prompt, frozen checkpoint, voice reference, evaluator, seed 42, English-only penalty 3, window 72, hop 36, committed history 48 and 12 refinement steps. Budget three generations with a fixed 135-frame target. Transfer 0, 6 or 12 frames from the opening Urdu clause to the closing Urdu clause. This moves the English interval earlier while preserving its original 44 frames. The closing interval grows from 47 to 53 or 59 frames. The prior result motivates this allocation test, but it does not establish that too few frames caused the ambiguous minutes.

Require the zero-transfer WAV to match the prior English-only penalty-3 sample byte for byte. The speech screen checks that the opening appointment confirmation, full English availability phrase and closing 10:30 time all survive. Native listening remains necessary to confirm exact words and pronunciation. This is a full-text diagnostic with offline PCM decode. It tests redistribution of attention schedule boundaries, not alignment supervision or any model update.

```sh
export HF_HOME="$PWD/.data/hf"
export HF_HUB_OFFLINE=1
for shift in 0 6 12; do
  .data/setup/omnivoice/venv/bin/python experiments/e3.py .data/models/omnivoice .data/reference-smoke.wav .data/runs/e3-duration --case mixed --penalties 3 --bias-language en --final-frames-from-first "$shift"
done
.data/setup/asr/venv/bin/python experiments/e1_transcribe.py .data/models/e1-asr .data/runs/e3-duration --case mixed --variants bias-3-shift-0 bias-3-shift-6 bias-3-shift-12
```

Each generation runs in a fresh process. Measurements exclude setup and schedule construction. The model and evaluator use the [E1 pins](e1.md).

## Results

All three variants produced mono 24 kHz audio and completed all 135 target frames with the same rolling-window schedule. The zero-transfer WAV matched the prior penalty-3 output byte for byte. The generation checks found no unfilled codes or revisions to committed frames.

| Trial | Clause frame allocation (Urdu / English / Urdu) | First token commit | Generation and offline decode | Output duration | Total RTF |
| --- | --- | ---: | ---: | ---: | ---: |
| `v0.1.0-exp.17` control | 44 / 44 / 47 | 3.591 s | 10.659 s | 5.60 s | 1.90 |
| `v0.1.0-exp.18` transfer 6 | 38 / 44 / 53 | 3.193 s | 10.747 s | 5.60 s | 1.92 |
| `v0.1.0-exp.19` transfer 12 | 32 / 44 / 59 | 3.501 s | 11.062 s | 5.46 s | 2.03 |

All runs took longer than real time. The control was slower than the prior run even with identical PCM. These single-run timings do not establish a speed change versus earlier experiments. The [run evidence](e3-duration-data/) contains exact timings and transcripts.

## Speech screen and decision

The control again recovered the full English phrase and the Urdu hour, with unclear minutes. The six-frame transfer preserved “Please confirm your availability” and the hour, but the recognizer rendered the minutes as ten rather than the intended thirty in a malformed closing phrase. With the twelve-frame transfer, the transcript repeated parts of the opening Urdu clause and recovered neither the English phrase nor the closing time. The screen used automatic recognition without native listening.

Neither allocation passed the gate. This result does not support taking frames from the opening clause to solve the closing-time error. Retain the earlier English-only penalty-3 candidate for native review, and use additional mixed development prompts before selecting any further schedule changes. Continuous PCM and incremental text remain pending.
