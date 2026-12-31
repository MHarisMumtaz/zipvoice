# Milestone 1 — Streaming architecture and unchanged-weight baseline

Status: Pending | First candidate family: v0.1.0-exp.N

## Objective
Prove the baseline, build a standalone streaming path, and measure how far an architecture-only adaptation of frozen OmniVoice weights can go. Do not train or silently change checkpoint weights.

## ADRs (implementation order)

| ADR | Deliverable |
|---|---|
| [001 — Isolated and pinned research environment](../adr/001-isolated-research-baseline.md) | Reproducible local runtime and original model baseline |
| [002 — Benchmark and full-stream contract](../adr/002-streaming-contract-and-benchmarks.md) | Fixed benchmark corpus and timing harness |
| [003 — Block-causal masked diffusion](../adr/003-block-causal-diffusion.md) | Frozen-weight architectural candidate |
| [004 — Stateful incremental text and codec output](../adr/004-stateful-text-and-codec-stream.md) | Text push, PCM drain, continuity and cancel tests |

## Tasks

- [ ] Pin upstream code, checkpoint, codec and tokenizer revisions; hash artifacts; establish standalone Python/uv environment. Inspect exact source and tensor shapes rather than assume defaults. No changes to Guftara services or environment.
- [ ] Record baseline offline speech and latency plus a clause-queued pseudo-stream control; run on the same device and reference voice. Implement a standalone harness that feeds timestamped fragments, consumes PCM and measures playback.
- [ ] Benchmark ZONOS3-Mini as a comparison where feasible; assess VoXtream3's full-stream architecture and language/phoneme frontend. Use the official repositories and weights only within their rights. Avoid a dependency on either model.
- [ ] Prototype acoustic block generation with causal attention across blocks, bounded within-block diffusion, immutable completed acoustic history, and stable positional/speaker conditioning. Start with unmodified weights. Compare full-text/block output first, then incomplete-text input.
- [ ] Prototype incremental text ingestion with pronunciation-safe commit points, text-to-frame alignment/end-of-stream decisions, bounded state and causal or overlap-aware codec decoding. Prove that decoder output does not revise previously committed audio.
- [ ] Run unit, prefix-invariance, end-to-end audio timing, pronunciation, continuity, interruption and long-run tests. Record successes and failures. Tag and push each tested candidate; do not merge any model into Guftara.

## Acceptance and handoff

Exit this milestone with a reproducible offline baseline plus at least one measured frozen-weight streaming candidate and failure analysis. Acceptance requires an auditable causal mask, no hidden future-text access, one continuous PCM stream, and tests showing initial audio appears before the final input event. A candidate that fails quality/latency is still a documented experiment, not a qualified release. Diagnose whether failures originate in attention, alignment/duration, codec state, or throughput; decide what to adapt in Milestone 2. Never invent a pass or drop a failed comparison.

Deliverables: pinned manifest, source/configs, evaluation corpus/manifests, benchmark reports (including environment and per-language data), candidate tags, and completed ADR evidence links. CPU/Mac smoke tests are not a substitute for measured CUDA performance.
