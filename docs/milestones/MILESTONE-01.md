# Milestone 1 — Streaming architecture and unchanged-weight baseline

Status: Pending | First candidate family: v0.1.0-exp.N

[E0 baseline smoke experiment](../experiments/e0.md) · [E1 frozen-weight block diagnostic](../experiments/e1.md)

## Objective
Prove the baseline, build a standalone streaming path, and measure how far an architecture-only adaptation of frozen OmniVoice weights can go. Do not train or silently change checkpoint weights.

## ADRs (implementation order)

| ADR | Deliverable |
|---|---|
| [001 — Isolated and pinned research environment](../adr/001-isolated-research-baseline.md) | Reproducible local runtime and original model baseline |
| [002 — Benchmark and full-stream contract](../adr/002-streaming-contract-and-benchmarks.md) | Fixed benchmark corpus and timing harness |
| [008 — Training-free experiment protocol](../adr/008-training-free-streaming-experiments.md) | VoXtream3 reference and predeclared inference-only hypotheses |
| [003 — Block-causal masked diffusion](../adr/003-block-causal-diffusion.md) | Frozen-weight architectural candidate |
| [004 — Stateful incremental text and codec output](../adr/004-stateful-text-and-codec-stream.md) | Text push, PCM drain, continuity and cancel tests |

## Tasks

- [ ] Pin upstream code, checkpoint, codec and tokenizer revisions; hash artifacts; establish standalone Python/uv environment. Inspect exact source and tensor shapes rather than assume defaults. No changes to Guftara services or environment.
- [ ] Record baseline offline speech and latency plus a clause-queued pseudo-stream control; run on the same device and reference voice. Implement a standalone harness that feeds timestamped fragments, consumes PCM and measures playback.
- [ ] Pin and benchmark unmodified VoXtream3 as the primary full-stream reference, including Urdu and Urdu-English. Audit its incremental text iterator, language/phoneme frontend, scheduling, persistent acoustic state and Mimi decoding. Measure actual timestamped input starvation, not only a complete string yielded word by word. Benchmark ZONOS3-Mini optionally; keep both separate from OmniVoice and copy no incompatible weights or phoneme embeddings.
- [ ] Audit OmniVoice's codec safe emission, positional layout and duration/alignment contracts before acoustic changes. Record minimum decoder lookahead and first safe PCM delay. Predeclare experiment trial/compute limits under ADR 008.
- [ ] Prototype acoustic block generation with causal attention across blocks, bounded within-block diffusion, immutable completed acoustic history, and stable positional/speaker conditioning. Start with unmodified weights. Compare full-text/block output first, then incomplete-text input.
- [ ] Prototype incremental text ingestion with pronunciation-safe commit points, text-to-frame alignment/end-of-stream decisions, bounded state and causal or overlap-aware codec decoding. Prove that decoder output does not revise previously committed audio.
- [ ] Run unit, prefix-invariance, end-to-end audio timing, pronunciation, continuity, interruption and long-run tests. Record successes and failures. Tag and push each tested candidate; do not merge any model into Guftara.

## Acceptance and handoff

Exit this milestone with a reproducible offline baseline, a VoXtream3 full-stream reference report, and at least one measured frozen-weight streaming candidate with failure analysis. Acceptance requires an auditable causal mask, no hidden future-text access, one continuous PCM stream, and tests showing initial audio appears before the final input event. A candidate that fails quality/latency is still a documented experiment, not a qualified release. Diagnose attention, alignment/duration, codec state and throughput to select the next training-free experiment in Milestone 2. Never invent a pass or drop a failed comparison.

Deliverables: pinned manifest, source/configs, evaluation corpus/manifests, benchmark reports (including environment and per-language data), candidate tags, and completed ADR evidence links. CPU/Mac smoke tests are not a substitute for measured CUDA performance.
