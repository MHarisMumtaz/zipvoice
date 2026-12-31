# ADR 002 — Benchmark and full-stream contract

Status: Pending

Evidence: [E0 smoke run](../experiments/e0.md) verifies scripted input and PCM tracing on two development prompts. The locked corpus, playback verification and qualification measurements are still pending.
Milestone: [1](../milestones/MILESTONE-01.md)
Dependencies: [001](001-isolated-research-baseline.md)

## Context
Low time to first audio and continuous playback are separate requirements. A fast WAV returned after end-of-input is not bidirectional streaming. Independent chunk synthesis may cause audible gaps or inconsistent prosody.

## Decision
Freeze a reproducible test set and event-driven harness before candidate tuning. Cover at least 100 held-out utterances: 30 Urdu, 30 Urdu-English, 15 English, 15 Arabic and 10 Malay, split from development/training data by text and speaker; use openly licensed or synthetic reference voices. Include January dates, 10 vs 3 and 10:30, phone digits, available/availability, names, pauses, revisions, long text, punctuation-free fragmented text, multi-script input, and cancellations. Measure baseline, pseudo-stream control, and full-stream candidates on identical hardware, voice references, precision, and input schedules, including bursty text and true starvation. Report M2 Mac and a named GPU separately; do not compare vendor figures to local timings as equivalent.

## Measurement contract
- TTFA: time from first speakable input to first playable PCM; separately report first byte, text buffering, model, codec, queue, and cold start. Report p50/p95 of repeated warm runs.
- Stream must emit audio before end-of-input on progressive tests. Record every input/chunk timestamp and frame offset. PCM offsets are monotonic; no duplicate, dropped or revised committed samples.
- Sustained RTF = compute/wall time per second of generated audio, reported with idle text wait removed and end-to-end wall time separately. Proposed qualification targets on a declared GPU: p95 warm TTFA <= 500 ms, sustained p95 RTF < 0.8, no unplanned buffer underrun longer than 80 ms when sufficient text is queued; target cancellation acknowledgement <= 150 ms. These are research objectives, not achieved measurements.
- Quality: per-language normalized CER/WER, exact dates/times/phone-digit accuracy, speaker similarity, blinded listening naturalness and boundary artifacts. Proposed non-inferiority targets vs original offline baseline: <= 2 percentage-point absolute CER/WER regression per target language, speaker-similarity drop <= 0.03 on the same evaluator, native listener mean naturalness within 0.3 on a five-point scale, and no critical changed dates/times/numbers in the fixed critical subset. Report uncertainty and failure cases. ASR is a proxy, not human listening approval.
- Track peak memory, throughput, output rate, no trailing phantom speech, cancellation, long-stream state bounds and true starvation separately. Publish hardware/context, repetitions and raw aggregate metrics without private data.

## Alternatives and consequences
Vendor-only latency claims or a one-off listening test are inadequate. All thresholds are proposed, frozen before final evaluation; any revision must be documented before looking at held-out results. Ambiguous values may wait for enough text rather than guess.

References: [VoXtream3 full-stream paper](https://arxiv.org/abs/2612.07804), [X2Streaming-TTS](https://arxiv.org/abs/2608.18661).
