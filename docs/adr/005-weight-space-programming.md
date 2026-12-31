# ADR 005 — Reproducible weight-space program

Status: Pending
Milestone: [2](../milestones/MILESTONE-02.md)
Dependencies: [003](003-block-causal-diffusion.md), [004](004-stateful-text-and-codec-stream.md)

## Context
Weight-space programming is unproven for this conversion. Streaming requires causal inference and suitable generation behavior; editing weights cannot recover unavailable future text. Under ADR 008 this is an optional training-free experiment, not a prerequisite for qualifying an unchanged-weight inference method.

## Decision
Study the unchanged-weight streaming failures and form explicit hypotheses about relevant layers. Inspect tensor shapes, norms, attention behavior and activation differences; then optionally apply bounded deterministic analytical sparse or structured edits to selected layers. Preserve base tensors and speaker/codec embeddings unless evidence justifies changing them. Copy no incompatible pretrained weights. No backpropagation, fitting deltas to examples, learned low-rank factors, or derivative-free model training is permitted. Save scripts and delta manifests that recreate byte-identifiable checkpoints on the pinned software/device stack. Measure changed parameters, norms, precision stability, compute budget and baseline/control results; compare identity and size-matched perturbations. Development examples evaluate hypotheses and declared configurations; they must not train an update rule.

## Alternatives
Arbitrary manual tensor edits (not reproducible); fine-tuning or data-fitted updates (excluded by ADR 008); unchanged-weight inference improvements (preferred when sufficient). WSP is an experiment, not a promise of improved performance.

## Consequences and verification
Ensure finite tensors, shape/parameter invariants, exact reproducibility on the declared stack and reversible rollback. Run the causal/PCM suite and per-language development evaluation for each candidate; reserve locked held-out evaluation for selected candidates. Record failures without promotion. Predeclare a maximum trial count and compute budget; stop expansion when those limits are reached without improvement. No failure authorizes training.

References: [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/), [Systematic Study into WSP](https://arxiv.org/abs/2612.48142).
