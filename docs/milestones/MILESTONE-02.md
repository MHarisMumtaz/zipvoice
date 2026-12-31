# Milestone 2 — Weight-space adaptation and qualification

Status: Pending | Candidate family: v0.2.0-exp.N

## Objective
Improve the measured Milestone 1 streaming candidate while retaining multilingual intelligibility, natural prosody and consented voice similarity. Determine whether reproducible weight-space edits outperform ordinary targeted adaptation for this task.

## ADRs (implementation order)

| ADR | Deliverable |
|---|---|
| [005 — Reproducible weight-space program](../adr/005-weight-space-programming.md) | Deterministic, bounded weight edits and evaluation |
| [006 — Matched adaptation/distillation comparison](../adr/006-adaptation-and-distillation.md) | Controlled targeted fine-tuning reference |
| [007 — Qualification and versioned release](../adr/007-qualification-and-release.md) | Multilingual test report and explicit release decision |

## Tasks

- [ ] Review Milestone 1 failures; prioritize one mechanism at a time. Pin the baseline and frozen-weight architecture candidate.
- [ ] Analyze checkpoint tensor names/shapes, attention and output projections, normalization, and activations on development examples. Define measurable hypotheses before editing. Preserve the original bytes.
- [ ] Write deterministic weight-space programs that generate reproducible sparse/structured deltas. Run identity, perturbation, causality and rollback tests. Evaluate every edit on development data, not held-out data. Record edited tensors, parameter fraction, norms, seed, model hash, script revision and compute budget.
- [ ] Compare against targeted gradient-based adaptation of the same streaming architecture on a fixed, licensed multilingual corpus; freeze unaffected components initially, and test parameter-efficient adaptation before larger training. Compare equal or reported compute/data budgets. If useful, evaluate causal consistency or fewer refinement steps only after speech integrity is stable.
- [ ] Re-run the locked benchmark on unseen prompts and voices; report per-language quality, first-audio latency, sustained throughput, underruns, cancellations, duration/number accuracy, memory and cold/warm comparisons. Have native listeners review Urdu-English code-switching and the other target languages.
- [ ] Tag each candidate; store changelog, code, exact configuration and benchmark results in this repository. Keep checkpoints/deltas locally or in an authorized artifact store with recorded checksum and applicable license. Release the best qualified version only if all gates pass; otherwise publish a no-go report and recommended next experiment.

## Acceptance and handoff

Use the same frozen held-out test suite and metrics from ADR 002. A direct-weight edit is a success only if it measurably improves the unchanged-weight streaming candidate without violating causal streaming or material quality regressions. Gradient adaptation is the comparison, not a disguised WSP result. Do not claim improvement across all 646 OmniVoice languages from a subset. Selection is evidence-based, even if the best approach is not WSP.

Deliverables: reproducible weight-edit programs, adaptation configs, immutable artifact manifest, candidate tags, comparative benchmark report, and release or no-go decision. A standalone release is not authorization to attach to Guftara; integration is a separate decision.
