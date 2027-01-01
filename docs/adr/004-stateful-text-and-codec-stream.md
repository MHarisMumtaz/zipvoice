# ADR 004 — Stateful incremental text and codec output

Status: Pending

Evidence: [Committed-frame PCM diagnostic](../experiments/pcm-commit.md) verifies full-text acoustic commits, guarded PCM prefix emission and final flush on two short prompts. Continuous playback and incremental text remain pending.
Milestone: [1](../milestones/MILESTONE-01.md)
Dependencies: [002](002-streaming-contract-and-benchmarks.md), [003](003-block-causal-diffusion.md)

## Context
A user needs to hear speech as text arrives. A causal acoustic model alone is insufficient: text normalization, durations, codec lookahead and playback buffers can introduce gaps or mispronunciation.

## Decision
Follow [ADR 008](008-training-free-streaming-experiments.md) for training-free scheduling and alignment hypotheses. Study VoXtream3's session behavior without assuming its phoneme vocabulary, embeddings, positional scheme or Mimi codec can replace OmniVoice's unchanged interfaces. Inspect codec safe emission before implementing the acoustic candidate. Revisions may affect only uncommitted text. Causality tests replay identical input histories and randomness up to a cutoff, then vary later input; audio emitted before the cutoff must remain identical.

Expose an independent full-stream session contract: start with reference/config, push text fragments with sequence numbers, explicitly finish input, emit ordered PCM frames with monotonic offsets and cancel. Keep a bounded text prefix buffer and avoid committing unfinished words, ambiguous numbers/dates or abbreviations. Select a safe read/write policy using a small configurable lookahead, stable cross-script phonemes, online alignment/duration and end-token logic; do not guess future text. The model must carry reference and acoustic history across blocks. Inspect codec receptive field; implement causal or bounded-context decoding with fixed overlap/state and safe emission boundaries. Only flush the tail on final input. A short PCM playback buffer handles jitter; do not hide multi-second gaps with artificial silence, repeated fillers or independently stitched WAVs. Support backpressure, input starvation, end-of-turn, invalid fragments and interruption; cancellation drops unplayed frames and releases state.

## Alternatives
Chunk HTTP WAV concatenation (not genuine streaming); output-only streaming with full text (useful comparator, not the goal); per-word independent synthesis (poor prosody); full future text lookahead (violates causal input).

## Consequences and verification
Tests must prove identical committed prefixes under changed future input, no silent sample gaps or duplicate offsets, bounded memory on long text, numeric/Urdu-English pronunciation integrity, explicit final flush, and stop/cancel without trailing audio. Starvation is not a model underrun. Record declared codec lookahead and first safe audio timestamp.

Reference: [VoXtream3](https://arxiv.org/abs/2612.07804), [X2Streaming-TTS speech-state inheritance](https://arxiv.org/abs/2608.18661).
