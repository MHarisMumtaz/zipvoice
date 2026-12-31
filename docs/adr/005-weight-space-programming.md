# ADR 005 — Reproducible weight-space program

Status: Pending
Milestone: [2](../milestones/MILESTONE-02.md)
Dependencies: [003](003-block-causal-diffusion.md), [004](004-stateful-text-and-codec-stream.md)

## Context
Weight-space programming is promising but not established as a general replacement for training. Streaming requires a causal architecture and a learned behavior; editing weights cannot recover unavailable future text.

## Decision
Study the unchanged-weight streaming failures and form explicit hypotheses about relevant layers. Start with small, deterministic programs that inspect tensor shapes, norms, attention behavior, and activation differences under offline vs causal masks; then apply bounded sparse or low-rank structured edits to selected layers (e.g. Q/K/V/O projections or conditional gates), preserving frozen base tensors and speaker/codec embeddings unless evidence justifies changing them. Do not directly copy incompatible pretrained weights from other models. Define a no-backprop direct-edit track; label any data-driven fitting/optimization separately. Save source edit scripts and human-readable delta manifests that recreate byte-identifiable checkpoints from pinned weights. Measure changed parameters, norms, precision stability, compute budget, baseline/control results, and compare ablations with identity/size-matched changes. Use development data only for decisions.

## Alternatives
Arbitrary manual tensor edits (not reproducible); conventional backprop only (needed as controlled comparator); full model retraining (expensive and risks forgetting). WSP is an experiment, not a promise of improved performance.

## Consequences and verification
Ensure finite tensors, shape/parameter invariants, exact reproducibility and reversible rollback. Run the causal/PCM suite and per-language evaluation for each candidate; record failed candidates without model promotion. Stop WSP expansion if repeated targeted edits fail to improve the development baseline within the agreed compute budget.

References: [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/), [Systematic Study into WSP](https://arxiv.org/abs/2612.48142).
