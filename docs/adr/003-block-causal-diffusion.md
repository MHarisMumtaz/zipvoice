# ADR 003 — Block-causal masked diffusion

Status: Pending

Evidence: [E1 full-text diagnostic](../experiments/e1.md) measured two frozen-weight block schedules. The diagnostic verifies ordered and immutable acoustic commits. Incremental text, intelligibility and continuous PCM gates remain open.
Milestone: [1](../milestones/MILESTONE-01.md)
Dependencies: [001](001-isolated-research-baseline.md), [002](002-streaming-contract-and-benchmarks.md)

## Context
OmniVoice predicts a masked acoustic token grid with bidirectional context. Earlier audio cannot be emitted irreversibly if later text or acoustic tokens can revise it. Merely streaming an already generated WAV does not solve this.

## Decision
Follow [ADR 008](008-training-free-streaming-experiments.md): this is experiment E1 with original weights, not a prerequisite to fine-tuning. Audit codec and online alignment feasibility early. If strict block masking fails, compare the bounded rolling-window alternative E2; keep the failure visible.

Preserve the upstream text embeddings, acoustic codebooks, reference conditioning and weights initially. Prototype a block-causal inference mode: committed past acoustic blocks and available text/prompt are visible; future acoustic blocks and not-yet-received text are unavailable; within each active block use bounded iterative refinement with parallel token predictions. Commit finalized frames once, carry position/speaker state, and progress block-by-block. Explicitly verify whether the codec and existing text/audio layout allow safe caching; do not reuse stale KV state from bidirectional attention. First expose complete text, then enforce incremental text visibility with ADR 004. Sweep modest block sizes/diffusion steps on development data; preserve original mask/full-utterance path for comparisons.

## Alternatives
Autoregressive replacement (larger change, may lose language/voice quality); independent phrase syntheses (control, not full streaming); inference attention-mask change alone (first experimental candidate, not a demonstrated solution). Study VoXtream3's streaming scheduling and ZONOS3-Mini's efficient codec generation as design references, never transplant incompatible weights.

## Consequences and verification
Frozen weights may fail because training expected future context. Verify attention masks and prefix invariance using changed suffixes, immutable emitted frames, stable alignment and no data leakage. Report intelligibility, artifacts and latency; identify adaptation targets for Milestone 2. Architectural success is not inferred from shape checks.

References: [OmniVoice streaming discussion](https://github.com/k2-fsa/OmniVoice/issues/77), [CaDiS offline-to-streaming diffusion](https://arxiv.org/abs/2611.38447), [VoXtream3](https://github.com/herimor/voxtream), [ZONOS3-Mini](https://huggingface.co/Zyphra/ZONOS3-Mini).
