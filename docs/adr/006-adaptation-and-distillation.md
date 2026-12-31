# ADR 006 — Matched adaptation and distillation comparison

Status: Deprecated
Superseded by: [008 — Training-free streaming experiments](008-training-free-streaming-experiments.md)
Milestone: [2](../milestones/MILESTONE-02.md)
Dependencies: [002](002-streaming-contract-and-benchmarks.md), [003](003-block-causal-diffusion.md), [004](004-stateful-text-and-codec-stream.md), [005](005-weight-space-programming.md)

## Context
This proposal was superseded before implementation because the research direction excludes fine-tuning, training and distillation. The original proposal is retained below as history; none of its training work is authorized. Use ADR 008 instead.

An architecture-only mask change and direct weight edits may degrade speech because original training was non-causal. A conventional adaptation control is required to assess WSP honestly.

## Decision
Compare pinned original offline model, unchanged-weight causal model, WSP candidates, and targeted conventional adaptation of the same architecture on fixed licensed data. Prefer small parameter-efficient adapters on identified attention/conditioning layers; freeze unrelated layers and codec initially. Train with block-causal masks and simulated asynchronous text prefixes, supervising acoustic token prediction and online alignment/end decisions; use original offline model as teacher only where license permits and ensure no future text enters student inference. Validate across all target languages and identities; optionally distill reduced-step generation after quality meets gates. Record data provenance, split, objectives, trainable fraction, seed, precision, compute, checkpoints and hyperparameters. Match budgets where possible; report differences transparently. No paid GPU booking or large training run until explicitly scoped and authorized.

## Alternatives
Full retraining (expensive, catastrophic forgetting); unmeasured prompt/wrapper changes (no causal model adaptation); choose WSP regardless of outcome (scientifically invalid).

## Consequences and verification
Use dedicated development and locked held-out sets, report per-language behavior and tradeoffs; include WSP with/without optional targeted fine-tuning as separately labeled candidates if considered. Do not claim WSP success from ordinary gradient training. Reject models that meet latency but lose pronunciation/voice identity.

Reference: [CaDiS](https://arxiv.org/abs/2611.38447).
